"""Один вхід до всього процесу: python make.py <епізод> [крок]. Без кроку показує стан і наступну дію.
  voice   script.txt → voice.txt → озвучка → перевірка → timing → субтитри → розкадровка → метадані   (платно: лише з дозволу)
  build   нові малюнки й предмети → глибина → звіт → контактні листи
  final   повне відео → перевірка → метадані → готова тека videos/<епізод>"""
import sys, subprocess, pathlib, json, time
A = pathlib.Path(__file__).resolve().parent; E = pathlib.Path(sys.argv[1]).resolve(); step = sys.argv[2] if len(sys.argv) > 2 else ""; FL = pathlib.Path("E:/YouTube/Antigravity generator img"); slug = f"showa_{E.name}"
def run(*a):
    t = time.time(); print(f"── {a[0]} {' '.join(map(str, a[1:]))[-60:]}", flush=True); r = subprocess.run([sys.executable, str(A / a[0]), *map(str, a[1:])], cwd=A)
    if r.returncode: sys.exit(f"зупинка на {a[0]}")
    print(f"   {time.time() - t:.0f} с", flush=True)
outs = [p / "agent_A/out" for p in sorted(FL.glob(f"{slug}*"))]
if step == "voice":
    for s in ("voice_text", "sona", "sona_check", "timing", "captions", "shots_check", "meta"): run(f"{s}.py", E)
elif step == "build":
    for o in outs:
        if any(o.glob("line_*.jpg")): run("art.py", E, o)
    for o in sorted(FL.glob("showa_objects*/agent_A/out")):
        if any(o.glob("*.jpg")): run("objects.py", "cut", o)
    run("montage.py", E, "status"); run("montage.py", E, "sheet")
elif step == "final": run("montage.py", E, "render"); run("check.py", E); run("blank.py", E); run("meta.py", E); run("pack.py", E)
else:
    has = lambda p: (E / p).exists(); S = [("сценарій", has("script.txt")), ("озвучка", has("audio/timing.json")), ("розкадровка", has("shots.py")), ("сторінки", has("pages.py")), ("фото", has("photos/credits.json")), ("малюнки", f"{len(list((E / 'art').glob('line_*.jpg')))} шт."), ("відео", has("video_final.mp4")), ("метадані", has("metadata.txt"))]; print(*[f"{'✓' if v and v != '0 шт.' else '✗'} {n}{' ' + v if isinstance(v, str) else ''}" for n, v in S], sep="\n")
    if has("pages.py"): run("montage.py", E, "status")
