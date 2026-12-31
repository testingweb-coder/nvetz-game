"""Build the simple top HUD pieces (hud3/): final/hud-<piece>-sharp.png + final/hud-<piece>-anim.png (light sweep loop).

Each piece is its own KZMartMY clip (gen_kzmart.py, i2v from the old piece filling a 1920x1080 magenta frame,
prompt hud3/prompt-big-<piece>.txt): the old piece is redrawn as a plain dark teal capsule with a polished gold rim
(no wings, stars or glow) and then holds still. KZMart gives 720p, so the still is the median of ~2 s of the held
frames (no compression noise, no drifting sparkle dust), keyed off magenta, then mapped onto the old piece's pixels:
a scale and a shift that put one feature (a socket, the clock, the ring) where the game already draws over it, so
the game's socket coordinates mostly hold (game.html notes the few that moved).

    python build_hud3.py [piece ...]
"""
import json
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

from build_hud2 import key, light_loop, N, FPS, panel_front

D = "hud3"
# piece: (clip, held from s, for s, crop box in the 1280x720 still, scale, a point in the still -> where it goes in
# the piece, piece size). Points measured on the stills (see each comment)
PIECES = {
    # first paw socket's centre (rims 566/646 x, 356/436 y; sockets 100 px apart, the old 59.8) onto the old first
    # socket, 310.6,180 (PAW_X/PAW_Y). The mana slots then land within 2 px of drawMana's
    "panel": ("big-panel", 2.4, 2.2, (130, 150, 1120, 610), 0.598, (606, 396), (310.6, 180), (668, 304)),  # 8 px taller than the old piece: the badge reaches lower
    # the counter capsule (168..1111 x 262..567 in the still): its socket's centre (ring 218..441 wide) onto the old
    # pill's icon socket, 86,113 (layoutPlatHud); 117 px tall, ending at 386 of the old 390
    "pill": ("big-pill", 2.4, 2.2, (150, 240, 1130, 590), 0.385, (330, 414), (86, 113), (394, 180)),
    # the timer: the same capsule, 286 px longer (the timer clip came back with a bump on its top), with the timer
    # clip's clock over the socket; spans 4..477 like the old plaque, the clock's centre at 66,110 (layoutPlatHud)
    "timer": ("big-pill", 2.4, 2.2, (150, 240, 1420, 590), 0.385, (330, 414), (66.4, 110), (487, 194), "timer"),
    # the gear button: its gold ring (391..894 x 141..599 in the still: the clip squashed it 9% flat) onto the old
    # button's centre 98,98 (drawGear), outer radius 76 (its shadow fits the piece), round again
    "gear": ("big-gear", 2.4, 2.2, (360, 110, 930, 640), (76 / 251.5, 76 / 229), (642.5, 370), (98, 98), (194, 188)),
    # the boss plates: the portrait ring's centre (its top and right edge; inside radius 165..169) onto 589.6,151.2,
    # at 0.532, so the inside is 88.8 like the old plate's (BOSS_S) and its right end where the old horns ended.
    # Their HP sockets (Hough, hud3/circles.py) then land within 3 px of each other: game.html BOSS_PLATE
    "boss": ("big-boss", 2.4, 2.2, (130, 130, 1160, 620), 0.532, (939.6, 355.4), (589.6, 151.2), (705, 323)),
    "boss-goose": ("big-boss-goose", 2.4, 2.2, (130, 130, 1160, 620), 0.532, (934.1, 360.9), (589.6, 151.2), (705, 323)),
    "boss-octopus": ("big-boss-octopus", 2.4, 2.2, (130, 130, 1160, 620), 0.532, (931.8, 357.2), (589.6, 151.2), (705, 323)),
    "boss-orangutan": ("big-boss-orangutan", 2.4, 2.2, (130, 130, 1160, 620), 0.532, (931.8, 357.2), (589.6, 151.2), (705, 323)),  # filmed from the octopus still: the same places
    "boss-croc": ("big-boss-croc", 2.4, 2.2, (130, 130, 1160, 620), 0.532, (931.8, 357.2), (589.6, 151.2), (705, 323)),  # this one too
}
HALF = {"boss", "boss-goose", "boss-octopus", "boss-orangutan", "boss-croc"}  # light loop made at half size (game.html: 502x162 cells)
LONG = 300  # the boss plates are this much longer than filmed, for a long health bar (game.html BOSS_PLATE.bar)
WIDEN, CLOCK = 286, ("big-timer", 1.5, (401, 380), 89)  # the clock: frame at 1.5 s, its centre and outer radius


