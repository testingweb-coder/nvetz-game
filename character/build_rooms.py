"""The secret rooms, their cannon and mushroom, and the Special World's puzzle pictures, stills off their KZMartMY clips
(secret-gen/<name>.mp4: gen.sh, prompts.py). KZMart's see-through star (bottom right) is taken off: its strength is read where it
lies on plain magenta (gate-gen/portal.mp4).
-> final/pu-room<n>.jpg, final/pu-cannon.png, final/pu-shroom.png, final/clue-<n>.jpg, final/special-world.jpg
The rooms' word plates (pop3/clip-room-<name>.mp4: plates.sh): the clip's first whole frame -> final/room-<name>.png, its place in the
clip -> pop3/meta.json, then build_pop3.py makes final/room-<name>-anim.png of the rest. goal-5, down-5, item-fire, goal-gate-km and goal-gate-kp the same.

    python build_rooms.py [room1 props clue1 special room-swim ...]    from character/
"""
import json
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

from build_pop3 import hang, CLIP_K, FROM, LEAFY, WHOLE, alone, build, dark_rim, key, leafy, room_key, whole, FIX
from build_select import FIN, ROOT, clip_frames
from teal import fire_plate

AT = {"clue6": 5.8}  # s of the clip its picture is taken at, where 2 is not the best
OUT = {**{f"room{n}": f"pu-room{n}" for n in range(1, 7)}, **{f"clue{n}": f"clue-{n}" for n in range(1, 7)}, "special": "special-world"}
STAR = (slice(540, 660), slice(1100, 1220))
PROPS = (("pu-cannon", 300), ("pu-shroom", 300))  # left to right in the picture: name, px high


def star():
    """how strongly the white star covers each pixel, 0..1"""
    f = np.median(clip_frames(ROOT / "gate-gen" / "portal.mp4", 3)[48:], axis=0)[STAR][..., 1]
    a = np.clip((f - np.median(f)) / (255 - np.median(f)), 0, 0.9)
    return np.where(a < 0.02, 0, a)[..., None]


def still(name, clip=None, t=2):
    t = AT.get(name, t)
    f = np.array(clip_frames(clip or ROOT / "secret-gen" / f"{name}.mp4", t + 0.2)[round(t * 24)], np.float32)
    a = star()
    f[STAR] = np.clip((f[STAR] - 255 * a) / (1 - a), 0, 255)
    on = (a[..., 0] > 0).astype(np.uint8)  # its rim does not come off cleanly: that is filled in from both sides
    rim = cv2.dilate(on, np.ones((7, 7))) - cv2.erode(on, np.ones((7, 7)))
    f[STAR] = cv2.inpaint(f[STAR].astype(np.uint8), rim, 4, cv2.INPAINT_TELEA)
    return f


def lift(f, n=48):
    """room 6: its floor lies n px lower in the picture than the other rooms' (platformer.js ROOM_FLOOR): the picture moves up, its brick front goes on below, darker"""
    for x0, x1, src in ((0, 190, 290), (1085, 1280, 692)):  # the black boulders in its two lower corners: bricks from the middle over them
        w = np.clip(np.minimum(np.arange(x1 - x0) + (99 if x0 == 0 else 0), np.arange(x1 - x0)[::-1] + (99 if x1 == 1280 else 0)) / 12, 0, 1)[None, :, None] * np.clip(np.arange(80) / 8, 0, 1)[:, None, None]
        f[640:, x0:x1] = f[640:, x0:x1] * (1 - w) + f[640:, src:src + x1 - x0].copy() * w
    more = f[-n - 1:-1][::-1] * np.linspace(0.92, 0.55, n)[:, None, None]
    return np.concatenate([f[n:], more])


def props():
    a = key(still("props"))
    a[..., 3][a[..., 3] < 24] = 0
    lab, n = ndimage.label(ndimage.binary_dilation(a[..., 3] > 60, iterations=6))
    size = np.bincount(lab.ravel(), minlength=n + 1); size[0] = 0
    big = sorted(np.argsort(size)[-2:], key=lambda i: np.nonzero(lab == i)[1].mean())
    for i, (name, h) in zip(big, PROPS):
        c = a.copy(); c[..., 3] *= lab == i
        ys, xs = np.nonzero(c[..., 3] > 60)
        im = Image.fromarray(c.astype(np.uint8)).crop((xs.min() - 1, ys.min() - 1, xs.max() + 2, ys.max() + 1))
        im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
        im.save(FIN / f"{name}.png", optimize=True); print(name, im.size)


def plate(name):
    f = still(name, ROOT / "pop3" / f"clip-{name}.mp4", FROM.get(name, 0))
    f = FIX.get(name, np.asarray)(f)
    a = whole(leafy(f.astype(np.float32))) if name in LEAFY else room_key(f, name) if name.startswith(("room-", "item-")) and name not in WHOLE else key(f)
    if name != "room-cannon" and name not in LEAFY: a = alone(a, f, False)  # not its sparks
    if name in WHOLE: a = dark_rim(a)
    if name == "item-fire": a = hang(fire_plate(a))
    a[..., 3][a[..., 3] < 24] = 0
    ys, xs = np.nonzero(a[..., 3] > 60); x, y, w, h = xs.min(), ys.min(), np.ptp(xs) + 1, np.ptp(ys) + 1
    Image.fromarray(a[y:y + h, x:x + w].astype(np.uint8)).save(FIN / f"{name}.png", optimize=True)
    file = ROOT / "pop3" / "meta.json"; meta = json.loads(file.read_text())
    meta[name] = dict(s=1 / CLIP_K, x=round(x / CLIP_K), y=round(y / CLIP_K), w=int(w), h=int(h)); file.write_text(json.dumps(meta))
    if name == "room-coins":  # where its count goes (game.html BADGE): the plain dark teal of its medallion
        c = a[y:y + h, x:x + w // 2]; dark = (c[..., 3] > 200) & (c[..., 0] < 60) & (c[..., 2] > c[..., 0] + 25)
        lab, n = ndimage.label(ndimage.binary_opening(dark, iterations=3)); yy, xx = np.nonzero(lab == 1 + np.argmax(ndimage.sum(dark, lab, range(1, n + 1))))
        print(f"badge at {(xx.min() + xx.max()) / 2 / w:.3f}, {(yy.min() + yy.max()) / 2 / h:.3f}, radius {np.ptp(xx) / 2 / w:.3f}")
    print(name, w, h); build(name)


def wide(f, more=132):
    """the Special World: its frame came out upright. The bare stone between the carvings (two columns of it, left and right of the
    middle leaf) is drawn out by more px each, and with it the plain panel inside; the leaf stays in the middle"""
    out = lambda a, b: f[:, [a]] + (f[:, [b]] - f[:, [a]]) * np.linspace(0, 1, more)[None, :, None]
    return np.concatenate([f[:, :592], out(591, 593), f[:, 592:689], out(688, 690), f[:, 689:]], 1)


if __name__ == "__main__":
    for name in sys.argv[1:] or [*OUT, "props"]:
        if name == "props": props()
        elif name.startswith(("room-", "goal-", "down-", "item-")): plate(name)
        else: Image.fromarray((wide(still(name)) if name == "special" else lift(still(name)) if name == "room6" else still(name)).astype(np.uint8)).save(FIN / f"{OUT[name]}.jpg", quality=88, optimize=True); print(OUT[name])
