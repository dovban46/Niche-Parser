"""Монтаж епізоду за shots.py + pages.py + timing.json. Усе кешується: повторний запуск переробляє лише змінені кадри.
  python montage.py <епізод> sheet [з-по]    контактний лист кадрів _sheets/NN.jpg + перевірка тексту
  python montage.py <епізод> render [з-по]   відео (без діапазону: повне, video_final.mp4)
  python montage.py <епізод> warm            заздалегідь рендерить кадри, у яких уже все є (поки малюнки ще генеруються)
  python montage.py <епізод> status          чого бракує (малюнки, предмети, сторінки, фото)"""
import sys, re, json, hashlib, pathlib, importlib.util, subprocess, os, time, copy, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
import engine as X, kit as K
VER = "3"; h = lambda s: hashlib.sha1(s.encode()).hexdigest()[:16]
def mod(p, n):
    sp = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
class Ep:
    def __init__(s, E):
        s.E = E; s.m = mod(E / "shots.py", "sh"); sys.path.insert(0, str(E)); s.p = mod(E / "pages.py", "ep_pages"); s.L = [l.strip() for l in (E / "script.txt").read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
        s.V = [re.sub(r"\s", "", l) for l in (E / "voice.txt").read_text(encoding="utf-8").splitlines() if l.strip()]; T = json.loads((E / "audio/timing.json").read_text(encoding="utf-8")); s.T, s.dur = T["lines"], T["duration"]
        C = [(w["start"], w["end"]) for w in json.loads((E / "audio/narration.json").read_text(encoding="utf-8"))["words"] for c in w["word"] if not c.isspace()]; s.C, i = [], 0
        for n, v in enumerate(s.V): sh = s.T[n]["start"] - C[i][0]; s.C.append([(a + sh, b + sh) for a, b in C[i:i + len(v)]]); i += len(v)
        s.cr = {**json.loads((E / "photos/credits.json").read_text(encoding="utf-8")), **json.loads((E / "video/credits.json").read_text(encoding="utf-8"))}; s.fst = {}; s.shots = s.cuts(); [s.fst.setdefault(o["i"], len(s.fst) % 4) for o in s.shots if o["type"] == "F"]
    def at(s, n, ph, nth=0):
        """час слова ph у рядку n (секунди відео): речення сценарію ↔ речення озвучки, всередині пропорційно"""
        L, V = s.L[n - 1], s.V[n - 1]; i = -1
        for _ in range(nth + 1): i = L.find(ph, i + 1)
        if i < 0: raise KeyError(f"рядок {n}: немає «{ph}»")
        for rx in (r"[^、。？！]+[、。？！]*", r"[^。？！]+[。？！]*", r".+"):
            a = [x.span() for x in re.finditer(rx, L)]; b = [x.span() for x in re.finditer(rx, V)]
            if len(a) == len(b): break
        k = next(k for k, (u, v) in enumerate(a) if u <= i < v); q = (i - a[k][0]) / (a[k][1] - a[k][0]); return s.C[n - 1][min(len(V) - 1, int(b[k][0] + q * (b[k][1] - b[k][0])))][0]
    def cuts(s):
        by = {}; [by.setdefault(x[0], []).append(x) for x in s.m.SHOTS]; O = []; CU = getattr(s.p, "CUTS", {})
        for n in range(1, len(s.L) + 1):
            t0 = s.T[n - 1]["start"] - .12 if n > 1 else 0.; t1 = s.T[n]["start"] - .12 if n < len(s.L) else s.dur + getattr(s.p, "TAIL", 0); S = by[n]; B = [t0]
            cand = [s.at(n, s.L[n - 1][x.start():]) for x in re.finditer(r"(?<=[、。？！])[^、。？！]", s.L[n - 1])]
            for k in range(1, len(S)):
                w = t0 + (t1 - t0) * k / len(S)
                if (n, k + 1) in CU: c = CU[n, k + 1]; w = s.at(n, c) - .1 if isinstance(c, str) else t0 + c
                else:
                    c = [x - .1 for x in cand if B[-1] + 1.3 < x < t1 - 1.2]; c = min(c, key=lambda x: abs(x - w), default=None)
                    if c is not None and abs(c - w) < .38 * (t1 - t0) / len(S) * 1.6: w = c
                B.append(w)
            for k, x in enumerate(S): O.append(dict(i=len(O) + 1, line=n, k=k + 1, type=x[1], what=x[2], src=x[3], t0=B[k], t1=(B + [t1])[k + 1]))
        f = [round(o["t0"] * X.FPS) for o in O] + [round(O[-1]["t1"] * X.FPS)]
        for o, a, b in zip(O, f, f[1:]): o["f0"], o["n"] = a, b - a
        return O
    def art(s, o):
        n = sum(1 for x in s.shots if x["line"] == o["line"] and x["type"] in "GC" and x["k"] <= o["k"]); return s.E / "art" / f"line_{o['line']:03d}{'' if n == 1 else f'_{n}'}.jpg"
    def punch(s, o, d):
        """довгий малюнок: загальний план → на межі фрази крупний план найближчого до глядача предмета (за картою глибини)"""
        sec = o["n"] / X.FPS; w = o["f0"] / X.FPS; c = [s.at(o["line"], s.L[o["line"] - 1][x.start():]) - w - .1 for x in re.finditer(r"(?<=[、。？！])[^、。？！]", s.L[o["line"] - 1])]; c = [x for x in c if .36 * sec < x < .68 * sec]; t = min(c, key=lambda x: abs(x - sec * .5), default=sec * .52)
        fx, fy = getattr(s.p, "FOCUS", {}).get((o["line"], o["k"]), (None, 0))
        if fx is None:
            f = pathlib.Path(d["depth"]); fx, fy = .5, .45
            if f.exists():
                g = cv2.resize(np.load(f).astype(np.float32), (64, 36)); Y, X_ = np.mgrid[:36, :64]; m = np.clip(g - .6, 0, 1) * (Y < 28) * (1 - .5 * np.abs(X_ / 63 - .5)); m = m if m.sum() > 1 else np.ones_like(m); fx, fy = float((m * X_).sum() / m.sum() / 63), float((m * Y).sum() / m.sum() / 35)
        fx, fy = float(np.clip(fx, .33, .67)), float(np.clip(fy, .34, .6)); a = K.CAMS[d["cam"]] if isinstance(d["cam"], str) else d["cam"]; return [(0, *a[0]), (t - .001, *a[1]), (t, 1.42, fx, fy), (sec, 1.52, fx, fy)]
    def scene(s, o):
        P, key, sec = s.p, (o["line"], o["k"]), o["n"] / X.FPS; ov = getattr(P, "OVER", {}).get(key, {})
        if key in P.S: d = P.S[key]()
        elif o["type"] in "GC":
            f = s.art(o); r = np.random.default_rng(o["i"]); C = ["in", "out", "l", "r", "in2", "up"]; d = dict(base=str(f), items=[], cam=C[(o["i"] * 5 + o["line"]) % 6], depth=str(f.parent / "depth" / (f.stem + ".npy")), par=(int(r.choice([-30, 30])), int(r.choice([-8, 8]))), crop=.045)
            if sec > 5.2 and "cam" not in ov: d["cam"] = s.punch(o, d)
            if key in getattr(P, "FX", {}): d["fx"] = P.FX[key]
        elif o["type"] == "F": d = photo(s, o)
        elif o["type"] == "V": d = film(s, o)
        else: raise KeyError(f"немає сторінки для {key}")
        d = {**d, **ov}; d.update(sec=sec, n=o["n"], seed=o["i"]); c = d["cam"]; c = K.CAMS[c] if isinstance(c, str) else c
        if len(c[0]) == 3: c = [(0, *c[0]), (sec, *c[1])]
        d["miss"] = (o["type"] in "GC" and key not in P.S and not os.path.exists(d["depth"])) or "data-miss" in d.get("base_body", "") + "".join(e.get("body", "") for e in d["items"])
        rel = lambda t: t if not isinstance(t, (str, tuple)) else max(.05, s.at(o["line"], *(t[:2] if isinstance(t, tuple) else (t,))) - o["f0"] / X.FPS - .08 + (t[2] if isinstance(t, tuple) and len(t) > 2 else 0))
        d["cam"] = [(rel(t), *q) for t, *q in c]; I = []
        for e in d["items"]:
            e = dict(e); e["t"] = rel(e["t"])
            if "out" in e: e["out"] = rel(e["out"])
            if "mv" in e: e["mv"] = (*e["mv"][:2], rel(e["mv"][2]), rel(e["mv"][2]) + e["mv"][3])
            z = e["t"] + e.get("dur", 0) - (sec - .5)                  # елемент має встигнути й трохи постояти
            if z > 0 and "out" not in e and "mv" not in e:
                if z > 1.0: e["late"] = round(z, 2)
                e["t"] = max(.05, e["t"] - z)
            I.append(e)
        if o.get("pull") and I: e = min(I, key=lambda e: e["t"]); e["t"] = min(e["t"], .35)
        d["items"] = I; return d
    def tight(s):
        """порожня сторінка чекає на слово: попередній кадр тримаємо довше (до 2,2 с), перший елемент показуємо одразу"""
        S = [o for o in s.shots if (o["line"], o["k"]) in s.p.S]; D, _ = build(s, S); q = s.E / "_layers/_dens.json"; M = json.loads(q.read_text()) if q.exists() else {}
        for o, d in zip(S, D):
            b = os.path.basename(d["base"]); f = min((e["t"] for e in d["items"]), default=0)
            if b not in M: g = cv2.resize(cv2.imread(d["base"], 0), (320, 180), interpolation=cv2.INTER_AREA)[28:].astype(int); M[b] = float(((abs(np.diff(g, axis=1))[:-1] > 22) | (abs(np.diff(g, axis=0))[:, :-1] > 22)).mean())
            if M[b] < .012 and f > .8 and o["i"] > 1:
                v = s.shots[o["i"] - 2]; k = int(max(0, min(f - .35, 2.2, 8.8 - v["n"] / X.FPS, o["n"] / X.FPS - 1.5)) * X.FPS); v["n"] += k; o["f0"] += k; o["n"] -= k; o["pull"] = True
        q.write_text(json.dumps(M))
def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;")
wid = lambda t, z: sum(z if ord(c) > 0x2E7F else z * .56 for c in t)
def credit(s, f):
    x = s.cr[f]; u = re.sub(r"^.*?\.jpe?g: ", "", x["author"].replace("_", " "), flags=re.I); u = "撮影者不明" if u.startswith("Unknown author") else re.split(r" from |, |\(", u)[0].strip()[:38]; return esc(("映像：" if f.endswith(("mp4", "webm")) else "写真：") + u + " / " + x["license"].replace("Public domain", "PD"))
def lines(t, n=10):
    """підпис для вузької колонки: ділимо перед дужкою, після коми або частки"""
    O = []
    for q in t.replace("（", "｜（").split("｜"):
        while len(q) > n: k = max([q.rfind(c, 2, n) + 1 for c in "、の・"] or [0]); k = k if k > 2 else n; O.append(q[:k]); q = q[k:]
        if q: O.append(q)
    return O
def photo(s, o):
    from PIL import Image
    f = s.E / "photos" / o["src"]; w0, h0 = Image.open(f).size; cap, st = s.p.CAP.get(o["src"], ""), s.fst.setdefault(o["i"], len(s.fst) % 4); u = f.as_uri(); C = credit(s, o["src"]); one = cap.replace("｜", ""); zoom = ((1, .5, .5), (1.06, .5, .5)); cam = zoom if o["i"] % 2 else zoom[::-1]
    if w0 / h0 < 1.15: st = 1                                      # вертикальне: фото ліворуч, підпис праворуч
    if w0 < 1000 and st == 3: st = 0
    if st == 3:                                                    # на весь кадр, підпис на паперовій стрічці
        k = max(1920 / w0, 980 / h0); b = K.bg() + f'<image href="{u}" x="{(1920 - w0 * k) / 2}" y="{(960 - h0 * k) / 2}" width="{w0 * k}" height="{h0 * k}"/>'; return K.sc(b, K.a(K.bx(-20, 950, 1960, 140, K.PAPER, 4) + K.T(110, 1022, 44, one, a="start") + K.T(1810, 1018, 24, C, "BIZR", a="end", c=K.SUB), 0, "cut"), cam=cam)
    if st == 1:
        k = min(1040 / w0, 800 / h0); w, h = w0 * k, h0 * k; x, y = 120, 540 - h / 2 + 24; L = lines(cap); X0 = x + w + 80; z = min(60, int((1770 - X0) / max(wid(t, 1) for t in L)))
        return K.sc(K.page("写真", "") + K.paper(x - 18, y - 18, w + 36, h + 36, -1.2, f'<image href="{u}" x="18" y="18" width="{w}" height="{h}"/>') + K.wrap(X0, 500, z, L) + K.ln(X0, 400, X0 + 200, 400, 6) + K.T(X0, 520 + len(L) * z * 1.5, 22, C, "BIZR", a="start", c=K.SUB), cam=cam)
    k = min(1500 / w0, 740 / h0); w, h = w0 * k, h0 * k; x, y = (1920 - w) / 2, 140; r = -1.4 if st == 0 else 1.2; low = wid(one, 42) + wid(C, 24) + 110 > w; yy = y + h + 100
    return K.sc((K.desk() if st == 2 else K.page("写真", "")) + K.paper(x - 18, y - 4, w + 36, h + 36, r, f'<image href="{u}" x="18" y="18" width="{w}" height="{h}"/>') + (K.bx(x - 18, yy - 50, wid(one, 42) + 54, 68, K.PAPER, 3) if st == 2 else "") + K.T(x + 8, yy, 42, one, a="start") + (K.T(x + 8, yy + 48, 24, C, "BIZR", a="start", c=K.SUB) if low else K.T(x + w + 14, yy - 4, 24, C, "BIZR", a="end", c=K.SUB)), cam=cam)
def film(s, o):
    f = s.E / "video" / o["src"]; c = cv2.VideoCapture(str(f)); w0, h0 = c.get(3), c.get(4); cap = s.p.CAP.get(o["src"], ""); H = 800; w = min(1500, H * w0 / h0); h = w * h0 / w0; x = (1920 - w) / 2 if w > 1200 else 110; y = 140; L = cap.split("｜")
    b = K.page("映像", "") + K.bx(x - 16, y - 2, w + 32, h + 32, K.WHT, 3) + (K.wrap(x + w + 80, 500, min(52, int((1780 - x - w - 80) / max(wid(t, 1) for t in L))), L) + K.ln(x + w + 80, 430, x + w + 280, 430, 6) + K.T(x + w + 80, 520 + len(L) * 78, 22, credit(s, o["src"]), "BIZR", a="start", c=K.SUB) if w < 1200 else K.T(x, y + h + 96, 42, cap.replace("｜", " "), a="start") + K.T(x + w, y + h + 92, 24, credit(s, o["src"]), "BIZR", a="end", c=K.SUB))
    return K.sc(b, cam=((1, .5, .5), (1.05, .45, .5)), video=dict(file=str(f), box=(x, y + 14, w, h), **dict(zip(("start", "rate"), getattr(s.p, "START", {}).get(o["src"], (0, 1))))))
def build(s, S):
    """тіла SVG → PNG (кеш), повертає готові до рендеру сцени й попередження про текст"""
    D = s.E / "_layers"; D.mkdir(exist_ok=True); job, D_ = {}, []
    def png(b, tr):
        p = D / f"{h(VER + b + str(tr))}.png"
        if not p.exists(): job[str(p)] = (b, str(p), tr)
        return str(p)
    for o in S:
        d = s.scene(o)
        if "base_body" in d: d["base"] = png(d.pop("base_body"), False); d["svg"] = 1
        elif d.get("crop"):
            p = D / f"{pathlib.Path(d['base']).stem}_{int(os.path.getmtime(d['base'])) if os.path.exists(d['base']) else 0}.png"
            if not p.exists():
                if not os.path.exists(d["base"]): im = np.full((768, 1376, 3), 150, np.uint8); cv2.putText(im, pathlib.Path(d["base"]).stem, (400, 400), 0, 2, (0, 0, 0), 4); p = D / f"none_{pathlib.Path(d['base']).stem}.png"
                else: im = cv2.imread(d["base"])
                c = d["crop"]; H_, W_ = im.shape[:2]; im = im[int(H_ * c):int(H_ * (1 - c)), int(W_ * c):int(W_ * (1 - c))]; k = max(X.BW / im.shape[1], X.BH / im.shape[0]); im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4); im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 2), -.35, 0); y, x = (im.shape[0] - X.BH) // 2, (im.shape[1] - X.BW) // 2; cv2.imwrite(str(p), im[y:y + X.BH, x:x + X.BW], [cv2.IMWRITE_PNG_COMPRESSION, 1])
            d["base"] = str(p)
        for e in d["items"]:
            if "body" in e: e["png"] = png(e.pop("body"), True)
        D_.append(d)
    J = list(job.values()); W = {}
    if J:
        import web2
        c = [J[i::3] for i in range(3)] if len(J) > 30 else [J]
        with ProcessPoolExecutor(len(c)) as ex: [W.update(r) for r in ex.map(web2.batch, c)]
    wf = D / "_warn.json"; A = json.loads(wf.read_text(encoding="utf-8")) if wf.exists() else {}; A.update(W); wf.write_text(json.dumps(A, ensure_ascii=False), encoding="utf-8"); return D_, A
