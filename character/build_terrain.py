"""The ground and floating platform of level 2 (ko, a grassy bamboo orchard terrace) and level 4 (kr, mossy old stone and a
fallen log) from their KZMart clips (terr-gen/run.sh): final/{ko,kr}-{ground,ledge-l,ledge-r,platform}.png.
Level 1's come from build_kampung.py, level 3's from build_orchard.py.

    python build_terrain.py [ko|kr]    prints each ground's TOP for platformer.js PLAT_ART
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

import build_kampung as bk

GEN = bk.ROOT / "terr-gen"
BELOW = 318  # art px drawn under the line feet stand on, as level 1's ground
PLAT_TOP = 84  # the row feet stand on in kp-platform.png (platformer.js KP.PLAT_TOP * ART)
# k: art px per clip px. feet: the row feet stand on; top: first row kept; left end: x0..cut; tile: cut..end, its last
# `over` px laid over its start
ART = {
    "ko": dict(k=1.3, feet=301, top=196, blades=288, x0=40, cut=304, end=903, over=54, plat_feet=292),
    "kr": dict(k=1.06, feet=278, top=106, x0=40, cut=222, end=1066, over=60, plat_feet=300),
}


def still(name):
    """The clip's settled picture as RGBA: the median of its later frames (drifting leaves and sparkles go), backdrop out."""
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["ffmpeg", "-v", "error", "-ss", "4", "-i", str(GEN / f"{name}.mp4"), "-vf", "fps=3", "-t", "9", f"{d}/%03d.png"], check=True)
        im = np.median([np.asarray(Image.open(f).convert("RGB")) for f in sorted(Path(d).glob("*.png"))], axis=0).astype(np.float32)
    M = np.median(np.concatenate([im[:8].reshape(-1, 3), im[-8:].reshape(-1, 3)]), 0)
    # how much of the backdrop shows: nothing in these pictures is redder AND bluer than it is green, so the gaps
    # between thin fern leaves come out clear (a key by distance left them brown)
    pink = lambda c: np.minimum(c[..., 0], c[..., 2]) - c[..., 1]  # noqa: E731
    a = np.clip((1 - pink(im) / pink(M) - 0.08) / 0.84, 0, 1)
    f = np.clip((im - (1 - a[..., None]) * M) / np.maximum(a, 0.05)[..., None], 0, 255)
    spill = np.clip(pink(f), 0, None)
    f[..., 0] -= spill; f[..., 2] -= spill
    # video keeps colour at half size, so the backdrop's red ran into thin leaves and edges
    if name.startswith("kr"):  # ferns and mushrooms are never redder than green
        top = np.s_[:ART["kr"]["plat_feet"] - 6 if name == "kr-platform" else ART["kr"]["feet"] - 8]
        f[top][..., 0] = np.minimum(f[top][..., 0], f[top][..., 1] * 0.85)
    else:  # straw and bamboo: at the edges only, the fallen leaves are red
        edge = bk.ndimage.binary_dilation(a < 0.5, iterations=5)
        if name == "ko-terrain":  # and all through the straw
            edge[:ART["ko"]["blades"]] |= (f[..., 0] < f[..., 1] * 1.75)[:ART["ko"]["blades"]]
        f[..., 0] = np.where(edge, np.minimum(f[..., 0], f[..., 1] * 1.3), f[..., 0])
    out = np.dstack([f, a * 255]).astype(np.uint8)
    lab, n = bk.ndimage.label(a > 0.3)
    big = 1 + int(np.argmax(np.bincount(lab.ravel())[1:]))
    out[~bk.ndimage.binary_dilation(lab == big, iterations=3), 3] = 0
    return out


def green(a, m):
    """The clip's dry straw as fresh grass, where m (0..1): its light and shade kept, on the leaf strip's own greens."""
    f = a[..., :3].astype(np.float32)
    lum = f @ np.array([0.3, 0.59, 0.11], np.float32)
    new = np.dstack([np.interp(lum, [80, 120, 155, 200], c) for c in ([24, 62, 122, 205], [84, 138, 190, 236], [22, 26, 30, 70])])
    # the fallen leaves stay red; specks as red are the backdrop between two blades
    leaf = bk.ndimage.binary_opening(f[..., 0] > f[..., 1] * 1.6, iterations=4)
    leaf = bk.ndimage.binary_dilation(leaf, iterations=5) & (f[..., 0] > f[..., 1] * 1.4)
    w = (m * (1 - bk.ndimage.gaussian_filter(leaf.astype(np.float32), 0.7)))[..., None]
    a[..., :3] = f * (1 - w) + new * w
    return a


