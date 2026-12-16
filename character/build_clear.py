"""Build the LEVEL CLEAR card pieces: final/clear-<piece>-sharp.png + final/clear-<piece>-anim.png (light loop).

clear/kit.png is the ms-flare sheet (prompt in clear/prompt.txt, ref clear/ref.jpg); it came back on black with a glow,
so clear/kit-m.png is ms-flare's redraw of it on magenta (clear/prompt2.txt), keyed with build_hud2's key().
The light loop is build_hud2's (gold sweep + star flares), made at half size: soft light, drawn 2x in game.

    python build_clear.py
"""
import json

import numpy as np
from PIL import Image
from scipy import ndimage

from build_hud2 import key, light_loop, N

SRC = "clear/kit-m-nvetz.png"  # kit-m.png with the Nvetz bottle in place of the potion (build_clear_nvetz.py)
K = 0.5          # sharp pieces at half the 2688 sheet: about 2x their size in the 440-high view
ANIM_K = 0.5     # the light loop at half the sharp size


def keyed(img):
    """key() reads purple as part magenta: the potion would turn see-through. Deep inside a piece nothing is
    magenta, so there the picture stays as drawn and opaque; key() only works the edge."""
    p = key(img)
    border = np.concatenate([img[:8].reshape(-1, 3), img[-8:].reshape(-1, 3)])
    far = np.linalg.norm(img - np.median(border, axis=0), axis=-1) > 115  # plainly not magenta, purple included
    core = ndimage.binary_erosion(far, iterations=3)
    p[core] = np.dstack([img, np.full(img.shape[:2], 255.0)])[core]
    return p


def main(src=SRC, names=("sign", "bar", "best", "next", "again"), out="clear"):
    """Pieces of the sheet src, in reading order, as final/<out>-<name>-*.png and <out>/pieces.json (build_over.py reuses it)."""
    img = np.asarray(Image.open(src).convert("RGB")).astype(float)
    p = keyed(img)
    m = p[..., 3] > 128
    lab, n = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 400])
    # group bits (lanterns, sparkle) with their piece: components within 16 px are one piece
    glab, gn = ndimage.label(ndimage.binary_dilation(keep, iterations=8))
    boxes = [(sl, i) for i, sl in enumerate(ndimage.find_objects(glab), 1)]
    boxes = sorted(boxes, key=lambda b: (b[0][0].start // 200, b[0][1].start))  # rows top-down, then left-right
    assert len(boxes) == len(names), [(sl[0].start, sl[1].start, sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) for sl, _ in boxes]
    meta = {}
    for name, (sl, gi) in zip(names, boxes):
        piece = p[sl].copy()
        piece[..., 3] *= glab[sl] == gi
        if name == "bar":  # the potion is near magenta, but the bar holds no magenta: everything inside it is drawn
            hole = ndimage.binary_fill_holes(piece[..., 3] > 128) & (piece[..., 3] <= 250)
            piece[hole] = np.dstack([img[sl], np.full(piece.shape[:2], 255.0)])[hole]
        im = Image.fromarray(np.clip(piece, 0, 255).astype(np.uint8))
        w, h = round(im.width * K), round(im.height * K)
        im = im.resize((w, h), Image.LANCZOS)
        im.save(f"final/{out}-{name}-sharp.png", optimize=True)
        aw, ah = round(w * ANIM_K), round(h * ANIM_K)
        small = np.asarray(im.resize((aw, ah), Image.LANCZOS)).astype(float)
        frames, nstars = light_loop(small, wood=True)
        cols = max(1, 2048 // aw)
        rows = -(-N // cols)
        sheet = Image.new("RGBA", (cols * aw, rows * ah))
        for i, f in enumerate(frames):
            sheet.paste(Image.fromarray(f), ((i % cols) * aw, (i // cols) * ah))
        sheet.save(f"final/{out}-{name}-anim.png", optimize=True)
        meta[name] = {"w": w, "h": h, "aw": aw, "ah": ah, "stars": nstars}
        print(name, w, h, "anim", aw, ah, "stars", nstars)
    json.dump(meta, open(f"{out}/pieces.json", "w"), indent=1)


if __name__ == "__main__":
    main()
