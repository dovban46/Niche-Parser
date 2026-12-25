"""10 обкладинок відео №1 (1280×720) + перевірка в стрічці.  python build_thumbs.py [1 2 …]
   Лише власні малюнки та фото суспільного надбання (EGF-1200). Чужу модель не підписуємо як EG-360."""
import sys, pathlib, random, base64
sys.path[:0] = ["E:/YouTube/video-factory-showa/app", "E:/YouTube/video-factory-showa/brand"]
from build_brand import *
import lp
def LB(*a, **k): return L(*a, **k).replace('mix-blend-mode:multiply', '')
D = pathlib.Path(__file__).resolve().parent; PH = D.parent / "photos"; W_, H_ = 1280, 720
uri = lambda p: "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode()
def G_(inner, x, y, r=0, s=1): return f'<g transform="translate({x} {y}) rotate({r}) scale({s})">{inner}</g>'
def bg(c=PAPER, rule=True): return f'<rect width="1280" height="720" fill="{c}"/>'
def box(x, y, w, h, c=INK, r=0): return f'<g transform="rotate({r} {x + w / 2} {y + h / 2})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/></g>'
def tag(x, y, t, s=88, r=-6, w=None, c="#FFFCF3"):
    """паперовий цінник із мотузкою"""
    w = w or len(t) * s * .56 + 110; h = s * 1.55
    return f'<g transform="translate({x} {y}) rotate({r})"><path d="M0,{h / 2} L44,0 H{w} V{h} H44 Z" fill="{c}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/><circle cx="44" cy="{h / 2}" r="11" fill="{INK}"/>' + T(w / 2 + 24, h * .74, s, t, "Oswald", e='font-weight="700"') + "</g>"
SK = f'stroke="{INK}" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"'
def cow():
    """корова збоку, поле 520×360, стиль каталогу"""
    P = lambda d, f, s=SK: f'<path d="{d}" fill="{f}" {s}/>'
    b = P("M462,120 C500,130 496,200 486,244", "none", SK) + f'<ellipse cx="485" cy="258" rx="10" ry="19" fill="{INK}"/>'
    for x in (150, 214, 382, 436): b += P(f"M{x},236 V342 H{x + 34} V236", "#FFFCF3") + f'<rect x="{x}" y="326" width="34" height="18" fill="{INK}"/>'
    b += P("M130,104 C200,84 380,88 446,100 C482,110 478,190 462,236 C430,268 190,270 150,244 C118,220 112,140 130,104 Z", "#FFFCF3")
    b += f'<clipPath id="cw"><path d="M130,104 C200,84 380,88 446,100 C482,110 478,190 462,236 C430,268 190,270 150,244 C118,220 112,140 130,104 Z"/></clipPath><g clip-path="url(#cw)" fill="{INK}"><path d="M196,70 C270,66 290,120 256,158 C226,186 178,160 176,120 Z"/><path d="M350,80 C420,70 420,150 384,166 C350,174 330,120 350,80 Z"/><path d="M300,226 C330,196 400,206 400,250 L300,280 Z"/><path d="M440,170 h50 v60 h-40 Z"/></g>'
    b += P("M356,254 C356,286 408,286 408,254", "#E8B7A4") + P("M150,86 C120,60 66,66 48,98 L26,168 C20,196 60,206 82,190 L132,160 C156,140 164,110 150,86 Z", "#FFFCF3") + P("M26,168 C20,196 60,206 82,190 L92,160 C70,146 40,144 26,168 Z", "#E8B7A4") + f'<circle cx="86" cy="118" r="9" fill="{INK}"/><circle cx="44" cy="176" r="5" fill="{INK}"/><circle cx="62" cy="180" r="5" fill="{INK}"/>'
    return b + P("M146,84 C176,60 196,76 186,96 C176,110 156,108 146,98 Z", INK) + P("M112,66 C104,42 116,28 130,24 C124,42 136,56 134,70 Z", AMB)
def pile(seed, n, x0, x1, base, peak, s=.4):
    r = random.Random(seed); b = ""; C_ = [AMB, "#D9B25A", "#3a332c", TEAL, "#B07A3E", "#CFC8BA"]
    for i in range(n):
        q = i / n; h = q * peak; half = (x1 - x0) / 2 * (1 - q * .82); x = (x0 + x1) / 2 + r.uniform(-half, half); c = r.choice(C_)
        b += G_(lp.art(c, c == AMB, r.random() < .5, uid=f"p{seed}{i}") if r.random() < .55 else goods.guitar_art(c, False), x, base - h + r.uniform(-14, 14), r.choice([-1, 1]) * r.uniform(48, 122), s)
    return b
def t1():   # справжнє фото: номер = 120 000
    b = bg() + f'<svg x="0" y="150" width="1280" height="570" viewBox="0 130 800 356" preserveAspectRatio="xMidYMid slice"><image href="{uri(PH / "egf1200.jpg")}" width="800" height="544"/></svg>' + box(0, 0, 1280, 196, PAPER) + box(0, 192, 1280, 8, INK)
    return b + T(640, 156, 158, "型番を言うな", ls=2) + LB(940, 484, 306, 205, 28, 5, tilt=.22)