def timer(k):
    """the counter capsule made WIDEN px longer (its even middle stretched), the clock over its socket"""
    import subprocess, tempfile
    l, m, r = k[:, :600], k[:, 600:800], k[:, 800:]
    m = np.asarray(Image.fromarray(np.clip(m, 0, 255).astype(np.uint8)).resize((200 + WIDEN, k.shape[0]), Image.BICUBIC)).astype(np.float32)
    k = np.concatenate([l, m, r], 1)  # WIDEN px wider than the still: the box reaches past 1280
    clip, t, (cx, cy), cr = CLOCK
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", f"{D}/{clip}.mp4", "-frames:v", "1", f"{tmp}/c.png"], check=True)
        f = np.asarray(Image.open(f"{tmp}/c.png").convert("RGB")).astype(np.float32)
    c = key(f)[cy - cr - 2:cy + cr + 3, cx - cr - 2:cx + cr + 3]
    yy, xx = np.mgrid[0:c.shape[0], 0:c.shape[1]]
    c[..., 3] *= np.clip(cr + 0.5 - np.hypot(xx - cr - 2, yy - cr - 2), 0, 1)  # just the round clock
    d = round(2 * 113)  # over the socket's ring (outer radius ~111)
    c = np.asarray(Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize((d, d), Image.LANCZOS)).astype(np.float32)
    x0, y0 = 330 - d // 2, 414 - d // 2
    under = k[y0:y0 + d, x0:x0 + d]
    al = c[..., 3:] / 255
    under[..., :3] = c[..., :3] * al + under[..., :3] * (1 - al)
    under[..., 3:] = np.maximum(under[..., 3:], c[..., 3:])
    return k


def lengthen(a):
    """a boss plate with its three sockets gone and its middle LONG px longer: the plain columns between two sockets,
    faded at both ends into what stands there"""
    x0, x1, n, f = 236, 462, 226 + LONG, 70
    a = a.astype(np.float32); plain, l, r = (a[:, c:c + 4].mean(1)[:, None] for c in (307, x0 - 4, x1))
    t = np.arange(n)[None, :, None]; lt, rt = np.clip(1 - t / f, 0, 1), np.clip(1 - (n - 1 - t) / f, 0, 1)
    mid = plain * (1 - lt - rt) + l * lt + r * rt
    return np.clip(np.concatenate([a[:, :x0], mid, a[:, x1:]], 1), 0, 255).astype(np.uint8)


def still(clip, t0, dur):
    """median of the held frames: compression noise and passing sparkle dust drop out"""
    import subprocess, tempfile, glob
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(dur), "-i", f"{D}/{clip}.mp4",
                        "-vf", "fps=10", f"{tmp}/%02d.png"], check=True)
        st = np.stack([np.asarray(Image.open(f).convert("RGB")).astype(np.float32) for f in sorted(glob.glob(f"{tmp}/*.png"))])
    return np.median(st, 0)


