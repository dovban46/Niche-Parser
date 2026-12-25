"""HTML → PNG через встановлений Chrome (шрифти каналу підключені). shot(html, w, h, out, transparent=False, scale=1)"""
import pathlib, tempfile, os
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parents[1]; FD = ROOT / "brand/fonts"
F = {"Dela": "DelaGothicOne-Regular.ttf", "Yusei": "YuseiMagic-Regular.ttf", "Noto": "NotoSansJP-VF.ttf", "Zen": "ZenKakuGothicNew-Black.ttf", "ZenB": "ZenKakuGothicNew-Bold.ttf", "MP": "MPLUS1p-Black.ttf", "MPX": "MPLUS1p-ExtraBold.ttf", "Rock": "RocknRollOne-Regular.ttf", "SA": "ShipporiAntique-Regular.ttf", "SM": "ShipporiMinchoB1-ExtraBold.ttf", "BIZ": "BIZUDPGothic-Bold.ttf", "BIZR": "BIZUDPGothic-Regular.ttf", "Potta": "PottaOne-Regular.ttf", "Dot": "DotGothic16-Regular.ttf", "Anton": "Anton-Regular.ttf", "Oswald": "Oswald-VF.ttf", "ZenA": "ZenAntique-Regular.ttf"}
CSS = "".join(f"@font-face{{font-family:{k};src:url('{(FD / v).as_uri()}');font-weight:100 900}}" for k, v in F.items()) + "*{margin:0;padding:0;box-sizing:border-box}html,body{overflow:hidden;background:transparent}"
_S = {}
def _page():
    if "b" not in _S:
        _S["p"] = sync_playwright().start(); _S["b"] = _S["p"].chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe", headless=True, args=["--allow-file-access-from-files", "--font-render-hinting=none"])
    return _S["b"]
def shot(html, w, h, out, transparent=False, scale=1):
    c = _page().new_context(viewport={"width": w, "height": h}, device_scale_factor=scale); p = c.new_page()
    t = pathlib.Path(tempfile.gettempdir()) / f"brand_{os.getpid()}_{pathlib.Path(out).stem}.html"
    t.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}body{{width:{w}px;height:{h}px;position:relative}}</style>{html}", encoding="utf-8")
    p.goto(t.as_uri()); p.evaluate("document.fonts.ready"); p.wait_for_timeout(120); pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
    p.screenshot(path=str(out), omit_background=transparent, clip={"x": 0, "y": 0, "width": w, "height": h}); c.close(); t.unlink()
def close():
    if "b" in _S: _S["b"].close(); _S["p"].stop(); _S.clear()
