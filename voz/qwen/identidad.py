# Casting de la IDENTIDAD VOCAL común OSCURNA (ES) / OBSCURNA (EN). Qwen3-TTS (Apache 2.0) en CPU, sin servicios de pago.
# Script independiente de qwen.py (no toca la producción en curso).
# Uso: python identidad.py <guion.json> <salida_dir>
# guion: {"idioma": "Spanish"|"English", "modo": "clon"|"diseno", "ref": "refs/x.wav", "ref_text": "...",
#         "xvec": false,          # true = solo huella de hablante (timbre) sin continuar la prosodia/acento de la referencia
#         "instruct": "...",      # modo diseno
#         "tomas": 3, "semilla": 3000, "gen": {...},
#         "bloques": [{"id": "b01", "texto": "...", "voz": "...(opcional, grafía fonética)", "pausa": 0.6}]}
# Cada bloque (párrafo) se genera en UNA toma continua para conservar la prosodia natural del párrafo; se eligen las
# tomas por inteligibilidad (Whisper), parecido con la referencia (huella x-vector del propio Qwen) y ausencia de atascos.
# Salida: tomas en bruto (24 kHz nativos), bloque elegido, muestra montada en WAV 48 kHz/24 bit sin compresión ni efectos
# (solo paso alto 60 Hz y ganancia global), y metricas.json.
import os, sys, json, re, subprocess, tempfile, difflib, math
os.environ.setdefault("TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD", "1")
import numpy as np, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel

G, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT + "/tomas", exist_ok=True)
g = json.load(open(G, encoding="utf-8")); modo = g.get("modo", "clon"); IDI = g.get("idioma", "Spanish"); WL = "en" if IDI == "English" else "es"
torch.set_num_threads(max(1, os.cpu_count() or 1))
RAIZ = os.path.join(os.path.dirname(os.path.abspath(G)), "..", "..")   # voz/

def carga(nombre):
    import time
    for k in range(8):
        try: return Qwen3TTSModel.from_pretrained(nombre, device_map="cpu", dtype=torch.float32)
        except Exception as e:
            if k == 7: raise
            print("reintento", k, str(e)[:100], flush=True); time.sleep(60 * (k + 1))

base = carga("Qwen/Qwen3-TTS-12Hz-1.7B-Base") if modo == "clon" else None   # da también la huella de hablante para medir identidad
model = carga("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign") if modo == "diseno" else base
from faster_whisper import WhisperModel
wm = WhisperModel("small", device="cpu", compute_type="int8")

def huella(path):
    import librosa
    w, sr = sf.read(path, dtype="float32")
    if w.ndim > 1: w = w.mean(1)
    sre = base.model.speaker_encoder_sample_rate
    if sr != sre: w = librosa.resample(w, orig_sr=sr, target_sr=sre)
    e = base.model.extract_speaker_embedding(audio=w, sr=sre)
    e = e.float().cpu().numpy().reshape(-1); return e / (np.linalg.norm(e) + 1e-9)

def norm(s): return re.sub(r"[^a-záéíóúñüæøå0-9' ]", "", s.lower().replace("-", " "))
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)

def f0_stats(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); n, h, fo = 640, 160, []
    for i in range(0, len(x) - n, h):
        s_ = x[i:i + n] * np.hanning(n)
        if np.sqrt(np.mean(s_ ** 2)) < 0.01: continue
        ac = np.correlate(s_, s_, "full")[n - 1:]; ac /= ac[0] + 1e-9; k = 53 + int(np.argmax(ac[53:228]))
        if ac[k] > 0.45: fo.append(16000 / k)
    if len(fo) < 10: return 0.0, 0.0
    fo = np.array(fo); return float(np.median(fo)), float(np.std(12 * np.log2(fo / np.median(fo))))

