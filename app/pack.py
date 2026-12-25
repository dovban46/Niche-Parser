"""Готове відео → videos/<NN_назва>/: python pack.py <епізод>. Відео, субтитри, превю і ОДИН файл «ДАНІ ДЛЯ ВІДЕО.html»:
усі тексти з кнопкою «Копіювати» й українським перекладом. Переклад: <епізод>/ua.json, радимі обкладинки: <епізод>/thumbs/pick.json."""
import sys, re, json, shutil, os, pathlib, html
E = pathlib.Path(sys.argv[1]).resolve(); n = E.name.lstrip("v"); D = E.parents[1] / "videos" / n; P = D / "превю"; O = P / "інші варіанти"; e = html.escape
if not (E / "video_final.mp4").exists(): sys.exit("video_final.mp4 ще немає: спершу make.py <епізод> final")
U = json.loads((E / "ua.json").read_text(encoding="utf-8")) if (E / "ua.json").exists() else sys.exit("немає ua.json: українського перекладу назв, опису, тегів, коментаря й обкладинок")
O.mkdir(parents=True, exist_ok=True)
def cp(a, b):                                                       # недокопійований файл не зіпсує готовий
    if b.exists() and (b.stat().st_size, int(b.stat().st_mtime)) == (a.stat().st_size, int(a.stat().st_mtime)): return
    shutil.copy2(a, str(b) + ".tmp"); os.replace(str(b) + ".tmp", b)
cp(E / "video_final.mp4", D / f"{n}.mp4"); cp(E / "captions_ja.srt", D / "субтитри_ja.srt")
S = re.split(r"^=== (.+?) ===\n", (E / "metadata.txt").read_text(encoding="utf-8"), flags=re.M)[1:]; M = {h.split()[0]: b.strip() for h, b in zip(S[::2], S[1::2])}
A = {int(f.stem[1:]): f for f in sorted((E / "thumbs").glob("t[0-9]*.png"))}; q = E / "thumbs/pick.json"; K = json.loads(q.read_text()) if q.exists() else list(A)[:3]
[f.unlink() for f in [*P.glob("превю_*.png"), *O.glob("варіант_*.png")]]; I = []
for i, k in enumerate(K, 1): cp(A[k], P / f"превю_{i}.png"); I.append((f"превю/превю_{i}.png", f"превю_{i}.png", U["thumbs"][str(k)]))
R = [(f"превю/інші варіанти/варіант_{k:02d}.png", f"варіант_{k:02d}.png", U["thumbs"][str(k)]) for k in A if k not in K]
for k, (_, f, _) in zip([k for k in A if k not in K], R): cp(A[k], O / f)
N = 0
def box(ja, ua, small=""):
    global N; N += 1; return f'<div class="b"><div class="h"><span>{small or "Японський текст для YouTube"}</span><button type="button" data-t="t{N}">Копіювати</button></div><pre id="t{N}" lang="ja">{e(ja)}</pre><div class="ua"><b>Переклад</b><p>{e(ua)}</p></div></div>'
T = M["НАЗВИ"].split("\n"); G = M["ОПИС"]; parts = [x.strip() for x in re.split(r"\n(?=▼)", G)]; tt = lambda L: "".join(f'<figure><img src="{e(p)}" alt="{e(u)}"><figcaption><b>{e(f)}</b>{e(u)}</figcaption></figure>' for p, f, u in L)
if len(T) != len(U["titles"]) or len(parts) != len(U["desc"]): sys.exit(f"ua.json не збігається з metadata.txt: назв {len(T)}/{len(U['titles'])}, частин опису {len(parts)}/{len(U['desc'])}")
N += 1; desc = f'<div class="b"><div class="h"><span>Увесь опис одним текстом</span><button type="button" data-t="t{N}">Копіювати весь опис</button></div><pre id="t{N}" lang="ja" class="off">{e(G)}</pre>' + "".join(f'<div class="two"><pre lang="ja">{e(j)}</pre><div class="ua"><p>{e(u)}</p></div></div>' for j, u in zip(parts, U["desc"])) + "</div>"
X = [("Файли", f'<p>Відео: <b>{n}.mp4</b><br>Субтитри: <b>субтитри_ja.srt</b> (у Studio: Субтитри → Завантажити файл → З часовими мітками, мова японська)</p>'),
     ("Назва", "<p>Перша назва основна. Дві інші запасні: їх можна поставити на тест або вибрати замість першої.</p>" + "".join(box(j, u, "Основна назва" if i == 0 else f"Запасна назва {i}") for i, (j, u) in enumerate(zip(T, U["titles"])))),
     ("Опис", "<p>Натисніть кнопку один раз: скопіюється весь опис. Нижче він розбитий на частини лише для того, щоб ви бачили, що там написано.</p>" + desc),
     ("Обкладинка", f"<p>Ці три раджу поставити на тест. Файли лежать у теці «превю».</p><div class='g'>{tt(I)}</div><details><summary>Інші варіанти ({len(R)})</summary><div class='g'>{tt(R)}</div></details>"),
     ("Теги", "<p>Поле «Теги» внизу сторінки, після кнопки «Показати більше».</p>" + box(M["ТЕГИ"], U["tags"])),
     ("Налаштування", '<table><tr><td>Відео для дітей</td><td>Ні</td></tr><tr><td>Контент, створений ШІ (змінений або синтетичний)</td><td>Так</td></tr><tr><td>Мова відео</td><td>Японська</td></tr><tr><td>Категорія</td><td>Освіта</td></tr><tr><td>Коментарі</td><td>Увімкнено</td></tr></table>'),
     ("Закріплений коментар", "<p>Опублікуйте його під відео одразу після виходу й закріпіть.</p>" + box(M["ЗАКРІПЛЕНИЙ"], U["comment"]))]
