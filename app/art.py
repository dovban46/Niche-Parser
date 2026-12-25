"""Малюнки Flow → епізод: копіює готові, рахує глибину, робить контактні листи для перевірки.
  python art.py <епізод> <папка out>    (повторний запуск бере лише нові й змінені)"""
import sys, pathlib, shutil, os, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
M = "E:/YouTube/video-factory-taboo/storage/models/depth_anything_v2_small_q.onnx"
def depth(s, im):
    n = s.get_inputs()[0].name; x = cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2RGB), (518, 518), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = np.squeeze(s.run(None, {n: x})[0]); d = cv2.GaussianBlur(cv2.dilate(d, np.ones((7, 7))), (0, 0), 5); a, b = np.percentile(d, (2, 98)); return np.clip((d - a) / (b - a + 1e-6), 0, 1).astype(np.float16)
def main(E, O):
    A = E / "art"; (A / "depth").mkdir(parents=True, exist_ok=True); new = []
    for f in sorted(O.glob("line_*.jpg")):
        g = A / f.name
        if not g.exists() or f.stat().st_mtime > g.stat().st_mtime + 1: shutil.copy2(f, g); (A / "depth" / f"{f.stem}.npy").unlink(missing_ok=True)
        if not (A / "depth" / f"{f.stem}.npy").exists(): new.append(g)
    if new:
        import onnxruntime as ort
        o = ort.SessionOptions(); o.intra_op_num_threads = 3; s = ort.InferenceSession(M, o, providers=["CPUExecutionProvider"])
        def one(g): im = cv2.imread(str(g)); c = .045; h, w = im.shape[:2]; np.save(A / "depth" / f"{g.stem}.npy", depth(s, im[int(h * c):int(h * (1 - c)), int(w * c):int(w * (1 - c))]))
        with ThreadPoolExecutor(2) as ex: list(ex.map(one, new))
        for p in range(0, len(new), 20):
            G = new[p:p + 20]; W = np.full(((len(G) + 3) // 4 * 276, 4 * 486, 3), 40, np.uint8)
            for i, g in enumerate(G): f = cv2.resize(cv2.imread(str(g)), (480, 270), interpolation=cv2.INTER_AREA); cv2.rectangle(f, (0, 0), (78, 20), (0, 0, 0), -1); cv2.putText(f, g.stem[5:], (4, 15), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); W[i // 4 * 276:i // 4 * 276 + 270, i % 4 * 486:i % 4 * 486 + 480] = f
            q = A / f"_check_{new[p].stem[5:]}.jpg"; cv2.imwrite(str(q), W, [1, 88]); print(q)
    print("малюнків", len(list(A.glob("line_*.jpg"))), "нових", len(new))
main(pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]))
