"""Коментарі під відео на тему: python app/comments.py <regex у назві> <скільки відео> <out.json>"""
import json, re, sys
from pathlib import Path
from comp import call, pmap, DATA
R = json.loads((DATA / "competitors.json").read_text(encoding="utf-8"))
def threads(vid, pages=3):
    out, tok = [], None
    for _ in range(pages):
        try: r = call("commentThreads", part="snippet,replies", videoId=vid, order="relevance", maxResults=100, **({"pageToken": tok} if tok else {}))
        except Exception: break
        for c in r.get("items", []):
            s = c["snippet"]["topLevelComment"]["snippet"]
            out.append({"v": vid, "l": s["likeCount"], "t": s["textOriginal"].replace("\n", " "), "r": [x["snippet"]["textOriginal"].replace("\n", " ") for x in c.get("replies", {}).get("comments", [])]})
        tok = r.get("nextPageToken")
        if not tok: break
    return out
if __name__ == "__main__":
    V = sorted([(v["v"], v["id"], v["t"], r["t"], v["c"]) for r in R for v in r["vids"] if re.search(sys.argv[1], v["t"]) and v["c"]], reverse=True)[:int(sys.argv[2])]
    for x in V: print(x)
    A = [c for L in pmap(lambda x: threads(x[1]), V, 8) for c in L]
    (DATA / sys.argv[3]).write_text(json.dumps(A, ensure_ascii=False), encoding="utf-8"); print("коментарів", len(A))
