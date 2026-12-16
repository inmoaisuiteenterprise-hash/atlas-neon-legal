# Narración con Qwen3-TTS (Alibaba, licencia Apache 2.0), en CPU. Sin claves ni servicios de pago.
# Modo "diseno": la voz se describe con texto (instruct). Modo "clon": se clona una voz de referencia ya diseñada.
# Uso: python qwen.py <guion.json> <salida_dir>
#   guion: {"modo": "diseno"|"clon", "instruct": "...", "ref": "ruta.wav", "ref_text": "...", "lineas": [{"texto", "voz"?, "pausa"?}]}
import math, sys, os, json, re, subprocess, tempfile
os.environ.setdefault("TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD", "1")  # resemblyzer: pesos antiguos (no zip) con torch>=2.6
import torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
G, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
g = json.load(open(G, encoding="utf-8")); modo = g.get("modo", "diseno")
IDIOMA = g.get("idioma", "Spanish"); WL = "en" if IDIOMA == "English" else "es"   # idioma de la voz y de la transcripción
torch.set_num_threads(max(1, os.cpu_count() or 1))
nombre = "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign" if modo == "diseno" else "Qwen/Qwen3-TTS-12Hz-1.7B-Base"
import time as _t
for _k in range(8):   # Hugging Face limita descargas simultáneas (429): reintentar con espera creciente
    try: model = Qwen3TTSModel.from_pretrained(nombre, device_map="cpu", dtype=torch.float32); break
    except Exception as _e:
        if _k == 7: raise
        print("reintento descarga modelo", _k, str(_e)[:120], flush=True); _t.sleep(60 * (_k + 1))
from faster_whisper import WhisperModel
wm = WhisperModel("small", device="cpu", compute_type="int8")
def norm(s): return re.sub(r"[^a-záéíóúñü0-9' ]", "", s.lower())
def expresividad(p):   # variación de tono (semitonos) de la toma: una voz plana suena a máquina
    import numpy as _np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    x = _np.frombuffer(raw, _np.float32); n, h, fo = 640, 160, []
    for i in range(0, len(x) - n, h):
        s_ = x[i:i + n] * _np.hanning(n)
        if _np.sqrt(_np.mean(s_ ** 2)) < 0.01: continue
        ac = _np.correlate(s_, s_, "full")[n - 1:]; ac /= ac[0] + 1e-9; k = 53 + int(_np.argmax(ac[53:228]))
        if ac[k] > 0.45: fo.append(16000 / k)
    if len(fo) < 10: return 0.0
    fo = _np.array(fo); MEDIANA[p] = float(_np.median(fo)); return float(_np.std(12 * _np.log2(fo / _np.median(fo))))
MEDIANA = {}
def lufs(p):   # sonoridad integrada de una frase (EBU R128)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    v = re.findall(r"I:\s+(-?[0-9.]+) LUFS", r); return float(v[-1]) if v else -16.0
def ganancia(p, objetivo=-16.0, tol=1.0):   # ganancia fija (sin compresión): solo corrige frases fuera de ±1 LU, conserva la dinámica natural
    l = lufs(p); g_ = objetivo - l
    if abs(g_) <= tol: return 0.0
    g_ = max(-6.0, min(6.0, g_)); tmp = p + ".g.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-af", f"volume={g_:.2f}dB,alimiter=limit=0.79:level=false", tmp], check=True)
    os.replace(tmp, p); return round(g_, 2)
def post(i, o):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", i, "-af",
                    "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                    "highpass=f=70,loudnorm=I=-16:TP=-2:LRA=9", "-ar", "48000", "-ac", "2", o], check=True)
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
prompt = None
if modo == "clon":
    ref = os.path.join(os.path.dirname(os.path.abspath(G)), "..", "refs", g["ref"]) if not os.path.isabs(g["ref"]) else g["ref"]
    prompt = model.create_voice_clone_prompt(ref_audio=ref, ref_text=g["ref_text"], x_vector_only_mode=False)
lineas, palabras, t = [], [], 0.35
ENC = REFE = None
if g.get("tomas") and modo == "clon":   # elegir, de varias tomas, la que más se parece a la voz de referencia (huella de voz con Resemblyzer, Apache 2.0)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "resemblyzer"], check=False)
    from resemblyzer import VoiceEncoder, preprocess_wav
    import numpy as np
    ENC = VoiceEncoder("cpu"); REFE = ENC.embed_utterance(preprocess_wav(ref))
def parecido(w):
    if ENC is None: return 0
    e = ENC.embed_utterance(preprocess_wav(w)); return float(np.dot(e, REFE) / (np.linalg.norm(e) * np.linalg.norm(REFE)))
