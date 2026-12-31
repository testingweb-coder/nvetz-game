"""The scenery of level 6 "Limestone Cave" from its KZMart clips (cave-gen/<name>.mp4: shapes.py, gen.sh, again.sh):
final/kv-{sky.jpg,mountains,fields,front,ground,ledge-l,ledge-r,platform,web,spike}.png, the secret room's pu-geode.png and
pu-chime-{1..4}.png and the boss's shot-web.png. Sizes as the other levels' (build_kampung.py, build_terrain.py, build_mangrove.py).

    python build_cave.py [sky layers terrain floats props chimes]    from character/; prints PLAT_ART's TOP
"""
import sys

import cv2
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

import build_kampung as bk
import build_mangrove as bm
from build_mangrove import BELOW, PLAT_TOP, big, still
from build_rooms import STAR, star
from build_select import FIN, ROOT, clip_frames

# rows and columns of the clip (px): k art px per clip px; feet: the row they stand on
GROUND = dict(k=1.13, feet=239, top=224, x0=60, cut=634, end=1138, left=300, right=1008, over=60, x1=1228)  # ends of 85 and a tile of 160 world px: level 6's blocks are drawn at 0.92 to 1.08 of their width (platformer.js drawBlock)
PLATFORM = dict(x0=0, x1=610, feet=299)
SLATE = np.array([44, 64, 78], np.float32)  # the far wall's air: what stands before it reads against it
SPIKE_ART, GEODE_ART, CHIME_ART, WEB_ART = 330, 330, 354, 480  # px high, high, high, wide


TWIN = {"fields": (428, 30), "mountains": (400, 60)}  # the star lay on a crystal: its twin, so many px to the left, goes over it; how blue the crystal is
DRY = {"terrain": (6, 30)}  # frames of the new clip before its first drop of water
CLEAN = {"fields": (18, 66)}  # frames before the photo of the rock grew into the magenta


def flat(name, start=3):
    """the clip's settled picture: the median of its later frames, KZMart's star taken out (no clip yet: the rough layout)"""
    f = ROOT / "cave-gen" / f"t-{name}.mp4"  # again2.sh, again3.sh, again4.sh: painted with no photo
    if not f.exists(): f = ROOT / "cave-gen" / f"{name}.mp4"
    if not f.exists():
        print(name, "has no clip yet: the layout"); return np.asarray(Image.open(f.with_suffix(".png")).convert("RGB")).astype(np.float32)
    im = (clip_frames(f, 4.2)[96] if name == "sky" else np.median(clip_frames(f, 2)[slice(*DRY[name], 4)] if name in DRY and f.name.startswith("t-") else clip_frames(f, 3)[slice(*CLEAN[name], 6)] if name in CLEAN and not f.name.startswith("t-") else clip_frames(f, start + 5)[start * 24::12], axis=0)).astype(np.float32)  # the far wall's camera drifts: one frame
    im[STAR] = cv2.inpaint(im[STAR].astype(np.uint8), cv2.dilate((star()[..., 0] > 0).astype(np.uint8), np.ones((7, 7))), 5, cv2.INPAINT_TELEA)
    if name in TWIN and f.name.startswith("t-"):
        dx, blue = TWIN[name]; to, twin = im[530:640, 1090:1215], im[530:640, 1090 - dx:1215 - dx].copy()
        m = (twin[..., 2] - twin[..., 0] > blue) & (twin[..., 1] > 1.6 * twin[..., 0] - 20)
        lab, n = ndimage.label(ndimage.binary_closing(m, iterations=2)); m = (lab == 1 + np.argmax(np.bincount(lab.ravel())[1:])).astype(np.float32)
        m = cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7))), np.ones((5, 5))), (5, 5), 0)[..., None]
        to[:] = to * (1 - m) + twin * m
    return im


bm.flat = flat  # its still() keys these clips


def parts(name, n, solid=False):
    """the n largest things in the clip, left to right, each cut out; solid: the red inside, too near the backdrop for the key, stays as painted"""
    a = still(name)
    if solid:
        raw = flat(name); inside = ndimage.binary_erosion(ndimage.binary_fill_holes(ndimage.binary_closing(a[..., 3] > 60, iterations=6)), iterations=3)
        inside &= np.linalg.norm(raw - np.median(raw[:8], (0, 1)), axis=-1) > 60
        a[inside] = np.dstack([raw, np.full(raw.shape[:2], 255)])[inside]
        f = a.astype(np.float32); pink = np.clip(np.minimum(f[..., 0], f[..., 2]) - f[..., 1], 0, None)  # the backdrop left in the notches
        f[..., 0] -= pink; f[..., 2] -= pink; f[..., 3] *= np.clip((70 - pink) / 40, 0, 1); a = f.clip(0, 255).astype(np.uint8)
    lab, k = ndimage.label(ndimage.binary_dilation(a[..., 3] > 60, iterations=5))
    size = np.bincount(lab.ravel()); size[0] = 0; out = []
    for i in sorted(np.argsort(size)[-n:], key=lambda i: np.nonzero(lab == i)[1].mean()):
        c = a.copy(); c[..., 3] = np.where(lab == i, c[..., 3], 0); ys, xs = np.nonzero(c[..., 3] > 60)
        out.append(c[max(0, ys.min() - 1):ys.max() + 2, max(0, xs.min() - 1):xs.max() + 2])
    return out