def t2():   # що це за число
    b = bg(AMB) + G_(lp.art(TEAL, False), 1085, 415, 14, .80)
    return b + T(60, 208, 104, "この数字、何？", a="start") + T(40, 560, 330, "EG-360", "Oswald", a="start", e='font-weight="700" textLength="880" lengthAdjust="spacingAndGlyphs"') + L(690, 440, 268, 196, 28, 9)
def t3():   # корова → перші у світі
    b = bg() + G_(cow(), 24, 236, 0, 1.18) + G_(goods.guitar_art(), 980, 440, 22, .74)
    return b + T(44, 170, 146, "牛3頭が、", a="start") + box(700, 548, 560, 156, INK, -3) + f'<g transform="rotate(-3 980 626)">' + T(980, 672, 132, "世界一に", c=PAPER) + "</g>" + L(330, 440, 318, 224, 22, 14)
def t4():   # фендер мало не заплакав
    b = bg(TEAL) + G_(goods.guitar_art("#E9D9B0", False), 1010, 420, 24, .98)
    return b + T(48, 262, 176, "本家が", c=PAPER, a="start") + T(48, 466, 176, "涙目に", c=PAPER, a="start") + box(48, 540, 640, 122, PAPER) + T(368, 630, 76, "元・牛小屋の1本", "Zen") + LB(962, 540, 262, 196, 28, 7)
def t5():   # гора повернень
    b = bg(PAPER) + pile(4, 46, 20, 1260, 690, 330, .47) + box(0, 0, 1280, 226, INK)
    return b + T(640, 184, 184, "返品1000本", c=PAPER, ls=-4) + LB(636, 436, 330, 200, 26, 15)
def t6():   # ім'я за 100 доларів
    b = bg("#F0D9A6") + G_(lp.art("#3a332c", False), 330, 980, -12, 1.55)
    return b + tag(470, 330, "$100", 210, -5, 700) + T(840, 230, 112, "名前の値段") + L(880, 494, 345, 176, 26, 3)
def t7():   # сліпе прослуховування
    b = bg() + box(0, 0, 640, 720, "#D8CDB4") + G_(lp.art("#D9B25A", False, uid="x7"), 160, 400, -10, .82) + G_(lp.art(AMB, True, uid="y7"), 1105, 400, 10, .82)
    b += T(400, 300, 128, "16万", "Dela") + T(868, 300, 128, "3.6万", "Dela") + box(300, 470, 680, 176, INK) + T(640, 596, 100, "勝ったのは？", c=PAPER)
    return b + L(866, 252, 222, 134, 22, 12)
def t8():   # серпень = гітара
    b = bg() + box(40, 40, 760, 640, "#FFFCF3") + f'<rect x="40" y="40" width="760" height="640" fill="none" stroke="{INK}" stroke-width="7"/>' + box(40, 40, 760, 118, TEAL) + T(420, 138, 104, "8月", c=PAPER)
    polys = ""
    for d in range(1, 32):
        i = d; x, y = 94 + (i % 7) * 108, 252 + (i // 7) * 100   # 1 серпня 1977 — понеділок
        b += T(x, y, 66, str(d), "Oswald", e='font-weight="700"')
        if d <= 28: polys += pp(pen.cross(x, y - 24, 40, 10, d))
    return b + polys + G_(lp.art(AMB, True), 1030, 390, 12, .92) + box(700, 566, 560, 122, INK) + T(980, 660, 92, "夏休み＝1本", c=PAPER)
def t9():   # перший приз, але без слуху
    b = bg(AMB) + G_(goods.guitar_art("#8A5A2B", False), 330, 420, -20, .98)
    return b + T(890, 300, 260, "音痴", ls=6) + box(570, 380, 650, 134, INK) + T(895, 482, 96, "なのに一等賞", c=PAPER) + T(895, 634, 92, "長野・1960年", "Zen") + L(890, 206, 330, 160, 26, 17)
def t10():  # номер = ціна, цінник на справжньому фото
    b = f'<svg width="1280" height="720" viewBox="0 47 800 450" preserveAspectRatio="xMidYMid slice"><image href="{uri(PH / "egf1200.jpg")}" width="800" height="544"/></svg>'
    return b + tag(26, 26, "EGF-1200", 150, -4, 760) + box(0, 580, 690, 140, INK) + T(345, 684, 96, "いくらだった？", "Dela", PAPER) + LB(566, 122, 176, 100, 22, 6, tilt=-.07)
A = {1: t1, 2: t2, 3: t3, 4: t4, 5: t5, 6: t6, 7: t7, 8: t8, 9: t9, 10: t10}
if __name__ == "__main__":
    for i in [int(a) for a in sys.argv[1:]] or A: shot(svg(1280, 720, A[i]()), 1280, 720, D / f"t{i:02d}.png")
    close(); S = Image.new("RGB", (1300, 5 * 372), "#fff")
    for i in A:
        f = D / f"t{i:02d}.png"
        if f.exists(): S.paste(Image.open(f).convert("RGB").resize((640, 360), Image.LANCZOS), (((i - 1) % 2) * 650 + 5, ((i - 1) // 2) * 370 + 5))
    S.save(D / "_sheet.jpg", quality=88)
