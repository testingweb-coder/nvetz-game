"""The scenery of level 5 "Mangrove River" from its KZMart clips (mangrove-gen/<name>.mp4: layout.py, gen.sh):
final/km-{mountains,fields,front,ground,ledge-l,ledge-r,platform,hull,water}.png, and the secret room's pu-sampan.png and
pu-trap.png and the boss's shot-mud.png. Sizes as the other levels' (build_kampung.py, build_terrain.py).

    python build_mangrove.py [layers terrain floats water props]    from character/; prints PLAT_ART's TOP
"""
import sys

import cv2
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

import build_kampung as bk
from build_pop3 import leafy
from build_rooms import STAR, star
from build_select import FIN, ROOT, clip_frames

BELOW, PLAT_TOP = 318, 84  # as build_terrain.py: art px under the line feet stand on; that line's row in kp-platform.png
# rows and columns of the clips (px): k art px per clip px
GROUND = dict(k=0.8, feet=256, top=201, x0=38, cut=241, end=1052, over=50, right=1051, x1=1242)  # cut, end - over and right + 30: edges of planks
BEAM = (350, 384)  # rows of the beam left out: so little is seen under the floor (~70 world px), and the roots are the best of it
PLANKS = (201, 276, 0.81)  # rows of their tops, drawn in perspective: at the first, this share as wide as at the last
FRONT_DOWN = 120  # rows
FLOATS = {"platform": ("floats", 0, 650, 292), "hull": ("hull", 0, 1280, 262)}  # clip, columns, the row feet stand on


def flat(name, start=3):
    """the clip's settled picture: the median of its later frames, KZMart's star taken out"""
    name = next((name + n for n in "32" if (ROOT / "mangrove-gen" / f"{name}{n}.mp4").exists()), name)  # the last repair
    im = np.median(clip_frames(ROOT / "mangrove-gen" / f"{name}.mp4", start + 5)[start * 24::12], axis=0).astype(np.float32)
    im[STAR] = cv2.inpaint(im[STAR].astype(np.uint8), cv2.dilate((star()[..., 0] > 0).astype(np.uint8), np.ones((7, 7))), 5, cv2.INPAINT_TELEA)
    return im


def still(name, start=3, alone=False):
    """that picture as RGBA, the magenta taken out"""
    im = flat(name, start)
    a = leafy(im); al = a[..., 3] / 255
    out = a.astype(np.uint8)
    lab, n = ndimage.label(al > 0.3)
    size = np.bincount(lab.ravel()); size[0] = 0
    out[~ndimage.binary_dilation(lab == size.argmax() if alone else (size > 400)[lab], iterations=2), 3] = 0
    return out


def big(a, w, h, sharp=70):
    """enlarged, premultiplied (no backdrop colour pulled into the edges), and a little sharper"""
    a = a.astype(np.float32); a[..., :3] *= a[..., 3:] / 255
    ch = [np.asarray(Image.fromarray(a[..., i]).resize((w, h), Image.LANCZOS)) for i in range(4)]
    al = np.clip(ch[3], 0, 255); rgb = np.clip(np.stack(ch[:3], -1) * 255 / np.maximum(al, 1)[..., None], 0, 255)
    im = Image.fromarray(rgb.astype(np.uint8)).filter(ImageFilter.UnsharpMask(2, sharp, 2)); im.putalpha(Image.fromarray(al.astype(np.uint8)))
    return im


def layers():
    H = bk.LAYER_H
    for name in ("mountains", "fields", "front"):  # the first two are mirrored in the game (platformer.js PLAT_ART): whole
        a = still(name)
        a = a[:, 3:-3]
        if name == "front":  # lower down: the palms' heads, clear of the planks, the roots and the river
            a = np.pad(bk.seamless(a).astype(np.uint8), ((FRONT_DOWN, 0), (0, 0), (0, 0)))[:-FRONT_DOWN]
        bk.save(big(a, round(a.shape[1] * H / a.shape[0]), H), f"km-{name}.png")


def upright(a):
    """the planks side by side, not running to one point: the tile meets itself then"""
    y0, y1, s = PLANKS; h, w = a.shape[:2]; yy, xx = np.mgrid[:h, :w].astype(np.float32)
    return cv2.remap(a, 640 + (xx - 640) * np.where((yy >= y0) & (yy < y1), s + (1 - s) * (yy - y0) / (y1 - y0), 1).astype(np.float32), yy, cv2.INTER_CUBIC)