def put(a, name, h=None, w=None):
    h = h or round(a.shape[0] * w / a.shape[1]); im = big(a, round(a.shape[1] * h / a.shape[0]), h, 40)
    im.save(FIN / f"{name}.png", optimize=True); print(name, im.size)


def sky():
    """the cave's far wall, duller and cooler the lower it is: the stalagmites, monsters and coins stand out from it"""
    a = flat("sky"); y = np.linspace(0, 1, a.shape[0])[:, None, None]
    grey = a.mean(2, keepdims=True); a = grey + (a - grey) * 0.72
    a = a * (1 - (0.34 + 0.26 * y)) + SLATE * (0.34 + 0.26 * y)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((1760, 990), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 40, 2))
    bk.save(im, "kv-sky.jpg"); print("back: 0x%02x%02x%02x" % tuple(a[:6].mean((0, 1)).astype(int)))


def layers():
    H = bk.LAYER_H
    for name in ("mountains", "fields", "front"):  # the first two are mirrored in the game (platformer.js PLAT_ART): whole
        a = still(name)[:, 3:-3]
        a[..., 3] = np.clip((a[..., 3] / 255. - 0.42) / 0.5, 0, 1) * 255  # the lanterns' glow on the magenta would be a grey rim
        if name == "front": a = bk.seamless(a).astype(np.uint8)
        bk.save(big(a, round(a.shape[1] * H / a.shape[0]), H), f"kv-{name}.png")


def terrain():
    G = GROUND; k = G["over"]; n = round(BELOW / G["k"]) + G["feet"] - G["top"]; cut, end = G["cut"], G["end"]
    a = still("terrain", alone=True)[G["top"]:G["top"] + n]
    tile = a[:, cut:end - k].copy(); tile[:, :k] = bk.join(a[:, end - k:end], a[:, cut:cut + k])
    tile = np.roll(tile, -k, axis=1)  # starts where the left end stops, and ends on the same columns
    left, right = a[:, G["x0"]:G["left"]].copy(), a[:, G["right"]:G["x1"]].copy()
    left[:, -k:] = bk.join(left[:, -k:], a[:, cut:cut + k]); right[:, :k] = bk.join(a[:, cut + k:cut + 2 * k], right[:, :k])
    for img, name in ((left, "ledge-l"), (right, "ledge-r"), (tile, "ground")):
        bk.save(big(img, round(img.shape[1] * G["k"]), round(img.shape[0] * G["k"]), 40), f"kv-{name}.png")
    print(f"kv TOP {(G['feet'] - G['top']) * G['k'] / 3:.0f}, tile {tile.shape[1] * G['k'] / 3:.0f}, ledge {left.shape[1] * G['k'] / 3:.0f} world px")


def floats():
    kp = Image.open(FIN / "kp-platform.png"); P = PLATFORM
    b = still("floats")[:, P["x0"]:P["x1"]]; xs = np.nonzero((b[..., 3] > 128).any(0))[0]; b = b[:, xs.min():xs.max() + 1]
    s = kp.width / b.shape[1]; im = big(b, kp.width, round(b.shape[0] * s), 40)
    out = Image.new("RGBA", kp.size); out.paste(im, (0, PLAT_TOP - round(P["feet"] * s))); bk.save(out, "kv-platform.png")
    put(parts("floats", 2)[1], "kv-web", w=WEB_ART)


def props():
    for a, name, h in zip(parts("props", 3), ("pu-geode", "kv-spike", "shot-web"), (GEODE_ART, SPIKE_ART, 132)): put(a, name, h)


def chimes():
    for i, a in enumerate(parts("chimes", 4, solid=True)): put(a, f"pu-chime-{i + 1}", CHIME_ART)


if __name__ == "__main__":
    for part in sys.argv[1:] or ("sky", "layers", "terrain", "floats", "props", "chimes"): globals()[part]()
