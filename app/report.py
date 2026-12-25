# Таблиці для звіту про конкурентів: python report.py → research/data/channels.csv, hits.csv + друк вершини
import json, csv, statistics as st, re, sys
sys.stdout.reconfigure(encoding="utf-8")
R = json.load(open("../research/data/competitors.json", encoding="utf-8"))
rows = []
for r in R:
    V = [v for v in r["vids"] if v["d"] > 180]
    if len(V) < 3: continue
    vs = sorted(v["v"] for v in V); f8 = max((v["v"] for v in sorted(V, key=lambda v: -v["a"])[:8]), default=0)
    wk = len(V) / max(1, r["first"] / 7)
    rows.append(dict(name=r["t"], handle=r["handle"], age=round(r["first"]), subs=r["subs"], n=len(V), week=round(wk, 1), med=round(st.median(vs)), avg=round(sum(vs) / len(vs)), max=max(vs), first8=f8, over100k=sum(x >= 100000 for x in vs), length=round(st.median(v["d"] for v in V) / 60), banner="є" if r.get("banner") else "немає", trailer="є" if r.get("trailer") else "немає", url="https://www.youtube.com/" + (r["handle"] or "channel/" + r["id"])))
rows.sort(key=lambda x: -x["avg"])
def dump(name, L):
    with open("../research/data/" + name, "w", encoding="utf-8-sig", newline="") as f: w = csv.DictWriter(f, L[0].keys(), delimiter=";"); w.writeheader(); w.writerows(L)
dump("channels.csv", rows)
H = sorted([dict(views=v["v"], days=round(v["a"]), per_norm=round(v["v"] / max(1, r["med"]), 1), channel=r["t"], subs=r["subs"], minutes=round(v["d"] / 60), comments=v["c"], title=v["t"], url="https://youtu.be/" + v["id"]) for r in R for v in r["vids"] if v["d"] > 180 and v["v"] >= 30000], key=lambda x: -x["views"])
dump("hits.csv", H); print("каналів", len(rows), "хітів ≥30к", len(H))
if __name__ == "__main__":
    for x in rows[:48]: print(x["name"][:20], "|", x["age"], "д |", x["subs"], "підп |", x["n"], "відео", x["week"], "/тиж | мед", x["med"], "| сер", x["avg"], "| макс", x["max"], "| ≥100к:", x["over100k"], "|", x["length"], "хв | банер", x["banner"], "| трейлер", x["trailer"])
    print("без банера", sum(x["banner"] == "немає" for x in rows), "без трейлера", sum(x["trailer"] == "немає" for x in rows))
