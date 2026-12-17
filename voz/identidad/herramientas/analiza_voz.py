# Análisis acústico de un corpus de narración (carpeta con lNN.wav + lineas.json, o lista de WAV).
# Mide: F0 (mediana, rango p10–p90, variación por frase), jitter/shimmer/HNR (Praat), formantes medios,
# reparto espectral (LTAS por bandas), centroide, ritmo (sílabas/s estimadas por el texto), pausas y sonoridad.
# Uso: python analiza_voz.py <nombre> <idioma es|en> <wav|carpeta> [...]  → imprime JSON
import sys, os, json, glob, re, subprocess, numpy as np, parselmouth
from parselmouth.praat import call

def silabas(t, idioma):
    t = t.lower()
    if idioma == "es":
        return len(re.findall(r"[aeiouáéíóúü]+", t)) or 1
    n = 0
    for w in re.findall(r"[a-z']+", t):
        k = len(re.findall(r"[aeiouy]+", w)); k -= 1 if w.endswith("e") and k > 1 else 0; n += max(1, k)
    return n or 1

def analiza(wav):
    s = parselmouth.Sound(wav).convert_to_mono()
    p = s.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=300)
    f0 = p.selected_array["frequency"]; f0 = f0[f0 > 0]
    pp = call(s, "To PointProcess (periodic, cc)", 60, 300)
    jit = call(pp, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3)
    shi = call([s, pp], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
    hnr = call(s.to_harmonicity_cc(0.01, 60, 0.1, 1.0), "Get mean", 0, 0)
    fm = s.to_formant_burg(0.01, 5, 5000, 0.025, 50)
    F = [[], [], [], []]
    for t in p.xs():
        if p.get_value_at_time(t) and not np.isnan(p.get_value_at_time(t)):
            for k in range(4):
                v = fm.get_value_at_time(k + 1, t)
                if v and not np.isnan(v): F[k].append(v)
    x = s.values[0]; sr = s.sampling_frequency
    n = 2048; spec = np.zeros(n // 2 + 1); c = 0
    for i in range(0, len(x) - n, n // 2):
        seg = x[i:i + n]
        if np.sqrt(np.mean(seg ** 2)) < 0.01: continue
        spec += np.abs(np.fft.rfft(seg * np.hanning(n))) ** 2; c += 1
    fr = np.fft.rfftfreq(n, 1 / sr); spec /= max(c, 1)
    def banda(a, b): return float(10 * np.log10(spec[(fr >= a) & (fr < b)].sum() + 1e-12))
    tot = banda(60, min(12000, sr / 2))
    bands = {k: round(banda(a, b) - tot, 1) for k, (a, b) in {"60-250": (60, 250), "250-1k": (250, 1000), "1k-4k": (1000, 4000), "4k-8k": (4000, 8000), "8k-12k": (8000, 12000)}.items()}
    cent = float((fr * spec).sum() / spec.sum())
    # sibilancia: energía 5–9 kHz respecto a 1–4 kHz
    sib = banda(5000, 9000) - banda(1000, 4000)
    return dict(f0=f0, jit=jit, shi=shi, hnr=hnr, F=[np.median(f) if f else 0 for f in F], bands=bands, cent=cent, sib=sib, dur=s.duration)

def lufs(w):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", w, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[0-9.]+) LUFS", r); lra = re.findall(r"LRA:\s+([0-9.]+) LU", r); pk = re.findall(r"Peak:\s+(-?[0-9.inf]+) dBFS", r)
    return float(i[-1]), float(lra[-1]) if lra else None, float(pk[-1]) if pk else None

def corpus(nombre, idioma, rutas):
    wavs, textos, pausas = [], {}, []
    for r in rutas:
        if os.path.isdir(r):
            L = json.load(open(f"{r}/lineas.json")) if os.path.exists(f"{r}/lineas.json") else []
            for ln in L:
                w = f"{r}/l{ln['i']:02d}.wav"
                if os.path.exists(w): wavs.append(w); textos[w] = ln.get("voz", ln["texto"]); pausas.append(ln.get("pausa", 0))
        else: wavs.append(r)
    f0all, per, R = [], [], []
    for w in wavs:
        a = analiza(w); R.append(a)
        if len(a["f0"]) > 20:
            f0all += list(a["f0"]); st = 12 * np.log2(a["f0"] / np.median(a["f0"])); per.append(float(np.std(st)))
    f0all = np.array(f0all); med = float(np.median(f0all))
    st = 12 * np.log2(f0all / med)
    dur = sum(a["dur"] for a in R)
    sil = sum(silabas(textos[w], idioma) for w in wavs if w in textos)
    out = dict(nombre=nombre, idioma=idioma, frases=len(wavs), segundos=round(dur, 1),
               f0_mediana_hz=round(med, 1), f0_p10_p90_hz=[round(float(np.percentile(f0all, 10)), 1), round(float(np.percentile(f0all, 90)), 1)],
               rango_st_p10_p90=round(float(np.percentile(st, 90) - np.percentile(st, 10)), 2), variacion_st_media_por_frase=round(float(np.mean(per)), 2),
               variacion_st_entre_frases=round(float(np.std([12 * np.log2(np.median(a['f0']) / med) for a in R if len(a['f0']) > 20])), 2),
               jitter_pct=round(100 * float(np.nanmean([a['jit'] for a in R])), 2), shimmer_pct=round(100 * float(np.nanmean([a['shi'] for a in R])), 2),
               hnr_db=round(float(np.nanmean([a['hnr'] for a in R])), 1),
               formantes_med_hz=[int(np.median([a['F'][k] for a in R])) for k in range(4)],
               bandas_db_rel=({k: round(float(np.mean([a['bands'][k] for a in R])), 1) for k in R[0]['bands']}),
               centroide_hz=int(np.mean([a['cent'] for a in R])), sibilancia_db=round(float(np.mean([a['sib'] for a in R])), 1))
    if sil > 1: out["silabas_por_seg_habladas"] = round(sil / dur, 2)
    if pausas: out["pausa_media_s"] = round(float(np.mean(pausas)), 2)
    # sonoridad: concatenación rápida
    lst = "/tmp/_lst_%d.txt" % os.getpid(); open(lst, "w").write("".join(f"file '{os.path.abspath(w)}'\n" for w in wavs))
    cat = "/tmp/_cat_%d.wav" % os.getpid()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-ac", "1", "-ar", "48000", cat], check=True)
    i, lra, pk = lufs(cat); out.update(lufs_concat=i, lra=lra, pico_dbfs=pk)
    return out

if __name__ == "__main__":
    print(json.dumps(corpus(sys.argv[1], sys.argv[2], sys.argv[3:]), ensure_ascii=False))
