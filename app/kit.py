"""Конструктор сторінок каталогу для pages_*.py. Координати 1920×1080. Час: секунди від початку кадру або слово зі сценарію ("6万5千円").
  sc(тло, елементи…, cam=, tr=, fx=)   сцена            a(body, t, mode, …)  шар: up drop left right fade stamp cut
  loop/ul/cross/arrow(…, t, dur)       червона ручка     num(t, dur, v0, v1, x, y, size, fmt)   число, що біжить
  wipe(body, t, dur, axis)  dim(…)     поява / світло    obj("cow", x, y, h)   предмет із library/objects (x, y = центр)"""
import pathlib, sys
from goods import DEFS, INK, PAPER, P2, AMB, TEAL, GRY, WH
import goods, lp, pen
R = pathlib.Path(__file__).resolve().parents[1]; W, H = 1920, 1080; WHT = "#FFFCF3"; SUB = "#6b6154"; MISS = set(); sys.path.insert(0, str(R / "brand"))
def T(x, y, s, t, f="Zen", c=INK, a="middle", ls=0, e=""): return f'<text x="{x}" y="{y}" font-family="{f}" font-size="{s}" fill="{c}" text-anchor="{a}" letter-spacing="{ls}" {e}>{t}</text>'
def N(x, y, s, t, c=INK, a="middle", ls=0): return T(x, y, s, t, "Oswald", c, a, ls, 'font-weight="700"')
def ln(x1, y1, x2, y2, w=3, c=INK, e=""): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" {e}/>'
def bx(x, y, w, h, f=WHT, s=4, r=0, e="", c=INK): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{c}" stroke-width="{s}" {e}/>'
def ci(x, y, r, f=WHT, s=4, e=""): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{INK}" stroke-width="{s}" {e}/>'
def pa(d, f="none", s=5, c=INK, e=""): return f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{s}" stroke-linejoin="round" stroke-linecap="round" {e}/>'
def g(b, x=0, y=0, r=0, s=1): return f'<g transform="translate({x} {y}) rotate({r}) scale({s})">{b}</g>'
def bg(c=PAPER): return f'<rect x="-400" y="-300" width="2720" height="1680" fill="{c}"/>'
def page(l="", r="", c=PAPER): return bg(c) + ln(90, 96, 1830, 96, 5) + ln(90, 106, 1830, 106, 1.6) + T(90, 78, 30, l, a="start", ls=4) + T(1830, 78, 30, r, a="end", ls=3)
def desk(c=P2): return bg(c) + "".join(ln(-50, y, 1970, y, 2, "#d9cba9") for y in range(60, H, 60))
def teal(): return bg(TEAL) + f'<rect x="-400" y="-300" width="2720" height="1680" fill="url(#ht2)" opacity=".13"/>'
def amber(): return bg(AMB) + f'<rect x="-400" y="-300" width="2720" height="1680" fill="url(#ht2)" opacity=".16"/>'
def dark(): return bg("#2A2521") + f'<rect x="-400" y="-300" width="2720" height="1680" fill="url(#ht)" opacity=".5"/>'
def paper(x, y, w, h, r=0, body="", c=WHT, s=3): return f'<g transform="translate({x} {y}) rotate({r} {w / 2} {h / 2})"><rect x="12" y="14" width="{w}" height="{h}" fill="#1E1A17" opacity=".16"/><rect width="{w}" height="{h}" fill="{c}" stroke="{INK}" stroke-width="{s}"/>{body}</g>'
def tag(x, y, t, s=128, r=0, w=None, c=WHT, f="Oswald", string=True):
    w = w or int(len(t) * s * .53 + 150); h = s * 1.6; return f'<g transform="translate({x} {y}) rotate({r})">' + (f'<path d="M22,{h / 2} C-60,{h / 2 - 90} -60,-240 40,-1100" fill="none" stroke="#8f8779" stroke-width="6"/>' if string else "") + f'<path d="M0,{h / 2} L56,0 H{w} V{h} H56 Z" fill="{c}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/><circle cx="50" cy="{h / 2}" r="13" fill="{PAPER}" stroke="{INK}" stroke-width="6"/>' + T(w / 2 + 34, h * .75, s, t, f, e='font-weight="700"') + "</g>"
GTR = {"lp": lambda: lp.art(AMB, True), "gold": lambda: lp.art("#D9B25A", False, uid="lg"), "black": lambda: lp.art("#3a332c", False, uid="lb"), "teal": lambda: lp.art(TEAL, True, uid="lt"), "st": lambda: goods.guitar_art(), "st2": lambda: goods.guitar_art(TEAL, False)}
def gtr(k, x, y, r=62, s=.86): return g(GTR[k](), x, y, r, s)
def img(): return bx(112, 884, 136, 44, PAPER, 1.6) + T(180, 916, 26, "イメージ")
def imgat(x, y): return bx(x, y, 136, 44, PAPER, 1.6) + T(x + 68, y + 32, 26, "イメージ")
def card(kind, cat, year, name, model, price, sub="", share=""):
    b = page(cat, year) + bx(90, 150, 1010, 800, WHT, 2.4) + gtr(kind, 560, 575) + img() + T(1170, 230, 46, name, a="start") + T(1170, 312, 30, "型番", a="start", c=SUB) + N(1165, 422, 112, model, a="start", ls=2) + ln(1170, 474, 1830, 474, 2, INK, 'stroke-dasharray="3 7"')
    return b + T(1170, 548, 30, "価格", a="start", c=SUB) + N(1165, 690, 140, price, a="start") + ln(1170, 752, 1830, 752, 2, INK, 'stroke-dasharray="3 7"') + T(1170, 822, 32, sub, "BIZ", a="start", c="#4a4238") + T(1165, 920, 74, share, a="start")
