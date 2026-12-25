"""Червона ручка каналу «あの頃カタログ»: коло, підкреслення, стрілка, хрестик від руки.
Одна й та сама ручка малює на лого, банері, обкладинках і у відео (там параметр q = 0..1 показує, скільки вже намальовано).

    poly = loop(cx, cy, rx, ry, seed=3, q=1.0)      → список точок контуру (товстий штрих зі змінним натиском)
    svg(poly)                                        → рядок d для <path>
    paint(img, poly, color, alpha)                   → малює на PIL-картинці як чорнило (множення: друк під ручкою видно)
"""
import math
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw

RED = (214, 32, 24)


def _noise(seed, n=5):
    r = random.Random(seed)
    W = [(k, r.uniform(-1, 1) / k ** 0.8, r.uniform(0, 6.28)) for k in range(1, n + 1)]
    return lambda t: sum(a * math.sin(k * 2 * math.pi * t + p) for k, a, p in W)


def stroke(P, w, seed=0, taper=(.05, .10), rough=.05):
    """Контур штриха навколо лінії P (масив n×2) зі змінним натиском."""
    P = np.asarray(P, float)
    if len(P) < 3:
        return []
    d = np.gradient(P, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1) / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
    t = np.linspace(0, 1, len(P))
    f, g = _noise(seed + 11, 4), _noise(seed + 29, 9)
    press = np.array([1 + .16 * f(x) for x in t])
    a, b = taper
    env = np.minimum(1, np.minimum((t / max(a, 1e-6)) ** .55 if a else 1, ((1 - t) / max(b, 1e-6)) ** .6 if b else 1))
    r = np.array([1 + rough * g(x * 3) for x in t])
    h = (w / 2 * press * np.maximum(env, .12) * r)[:, None]
    return np.concatenate([P + n * h, (P - n * h)[::-1]]).tolist()


def loop_line(cx, cy, rx, ry, seed=0, turns=1.16, start=-2.25, drift=.075, wob=.022, n=260, cw=True, tilt=0.0):
    """Лінія кола від руки: починається зверху зліва, трохи не сходиться, кінець вилітає назовні."""
    f, g = _noise(seed, 4), _noise(seed + 7, 4)
    out = []
    for i in range(n):
        t = i / (n - 1)
        a = start + (1 if cw else -1) * 2 * math.pi * turns * t
        k = 1 + wob * f(t) - drift * .5 + drift * t ** 1.6
        tail = max(0, t - .93) / .07
        k += .055 * tail ** 1.5
        x, y = rx * k * math.cos(a), ry * (k + wob * .6 * g(t)) * math.sin(a)
        out.append((cx + x * math.cos(tilt) - y * math.sin(tilt), cy + x * math.sin(tilt) + y * math.cos(tilt)))
    return out


def cut(P, q):
    """Частина лінії, яку вже намальовано (0..1), для анімації."""
    return P[:max(3, int(round(len(P) * max(0, min(1, q)))))]


def loop(cx, cy, rx, ry, w=None, seed=0, q=1.0, **k):
    w = w or max(4, .055 * (rx + ry) / 2)
    return stroke(cut(loop_line(cx, cy, rx, ry, seed, **k), q), w, seed)


def line_pts(x0, y0, x1, y1, seed=0, bow=.02, n=80):
    f = _noise(seed + 3, 3)
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    return [(x0 + (x1 - x0) * t + nx * L * (bow * math.sin(math.pi * t) + .006 * f(t)), y0 + (y1 - y0) * t + ny * L * (bow * math.sin(math.pi * t) + .006 * f(t))) for t in np.linspace(0, 1, n)]


def underline(x0, y0, x1, y1, w=10, seed=0, q=1.0, double=False):
    A = [stroke(cut(line_pts(x0, y0, x1, y1, seed), min(1, q * (2 if double else 1))), w, seed)]
    if double and q > .5:
        A.append(stroke(cut(line_pts(x0 + (x1 - x0) * .06, y0 + w * 1.9, x1 - (x1 - x0) * .10, y1 + w * 1.7, seed + 5), (q - .5) * 2), w * .85, seed + 5))
    return A


