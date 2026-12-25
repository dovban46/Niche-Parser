"""Проба стилю без голосу й без Flow: лише справжні фото, власні сторінки та ручка."""
import sys, pathlib; sys.path[:0] = ["E:/YouTube/video-factory-showa/app"]
from pages import *; import motion as M, pen
D = pathlib.Path(__file__).resolve().parent; L_ = D / "_layers"; L_.mkdir(exist_ok=True); PH = D.parent / "photos"
def layer(n, body, tr=False): shot(svg(W, H, body), W, H, L_ / f"{n}.png", tr); return L_ / f"{n}.png"
P3 = [("EG-360", "¥36,000", 150, 90, -5), ("EG-700", "¥70,000", 690, 400, 3), ("ST62-65", "¥65,000", 1220, 110, 5)]
bgp = f'<rect width="{W}" height="{H}" fill="{P2}"/>' + "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#d9cba9" stroke-width="2"/>' for y in range(60, H, 60))
def cal(): return page("1977年 8月", "時給310円 × 8時間") + "".join(T(330 + (d % 7) * 210, 290 + (d // 7) * 168, 104, str(d), "Oswald", e='font-weight="700"') for d in range(1, 32))
def two(q=0): return bars([("大卒の初任給（1972年）", 52700, AMB), ("グレコ EG-360", 36000, TEAL), ("ギブソン（一例）", 160000, GRY)], "いくらだったか", .0074)
cv = lambda f: M.bgr(f); A = {}
desk = cv(layer("desk", bgp)); t1 = [M.rd(layer(f"m{i}", tag(x, 300 + y, m, 128, r, 560), True)) for i, (m, _, x, y, r) in enumerate(P3)]; t2 = [M.rd(layer(f"p{i}", tag(x, 300 + y, p, 128, r, 560, PAPER), True)) for i, (_, p, x, y, r) in enumerate(P3)]
full = desk
for o in t1: full = M.paste(full, o)
ph = cv(layer("ph", photo(PH / "egf1200.jpg", "グレコ EGF-1200（1980年）", "写真：Juni41 / Public domain"))); ny = cv(layer("ny", photo(PH / "ny1964.jpg", "1964年、ニューヨーク", "写真：wilford peloquin / CC BY 2.0")))
cd = cv(layer("cd", card("lp", "エレキギター", "1972年", "国産レスポールタイプ", "EG-360", "36,000", "同じ年の大卒初任給 52,700円とくらべて", "給料の約7割"))); b0 = cv(layer("b0", page("いくらだったか", "大卒初任給とくらべる"))); b1 = cv(layer("b1", two()))
cl = cv(layer("cl", cal())); c1 = cv(layer("c1", counter(1, ["ギターの値段", "名前の値段", "つい最近"]))); co = cv(layer("co", coupon())); ch = cv(layer("ch", chapter("$100", "名前の値段", "六"))); close()
X = [(0.5 + d * .1, .6 + d * .1, (lambda q, d=d: pen.cross(330 + (d % 7) * 210, 254 + (d // 7) * 168, 66, 15, d, q=q))) for d in range(1, 29)]
S = [dict(base=desk, sec=2.4, over=[(o, .15 + i * .55, 0, -760) for i, o in enumerate(t1)], cam=((1, .5, .5), (1.04, .5, .5))),
     dict(base=full, sec=3.0, over=[(o, .1 + i * .4, 0, 60) for i, o in enumerate(t2)], pen=[(1.6, 2.2, lambda q: pen.loop(460, 492, 330, 150, 20, 6, q=q, tilt=-.06))], cam=((1.04, .5, .5), (1.10, .42, .48))),
     dict(base=ph, sec=3.0, cam=((1, .5, .5), (1.36, .62, .52)), flip=1),
     dict(base=cd, sec=4.0, pen=[(1.3, 2.0, lambda q: pen.loop(1425, 634, 300, 104, 15, 12, tilt=-.02, q=q))], cam=((1, .5, .5), (1.13, .66, .56)), flip=1),
     dict(base=b0, sec=4.2, wipe=[(b1, 0, 2.4)], pen=[(2.9, 3.4, lambda q: pen.underline(1390, 878, 1750, 872, 14, 3, q=q))], cam=((1.05, .4, .4), (1, .5, .5)), flip=1),
     dict(base=ch, sec=2.4, cam=((1, .5, .5), (1.06, .45, .5)), flip=1), dict(base=ny, sec=2.8, cam=((1, .5, .5), (1.22, .52, .5)), flip=1),
     dict(base=cl, sec=4.2, pen=X, cam=((1.08, .5, .42), (1, .5, .5)), flip=1), dict(base=c1, sec=2.6, pen=[(.5, 1.1, lambda q: pen.loop(400, 545, 250, 176, 18, 5, q=q))], cam=((1, .5, .5), (1.05, .4, .5)), flip=1),
     dict(base=co, sec=3.0, pen=[(.7, 1.4, lambda q: pen.loop(960, 498, 390, 122, 17, 5, tilt=-.05, q=q))], cam=((1, .5, .5), (1.06, .5, .5)), flip=1)]
print("сек", M.render(S, D / "style_demo.mp4"))
