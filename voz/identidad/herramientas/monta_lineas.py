# Monta las frases lNN.wav de una carpeta salidas-* en sus tiempos de lineas.json (como en producción), rango de índices opcional.
import sys, json, subprocess
d, out = sys.argv[1], sys.argv[2]; a0, a1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 999)
L = [l for l in json.load(open(d + "/lineas.json")) if a0 <= l["i"] <= a1]
t0 = L[0]["a"]; inp, flt = [], []
for k, l in enumerate(L):
    inp += ["-i", f"{d}/l{l['i']:02d}.wav"]; ms = int(round((l["a"] - t0) * 1000))
    flt.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=mono,adelay={ms}[x{k}]")
flt.append("".join(f"[x{k}]" for k in range(len(L))) + f"amix=inputs={len(L)}:normalize=0[o]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inp + ["-filter_complex", ";".join(flt), "-map", "[o]", "-c:a", "pcm_s24le", out], check=True)