def sig(d, prev):
    def j(d): return json.dumps({k: ([{a: (str(b) if a != "fmt" else b(1234.5)) for a, b in e.items() if a != "fn"} for e in v] if k == "items" else str(v)) for k, v in d.items() if k not in ("sfx", "miss")}, sort_keys=True, ensure_ascii=False)
    dep = d.get("depth"); return h(VER + pathlib.Path(X.__file__).read_text(encoding="utf-8")[:0] + j(d) + (j(prev) if d.get("tr") and prev else "") + (str(os.path.exists(dep)) if dep else ""))
def _still(a):
    d, lab, t = a; s = X.Scene(d)
    for q in np.linspace(0, t, 5)[:-1]: s.frame(q)
    f = cv2.resize(s.frame(t), (480, 270), interpolation=cv2.INTER_AREA); cv2.rectangle(f, (0, 0), (118, 20), (0, 0, 0), -1); cv2.putText(f, lab, (4, 15), 0, .48, (255, 255, 255), 1, cv2.LINE_AA); return f
_FN = {}
def pick(d):                                                       # функції ручки й формату не передаються між процесами: відновлюємо за args
    d = dict(d); d["items"] = [{k: v for k, v in e.items() if k != "fn"} | ({"fmt": None, "vals": [e["fmt"](e["v0"] + (e["v1"] - e["v0"]) * X.out3(i / 200)) for i in range(201)]} if e["k"] == "num" else {}) for e in d["items"]]; return d
