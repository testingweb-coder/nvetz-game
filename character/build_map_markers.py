"""World map markers: the ten Mochi poses (map/raw/mochi-N.png, Nexabot on flat magenta, map/gen.sh) cut out and
turned into stickers: one even white border round each, the same width on all ten, and a soft shadow under it.
Writes final/map-mochi-N.png, about 360 px tall (the game draws them ~66 px high in its 440 px view, up to 3x).

    python build_map_markers.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

from build_select import key_magenta_trim

ROOT = Path(__file__).resolve().parent
RAW, OUT = ROOT / "map" / "raw", ROOT / "final"
BODY_H = 320    # the cat's height in the marker, px
BORDER = 9      # white sticker border, px
SHADOW = (0, 4, 5, 0.32)  # dx, dy, blur, opacity


def cut(path):
    """the pose on transparency: the largest blob, plus anything within a few px of it (a held heart, a tail tip)"""
    a = key_magenta_trim(path)
    m = a[..., 3] > 40
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=6))
    if n > 1:
        big = 1 + int(np.argmax(ndimage.sum(m, lab, range(1, n + 1))))
        a[lab != big, 3] = 0
    ys, xs = np.nonzero(a[..., 3] > 16)
    return Image.fromarray(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1])


def sticker(cat):
    cat = cat.resize((round(cat.width * BODY_H / cat.height), BODY_H), Image.LANCZOS)
    pad = BORDER + SHADOW[2] * 3 + SHADOW[1]
    w, h = cat.width + 2 * pad, cat.height + 2 * pad
    body = Image.new("RGBA", (w, h)); body.alpha_composite(cat, (pad, pad))
    # the border: the cat's shape grown by BORDER (a disc, so corners stay round), its edge smoothed
    a = np.asarray(body.getchannel("A")) > 100
    yy, xx = np.mgrid[-BORDER:BORDER + 1, -BORDER:BORDER + 1]
    grown = ndimage.binary_dilation(a, structure=xx ** 2 + yy ** 2 <= BORDER ** 2)
    grown = ndimage.binary_fill_holes(grown)  # no see-through gaps between an arm and the body
    edge = Image.fromarray((grown * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    white = Image.new("RGBA", (w, h), (255, 255, 255, 0)); white.putalpha(edge)
    dx, dy, blur, op = SHADOW
    shade = Image.new("RGBA", (w, h), (24, 40, 32, 0))
    shade.putalpha(edge.point(lambda v: int(v * op)).filter(ImageFilter.GaussianBlur(blur)))
    out = Image.new("RGBA", (w, h))
    out.alpha_composite(shade, (dx, dy)); out.alpha_composite(white); out.alpha_composite(body)
    return out.crop(out.getbbox())


if __name__ == "__main__":
    for n in range(1, 11):
        s = sticker(cut(RAW / f"mochi-{n}.png"))
        s.save(OUT / f"map-mochi-{n}.png", optimize=True)
        print(f"map-mochi-{n}.png", s.size)
    # the Special World's stop (map/gen.sh special): the misty tea-hill island, its loose clouds dropped by cut()
    # its see-through mist keeps a magenta cast from the backdrop: pull red and blue down to green where both are above it
    # (the island has no pink of its own; the Mochi poses do, a heart, so they skip this)
    isl = np.asarray(cut(RAW / "special.png")).astype(int)
    over = np.clip(np.minimum(isl[..., 0], isl[..., 2]) - isl[..., 1], 0, None)
    isl[..., 0] -= over; isl[..., 2] -= over
    s = sticker(Image.fromarray(isl.astype(np.uint8)))
    s.save(OUT / "map-special.png", optimize=True)
    print("map-special.png", s.size)
