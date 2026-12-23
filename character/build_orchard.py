"""Build the art of the levels after level 1: level 2 "Kampung Orchard" (final/ko-*.png from orchard-gen/), level 3
"Kampung Beach" (final/kb-*.png from beach-gen/) and level 4 "Rainforest" (final/kr-*.png from rainforest-gen/);
prompts in each folder's gen.sh.

Same sizes and seamless joins as level 1 (build_kampung.py, whose helpers this reuses); the sky, coin, mist, flags
and sign stay level 1's kp-* files.

    python build_orchard.py [ko|kb|kr] [layers terrain props leaf]   (default ko, every part)
"""
import sys

import numpy as np
from PIL import Image

import build_kampung as bk
from build_select import key_magenta_trim

# per level: its gen folder; each layer's (scale on top of level 1's height, the row its scenery stands on); the
# generations that came back as two stacked copies: the fraction of the height where the bottom copy starts, clear of
# the blurred seam between them (props: its top copy is used)
ART = {"ko": dict(gen="orchard-gen", layers=(("mountains", 1.4, 1320), ("fields", 0.56, 1000), ("front", 1.0, 1320)),
                  stacked={"props": 0.5}, mirror={"mountains"}),
       "kb": dict(gen="beach-gen", layers=(("mountains", 1.4, 1320), ("fields", 0.45, 1000), ("front", 1.0, 1320)),
                  stacked={"mountains": 0.54, "front": 0.63}, mirror={"mountains"}),
       # kr's fields reach the picture's bottom (a forest clearing with a stream, seen down the pits, as level 1's
       # rice fields are); mirrored, so the stream runs on from each copy into the next
       "kr": dict(gen="rainforest-gen", layers=(("mountains", 1.4, 1320), ("fields", 0.9, 1320), ("front", 1.0, 1320)),
                  stacked={}, mirror={"mountains", "fields"})}
P = "ko"


def keyed(name):
    """bk.keyed, the bottom copy when the generation came back as two copies stacked."""
    a = bk.keyed(name)
    if name not in ART[P]["stacked"]:
        return a
    a = a[round(a.shape[0] * ART[P]["stacked"][name]):].copy()
    # the seam left magenta-tinted haze and a flat cut through the far hills: drop the haze, fade the cut in
    rgb = a[..., :3].astype(int)
    a[(rgb[..., 0] - rgb[..., 1] > 25) & (rgb[..., 2] - rgb[..., 1] > 25), 3] = 0
    top = np.nonzero((a[..., 3] > 0).any(1))[0][0]
    fade = np.clip((np.arange(a.shape[0]) - top) / 90, 0, 1)[:, None]
    a[..., 3] = (a[..., 3] * fade).astype(np.uint8)
    return a


def mass_top(img):
    """First row where the picture covers half its width: where its scenery's main mass starts."""
    return int(np.argmax((np.asarray(img)[..., 3] > 128).mean(1) > 0.5))


def layers():
    """Each layer's scenery scaled (from the bottom up) to rise as high as level 1's same layer: the generations
    filled more of the picture, and their orchard hid the hills and their plants the ground."""
    H = bk.LAYER_H
    # name, scale on top of level 1's height, the row its scenery stands on (ART). The orchard's hut, baskets and tree
    # feet are at the very bottom of its picture: it stands on the terrain's grass line (row 1000, world y ~333), not
    # on the picture's bottom where the terrain hid them; its bottom grass row is drawn on down to the bottom.
    for name, k, base in ART[P]["layers"]:
        # mirror: its two ends differ too much to join (the cut split a ridge and a palm): kept whole, and the game
        # draws every other copy flipped (platformer.js PLAT_ART), so each end meets its own mirror image
        img = bk.to_height(keyed(name) if name in ART[P].get("mirror", ()) else bk.seamless(keyed(name)), H)
        s = (H - mass_top(Image.open(bk.FIN / f"kp-{name}.png"))) / (H - mass_top(img)) * k
        small = img.resize((round(img.width * s), round(H * s)), Image.LANCZOS)
        # a mirrored picture may end anywhere: at most 4096 wide (the texture limit on many phones), its right end kept
        # (the beach's left island lost its treetops to the stacked copy's cut)
        out = Image.new("RGBA", (min(small.width, 4096) if name in ART[P].get("mirror", ()) else small.width, H))
        out.alpha_composite(small, (out.width - small.width, base - small.height))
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
        bk.save(out, f"{P}-{name}.png")


def terrain():
    """build_kampung.terrain with this level's names (the beach's: the others' grounds are build_terrain.py's)."""
    if P != "kb":
        return
    block = bk.trim(keyed("terrain-wide"))
    h, w = block.shape[:2]
    end = round(h * 0.95)
    to = lambda a: bk.to_height(a, bk.GROUND_H)  # noqa: E731
    tile = bk.seamless(block[:, end:w - end], 0.15)
    k = end // 2
    left, right = block[:, :end].copy(), block[:, w - end:].copy()
    left[:, end - k:] = bk.join(left[:, end - k:], tile[:, -k:]).astype(np.uint8)
    right[:, :k] = bk.join(tile[:, :k], right[:, :k]).astype(np.uint8)
    bk.save(to(left), f"{P}-ledge-l.png")
    bk.save(to(right), f"{P}-ledge-r.png")
    bk.save(to(tile), f"{P}-ground.png")


def props():
    """The gate (left) and the platform (right); orchard's props.png came back as two copies of the pair stacked: the top one."""
    rgba = key_magenta_trim(bk.GEN / "props.png")
    top = rgba[:rgba.shape[0] // 2] if "props" in ART[P]["stacked"] else rgba
    gate, platform = [img for _, img in sorted(bk.pieces(top, 2), key=lambda q: q[0][0])]
    bk.save(bk.fit(gate, 320 * bk.RES, 256 * bk.RES), f"{P}-gate.png")
    if P == "kb":
        bk.save(like_kp(platform), f"{P}-platform.png")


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


def leaf():
    """Level 4's bounce pad (platformer.js): the leaf on its stalk, 150 x 120 world px at most."""
    bk.save(bk.fit(Image.fromarray(bk.trim(key_magenta_trim(bk.GEN / "leaf.png"))), 150 * bk.RES, 120 * bk.RES), f"{P}-leaf.png")


PARTS = {"layers": layers, "terrain": terrain, "props": props, "leaf": leaf}

if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] in ART:
        P = args.pop(0)
    bk.GEN = bk.ROOT / ART[P]["gen"]
    for part in args or PARTS:
        PARTS[part]()
