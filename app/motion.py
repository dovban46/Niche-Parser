"""Рух для паперових сторінок: шари PNG + камера + червона ручка → ffmpeg.
   Scene(base, sec, cam=((zoom,x,y),(zoom,x,y)), pen=[(t0,t1,fn(q)->polys)], over=[(png RGBA, t0, dx, dy)], wipe=[(png, t0, t1)])"""
import sys, subprocess, numpy as np, cv2
W, H, FPS = 1920, 1080, 30; RED = (24, 32, 214)      # BGR
ease = lambda x: x * x * (3 - 2 * x)
out3 = lambda x: 1 - (1 - x) ** 3
clamp = lambda x: max(0.0, min(1.0, x))
def ink(img, polys):
    m = np.zeros((H, W), np.uint8)
    for p in polys:
        if len(p) > 2: cv2.fillPoly(m, [np.round(np.asarray(p) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    y, x = np.where(m > 0)
    if not len(y): return img
    s = np.s_[y.min():y.max() + 1, x.min():x.max() + 1]; a = (m[s].astype(np.float32) / 255 * .95)[..., None]; r = img[s].astype(np.float32)
    img = img.copy(); img[s] = (r * (1 - a) + r * np.array(RED, np.float32) / 255 * a).astype(np.uint8) if r.mean() > 90 else (r * (1 - a) + np.array(RED, np.float32) * a).astype(np.uint8); return img
def paste(img, ov, dx=0, dy=0, a=1.0):
    ov = cv2.warpAffine(ov, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H)) if dx or dy else ov
    ys, xs = np.where(ov[..., 3] > 0)
    if not len(ys): return img
    s = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; al = (ov[s][..., 3:].astype(np.float32) / 255 * a); img = img.copy(); img[s] = (img[s] * (1 - al) + ov[s][..., :3] * al).astype(np.uint8); return img
def norm(p): return p if p and isinstance(p[0][0], (list, tuple)) else [p]
def frame(s, t):
    im = s["base"]
    for png, t0, dx, dy in s.get("over", []):
        q = clamp((t - t0) / .32)
        if t >= t0: k = 1 - out3(q); im = paste(im, png, dx * k, dy * k)
    for png, t0, t1 in s.get("wipe", []):
        q = ease(clamp((t - t0) / (t1 - t0)))
        if q > 0: x = int(W * q); im = im.copy(); im[:, :x] = png[:, :x]
    for t0, t1, fn in s.get("pen", []):
        q = clamp((t - t0) / (t1 - t0))
        if q > .02: im = ink(im, norm(fn(ease(q))))
    (z0, x0, y0), (z1, x1, y1) = s.get("cam", ((1, .5, .5), (1.05, .5, .5))); q = ease(t / s["sec"]) if s.get("ease", 1) else t / s["sec"]
    z, x, y = z0 + (z1 - z0) * q, (x0 + (x1 - x0) * q) * W, (y0 + (y1 - y0) * q) * H
    hw, hh = W / z / 2, H / z / 2; x, y = min(max(x, hw), W - hw), min(max(y, hh), H - hh)
    return cv2.warpAffine(im, np.float32([[z, 0, W / 2 - z * x], [0, z, H / 2 - z * y]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def flip(a, b, q):
    """сторінка гортається справа наліво"""
    x = int(W * (1 - ease(q))); o = b.copy(); w = max(1, x)
    if x > 4: o[:, :x] = cv2.resize(a, (w, H), interpolation=cv2.INTER_AREA) if q > .02 else a[:, :x]
    n = min(120, W - x)
    if n > 0 and x < W: g = np.linspace(.55, 1, n)[None, :, None]; o[:, x:x + n] = (o[:, x:x + n] * g).astype(np.uint8)
    return o
def render(S, out, crf=18):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    last = None; n = 0
    for s in S:
        N = round(s["sec"] * FPS); fl = 11 if s.get("flip") and last is not None else 0
        for i in range(N):
            f = frame(s, i / FPS); f = flip(last, f, (i + 1) / fl) if i < fl else f; p.stdin.write(f.tobytes()); n += 1
        last = f
    p.stdin.close(); p.wait(); return n / FPS
rd = lambda f: cv2.imread(str(f), cv2.IMREAD_UNCHANGED)
bgr = lambda f: cv2.imread(str(f), cv2.IMREAD_COLOR)
