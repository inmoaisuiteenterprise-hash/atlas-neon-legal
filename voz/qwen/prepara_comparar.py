# Prepara los argumentos de comparar.py: muestras generadas (salida/<guion>/muestra.wav) + referencias y narraciones de producción.
# Una entrada "rama:carpeta" concatena las primeras frases (lNN.wav) de esa carpeta de una rama salidas-* (≈40 s).
import json, os, sys, subprocess, glob
p = json.load(open(sys.argv[1])); S = sys.argv[2]; args = []; os.makedirs(S, exist_ok=True)
for d in sorted(glob.glob(f"{S}/*/muestra.wav")): args.append(f"{d.split('/')[-2]}={d}")
for k, v in p.get("comparar", {}).items():
    if ":" in v and v.endswith(".wav"):   # rama:ruta/archivo.wav
        rama, ruta = v.split(":", 1); subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", rama], check=True)
        o = f"{S}/_cmp_{k}.wav"; open(o, "wb").write(subprocess.run(["git", "show", f"FETCH_HEAD:{ruta}"], capture_output=True, check=True).stdout)
        args.append(f"{k}={o}")
    elif ":" in v:
        rama, carpeta = v.split(":", 1); dst = f"/tmp/cmp_{k}"; os.makedirs(dst, exist_ok=True)
        subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", rama], check=True)
        for i in range(8):
            r = subprocess.run(["git", "show", f"FETCH_HEAD:{carpeta}/l{i:02d}.wav"], capture_output=True)
            if r.returncode == 0: open(f"{dst}/l{i:02d}.wav", "wb").write(r.stdout)
        ws = sorted(glob.glob(f"{dst}/l*.wav")); lst = f"{dst}/lista.txt"; open(lst, "w").write("".join(f"file '{w}'\n" for w in ws))
        o = f"{S}/_cmp_{k}.wav"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-ac", "1", "-ar", "24000", o], check=True)
        args.append(f"{k}={o}")
    else: args.append(f"{k}={v}")
for d in sorted(glob.glob(f"{S}/*/tomas/ref_t*.wav")): args.append(f"diseno_{os.path.basename(d)[:-4]}={d}")
print(" ".join(args))
