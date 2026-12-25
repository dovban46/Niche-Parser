"""Звук: голос (master.wav) + музика під главами з приглушенням під голосом + тихі звуки паперу й ручки → −14 LUFS."""
import subprocess, json, pathlib, re, numpy as np
SR = 48000; R = pathlib.Path(__file__).resolve().parents[1]; FX = pathlib.Path("E:/YouTube/video-factory-taboo/storage/sfx_library"); _c = {}
def load(f, ch=1):
    k = (str(f), ch)
    if k not in _c: _c[k] = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
    return _c[k]
MAP = dict(drop=("x_swipe_paper", .20), stamp=("x_thud", .16), tag=("x_swipe_paper", .28), pen=("quill_scratch", .16), tick=("x_tick", .10), num=("x_ping_up", .05), flip=("page_turn", .30), push=("x_swish", .12))
def add(A, x, t, v):
    i = int(t * SR); n = min(len(x), len(A) - i)
    if 0 <= i and n > 0: A[i:i + n] += x[:n] * v
def make(ep, S, D, a, b, out):
    n = int((b - a) * SR); v = load(ep.E / "audio/master.wav")[int(a * SR):int(b * SR)]; voice = np.zeros((n, 1), np.float32); voice[:len(v[:n])] = v[:n]; fx = np.zeros((n, 1), np.float32); last = -9
    for o, d in zip(S, D):
        t0 = o["f0"] / 30 - a; ev = [(d["tr"], 0)] if d.get("tr") in ("flip", "push") else []
        for e in d["items"]:
            k = e.get("snd") or (e["k"] if e["k"] in ("pen", "num") else e.get("mode")); ev += [(k, e["t"])] if k in MAP and e["t"] < d["sec"] else []
        for k, t in sorted(ev, key=lambda z: z[1]):
            if t0 + t - last < .16 and k != "flip": continue
            f, g = MAP[k]; x = load(FX / f"{f}.mp3"); x = x[int(np.argmax(np.abs(x) > .02)):]; m = int(.9 * SR) if k == "pen" else len(x); x = x[:m].copy(); fd = min(len(x), int(.08 * SR)); x[-fd:] *= np.linspace(1, 0, fd)[:, None]; add(fx, x / max(.05, np.abs(x).max()), t0 + t, g); last = t0 + t
    mus = np.zeros((n, 2), np.float32); M = getattr(ep.p, "MUSIC", []); T = [(ep.T[l - 1]["start"] - .6 if l > 1 else 0., f, g) for l, f, g in M] + [(ep.shots[-1]["t1"], None, 0)]
    for (t, f, g), (t2, *_) in zip(T, T[1:]):
        x = load(R / "library/music" / f, 2); r = np.sqrt((x ** 2).mean()); L = int((t2 - t + 1.0) * SR); y = np.zeros((L, 2), np.float32); i = 0; X_ = int(3 * SR)
        while i < L:                                               # зациклення з 3-секундним перетіканням
            z = x[int(.0 * SR):].copy(); z[:X_ if i else 1] *= np.linspace(0, 1, X_ if i else 1)[:, None]; z[-X_:] *= np.linspace(1, 0, X_)[:, None]; k = min(len(z), L - i); y[i:i + k] += z[:k]; i += len(z) - X_
        fi, fo = int(1.2 * SR), int(1.8 * SR); y[:fi] *= np.linspace(0, 1, fi)[:, None]; y[-fo:] *= np.linspace(1, 0, fo)[:, None]; s0 = int((t - a) * SR); u0, u1 = max(0, s0), min(n, s0 + L)
        if u1 > u0: mus[u0:u1] += y[u0 - s0:u1 - s0] * (.028 / r * g)
    w = int(.02 * SR); env = np.sqrt(np.convolve(voice[:, 0] ** 2, np.ones(w * 10) / (w * 10), "same")[::w]); duck = np.where(env > .012, 1., 0.); k = np.ones(35) / 35; duck = np.convolve(np.convolve(np.maximum.reduce([np.roll(duck, i) for i in range(-8, 9)]), k, "same"), np.ones(9) / 9, "same"); duck = np.interp(np.arange(n), np.arange(len(duck)) * w, duck); mus *= (1.9 - 1.15 * duck)[:, None].astype(np.float32)
    x = np.repeat(voice + fx, 2, 1) + mus; raw = str(out) + ".raw.wav"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", raw], input=x.tobytes(), check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", raw, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8").stderr; I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); g = -14 - I
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=false", "-ar", str(SR), "-c:a", "pcm_s16le", str(out)], check=True); pathlib.Path(raw).unlink(); print(f"звук: було {I:.1f} LUFS, підсилення {g:+.1f} дБ")
