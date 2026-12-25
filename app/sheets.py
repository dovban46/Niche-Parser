"""Листи-порівняння оформлення конкурентів: python app/sheets.py brand|thumbs"""
import io, json, sys
from pathlib import Path
import requests
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
R = json.loads((ROOT / "research/data/competitors.json").read_text(encoding="utf-8"))
F = lambda s: ImageFont.truetype("C:/Windows/Fonts/YuGothB.ttc", s)
def get(u, size):
    try: return Image.open(io.BytesIO(requests.get(u, timeout=15).content)).convert("RGB").resize(size, Image.LANCZOS)
    except Exception: return Image.new("RGB", size, (70, 70, 70))
def brand(a=0, b=30, out="brand_1.jpg"):
    rows = R[a:b]; W, H = 2 * 900, ((len(rows) + 1) // 2) * 150
    im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    def job(r): return get(r["avatar"], (130, 130)) if r["avatar"] else None, get(r["banner"] + "=w1060-fcrop64=1,00005a57ffffa5a8-k-c0xffffffff-no-nd-rj", (610, 101)) if r["banner"] else None
    with ThreadPoolExecutor(16) as ex: J = list(ex.map(job, rows))
    for k, (r, (av, bn)) in enumerate(zip(rows, J)):
        x, y = (k % 2) * 900, (k // 2) * 150
        if av: im.paste(av, (x + 8, y + 8))
        if bn: im.paste(bn, (x + 150, y + 38))
        else: d.text((x + 150, y + 70), "банера немає", font=F(22), fill=(200, 0, 0))
        d.text((x + 150, y + 6), f"{a+k+1}. {r['t'][:18]}  м{r['med']//1000}к  {r['subs']}", font=F(22), fill=(0, 0, 0))
    im.save(ROOT / "research/sheets" / out, quality=85); print(out, im.size)
def thumbs(names, out, n=8):
    rows = [next(r for r in R if r["t"] == x) for x in names]; J = []
    for y, r in enumerate(rows):
        for x, v in enumerate(sorted([v for v in r["vids"] if v["d"] > 180], key=lambda v: -v["v"])[:n]): J.append((x, y, v))
    W = Image.new("RGB", (n * 320, len(rows) * 206), "white"); d = ImageDraw.Draw(W)
    with ThreadPoolExecutor(16) as ex: I = list(ex.map(lambda j: get(f"https://i.ytimg.com/vi/{j[2]['id']}/mqdefault.jpg", (320, 180)), J))
    for (x, y, v), i in zip(J, I):
        W.paste(i, (x * 320, y * 206 + 24)); d.text((x * 320 + 4, y * 206 + 1), (rows[y]["t"][:9] + " " if x == 0 else "") + f"{v['v']//1000}к / {v['a']:.0f}д", font=F(18), fill=(0, 0, 0))
    W.save(ROOT / "research/sheets" / out, quality=84); print(out, W.size)
def frames(ids, out, k=3):
    """По 3 внутрішні кадри кожного відео (без розшифровки сторінок YouTube, лише публічні картинки i.ytimg.com)."""
    J = [(x % 6 + 0, x // 6, f"https://i.ytimg.com/vi/{v}/mq{j+1}.jpg") for n, v in enumerate(ids) for j in range(k) for x in [n * k + j]]
    W = Image.new("RGB", (6 * 320, (max(j[1] for j in J) + 1) * 180))
    with ThreadPoolExecutor(16) as ex: I = list(ex.map(lambda j: get(j[2], (320, 180)), J))
    for (x, y, _), i in zip(J, I): W.paste(i, (x * 320, y * 180))
    W.save(ROOT / "research/sheets" / out, quality=84); print(out, W.size)
if __name__ == "__main__":
    if sys.argv[1] == "brand": brand(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif sys.argv[1] == "frames": frames(sys.argv[3:], sys.argv[2])
    else: thumbs(sys.argv[3:], sys.argv[2])
