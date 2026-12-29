# Metraje libre de Wikimedia Commons para el documental: fase «catalogo» (busca, comprueba licencia y hace hojas de contacto) y fase «cortes».
import json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
Q = json.load(open(sys.argv[1])); UA = {"User-Agent": "OpenFootageCatalog/1.0 (documentary research; generic client)"}
OK = re.compile(r"^(public domain|pd\b.*|cc0.*|no restrictions|cc[- ]by(-sa)?[- ]\d(\.\d)?.*)$", re.I); MALO = re.compile(r"\bnc\b|\bnd\b|-nc|-nd", re.I)
def get(u, n=5):      # una petición cada vez; si el servidor pide esperar (Retry-After), se espera lo que diga
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=600).read()
        except urllib.error.HTTPError as e: w = int(e.headers.get("Retry-After") or 30 * (k + 1)); print("espera", e.code, w, u[:70], flush=True); time.sleep(min(w, 900) + 2)
        except Exception as e: print("reintento", k, str(e)[:60], flush=True); time.sleep(20 * (k + 1))
    return b"{}"
def api(**p):      # el buscador de Commons a veces responde «too busy»: se espera y se repite
    for k in range(6):
        time.sleep(4); r = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(p, format="json", action="query"))))
        if "error" not in r: return r
        print("error", r["error"].get("code"), flush=True); time.sleep(20 * (k + 1))
    return {}
def ficha(p):
    i = (p.get("videoinfo") or p.get("imageinfo") or [{}])[0]; em = i.get("extmetadata", {}); g = lambda k: re.sub(r"<[^>]+>", "", (em.get(k) or {}).get("value", "")).strip()
    return dict(titulo=p["title"], licencia=g("LicenseShortName"), licencia_url=g("LicenseUrl"), autor=g("Artist")[:200], desc=g("ImageDescription")[:300], fecha=g("DateTimeOriginal")[:40], pagina=i.get("descriptionurl"), url=i.get("url"), mini=i.get("thumburl"), w=i.get("width"), h=i.get("height"), dur=i.get("duration"), mb=round((i.get("size") or 0) / 1e6), deriv={d.get("transcodekey") or "o": d["src"] for d in i.get("derivatives", [])})
PR = dict(prop="videoinfo", viprop="url|size|extmetadata|derivatives", viurlwidth=640)
def ff(*a, t=300): return subprocess.run(["ffmpeg", "-v", "error", "-y", *a], timeout=t).returncode
if Q["fase"] == "catalogo":
    os.makedirs("hojas", exist_ok=True); cat = {}; vis = set(); n = 0
    for q in Q["busquedas"]:
        r = api(generator="categorymembers", gcmtitle=q, gcmtype="file", gcmlimit=50, **PR) if q.startswith("Category:") else api(generator="search", gsrsearch=q + " filetype:video", gsrnamespace=6, gsrlimit=Q.get("por", 14), **PR); fs = [ficha(p) for p in r.get("query", {}).get("pages", {}).values()]; k = 0
        print(q, len(fs), flush=True)
        for f in fs:
            if f["titulo"] in vis or not OK.match(f["licencia"]) or MALO.search(f["licencia"]) or (f["h"] or 0) < 700 or (f["w"] or 0) < (f["h"] or 1): continue
            vis.add(f["titulo"]); i = f"v{n:03d}"; b = get(f["mini"], 2) if f["mini"] else b""; time.sleep(1.2)
            if len(b) < 2000: continue
            open(f"hojas/{i}.jpg", "wb").write(b)
            f["q"] = q; cat[i] = f; n += 1; k += 1; time.sleep(1)
            if k >= Q.get("max", 6): break
    json.dump(cat, open("catalogo.json", "w"), ensure_ascii=False, indent=1)
    from PIL import Image, ImageDraw
    ids = list(cat)
    for s in range(0, len(ids), 20):
        L = Image.new("RGB", (1920, 1060)); d = ImageDraw.Draw(L)
        for y, i in enumerate(ids[s:s + 20]):
            x0, y0 = 384 * (y % 5), 265 * (y // 5); im = Image.open(f"hojas/{i}.jpg").convert("RGB"); im.thumbnail((380, 214)); L.paste(im, (x0, y0 + 46)); f = cat[i]
            for q, t in enumerate((f"{i} {f['licencia']} {round(f['dur'] or 0)}s {f['h']}p", f["titulo"][5:62], "[" + f["q"] + "]")): d.text((x0 + 3, y0 + 1 + 14 * q), t.encode("latin1", "replace").decode("latin1"), fill=(255, 220, 90))
        L.save(f"hoja_{s // 20:02d}.jpg", quality=82)
    subprocess.run("rm -rf hojas", shell=True)
else:
    os.makedirs("clips", exist_ok=True); reg = {}; ult = None
    for c in Q["cortes"]:
        r = api(titles=c["titulo"], **PR); f = ficha(next(iter(r["query"]["pages"].values())))
        if not OK.match(f["licencia"]) or MALO.search(f["licencia"]): print("sin licencia válida", c["titulo"], f["licencia"], flush=True); continue
        d = f["deriv"]; u = f["url"] if (f["h"] or 0) <= 1100 else next((d[x] for x in ("1440p.vp9.webm", "1080p.vp9.webm", "1080p.webm") if x in d), f["url"]); reg[c["n"]] = dict(f, a=c["a"], d=c["d"], usado=u); reg[c["n"]].pop("deriv")
        if u != ult: open("/tmp/v.bin", "wb").write(get(u)); ult = u; time.sleep(6)
        rc = ff("-ss", str(c["a"]), "-t", str(c["d"]), "-i", "/tmp/v.bin", "-an", "-vf", "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=30", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", f"clips/{c['n']}.mp4", t=900); print(c["n"], rc, flush=True); time.sleep(3)
    json.dump(reg, open("clips/registro.json", "w"), ensure_ascii=False, indent=1)
