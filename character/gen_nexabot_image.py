"""Image on the NEXABOT API (Nano Banana Pro 2.1). Needs env var NEXABOT_API_KEY (or NVETZ_API_KEY).

    python gen_nexabot_image.py "<prompt>" out.png [--ref a.png --ref b.png] [--aspect 16:9]
Up to 10 refs; aspects auto, 1:1, 16:9, 9:16, 4:5, 5:4, 3:2, 2:3 (no 21:9). 0.5 credits an image, refunded on 502.
Synchronous: the request waits until the image is ready (~30-60 s).
"""
import argparse, base64, json, os, sys, urllib.request
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt"); ap.add_argument("out")
    ap.add_argument("--ref", action="append", default=[])
    ap.add_argument("--aspect", default="auto")
    a = ap.parse_args()
    key = os.environ.get("NEXABOT_API_KEY") or os.environ.get("NVETZ_API_KEY") or sys.exit("NEXABOT_API_KEY is not set")
    uri = lambda p: f"data:image/{'png' if p.suffix.lower() == '.png' else 'jpeg'};base64," + base64.b64encode(p.read_bytes()).decode()
    body = {"prompt": a.prompt, "aspect": a.aspect, "images": [uri(Path(r)) for r in a.ref]}
    req = urllib.request.Request("https://nexabot.id/api/v1/image", data=json.dumps(body).encode(),
                                 headers={"x-api-key": key, "Content-Type": "application/json", "User-Agent": "sprite-pipeline/1.0"})
    try:
        res = json.load(urllib.request.urlopen(req, timeout=600))
    except urllib.error.HTTPError as e:
        sys.exit(f"{e.code}: {e.read().decode(errors='replace')[:500]}")
    if not res.get("ok"):
        sys.exit(json.dumps(res)[:500])
    dl = urllib.request.Request(res["image"]["url"], headers={"User-Agent": "sprite-pipeline/1.0"})
    Path(a.out).write_bytes(urllib.request.urlopen(dl, timeout=600).read())
    print("cost", res.get("credit_cost"), "balance", res.get("balance"), "saved", a.out, res["image"].get("width"), "x", res["image"].get("height"))


if __name__ == "__main__":
    main()
