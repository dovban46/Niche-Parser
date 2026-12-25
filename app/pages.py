"""Паперові сторінки каналу 1920×1080 (SVG-фрагменти). Текст живе лише на папері. save(name, body, out) → PNG.
   card · tags · photo · bars · counter · chapter · coupon · end"""
import sys, base64, pathlib
sys.path[:0] = ["E:/YouTube/video-factory-showa/app", "E:/YouTube/video-factory-showa/brand"]
from build_brand import svg, T, goods, pen, INK, PAPER, P2, AMB, TEAL, GRY, shot, close
import lp
from PIL import Image
W, H = 1920, 1080; WHT = "#FFFCF3"
ln = lambda x1, y1, x2, y2, w=2, e="": f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="{w}" {e}/>'
def page(left="", right="", c=PAPER): return f'<rect width="{W}" height="{H}" fill="{c}"/>' + ln(90, 96, 1830, 96, 5) + ln(90, 106, 1830, 106, 1.6) + T(90, 78, 30, left, "Zen", a="start", ls=4) + T(1830, 78, 30, right, "Zen", a="end", ls=3)
def put(inner, x, y, r=0, s=1): return f'<g transform="translate({x} {y}) rotate({r}) scale({s})">{inner}</g>'
GUITARS = {"lp": lambda: lp.art(AMB, True), "gold": lambda: lp.art("#D9B25A", False), "black": lambda: lp.art("#3a332c", False), "st": lambda: goods.guitar_art()}
def card(kind, cat, year, name, model, price, sub, share, image=True):
    b = page(cat, year) + f'<rect x="90" y="150" width="1010" height="800" fill="{WHT}" stroke="{INK}" stroke-width="2.4"/>'
    b += put(GUITARS[kind](), 560, 575, 62, .86) if kind in GUITARS else goods.svg(kind, 150, 220, 2.22)
    if image: b += f'<rect x="112" y="884" width="136" height="44" fill="{PAPER}" stroke="{INK}" stroke-width="1.6"/>' + T(180, 916, 26, "イメージ", "Zen")
    b += T(1170, 230, 46, name, "Zen", a="start") + T(1170, 312, 30, "型番", "Zen", a="start", c="#6b6154") + T(1165, 422, 112, model, "Oswald", a="start", e='font-weight="700"', ls=2) + ln(1170, 474, 1830, 474, 2, 'stroke-dasharray="3 7"')
    b += T(1170, 548, 30, "価格", "Zen", a="start", c="#6b6154") + T(1165, 690, 140, "¥" + price, "Oswald", a="start", e='font-weight="700"') + ln(1170, 752, 1830, 752, 2, 'stroke-dasharray="3 7"')
    return b + T(1170, 822, 32, sub, "BIZ", a="start", c="#4a4238") + T(1165, 920, 74, share, "Zen", a="start")
def tag(x, y, t, s=150, r=0, w=None, c=WHT):
    w = w or len(t) * s * .53 + 150; h = s * 1.6
    return f'<g transform="translate({x} {y}) rotate({r})"><path d="M22,{h / 2} C-60,{h / 2 - 90} -60,-240 40,-1100" fill="none" stroke="#8f8779" stroke-width="6"/><path d="M0,{h / 2} L56,0 H{w} V{h} H56 Z" fill="{c}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/><circle cx="50" cy="{h / 2}" r="13" fill="{PAPER}" stroke="{INK}" stroke-width="6"/>' + T(w / 2 + 34, h * .75, s, t, "Oswald", e='font-weight="700"') + "</g>"
def tags(L, y=430): return f'<rect width="{W}" height="{H}" fill="{P2}"/>' + "".join(tag(x, y + dy, t, 128, r, 540) for t, x, dy, r in L)
def photo(path, cap, credit):
    im = Image.open(path); k = min(1500 / im.width, 760 / im.height); w, h = im.width * k, im.height * k; x, y = (W - w) / 2, 146
    u = "data:image/jpeg;base64," + base64.b64encode(open(path, "rb").read()).decode()
    return page("写真", "") + f'<rect x="{x - 16}" y="{y - 0}" width="{w + 32}" height="{h + 32}" fill="{WHT}" stroke="{INK}" stroke-width="2"/><image href="{u}" x="{x}" y="{y + 16}" width="{w}" height="{h}"/>' + T(x - 14, y + h + 86, 42, cap, "Zen", a="start") + T(x + w + 14, y + h + 84, 24, credit, "BIZR", a="end", c="#6b6154")
