"""Числа → хірагана для голосу. SONA/Hikari спотворює «3万6千円» і «1977年», а хірагану читає правильно (перевірено 25.12.2026)."""
import re
D = ["", "いち", "に", "さん", "よん", "ご", "ろく", "なな", "はち", "きゅう"]
def under(n):
    o = ""
    for u, w, sp in ((1000, "せん", {1: "せん", 3: "さんぜん", 8: "はっせん"}), (100, "ひゃく", {1: "ひゃく", 3: "さんびゃく", 6: "ろっぴゃく", 8: "はっぴゃく"}), (10, "じゅう", {1: "じゅう"})):
        q, n = divmod(n, u)
        if q: o += sp.get(q, D[q] + w)
    return o + D[n]
def kana(n):
    o = ""
    for u, w in ((10**8, "おく"), (10**4, "まん")):
        q, n = divmod(n, u)
        if q: o += under(q) + w
    return o + under(n)
P = {"本": ("ぽん", "ぼん", "ほん"), "回": ("かい",) * 3, "か月": ("かげつ",) * 3, "週間": ("しゅうかん",) * 3, "頭": ("とう",) * 3, "歳": ("さい",) * 3}
W = {"円": "えん", "ドル": "ドル", "時間": "じかん", "倍": "ばい", "日": "にち", "台": "だい", "人": "にん", "割": "わり", "年": "ねん", "月": "がつ"}
def read(n, c):
    k = kana(n)
    if c == "人" and n in (1, 2): return ("ひとり", "ふたり")[n - 1]
    if c in ("年", "円", "人", "時間", "月") and n % 10 == 4: k = k[:-2] + ("し" if c == "月" else "よ")
    if c == "時間" and n % 10 == 9 or c == "月" and n == 9: k = k[:-3] + "く"
    if c == "月" and n == 7: k = "しち"
    if c in P:
        a, b, h = P[c]
        for e, r in (("いち", "いっ"), ("ろく", "ろっ"), ("はち", "はっ"), ("じゅう", "じゅっ"), ("ひゃく", "ひゃっ"), ("びゃく", "びゃっ"), ("ぴゃく", "ぴゃっ")):
            if k.endswith(e) and not (e == "ろく" and c in ("週間", "頭", "歳")) and not (e in ("ひゃく", "びゃく", "ぴゃく") and c in ("週間", "頭", "歳")): return k[:-len(e)] + r + a
        return k + (b if k.endswith(("さん", "せん", "ぜん", "まん")) else h)
    return k + W.get(c, c)
def value(t):
    v = 0
    for u, w in ((10**8, "億"), (10**4, "万")):
        if w in t: a, t = t.split(w, 1); v += value(a) * u
    if "千" in t: a, t = t.split("千", 1); v += int(a or 1) * 1000
    return v + int(t or 0)
RX = re.compile(r"(\d[\d億万千]*)(か月|週間|時間|ドル|[本回頭歳円倍日台人割年月])?")
def convert(s): return RX.sub(lambda m: read(value(m[1]), m[2]) if m[2] else kana(value(m[1])), s)
