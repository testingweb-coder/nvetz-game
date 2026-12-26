"""What moves on the title's logo and buttons, all of it cut from the pictures themselves (final/logo.png, btn-on.png,
btn-off.png stay as they are):
  final/title-fx.png + -phaser.json   the logo and the chosen button without their wings, the wings in POSES poses, and pieces
                                      of light that game.html (playTitleFx) lights in turn: the teal ring in wedges, a glint
                                      over logo and buttons in slanted slices, the stars, the paws. A piece's frame is as large
                                      as its picture (at half size: the slices and wedges), so each is simply laid over it
"""
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

FIN = Path(__file__).parent / "final"
POSES = 16
WEDGES = 48  # round the whole ring; those behind the letters are empty and left out
# a wing's outline up to the rim it grows from (the left one; the right one is its mirror image), and where it is rooted
LOGO_WING = [(105, 338), (109, 337), (115, 340), (124, 348), (140, 357), (158, 364), (178, 370), (187, 373), (197, 383), (208, 397),
             (220, 416), (230, 437), (238, 456), (240, 461), (232, 468), (216, 472), (203, 469), (191, 461), (183, 452), (181, 447),
             (188, 445), (177, 447), (162, 441), (149, 431), (140, 420), (134, 410), (136, 405), (145, 405), (133, 398), (121, 386),
             (112, 371), (106, 354)]
BTN_WING = [(6, 11), (8, 12), (18, 24), (32, 38), (48, 49), (60, 54), (69, 59), (68, 64), (62, 72), (56, 77), (48, 81), (55, 88),
            (62, 95), (68, 103), (71, 109), (67, 116), (58, 118), (49, 115), (42, 109), (38, 104), (39, 102), (30, 99), (20, 90),
            (13, 80), (11, 72), (13, 70), (21, 73), (12, 63), (5, 48), (2, 32), (3, 18)]


def load(name):
    return np.array(Image.open(FIN / name).convert("RGBA")).astype(np.float32)