def bars(L, title, k):
    b = page(title, "大卒初任給とくらべる")
    for i, (n, v, c) in enumerate(L): y = 240 + i * 250; b += T(150, y, 44, n, "Zen", a="start") + f'<rect x="150" y="{y + 28}" width="{v * k}" height="104" fill="{c}" stroke="{INK}" stroke-width="5"/>' + T(150 + v * k + 34, y + 110, 84, f"{v:,}円", "Oswald", a="start", e='font-weight="700"')
    return b
def counter(done, note):
    b = page("この号の3万6千円", "3回出てきます")
    for i in range(3): b += T(400 + i * 560, 960, 46, note[i], "Zen") + (T(400 + i * 560, 590, 120, "36,000", "Oswald", e='font-weight="700"') if i < done else T(400 + i * 560, 610, 170, "？", "Dela", GRY))
    return b
def chapter(price, title, no): return page("あの頃カタログ 第一号", no) + put(GUITARS['black'](), 1560, 1010, 14, 1.28) + tag(190, 270, price, 230, -4, 1060) + T(190, 900, 128, title, "Dela", a="start", ls=2)
def coupon():
    b = f'<rect width="{W}" height="{H}" fill="{P2}"/><g transform="rotate(-3 960 540)"><rect x="400" y="190" width="1120" height="680" fill="{WHT}" stroke="{INK}" stroke-width="5" stroke-dasharray="22 14"/><g transform="translate(400 190)" fill="none" stroke="{INK}"><circle cx="-6" cy="-14" r="17" stroke-width="7"/><circle cx="-6" cy="24" r="17" stroke-width="7"/><path d="M8,-4 L78,30 M8,14 L78,-20" stroke-width="8" stroke-linecap="round"/></g>'
    return b + T(960, 306, 60, "あの頃カタログ", "Zen", ls=6) + T(970, 556, 158, "請求券", "Dela", ls=20) + f'<rect x="560" y="694" width="800" height="100" rx="50" fill="{INK}"/>' + T(960, 762, 48, "チャンネル登録で、毎号お届け", "Zen", PAPER) + T(960, 842, 28, "切手不要・無料", "BIZ", c="#4a4238", ls=6) + "</g>"
def end():
    b = page("次の号", "あの頃カタログ")
    for x, t in ((90, "つづけて読む"), (1000, "おすすめの号")): b += T(x, 172, 40, t, "Zen", a="start") + f'<rect x="{x}" y="196" width="830" height="467" fill="{WHT}" stroke="{INK}" stroke-width="4" stroke-dasharray="16 11"/>'
    return b + f'<circle cx="960" cy="856" r="136" fill="{WHT}" stroke="{INK}" stroke-width="4" stroke-dasharray="16 11"/>' + T(500, 842, 56, "あなたが赤丸を", "Zen") + T(500, 918, 56, "つけた1台は？", "Zen") + T(1430, 842, 48, "登録は", "Zen") + T(1430, 914, 48, "無料の請求券です", "Zen")
def save(body, out): shot(svg(W, H, body), W, H, out); return out
if __name__ == "__main__":
    from build_brand import L, pp
    O = pathlib.Path("E:/YouTube/video-factory-showa/brand/video_elements"); PH = pathlib.Path("E:/YouTube/video-factory-showa/episodes/v01_guitars/photos")
    A = {"card": card("lp", "エレキギター", "1972年", "国産レスポールタイプ", "EG-360", "36,000", "同じ年の大卒初任給 52,700円とくらべて", "給料の約7割") + L(1425, 634, 300, 104, 13, 12, tilt=-.02),
         "photo": photo(PH / "egf1200.jpg", "グレコ EGF-1200（1980年）", "写真：Juni41 / Public domain"), "bars": bars([("大卒の初任給", 52700, AMB), ("グレコ EG-360", 36000, TEAL), ("ギブソン（一例）", 160000, GRY)], "1972年ごろ", .0074),
         "counter": counter(1, ["ギターの値段", "名前の値段", "つい最近"]) + L(400, 545, 250, 176, 16, 5), "chapter": chapter("$100", "名前の値段", "六"), "coupon": coupon() + L(960, 498, 390, 122, 15, 5, tilt=-.05), "end_screen": end() + pp(pen.underline(290, 948, 710, 944, 11, 3))}
    for k, v in A.items(): save(v, O / f"{k}.png")
    close(); S = Image.new("RGB", (1930, 4 * 546), "#333")
    for i, k in enumerate(A): S.paste(Image.open(O / f"{k}.png").convert("RGB").resize((950, 534), Image.LANCZOS), (i % 2 * 960 + 5, i // 2 * 546 + 5))
    S.save(O / "_overview.jpg", quality=88)
