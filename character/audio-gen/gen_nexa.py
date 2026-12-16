"""Render game SFX with nexabot's sound-effect API (needs env var NVETZ_API_KEY).

    python gen_nexa.py snap          # one request = 4 variations: nexa/snap-1.ogg ... snap-4.ogg

Copy a chosen variant to raw/<name>.<ext> (pack_sfx.py reads raw/*.wav|mp3 via ffmpeg) -- see pack_sfx.py.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

URL = "https://nexabot.id/api/v1/sound-effect"
# name: (prompt, seconds)
CLIPS = {
    "snap":  ("a big crocodile hissing angrily, then jaws snapping shut with a loud crack", 3),
    "rawr":  ("a tiger roaring loudly, one deep powerful roar", 3),
    "roar":  ("a large angry bulldog barking and growling aggressively", 3),
    "bee":   ("a cute cartoon bee knocked out in a kids game: a quick angry buzz that sputters out into a dizzy falling buzz, short", 2),
    "squirrel": ("a cartoon squirrel knocked out in a kids game: an angry chattering squeak that turns into a dizzy little whimper, short", 2),
    "snake": ("a cartoon snake knocked out in a kids game: a sharp angry hiss that turns into a dizzy deflating hiss, cute and short", 2),
    "rooster": ("a cartoon rooster knocked out in a kids game: a loud startled squawk and cluck that turns into a dizzy little bawk, short", 2),
    "turkey": ("a cartoon turkey knocked out in a kids game: a quick angry gobble gobble that trails off into a dizzy wobble, short", 2),
    "seagull": ("a cartoon seagull knocked out in a kids game: a sharp startled squawk that turns into a dizzy little cry, short", 2),
    "turtle": ("a cartoon turtle bonked in a kids game: a quick hollow wooden shell bonk and a short cute squeaky oof, bright and playful, no growl, short", 2),
}


def render(prompt, secs, out):
    req = urllib.request.Request(URL, data=json.dumps({"text": prompt, "duration": secs, "prompt_influence": 0.6}).encode(),
                                 headers={"x-api-key": os.environ["NVETZ_API_KEY"], "Content-Type": "application/json",
                                          "User-Agent": "curl/8.0"})
    try:
        res = json.load(urllib.request.urlopen(req, timeout=300))  # synchronous: docs say allow at least 2 minutes
    except urllib.error.HTTPError as e:
        sys.exit(f"nexabot HTTP {e.code}: " + e.read()[:500].decode("utf-8", "replace"))
    if not res.get("ok") or not res.get("clips"):
        sys.exit("nexabot error: " + json.dumps(res)[:500])
    for i, c in enumerate(res["clips"], 1):
        dl = urllib.request.Request(c["url"], headers={"User-Agent": "curl/8.0"})
        (out.parent / f"{out.name}-{i}.ogg").write_bytes(urllib.request.urlopen(dl, timeout=300).read())
    return res


def main():
    out = Path(__file__).parent / "nexa"
    out.mkdir(exist_ok=True)
    for n in sys.argv[1:]:
        prompt, secs = CLIPS[n]
        res = render(prompt, secs, out / n)
        print("saved", n, len(res["clips"]), "clips, credit", res.get("credit_cost"))


if __name__ == "__main__":
    main()