def ground(P):
    A = ART[P]
    a = still(f"{P}-terrain")
    if P == "ko":
        m = np.zeros(a.shape[:2], np.float32); m[:A["blades"] + 4] = 1
        a = green(a, m * np.clip((a[..., 0].astype(np.float32) - a[..., 1]) / 30, 0, 1))  # the leaf strip is green already
    K, top, bottom = A["k"], A["top"], A["feet"] + round(BELOW / A["k"])
    if P == "ko":  # the grass all stands behind Mochi: at its full height the feet looked to hang in front of it
        im = Image.fromarray(a[top:A["blades"]], "RGBA")
        short = np.asarray(im.resize((im.width, round(im.height * 0.5)), Image.LANCZOS))
        a = np.concatenate([short, a[A["blades"]:bottom]])
        top += im.height - len(short)
    else:
        a = a[top:bottom]
    k, cut, end = A["over"], A["cut"], A["end"]
    tile = a[:, cut:end - k].copy()
    tile[:, :k] = bk.join(a[:, end - k:end], a[:, cut:cut + k]).astype(np.uint8)
    left = a[:, A["x0"]:cut + k].copy()
    tile = np.roll(tile, -k, axis=1)  # starts where the left end stops, and ends on the same columns
    if P == "ko":  # mirrored, from the far side of the bamboo post the tile ends on
        right = a[:, A["x0"]:cut][:, ::-1].copy()
    else:  # the clip's own end, laid over what follows the tile
        right = a[:, 1090:1242].copy()
        right[:, :k] = bk.join(a[:, cut + k:cut + 2 * k], right[:, :k]).astype(np.uint8)
    for img in (left, right, tile):  # a leaf tip the overlap cut loose
        lab, _ = bk.ndimage.label(img[..., 3] > 40)
        img[(np.bincount(lab.ravel()) < 200)[lab], 3] = 0
    for img, n in ((left, "ledge-l"), (right, "ledge-r"), (tile, "ground")):
        im = Image.fromarray(img.copy(), "RGBA")
        bk.save(im.resize((round(im.width * K), round(im.height * K)), Image.LANCZOS), f"{P}-{n}.png")
    print(f"{P} TOP {(A['feet'] - top) * K / 3:.0f}, tile {tile.shape[1] * K / 3:.0f}, ledge {left.shape[1] * K / 3:.0f} world px")


def platform(P):
    a = still(f"{P}-platform")
    if P == "ko":  # the straw is what lands on the bare raft after 3.2 s
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["ffmpeg", "-v", "error", "-ss", "3.2", "-i", str(GEN / "ko-platform.mp4"), "-frames:v", "1", f"{d}/b.png"], check=True)
            bare = np.asarray(Image.open(f"{d}/b.png").convert("RGB")).astype(np.float32)
        m = np.linalg.norm(a[..., :3] - bare, axis=-1) > 45
        m[340:] = m[:, :322] = m[:, 968:] = False
        m = bk.ndimage.binary_opening(bk.ndimage.binary_closing(m, iterations=5), iterations=2)
        a = green(a, bk.ndimage.gaussian_filter(m.astype(np.float32), 1))
    ys, xs = np.nonzero(a[..., 3] > 128)
    a = a[:, xs.min():xs.max() + 1]
    kp = Image.open(bk.FIN / "kp-platform.png")
    s = kp.width / a.shape[1]
    im = Image.fromarray(a, "RGBA").resize((kp.width, round(a.shape[0] * s)), Image.LANCZOS)
    y = PLAT_TOP - round(ART[P]["plat_feet"] * s)
    out = Image.new("RGBA", kp.size)
    out.paste(im, (0, y))
    bk.save(out, f"{P}-platform.png")


if __name__ == "__main__":
    for P in sys.argv[1:] or ART:
        ground(P); platform(P)