def terrain():
    G = GROUND; a = np.delete(upright(still("terrain", alone=True)), slice(*BEAM), 0)[G["top"]:G["feet"] + round(BELOW / G["k"])]
    k, cut, end = G["over"], G["cut"], G["end"]
    tile = a[:, cut:end - k].copy(); tile[:, :k] = bk.join(a[:, end - k:end], a[:, cut:cut + k])
    tile = np.roll(tile, -k, axis=1)  # starts where the left end stops, and ends on the same columns
    left, right = a[:, G["x0"]:cut + k].copy(), a[:, G["right"]:G["x1"]].copy()
    right[:, :k] = bk.join(a[:, cut + k:cut + 2 * k], right[:, :k])
    for img, n in ((left, "ledge-l"), (right, "ledge-r"), (tile, "ground")):
        bk.save(big(img, round(img.shape[1] * G["k"]), round(img.shape[0] * G["k"]), 40), f"km-{n}.png")
    print(f"km TOP {(G['feet'] - G['top']) * G['k'] / 3:.0f}, tile {tile.shape[1] * G['k'] / 3:.0f}, ledge {left.shape[1] * G['k'] / 3:.0f} world px")


def floats():
    kp = Image.open(FIN / "kp-platform.png")
    for n, (clip, x0, x1, feet) in FLOATS.items():
        b = still(clip)[:, x0:x1]; xs = np.nonzero((b[..., 3] > 128).any(0))[0]; b = b[:, xs.min():xs.max() + 1]
        s = kp.width / b.shape[1]; im = big(b, kp.width, round(b.shape[0] * s), 40)
        out = Image.new("RGBA", kp.size); out.paste(im, (0, PLAT_TOP - round(feet * s))); bk.save(out, f"km-{n}.png")


def water():
    a = bk.seamless(still("water")[:, 3:-3], 0.15).astype(np.uint8)
    top = int(np.argmax((a[..., 3] > 128).mean(1) > 0.5)) - 8
    h = 366; a = a[top:top + round(h / 1.4)]  # 122 world px deep
    bk.save(big(a, round(a.shape[1] * 1.4), h, 40), "km-water.png")


def props():
    """left to right in the clip: the sampan, the fish trap, the mud ball"""
    a = still("props"); lab, n = ndimage.label(ndimage.binary_dilation(a[..., 3] > 60, iterations=5))
    size = np.bincount(lab.ravel()); size[0] = 0
    H, W = a.shape[:2]; yy, xx = np.mgrid[:H, :W]
    glow = (np.hypot(xx - 560, yy - 281) < 100) & (((xx - 560) / 29) ** 2 + ((yy - 281) / 35) ** 2 > 1) & ~((np.abs(xx - 560) < 8) & (yy > 300))
    a[glow, 3] = 0  # round the lamp: the key makes a grey disc of it
    hull = ndimage.binary_erosion(ndimage.binary_fill_holes(a[..., 3] > 128), iterations=5) & (xx < 660) & (yy > 400)
    a[hull, :3] = flat("props")[hull]; a[hull, 3] = 255  # its pink flowers are paint, not backdrop
    ball = np.nonzero((lab == max(np.argsort(size)[-3:], key=lambda i: np.nonzero(lab == i)[1].mean())) & (a[..., 3] > 128) & (yy < 500)); r = (ball[1].max() - ball[1].min()) / 2
    a[..., 3] = np.where((xx > 1040) & (np.hypot(xx - (ball[1].max() + ball[1].min()) / 2, yy - ball[0].min() - r) > r + 2), 0, a[..., 3])  # no puddle under the ball: it is thrown
    for i, (name, h) in zip(sorted(np.argsort(size)[-3:], key=lambda i: np.nonzero(lab == i)[1].mean()), (("pu-sampan", 400), ("pu-trap", 354), ("shot-mud", 132))):
        c = a.copy(); c[..., 3] = np.where(lab == i, c[..., 3], 0); ys, xs = np.nonzero(c[..., 3] > 60)
        c = c[max(0, ys.min() - 1):ys.max() + 2, xs.min() - 1:xs.max() + 2]
        im = big(c, round(c.shape[1] * h / c.shape[0]), h, 40); im.save(FIN / f"{name}.png", optimize=True); print(name, im.size)


if __name__ == "__main__":
    for part in sys.argv[1:] or ("layers", "terrain", "floats", "water", "props"): globals()[part]()
