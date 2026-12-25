"""Перевірка розкадровки й експорт: python shots_check.py <папка епізоду> → shots.csv, shot_stats у консолі, stock_queries.txt"""
import sys, csv, re, json, pathlib, collections, importlib.util
E = pathlib.Path(sys.argv[1]).resolve(); sp = importlib.util.spec_from_file_location("sh", E / "shots.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
L, ch, chap = [], {}, ""
for l in (E / "script.txt").read_text(encoding="utf-8").splitlines():
    if l.startswith("#"): chap = l[2:]
    elif l.strip(): L.append(l); ch[len(L)] = chap
by = collections.defaultdict(list); [by[s[0]].append(s) for s in m.SHOTS]; t, rows, dur = 0, [], collections.Counter()
TM = E / "audio" / "timing.json"; Q = json.loads(TM.read_text(encoding="utf-8")) if TM.exists() else None  # після озвучки: справжній час
if Q and len(Q["lines"]) != len(L): sys.exit("timing.json не збігається зі сценарієм")
for i, line in enumerate(L, 1):
    d = len(line) / 330 * 60 + .25
    if Q: t = Q["lines"][i - 1]["start"] if i > 1 else 0; d = (Q["lines"][i]["start"] if i < len(L) else Q["duration"]) - t
    for k, (n, ty, what, src) in enumerate(by[i]):
        rows.append([len(rows) + 1, f"{int(t // 60)}:{t % 60:04.1f}", round(d / len(by[i]), 1), ch[i], i, ty, what, src, line if not k else "″"]); dur[ty] += d / len(by[i]); t += d / len(by[i])
with open(E / "shots.csv", "w", encoding="utf-8-sig", newline="") as f: csv.writer(f, delimiter=";").writerows([["№", "час", "сек", "глава", "рядок", "тип", "у кадрі", "джерело або промпт", "голос"]] + rows)
miss = [i for i in range(1, len(L) + 1) if not by[i]]; order = [s[0] for s in m.SHOTS]; ph = [s[3] for s in m.SHOTS if s[1] == "F"]
print("рядків", len(L), "кадрів", len(rows), "| без кадру:", miss, "| порядок:", order == sorted(order), "| тривалість %.1f хв, середній кадр %.1f с" % (t / 60, t / len(rows)))
print({k: (sum(s[1] == k for s in m.SHOTS), f"{v / t:.0%}") for k, v in dur.items()}); print("довші за 9 с:", [(r[0], r[2], r[5]) for r in rows if r[2] > 9])
print("фото відсутні:", [p for p in ph if not (E / "photos" / p).exists()], "| повтори фото:", [p for p, c in collections.Counter(ph).items() if c > 1])
run, prev, mx = 0, None, 0
for r in rows: run = run + 1 if r[5] == prev else 1; prev = r[5]; mx = max(mx, run)
print("найдовша серія одного типу:", mx); print("заборонені слова в промптах:", [(s[0], w) for s in m.SHOTS if s[1] in "GC" for w in re.findall(r"\b(red|text|letter|word|flag|arrow|hero|warrior|logo|calendar|map|yen|dollar|gibson|fender|greco|beatles)\b", s[3])])
(E / "stock_queries.txt").write_text("\n".join(f"рядок {s[0]}: {s[2]} | {s[3]}" for s in m.SHOTS if s[1] == "V" and not s[3].endswith(".webm")) + "\n", encoding="utf-8")
