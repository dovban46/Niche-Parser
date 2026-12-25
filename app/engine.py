"""Рушій кадру: шари → камера → відео. Сцена (dict): base (png|jpg), items, cam [(t,z,x,y)…], sec, depth, fx.
Елементи: img (png, t, mode, dur, out, mv) · pen (fn, t, dur) · num (t, dur, v0, v1, x, y, size, fmt, font, color, a) · wipe (png, t, dur, axis) · dim (t, dur, x, y, rx, ry)."""
import subprocess, math, pathlib, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, SS = 1920, 1080, 30, 1.25; BW, BH = int(W * SS), int(H * SS); RED = np.array((24, 32, 214), np.float32); FD = pathlib.Path(__file__).resolve().parents[1] / "brand/fonts"
cl = lambda x, a=0., b=1.: max(a, min(b, x)); ease = lambda x: x * x * (3 - 2 * x); out3 = lambda x: 1 - (1 - x) ** 3
back = lambda x: 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2
FONT = {"Oswald": "Oswald-VF.ttf", "Zen": "ZenKakuGothicNew-Black.ttf", "Dela": "DelaGothicOne-Regular.ttf", "Yusei": "YuseiMagic-Regular.ttf"}
@functools.lru_cache(64)
def font(n, s):
    f = ImageFont.truetype(str(FD / FONT[n]), s)
    if n == "Oswald": f.set_variation_by_axes([700])
    return f
@functools.lru_cache(24)
def rgba(p):
    a = cv2.imread(str(p), cv2.IMREAD_UNCHANGED); ys, xs = np.where(a[..., 3] > 0)
    if not len(ys): return None
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; return a[y0:y1, x0:x1], x0, y0
@functools.lru_cache(6)
def base_of(p):
    a = cv2.imread(str(p), cv2.IMREAD_COLOR); h, w = a.shape[:2]
    if (w, h) == (BW, BH): return a
    k = max(BW / w, BH / h); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4 if k > 1 else cv2.INTER_AREA); y, x = (a.shape[0] - BH) // 2, (a.shape[1] - BW) // 2; return a[y:y + BH, x:x + BW].copy()
def blend(im, ov, x, y, a=1.0):
    h, w = ov.shape[:2]; x, y = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(0, x), max(0, y), min(BW, x + w), min(BH, y + h)
    if x0 >= x1 or y0 >= y1: return
    o = ov[y0 - y:y1 - y, x0 - x:x1 - x]; r = im[y0:y1, x0:x1]; al = o[..., 3:].astype(np.float32) * (a / 255); r[:] = (r * (1 - al) + o[..., :3] * al).astype(np.uint8)
def ink(im, polys):
    if polys and isinstance(polys[0][0], (int, float)): polys = [polys]
    P = [np.round(np.asarray(p) * SS * 16).astype(np.int32) for p in polys if len(p) > 5]
    if not P: return
    al = np.concatenate(P) / 16; x0, y0 = np.maximum(np.floor(al.min(0)).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(al.max(0)).astype(int) + 3, (BW, BH))
    if x0 >= x1 or y0 >= y1: return
    m = np.zeros((y1 - y0, x1 - x0), np.uint8)
    for p in P:                                                   # чотирикутниками: штрих перетинає сам себе
        q = p - np.array([x0 * 16, y0 * 16]); n = len(q) // 2; A, B = q[:n], q[n:][::-1]
        for i in range(n - 1): cv2.fillConvexPoly(m, np.array([A[i], A[i + 1], B[i + 1], B[i]]), 255, cv2.LINE_AA, 4)
    r = im[y0:y1, x0:x1].astype(np.float32); a = (m / 255 * .94)[..., None].astype(np.float32); im[y0:y1, x0:x1] = (r * (1 - a) + (r * RED / 255 * .45 + RED * .55) * a).astype(np.uint8)
def text(im, s, x, y, size, fn="Oswald", color="#1E1A17", a="mm"):
    import re
    z = int(size * SS); R = [(r, font("Zen", int(z * .84)) if fn == "Oswald" and ord(r[0]) > 0x2E7F else font(fn, z)) for r in re.findall(r"[\u2E80-\uFFEF]+|[^\u2E80-\uFFEF]+", s)]; w = sum(f.getlength(r) for r, f in R); m = int(z * .3)      # цифри Oswald, 円/本 Zen
    t = Image.new("L", (int(w) + 2 * m, int(z * 1.7))); d = ImageDraw.Draw(t); u = m; base = int(z * 1.25)
    for r, f in R: d.text((u, base), r, font=f, fill=255, anchor="ls"); u += f.getlength(r)
    c = [int(color[i:i + 2], 16) for i in (5, 3, 1)]; h, W_ = t.size[1], t.size[0]; X = x * SS - m - (w / 2 if a[0] == "m" else w if a[0] == "r" else 0); Y = y * SS - base + (z * .41 if a[1] == "m" else 0); blend(im, np.dstack([np.full((h, W_, 3), c, np.uint8), np.asarray(t)]), X, Y)
