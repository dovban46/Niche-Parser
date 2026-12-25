"""Вільні відео з Wikimedia Commons: python commons_video.py <папка> "назва=File:….webm" …  (по одному, готові пропускає, ліцензії в credits.json)"""
import sys, json, pathlib, commons as c
F = pathlib.Path(sys.argv[1]); F.mkdir(parents=True, exist_ok=True); C = F / "credits.json"; D = json.load(open(C, encoding="utf-8")) if C.exists() else {}
for a in sys.argv[2:]:
    n, t = a.split("=", 1); f = F / f"{n}.webm"
    if f.exists() and f.name in D: continue
    x = c.info(next(iter(c.api(titles=t, prop="imageinfo", iiprop="url|size|extmetadata")["query"]["pages"].values())))
    try: b = c.raw(x["url"], 300)
    except Exception as e: print("НЕ ВДАЛОСЯ", n, str(e)[:90], flush=True); continue
    f.write_bytes(b); D[f.name] = {k: x[k] for k in ("title", "author", "license", "license_url", "page", "desc")}; json.dump(D, open(C, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(n, round(len(b) / 1e6, 1), "МБ", x["license"], "|", x["author"][:50], "|", x["desc"][:90], flush=True)
