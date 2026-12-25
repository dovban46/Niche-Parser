"""Дані публікації: python meta.py <папка епізоду> → metadata.txt. Глави рахуються за довжиною тексту (після озвучення: chapters.json [[сек, назва], …]). Автори фото беруться з credits.json."""
import sys, re, json, pathlib, importlib.util
E = pathlib.Path(sys.argv[1]).resolve(); B = dict(re.findall(r"\[(\w+)\]\n(.*?)(?=\n\[\w+\]|\Z)", (E / "meta_src.txt").read_text(encoding="utf-8"), re.S)); B = {k: v.strip() for k, v in B.items()}
sp = importlib.util.spec_from_file_location("sh", E / "shots.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
cj = E / "chapters.json"; real = cj.exists()
if real: CH = json.load(open(cj, encoding="utf-8"))
else:
    CH, t = [], 0
    for l in (E / "script.txt").read_text(encoding="utf-8").splitlines():
        if l.startswith("#"): CH.append([t, l[2:]])
        elif l: t += len(l) / 330 * 60 + .25
CH = [c for c in CH if c[1] != "おわりの画面"]; CH[0] = [0, "型番を言うと、バレる"]
D = json.load(open(E / "photos/credits.json", encoding="utf-8")); used = sorted({s[3] for s in m.SHOTS if s[1] == "F"}); CR = []
for f in used:
    x = D[f]; ti = re.sub(r"\.\w+$", "", x["title"][5:]); pd = re.search("public|CC0", x["license"], re.I)
    if not pd: CR.append((x["license"], x["author"].split(" from ")[0]))
vc = E / "video/credits.json"; VD = json.load(open(vc, encoding="utf-8")) if vc.exists() else {}
for f, x in VD.items():
    if any(s[3] == f for s in m.SHOTS) and not re.search("public|CC0", x["license"], re.I): CR.append((x["license"], x["author"]))
sys.path.insert(0, str(E)); MU = []
if (E / "pages.py").exists():
    import pages; MU = sorted({f[:-4].replace("_", " ") for _, f, _ in getattr(pages, "MUSIC", [])})
MU = ["", "▼音楽", ", ".join(MU) + " / Kevin MacLeod（Incompetech）CC BY 4.0"] if MU else []
LI = [f"{l}：" + "、".join(dict.fromkeys(a for q, a in CR if q == l)) for l in sorted({q for q, _ in CR})]     # джерел і довгих посилань в описі немає: ліміт YouTube 5000 БАЙТІВ (прохання користувача 25.12.2026)
desc = "\n".join([B["DESC"], "", "▼目次"] + [f"{int(t // 60)}:{int(t % 60):02d} {n}" for t, n in CH] + ["", "▼この動画について", B["NOTES"], "", "▼写真と映像の作者（Wikimedia Commons、サイズ調整・抜粋）", *LI, *MU, "", B["HASHTAGS"]])
T = B["TITLES"].splitlines(); tg = B["TAGS"]
(E / "metadata.txt").write_text("\n".join(["=== НАЗВИ (A/B/C) ===", *T, "", "=== ОПИС ===", desc, "", "=== ТЕГИ ===", tg, "", "=== ЗАКРІПЛЕНИЙ КОМЕНТАР ===", B["PINNED"], "", "=== ГАЛОЧКИ В STUDIO ===", "Для дітей: ні · Мова: японська · Категорія: освіта · Коментарі: увімкнено · Субтитри: завантажити .srt", "Змінений або синтетичний контент (ШІ): так. Для мальованих сцен це не обов'язково, але голос теж від ШІ, а правила про нього прямо не кажуть. На охоплення й монетизацію відповідь «так» не впливає."]) + "\n", encoding="utf-8")
print("назви:", [len(t) for t in T], "| опис", len(desc), "/5000, байтів", len(desc.encode()), "| теги", len(tg), "/500 | фото з підписом", len(CR), "| глави", "справжні" if real else "приблизні"); print("кутові дужки:", bool(re.search("[<>]", desc)))
if re.search(r"https?://|www\.|\w\.(com|org|net|jp)\b", desc): sys.exit("В ОПИСІ Є ПОСИЛАННЯ: канал без підтвердження, YouTube їх не приймає")
if len(desc.encode()) > 4900: sys.exit(f"ОПИС ЗАВЕЛИКИЙ: {len(desc.encode())} байтів, треба до 4900")