CSS = """:root{--bg:#faf6ea;--c:#fffdf6;--ink:#1f1b17;--sub:#6b6256;--ln:#d8cfbb;--ac:#24777a}@media(prefers-color-scheme:dark){:root{--bg:#1c1916;--c:#26221e;--ink:#f1eadb;--sub:#b3a895;--ln:#463f36;--ac:#62b8b5}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 'Segoe UI',sans-serif}main{max-width:1040px;margin:0 auto;padding:36px 20px 80px}h1{font-size:30px;line-height:1.2;margin:0 0 6px;text-wrap:balance}h2{font-size:23px;margin:0 0 8px}section{border-top:2px solid var(--ink);padding-top:16px;margin-top:40px}p{margin:0 0 12px;max-width:75ch}
nav{display:flex;flex-wrap:wrap;gap:6px 18px;margin-top:16px}a{color:var(--ac)}.b{background:var(--c);border:1px solid var(--ln);border-radius:6px;padding:14px 16px;margin:12px 0}.h{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:8px;color:var(--sub);font-size:15px}
button{font:600 15px 'Segoe UI',sans-serif;background:var(--ac);color:var(--bg);border:0;border-radius:5px;padding:9px 16px;cursor:pointer;white-space:nowrap}button:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid var(--ink);outline-offset:2px}
pre{margin:0;white-space:pre-wrap;overflow-wrap:anywhere;font:17px/1.6 'Yu Gothic UI','Meiryo',sans-serif}.off{display:none}.ua{margin-top:10px;padding-top:10px;border-top:1px dashed var(--ln)}.ua b{color:var(--sub);font-size:15px;font-weight:600}.ua p{margin:0;white-space:pre-wrap}
.two{display:grid;grid-template-columns:1fr 1fr;gap:20px;border-top:1px solid var(--ln);padding:14px 0}.two pre{font-size:15px;max-height:420px;overflow:auto}.two .ua{margin:0;padding:0;border:0}
.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px;margin:12px 0}figure{margin:0}img{width:100%;display:block;border-radius:4px}figcaption{margin-top:6px}figcaption b{display:block;font-size:15px;color:var(--sub);font-weight:600}summary{cursor:pointer;color:var(--ac)}
table{border-collapse:collapse;width:100%;max-width:680px}td{padding:9px 0;border-bottom:1px solid var(--ln)}td+td{font-weight:700;padding-left:20px}@media(max-width:700px){.two{grid-template-columns:1fr}}"""
JS = """document.addEventListener('click',async v=>{const b=v.target.closest('button[data-t]');if(!b)return;const s=document.getElementById(b.dataset.t).textContent,o=b.dataset.o||(b.dataset.o=b.textContent);let ok=false;
const a=document.createElement('textarea');a.value=s;a.style.position='fixed';a.style.opacity=0;document.body.append(a);a.select();try{ok=document.execCommand('copy')}catch(_){}a.remove();if(!ok){try{await navigator.clipboard.writeText(s);ok=true}catch(_){}}
b.textContent=ok?'Скопійовано':'Не вийшло';setTimeout(()=>b.textContent=o,1600)})"""
H = f'<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Дані для відео {n}</title><style>{CSS}</style></head><body><main><h1>{e(U["name"])}</h1><p>Порядок розділів такий самий, як під час завантаження відео. Копіюйте японський текст, переклад лише для вас.</p><nav>' + "".join(f'<a href="#s{i}">{i}. {t}</a>' for i, (t, _) in enumerate(X, 1)) + "</nav>" + "".join(f'<section id="s{i}"><h2>{i}. {t}</h2>{b}</section>' for i, (t, b) in enumerate(X, 1)) + f"</main><script>{JS}</script></body></html>"
(D / "ДАНІ ДЛЯ ВІДЕО.html").write_text(H, encoding="utf-8")
old = D / "дані"                                                    # колишні окремі файли
if old.exists():
    [f.unlink() for f in old.glob("[1-5]_*.txt")]
    if not any(old.iterdir()): old.rmdir()
for f in sorted(D.rglob("*")):
    if f.is_file(): print(f.relative_to(D.parent), f"{f.stat().st_size / 1e6:.2f} МБ")
