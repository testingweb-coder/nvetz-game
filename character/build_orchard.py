"""Build level 2 "Kampung Orchard" art (final/ko-*.png) from orchard-gen/ (prompts in orchard-gen/gen.sh).

Same sizes and seamless joins as level 1 (build_kampung.py, whose helpers this reuses); the sky, coin, mist, flags
and sign stay level 1's kp-* files.

    python build_orchard.py            # layers terrain props
"""
import sys

import numpy as np
from PIL import Image

import build_kampung as bk
from build_select import key_magenta_trim

bk.GEN = bk.ROOT / "orchard-gen"


def mass_top(img):
    """First row where the picture covers half its width: where its scenery's main mass starts."""
    return int(np.argmax((np.asarray(img)[..., 3] > 128).mean(1) > 0.5))


def layers():
    """Each layer's scenery scaled (from the bottom up) to rise as high as level 1's same layer: the generations
    filled more of the picture, and their orchard hid the hills and their plants the ground."""
    H = bk.LAYER_H
    # name, scale on top of level 1's height, the row its scenery stands on. The orchard's hut, baskets and tree feet
    # are at the very bottom of its picture: it stands on the terrain's grass line (row 1000, world y ~333), not on
    # the picture's bottom where the terrain hid them; its bottom grass row is drawn on down to the bottom.
    for name, k, base in (("mountains", 1.4, H), ("fields", 0.56, 1000), ("front", 1.0, H)):
        img = bk.to_height(bk.seamless(bk.keyed(name)), H)
        s = (H - mass_top(Image.open(bk.FIN / f"kp-{name}.png"))) / (H - mass_top(img)) * k
        small = img.resize((round(img.width * s), round(H * s)), Image.LANCZOS)
        out = Image.new("RGBA", (small.width, H))
        out.alpha_composite(small, (0, base - small.height))
        if base < H:
            # below its foot (seen down the pits): the grass's own colour (median of the opaque pixels along its foot:
            # a plain mean took in see-through black and the trees' shade, a dark band), darkening a little downwards
            a = np.asarray(out).astype(np.float32)
            band = a[base - 24:base - 2].reshape(-1, 4)
            grass = np.median(band[band[:, 3] > 250, :3], axis=0)
            shade = np.linspace(1.0, 0.85, H - base)[:, None, None]
            a[base:, :, :3] = grass * shade
            a[base:, :, 3] = 255
            out = Image.fromarray(a.astype(np.uint8), "RGBA")
        bk.save(out, f"ko-{name}.png")


def terrain():
    """build_kampung.terrain with ko- names."""
    block = bk.trim(bk.keyed("terrain-wide"))
    h, w = block.shape[:2]
    end = round(h * 0.95)
    to = lambda a: bk.to_height(a, bk.GROUND_H)  # noqa: E731
    tile = bk.seamless(block[:, end:w - end], 0.15)
    k = end // 2
    left, right = block[:, :end].copy(), block[:, w - end:].copy()
    left[:, end - k:] = bk.join(left[:, end - k:], tile[:, -k:]).astype(np.uint8)
    right[:, :k] = bk.join(tile[:, :k], right[:, :k]).astype(np.uint8)
    bk.save(to(left), "ko-ledge-l.png")
    bk.save(to(right), "ko-ledge-r.png")
    bk.save(to(tile), "ko-ground.png")


def props():
    """props.png came back as two copies of the pair stacked: the top one (gate left, platform right)."""
    rgba = key_magenta_trim(bk.GEN / "props.png")
    top = rgba[:rgba.shape[0] // 2]
    gate, platform = [img for _, img in sorted(bk.pieces(top, 2), key=lambda q: q[0][0])]
    bk.save(bk.fit(gate, 320 * bk.RES, 256 * bk.RES), "ko-gate.png")
    bk.save(like_kp(platform), "ko-platform.png")


def full_row(a):
    """First row (from the top) where the shape is at least 95% of its widest: the grass surface."""
    w = (a[..., 3] > 128).sum(1)
    return int(np.argmax(w >= 0.95 * w.max()))


def like_kp(img):
    """img scaled to kp-platform.png's width and placed so its grass surface is on kp-platform's row, on a canvas the
    same size: platformer.js places platforms with KP's PLAT_* numbers, measured on kp-platform."""
    kp = Image.open(bk.FIN / "kp-platform.png").convert("RGBA")
    s = kp.width / img.width
    img = img.resize((kp.width, round(img.height * s)), Image.LANCZOS)
    out = Image.new("RGBA", kp.size)
    out.alpha_composite(img, (0, full_row(np.asarray(kp)) - full_row(np.asarray(img))))
    return out


PARTS = {"layers": layers, "terrain": terrain, "props": props}

if __name__ == "__main__":
    for part in sys.argv[1:] or PARTS:
        PARTS[part]()
