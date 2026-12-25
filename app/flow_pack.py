"""Пакет кадрів для агента Antigravity.  python flow_pack.py <папка епізоду> <slug> [style]
   style → проба: 3 стилі × 3 сцени (9 кадрів, 0 кредитів). Без style → усі малюнки (G) + стартові кадри кліпів (C).
   Генерація: python flow_runner.py у теці agent_A. Запускати самому лише на пряме прохання користувача (дозвіл для v01 дано 25.12.2026)."""
import sys, json, shutil, pathlib, ast, importlib.util
ROOT = pathlib.Path("E:/YouTube/Antigravity generator img"); TB = pathlib.Path("E:/YouTube/video-factory-taboo/app/jp/flow.py"); RUN = ROOT / "v32_winter1000/agent_A/flow_runner.py"
E, slug, test = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2], len(sys.argv) > 3
sp = importlib.util.spec_from_file_location("sh", E / "shots.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
TPL = {t.targets[0].id: ast.literal_eval(t.value) for t in ast.parse(TB.read_text(encoding="utf-8")).body if isinstance(t, ast.Assign) and getattr(t.targets[0], "id", "") in ("_INSTR", "_START")}
STY = {"A": m.STYLE, "B": "1970s Japanese offset printed advertising poster, flat bold shapes, thick ink outlines, slightly misregistered print colours, visible halftone dots, cream paper, limited palette of ink black, faded teal, amber and warm grey, absolutely no red, no text, no letters, no numbers, no logos, wide composition.",
       "C": "warm Showa era picture book painting, watercolour and coloured pencil on rough cream paper, soft evening light, gentle faces, limited palette of ink black, faded teal, amber and warm grey, absolutely no red, no text, no letters, no numbers, no logos, wide composition."}
RULE = " Every person is anonymous and fictional. Guitars have six strings and correct proportions. All papers, posters, signs, labels and screens are blank. Japanese people have black hair; hands have five fingers."
P = [s for s in m.SHOTS if s[1] in "GC"]; items = []
if test:
    for k, st in STY.items():
        for n in (5, 34, 70):
            s = next(s for s in P if s[0] == n); items.append(dict(file=f"style_{k}_{n:03d}.jpg", prompt=f"{st} Scene: {s[3]}.{RULE}"))
else:
    c = {}
    for s in P: c[s[0]] = c.get(s[0], 0) + 1; items.append(dict(file=f"line_{s[0]:03d}{'' if c[s[0]] == 1 else '_' + str(c[s[0]])}.jpg", prompt=f"{m.STYLE} Scene: {s[3]}.{RULE}"))
for i, x in enumerate(items): x.update(id=i, edits=[])
B = ROOT / slug; A = B / "agent_A"; (A / "out").mkdir(parents=True, exist_ok=True)
json.dump(dict(job=f"{slug}_A", aspect="16:9", items=[dict(id=x["id"], file=x["file"], prompt=x["prompt"], edits=[]) for x in items]), open(A / "prompts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
shutil.copy(RUN, A / "flow_runner.py"); (A / "cdp.txt").write_text("9222", encoding="utf-8")
(A / "INSTRUCTIONS.md").write_text(TPL["_INSTR"].format(role="A", slug=slug, folder=str(A), n_items=len(items), n_files=len(items)), encoding="utf-8")
(B / "START_HERE.md").write_text(TPL["_START"].format(slug=slug, n=len(items), base=str(B)), encoding="utf-8")
print(B, "кадрів:", len(items), "| назви унікальні:", len({x["file"] for x in items}) == len(items))
