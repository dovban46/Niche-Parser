"""Спільний запис пакета Flow: write(тека, slug, items)."""
import json, shutil, pathlib, ast
RUN = pathlib.Path(__file__).resolve().parent / "flow_runner.py"; TB = pathlib.Path("E:/YouTube/video-factory-taboo/app/jp/flow.py")
def write(base, slug, items):
    T = {t.targets[0].id: ast.literal_eval(t.value) for t in ast.parse(TB.read_text(encoding="utf-8")).body if isinstance(t, ast.Assign) and getattr(t.targets[0], "id", "") in ("_INSTR", "_START")}
    A = pathlib.Path(base) / "agent_A"; (A / "out").mkdir(parents=True, exist_ok=True)
    (A / "prompts.json").write_text(json.dumps(dict(job=f"{slug}_A", aspect="16:9", items=items), ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.copy(RUN, A / "flow_runner.py"); (A / "cdp.txt").write_text("9222", encoding="utf-8")
    (A / "INSTRUCTIONS.md").write_text(T["_INSTR"].format(role="A", slug=slug, folder=str(A), n_items=len(items), n_files=len(items)), encoding="utf-8")
    (pathlib.Path(base) / "START_HERE.md").write_text(T["_START"].format(slug=slug, n=len(items), base=str(base)), encoding="utf-8")