if g.get("toma_unica"):   # todo el bloque en UNA toma continua (misma voz de principio a fin), luego se corta por frases
    import difflib
    L = g["lineas"]; txt = " ".join(ln.get("voz", ln["texto"]) for ln in L); full = f"{OUT}/_toma.wav"; best = None
    for intento in range(0 if g.get("toma_wav") else g.get("tomas", 3)):
        torch.manual_seed(2000 + intento)
        if modo == "diseno": wavs, sr = model.generate_voice_design(text=txt, language=IDIOMA, instruct=g["instruct"])
        else: wavs, sr = model.generate_voice_clone(text=txt, language=IDIOMA, voice_clone_prompt=prompt)
        tmp = tempfile.mktemp(suffix=".wav"); sf.write(tmp, wavs[0], sr); post(tmp, full)
        segs, _ = wm.transcribe(full, language=WL, word_timestamps=True); ws = [x for s in segs for x in s.words]
        R = [w for ln in L for w in norm(ln["texto"]).split()]; Hn = [norm(x.word).strip() for x in ws]
        sm = difflib.SequenceMatcher(None, R, Hn, autojunk=False); score = sum(b.size for b in sm.get_matching_blocks()) / max(1, len(R))
        sim = parecido(full); total = score + (2.0 * sim if ENC is not None else 0); print("toma", intento, round(score, 2), round(sim, 3), flush=True)
        if best is None or total > best[0]: best = (total, score, sim, ws, sm.get_matching_blocks(), R); subprocess.run(["cp", full, full + ".best"])
    if g.get("toma_wav"):   # reutilizar una toma ya generada (solo se vuelve a alinear y cortar)
        src = os.path.join(os.path.dirname(os.path.abspath(G)), "..", g["toma_wav"]); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ar", "48000", "-ac", "2", full], check=True)
        segs, _ = wm.transcribe(full, language=WL, word_timestamps=True); ws = [x for s in segs for x in s.words]
        R = [w for ln in L for w in norm(ln["texto"]).split()]; Hn = [norm(x.word).strip() for x in ws]
        sm = difflib.SequenceMatcher(None, R, Hn, autojunk=False); score = sum(b.size for b in sm.get_matching_blocks()) / max(1, len(R)); sim = parecido(full) if ENC is not None else 0
        bloques = sm.get_matching_blocks()
    else:
        subprocess.run(["mv", full + ".best", full]); _, score, sim, ws, bloques, R = best
    json.dump([{"w": x.word.strip(), "a": round(x.start, 2), "b": round(x.end, 2)} for x in ws], open(f"{OUT}/_toma.json", "w"), ensure_ascii=False)
    m = {}
    for b in bloques:
        for k in range(b.size): m[b.a + k] = b.b + k
    lim, c = [], 0
    for ln in L: c += len(norm(ln["texto"]).split()); lim.append(c)
    cortes, D = [0.0], dur(full)
    for k in range(len(L) - 1):
        r = lim[k]; antes = max([m[j] for j in m if j < r], default=0); desp = min([m[j] for j in m if j >= r], default=len(ws) - 1)
        cortes.append((ws[antes].end + ws[desp].start) / 2 if desp > antes else ws[antes].end + 0.05)
    cortes.append(D)
    for i, ln in enumerate(L):
        a, b = cortes[i], cortes[i + 1]; w = f"{OUT}/l{i:02d}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", full, "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,afade=t=in:d=0.015", w], check=True)
        d = dur(w); seg, _ = wm.transcribe(w, language=WL, word_timestamps=True); wl = [x for s in seg for x in s.words]
        lineas.append({"i": i, "a": round(t, 2), "b": round(t + d, 2), "acierto": round(score, 2), "parecido": round(sim, 3), **ln})
        for x in wl: palabras.append({"w": x.word.strip(), "a": round(t + x.start, 2), "b": round(t + x.end, 2), "linea": i})
        t += d + ln.get("pausa", 0.3); print(i, round(d, 1), flush=True)
    json.dump(lineas, open(f"{OUT}/lineas.json", "w"), ensure_ascii=False, indent=1); json.dump(palabras, open(f"{OUT}/timing.json", "w"), ensure_ascii=False); sys.exit(0)
