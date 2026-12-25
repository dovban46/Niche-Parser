"""Закономірності конкурентів: години, довжина, назви, теги, описи (відносно норми свого каналу)."""
import json, re, statistics as st, math
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
R = json.loads((Path(__file__).resolve().parent.parent / "research/data/competitors.json").read_text(encoding="utf-8"))
G = [r for r in R if r["med"] >= 5000 and (r["first"] or 999) < 420]
print("каналів із медіаною ≥5к:", len(G), "| усіх", len(R))
A = [(v, r) for r in G for v in r["vids"] if v["d"] > 180 and v["a"] >= 3]
rel = lambda v, r: v["v"] / max(r["med"], 1)
def grp(name, f, order=None, mn=12):
    B = defaultdict(list)
    for v, r in A:
        k = f(v, r)
        if k is not None: B[k].append((rel(v, r), v["v"], r["t"]))
    print("\n##", name)
    for k in (order or sorted(B, key=lambda k: -len(B[k]))):
        x = B.get(k, [])
        if len(x) >= mn: print(f"  {str(k):28} n={len(x):4} каналів {len({c for _,_,c in x}):3} | ×{st.median(a for a,_,_ in x):.2f} норми | ≥2 норм {sum(a>=2 for a,_,_ in x)/len(x):.0%} | медіана {int(st.median(b for _,b,_ in x))}")
def hr(v, r): return (datetime.fromisoformat(v["pub"].replace("Z", "+00:00")) + timedelta(hours=9)).hour
def wd(v, r): return "Пн Вт Ср Чт Пт Сб Нд".split()[(datetime.fromisoformat(v["pub"].replace("Z", "+00:00")) + timedelta(hours=9)).weekday()]
grp("година публікації JST", lambda v, r: f"{hr(v,r):02d}", [f"{h:02d}" for h in range(24)])
grp("день тижня JST", wd, "Пн Вт Ср Чт Пт Сб Нд".split())
grp("довжина", lambda v, r: next(n for m, n in ((10,"<10"),(14,"10-14"),(18,"14-18"),(22,"18-22"),(28,"22-28"),(36,"28-36"),(999,"36+")) if v["d"]/60 < m), ["<10","10-14","14-18","18-22","22-28","28-36","36+"])
grp("довжина назви, знаків", lambda v, r: next(n for m, n in ((25,"<25"),(35,"25-34"),(45,"35-44"),(55,"45-54"),(70,"55-69"),(999,"70+")) if len(v["t"]) < m), ["<25","25-34","35-44","45-54","55-69","70+"])
P = {"【 】 на початку": r"^【", "【 】 будь-де": r"【", "число": r"\d", "рік 19xx/20xx": r"(19|20)\d\d年?", "昭和NN年": r"昭和\d+年", "ціна (円)": r"円", "なぜ": r"なぜ", "питання ？": r"[？?]", "ランキング/TOP": r"ランキング|TOP|ＴＯＰ|位", "N選": r"\d+選", "生き残/最後まで残": r"生き残|最後まで残", "消えた": r"消え", "倒産/破産": r"倒産|破産|破綻", "撤退": r"撤退", "憧れ": r"憧れ", "伝説/名機/名車": r"伝説|名機|名車", "лапки 「」『』": r"[「『]", "… (трикрапка)": r"…|\.\.\.", "のに": r"のに", "！": r"[！!]", "|": r"[｜|]", "#хештег у назві": r"#", "世界一/日本一/世界初": r"世界一|日本一|世界初|日本初", "ゆっくり": r"ゆっくり"}
print("\n## елементи назви: з елементом проти без (× норми каналу)")
for k, p in P.items():
    a = [(rel(v, r), v["v"], r["t"]) for v, r in A if re.search(p, v["t"])]; b = [rel(v, r) for v, r in A if not re.search(p, v["t"])]
    if len(a) >= 15: print(f"  {k:24} n={len(a):4} каналів {len({x[2] for x in a}):3} | ×{st.median(x[0] for x in a):.2f} проти ×{st.median(b):.2f} | ≥2 норм {sum(x[0]>=2 for x in a)/len(a):.0%} проти {sum(x>=2 for x in b)/len(b):.0%} | медіана {int(st.median(x[1] for x in a))}")
print("\n## описи й теги (канали ≥5к)")
print("тегів на відео: медіана", st.median(len(v["tags"]) for v, _ in A), "| без тегів", f"{sum(not v['tags'] for v,_ in A)/len(A):.0%}", "| опис знаків: медіана", st.median(len(v["desc"]) for v, _ in A))
print("таймкоди в описі", f"{sum(bool(re.search(r'(^|\n)\s*0?0:00', v['desc'])) for v,_ in A)/len(A):.0%}", "| джерела (参考|出典)", f"{sum(bool(re.search(r'参考|出典', v['desc'])) for v,_ in A)/len(A):.0%}", "| AI згадка", f"{sum(bool(re.search(r'AI|音声合成|合成音声|VOICEVOX', v['desc'])) for v,_ in A)/len(A):.0%}", "| хештеги", f"{sum('#' in v['desc'] for v,_ in A)/len(A):.0%}")
print("категорії", Counter(v["cat"] for v, _ in A).most_common(6))
print("лайків на 1000 переглядів: медіана", round(st.median(1000*v["l"]/max(v["v"],1) for v,_ in A), 1), "| коментарів на 1000", round(st.median(1000*v["c"]/max(v["v"],1) for v,_ in A), 2))
T = Counter(t for r in G for t in {t for v in r["vids"] for t in v["tags"]}); print("теги (у скількох каналах):", [f"{t}:{n}" for t, n in T.most_common(45)])
