"""Порожні сторінки: python blank.py <епізод> [файл]. Скільки секунд поспіль у кадрі майже нічого немає (шапка сторінки не рахується)."""
import sys, subprocess, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
E = pathlib.Path(sys.argv[1]).resolve(); f = E / (sys.argv[2] if len(sys.argv) > 2 else "video_final.mp4"); W, H, R = 320, 180, 5; LIM = float(sys.argv[3]) if len(sys.argv) > 3 else .012
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"fps={R},scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
A = np.frombuffer(raw, np.uint8).reshape(-1, H, W)[:, 26:].astype(np.int16)
d = ((abs(np.diff(A, axis=2))[:, :-1] > 22) | (abs(np.diff(A, axis=1))[:, :, :-1] > 22)).mean((1, 2)); b = d < LIM
np.save(E / '_seg/_dens.npy', d); import montage as M; s = M.Ep(E); T = [o["t0"] for o in s.shots] if "t0" in s.shots[0] else None; i = 0; tot = 0
while i < len(b):
    j = i
    while j < len(b) and b[j]: j += 1
    if j - i >= R * .8:
        t = i / R; tot += (j - i) / R; k = max((n for n, x in enumerate(T) if x <= t + .4), default=0) if T else -1
        print(f"{int(t // 60)}:{t % 60:04.1f} {(j - i) / R:.1f} с", *( [s.shots[k]["i"], s.shots[k]["line"], s.shots[k]["k"]] if T else []))
    i = max(j, i + 1)
print(f"порожньо разом {tot:.0f} с")
