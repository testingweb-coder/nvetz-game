"""Extend a scene with the bynara Images edit endpoint (gpt-image-2). Needs env var NARA_API_KEY.
Usage: python nara_edit.py <seed.png> <out.png> "<prompt>" [size]
"""
import base64
import os
import sys

import requests

API = "https://api-images.bynara.id/v1/images/edits"


def main():
    key = os.environ.get("NARA_API_KEY")
    if not key:
        sys.exit("NARA_API_KEY is not set")
    seed, out, prompt = sys.argv[1], sys.argv[2], sys.argv[3]
    size = sys.argv[4] if len(sys.argv) > 4 else "2048x1024"
    with open(seed, "rb") as f:
        resp = requests.post(
            API,
            headers={"Authorization": "Bearer " + key},
            files={"image": (os.path.basename(seed), f, "image/png")},
            data={"model": "gpt-image-2", "prompt": prompt, "size": size,
                  "quality": "high", "response_format": "b64_json"},
            timeout=600,
        )
    if not resp.ok:
        sys.exit(f"HTTP {resp.status_code}: {resp.text[:500]}")
    b64 = resp.json()["data"][0]["b64_json"]
    with open(out, "wb") as f:
        f.write(base64.b64decode(b64))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
