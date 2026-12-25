"""Довкола Flow: перегенерація невдалих і додаткові малюнки, той самий стиль епізоду.
  python flow_redo.py <епізод> <slug> redo.json     redo.json: {"line_048": "новий опис сцени" або "" (той самий опис)}
Далі: cd <slug>/agent_A && python flow_runner.py (лише якщо користувач дозволив), потім art.py."""
import sys, json, pathlib, importlib.util, re
import flow_pack_tpl as t
E = pathlib.Path(sys.argv[1]).resolve(); slug = sys.argv[2]; J = json.loads(pathlib.Path(sys.argv[3]).read_text(encoding="utf-8")); ROOT = pathlib.Path("E:/YouTube/Antigravity generator img")
sp = importlib.util.spec_from_file_location("sh", E / "shots.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); RULE = re.search(r'RULE = "(.*?)"\n', pathlib.Path(__file__).with_name("flow_pack.py").read_text(encoding="utf-8")).group(1); c, P = {}, {}
for s in m.SHOTS:
    if s[1] in "GC": c[s[0]] = c.get(s[0], 0) + 1; P[f"line_{s[0]:03d}{'' if c[s[0]] == 1 else '_' + str(c[s[0]])}"] = s[3]
t.write(ROOT / slug, slug, [dict(id=i, file=f"{k}.jpg", prompt=f"{m.STYLE} Scene: {v or P[k]}.{RULE}", edits=[]) for i, (k, v) in enumerate(J.items())]); print(ROOT / slug, len(J))
