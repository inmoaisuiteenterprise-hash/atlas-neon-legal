# Metraje libre de Wikimedia Commons para el documental: fase «catalogo» (busca, comprueba licencia y hace hojas de contacto) y fase «cortes».
import json, os, re, subprocess, sys, time, urllib.parse, urllib.request
Q = json.load(open(sys.argv[1])); UA = {"User-Agent": "OpenFootageCatalog/1.0 (documentary research; generic client)"}
OK = re.compile(r"^(public domain|pd\b.*|cc0.*|no restrictions|cc[- ]by(-sa)?[- ]\d(\.\d)?.*)$", re.I); MALO = re.compile(r"\bnc\b|\bnd\b|-nc|-nd", re.I)
def get(u, n=6):
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
        except Exception as e: print("reintento", k, str(e)[:60], flush=True); time.sleep(12 * (k + 1))
    return b"{}"
def api(**p): time.sleep(1.5); return json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(p, format="json", action="query"))))
def ficha(p):
    i = (p.get("videoinfo") or p.get("imageinfo") or [{}])[0]; em = i.get("extmetadata", {}); g = lambda k: re.sub(r"<[^>]+>", "", (em.get(k) or {}).get("value", "")).strip()
    return dict(titulo=p["title"], licencia=g("LicenseShortName"), licencia_url=g("LicenseUrl"), autor=g("Artist")[:200], desc=g("ImageDescription")[:300], fecha=g("DateTimeOriginal")[:40], pagina=i.get("descriptionurl"), url=i.get("url"), w=i.get("width"), h=i.get("height"), dur=i.get("duration"), mb=round((i.get("size") or 0) / 1e6), deriv={d.get("transcodekey") or "o": d["src"] for d in i.get("derivatives", [])})
PR = dict(prop="videoinfo", viprop="url|size|extmetadata|derivatives")
def ff(*a, t=300): return subprocess.run(["ffmpeg", "-v", "error", "-y", "-user_agent", UA["User-Agent"], *a], timeout=t).returncode
if Q["fase"] == "catalogo":
    os.makedirs("hojas", exist_ok=True); cat = {}; vis = set(); n = 0
    for q in Q["busquedas"]:
        r = api(generator="search", gsrsearch=q + " filetype:video", gsrnamespace=6, gsrlimit=Q.get("por", 14), **PR); fs = [ficha(p) for p in r.get("query", {}).get("pages", {}).values()]; k = 0
        print(q, len(fs), flush=True)
        for f in fs:
            if f["titulo"] in vis or not OK.match(f["licencia"]) or MALO.search(f["licencia"]) or (f["h"] or 0) < 700 or (f["w"] or 0) < (f["h"] or 1): continue
            vis.add(f["titulo"]); d = f["deriv"]; u = next((d[x] for x in ("360p.vp9.webm", "360p.webm", "240p.vp9.webm", "480p.vp9.webm") if x in d), f["url"]); D = f["dur"] or 10; i = f"v{n:03d}"; ok = 0
            for j in range(6):
                try: ok += ff("-ss", f"{D * (j + .5) / 6:.2f}", "-i", u, "-frames:v", "1", "-vf", "scale=320:180", f"hojas/{i}_{j}.jpg", t=60) == 0
                except Exception as e: print("ff", str(e)[:60])
            if ok < 4: continue
            f["q"] = q; cat[i] = f; n += 1; k += 1; time.sleep(1)
            if k >= Q.get("max", 6): break
    json.dump(cat, open("catalogo.json", "w"), ensure_ascii=False, indent=1)
    from PIL import Image, ImageDraw
    ids = list(cat)
    for s in range(0, len(ids), 10):
        L = Image.new("RGB", (1920, 200 * len(ids[s:s + 10]))); d = ImageDraw.Draw(L)
        for y, i in enumerate(ids[s:s + 10]):
            for j in range(6):
                if os.path.exists(f"hojas/{i}_{j}.jpg"): L.paste(Image.open(f"hojas/{i}_{j}.jpg"), (320 * j, 200 * y + 20))
            f = cat[i]; d.text((4, 200 * y + 4), f"{i}  {f['titulo'][5:90]}  {f['licencia']}  {round(f['dur'] or 0)}s {f['h']}p  [{f['q']}]".encode("latin1", "replace").decode("latin1"), fill=(255, 220, 90))
        L.save(f"hoja_{s // 10:02d}.jpg", quality=80)
    subprocess.run("rm -rf hojas", shell=True)
else:
    os.makedirs("clips", exist_ok=True); reg = {}
    for c in Q["cortes"]:
        r = api(titles=c["titulo"], **PR); f = ficha(next(iter(r["query"]["pages"].values()))); assert OK.match(f["licencia"]) and not MALO.search(f["licencia"]), f
        d = f["deriv"]; u = f["url"] if (f["h"] or 0) <= 1100 else next((d[x] for x in ("1440p.vp9.webm", "1080p.vp9.webm", "1080p.webm") if x in d), f["url"]); reg[c["n"]] = dict(f, a=c["a"], d=c["d"], usado=u); reg[c["n"]].pop("deriv")
        rc = ff("-ss", str(c["a"]), "-t", str(c["d"]), "-i", u, "-an", "-vf", "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=30", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", f"clips/{c['n']}.mp4", t=900); print(c["n"], rc, flush=True); time.sleep(3)
    json.dump(reg, open("clips/registro.json", "w"), ensure_ascii=False, indent=1)
