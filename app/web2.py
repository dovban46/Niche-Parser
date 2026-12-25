"""SVG → PNG пачкою в одній вкладці Chrome (шрифти вантажаться раз) + перевірка тексту: виліт за край і накладання."""
import pathlib, tempfile, os
from web import CSS
from goods import DEFS
JS = """() => { const o=[], V=[...document.querySelectorAll('svg text')].filter(t=>!t.closest('[data-miss]')&&!t.closest('[data-free]')&&t.textContent.trim()).map(t=>{const r=t.getBoundingClientRect(),f=parseFloat(getComputedStyle(t).fontSize)||0;return {s:t.textContent,l:r.left,t:r.top+r.height*.2,r:r.right,b:r.bottom-r.height*.2}});
 for(const v of V) if(v.l<24||v.r>1896||v.t<14||v.b>1066) o.push('КРАЙ «'+v.s+'» '+[v.l,v.t,v.r,v.b].map(Math.round));
 for(let i=0;i<V.length;i++) for(let j=i+1;j<V.length;j++){const p=V[i],q=V[j],w=Math.min(p.r,q.r)-Math.max(p.l,q.l),h=Math.min(p.b,q.b)-Math.max(p.t,q.t); if(w>6&&h>5) o.push('НАКЛАДАННЯ «'+p.s+'» × «'+q.s+'»');} return o; }"""
def batch(L, scale=1.25):
    """L: [(body, out, transparent)]"""
    from playwright.sync_api import sync_playwright
    if not L: return {}
    warn = {}; f = pathlib.Path(tempfile.gettempdir()) / f"kit_{os.getpid()}.html"; f.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style><body><div id=r></div>" + "".join(f'<span style="font-family:{n};position:absolute;opacity:0">あ1</span>' for n in ("Zen", "Dela", "Oswald", "Yusei", "BIZ", "BIZR", "SM")), encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe", headless=True, args=["--allow-file-access-from-files", "--font-render-hinting=none"]); g = b.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=scale).new_page(); g.goto(f.as_uri()); g.evaluate("document.fonts.ready")
        for body, out, tr in L:
            g.evaluate("async h => { const r=document.getElementById('r'); r.innerHTML=h; await Promise.all([...r.querySelectorAll('image')].map(i=>{const m=new Image(); m.src=i.getAttribute('href'); return m.decode().catch(()=>0)})); await document.fonts.ready; await new Promise(f=>requestAnimationFrame(()=>requestAnimationFrame(f))); }", f'<svg width="1920" height="1080" viewBox="0 0 1920 1080" style="display:block">{DEFS}{body}</svg>')
            w = g.evaluate(JS)
            if w: warn[str(out)] = w
            g.screenshot(path=str(out), omit_background=tr)
        b.close()
    f.unlink(); return warn
