"""Build final/hero-teal.png from Nano Banana 2.1 pose sheets (mochi-nb21/A.png, B.png, C.png).

Each sheet is 4 columns x 3 rows of frames on flat magenta, one animation per row (made with gen_ai_era.py, the
old atlas rows as reference). Magenta is keyed out (build_select.key_magenta), each frame keeps its biggest blob
and pieces near it, and all frames get one common scale that makes idle_0 as tall as in the old atlas, so the
game's sizes and hitboxes stay. Each frame keeps its place across its cell (no jitter between frames) and stands
on the feet line. The cell layout and hero-teal-phaser.json are unchanged.

    python build_hero_nb.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from build_select import key_magenta

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "mochi-nb21"
OUT = ROOT / "final" / "hero-teal.png"
SHEETS = {"A.png": ["idle", "walk", "run"], "B.png": ["attack", "jump", "wave"], "C.png": ["hurt", "faint", "sleep"]}
ORDER = ["idle", "attack", "jump", "wave", "walk", "run", "hurt", "faint", "sleep"]  # atlas rows
CELL, FEET = 256, 231
IDLE_H, IDLE_CX = 196, 118  # the old atlas's idle_0: height and bbox centre x


def frames():
    """{anim: [(rgba cell crop, bbox), ...]} in source pixels."""
    out = {}
    for sheet, anims in SHEETS.items():
        img = key_magenta(SRC / sheet)
        img[..., 3] = ndimage.grey_erosion(img[..., 3], size=5)  # edge pixels keep a purple tint: drop 2 px of them
        h, w = img.shape[:2]
        for r, anim in enumerate(anims):
            out[anim] = []
            for q in range(4):
                c = img[r * h // 3:(r + 1) * h // 3, q * w // 4:(q + 1) * w // 4].copy()
                lab, n = ndimage.label(c[..., 3] > 128)
                big = 1 + int(np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))))
                keep = ndimage.binary_dilation(ndimage.binary_dilation(lab == big, iterations=30) & (lab > 0),
                                               iterations=3)  # the body, pieces within 30 px, their soft edge
                c[..., 3] = np.where(keep, c[..., 3], 0)
                ys, xs = np.nonzero(c[..., 3] > 16)
                out[anim].append((c, (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)))
    return out


def main():
    fr = frames()
    c0, (x0, y0, x1, y1) = fr["idle"][0]
    s = IDLE_H / (y1 - y0)
    shift = IDLE_CX - ((x0 + x1) / 2 - c0.shape[1] / 2) * s - CELL / 2  # idle_0 lands where it was
    atlas = Image.new("RGBA", (CELL * 4, CELL * len(ORDER)))
    for row, anim in enumerate(ORDER):
        for q, (c, (bx0, by0, bx1, by1)) in enumerate(fr[anim]):
            p = Image.fromarray(c, "RGBA").crop((bx0, by0, bx1, by1))
            p = p.resize((round(p.width * s), round(p.height * s)), Image.LANCZOS)
            x = round(CELL / 2 + shift + (bx0 - c.shape[1] / 2) * s)
            x = min(max(x, 0), CELL - p.width)  # shortcut: clamps a frame wider than its cell's room, check by eye
            assert p.width <= CELL and p.height <= FEET, f"{anim}_{q} is too big for its cell"
            atlas.alpha_composite(p, (q * CELL + x, row * CELL + FEET - p.height))
    atlas.save(OUT, optimize=True)
    print(f"wrote {OUT} {atlas.size}, scale {s:.3f}")


if __name__ == "__main__":
    main()
