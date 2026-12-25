"""Незалежна перевірка вимови: розпізнає mp3 безкоштовним розпізнаванням SONA.  python sona_check.py <файл.mp3>
Пише .asr.txt поруч."""
import sys, json, time, uuid, pathlib, urllib.request
from sona import key, call, API
p = pathlib.Path(sys.argv[1]); b = uuid.uuid4().hex
d = (f'--{b}\r\nContent-Disposition: form-data; name="language"\r\n\r\nja\r\n--{b}\r\nContent-Disposition: form-data; name="file"; filename="{p.name}"\r\n'
     'Content-Type: audio/mpeg\r\n\r\n').encode() + p.read_bytes() + f"\r\n--{b}--\r\n".encode()
r = urllib.request.Request(API + "/v1/audio/dub-source", data=d, headers={"X-API-Key": key(), "Content-Type": f"multipart/form-data; boundary={b}", "User-Agent": "tts-client/1.0"})
j = json.loads(urllib.request.urlopen(r, timeout=120).read())["job_id"]; t = time.time()
while (s := call("GET", f"/v1/tts/{j}")).get("status") != "done":
    if s.get("status") in ("failed", "error") or time.time() - t > 600: sys.exit(json.dumps(s, ensure_ascii=False)[:500])
    time.sleep(3)
x = call("GET", f"/v1/tts/{j}/transcript"); out = "\n".join(z.get("text", "") for z in x.get("sentences", [])) or x.get("text", "")
p.with_suffix(".asr.txt").write_text(out + "\n", encoding="utf-8"); print("==", p.name, s.get("gender"), "\n" + out)
