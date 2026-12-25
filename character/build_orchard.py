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
                  stacked={"mountains": 0.45, "front": 0.63}, mirror={"mountains"}),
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
    if (P, name) == ("kb", "mountains"):
        return ridge(a)
    # the seam left magenta-tinted haze: drop it, and fade in where the cut went through something
    rgb = a[..., :3].astype(int)
    a[(rgb[..., 0] - rgb[..., 1] > 25) & (rgb[..., 2] - rgb[..., 1] > 25), 3] = 0
    top = np.nonzero((a[..., 3] > 0).any(1))[0][0]
    fade = np.clip((np.arange(a.shape[0]) - top) / 90, 0, 1)[:, None]
    a[..., 3] = (a[..., 3] * fade).astype(np.uint8)
    return a


def ridge(a):
    """The beach's far view: every hill whole up to its skyline and clear of haze. The right-hand hill climbs into the
    upper copy, where no magenta parts them: it is found as one area of light, un-pink colour, its painted outline round it."""
    from scipy import ndimage
    h, w = a.shape[:2]
    rgb = a[..., :3].astype(np.float32)
    pink = np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1]
    sea = round(h * 0.587)  # the waterline
    pale = (ndimage.uniform_filter(rgb, (3, 3, 1)).sum(2) > 345) & (pink < 5)
    pale[:35] = pale[sea:] = False
    lab, _ = ndimage.label(ndimage.binary_erosion(pale))
    def at(y, x):
        assert lab[y, x], "no hill there"
        return ndimage.binary_dilation(lab == lab[y, x])
    big, far = at(sea - 130, 2490), at(sea - 100, 760) | at(sea - 30, 1430)

    # everything else by its key: what stands on the sea in one piece (not the haze the upper copy left in the sky)
    solid, _ = ndimage.label((a[..., 3] > 128) & (pink < 25) & (np.arange(h)[:, None] > 100))
    a[..., 3] *= ndimage.binary_dilation(solid == solid[-1, w // 2], iterations=2)
    # the big hill by its skyline, smooth and sharp at once, under one dark outline all along
    x0 = int(np.nonzero(big.any(0))[0][0]) + 40
    top = ndimage.gaussian_filter1d(ndimage.median_filter(big.argmax(0)[x0:w - 2].astype(float), 9), 2)
    top = np.concatenate([top, top[-1] - np.arange(1, 3) * 0.35]) - 1
    d = np.arange(h)[:, None] - top  # rows below the skyline
    under = np.clip(np.round(top + 5).astype(int), 0, h - 1)
    rgb[:, x0:] = np.where((d < 5)[..., None], rgb[under, np.arange(x0, w)], rgb[:, x0:])

    # haze: the hills' broad colour, which paled towards the sea, evened out to one green; light and shade stay
    for hill, green in ((big, (112, 176, 116)), (far, (138, 196, 160))):
        m = ndimage.binary_closing(hill, iterations=3) & (rgb[..., 1] - rgb[..., 0] > 6)
        f = m.astype(np.float32)
        low = np.dstack([ndimage.gaussian_filter(rgb[..., c] * f, 45) for c in range(3)]) / (ndimage.gaussian_filter(f, 45)[..., None] + 1e-3)
        rgb += 0.8 * (np.array(green) - low) * ndimage.gaussian_filter(f, 0.8)[..., None]
    rgb[:, w - 5:] = rgb[:, [w - 6]]  # the picture's own dim last columns: a line where the game mirrors it
    line = (np.clip(2.6 - np.abs(d - 1), 0, 1) * 0.8)[..., None]
    rgb[:, x0:] = rgb[:, x0:] * (1 - line) + np.array([38, 84, 70]) * line
    a[..., :3] = rgb.clip(0, 255)
    a[:, x0:, 3] = np.clip(d + 1.5, 0, 1) * 255
    return a


FALL = (0.742, 0.428, 0.762, 0.545)  # the waterfall in kr-mountains.png, shares of its size


def clear_air(img):
    """The rainforest's far ridges, which paled to the sky's own blue and seemed to dissolve in it: blue haze turned to
    green of the same light and shade, and one dark outline along the skyline. The white mist and the waterfall stay."""
    from scipy import ndimage
    a = np.asarray(img).copy()
    h, w = a.shape[:2]
    rgb = a[..., :3].astype(np.float32)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    haze = np.clip((b - g * 0.72) / (g * 0.28 + 1), 0, 1) * (1 - np.clip((rgb.min(2) - 165) / 40, 0, 1)) * np.clip((g - r) / 25, 0, 1)
    x0, y0, x1, y1 = (round(v * n) for v, n in zip(FALL, (w, h, w, h)))
    fall = r[y0:y1, x0:x1] > 135
    haze[y0:y1, x0:x1][ndimage.binary_dilation(fall, iterations=2)] = 0
    haze = ndimage.gaussian_filter(haze, 1)[..., None] * 0.85
    light = np.clip((rgb @ np.array([0.3, 0.59, 0.11], np.float32) - 60) * 0.95 + 46, 0, 255)[..., None]
    rgb += (light * np.array([0.68, 1.16, 0.64], np.float32) - rgb) * haze
    d = np.arange(h)[:, None] - ndimage.gaussian_filter1d((a[..., 3] > 128).argmax(0).astype(float), 1)
    line = (np.clip(4.2 - np.abs(d - 2), 0, 1) * 0.7)[..., None]
    a[..., :3] = (rgb * (1 - line) + np.array([38, 84, 70]) * line).clip(0, 255)
    return Image.fromarray(a, "RGBA")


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
        if (P, name) == ("kr", "mountains"):
            out = clear_air(out)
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
