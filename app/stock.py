"""Справжня кінохроніка з Internet Archive (лише суспільне надбання / CC0), без завантаження цілих фільмів.
  python stock.py find "запит" …                      список фільмів із позначкою PD
  python stock.py sheet out.jpg <id> [<id> …]         24 кадри кожного фільму з часом (шукаємо план)
  python stock.py cut <папка video> назва=<id>@<сек>+<тривалість> …   вирізає план, пише автора й ліцензію в credits.json"""
import sys, json, subprocess, pathlib, urllib.request, urllib.parse, io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
UA = {"User-Agent": "stock-research/1.0"}
def js(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40))
def find(q, n=12):
    p = {"q": f"mediatype:movies AND licenseurl:(*publicdomain*) AND ({q})", "fl[]": "identifier,title,year", "rows": n, "output": "json", "sort[]": "downloads desc"}
    return js("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(p))["response"]["docs"]
def meta(i):
    m = js(f"https://archive.org/metadata/{i}"); d = m["metadata"]; lic = d.get("licenseurl", "")
    fs = [f for f in m["files"] if f["name"].lower().endswith((".mp4", ".mpeg", ".mpg")) and float(f.get("size", 0)) > 1e6]
    mp4 = sorted((f for f in fs if f["name"].lower().endswith(".mp4")), key=lambda f: int(f.get("height") or 0) * 1e10 + float(f["size"]))
    def sec(x): return sum(float(v) * 60 ** k for k, v in enumerate(reversed(str(x).split(":"))))
    f = mp4[-1] if mp4 else fs[0]; L = max((sec(x["length"]) for x in fs if x.get("length")), default=0)
    return dict(id=i, title=d.get("title"), year=str(d.get("year") or d.get("date") or "")[:4], license=lic, author=str(d.get("creator") or d.get("sponsor") or "Prelinger Archives")[:80], sec=L, url=f"https://archive.org/download/{i}/" + urllib.parse.quote(f["name"]), size=f"{f.get('width')}x{f.get('height')}")
def grab(u, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.1f}", "-i", u, "-frames:v", "1", "-vf", "scale=230:-2", "-f", "image2pipe", "-c:v", "mjpeg", "-"], capture_output=True, timeout=70)
    try: return Image.open(io.BytesIO(r.stdout)).convert("RGB")
    except Exception: return None
def sheet(out, ids, n=24, a=0, b=0):
    f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13); rows = []
    for i in ids:
        i, _, rg = i.partition("@"); m = meta(i); lo, hi = map(float, rg.split("-")) if rg else (.02 * m["sec"], .98 * m["sec"]); T = [lo + (hi - lo) * k / (n - 1) for k in range(n)]
        with ThreadPoolExecutor(4) as ex: I = list(ex.map(lambda t: grab(m["url"], t), T))
        rows.append((m, T, I)); print(i, m["title"], m["year"], m["size"], round(m["sec"]), "с", m["license"][-28:], sum(x is not None for x in I), flush=True)
    W = Image.new("RGB", (8 * 234, len(rows) * (n // 8 * 178 + 22)), "#fff"); d = ImageDraw.Draw(W); y = 0
    for m, T, I in rows:
        d.text((4, y + 3), f"{m['id']} | {m['title']} {m['year']}", font=f, fill="#000"); y += 22
        for k, (t, im) in enumerate(zip(T, I)):
            if im: W.paste(im.resize((230, 172)), (k % 8 * 234, y + k // 8 * 178))
            d.rectangle([k % 8 * 234, y + k // 8 * 178, k % 8 * 234 + 46, y + k // 8 * 178 + 16], fill="#000"); d.text((k % 8 * 234 + 3, y + k // 8 * 178), f"{t:.0f}", font=f, fill="#fff")
        y += n // 8 * 178
    W.save(out, quality=82)
def cut(folder, specs):
    F = pathlib.Path(folder); C = F / "credits.json"; D = json.loads(C.read_text(encoding="utf-8")) if C.exists() else {}
    for s in specs:
        n, r = s.split("=", 1); i, r = r.split("@"); t, L = map(float, r.split("+")); m = meta(i); o = F / f"{n}.mp4"
        if "publicdomain" not in m["license"]: print(n, "пропущено, ліцензія:", m["license"]); continue
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", m["url"], "-t", str(L), "-an", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", str(o)], check=True, timeout=200)
        D[o.name] = dict(title="File:" + m["title"], author=m["author"], license="Public domain", license_url=m["license"], page=f"https://archive.org/details/{i}", desc=f"{m['title']} ({m['year']})", at=t); C.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8"); print(o.name, m["size"], L, "с", flush=True)
if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2:]
    if c == "find":
        with ThreadPoolExecutor(4) as ex:
            for q, d in zip(a, ex.map(lambda q: find(q), a)): print("##", q); [print("  ", x["identifier"], "|", str(x.get("title"))[:70], "|", x.get("year")) for x in d]
    elif c == "sheet": sheet(a[0], a[1:])
    elif c == "cut": cut(a[0], a[1:])
