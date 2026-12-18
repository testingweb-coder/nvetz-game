"""Omni 1.2 video on the KZMartMY API (https://kzmart.my.id). Needs env var KZM_API_KEY (kzm_live_...).

    python gen_kzmart.py "<prompt>" out.mp4 --file a.png [--file b.png ...] [--mode i2v] [--ratio 16:9] [--resolution 720]
modes: t2v (no file), sfv (1 photo), i2v (1-5 photos), r2v (1 mp4). RM0.10 a job, ~15 s of video; a failed job is refunded.
Only one job may run at a time (409 otherwise).
"""
import argparse, os, sys, time
from pathlib import Path
import requests

BASE = "https://kzmart.my.id"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt"); ap.add_argument("out")
    ap.add_argument("--file", action="append", default=[])
    ap.add_argument("--mode", default="i2v"); ap.add_argument("--ratio", default="16:9")
    ap.add_argument("--resolution", default="720")
    a = ap.parse_args()
    key = os.environ.get("KZM_API_KEY") or sys.exit("KZM_API_KEY is not set")
    h = {"X-API-Key": key}
    files = [("files", (Path(f).name, open(f, "rb"), "video/mp4" if f.endswith(".mp4") else "image/png")) for f in a.file]
    r = requests.post(f"{BASE}/api/generate", headers=h, files=files or None, timeout=300,
                      data={"mode": a.mode, "prompt": a.prompt, "ratio": a.ratio, "resolution": a.resolution})
    if r.status_code != 200: sys.exit(f"{r.status_code}: {r.text[:500]}")
    res = r.json(); gid = res["id"]; print("job", gid, "cost", res.get("cost"), "balance", res.get("balance"), flush=True)
    while True:
        time.sleep(5)
        d = requests.get(f"{BASE}/api/generations/{gid}", headers=h, timeout=60).json()
        if d["status"] in ("done", "failed", "cancelled"): break
    if d["status"] != "done": sys.exit(f"job {gid}: {d['status']} {d.get('error')}")
    Path(a.out).write_bytes(requests.get(f"{BASE}/api/generations/{gid}/download", headers=h, timeout=600).content)
    print("saved", a.out)


if __name__ == "__main__":
    main()
