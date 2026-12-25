"""Наша обкладинка серед справжніх обкладинок ніші (лише для внутрішньої перевірки): python feed.py → _feed_pc.png, _feed_phone.png"""
import sys, csv, re, io, pathlib, urllib.request, html
from concurrent.futures import ThreadPoolExecutor
sys.path[:0] = ["E:/YouTube/video-factory-showa/app"]
from web import shot, close
D = pathlib.Path(__file__).resolve().parent; C = D / "_src/feed"; C.mkdir(parents=True, exist_ok=True)
H = [r for r in csv.DictReader(open("E:/YouTube/video-factory-showa/research/data/hits.csv", encoding="utf-8-sig"), delimiter=";") if re.search("ギター|オーディオ|スピーカー|カメラ|バイク|コンポ|ラジカセ|パソコン|おもちゃ|ジーンズ|昭和|ロボット", r["title"])][:12]
def th(r):
    v = r["url"].split("/")[-1]; f = C / f"{v}.jpg"
    if not f.exists(): f.write_bytes(urllib.request.urlopen(f"https://i.ytimg.com/vi/{v}/mqdefault.jpg", timeout=20).read())
    return f.as_uri()
U = list(ThreadPoolExecutor(4).map(th, H)); OUR = {4: (1, "部室で値段がバレる。昭和の国産ギター、型番の秘密"), 0: (2, "昭和のギターの型番は、なぜ値段だったのか"), 7: (5, "一等賞なのに千本返品。牛小屋から始まったギター工場"), 9: (4, "牛3頭で始めた工場のギターに、本家が涙目になった日"), 2: (10, "この型番だけで、値段が分かる人へ"), 13: (8, "皿洗い28日で1本。あの夏、何番のギターを買いましたか"), 11: (6, "3万6千円で買われた「グレコ」という名前")}
def cards(n, w):
    b, j = "", 0
    for i in range(n):
        if i in OUR: k, t = OUR[i]; u = (D / f"t{k:02d}.png").as_uri(); c = "あの頃カタログ"; v = "1.2万 回視聴・3 日前"
        else: r = H[j % len(H)]; u = U[j % len(H)]; j += 1; t = html.escape(r["title"]); c = html.escape(r["channel"]); v = f"{int(r['views']) / 1e4:.0f}万 回視聴・{r['days']} 日前"
        b += f'<div style="width:{w}px"><img src="{u}" style="width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:12px;display:block"><p style="font:700 15px/1.4 BIZ;margin-top:9px;height:42px;overflow:hidden;color:#f1f1f1">{t}</p><p style="font:13px BIZR;color:#aaa;margin-top:4px">{c}<br>{v}</p></div>'
    return b
shot(f'<div style="background:#0f0f0f;width:1500px;height:1160px;padding:24px;display:flex;flex-wrap:wrap;gap:22px 18px;align-content:flex-start">{cards(16, 349)}</div>', 1500, 1160, D / "_feed_pc.png")
shot(f'<div style="background:#0f0f0f;width:800px;height:900px;padding:10px;display:flex;flex-wrap:wrap;gap:14px 16px;align-content:flex-start">{cards(12, 182)}</div>', 800, 900, D / "_feed_phone.png"); close()
