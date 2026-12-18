"""Image (or video) on NEXABOT's NexaVids 2.0, paid from Premium Credit (0.15 a generation, refunded on failure).
Needs env var NEXABOT_API_KEY (or NVETZ_API_KEY).

    python gen_nexavids.py "<prompt>" out.png [--ref a.png ...] [--aspect 16:9] [--mode img]
Up to 3 refs (PNG/JPG/WEBP, 8 MB each); prompt up to 2000 characters; aspects 9:16 16:9 1:1 4:3 3:4 2:3 3:2.
Asynchronous: submits, polls the job every 5 s, downloads the result. At most 5 jobs run at once per account.
"""
import argparse, base64, json, os, sys, time, urllib.error, urllib.request
from pathlib import Path

BASE = "https://nexabot.id/api/v1/nexavids"
AGENT = {"User-Agent": "sprite-pipeline/1.0"}


def call(key, url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={"x-api-key": key, "Content-Type": "application/json", **AGENT})
    try:
        return json.load(urllib.request.urlopen(req, timeout=120))
    except urllib.error.HTTPError as e:
        return {"ok": False, "status": e.code, "error": e.read().decode(errors="replace")[:500],
                "retry": e.headers.get("Retry-After")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt"); ap.add_argument("out")
    ap.add_argument("--ref", action="append", default=[])
    ap.add_argument("--aspect", default="1:1")
    ap.add_argument("--mode", default="img")
    a = ap.parse_args()
    key = os.environ.get("NEXABOT_API_KEY") or os.environ.get("NVETZ_API_KEY") or sys.exit("NEXABOT_API_KEY is not set")
    mime = {".png": "png", ".webp": "webp"}
    uri = lambda p: f"data:image/{mime.get(p.suffix.lower(), 'jpeg')};base64," + base64.b64encode(p.read_bytes()).decode()
    body = {"mode": a.mode, "prompt": a.prompt, "aspect_ratio": a.aspect}
    if a.ref:
        body["images"] = [uri(Path(r)) for r in a.ref]
    for _ in range(30):  # 429: five jobs already running, or a submit within 2 s of another
        res = call(key, BASE, body)
        if res.get("status") != 429:
            break
        time.sleep(int(res.get("retry") or 10))
    if not res.get("ok"):
        sys.exit(json.dumps(res)[:600])
    jid = res["job_id"]
    print("job", jid, "premium balance", res.get("premium_credit_balance"), flush=True)
    for _ in range(240):
        time.sleep(5)
        job = call(key, f"{BASE}/{jid}").get("job") or {}
        if job.get("status") in ("done", "failed"):
            break
    if job.get("status") != "done":
        sys.exit(f"job {jid}: {job.get('status')} {job.get('error')} refunded={job.get('refunded')}")
    url = job.get("image_url") or job.get("video_url")
    Path(a.out).write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=300).read())
    print("saved", a.out, job.get("width"), "x", job.get("height"))


if __name__ == "__main__":
    main()
