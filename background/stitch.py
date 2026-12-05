"""Stitch scenes generated with make_seed.py into one strip: character/final/world.jpeg.

Each next scene was generated from a seed holding the right OVERLAP px of the previous one, so
its left part redraws that strip, never pixel-exact and often shifted a little. For each pair:
  1. search the (dx, dy) shift that best lines the redrawn strip up with the original,
  2. crossfade over the shared columns so the seam has no hard edge.
Usage: python stitch.py scene1.png scene2.png [scene3.png ...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

OVERLAP = 900   # must match make_seed.py
FADE = 300      # crossfade width, inside the overlap
OUT_W = 1600    # each scene's width in the output (game scales the strip to its height)
OUT = Path(__file__).resolve().parent.parent / "character" / "final" / "world.jpeg"


def gray(a, f=4):
    """Downscaled grey copy for a fast shift search."""
    return np.asarray(Image.fromarray(a).convert("L").resize((a.shape[1] // f, a.shape[0] // f)), float)


def best_shift(prev, nxt, f=4, r=40):
    """(dx, dy) in full-res px: nxt's column (OVERLAP - (W - x)) + dx matches prev's column x."""
    W = prev.shape[1]
    ref = gray(prev[:, W - OVERLAP:], f)
    cand = gray(nxt, f)
    h, w = ref.shape
    m = r // f * 2
    best = (1e9, 0, 0)
    for dy in range(-m, m + 1):
        for dx in range(-m * 2, m * 2 + 1):
            # compare the central part of the strip, clear of both crop edges
            y0, y1, x0, x1 = m, h - m, m * 2, w - m * 2
            ys, xs = y0 + dy, x0 + dx
            if ys < 0 or xs < 0 or ys + (y1 - y0) > cand.shape[0] or xs + (x1 - x0) > cand.shape[1]:
                continue
            d = np.abs(ref[y0:y1, x0:x1] - cand[ys:ys + (y1 - y0), xs:xs + (x1 - x0)]).mean()
            if d < best[0]:
                best = (d, dx * f, dy * f)
    return best


def main(paths):
    global OVERLAP, FADE
    scenes = [np.asarray(Image.open(p).convert("RGB")) for p in paths]
    H, W = scenes[0].shape[:2]
    # the overlap and fade scale with the scene width (900 and 300 px at 2688 wide)
    OVERLAP = round(900 * W / 2688)
    FADE = round(300 * W / 2688)
    # place every scene on a tall canvas; y offsets accumulate, crop to the common rows at the end
    pad = 200
    placed = [(scenes[0], 0, pad)]  # (pixels, x, y)
    for prev_i, nxt in enumerate(scenes[1:]):
        prev, px, py = placed[prev_i]
        err, dx, dy = best_shift(prev, nxt)
        x = px + W - OVERLAP - dx
        y = py - dy
        print(f"{paths[prev_i + 1]}: shift dx={dx} dy={dy}, mean diff {err:.1f}/255")
        placed.append((nxt, x, y))

    total_w = placed[-1][1] + W
    canvas = np.zeros((H + 2 * pad, total_w, 3), float)
    weight = np.zeros((H + 2 * pad, total_w, 1), float)
    for i, (img, x, y) in enumerate(placed):
        a = np.ones((H, W, 1))
        if i > 0:  # fade in at the left, within the overlap with the previous scene
            seam = placed[i - 1][1] + W - x  # columns shared with the previous scene
            start = max(0, (seam - FADE) // 2)
            ramp = np.clip((np.arange(W) - start) / FADE, 0, 1)
            a = a * ramp[None, :, None]
        if i < len(placed) - 1:  # matching fade-out on the right
            nx = placed[i + 1][1]
            seam = x + W - nx
            start = W - seam + max(0, (seam - FADE) // 2)
            ramp = np.clip(1 - (np.arange(W) - start) / FADE, 0, 1)
            a = a * ramp[None, :, None]
        canvas[y:y + H, x:x + W] += img * a
        weight[y:y + H, x:x + W] += a
    top = max(y for _, _, y in placed)
    bottom = min(y for _, _, y in placed) + H
    strip = (canvas / np.maximum(weight, 1e-6))[top:bottom].clip(0, 255).astype(np.uint8)
    out = Image.fromarray(strip)
    out = out.resize((round(out.width * OUT_W / W), round(out.height * OUT_W / W)), Image.LANCZOS)
    out.save(OUT, quality=90)
    print(f"wrote {OUT}: {out.size}, {OUT.stat().st_size / 1e6:.2f} MB, rows cropped {top - pad} top / {pad + H - bottom} bottom")


if __name__ == "__main__":
    main(sys.argv[1:])
