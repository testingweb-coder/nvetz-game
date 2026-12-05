"""Extend a scene with aiport image-to-image. Needs env var AIPORT_API_KEY.
Usage: python aiport_edit.py <seed.png> <out.png> "<prompt>" [aspect_ratio] [resolution]
Steps: upload the seed -> POST img2img -> poll the job until done -> download result_url.
"""
import os
import sys
import time

import requests

BASE = "https://aiport.id/v1"


def main():
    key = os.environ.get("AIPORT_API_KEY")
    if not key:
        sys.exit("AIPORT_API_KEY is not set")
    seed, out, prompt = sys.argv[1], sys.argv[2], sys.argv[3]
    aspect = sys.argv[4] if len(sys.argv) > 4 else "16:9"
    resolution = sys.argv[5] if len(sys.argv) > 5 else "2k"
    headers = {"Authorization": "Bearer " + key}

    with open(seed, "rb") as f:
        up = requests.post(f"{BASE}/image/upload", headers=headers,
                           files={"file": (os.path.basename(seed), f, "image/png")}, timeout=120)
    if not up.ok:
        sys.exit(f"upload HTTP {up.status_code}: {up.text[:500]}")
    seed_url = up.json()["url"]
    print("uploaded:", seed_url)

    job = requests.post(f"{BASE}/image/img2img", headers={**headers, "Content-Type": "application/json"},
                        json={"prompt": prompt, "images": [seed_url], "model": "gpt-image-2-img2img",
                              "aspect_ratio": aspect, "resolution": resolution}, timeout=120)
    if not job.ok:
        sys.exit(f"img2img HTTP {job.status_code}: {job.text[:500]}")
    job_id = job.json()["job_id"]
    print("job:", job_id)

    deadline = time.time() + 600
    while time.time() < deadline:
        time.sleep(4)
        st = requests.get(f"{BASE}/jobs/{job_id}", headers=headers, timeout=60)
        if not st.ok:
            sys.exit(f"poll HTTP {st.status_code}: {st.text[:500]}")
        data = st.json()
        if data.get("status") == "done":
            img = requests.get(data["result_url"], timeout=300)
            img.raise_for_status()
            with open(out, "wb") as f:
                f.write(img.content)
            print(f"wrote {out}")
            return
        if data.get("status") == "failed":
            sys.exit(f"job failed: {data}")
    sys.exit("timed out waiting for job")


if __name__ == "__main__":
    main()