prompt, REF = None, None
if modo == "clon":
    ref = os.path.join(RAIZ, g["ref"]) if not os.path.isabs(g["ref"]) else g["ref"]
    prompt = base.create_voice_clone_prompt(ref_audio=ref, ref_text=g.get("ref_text"), x_vector_only_mode=bool(g.get("xvec")))
    REF = huella(os.path.join(RAIZ, g["ref_huella"]) if g.get("ref_huella") else ref)   # parecido medido contra la voz original aprobada

met = {"guion": os.path.basename(G), "idioma": IDI, "modo": modo, "ref": g.get("ref"), "xvec": bool(g.get("xvec")), "bloques": []}
elegidos = []
for bi, b in enumerate(g["bloques"]):
    txt = b.get("voz", b["texto"]); R = norm(b["texto"]).split(); best = None
    for t in range(g.get("tomas", 3)):
        torch.manual_seed(g.get("semilla", 3000) + 37 * bi + t)
        kw = dict(g.get("gen", {}))
        if modo == "diseno": wavs, sr = model.generate_voice_design(text=txt, language=IDI, instruct=g["instruct"], **kw)
        else: wavs, sr = base.generate_voice_clone(text=txt, language=IDI, voice_clone_prompt=prompt, **kw)
        raw = f"{OUT}/tomas/{b['id']}_t{t}.wav"; sf.write(raw, wavs[0], sr, subtype="PCM_24")   # formato nativo del motor (24 kHz)
        segs, info = wm.transcribe(raw, language=WL, word_timestamps=False); hyp = " ".join(s.text for s in segs)
        H = norm(hyp).split(); sm = difflib.SequenceMatcher(None, R, H, autojunk=False); ok = sum(x.size for x in sm.get_matching_blocks())
        acierto = ok / max(1, len(R), len(H))
        if R and H and R[-1] not in H[-3:]: acierto -= 0.2
        _, li = wm.transcribe(raw, beam_size=1)            # idioma que «oye» Whisper sin pista (indicador de acento nativo)
        d = dur(raw); vel = len(re.findall(r"[aeiouáéíóúüy]+", b["texto"].lower())) / max(d, 0.1)
        f0, expr = f0_stats(raw)
        sim = float(np.dot(huella(raw), REF)) if REF is not None else 0.0
        atasco = d > len(b["texto"]) / (15.5 if WL == "en" else 14.5) * 1.5
        total = acierto + (1.5 * sim if REF is not None else 0) + g.get("peso_expr", 0.08) * min(expr, g.get("expr_tope", 4.5)) - (0.4 if atasco else 0)
        if REF is not None and sim < g.get("sim_min", 0.0): total -= 1.0   # protege la identidad: no gana una toma que ya no es la misma voz
        r = dict(toma=t, acierto=round(acierto, 3), parecido_ref=round(sim, 3), idioma_oido=li.language, prob_idioma=round(li.language_probability, 3),
                 f0_hz=round(f0), expr_st=round(expr, 2), dur_s=round(d, 2), vocales_s=round(vel, 2), atasco=atasco, total=round(total, 3), transcripcion=hyp.strip())
        print(b["id"], r, flush=True)
        if best is None or total > best["total"]: best = r
        b.setdefault("_tomas", []).append(r)
    ent = {"id": b["id"], "texto": b["texto"], "elegida": best["toma"], "tomas": b["_tomas"]}
    if g.get("tiempos"):   # marcas de tiempo de cada palabra y de cada frase en la toma elegida (s, sobre el WAV de 24 kHz en bruto)
        segs, _ = wm.transcribe(f"{OUT}/tomas/{b['id']}_t{best['toma']}.wav", language=WL, word_timestamps=True)
        pal = [dict(w=w.word.strip(), ini=round(w.start, 3), fin=round(w.end, 3), p=round(w.probability, 3)) for s_ in segs for w in (s_.words or [])]
        ent["palabras"] = pal
        if b.get("frases"):
            H = [norm(x["w"]) for x in pal]; refw, dueño = [], []
            for fi, fr in enumerate(b["frases"]):
                for w_ in norm(fr["texto"]).split(): refw.append(w_); dueño.append(fi)
            sm = difflib.SequenceMatcher(None, refw, H, autojunk=False); mapa = {}
            for m_ in sm.get_matching_blocks():
                for k_ in range(m_.size): mapa.setdefault(dueño[m_.a + k_], []).append(m_.b + k_)
            ent["frases"] = []
            for fi, fr in enumerate(b["frases"]):
                ix = mapa.get(fi)
                ent["frases"].append(dict(id=fr["id"], texto=fr["texto"], ini=pal[min(ix)]["ini"] if ix else None, fin=pal[max(ix)]["fin"] if ix else None))
            for fi in range(len(ent["frases"])):   # sin palabras reconocidas: se apoya en los vecinos
                fr = ent["frases"][fi]
                if fr["ini"] is None: fr["ini"] = ent["frases"][fi - 1]["fin"] if fi else 0.0
                if fr["fin"] is None: fr["fin"] = ent["frases"][fi + 1]["ini"] if fi + 1 < len(ent["frases"]) and ent["frases"][fi + 1]["ini"] is not None else round(dur(f"{OUT}/tomas/{b['id']}_t{best['toma']}.wav"), 3)
        raw_ = f"{OUT}/tomas/{b['id']}_t{best['toma']}.wav"; w_, sr_ = sf.read(raw_, dtype="float32")
        if w_.ndim > 1: w_ = w_.mean(1)
        n_ = int(0.05 * sr_); env = [20 * math.log10(np.sqrt(np.mean(w_[i:i + n_] ** 2)) + 1e-9) for i in range(0, len(w_) - n_, n_)]
        ent["final_db"] = round(env[-1], 1); ent["pico_db"] = round(max(env), 1)   # nivel de los últimos 50 ms (cola) frente al máximo
    met["bloques"].append(ent)
    elegidos.append((f"{OUT}/tomas/{b['id']}_t{best['toma']}.wav", b.get("pausa", 0.6)))