def item(im, e, t):
    k, q = e["k"], cl((t - e["t"]) / max(e.get("dur", .35), 1e-3))
    if t < e["t"] or t > e.get("out", 1e9) + .25: return
    if k == "img":
        L = rgba(e["png"])
        if L is None: return
        o, x, y = L; m = e.get("mode", "up"); al = 1.0; f = out3(q); fade = 1 - cl((t - e["out"]) / .25) if "out" in e else 1
        if m == "fade": al = ease(q)
        elif m == "up": y += (1 - f) * 90 * SS; al = cl(q * 2.2)
        elif m == "drop": y -= (1 - back(q)) * (y + o.shape[0])
        elif m == "left": x += (1 - f) * (BW - x)
        elif m == "right": x -= (1 - f) * (x + o.shape[1])
        elif m == "stamp" and q < 1: s = 1 + (1 - ease(q)) * .55; h, w = o.shape[:2]; o = cv2.resize(o, None, fx=s, fy=s); x -= (o.shape[1] - w) / 2; y -= (o.shape[0] - h) / 2; al = cl(q * 2)
        if "mv" in e: dx, dy, t0, t1 = e["mv"]; z = ease(cl((t - t0) / max(t1 - t0, .01))); x += dx * SS * z; y += dy * SS * z
        if "swing" in e and t > e["t"]: x += 7 * SS * math.sin((t - e["t"]) * 2.1) * e["swing"]
        blend(im, o, x, y, al * fade)
    elif k == "pen" and q > .02: ink(im, e["fn"](ease(q)))
    elif k == "num":
        v = e["v0"] + (e["v1"] - e["v0"]) * out3(q); text(im, e["fmt"](v), e["x"], e["y"], e["size"], e.get("font", "Oswald"), e.get("color", "#1E1A17"), e.get("a", "mm"))
    elif k == "wipe":
        L = rgba(e["png"])
        if L is None: return
        o, x, y = L; z = ease(q); h, w = o.shape[:2]
        if e.get("axis", "x") == "x": o = o[:, :int(w * z)]
        elif e["axis"] == "up": n = int(h * z); o = o[h - n:]; y += h - n
        else: o = o[:int(h * z)]
        if o.size: blend(im, o, x, y)
    elif k == "dim":
        Y, X = np.ogrid[:BH, :BW]; d = ((X - e["x"] * SS) / (e["rx"] * SS)) ** 2 + ((Y - e["y"] * SS) / (e["ry"] * SS)) ** 2; g = 1 - np.clip((d - 1) * .7, 0, 1) * .5 * ease(q); im[:] = (im * g[..., None].astype(np.float32)).astype(np.uint8)
def busy(e): return max(e["t"] + e.get("dur", .35), e["mv"][3] if "mv" in e else 0) if "out" not in e and "swing" not in e else 1e9
def camera(cam, t):
    if t <= cam[0][0]: return cam[0][1:]
    for (t0, *a), (t1, *b) in zip(cam, cam[1:]):
        if t < t1: q = (t - t0) / max(t1 - t0, .01); q = .35 * q + .65 * ease(q); return tuple(u + (v - u) * q for u, v in zip(a, b))
    return cam[-1][1:]
def view(im, z, x, y, interp=cv2.INTER_LINEAR):
    hw, hh = BW / z / 2, BH / z / 2; cx, cy = cl(x * BW, hw, BW - hw), cl(y * BH, hh, BH - hh); k = z / SS
    return cv2.warpAffine(im, np.float32([[k, 0, W / 2 - k * cx], [0, k, H / 2 - k * cy]]), (W, H), flags=interp, borderMode=cv2.BORDER_REPLICATE)
def particles(im, kind, t, seed):
    r = np.random.default_rng(seed); n = {"dust": 46, "sparks": 70, "leaves": 14, "snow": 60}[kind]; P = r.random((n, 6))
    for a, b, c, d, e, f in P:
        if kind == "dust": x = (a + .03 * math.sin(t * .5 + f * 6)) * W; y = (b - t * .012 * (1 + c)) % 1 * H; s, col, al = 1.5 + 3 * d, (190, 225, 245), .25 + .35 * abs(math.sin(t * .8 + e * 6))
        elif kind == "sparks": life = (t * (.35 + .3 * c) + e) % 1; x = W * (.5 + (a - .5) * .5 + .08 * math.sin(life * 6 + f * 6)); y = H * (.78 - life * .8); s, col, al = 2 + 3 * d, (60, 165, 245), (1 - life) * .9
        elif kind == "snow": x = (a + .02 * math.sin(t + f * 6)) * W; y = (b + t * .05 * (1 + c)) % 1 * H; s, col, al = 2 + 4 * d, (250, 250, 250), .7
        else:
            x = (a + t * .05 + .03 * math.sin(t * 1.5 + f * 6)) % 1 * W; y = (b + t * .09 * (1 + c)) % 1 * H; p = cv2.ellipse2Poly((int(x), int(y)), (int(9 + 7 * d), 5), int(t * 90 + e * 360) % 360, 0, 360, 30); cv2.fillConvexPoly(im, p, (45, 154, 227) if f > .4 else (128, 124, 47), cv2.LINE_AA); continue
        x, y, q = int(x), int(y), int(s + 2)
        if q < x < W - q and q < y < H - q: g = im[y - q:y + q + 1, x - q:x + q + 1]; o = g.copy(); cv2.circle(o, (q, q), int(s), col, -1, cv2.LINE_AA); g[:] = cv2.addWeighted(o, al, g, 1 - al, 0)
