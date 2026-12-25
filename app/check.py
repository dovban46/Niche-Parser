"""Перевірка готового відео без перегляду: python check.py <епізод> [файл]. Тривалість, звук, чорні й завмерлі місця, збіг голосу, заглушки."""
import sys, re, json, subprocess, pathlib, numpy as np
from concurrent.futures import ThreadPoolExecutor
E = pathlib.Path(sys.argv[1]).resolve(); V = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else E / "video_final.mp4"; run = lambda *a: subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="ignore")
P = json.loads(run("ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,width,height,r_frame_rate,duration,nb_frames", "-of", "json", str(V)).stdout); D = float(P["format"]["duration"]); T = json.loads((E / "audio/timing.json").read_text(encoding="utf-8")); print("тривалість", round(D, 2), "| голос", round(T["duration"], 2), "| розмір МБ", int(P["format"]["size"]) >> 20); print([{k: s.get(k) for k in ("codec_type", "width", "height", "r_frame_rate", "duration", "nb_frames")} for s in P["streams"]])
def scan(i, n=4): a = D * i / n; return run("ffmpeg", "-hide_banner", "-nostats", "-threads", "2", "-ss", str(a), "-t", str(D / n), "-i", str(V), "-an", "-vf", "fps=6,scale=480:-1,blackdetect=d=0.3:pix_th=0.08,freezedetect=n=0.0004:d=4", "-f", "null", "-").stderr, a
def loud(_): return run("ffmpeg", "-hide_banner", "-nostats", "-i", str(V), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-").stderr
def sync(_):
    f = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", "4000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32); a, b = f(V), f(E / "audio/master.wav"); O = []
    for t in np.linspace(30, T["duration"] - 40, 6):
        i = int(t * 4000); x, y = a[i - 2000:i + 42000], b[i:i + 40000]; c = np.correlate(x, y, "valid") if len(x) < 1 else np.fft.irfft(np.fft.rfft(x, 1 << 17) * np.conj(np.fft.rfft(y, 1 << 17))); O.append(round((int(np.argmax(c[:4000])) - 2000) / 4, 1))
    return O
with ThreadPoolExecutor(6) as ex: S = [ex.submit(scan, i) for i in range(4)]; L, Y = ex.submit(loud, 0), ex.submit(sync, 0); S = [s.result() for s in S]; L, Y = L.result(), Y.result()
for k, n in (("black_start", "чорні"), ("freeze_start", "завмерлі")): print(n + ":", [round(a + float(x), 1) for t, a in S for x in re.findall(k + r":\s*([\d.]+)", t)])
print("гучність:", re.findall(r"I:\s+(-?[\d.]+) LUFS", L)[-1], "LUFS, пік", re.findall(r"Peak:\s+(-?[\d.]+) dBFS", L)[-1:], "| зсув голосу, мс:", Y)
