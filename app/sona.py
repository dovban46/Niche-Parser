"""Озвучка через SONA PRO.  python sona.py <текст.txt> <вихід без розширення> [--voice hikari] [--speed 1.0] [--from N --to M] [--quote]
Ключ SONA_API_KEY у .env проєкту. Пише .mp3 (192 кбіт/с, 48 кГц), .json (час фраз), .srt і .sona.json (номер задачі, списання).
Готовий .mp3 не перезаписується: повторно не озвучуємо."""
import sys, os, json, time, argparse, hashlib, pathlib, urllib.request, urllib.error
ROOT = pathlib.Path(__file__).resolve().parents[1]; API = "https://api.sonapro.ai"
VOICES = {"hikari": "sona_9c0b1c32a022", "aoi": "sona_ca8cb3e50e08"}

def key():
    k = os.environ.get("SONA_API_KEY")
    if not k:
        for l in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
            if l.startswith("SONA_API_KEY="): k = l.split("=", 1)[1].strip()
    return k or sys.exit("Нема SONA_API_KEY у .env")

def call(method, path, body=None, raw=False):
    r = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                               headers={"X-API-Key": key(), "Content-Type": "application/json", "User-Agent": "tts-client/1.0"})
    for n in range(5):
        try:
            with urllib.request.urlopen(r, timeout=60) as f: d = f.read()
            return d if raw else json.loads(d)
        except urllib.error.HTTPError as e:
            t = e.read().decode("utf-8", "replace")[:600]
            if e.code == 402: sys.exit("SONA: кредити закінчилися. " + t)
            if e.code in (429, 502, 503) and n < 4: time.sleep(5 * (n + 1)); continue
            sys.exit(f"SONA {e.code} {method} {path}: {t}")

def main():
    a = argparse.ArgumentParser(); a.add_argument("text"); a.add_argument("out"); a.add_argument("--voice", default="hikari")
    a.add_argument("--speed", type=float, default=1.0); a.add_argument("--from", dest="a", type=int, default=1); a.add_argument("--to", dest="b", type=int, default=0)
    a.add_argument("--emotion"); a.add_argument("--quote", action="store_true"); a = a.parse_args()
    L = pathlib.Path(a.text).read_text(encoding="utf-8").splitlines(); text = "\n".join(L[a.a - 1:a.b or None]).strip()
    out = pathlib.Path(a.out); mp3 = out.with_name(out.name + ".mp3")
    body = {"text": text, "voice": VOICES.get(a.voice, a.voice), "language": "ja", "model": "sona-3.6", "format": "mp3", "bitrate": 192000,
            "sample_rate": 48000, "speed": a.speed, "subtitles": True, "billing_source": "credits", "name": out.name}
    if a.emotion: body["emotion"] = a.emotion
    if a.quote: print(json.dumps(call("POST", "/v1/tts/quote", body), ensure_ascii=False)); return
    if mp3.exists(): sys.exit(f"{mp3} уже є, повторно не озвучую")
    out.parent.mkdir(parents=True, exist_ok=True)
    body["client_request_id"] = hashlib.sha1(json.dumps(body, sort_keys=True).encode()).hexdigest()  # повтор запиту не списує вдруге
    job = call("POST", "/v1/tts", body); jid = job["job_id"]; print(out.name, "задача", jid, flush=True); t0 = time.time()
    while True:
        s = call("GET", f"/v1/tts/{jid}"); st = s.get("status")
        if st == "done": break
        if st in ("failed", "error", "cancelled", "canceled"): sys.exit(f"{out.name}: {json.dumps(s, ensure_ascii=False)[:600]}")
        if time.time() - t0 > 1500: sys.exit(f"{out.name}: ще не готово, задача {jid}, статус {st}")
        time.sleep(3)
    mp3.write_bytes(call("GET", f"/v1/tts/{jid}/audio", raw=True))
    for f in ("json", "srt"): out.with_name(f"{out.name}.{f}").write_bytes(call("GET", f"/v1/tts/{jid}/subtitles?format={f}", raw=True))
    out.with_name(out.name + ".sona.json").write_text(json.dumps({"request": body, "status": s}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(out.name, "готово,", len(text), "знаків,", round(time.time() - t0), "с, списання:", json.dumps(s.get("billing") or s.get("cost"), ensure_ascii=False))

if __name__ == "__main__": main()
