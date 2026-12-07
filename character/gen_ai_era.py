"""Generate images with the ai-era Studio API (docs: https://ai-era.id/docs/studio-api). Needs env var AIERA_API_KEY.

    python gen_ai_era.py "a red apple on a marble table" out.png
    python gen_ai_era.py "prompt" out.png --ref style.jpg --aspect 16:9 --resolution 2k --n 2

No "gpt-image-2.5" model on this API. ms-flare (Marketing Studio 2.5 Flare) is the GPT Image 2.5 tier.
List models and their aspects/resolutions/qualities: GET /v1/studio/models.
--ref takes a local file (uploaded first) or a public https link. With --n above 1, images are saved as out.png,
out-2.png, ...
"""
import argparse
import base64
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

BASE = "https://api.ai-era.id/v1/studio"


def call(key, path, body=None):
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body else None, headers={
        "Authorization": "Bearer " + key, "Content-Type": "application/json",
        "User-Agent": "curl/8.0"})  # urllib's default agent gets 403 here
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)


def upload(key, ref):
    if ref.startswith("https://"):
        return ref
    res = call(key, "/uploads", {"data_base64": base64.b64encode(Path(ref).read_bytes()).decode(),
                                 "filename": Path(ref).name})
    return res.get("asset_id") or res["id"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("out")
    ap.add_argument("--model", default="ms-flare")
    ap.add_argument("--ref", action="append", default=[])
    ap.add_argument("--aspect")
    ap.add_argument("--resolution")
    ap.add_argument("--quality")
    ap.add_argument("--n", type=int, default=1)
    ap.add_argument("--start-frame", help="video: the clip starts on this image (makes it a /videos request)")
    ap.add_argument("--duration", type=int, help="video: seconds")
    a = ap.parse_args()

    key = os.environ.get("AIERA_API_KEY")
    if not key:
        sys.exit("AIERA_API_KEY is not set")

    video = bool(a.start_frame or a.duration)
    body = {"model": a.model, "prompt": a.prompt} if video else {"model": a.model, "prompt": a.prompt, "n": a.n, "wait": 60}
    for k in ("aspect", "resolution", "quality", "duration"):
        if getattr(a, k):
            body[k] = getattr(a, k)
    if a.ref:
        body["references"] = [upload(key, r) for r in a.ref]
    if a.start_frame:
        body["start_frame"] = upload(key, a.start_frame)
    res = call(key, "/videos" if video else "/images", body)
    for _ in range(90):  # images: wait caps at 60 s; poll the request after that (video always polls)
        if res.get("status") in ("completed", "failed"):
            break
        time.sleep(10)
        res = call(key, f"/requests/{res['id']}")
    outs = [o for g in res.get("generations", []) for o in g.get("outputs", [])]
    if not outs:
        sys.exit("no image in reply: " + json.dumps(res)[:800])
    print("charged Rp", res.get("charged_idr"))
    out = Path(a.out)
    for i, o in enumerate(outs):
        p = out if i == 0 else out.with_name(f"{out.stem}-{i + 1}{out.suffix}")
        dl = urllib.request.Request(o["url"], headers={"User-Agent": "curl/8.0"})
        with urllib.request.urlopen(dl, timeout=300) as r:
            p.write_bytes(r.read())
        print("saved", p, o.get("width"), "x", o.get("height"))


if __name__ == "__main__":
    main()
