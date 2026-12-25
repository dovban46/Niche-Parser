"""Субтитри для YouTube і глави з timing.json.  python captions.py <папка епізоду> → captions_ja.srt, chapters.json
Текст береться зі script.txt (звичайний запис), час кожного речення — з озвучки."""
import sys, re, json, pathlib
E = pathlib.Path(sys.argv[1]).resolve(); A = E / "audio"; T = json.loads((A / "timing.json").read_text(encoding="utf-8"))["lines"]
raw = json.loads((A / "narration.json").read_text(encoding="utf-8"))["words"]; C = [(c, w["start"], w["end"]) for w in raw for c in w["word"] if not c.isspace()]
S, CH = [], []
for l in (E / "script.txt").read_text(encoding="utf-8").splitlines():
    if l.startswith("#"): CH.append([T[len(S)]["start"] if S else 0, l[2:]])
    elif l.strip(): S.append(l.strip())
V = [re.sub(r"\s", "", l) for l in (E / "voice.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
sent = lambda s: re.findall(r"[^。？！]+[。？！]*[」』]?", s)
def chunks(s, n=26):
    o = [""]
    for p in re.findall(r"[^、]+、?", s):
        if o[-1] and len(o[-1]) + len(p) > n: o.append("")
        o[-1] += p
    return o
cue, i, rough = [], 0, 0
for n, (s, v) in enumerate(zip(S, V)):
    sh = T[n]["start"] - C[i][1]; a, b = sent(s), sent(v)
    if len(a) != len(b): a, b = [s], [v]; rough += 1
    for x, y in zip(a, b):
        t0, t1 = C[i][1] + sh, C[i + len(y) - 1][2] + sh; i += len(y); p = chunks(x); k = sum(map(len, p)); t = t0
        for q in p: d = (t1 - t0) * len(q) / k; cue.append([t, t + d, q.rstrip("、。") or q]); t += d
f = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
(E / "captions_ja.srt").write_text("\n".join(f"{k}\n{f(a)} --> {f(b)}\n{x}\n" for k, (a, b, x) in enumerate(cue, 1)), encoding="utf-8")
(E / "chapters.json").write_text(json.dumps([[round(t, 2), c] for t, c in CH], ensure_ascii=False), encoding="utf-8")
print("субтитрів", len(cue), "| найдовший", max(len(c[2]) for c in cue), "знаків | накладань", sum(cue[k][1] > cue[k + 1][0] + .01 for k in range(len(cue) - 1)), "| грубих рядків", rough, "| коротші за 0,7 с", sum(b - a < .7 for a, b, _ in cue))
