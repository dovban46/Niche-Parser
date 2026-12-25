"""Уся графіка каналу «あの頃カタログ» одним запуском (без ШІ-картинок і витрат):  python build_brand.py [avatar|logo|banner|mark|end|cards|all]"""
import sys, pathlib; R = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(R.parent / "app"))
from web import shot, close
import pen, goods
from goods import DEFS, INK, PAPER, P2, AMB, TEAL, GRY, WH
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
RED = "#D62018"; NAME1, NAME2 = "あの頃", "カタログ"; TAG = "カタログに赤丸をつけた、あの一台の物語。"
def L(cx, cy, rx, ry, w, seed, **k): return f'<path d="{pen.svg(pen.loop(cx, cy, rx, ry, w, seed, **k))}" fill="{RED}" fill-rule="nonzero" style="mix-blend-mode:multiply"/>'
def pp(polys): return f'<path d="{pen.svg(polys)}" fill="{RED}" fill-rule="nonzero" style="mix-blend-mode:multiply"/>'
def T(x, y, s, t, f="Dela", c=INK, a="middle", ls=0, e=""): return f'<text x="{x}" y="{y}" font-family="{f}" font-size="{s}" fill="{c}" text-anchor="{a}" letter-spacing="{ls}" {e}>{t}</text>'
def svg(w, h, b, bg="transparent"): return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="background:{bg};display:block">{DEFS}{b}</svg>'
def paper(path, amount=5.0, seed=1):
    """Ледь помітне зерно паперу, щоб світле тло не було «комп'ютерним»."""
    im = Image.open(path).convert("RGB"); a = np.asarray(im, float); h, w = a.shape[:2]; r = np.random.default_rng(seed)
    n = r.normal(0, 1, (h, w)); m = np.asarray(Image.fromarray(((r.random((h // 6 + 1, w // 6 + 1))) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255 - .5
    Image.fromarray((a + (n * .6 + m * .8)[..., None] * amount * .55).clip(0, 255).astype("uint8")).save(path)
def circ(im, s, bg):
    im = im.convert("RGB").resize((s, s), Image.LANCZOS); m = Image.new("L", (s * 4, s * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, s * 4, s * 4], fill=255); o = Image.new("RGB", (s, s), bg); o.paste(im, (0, 0), m.resize((s, s), Image.LANCZOS)); return o
# ---------------------------------------------------------------- аватар
def face(): return f'<g transform="rotate(-5 400 400)">{T(390, 392, 198, NAME1, ls=-13)}<rect x="170" y="446" width="460" height="120" fill="{INK}"/>{T(404, 541, 97, NAME2, c=PAPER, ls=10)}</g>' + L(400, 400, 362, 350, 40, 8)
def compact(): return f'<g transform="rotate(-4 400 400)">{T(394, 392, 288, "あの", ls=-14)}{T(404, 674, 288, "頃")}</g>' + L(400, 398, 354, 350, 44, 4, drift=.09)
def avatar():
    O = R / "logo"; shot(svg(800, 800, face(), PAPER), 800, 800, O / "avatar_800.png"); paper(O / "avatar_800.png", 3)
    shot(svg(800, 800, compact(), PAPER), 800, 800, O / "avatar_short_800.png"); Image.open(O / "avatar_short_800.png").convert("RGB").resize((256, 256), Image.LANCZOS).save(O / "favicon_256.png")
    a = Image.open(O / "avatar_800.png"); W = Image.new("RGB", (860, 420), "#0f0f0f"); ImageDraw.Draw(W).rectangle([430, 0, 860, 420], fill="#fff")
    for X, bg in ((0, "#0f0f0f"), (430, "#fff")):
        W.paste(circ(a, 230, bg), (X + 20, 20)); x = X + 20
        for s in (98, 72, 48, 36, 24): W.paste(circ(a, s, bg), (x, 280)); x += s + 18
    W.save(O / "preview_avatar_sizes.png")
# ---------------------------------------------------------------- горизонтальне лого
def word(c1=INK, c2=PAPER, box=INK, loop=True): return (L(212, 118, 222, 106, 18, 4, tilt=-.04) if loop else "") + T(207, 164, 132, NAME1, c=c1, ls=-9) + f'<rect x="444" y="54" width="444" height="130" fill="{box}"/>' + T(668, 156, 98, NAME2, c=c2, ls=4)
def logo():
    O = R / "logo"; shot(svg(900, 240, word()), 900, 240, O / "logo_horizontal_for_light.png", True, 2); shot(svg(900, 240, word(PAPER, INK, PAPER).replace("mix-blend-mode:multiply", "")), 900, 240, O / "logo_horizontal_for_dark.png", True, 2)
def mark():
    """Водяний знак 150×150 (Studio → Налаштування каналу → Брендинг)."""
    O = R / "logo"; m = f'<circle cx="400" cy="400" r="398" fill="{PAPER}"/>' + compact(); shot(f'<svg width="150" height="150" viewBox="0 0 800 800">{DEFS}{m}</svg>', 150, 150, O / "watermark_150.png", True)
# ---------------------------------------------------------------- банер
ITEMS = [("guitar", "エレキギター", "G-60", "60,000"), ("boombox", "ステレオラジカセ", "R-398", "39,800"), ("moto", "オートバイ", "M-298", "298,000"), ("camera", "一眼レフ", "C-50", "50,000"), ("robot", "合体ロボット", "T-14", "1,400"), ("pc", "マイコン", "P-168", "168,000"), ("compo", "システムコンポ", "S-128", "128,000"), ("walkman", "ヘッドホンステレオ", "H-33", "33,000"), ("watch", "デジタル腕時計", "W-98", "9,800"), ("speaker", "三ウェイスピーカー", "SP-598", "59,800"), ("tape", "カセットテープ", "A-60", "600"), ("lcd", "液晶ゲーム", "L-58", "5,800")]
I = {k: (n, m, p) for k, n, m, p in ITEMS}
def cell(k, x, y, w, h, no, scale=None):
    n, m, p = I[k]; s = scale or min((w - 40) / 400, (h - 118) / 300); gx = x + (w - 400 * s) / 2; gy = y + 26 + (h - 118 - 300 * s) / 2
    b = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{INK}" stroke-width="2" opacity=".55"/><circle cx="{x + 24}" cy="{y + 24}" r="14" fill="{INK}"/>' + T(x + 24, y + 30, 17, no, "Oswald", PAPER, e='font-weight="700"') + goods.svg(k, gx, gy, s)
    return b + T(x + 16, y + h - 46, 19, n, "Zen", a="start") + T(x + 16, y + h - 17, 22, m, "Oswald", a="start", e='font-weight="700"', ls=1) + T(x + w - 14, y + h - 18, 30, "¥" + p, "Oswald", a="end", e='font-weight="700"')
def banner():
    W, H, b = 2560, 1440, ""
    b += f'<rect width="{W}" height="{H}" fill="{PAPER}"/>'
    top = [("boombox", 0), ("moto", 1), ("camera", 2), ("compo", 3), ("robot", 4), ("pc", 5)]; bot = [("speaker", 0), ("walkman", 1), ("guitar", 2), ("watch", 3), ("tape", 4), ("lcd", 5)]
    cw, gap = 400, 16; x0 = (W - 6 * cw - 5 * gap) / 2
    for r, (row, y) in enumerate(((top, 96), (bot, 1010))):
        for k, i in row: b += cell(k, x0 + i * (cw + gap), y, cw, 334, str(r * 6 + i + 1))
    b += T(x0, 66, 26, "総合カタログ", "Zen", a="start", ls=6) + T(W - x0, 66, 24, "1960 – 1990s", "Oswald", a="end", ls=3) + f'<line x1="{x0}" y1="80" x2="{W - x0}" y2="80" stroke="{INK}" stroke-width="3"/>'
    b += T(x0, 1392, 20, "型番の数字は、値段でした。", "Zen", a="start", ls=3) + T(W - x0, 1392, 20, "あの頃カタログ", "Zen", a="end", ls=3) + f'<line x1="{x0}" y1="1362" x2="{W - x0}" y2="1362" stroke="{INK}" stroke-width="3"/>'
    # середня смуга: видно на комп'ютері (2560×423), на телефоні лише центр 1546×423
    y = 460; h = 520; b += f'<rect x="0" y="{y}" width="{W}" height="{h}" fill="#FFFCF3"/><line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{INK}" stroke-width="6"/><line x1="0" y1="{y + h}" x2="{W}" y2="{y + h}" stroke="{INK}" stroke-width="6"/>' + "".join(f'<line x1="0" y1="{v}" x2="{W}" y2="{v}" stroke="{INK}" stroke-width="{t}"/>' for v, t in ((519, 4), (527, 1.6), (912, 1.6), (920, 4)))
    b += f'<g transform="translate(540 556) scale(1.0)">{word()}</g>' + T(556, 862, 44, TAG, "Zen", a="start", ls=-.6)
    b += goods.svg("guitar", 1572, 574, 1.02) + goods.svg("boombox", 60, 590, .92) + goods.svg("moto", 2098, 580, .98)
    b += L(1770, 718, 258, 166, 15, 21, tilt=-.16) + T(1690, 648, 62, "これ！", "Yusei", RED, e='transform="rotate(-13 1690 648)"')
    shot(svg(W, H, b), W, H, R / "banner/banner_2560x1440.png"); paper(R / "banner/banner_2560x1440.png", 3)
    im = Image.open(R / "banner/banner_2560x1440.png"); P_ = R / "banner"
    im.crop((507, 508, 2053, 931)).save(P_ / "preview_phone_1546x423.png"); im.crop((0, 508, 2560, 931)).resize((1920, 317), Image.LANCZOS).save(P_ / "preview_pc.png"); im.resize((1280, 720), Image.LANCZOS).save(P_ / "preview_tv.png"); im.convert("RGB").save(P_ / "banner_2560x1440.jpg", quality=93)
def mock():
    """Макет сторінки каналу: комп'ютер і телефон. Лише для оцінки, не для завантаження."""
    f = lambda p: (R / p).resolve().as_uri(); th = "".join(f'<div style="width:{{w}}px"><div style="height:{{h}}px;border-radius:12px;background:#ddd url({f("thumbnails/" + n)}) center/cover"></div><div style="font:600 14px Noto;margin-top:8px;line-height:1.4">{t}</div><div style="font:400 12px Noto;color:#666;margin-top:3px">3.2万 回視聴・2 日前</div></div>' for n, t in THUMBS)
    d = lambda W, ban, av, pad: f'<div style="font-family:Noto;padding:0 {pad}px"><img src="{f(ban)}" style="width:100%;border-radius:14px;display:block"><div style="display:flex;gap:20px;margin-top:18px;align-items:center"><img src="{f("logo/avatar_800.png")}" style="width:{av}px;height:{av}px;border-radius:50%"><div><div style="font-weight:800;font-size:{av * .23:.0f}px">あの頃カタログ</div><div style="font-size:{max(12, av * .095):.0f}px;color:#333;margin-top:4px"><b>@anokorocatalog</b>・チャンネル登録者数 1.2万人・8 本の動画</div><div style="font-size:{max(12, av * .095):.0f}px;color:#666;margin-top:5px;max-width:{W * .55:.0f}px">{SHORT[:62]}…さらに表示</div><div style="margin-top:9px;display:inline-block;background:#0f0f0f;color:#fff;border-radius:99px;padding:8px 18px;font-size:13px;font-weight:700">チャンネル登録</div></div></div></div>'
    h1 = d(1400, "banner/preview_pc.png", 150, 60) + '<div style="display:flex;gap:16px;padding:26px 60px;font-family:Noto">' + th.replace("{w}", "308").replace("{h}", "173") + "</div>"
    shot(f'<div style="background:#fff;width:1400px;height:760px;padding-top:20px">{h1}</div>', 1400, 760, R / "_work/mock_pc.png")
    shot(f'<div style="background:#fff;width:412px;height:760px;overflow:hidden;font-family:Noto"><img src="{f("banner/preview_phone_1546x423.png")}" style="width:396px;margin:8px;border-radius:12px;display:block"><div style="display:flex;gap:14px;padding:6px 14px;align-items:center"><img src="{f("logo/avatar_800.png")}" style="width:72px;height:72px;border-radius:50%"><div><div style="font-weight:800;font-size:22px">あの頃カタログ</div><div style="font-size:12px;color:#555">@anokorocatalog<br>登録者数 1.2万人・8 本の動画</div></div></div><div style="font-size:12.5px;color:#555;padding:4px 14px;line-height:1.5">{SHORT[:48]}…さらに表示</div><div style="margin:8px 14px;background:#0f0f0f;color:#fff;border-radius:99px;padding:10px;font-size:14px;font-weight:700;text-align:center">チャンネル登録</div><div style="padding:8px 0">' + "".join(f'<div style="height:232px;background:#ddd url({f("thumbnails/" + n)}) center/cover"></div>' for n, t in THUMBS[:1]) + "</div></div>", 412, 760, R / "_work/mock_phone.png")
THUMBS = [("s1.jpg", "作例"), ("s2.jpg", "作例"), ("s3.jpg", "作例"), ("s4.jpg", "作例")]
SHORT = "カタログを、穴が開くほど眺めたことはありませんか。エレキギター、オートバイ、ラジカセ、コンポ、カメラ、マイコン、合体ロボット。"
if __name__ == "__main__":
    for n in (sys.argv[1:] or ["all"]):
        for f in ([avatar, logo, mark, banner] if n == "all" else [globals()[n]]): f(); print("готово:", f.__name__)
    close()