def build(name):
    clip, t0, dur, box, s, src, dst, (w, h), *fix = PIECES[name]
    k = key(still(clip, t0, dur))
    if fix:
        k = globals()[fix[0]](k)
    x0, y0, x1, y1 = box
    k[:y0], k[y1:], k[:, :x0], k[:, x1:] = 0, 0, 0, 0  # only this piece (no stray sparkle)
    lab, n = ndimage.label(k[..., 3] > 40)  # the piece, not specks
    sizes = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
    k[~ndimage.binary_dilation(lab == 1 + int(np.argmax(sizes)), iterations=3), 3] = 0
    im = Image.fromarray(np.clip(k, 0, 255).astype(np.uint8))
    # piece px p = s * (still px - src) + dst, so still px = p / s + (src - dst / s); s may be (across, down)
    sx, sy = s if isinstance(s, tuple) else (s, s)
    im = im.transform((w, h), Image.AFFINE, (1 / sx, 0, src[0] - dst[0] / sx, 0, 1 / sy, src[1] - dst[1] / sy), Image.BICUBIC)
    a = np.asarray(im).copy()
    assert a[0, :, 3].max() < 40 and a[-1, :, 3].max() < 40 and a[:, 0, 3].max() < 40 and a[:, -1, 3].max() < 40, f"{name} runs off its {w}x{h} piece"
    if name in HALF:
        a = lengthen(a)
    Image.fromarray(a).save(f"final/hud-{name}-sharp.png", optimize=True)
    if name in HALF:
        w, h = round((w + LONG) / 2), round(h / 2)
        a = np.asarray(Image.fromarray(a).resize((w, h), Image.LANCZOS))
    frames, _ = light_loop(a.astype(float))
    cols = max(1, 2048 // w)
    sheet = Image.new("RGBA", (w * cols, h * -(-N // cols)))
    for i, f in enumerate(frames):
        sheet.paste(Image.fromarray(f), (i % cols * w, i // cols * h))
    sheet.save(f"final/hud-{name}-anim.png", optimize=True)
    print(f"{name}: {w}x{h}, sheet {sheet.size}")


def badge():
    """the paw badge under the ring goes over the portrait too: hud-panel-front.png gets it from the sharp piece"""
    f, p = np.asarray(Image.open("final/hud-panel-front.png")).copy(), np.asarray(Image.open("final/hud-panel-sharp.png"))
    y0, x0, x1 = 240, 110, 190  # below the ring's inside, round its bottom
    f[y0:, x0:x1] = p[y0:, x0:x1]
    Image.fromarray(f).save("final/hud-panel-front.png", optimize=True)


# the boss's portrait, like Mochi's: its body inside the ring, its head out over the rim. The boss's idle_0 frame,
# looking left: (atlas, the frame point set on the ring's centre, its scale on screen (game.html), how far that point
# sits above the centre in ring radii, the head as an ellipse in the frame: centre and radii)
FACES = {
    "boss": ("buffalo", (315, 160), 0.44, 0.45, (300, 126, 94, 48)),
    "boss-goose": ("goose", (290, 70), 0.62, 0.65, (285, 54, 58, 36)),
    "boss-octopus": ("octopus", (200, 138), 0.42, 0.5, (195, 125, 70, 55)),
    "boss-orangutan": ("orangutan", (241, 125), 0.47, 0.35, (244, 104, 58, 50)),
    "boss-croc": ("croc", (345, 195), 0.46, 0.2, (375, 190, 80, 50)),
}
FACE_BOX = (440, 0, 780, 323)  # before the plate is made LONG px longer (game.html: 740) (the buffalo's horn reaches 773, past the plate's 705) where hud-<plate>-face.png sits on its plate (game.html: BOSS_FACE)
RING, RING_R, BOSS_S = (589.6, 151.2), 82, 31.5 * 0.8 / 88.8  # game.html BOSS_PLATE, BOSS_S


def hole(p, cx, cy):
    """how much of each pixel lies inside the ring, 0 to 1: up to where its gold starts, felt outwards from the centre"""
    import math
    gold = (p[..., 0].astype(int) > 130) & (p[..., 0].astype(int) - p[..., 2] > 60)
    r = np.array([next((q for q in np.arange(RING_R - 8, RING_R + 20, 0.5) if gold[round(cy + q * math.sin(t)), round(cx + q * math.cos(t))]), np.nan)
                  for t in np.radians(np.arange(360))])
    r = ndimage.median_filter(np.where(np.isnan(r), np.nanmedian(r), r), 61, mode="wrap") - 1  # the badge's own gold does not bend it
    yy, xx = np.mgrid[0:p.shape[0], 0:p.shape[1]]
    edge = np.interp(np.degrees(np.arctan2(yy - cy, xx - cx)) % 360, np.arange(361), np.append(r, r[0]))
    return np.clip(edge - np.hypot(xx - cx, yy - cy) + 0.5, 0, 1)


def face(name):
    import json
    from PIL import ImageDraw, ImageFilter
    atlas, (fx, fy), fs, up, (hx, hy, hrx, hry) = FACES[name]
    j = json.load(open(f"final/{atlas}-phaser.json"))
    r = j["frames"]["idle_0"]["frame"]
    im = Image.open("final/" + j["meta"]["image"]).convert("RGBA").crop((r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]))
    head = Image.new("L", im.size)
    ImageDraw.Draw(head).ellipse((hx - hrx, hy - hry, hx + hrx, hy + hry), fill=255)
    head = np.asarray(head.filter(ImageFilter.GaussianBlur(10)))
    k = fs / BOSS_S  # frame px to plate px
    im = im.transpose(Image.FLIP_LEFT_RIGHT).resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    head = np.asarray(Image.fromarray(head[:, ::-1]).resize(im.size, Image.LANCZOS))
    x0, y0, x1, y1 = FACE_BOX
    cx, cy = RING[0] - x0, RING[1] - y0  # the ring's centre in the face image
    at = (round(cx - (im.width / k - fx) * k), round(cy - up * RING_R - fy * k))  # flipped: the point is fx from the right
    body, top = Image.new("RGBA", (x1 - x0, y1 - y0)), Image.new("RGBA", (x1 - x0, y1 - y0))
    body.paste(im, at, im)
    a = np.asarray(im).copy(); a[..., 3] = (a[..., 3].astype(int) * head // 255).astype(np.uint8)
    top.paste(Image.fromarray(a), at, Image.fromarray(a))
    p = np.asarray(Image.open(f"final/hud-{name}-sharp.png").crop((x0 + LONG, y0, x1 + LONG, y1))).copy()
    ring = hole(p, cx, cy)
    b = np.asarray(body).copy(); b[..., 3] = (b[..., 3] * ring).astype(np.uint8)
    out = Image.fromarray(b)
    # the ring's lower rim and the badge go over the body, as hud-panel-front.png does Mochi's; the head over them
    yy, xx = np.mgrid[0:p.shape[0], 0:p.shape[1]]
    out_of = (yy < cy) | (ring > 0.5) | (np.abs(xx - cx) > RING_R + 12)
    if name in ("boss-octopus", "boss-orangutan", "boss-croc"):  # it fills the ring: the badge's top edge goes over its chest
        out_of &= (yy < 201 + 0.66 * np.abs(xx - cx + 3.6)) | (np.abs(xx - cx + 3.6) > 38)
    p[out_of, 3] = 0
    out.alpha_composite(Image.fromarray(p)); out.alpha_composite(top)
    o = np.asarray(out)
    print(name, "bbox in plate px", [v + d for v, d in zip(out.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox(), FACE_BOX[:2] * 2)])
    assert o[0, :, 3].max() < 8 and o[:, 0, 3].max() < 8 and o[:, -1, 3].max() < 8, f"{name}'s face runs off its box"
    out.save(f"final/hud-{name}-face.png", optimize=True)
    print(f"{name} face: {out.size}")



def bossbar(W=1500, SLOT=29):
    """final/hud-bossbar.png, every boss's health bar: KZMart's frame (hud3/prompt-bossbar.txt), its two ends as filmed and the
    straight rails between them drawn out, so the slot is long and thin. Prints game.html's BOSS_BAR"""
    from build_pop3 import dark_rim, key
    from build_select import ROOT, clip_frames
    im = np.median(clip_frames(ROOT / "hud3/big-bossbar.mp4", 6)[72::6], axis=0)
    x0, x1, y0, y1, l, r = 92, 1188, 308, 446, 200, 1085  # the frame, and where its ends stop
    top, bottom, left, right = 339, 414, 175, 1107  # the slot
    k = SLOT / (bottom - top)
    a = dark_rim(key(im.astype(np.float32))).clip(0, 255).astype(np.uint8)
    a[600 - 40:600 + 40, 1110:1210] = 0  # KZMart's star
    im = Image.fromarray(a)
    h = round((y1 - y0) * k)
    part = lambda u, v, w: im.crop((u, y0, v, y1)).resize((w, h), Image.LANCZOS)
    e0, e1 = round((l - x0) * k), round((x1 - r) * k)
    out = Image.new("RGBA", (W, h))
    out.paste(part(x0, l, e0), (0, 0)); out.paste(part(l, r, W - e0 - e1), (e0, 0)); out.paste(part(r, x1, e1), (W - e1, 0))
    out.save("final/hud-bossbar.png", optimize=True)
    slot = [round((left - x0) * k), round((top - y0) * k), W - round((x1 - right) * k), round((bottom - y0) * k)]
    print(f"const BOSS_BAR = {{ w: {W}, h: {h}, slot: {slot} }};")


def outside_key(img):
    """RGBA from a frame on magenta whose own colours come near it: only magenta that reaches the frame's edge, or fills a gap
    almost purely, goes"""
    M = np.median(np.concatenate([img[:8].reshape(-1, 3), img[-8:].reshape(-1, 3)]), axis=0)
    d = np.linalg.norm(img - M, axis=-1)
    lab, k = ndimage.label(d < 60)
    ids = range(1, k + 1); size, mean = ndimage.sum(d < 60, lab, ids), ndimage.mean(d, lab, ids)
    border = set(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    out = np.isin(lab, [i for i in ids if i in border or (size[i - 1] > 6 and mean[i - 1] < 46)])
    near = ndimage.binary_dilation(out, iterations=3)
    a = np.where(out, 0, np.where(near, np.clip((d - 60) / 90, 0, 1), 1))
    f = (img - (1 - a[..., None]) * M) / np.maximum(a, 0.05)[..., None]
    return np.dstack([np.clip(f, 0, 255), a * 255])


def names(H=150):
    """final/hud-name-<n>.png, the bosses' names over that bar: KZMart's titles (hud3/names/<n>.mp4, gen.sh) cut out, H px tall"""
    from pathlib import Path
    from build_pop3 import key
    from build_select import ROOT, clip_frames
    for n in range(1, 7):
        clip = ROOT / f"hud3/names/{n}.mp4"
        if not clip.exists(): continue
        if n == 3:  # purple on magenta, and the picture grows: its first moment, cut from outside in
            a = outside_key(np.median(clip_frames(clip, 1)[1:8], axis=0).astype(np.float32))
        else:
            a = key(np.median(clip_frames(clip, 6)[24::8], axis=0).astype(np.float32))
        lab, k = ndimage.label(a[..., 3] > 24); size = ndimage.sum(a[..., 3] > 24, lab, range(1, k + 1))
        a[..., 3][~np.isin(lab, 1 + np.flatnonzero(size > size.max() * 0.02))] = 0  # KZMart's star, dust
        rim = ndimage.distance_transform_edt(a[..., 3] > 24) < (2.5 if n == 3 else 4)  # what the magenta left on the gold rim
        over = np.clip(a[..., 2] - np.minimum(a[..., 0], a[..., 1]) * 0.62, 0, None) * rim
        a[..., 2] -= over
        if n == 6:  # the cobweb, thin lines the magenta shows through: white again
            thick = ndimage.binary_dilation(ndimage.binary_opening(a[..., 3] > 150, iterations=4), iterations=5)
            a[~thick, :3] = 226, 234, 238
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); im = im.crop(im.getchannel("A").point(lambda v: 255 * (v > 24)).getbbox())
        im = im.resize((round(im.width * H / im.height), H), Image.LANCZOS); im.save(f"final/hud-name-{n}.png", optimize=True); print(n, im.size)


if __name__ == "__main__":
    for name in sys.argv[1:] or PIECES:
        if name == "bossbar":
            bossbar(); continue
        if name == "names":
            names(); continue
        if name.endswith("-face"):
            face(name[:-5]); continue
        build(name)
        if name == "panel":
            panel_front(149, 158, 112)  # the ring (336,359 in the still, outer radius 109 mapped), not the name bar
            badge()