def mini(kind, x, y, w, h, model, price, s=None):
    s = s or min(h / 1300, w / 1020); return bx(x, y, w, h, WHT, 2.4) + gtr(kind, x + w * .47, y + h * .42, 62, s) + N(x + 18, y + h - 22, h * .115, model, a="start") + (N(x + w - 16, y + h - 22, h * .115, price, a="end") if price else "")
def obj(n, x, y, h, r=0, fx=False, mw=1.5):                       # mw: найбільша ширина у висотах h
    from PIL import Image
    p = R / f"library/objects/{n}.png"
    if not p.exists(): MISS.add(n); w = h * 1.2; return f'<g transform="translate({x} {y}) rotate({r})"><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" fill="{GRY}" stroke="{INK}" stroke-dasharray="12 8" stroke-width="4"/>' + f'<g data-miss="1">{T(0, 10, 30, n)}</g></g>'
    w, h0 = Image.open(p).size; h = min(h, h * mw * h0 / w); w = w * h / h0; return f'<g transform="translate({x} {y}) rotate({r}) scale({-1 if fx else 1} 1)"><image href="{p.as_uri()}" x="{-w / 2:.0f}" y="{-h / 2}" width="{w:.0f}" height="{h}"/></g>'
def hbar(x, y, w, h, c, label, val, s=84): return T(x, y - 28, 44, label, a="start") + bx(x, y, w, h, c, 5) + (N(x + w + 34, y + h * .78, s, val, a="start") if val else "")
def wrap(x, y, s, lines, f="Zen", a="start", lh=1.5, c=INK): return "".join(T(x, y + i * s * lh, s, t, f, c, a) for i, t in enumerate(lines))
def counter(done, note=("ギターの値段", "名前の値段", "つい最近"), third="？"):
    b = page("この号の3万6千円", "3回出てきます")
    for i in range(3): b += T(400 + i * 560, 900, 48, note[i]) + ci(400 + i * 560, 260, 40, INK, 0) + N(400 + i * 560, 278, 50, str(i + 1), PAPER) + (N(400 + i * 560, 610, 120, "36,000") if i < done else (T(400 + i * 560, 630, 170, third, "Dela", GRY) if third else ""))
    return b
CX = lambda i: 400 + i * 560
# ---- елементи з часом
def a(body, t=0, mode="up", dur=None, **k): return dict(k="img", body=body, t=t, mode=mode, dur=dur or {"drop": .42, "stamp": .2, "cut": .01, "fade": .5}.get(mode, .38), **k)
def wipe(body, t=0, dur=.8, axis="x", **k): return dict(k="wipe", body=body, t=t, dur=dur, axis=axis, **k)
def num(t, dur, v0, v1, x, y, size, fmt=lambda v: f"{v:,.0f}", **k): return dict(k="num", t=t, dur=dur, v0=v0, v1=v1, x=x, y=y, size=size, fmt=fmt, **k)
def dim(t, dur, x, y, rx, ry, **k): return dict(k="dim", t=t, dur=dur, x=x, y=y, rx=rx, ry=ry, z=8, **k)
def _p(fn, t, dur, k, args): return dict(k="pen", fn=fn, t=t, dur=dur, z=k.pop("z", 9), args=args, **k)
def loop(cx, cy, rx, ry, t=.4, dur=.6, w=15, seed=12, tilt=-.02, end=1.0, **k): return _p(lambda q: pen.loop(cx, cy, rx, ry, w, seed, tilt=tilt, q=q * end), t, dur, k, ("loop", cx, cy, rx, ry, w, seed, tilt, end))
def ul(x0, y0, x1, y1, t=.4, dur=.45, w=14, seed=3, **k): return _p(lambda q: pen.underline(x0, y0, x1, y1, w, seed, q=q), t, dur, k, ("ul", x0, y0, x1, y1, w, seed))
def cross(cx, cy, r, t=.4, dur=.3, w=14, seed=2, **k): return _p(lambda q: pen.cross(cx, cy, r, w, seed, q=q), t, dur, k, ("x", cx, cy, r, w, seed))
def arrow(x0, y0, x1, y1, t=.4, dur=.5, w=13, seed=4, bow=.16, head=.22, **k): return _p(lambda q: pen.arrow(x0, y0, x1, y1, w, seed, q=q, bow=bow, head=head), t, dur, k, ("ar", x0, y0, x1, y1, w, seed, bow, head))
def sc(base, *items, cam="in", tr=None, fx=None, **k): return dict(base_body=base, items=list(items), cam=cam, tr=tr, fx=fx, **k)
CAMS = {"in": ((1, .5, .5), (1.06, .5, .5)), "out": ((1.08, .5, .5), (1, .5, .5)), "l": ((1.08, .56, .5), (1.08, .44, .5)), "r": ((1.08, .44, .5), (1.08, .56, .5)), "up": ((1.08, .5, .56), (1.08, .5, .44)), "still": ((1, .5, .5), (1.012, .5, .5)), "in2": ((1, .5, .5), (1.085, .5, .5))}