def arrow(x0, y0, x1, y1, w=10, seed=0, q=1.0, bow=.16, head=.22):
    """Стрілка від (x0,y0) до (x1,y1): дуга і два короткі штрихи наконечника."""
    P = line_pts(x0, y0, x1, y1, seed, bow)
    A = [stroke(cut(P, min(1, q / .7)), w, seed, taper=(.05, .02))]
    if q > .7:
        L = math.hypot(x1 - x0, y1 - y0)
        ang = math.atan2(P[-1][1] - P[-8][1], P[-1][0] - P[-8][0])
        for j, s in enumerate((2.55, -2.55)):
            p = min(1, max(0, (q - .7 - .15 * j) / .15))
            if p > 0:
                e = (x1 + L * head * math.cos(ang + s), y1 + L * head * math.sin(ang + s))
                A.append(stroke(cut(line_pts(x1, y1, *e, seed + j, .03, 30), p), w * .95, seed + j, taper=(.02, .12)))
    return A


def cross(cx, cy, r, w=12, seed=0, q=1.0):
    A = [stroke(cut(line_pts(cx - r, cy - r * .9, cx + r, cy + r * .95, seed, .03), min(1, q * 2)), w, seed)]
    if q > .5:
        A.append(stroke(cut(line_pts(cx + r * .95, cy - r, cx - r * .95, cy + r, seed + 2, -.03), q * 2 - 1), w, seed + 2))
    return A


def svg(polys):
    if polys and isinstance(polys[0][0], (int, float)):
        polys = [polys]
    return " ".join("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in p) + "Z" for p in polys if p)


def mask(size, polys, ss=3):
    """Маска штриха з гладкими краями."""
    if polys and isinstance(polys[0][0], (int, float)):
        polys = [polys]
    m = Image.new("L", (size[0] * ss, size[1] * ss), 0)
    d = ImageDraw.Draw(m)
    for p in polys:
        if len(p) < 6:
            continue
        # штрих перетинає сам себе, тому малюємо його чотирикутниками, а не одним контуром
        n = len(p) // 2
        A, B = p[:n], p[n:][::-1]
        for i in range(n - 1):
            d.polygon([(x * ss, y * ss) for x, y in (A[i], A[i + 1], B[i + 1], B[i])], fill=255)
    return m.resize(size, Image.LANCZOS)


def paint(img, polys, color=RED, alpha=.94, dry=.10, seed=0):
    """Чорнило: множиться на папір, тому друк під ручкою лишається видимим; dry — легка сухість фломастера."""
    base = img.convert("RGB")
    m = mask(base.size, polys)
    if dry:
        rng = np.random.default_rng(seed)
        h, w = base.size[1], base.size[0]
        g = np.asarray(Image.fromarray((rng.random((h // 3 + 1, w // 3 + 1)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
        m = Image.fromarray((np.asarray(m, float) * (1 - dry * g)).clip(0, 255).astype("uint8"))
    ink = ImageChops.multiply(base, Image.new("RGB", base.size, tuple(min(255, int(c * 1.04 + 6)) for c in color)))
    solid = Image.blend(ink, Image.new("RGB", base.size, color), .55)
    return Image.composite(solid, base, m.point(lambda v: int(v * alpha)))


if __name__ == "__main__":
    im = Image.new("RGB", (1200, 700), "#FBF6EA")
    d = ImageDraw.Draw(im)
    for i in range(6):
        x, y = 200 + (i % 3) * 400, 180 + (i // 3) * 340
        d.rectangle([x - 90, y - 60, x + 90, y + 60], fill="#1E1A17")
        im = paint(im, loop(x, y, 150, 110, seed=i * 5 + 1, q=[1, 1, .6, 1, 1, .3][i]), seed=i)
        d = ImageDraw.Draw(im)
    im.save("../brand/_work/pen_test.png")
