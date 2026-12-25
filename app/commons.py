# Пошук вільних фото на Wikimedia Commons: python commons.py sheet out.jpg "запит" ["запит" …]   |   python commons.py get папка "File:назва.jpg" …
# Ліцензія й автор кожного файла записуються в credits.json поряд із фото.
import urllib.request, urllib.parse, urllib.error, json, re, sys, io, html, pathlib, time
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
sys.stdout.reconfigure(encoding="utf-8")
UA = {"User-Agent": "showa-objects-research/1.0 (generic client)"}
LAST = [0.0]
def raw(u, t=60):
    """Один ввічливий потік: пауза між запитами, на 429 чекаємо стільки, скільки просить сервер."""
    for k in range(5):
        time.sleep(max(0, LAST[0] + .55 - time.time())); LAST[0] = time.time()
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or k == 4: raise
            time.sleep(min(45, int(e.headers.get("Retry-After") or 6 * (k + 1))))
        except Exception:
            if k == 4: raise
            time.sleep(2 * (k + 1))
def api(**k): return json.loads(raw("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(format="json", action="query", **k))))
def clean(s): return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()
def info(p):
    i = p["imageinfo"][0]; m = i.get("extmetadata", {}); g = lambda k: clean(m.get(k, {}).get("value"))
    return dict(title=p["title"], w=i["width"], h=i["height"], url=i["url"], thumb=i.get("thumburl"), page=i["descriptionurl"], license=g("LicenseShortName"), license_url=g("LicenseUrl"), author=g("Artist")[:120], desc=g("ImageDescription")[:220], date=g("DateTimeOriginal")[:40])
P = dict(prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=330)
def search(q, n=24):
    """'pd: запит' — лише суспільне надбання й CC0 (перебирає до 250 знахідок)."""
    pd = q.startswith("pd:"); q = q[3:].strip() if pd else q; out, off = [], 0
    while len(out) < n and off < (250 if pd else 50):
        r = api(generator="search", gsrsearch=q + " filetype:bitmap", gsrnamespace=6, gsrlimit=50, gsroffset=off, **P)
        if "error" in r: print("пошук Commons відмовив:", r["error"].get("code"), "→ шукайте категоріями cat:Назва"); break
        L = sorted((r.get("query") or {}).get("pages", {}).values(), key=lambda p: p["index"])
        if not L: break
        out += [x for x in (info(p) for p in L if "imageinfo" in p) if not pd or re.search(r"CC0|public domain|^PD", x["license"], re.I)]; off += 50
    return out[:n]
def category(c, n=14):
    r = api(generator="categorymembers", gcmtitle="Category:" + c, gcmtype="file", gcmlimit=n, **P); return [info(p) for p in (r.get("query") or {}).get("pages", {}).values() if "imageinfo" in p]
def sheet(L, out, cols=8, cw=240, ch=200):
    f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 11); W = Image.new("RGB", (cols * cw, max(1, (len(L) + cols - 1) // cols) * ch), "#fff"); d = ImageDraw.Draw(W)
    def one(x):
        try: im = Image.open(io.BytesIO(raw(x["thumb"]))).convert("RGB"); im.thumbnail((cw - 6, ch - 42)); return im
        except Exception: return None
    I = [one(x) for x in L]
    for n, (x, im) in enumerate(zip(L, I)):
        X, Y = n % cols * cw, n // cols * ch
        if im: W.paste(im, (X + 3, Y + 3))
        d.text((X + 3, Y + ch - 38), f"{n} {x['title'][5:44]}", font=f, fill="#000"); d.text((X + 3, Y + ch - 25), x["title"][44:84], font=f, fill="#000"); d.text((X + 3, Y + ch - 12), f"{x['license'][:22]} {x['w']}x{x['h']}", font=f, fill="#b00")
    if not L: print("нічого не знайдено", out); return
    W.save(out, quality=82); print(out, W.size, len(L))
def get(folder, titles, maxw=1920):    # 1920 — стандартний розмір Wikimedia; нестандартні отримують 429 (https://w.wiki/GHai)
    F = pathlib.Path(folder); F.mkdir(parents=True, exist_ok=True); C = F / "credits.json"; D = json.load(open(C, encoding="utf-8")) if C.exists() else {}
    for t in titles:
        if '=' in t.split('File:')[0] and (F / (t.split('=')[0] + '.jpg')).exists() and t.split('=')[0] + '.jpg' in D: continue
        name, _, t = t.rpartition("=") if "=" in t.split("File:")[0] else ("", "", t)
        r = api(titles=t, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=maxw); pg = next(iter(r["query"]["pages"].values()))
        if "imageinfo" not in pg: print("НЕМА ТАКОГО ФАЙЛУ", t, flush=True); continue
        x = info(pg)
        ext = pathlib.Path(urllib.parse.unquote(x["url"])).suffix.lower(); u = x["thumb"] if x["w"] > maxw else x["url"]; n = (name or re.sub(r"\W+", "_", t[5:])[:50]) + (".png" if ext == ".png" else ".jpg")
        time.sleep(2.5)
        try: im = Image.open(io.BytesIO(raw(u, 120)))
        except Exception as e: print("НЕ ВДАЛОСЯ", n, str(e)[:80]); continue
        im.save(F / n) if ext == ".png" else im.convert("RGB").save(F / n, quality=93); D[n] = {k: x[k] for k in ("title", "author", "license", "license_url", "page", "desc", "date")} | {"size": im.size}; print(n, im.size, x["license"], "|", x["author"][:50], flush=True)
        json.dump(D, open(C, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        S, seen = [], set()
        for q in sys.argv[3:]:
            for x in (category(q[4:]) if q.startswith("cat:") else search(q)):
                if x["title"] not in seen: seen.add(x["title"]); S.append(x)
        sheet(S, sys.argv[2]); json.dump(S, open(sys.argv[2] + ".json", "w", encoding="utf-8"), ensure_ascii=False)
    else: get(sys.argv[2], sys.argv[3:])
