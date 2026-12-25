"""Бібліотека предметів каналу: намальовані речі без тла (PNG з прозорістю), спільні для всіх відео.
  python objects.py pack [slug]     пакет Flow лише з тих предметів, яких ще немає в library/objects
  python objects.py cut <папка out> вирізає біле тло → library/objects/<назва>.png і _sheet.jpg
Новий предмет = новий рядок в OBJ."""
import sys, json, shutil, pathlib, numpy as np, cv2
R = pathlib.Path(__file__).resolve().parents[1]; LIB = R / "library/objects"; ROOT = pathlib.Path("E:/YouTube/Antigravity generator img")
STY = "1970s Japanese offset printed catalogue illustration of a single object, flat bold shapes, thick ink outlines, visible halftone dots, limited palette of ink black, faded teal, amber, cream and warm grey, absolutely no red, no text, no letters, no numbers, no logos. The object is centred, complete, fully inside the picture with wide empty margins, isolated on a plain pure white background, no floor, no shadow, no other objects. Object: "
OBJ = dict(
 cow="a friendly black and white dairy cow standing, side view", barn="a tiny old wooden japanese cowshed with an open sliding door, front three quarter view", factory="a large 1980s factory building with a saw tooth roof and chimney",
 office="a narrow 1960s tokyo office building with a shop front, blank sign", school="a small wooden japanese school building", udon="an old hand cranked cast iron noodle cutting machine", motor="an old washing machine electric motor with a small grinding wheel and belt",
 lamp="a 1960s fluorescent tube ceiling lamp with a pull cord", bed="a simple wooden bed with a mattress and blanket", chair="a simple wooden chair", jukebox="a round topped 1960s jukebox, blank panels",
 purse="an old japanese clasp coin purse, open", coins="a tall stack of plain coins", scales="an antique brass balance scale with two empty pans, perfectly level, front view", envelope="a blank sealed envelope with a round postmark smudge",
 cassette="a blank compact cassette tape, front view", flexi="a thin flexible vinyl record sheet slightly bent", gavel="a wooden auction gavel on its round block", finger="a hand pointing straight up with the index finger",
 hand="an open left hand with fingers spread wide, palm facing the viewer", hand_neck="a left hand gripping an electric guitar neck, seen from the front, only hand and a short piece of neck", crate="a wooden shipping crate, closed",
 baby="a cute swaddled japanese baby, whole body", classical="a classical nylon string acoustic guitar, front view, upright", classical_parts="an exploded view of a classical guitar, top, back, sides, neck, bridge and tuning machines laid out separately",
 electric_parts="an exploded view of a single cut electric guitar, body, neck, two pickups, bridge, knobs, wires and screws laid out separately", palette="a painter's wooden palette with paint blobs and two brushes", ship="a 1960s cargo ship at sea, side view",
 notebook="an open blank spiral notebook lying flat, seen straight from above", pencil="a wooden pencil, diagonal", badge="a blank rectangular name badge with a pin clip, front view", contract="a blank sheet of contract paper with an empty signature line and a fountain pen",
 folder="a thick brown paper case folder tied with string, closed", gift="a tiny gift box with a big teal ribbon", scissors="a pair of open metal scissors", signboard="a wide blank wooden signboard hanging from two ropes", magnet="a bar magnet and a round copper wire coil side by side",
 amp="a small 1960s guitar amplifier with one speaker, front view", stand="an empty guitar stand", wallet_man="a tired young japanese office worker in a suit looking into his empty wallet, full body", boy="a japanese high school boy in a black uniform holding a guitar case, full body, standing",
 heads="five japanese high school boys in black uniforms seen as a row of heads and shoulders, all staring at the viewer with surprised faces")
def pack(slug="showa_objects"):
    import flow_pack_tpl as t
    items = [dict(id=i, file=f"{k}.jpg", prompt=STY + v + ".", edits=[]) for i, (k, v) in enumerate((k, v) for k, v in OBJ.items() if not (LIB / f"{k}.png").exists())]
    t.write(ROOT / slug, slug, items); print(ROOT / slug, len(items))
def cut(folder):
    LIB.mkdir(parents=True, exist_ok=True); done = []
    for f in sorted(pathlib.Path(folder).glob("*.jpg")):
        im = cv2.imread(str(f)); h, w = im.shape[:2]; im = cv2.resize(im, (w * 2, h * 2), interpolation=cv2.INTER_CUBIC); h, w = im.shape[:2]
        near = (im.min(2) > 226) & (im.max(2).astype(int) - im.min(2) < 26); m = near.astype(np.uint8); ff = np.zeros((h + 2, w + 2), np.uint8); bg = np.zeros((h, w), np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=4); edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        hole = [k for k in range(1, n) if k not in edge and st[k, 4] > 700 and np.median(im[lab == k], 0).min() >= 249]      # дірки в предметі: чисто біле, папір предмета кремовий
        bg = np.isin(lab, [k for k in edge if m[lab == k].any()] + hole).astype(np.uint8) * 255; fg = 255 - bg
        n, lab, st, _ = cv2.connectedComponentsWithStats((fg > 0).astype(np.uint8)); big = st[1:, 4].max() if n > 1 else 0
        keep = np.isin(lab, [k for k in range(1, n) if st[k, 4] > max(300, big * .002)]).astype(np.uint8) * 255; a = cv2.GaussianBlur(cv2.erode(keep, np.ones((3, 3), np.uint8)), (0, 0), 1.1)
        ys, xs = np.where(a > 8)
        if not len(ys): print("ПОРОЖНЬО", f.name); continue
        s = np.s_[max(0, ys.min() - 4):ys.max() + 5, max(0, xs.min() - 4):xs.max() + 5]; cv2.imwrite(str(LIB / f"{f.stem}.png"), np.dstack([im, a])[s]); done.append(f.stem); touch = [ys.min() < 6, ys.max() > h - 7, xs.min() < 6, xs.max() > w - 7]
        if any(touch): print("торкається краю:", f.stem, touch)
    L = sorted(LIB.glob("*.png")); L = [p for p in L if p.stem != "_sheet"]; W = np.full(((len(L) + 7) // 8 * 200, 8 * 240, 3), (180, 205, 160), np.uint8)
    for i, p in enumerate(L):
        x = cv2.imread(str(p), -1); k = min(225 / x.shape[1], 165 / x.shape[0]); x = cv2.resize(x, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); y0, x0 = i // 8 * 200 + 4, i % 8 * 240 + 6; r = W[y0:y0 + x.shape[0], x0:x0 + x.shape[1]]; al = x[..., 3:] / 255; r[:] = r * (1 - al) + x[..., :3] * al; cv2.putText(W, p.stem, (x0, y0 + 188), 0, .5, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.imwrite(str(LIB / "_sheet.jpg"), W); print("вирізано", len(done), "| усього", len(L))
if __name__ == "__main__": pack(*sys.argv[2:]) if sys.argv[1] == "pack" else cut(sys.argv[2])