def unpick(d):
    import pen
    for e in d["items"]:
        if e["k"] == "pen": e["fn"] = {"loop": lambda A: lambda q: pen.loop(*A[:6], tilt=A[6], q=q * A[7]), "ul": lambda A: lambda q: pen.underline(*A, q=q), "x": lambda A: lambda q: pen.cross(*A, q=q), "ar": lambda A: lambda q: pen.arrow(*A[:6], q=q, bow=A[6], head=A[7])}[e["args"][0]](e["args"][1:])
        if e["k"] == "num": e.update(fmt=(lambda V, lo, hi: lambda v: V[int(round(200 * (1 - (1 - X.cl((v - lo) / ((hi - lo) or 1))) ** (1 / 3))))])(e["vals"], e["v0"], e["v1"]))
    return d
def w_still(a): return _still((unpick(a[0]), a[1], a[2]))
def w_seg(a): d, prev, out = a; r = X.render(unpick(d), out + ".tmp.mp4", unpick(prev) if prev else None); os.replace(out + ".tmp.mp4", out); return r
def rng(s, r):
    if not r: return s.shots
    if "," in r: k = set(map(int, r.split(","))); return [o for o in s.shots if o["i"] in k]
    a, _, b = r.partition("-"); return [o for o in s.shots if int(a) <= o["i"] <= int(b or a)]
