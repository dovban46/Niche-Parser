"""Вставка Veo/Omni-кліпів замість початку готового відео (перші ~30 с): голос і решта відео лишаються.
Використання: python -m app.jp.veo_insert <video_in.mp4> <video_out.mp4> start1:clip1.mp4 start2:clip2.mp4 ... end:<секунда кінця вставки>
Приклад: ... 0:c1.mp4 8.1:c2.mp4 16.4:c3.mp4 24.2:c4.mp4 end:31.9
Кожен кліп обрізається до тривалості від свого старту до наступного (останній до end); якщо кліп коротший, його останній кадр заморожується."""
import subprocess, sys, tempfile
from pathlib import Path

def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip().split(",")
    w, h, r = int(out[0]), int(out[1]), out[2]
    num, den = r.split("/")
    return w, h, float(num) / float(den)

def main(argv):
    vin, vout = Path(argv[0]), Path(argv[1])
    pairs = []
    end = None
    for a in argv[2:]:
        k, v = a.split(":", 1) if not a.startswith("end:") else ("end", a[4:])
        if k == "end":
            end = float(v)
        else:
            pairs.append((float(k), Path(v)))
    assert end and pairs
    w, h, fps = probe(vin)
    tmp = Path(tempfile.mkdtemp())
    segs = []
    for i, (st, clip) in enumerate(pairs):
        nxt = pairs[i + 1][0] if i + 1 < len(pairs) else end
        d = nxt - st
        seg = tmp / f"s{i}.mp4"
        # кліп до потрібної довжини (заморозка останнього кадру, якщо кліп коротший)
        cd = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(clip)], capture_output=True, text=True).stdout.strip())
        k = min(max(d / cd, 1.0), 1.3) if d > cd else 1.0  # легке розтягування (до 30%), далі заморозка останнього кадру
        vf = f"scale={w}:{h}:flags=lanczos,setpts={k:.4f}*PTS,fps={fps},tpad=stop_mode=clone:stop_duration=10,trim=duration={d:.3f},setpts=PTS-STARTPTS,format=yuv420p"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(clip), "-vf", vf, "-an", "-c:v", "libx264", "-crf", "18", "-preset", "fast", str(seg)], check=True)
        segs.append(seg)
    rest = tmp / "rest.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{end:.3f}", "-i", str(vin), "-an", "-vf", f"fps={fps},format=yuv420p,setpts=PTS-STARTPTS", "-c:v", "libx264", "-crf", "18", "-preset", "fast", str(rest)], check=True)
    lst = tmp / "list.txt"
    lst.write_text("\n".join(f"file '{s.as_posix()}'" for s in segs + [rest]), encoding="utf-8")
    cat = tmp / "cat.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(cat)], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(cat), "-i", str(vin), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "23", "-preset", "medium", "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(vout)], check=True)
    print(vout)

if __name__ == "__main__":
    main(sys.argv[1:])