import statistics
TONOS, AVISOS = [], []   # mediana de tono de las tomas generadas: referencia del narrador para detectar tomas anómalas
for i, ln in enumerate(g["lineas"]):
    w = f"{OUT}/l{i:02d}.wav"; best = None
    for intento in range(g.get("tomas", 3)):
        torch.manual_seed(1000 + i * 17 + intento)
        txt = ln.get("voz", ln["texto"])
        if modo == "diseno": wavs, sr = model.generate_voice_design(text=txt, language=IDIOMA, instruct=ln.get("instruct", g["instruct"]))
        else:
            try: wavs, sr = model.generate_voice_clone(text=txt, language=IDIOMA, voice_clone_prompt=prompt, **g.get("gen", {}))
            except TypeError: wavs, sr = model.generate_voice_clone(text=txt, language=IDIOMA, voice_clone_prompt=prompt)
        tmp = tempfile.mktemp(suffix=".wav"); sf.write(tmp, wavs[0], sr); post(tmp, w)
        segs, _ = wm.transcribe(w, language=WL, word_timestamps=True); ws = [x for s in segs for x in s.words]
        import difflib
        R = norm(ln["texto"]).split(); Hh = norm(" ".join(x.word for x in ws)).split()
        sm = difflib.SequenceMatcher(None, R, Hh, autojunk=False); ok = sum(bb.size for bb in sm.get_matching_blocks())
        score = ok / max(1, len(R), len(Hh))                 # castiga palabras que faltan (frase sin terminar) y palabras de más (repeticiones)
        if R and Hh and R[-1] not in Hh[-2:]: score -= 0.25    # no termina la frase
        rep = sum(1 for k in range(len(Hh) - 1) if Hh[k] == Hh[k + 1]) + sum(1 for k in range(len(Hh) - 3) if Hh[k:k + 2] == Hh[k + 2:k + 4])
        score -= 0.2 * rep                                    # «el el», «que vuelva que vuelva»
        d = dur(w); esperado = len(ln["texto"]) / (15.5 if IDIOMA == "English" else 14.5)
        if d > esperado * 1.45 or d < esperado * 0.65: score -= 0.3   # atascos, silencios largos o atropellos
        sim = parecido(w); ex = expresividad(w) if g.get("expresiva") else 0
        viva = (min(ex, g.get("expr_obj", 4.0)) - g.get("expr_base", 2.4)) * g.get("expr_peso", 0.35) if g.get("expresiva") else 0   # premia la variación de tono hasta el objetivo; negativo si la toma es monótona
        f0 = MEDIANA.get(w, 0); ref0 = g.get("tono_ref") or (statistics.median(TONOS) if len(TONOS) >= 8 else 0); desv = abs(12 * math.log2(f0 / ref0)) if f0 and ref0 else 0
        anomala = (g.get("anomalas") and ENC is not None) and (desv > g["anomalas"].get("st", 2.5) or sim < g["anomalas"].get("sim", 0.88))
        if anomala: total_pen = g["anomalas"].get("pen", 0.6)   # penalización suave, no descarte ciego: si todas las tomas son raras, gana la mejor y queda anotada para revisión
        else: total_pen = 0
        if f0: TONOS.append(f0)
        total = score + (2.0 * sim if ENC is not None else 0) + viva - total_pen; print(i, intento, round(score, 2), round(sim, 3), round(ex, 2), round(desv, 1), "ANOMALA" if anomala else "", flush=True)
        if best is None or total > best[2]: best = (score, ws, total, sim, anomala, round(desv, 1)); subprocess.run(["cp", w, w + ".best"])
        if ENC is None and score > 0.95: break
    subprocess.run(["mv", w + ".best", w]); gan = ganancia(w) if g.get("sonoridad") else 0.0; d = dur(w)
    if len(best) > 4 and best[4]: AVISOS.append({"i": i, "desv_st": best[5], "parecido": round(best[3], 3), "texto": ln["texto"][:80]})
    _, info = wm.transcribe(w, beam_size=1)   # idioma que «oye» Whisper sin pista: mide si el acento suena nativo
    lineas.append({"i": i, "a": round(t, 2), "b": round(t + d, 2), "acierto": round(best[0], 2), "parecido": round(best[3], 3) if len(best) > 3 else None,
                   "idioma_oido": info.language, "prob_idioma": round(info.language_probability, 3), "expresividad": round(expresividad(w), 2), "tono_hz": round(MEDIANA.get(w, 0)), "ganancia_db": gan, "lufs": round(lufs(w), 1), **ln})
    for x in best[1]: palabras.append({"w": x.word.strip(), "a": round(t + x.start, 2), "b": round(t + x.end, 2), "linea": i})
    t += d + ln.get("pausa", 0.3); print(i, round(best[0], 2), round(d, 1), flush=True)
json.dump(lineas, open(f"{OUT}/lineas.json", "w"), ensure_ascii=False, indent=1)
json.dump(palabras, open(f"{OUT}/timing.json", "w"), ensure_ascii=False)
json.dump(AVISOS, open(f"{OUT}/avisos.json", "w"), ensure_ascii=False, indent=1)
