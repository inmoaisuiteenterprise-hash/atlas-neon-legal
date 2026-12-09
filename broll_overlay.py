# Compone el B-roll real (mp4 ya envejecidos) sobre el vídeo renderizado, en los tramos de los planos «broll» de planos.json.
# Uso: python3 broll_overlay.py <video_render.mp4> <planos.json> <salida.mp4> [clips_dir] [vertical]
import json, subprocess, sys
def componer(vin, planos, out, clips="/tmp/broll_clips", vertical=False, desde=0.0):
    P = [p for p in json.load(open(planos)) if p.get("tipo") == "broll" and (p.get("broll") or {}).get("mp4")]
    if not P: subprocess.run(["cp", vin, out], check=True); return 0
    W, H = (1080, 1920) if vertical else (1920, 1080)
    ins = ["-i", vin]; fc = ""; prev = "[0:v]"
    for i, p in enumerate(P, 1):
        a, b = p["t0"] - desde, p["t1"] - desde; d = b - a
        ins += ["-i", f'{clips}/{p["broll"]["mp4"]}']
        sc = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}" if not vertical else "scale=1080:-2"   # en vertical: banda 16:9 centrada (titular y subtítulos siguen visibles)
        fc += (f"[{i}:v]trim=0:{d:.3f},setpts=PTS-STARTPTS,{sc},fps=30,format=yuva420p,"
               f"fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={max(0, d - 0.25):.3f}:d=0.25:alpha=1,setpts=PTS+{a:.3f}/TB[b{i}];"
               f"{prev}[b{i}]overlay=x=0:y={'(H-h)/2' if vertical else 0}:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{i}];")
        prev = f"[v{i}]"
    fc = fc.rstrip(";")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", prev, "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                    "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "copy", "-movflags", "+faststart", out], check=True)
    return len(P)
if __name__ == "__main__":
    a = sys.argv; print("b-roll compuesto:", componer(a[1], a[2], a[3], a[4] if len(a) > 4 else "/tmp/broll_clips", len(a) > 5 and a[5] == "vertical"))
