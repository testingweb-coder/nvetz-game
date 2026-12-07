"""Start-frame video on the NEXABOT API (Omni Flash 1.2). Needs env var NEXABOT_API_KEY (or NVETZ_API_KEY).

    python gen_nexabot.py "<prompt>" out.mp4 --start-frame canvas.png [--ratio 1] [--resolution 720] [--duration 5]
ratio 1 = 16:9, 2 = 9:16. 0.3 credits + 0.15 request fee a call; a failed job is refunded.
"""
import argparse, base64, json, os, sys, time, urllib.request
from pathlib import Path

API = "https://nexabot.id/api/v1"


def call(key, path, body=None, raw=False):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None,
                                 headers={"x-api-key": key, "Content-Type": "application/json",
                                          "User-Agent": "sprite-pipeline/1.0"})
    try:
        r = urllib.request.urlopen(req, timeout=300)
    except urllib.error.HTTPError as e:
        sys.exit(f"{e.code} {path}: {e.read().decode(errors='replace')[:500]}")
    return r.read() if raw else json.load(r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt"); ap.add_argument("out")
    ap.add_argument("--start-frame", required=True)
    ap.add_argument("--ratio", type=int, default=1); ap.add_argument("--resolution", type=int, default=720)
    ap.add_argument("--duration", type=int)
    a = ap.parse_args()
    key = os.environ.get("NEXABOT_API_KEY") or os.environ.get("NVETZ_API_KEY") or sys.exit("NEXABOT_API_KEY is not set")  # the key is kept as NVETZ_API_KEY here
    p = Path(a.start_frame)
    uri = f"data:image/{'png' if p.suffix.lower() == '.png' else 'jpeg'};base64," + base64.b64encode(p.read_bytes()).decode()
    body = {"model": "omni_flash", "mode": "sfv", "prompt": a.prompt, "ratio": a.ratio,
            "resolution": a.resolution, "media": [uri]}
    if a.duration: body["duration"] = a.duration
    t0 = time.time()
    res = call(key, "/api", body)
    if not res.get("ok"): sys.exit(json.dumps(res)[:500])
    jid = res["job_id"]; print("job", jid, "cost", res.get("credit_cost"), "balance", res.get("credit_balance"))
    while True:
        time.sleep(4)
        job = call(key, f"/jobs/{jid}")["job"]
        if job["status"] == "failed": sys.exit(f"failed: {job.get('error')}")
        if job["status"] == "done": break
    Path(a.out).write_bytes(call(key, f"/jobs/{jid}/download", raw=True))
    print(f"saved {a.out} {job.get('width')}x{job.get('height')} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