class Scene:
    def __init__(s, d):
        s.d, s.sec, s.i = d, d["sec"], 0; s.cam = d.get("cam") or [(0, 1, .5, .5), (d["sec"], 1.06, .5, .5)]; s.items = sorted(d.get("items", []), key=lambda e: e.get("z", 0)); s.v = d.get("video")
        if s.v: s.cap = cv2.VideoCapture(s.v["file"]); s.vf = s.cap.get(5) or 25; s.cap.set(cv2.CAP_PROP_POS_FRAMES, int(s.v.get("start", 0) * s.vf)); s.vn, s.last = -1, None
        s.im = base_of(d["base"]).copy(); s.dep = None
        if d.get("depth") and pathlib.Path(d["depth"]).exists():
            g = cv2.resize(np.load(d["depth"]).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); s.dep = cv2.GaussianBlur(g, (0, 0), 6) - .5; s.X, s.Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    def vid(s, t):
        n = int(t * s.v.get("rate", 1) * s.vf)
        while s.vn < n:
            ok, f = s.cap.read()
            if not ok: break
            s.vn += 1; s.last = f
        x, y, w, h = [int(v * SS) for v in s.v["box"]]; f = s.last; k = max(w / f.shape[1], h / f.shape[0]); f = cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); a, b = (f.shape[0] - h) // 2, (f.shape[1] - w) // 2; return f[a:a + h, b:b + w], x, y, w, h
    def frame(s, t):
        t = float(t)
        while s.i < len(s.items) and t > busy(s.items[s.i]) and not s.v: item(s.im, s.items[s.i], t); s.i += 1      # готове вплавляємо в тло
        im = s.im if s.i >= len(s.items) and not s.v else s.im.copy()
        if s.v: f, x, y, w, h = s.vid(t); im[y:y + h, x:x + w] = f
        for e in s.items[s.i:]: item(im, e, t)
        z, x, y = camera(s.cam, t)
        if s.dep is not None:
            q = t / s.sec - .5; ax, ay = s.d.get("par", (26, 6)); hw, hh = BW / z / 2, BH / z / 2; cx, cy = cl(x * BW, hw + 20, BW - hw - 20), cl(y * BH, hh + 12, BH - hh - 12); k = SS / z
            zz = 1 - s.dep * .035 * (q + .5); o = cv2.remap(im, (s.X - W / 2) * k * zz + cx - s.dep * ax * 2 * q * SS, (s.Y - H / 2) * k * zz + cy - s.dep * ay * 2 * q * SS, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        else: o = view(im, z, x, y)
        if s.d.get("fx"): particles(o, s.d["fx"], t, s.d.get("seed", 1))
        return o
def flip(a, b, q):
    x = int(W * (1 - ease(q))); o = b.copy()
    if x > 4: o[:, :x] = cv2.resize(a, (x, H), interpolation=cv2.INTER_AREA)
    n = min(130, W - x)
    if n > 0: g = np.linspace(.5, 1, n)[None, :, None]; o[:, x:x + n] = (o[:, x:x + n] * g).astype(np.uint8)
    return o
def push(a, b, q): x = int(W * (1 - out3(q))); return np.concatenate([a[:, W - x:] if x else a[:, :0], b[:, :W - x]], 1) if 0 < x < W else (b if x <= 0 else a)
def render(d, out, prev=None, crf=17):
    """prev: сцена перед нею (для гортання). Кількість кадрів задає d['n']."""
    tr = d.get("tr"); last = None
    if tr and prev: p = Scene(prev); last = p.frame(prev["sec"])
    if d.get("tr") and prev and prev.get("items"): p = Scene(prev); [p.frame(t) for t in np.linspace(0, prev["sec"], 6)]; last = p.frame(prev["sec"])
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-g", "60", "-threads", "2", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", str(out)], stdin=subprocess.PIPE)
    s = Scene(d); nt = 10 if tr == "flip" else 7
    for i in range(d["n"]):
        f = s.frame(i / FPS)
        if last is not None and i < nt: f = (flip if tr == "flip" else push)(last, f, (i + 1) / nt)
        p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close(); return p.wait()
