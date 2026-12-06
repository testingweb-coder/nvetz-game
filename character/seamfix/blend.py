"""Blend an AI-edited seam strip back into a world strip: python blend.py <world.jpeg> <edited.png> <x0> <out.jpeg>

The edit is 2100 x 900 px at x0. On each side, inside a band, the join follows the vertical path where the original
and the edit differ least (a min-cut, as in image quilting) and is feathered a little, so nothing shows through
half-transparent the way a plain crossfade ghosts mismatched objects.
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

W, H = 2100, 900
BAND = (60, 620)  # px from each edge where the cut may run
FEATHER = 12


def min_cut(cost):
    """Column per row (0..band width) of the cheapest top-to-bottom path, moving at most 1 column per row."""
    h, w = cost.shape
    acc = cost.copy()
    for y in range(1, h):
        prev = acc[y - 1]
        best = np.minimum(prev, np.minimum(np.r_[np.inf, prev[:-1]], np.r_[prev[1:], np.inf]))
        acc[y] += best
    path = np.empty(h, int)
    path[-1] = int(np.argmin(acc[-1]))
    for y in range(h - 2, -1, -1):
        x = path[y + 1]
        lo, hi = max(0, x - 1), min(w, x + 2)
        path[y] = lo + int(np.argmin(acc[y, lo:hi]))
    return path


def side_mask(orig, new, flip):
    """0 = original, 1 = edit, for the left side (flip=True: the right side, mirrored)."""
    a, b = (orig[:, ::-1], new[:, ::-1]) if flip else (orig, new)
    lo, hi = BAND
    diff = np.abs(a[:, lo:hi].astype(float) - b[:, lo:hi]).sum(axis=2)
    k = np.ones(9) / 9  # smooth so the cut follows regions, not single pixels
    diff = np.apply_along_axis(np.convolve, 1, diff, k, "same")
    diff = np.apply_along_axis(np.convolve, 0, diff, k, "same")
    cut = lo + min_cut(diff)
    m = (np.arange(W)[None, :] >= cut[:, None]).astype(float)
    return m[:, ::-1] if flip else m


def main():
    world_p, new_p, x0, out_p = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    world = Image.open(world_p).convert("RGB")
    orig = np.asarray(world.crop((x0, 0, x0 + W, H)))
    new = np.asarray(Image.open(new_p).convert("RGB").resize((W, H), Image.LANCZOS))
    m = side_mask(orig, new, False) * side_mask(orig, new, True)
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(FEATHER))) / 255.0
    m = m[..., None]
    mix = Image.fromarray((orig * (1 - m) + new * m).astype(np.uint8))
    out = world.copy()
    out.paste(mix, (x0, 0))
    out.save(out_p, quality=90)
    out.crop((x0 - 300, 0, x0 + W + 300, H)).save(out_p.replace(".jpeg", "-crop.jpg"), quality=85)


if __name__ == "__main__":
    main()
