"""Levels 2 and 3's THE GATE IS OPEN! (1, 4 and 5 are clips of their own, rounder: pop3/prompt-goal-gate-*-2.txt, build_rooms.py goal-gate-kp ...).
For the new gates: each old plate's own sign (words.py keeps them in gate-gen/sign-<art>.png, cut from the
KZMartMY plate final/goal-gate-<art>.png before it was replaced) in front of its new open gate (gate-gen/open<n>.png, build_gates.py).
-> final/goal-gate-<art>.png, and the first picture of its clip for pop3/run.sh and build_pop3.py: pop3/start-goal-gate-<art>.png.

    python gate-gen/words.py [1 ...]    from character/
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ART = {1: "kp", 2: "ko", 3: "kb", 4: "kr"}
# the sign on the old plate, in its px
SIGN = {
    "kp": [(0, 420), (100, 395), (185, 392), (185, 428), (790, 428), (790, 392), (880, 392), (960, 460), (960, 640), (870, 740), (790, 740), (790, 702), (180, 702), (180, 740), (60, 740)],
    "ko": [(0, 380), (110, 350), (180, 398), (270, 412), (330, 404), (860, 404), (850, 350), (960, 420), (960, 560), (905, 720), (770, 720), (770, 562), (180, 562), (180, 720), (70, 720), (0, 600)],
    "kb": [(130, 296), (840, 280), (840, 532), (560, 545), (130, 545)],
    "kr": [(0, 360), (100, 350), (160, 290), (150, 158), (210, 158), (240, 162), (262, 180), (306, 226), (290, 222), (232, 208), (236, 290), (214, 340), (240, 338), (820, 340), (960, 370), (960, 520), (900, 625), (790, 597), (175, 597), (70, 625), (0, 520)],
}
PLACE = {"kp": (0.80, 0.50), "ko": (0.80, 0.56), "kb": (0.80, 0.50), "kr": (0.76, 0.50)}  # the gate's width in the sign's, the sign's top in the gate's height
SHOW = {"kp": 1.0, "ko": 1.0, "kb": 1.0, "kr": 1.0}  # how much of the gate's height stays on the plate


def sign(art):
    p = Path(f"gate-gen/sign-{art}.png")
    if not p.exists():
        old = Image.open(f"final/goal-gate-{art}.png").convert("RGBA")
        m = Image.new("L", old.size); ImageDraw.Draw(m).polygon(SIGN[art], fill=255)
        a = np.asarray(old).copy(); r, g, b = (a[..., i].astype(int) for i in range(3))
        a[..., 3] = np.minimum(np.asarray(m), a[..., 3])
        red = (r > 150) & (r - g > 90) & (abs(g - b) < 50); red[:235 if art == "kr" else 0] = False  # the old gate's hibiscus, not the hornbill's beak
        if art in ("kp", "kr"): a[..., 3][ndimage.binary_dilation(red, iterations=2)] = 0
        lab, k = ndimage.label(a[..., 3] > 0); a[..., 3][lab != 1 + np.argmax(ndimage.sum(a[..., 3] > 0, lab, range(1, k + 1)))] = 0
        old = Image.fromarray(a)
        old.crop(old.getbbox()).save(p)
    return Image.open(p).convert("RGBA")


def plate(n):
    art = ART[n]; s = sign(art); (share, top), g = PLACE[art], Image.open(f"gate-gen/open{n}.png").convert("RGBA")
    w = round(s.width * share); g = g.resize((w, round(g.height * w / g.width)), Image.LANCZOS); g = g.crop((0, 0, w, round(g.height * SHOW[art])))
    y = round(g.height * top); im = Image.new("RGBA", (s.width, max(g.height, y + s.height)))
    im.alpha_composite(g, ((s.width - w) // 2, 0)); im.alpha_composite(s, (0, y))
    im = im.crop(im.getbbox()); im = im.resize((960, round(im.height * 960 / im.width)), Image.LANCZOS)
    im.save(f"final/goal-gate-{art}.png")
    k = min(1500 / im.width, 900 / im.height); at = (round((1920 - im.width * k) / 2), round((1080 - im.height * k) / 2))
    start = Image.new("RGBA", (1920, 1080), (255, 0, 255, 255)); start.alpha_composite(im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS), at)
    start.convert("RGB").save(f"pop3/start-goal-gate-{art}.png")
    meta = json.load(open("pop3/meta.json")); meta[f"goal-gate-{art}"] = {"s": k, "x": at[0], "y": at[1], "w": im.width, "h": im.height}; json.dump(meta, open("pop3/meta.json", "w"))
    print(art, im.size)


if __name__ == "__main__":
    for a in ART.values(): sign(a)
    for n in map(int, sys.argv[1:]): plate(n)