# Montaje sin pérdidas: recorte de silencios de borde, pausa decidida por el guion, 48 kHz / 24 bit, sin compresión ni EQ creativa.
partes = []
for i, (w, p) in enumerate(elegidos):
    o = f"{OUT}/_p{i:02d}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-af",
                    "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                    "afade=t=in:d=0.01,areverse,afade=t=in:d=0.03,areverse", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le", o], check=True)
    partes.append(o)
    s = f"{OUT}/_s{i:02d}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=mono", "-t", f"{p:.3f}", "-c:a", "pcm_s24le", s], check=True)
    partes.append(s)
lst = f"{OUT}/_lista.txt"; open(lst, "w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in partes))
crudo = f"{OUT}/_crudo.wav"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "pcm_s24le", crudo], check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", crudo, "-af", "highpass=f=60,ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", r)[-1]); pk = float(re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", r)[-1])
gan = min(-16.0 - I, -1.5 - pk)          # ganancia global única (no normaliza frase a frase: conserva la dinámica)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", crudo, "-af", f"highpass=f=60,volume={gan:.2f}dB", "-ar", "48000", "-c:a", "pcm_s24le", f"{OUT}/muestra.wav"], check=True)
for x in partes + [crudo, lst]: os.remove(x)
met["montaje"] = {"lufs_antes": I, "ganancia_global_db": round(gan, 2), "duracion_s": round(dur(f"{OUT}/muestra.wav"), 2), "formato": "WAV PCM 24 bit 48 kHz mono (motor nativo 24 kHz)"}
for k in ["acierto", "parecido_ref", "prob_idioma", "expr_st", "f0_hz"]:
    v = [next(t for t in b["tomas"] if t["toma"] == b["elegida"])[k] for b in met["bloques"]]
    met["media_" + k] = round(float(np.mean(v)), 3)
json.dump(met, open(f"{OUT}/metricas.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in met.items() if k != "bloques"}, ensure_ascii=False))