def wing(im, outline, root, up, down, flip=0):
    """(im without this wing, the wing in POSES poses from down to up). flip: the mirror line's x + 1, for a right wing.
    It bends, more the further from its root, so it never comes off the rim."""
    if flip:
        body, poses = wing(np.roll(im[:, ::-1], flip - im.shape[1], 1), outline, root, up, down)
        back = lambda a: np.roll(a, im.shape[1] - flip, 1)[:, ::-1]
        return back(body), [back(p) for p in poses]
    h, w = im.shape[:2]
    big = np.zeros((h * 4, w * 4), np.uint8)
    cv2.fillPoly(big, [np.int32(np.array(outline) * 4 + 2)], 255)
    m = cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    inner = cv2.erode(m, np.ones((9, 9)))
    m[(im[..., 2] - im[..., 0] > 25) & (inner < 1)] = 0  # at its outer edge the clouds and the ring are not wing
    # behind it: what stands beside it (the ring, the clouds) goes on a few pixels, then nothing
    hole = (cv2.dilate(m, np.ones((3, 3))) > 0.02).astype(np.uint8)
    al, pre = im[..., 3], im[..., :3] * im[..., 3:] / 255
    fill = cv2.inpaint(np.dstack([pre]).round().astype(np.uint8), hole, 5, cv2.INPAINT_TELEA).astype(np.float32)
    fal = cv2.inpaint(al.round().astype(np.uint8), hole, 5, cv2.INPAINT_TELEA).astype(np.float32)
    fade = np.clip((14 - cv2.distanceTransform(hole, cv2.DIST_L2, 5)) / 8, 0, 1)
    body = im.copy()
    body[..., :3] = np.where(hole[..., None] > 0, fill * 255 / np.maximum(fal, 1)[..., None], im[..., :3])
    body[..., 3] = np.where(hole > 0, fal * fade, al)
    part = np.dstack([im[..., :3] * (al * m)[..., None] / 255, al * m])
    y, x = np.mgrid[:h, :w].astype(np.float32)
    dx, dy = x - root[0], y - root[1]
    reach = np.hypot(outline[0][0] - root[0], outline[0][1] - root[1])
    bend = np.clip((np.hypot(dx, dy) / reach - 0.2) / 0.8, 0, 1.2) ** 1.3
    poses = []
    for i in range(POSES):
        a = np.radians(down + (up - down) * i / (POSES - 1)) * bend
        c, s = np.cos(a), np.sin(a)
        p = cv2.remap(part, np.float32(root[0] + dx * c + dy * s), np.float32(root[1] - dx * s + dy * c), cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
        poses.append(np.dstack([p[..., :3] * 255 / np.maximum(p[..., 3:], 1), p[..., 3]]).clip(0, 255))
    return body.clip(0, 255), poses


def light(colour, amount):
    """A piece of light: added to what is under it."""
    return np.dstack([np.broadcast_to(np.float32(colour), amount.shape + (3,)), amount.clip(0, 1) * 255])


def half(a):
    return cv2.resize(a, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)


def slices(im, step, weight):
    """The glint's way over a picture, left to right, in slanted slices that fade into each other."""
    h, w = im.shape[:2]
    y, x = np.mgrid[:h, :w].astype(np.float32)
    u = (x + (h - y) * 0.35) / step
    r, b, lum = im[..., 0], im[..., 2], im[..., :3].max(-1)
    gold = np.clip((r - b - 25) / 50, 0, 1) * (im[..., 3] / 255) * weight
    dark = np.clip((95 - lum) / 40, 0, 1) * (im[..., 3] > 200) * weight
    amount = cv2.GaussianBlur(np.maximum(gold * 0.9, dark * 0.42), (0, 0), 1)
    cool = half(np.clip(cv2.GaussianBlur(dark - gold, (0, 0), 2), 0, 1))[..., None]  # warm on gold, cool on what is dark
    tint = np.float32((255, 244, 214)) * (1 - cool) + np.float32((170, 236, 255)) * cool
    out = {}
    for i in range(int(u.max()) + 2):
        a = half(amount * np.clip(np.cos((u - i) * np.pi / 2), 0, 1) ** 2 * (np.abs(u - i) < 1))
        if a.max() > 0.08:
            out[i] = light(tint, a)
    return out


def twinkle(im, cx, cy, r, teal=False):
    """One star (or teal jewel) alone: added over itself a little larger, it flashes."""
    h, w = im.shape[:2]
    y, x = np.mgrid[:h, :w].astype(np.float32)
    d = np.hypot(x - cx, y - cy) / r
    lit = im[..., 1] - im[..., 0] - 40 if teal else np.maximum(im[..., 0] - im[..., 2] - 20, (im[..., :3].min(-1) - 215) * 2)
    a = np.clip(lit / 60, 0, 1) * np.clip((1 - d) * 5, 0, 1) * (im[..., 3] / 255)
    return np.dstack([im[..., :3], cv2.GaussianBlur(a, (0, 0), 0.6) * 255])


def main():
    f = {}
    logo, on, off = load("logo.png"), load("btn-on.png"), load("btn-off.png")
    H, W = logo.shape[:2]

    body, lw = wing(logo, LOGO_WING, (228, 430), 9, -4)
    body, rw = wing(body, [(x - 3, y) for x, y in LOGO_WING], (225, 430), 9, -4, flip=W)
    btn, bl = wing(on, BTN_WING, (66, 84), 9, -4)
    btn, br = wing(btn, BTN_WING, (66, 84), 9, -4, flip=on.shape[1])
    for i in range(POSES):
        for name, a in (("wingL", lw), ("wingR", rw), ("btnL", bl), ("btnR", br)):
            f[f"{name}-{i}"] = a[i]
    f["logo"], f["btn"] = body, btn

    # the ring: an ellipse round the letters, seen where it comes out left and right of them
    y, x = np.mgrid[:H, :W].astype(np.float32)
    r, g, b = body[..., 0], body[..., 1], body[..., 2]
    ring = np.clip((np.minimum(g, b) - r - 55) / 60, 0, 1) * (np.minimum(g, b) > 120)
    side = np.maximum(np.clip((158 - x) / 6, 0, 1) * (y > 290) * (y < 430), np.clip((x - 862) / 6, 0, 1) * (y > 212) * (y < 368))
    ring = ring * side * (body[..., 3] / 255)
    ring[np.hypot(x - 967, y - 240) < 24] = 0  # the cat's collar
    core = cv2.morphologyEx(ring, cv2.MORPH_CLOSE, np.ones((9, 9)))  # its white middle too
    ring = np.maximum(core * 0.9, cv2.GaussianBlur(core, (0, 0), 6) * 0.9)
    tilt = np.arctan2(250 - 385, 1118 - 20)
    dx, dy = x - 569, y - 317
    turn = np.arctan2((dy * np.cos(tilt) - dx * np.sin(tilt)) / 66, (dx * np.cos(tilt) + dy * np.sin(tilt)) / 553)  # clockwise
    u = turn / (2 * np.pi) * WEDGES % WEDGES
    for i in range(WEDGES):
        d = np.abs((u - i + WEDGES / 2) % WEDGES - WEDGES / 2)
        a = half(ring * np.cos(np.clip(d, 0, 1) * np.pi / 2) ** 2)
        if a.max() > 0.08:
            f[f"ring-{i}"] = light((190, 255, 248), a)

    calm = 1 - np.clip(cv2.GaussianBlur((logo[..., 2] - logo[..., 0] > 60).astype(np.float32) * (logo[..., 2] > 170), (0, 0), 2) * 3, 0, 1)
    wings = np.maximum(lw[POSES // 3][..., 3], rw[POSES // 3][..., 3]) / 255
    f |= {f"glint-{i}": a for i, a in slices(body, 30, calm * (1 - np.clip(cv2.GaussianBlur(wings, (0, 0), 3) * 2, 0, 1))).items()}
    f |= {f"on-{i}": a for i, a in slices(btn, 26, 1).items()}
    f |= {f"off-{i}": a for i, a in slices(off, 26, 1).items()}

    stars = [(93, 215, 34), (333, 98, 26), (293, 114, 10), (427, 140, 16), (568, 55, 52), (800, 100, 24), (829, 126, 12), (1037, 207, 11),
             (1018, 261, 19), (133, 452, 16), (241, 389, 9), (286, 451, 9), (889, 388, 9), (845, 451, 9), (278, 416, 24), (858, 416, 24)]
    for i, s in enumerate(stars):
        f[f"star-{i}"] = twinkle(logo, *s)
    f["paw-0"] = twinkle(logo, 564, 480, 44, teal=True)
    for i, s in enumerate([(320, 29, 24), (320, 132, 22), (79, 82, 12), (560, 82, 12)]):
        f[f"gem-{i}"] = twinkle(on, *s)
    for i, cx in enumerate((119, 525)):
        f[f"step-{i}"] = twinkle(on, cx, 84, 28, teal=True)
    pack(f)


def pack(frames, wide=2048, pad=2):
    cut = {}
    for name, a in frames.items():
        im = Image.fromarray(a.round().clip(0, 255).astype(np.uint8), "RGBA")
        x0, y0, x1, y1 = Image.fromarray(np.uint8(a[..., 3] > 3)).getbbox()
        cut[name] = im.crop((x0, y0, x1, y1)), x0, y0, im.size
    at, x, y, row = {}, 0, 0, 0
    for name in sorted(cut, key=lambda n: -cut[n][0].height):
        t = cut[name][0]
        if x + t.width > wide:
            x, y, row = 0, y + row + pad, 0
        at[name] = x, y
        x, row = x + t.width + pad, max(row, t.height)
    sheet, meta = Image.new("RGBA", (wide, y + row)), {}
    for name, (t, x0, y0, size) in cut.items():
        x, y = at[name]
        sheet.paste(t, (x, y))
        meta[name] = {"frame": {"x": x, "y": y, "w": t.width, "h": t.height}, "rotated": False, "trimmed": True,
                      "spriteSourceSize": {"x": x0, "y": y0, "w": t.width, "h": t.height}, "sourceSize": {"w": size[0], "h": size[1]}}
    sheet.save(FIN / "title-fx.png", optimize=True)
    (FIN / "title-fx-phaser.json").write_text(json.dumps({"frames": meta, "meta": {
        "app": "build_title_fx.py", "image": "title-fx.png", "format": "RGBA8888", "size": {"w": sheet.width, "h": sheet.height},
        "scale": "1", "animations": {}}}, indent=1), encoding="utf-8")
    print(f"title-fx.png {sheet.size}, {len(meta)} pieces")


if __name__ == "__main__":
    main()
