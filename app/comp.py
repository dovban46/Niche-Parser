"""Конкуренти: збирає оформлення каналів, опис, ключові слова, теги й описи відео (YouTube Data API, один ключ).
python app/comp.py fetch   -> research/data/competitors.json (канали + останні 50 відео з тегами/описами)
"""
import json, re, sys, statistics as st
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, "E:/YouTube/parser/research_2026_12_24")
from kc import call, pmap, chunks, uploads, videos, age, dur, state  # noqa: E402
DATA = ROOT / "research" / "data"
NICHE = r"昭和|平成|消え|倒産|撤退|没落|転落|生き残|最後まで残|憧れ|伝説|名機|名車|ギター|オーディオ|スピーカー|ミニコンポ|ラジカセ|バイク|旧車|パソコン|カメラ|プラモ|超合金|おもちゃ|ブランド|老舗|廃線|名門"

EXTRA = ["UCN93aH3CTATHVi33PeKH1oQ", "UCAZR_DQqSmCpA_-fnHpOGYg", "UCxqVw7putO_ORoTk87MYJTQ", "UCHQC1AocQv6hpqJH9Mx9_OQ", "UCY_dK2mp8uRAg_PTSPLSbog", "UCs5VssRe8FLpheirZlEmmqA", "UCGar3lKtD_0oYjTVuA8gQOw",
         "UCQ9a800EZpEhgxyTlk0UZcA", "UCrZg3gMVlktC_zyCXyaSvgQ", "UC7_MZMEN8hSdNQOgjdLo2RA", "UCrbjKy177Ch-py_5JRqp9JQ", "UCYP1THEfqzbdvcBXf8zBFpg", "UCw4Sj4PA32RI1Ye_DDEjpXg", "UCGm_rUs9rls4zXB9fR3V1hg", "UCO4XOmo5lhoVdwB4X2p4j-A"]  # сусіди, яких не ловить словник назв

def universe():
    P = {}
    for f in ("prof1", "prof2", "prof3", "prof4", "prof5", "prof7"):
        try: d = json.loads((Path("E:/YouTube/parser/research_2026_12_24") / f"{f}.json").read_text(encoding="utf-8"))
        except FileNotFoundError: continue
        P.update(d if isinstance(d, dict) else {x["id"]: x for x in d})
    out = []
    for p in P.values():
        if p.get("lang") != "ja" or len(p.get("vids", [])) < 4: continue
        k = sum(bool(re.search(NICHE, v["t"])) for v in p["vids"]) / len(p["vids"])
        if k >= .45: out.append((p["id"], p["t"], round(k, 2)))
    return out

def fetch():
    U = universe(); ids = list(dict.fromkeys([u[0] for u in U] + EXTRA)); print("каналів у ніші:", len(ids))
    ch = {}
    for r in pmap(lambda c: call("channels", part="snippet,statistics,brandingSettings,topicDetails,status,contentDetails", id=",".join(c), maxResults=50), chunks(ids)):
        for c in r.get("items", []): ch[c["id"]] = c
    ids = [i for i in ids if i in ch]
    def up(i):
        try: return uploads(i)
        except Exception as e: return []
    ul = dict(zip(ids, pmap(up, ids, 16)))
    V = videos([v for u in ul.values() for v in u])
    out = []
    for i in ids:
        c = ch[i]; s = c["statistics"]; b = c.get("brandingSettings", {}); vs = []
        for vid in ul[i]:
            v = V.get(vid)
            if not v or v["snippet"].get("liveBroadcastContent") not in (None, "none"): continue
            sn = v["snippet"]
            vs.append({"id": vid, "t": sn["title"], "a": round(age(sn["publishedAt"]), 2), "pub": sn["publishedAt"], "d": dur(v["contentDetails"].get("duration")), "v": int(v["statistics"].get("viewCount", 0)),
                       "l": int(v["statistics"].get("likeCount", 0)), "c": int(v["statistics"].get("commentCount", 0)), "tags": sn.get("tags", []), "desc": sn.get("description", ""), "cat": sn.get("categoryId"), "alang": sn.get("defaultAudioLanguage")})
        L = [v for v in vs if v["d"] > 180]; M = [v["v"] for v in L if v["a"] >= 3]
        out.append({"id": i, "t": c["snippet"]["title"].strip(), "handle": c["snippet"].get("customUrl"), "desc": c["snippet"].get("description", ""), "country": c["snippet"].get("country"), "created": c["snippet"]["publishedAt"],
                    "subs": int(s.get("subscriberCount", 0)), "views": int(s.get("viewCount", 0)), "nv": int(s.get("videoCount", 0)), "keywords": b.get("channel", {}).get("keywords", ""), "trailer": b.get("channel", {}).get("unsubscribedTrailer"),
                    "banner": b.get("image", {}).get("bannerExternalUrl"), "avatar": c["snippet"]["thumbnails"].get("high", {}).get("url"), "topics": c.get("topicDetails", {}).get("topicCategories", []),
                    "first": max((v["a"] for v in vs), default=None), "n": len(L), "med": int(st.median(M)) if M else 0, "max": max((v["v"] for v in L), default=0), "len": round(st.median([v["d"] for v in L]) / 60, 1) if L else 0, "vids": vs})
    out.sort(key=lambda r: -r["med"])
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "competitors.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    print("збережено", len(out), "| відео", sum(len(r["vids"]) for r in out), "| одиниць API", state["used"])

if __name__ == "__main__":
    globals()[sys.argv[1]]()