def main():
    s = Ep(pathlib.Path(sys.argv[1]).resolve()); c = sys.argv[2]; r = sys.argv[3] if len(sys.argv) > 3 else ""
    if c == "status":
        S = s.shots; print("кадрів", len(S), "| без малюнка:", [s.art(o).stem for o in S if o["type"] in "GC" and (o["line"], o["k"]) not in s.p.S and not s.art(o).exists()], "\nбез сторінки:", [(o["line"], o["k"], o["what"][:50]) for o in S if o["type"] == "S" and (o["line"], o["k"]) not in s.p.S], "\nбез файлу:", [o["src"] for o in S if o["type"] in "FV" and not (s.E / ("photos" if o["type"] == "F" else "video") / o["src"]).exists()])
        for o in S:
            if (o["line"], o["k"]) in s.p.S: s.p.S[o["line"], o["k"]]()
        print("без предмета:", sorted(K.MISS)); L = [o["n"] / 30 for o in S]; print("тривалість кадрів: мін %.1f, середня %.1f, макс %.1f" % (min(L), sum(L) / len(L), max(L)), "| довші 8,5 с:", [(o["i"], round(o["n"] / 30, 1)) for o in S if o["n"] > 255]); return
    t0 = time.time(); s.tight(); S = rng(s, r); D, warn = build(s, S)
    for o, d in zip(S, D):
        L = [w for f in [d["base"]] + [e["png"] for e in d["items"] if "png" in e] for w in warn.get(f, [])]; late = [(e["k"], e["late"]) for e in d["items"] if "late" in e]
        if L or late: print(f"! {o['i']} (рядок {o['line']}.{o['k']}, {d['sec']:.1f} с):", "; ".join(L[:4]), f"не встигає {late}" if late else "")
    if c == "sheet":
        (s.E / "_sheets").mkdir(exist_ok=True)
        with ProcessPoolExecutor(5) as ex: F = list(ex.map(w_still, [(pick(d), f"{o['i']} r{o['line']}.{o['k']}", d["sec"] - .05) for o, d in zip(S, D)]))
        for p in range(0, len(F), 24):
            G = F[p:p + 24]; n = (len(G) + 3) // 4; W = np.full((n * 274, 4 * 484, 3), 60, np.uint8)
            for i, f in enumerate(G): W[i // 4 * 274:i // 4 * 274 + 270, i % 4 * 484:i % 4 * 484 + 480] = f
            q = s.E / "_sheets" / f"{'pick_' if ',' in r else ''}{S[p]['i']:03d}.jpg"; cv2.imwrite(str(q), W, [1, 85]); print(q)
    if c in ("render", "warm"):
        G = s.E / "_seg"; G.mkdir(exist_ok=True); J, O = [], []
        for i, (o, d) in enumerate(zip(S, D)):
            pv = D[i - 1] if i else None; out = str(G / f"{sig(d, pv)}.mp4"); O.append(out)
            if not os.path.exists(out) and not (c == "warm" and (d["miss"] or pv and d.get("tr") and pv["miss"])): J.append((pick(d), pick(pv) if pv and d.get("tr") else None, out))
        J = list({j[2]: j for j in J}.values()); print("нових кадрів", len(J), "з", len(O), flush=True)
        with ProcessPoolExecutor(3 if c == "warm" else 4) as ex:
            for n, x in enumerate(ex.map(w_seg, J), 1):
                if n % 20 == 0: print(n, round(time.time() - t0), "с", flush=True)
        if c == "warm": print("готово", round(time.time() - t0), "с"); return
        import mix
        a, b = S[0]["f0"] / X.FPS, (S[-1]["f0"] + S[-1]["n"]) / X.FPS; full = not r; name = s.E / ("video_final.mp4" if full else f"preview_{r}.mp4"); wav = s.E / "_seg" / "mix.wav"; mix.make(s, S, D, a, b, wav)
        lst = G / "list.txt"; lst.write_text("".join(f"file '{pathlib.Path(x).name}'\n" for x in O), encoding="utf-8")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-i", str(lst), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", str(name)], check=True)
        used = set(map(os.path.basename, O)); old = [f for f in G.glob("*.mp4") if f.name not in used] if full else []; [f.unlink() for f in old]; print(name, round(b - a, 1), "с, зайняло", round(time.time() - t0), "с | прибрано старих кадрів", len(old))
if __name__ == "__main__": main()
