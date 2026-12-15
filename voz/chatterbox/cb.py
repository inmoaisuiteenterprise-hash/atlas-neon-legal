# cb.py <pedido.json> <id_variante> <salida> : Chatterbox Multilingual (MIT, CPU) clonando la voz diseñada elegida,
# con más interpretación (exaggeration / cfg_weight). Una toma por frase + transcripción de control con faster-whisper.
import sys, json, os, torch, soundfile as sf, numpy as np
_load = torch.load
torch.load = lambda *a, **k: _load(*a, **{**k, "map_location": torch.device("cpu")})
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
P = json.load(open(sys.argv[1])); V = [v for v in P["variantes"] if v["id"] == sys.argv[2]][0]; OUT = sys.argv[3]; os.makedirs(OUT, exist_ok=True)
torch.manual_seed(V.get("seed", 7))
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
info = []
# dinámica por frase: V["animo"][i] = calma | contexto | tension | revelacion  (cada momento con su interpretación)
ANIMO = {"calma": (0.45, 0.5), "contexto": (0.6, 0.45), "tension": (0.85, 0.3), "revelacion": (1.0, 0.25)}
for i, t in enumerate(V["lineas"]):
    ex, cf = ANIMO[V["animo"][i]] if "animo" in V else (V["exag"], V["cfg"])
    w = m.generate(t, language_id=V["lang"], audio_prompt_path=f"voz/refs/{V['ref']}", exaggeration=ex, cfg_weight=cf, temperature=V.get("temp", 0.8))
    x = w.squeeze(0).cpu().numpy().astype(np.float32); sf.write(f"{OUT}/l{i:02d}.wav", x, m.sr); info.append(dict(i=i, texto=t, dur=round(len(x) / m.sr, 2)))
    print(i, info[-1]["dur"], t[:60], flush=True)
try:
    from faster_whisper import WhisperModel
    wm = WhisperModel("small", device="cpu", compute_type="int8")
    for x in info: x["oido"] = " ".join(s.text for s in wm.transcribe(f"{OUT}/l{x['i']:02d}.wav", language=V["lang"])[0]).strip()
except Exception as e: print("whisper:", e)
json.dump(dict(variante=V, lineas=info), open(f"{OUT}/lineas.json", "w"), ensure_ascii=False, indent=1)
