# Exporta cada bloque elegido (toma continua) de una salida de identidad.py como fragmento WAV + MP3 listo para escuchar.
# Recorte de silencios de borde (-50 dB), fundido de entrada 10 ms y de salida 80 ms sobre la cola natural, 0,4 s de aire al final,
# y ganancia única para igualar la sonoridad de la referencia (sin compresión ni normalización frase a frase).
# Uso: python exporta_frag.py <carpeta_salida_guion> <dir_destino> <lufs_objetivo> [nombre_por_id.json]
import sys, json, subprocess, re, os
d, dst, obj = sys.argv[1], sys.argv[2], float(sys.argv[3]); nombres = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
os.makedirs(dst, exist_ok=True); m = json.load(open(d + "/metricas.json"))
def lufs(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[0-9.]+)", r)[-1])
res = []
for b in m["bloques"]:
    src = f"{d}/tomas/{b['id']}_t{b['elegida']}.wav"; nom = nombres.get(b["id"], b["id"]); tmp = f"{dst}/_{nom}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af",
                    "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                    "afade=t=in:d=0.01,areverse,afade=t=in:d=0.08,areverse,apad=pad_dur=0.4", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le", tmp], check=True)
    I, pk = lufs(tmp); g = min(obj - I, -1.0 - pk)
    wav = f"{dst}/{nom}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", f"volume={g:.2f}dB", "-c:a", "pcm_s24le", wav], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libmp3lame", "-b:a", "192k", f"{dst}/{nom}.mp3"], check=True)
    os.remove(tmp); t = [x for x in b["tomas"] if x["toma"] == b["elegida"]][0]
    res.append(dict(id=b["id"], nombre=nom, toma=b["elegida"], acierto=t["acierto"], parecido=t["parecido_ref"], expr=t["expr_st"], dur=t["dur_s"], ganancia=round(g, 2), transcripcion=t["transcripcion"]))
json.dump(res, open(f"{dst}/_resumen.json", "w"), ensure_ascii=False, indent=1)
for r in res: print(r["nombre"], r["toma"], r["acierto"], r["parecido"], r["expr"], r["dur"])
