"""Час кожного рядка + паузи між главами.  python timing.py <папка епізоду> [пауза між главами, с]
audio/narration.mp3 + .json + voice.txt → audio/master.wav (з паузами), audio/timing.json (рядок → початок, кінець у master.wav)"""
import sys, re, json, subprocess, pathlib
E = pathlib.Path(sys.argv[1]).resolve(); A = E / "audio"; GAP = float(sys.argv[2]) if len(sys.argv) > 2 else 1.2
W = json.loads((A / "narration.json").read_text(encoding="utf-8")); dur = W["duration_seconds"]
T = [(c, w["start"], w["end"]) for w in W["words"] for c in w["word"] if not c.isspace()]
R, first = [], []; new = True
for l in (E / "voice.txt").read_text(encoding="utf-8").splitlines():
    if not l.strip(): new = True; continue
    R.append(re.sub(r"\s", "", l)); first.append(new); new = False
i, S = 0, []
for n, l in enumerate(R, 1):
    got = "".join(t[0] for t in T[i:i + len(l)])
    if got != l: sys.exit(f"рядок {n}: у файлі часу «{got}», у тексті «{l}»")
    S.append([T[i][1], T[i + len(l) - 1][2]]); i += len(l)
cut = [(n, (S[n - 1][1] + S[n][0]) / 2, S[n][0] - S[n - 1][1]) for n in range(1, len(S)) if first[n]]
sh, out, parts, prev = 0.0, [], [], 0.0; add = {n: max(0, GAP - g) for n, _, g in cut}
for n, (a, b) in enumerate(S): sh += add.get(n, 0); out.append({"line": n + 1, "start": round(a + sh, 3), "end": round(b + sh, 3)})
f = []; pts = [0.0] + [c for _, c, _ in cut] + [dur]
for k in range(len(pts) - 1):
    pad = add.get(cut[k][0], 0) if k < len(cut) else 0
    f.append(f"[0]atrim={pts[k]:.3f}:{pts[k+1]:.3f},asetpts=N/SR/TB,apad=pad_dur={pad:.3f}[p{k}]")
g = ";".join(f) + ";" + "".join(f"[p{k}]" for k in range(len(f))) + f"concat=n={len(f)}:v=0:a=1[o]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(A / "narration.mp3"), "-filter_complex", g, "-map", "[o]", "-ar", "48000", "-c:a", "pcm_s24le", str(A / "master.wav")], check=True)
(A / "timing.json").write_text(json.dumps({"duration": round(dur + sh, 3), "lines": out}, ensure_ascii=False, indent=0), encoding="utf-8")
print("рядків", len(R), "| глав", len(f), "| паузи були", [round(g, 2) for _, _, g in cut], "| разом %.1f хв" % ((dur + sh) / 60))
