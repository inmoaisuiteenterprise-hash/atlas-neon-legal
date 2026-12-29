# Matriz de identidad: huella de hablante (x-vector del propio Qwen3-TTS Base) de cada muestra y referencia, y coseno entre todas.
# Uso: python comparar.py <salida.json> <etiqueta=ruta.wav> ...
import os, sys, json
os.environ.setdefault("TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD", "1")
import numpy as np, torch, soundfile as sf, librosa
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(max(1, os.cpu_count() or 1))
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
sre = m.model.speaker_encoder_sample_rate
E = {}
for a in sys.argv[2:]:
    k, p = a.split("=", 1)
    if not os.path.exists(p): print("falta", p); continue
    w, sr = sf.read(p, dtype="float32"); w = w.mean(1) if w.ndim > 1 else w
    if sr != sre: w = librosa.resample(w, orig_sr=sr, target_sr=sre)
    e = m.model.extract_speaker_embedding(audio=w, sr=sre).float().cpu().numpy().reshape(-1); E[k] = e / np.linalg.norm(e)
R = {}   # segunda medida independiente: Resemblyzer (Apache 2.0), otro codificador de hablante
try:
    from resemblyzer import VoiceEncoder, preprocess_wav
    enc = VoiceEncoder("cpu")
    for a in sys.argv[2:]:
        k, p = a.split("=", 1)
        if os.path.exists(p): R[k] = enc.embed_utterance(preprocess_wav(p))
except Exception as ex: print("resemblyzer no disponible:", ex)
K = list(E); M = {a: {b: round(float(np.dot(E[a], E[b])), 3) for b in K} for a in K}
MR = {a: {b: round(float(np.dot(R[a], R[b]) / (np.linalg.norm(R[a]) * np.linalg.norm(R[b]))), 3) for b in R} for a in R}
json.dump({"etiquetas": K, "coseno": M, "coseno_resemblyzer": MR}, open(sys.argv[1], "w"), indent=1)
print("\t" + "\t".join(k[:10] for k in K))
for a in K: print(a[:12] + "\t" + "\t".join(f"{M[a][b]:.3f}" for b in K))
if MR:
    print("Resemblyzer"); print("\t" + "\t".join(k[:10] for k in MR))
    for a in MR: print(a[:12] + "\t" + "\t".join(f"{MR[a][b]:.3f}" for b in MR))
