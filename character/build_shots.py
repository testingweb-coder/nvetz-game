"""What the goose and the octopus throw (platformer.js bossThrow), cut from their KZMartMY clip (shot-gen/shots.mp4, prompt
shots.txt, first picture layout.py) into final/shot-egg.png and final/shot-ink.png.

    python build_shots.py    from character/
"""
import numpy as np
from PIL import Image

import build_kampung as bk
from build_select import ROOT, clip_frames, key_magenta_trim

png = ROOT / "shot-gen" / "shots.png"
Image.fromarray(np.median(clip_frames(ROOT / "shot-gen" / "shots.mp4", 6)[48::6], axis=0).astype(np.uint8)).save(png)
two = sorted(bk.pieces(key_magenta_trim(png), 2), key=lambda p: p[0][0])  # the two biggest: not the loose drops
for (_, img), name in zip(two, ("egg", "ink")):
    a = np.asarray(img).astype(int).copy()
    a[..., 0] -= np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, None) if name == "egg" else 0  # the magenta on its edge
    img = bk.fit(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 44 * bk.RES, 44 * bk.RES)
    bk.save(img, f"shot-{name}.png")
