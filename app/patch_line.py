"""Вставити переозвучений рядок у master.wav, не зсуваючи час.  python patch_line.py <епізод> <№ рядка> <новий.mp3>
Обрізає тишу, підганяє тривалість під старе місце (до ±6 %), вирівнює гучність із сусідніми рядками, пише audio/patches.json."""
import sys, json, subprocess, pathlib, numpy as np
E = pathlib.Path(sys.argv[1]).resolve(); n = int(sys.argv[2]); new = pathlib.Path(sys.argv[3]).resolve(); A = E / "audio"; SR = 48000
def load(f, af="anull"): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def f0(x):
    o = []; w = 2400
    for i in range(0, len(x) - w, 1200):
        s = x[i:i + w] - x[i:i + w].mean(); r = np.sqrt((s ** 2).mean())
        if r < .03: continue
        c = np.correlate(s, s, "full")[w - 1:]; lo, hi = SR // 320, SR // 65; k = lo + int(c[lo:hi].argmax())
        if c[k] > .5 * c[0]: o.append(SR / k)
    return float(np.median(o)) if o else 0
rms = lambda x: np.sqrt((x[np.abs(x) > .01] ** 2).mean())
T = json.loads((A / "timing.json").read_text(encoding="utf-8"))["lines"]; M = load(A / "master.wav"); a, b = T[n - 1]["start"], T[n - 1]["end"]
near = np.concatenate([M[int(T[k - 1]["start"] * SR):int(T[k - 1]["end"] * SR)] for k in (n - 2, n - 1, n + 1, n + 2)]); trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
x = load(new, trim); room = (T[n]["start"] - .3 if n < len(T) else b) - a; k = max(1.0, len(x) / SR / max(room, b - a))
if k > 1.06: sys.exit(f"задовгий: треба прискорити в {k:.2f}")
if k > 1.001: x = load(new, trim + f",atempo={k:.4f}")
p0, p1 = f0(near), f0(x); g = rms(near) / rms(x); x *= g; f = int(.008 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
print(f"висота голосу: сусіди {p0:.0f} Гц, нове {p1:.0f} Гц | темп ×{k:.3f} | гучність ×{g:.2f} | пік {np.abs(x).max():.2f}")
if abs(p1 / p0 - 1) > .15: sys.exit("голос звучить інакше, не вставляю")
lo = int((T[n - 2]["end"] + .03 if n > 1 else 0) * SR); hi = int((T[n]["start"] - .03) * SR); q = M[lo:hi].copy(); M[lo:hi] = 0; s = int(a * SR); M[s:s + len(x)] = x
(A / "master_before_patch.wav").exists() or (A / "master.wav").rename(A / "master_before_patch.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", str(A / "master.wav")], input=M.tobytes(), check=True)
P = A / "patches.json"; D = json.loads(P.read_text(encoding="utf-8")) if P.exists() else []; D.append({"line": n, "file": str(new.relative_to(E)), "start": a, "end": round(a + len(x) / SR, 3)}); P.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8")
