"""The pop-up plates (item-*.png, goal-*.png) as short animated sheets: python build_pop3.py [name ...]

Each plate was set on a 1920x1080 magenta frame (pop3/start-<name>.png, its place in pop3/meta.json) and moved by a
KZMart clip (pop3/clip-<name>.mp4: flames, flags, leaves, blinks; the board itself still). The first SECS of the clip,
keyed, back on the plate's own pixels at OUT_W wide. Wherever a frame matches the plate (the board, its letters) the
sharp plate is kept, so the text stays crisp; only what moves comes from the clip.
The cell is wider and taller than the plate by the room its flags and flames need (the same on both sides, so the
plate stays centred), and fades out at its edge: nothing that moves is cut off in a straight line.
-> final/<name>-anim.png, SHOWN cells of the size it prints (game.html's spritesheet table), played once by popPlate.
"""
import functools, json, subprocess, sys, tempfile, glob
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from teal import fire_plate

D, OUT_W, FPS, SECS = "pop3", 480, 12, 3.0
FRAMES = round(FPS * SECS)
# frames kept: as long as the plate shows (popPlate / showGoal: hold + fade, game.html and platformer.js), the rest were never seen
SHOWN = {"goal-checkpoint": 18, "goal-mist": 21, "item-oneup": 19, "item-ketupat": 23, "item-fire": 31, "item-wau": 31, "goal-special": 34, "room-tree": 25, "room-coins": 23}
SHOWN_GATE, SHOWN_GOAL = 27, 34
ROOM = (48, 72)  # most px added on each side, across and down
FEATHER = 10  # px over which a cell fades at its edge
MARK = np.s_[572:628, 1132:1188]  # the clip maker's faint corner mark
OFF = {"goal-gate-kb": np.s_[115:, 472:]}  # bits of the old plate's net left beside the board: taken off every cell
FROM = {"item-fire": 1.75, "room-glow": 2, "goal-gate-kp": 2.5, "goal-gate-kr": 1.3, "goal-gate-km": 1.6, "goal-5": 2, "goal-6": 6.25, "down-6": 2, "goal-gate-kv": 1.75}  # s into the clip where the plate is whole: room-glow began as its mushroom alone, item-fire with its old words
BACK = {"goal-gate-kv": 21, "goal-6": 15}  # that many frames, there and back: after them the old gate comes back into the clip, and a glare hides goal-6's crystals
LEAFY = {"goal-gate-kr", "goal-gate-km", "goal-gate-kv"}  # ferns: cut frond by frond
WHOLE = {"goal-gate-kp", "goal-gate-kr", "goal-gate-km", "goal-5", "down-5", "goal-gate-kv", "goal-6", "down-6", "room-chime"}  # the plate itself is a frame of the clip (build_rooms.py plate)
NECK = 0.84  # the necklace over the FIRE PAW! plate's coin: a little larger than it, so none shows
CLIP_K = 1280 / 1920  # the clip comes back 1280x720 for the 1920x1080 start frame


def key(img):
    """RGBA from a frame on magenta, by distance from the magenta alone: build_hud2's key also takes out any
    (R+B)/2 over G, which made these plates' red hibiscus and purple tentacles half see-through. Edges unmixed"""
    border = np.concatenate([img[:8].reshape(-1, 3), img[-8:].reshape(-1, 3)])
    M = np.median(border, axis=0)
    a = np.clip((np.linalg.norm(img - M, axis=-1) - 60) / 80, 0, 1)
    f = (img - (1 - a[..., None]) * M) / np.maximum(a, 0.05)[..., None]
    mark = a[MARK]
    mark[mark < 0.4] = 0
    return np.dstack([np.clip(f, 0, 255), a * 255])


def unpink(a):
    """no magenta left in a cut picture's edge (RGBA, floats): an edge px with some takes the nearest colour from further in. Only
    for a picture without pink or purple of its own there"""
    rim = ndimage.distance_transform_edt(a[..., 3] > 24) < 5
    tint = rim & (np.minimum(a[..., 0], a[..., 2]) - a[..., 1] > 6)
    at = ndimage.distance_transform_edt(rim, return_distances=False, return_indices=True)
    a[tint, :3] = a[at[0][tint], at[1][tint], :3]
    return a


def dark_rim(a):
    """a cut picture's outline, dark in the clip but left red by the magenta (RGBA, floats): dark again. Gold and wood stay"""
    rim = (ndimage.distance_transform_edt(a[..., 3] > 24) < 5) & (np.minimum(a[..., 0], a[..., 2]) - a[..., 1] > -14)
    over = np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, None) * rim
    a[..., 0] = np.where(rim, np.minimum(a[..., 0] - over, a[..., 1] * 1.15 + 10), a[..., 0]); a[..., 2] -= over
    return a


def leafy(im):
    """a frame with leaves, RGBA: the sky between two fronds see-through, and no pink left on their rims"""
    M = np.median(im[:8].reshape(-1, 3), 0)
    pink = lambda c: np.minimum(c[..., 0], c[..., 2]) - c[..., 1]  # noqa: E731  nothing in these pictures is redder and bluer than green
    al = np.clip((1 - pink(im) / pink(M) - 0.08) / 0.84, 0, 1)
    f = np.clip((im - (1 - al[..., None]) * M) / np.maximum(al, 0.05)[..., None], 0, 255)
    f = dark_rim(np.dstack([f, al * 255]))[..., :3]
    spill = np.clip(pink(f), 0, None); f[..., 0] -= spill; f[..., 2] -= spill
    tint = np.clip((f[..., 2] / np.maximum(f[..., 1], 1) - 0.8) / 0.2, 0, 1)  # a backdrop's red left on the leaves' rims: as blue as it is green (wood and mud are not)
    f[..., 0] -= tint * np.clip(f[..., 0] - f[..., 1], 0, None)
    return np.dstack([f, al * 255])


def whole(a):
    """without what floats round it"""
    lab, n = ndimage.label(a[..., 3] > 60); size = np.bincount(lab.ravel(), minlength=n + 1); size[0] = 0
    a[..., 3] *= ndimage.binary_dilation(size[lab] >= size.max() * 0.05, iterations=2)
    return a


def room_key(img, name):
    """a secret room's plate, which has no pink of its own: unpink, and with ferns or water the magenta shows through all over, so
    whatever of it is left goes everywhere. The cannon's came on a pink with shades and rays: there the pinkness itself is the key"""
    a = key(img)
    if name == "room-cannon": a = np.dstack([img, 255 * np.clip((40 - np.minimum(img[..., 0], img[..., 2]) + img[..., 1]) / 28, 0, 1)])
    a = unpink(a); over = np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, None)
    a[..., 0] -= over; a[..., 2] -= over
    return a


@functools.lru_cache
def first(name, i):
    from build_select import ROOT, clip_frames
    return clip_frames(ROOT / D / f"clip-{name}.mp4", (i + 5) / 24)[i]


def eight_legs(f):
    """down-6: KZMart gave the beaten spider ten legs. The two right of its head go (they hold still, the head rocks a little: found by
    its eye and its fang); the rim under their feet is drawn on from the clean columns beside them"""
    f = f.copy(); q = lambda *p: [(720 + x / 4, 190 + y / 4) for x, y in p]  # noqa: E731  measured on a crop four times as large
    def at(x, y, w, h):  # where that bit of the clip's 48th frame is now: px it has moved
        r = 16; m = cv2.matchTemplate(f[y - r:y + h + r, x - r:x + w + r].astype(np.uint8), first("down-6", 48)[y:y + h, x:x + w], cv2.TM_CCOEFF_NORMED)
        return np.subtract(cv2.minMaxLoc(m)[3], r)
    eye, fang = at(740, 262, 32, 48), at(742, 218, 20, 36)
    head = [tuple(np.add(p, fang)) for p in q((138, 122), (150, 146), (166, 185), (172, 238))] + [tuple(np.add(p, eye)) for p in q((185, 262), (206, 305), (219, 365), (216, 420), (214, 470))]
    im = Image.new("L", (1280, 720)); ImageDraw.Draw(im).polygon(head + q((262, 500), (262, 640), (660, 640), (660, 480), (420, 60), (200, 60)), fill=255)
    on = np.asarray(im) > 0; on[319:] = False
    f[on] = np.median(f[:8].reshape(-1, 3), 0)
    for a, b, ya, yb in ((788, 821, 319, 323), (836, 882, 324, 320.5)):
        for x in range(a + 1, b):
            k = (x - a) / (b - a); y = np.arange(316, 344); d = y - (ya + (yb - ya) * k)
            col = lambda c, y0: np.stack([np.interp(y0 + d, np.arange(720), f[:, c, i]) for i in range(3)], -1)  # noqa: E731,B023
            f[316:344, x] = col(a, ya) * (1 - k) + col(b, yb) * k
    return f


FIX = {"down-6": eight_legs}


def frames(name):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(FROM.get(name, 0)), "-i", f"{D}/clip-{name}.mp4", "-t", str(SECS),
                        "-vf", f"fps={FPS}", f"{tmp}/%03d.png"], check=True)
        out = [np.asarray(Image.open(f).convert("RGB")).astype(np.float32) for f in sorted(glob.glob(f"{tmp}/*.png"))[:FRAMES]]
        out = [FIX.get(name, np.asarray)(f) for f in out]
        n = BACK.get(name)
        return ((out[:n] + out[n - 2:0:-1]) * 3)[:FRAMES] if n else out


def alone(a, img, dust):
    """a down- clip's frame without the star dust floating round the plate, and solid inside: only what lies within 3 px of
    plain magenta is see-through (a pink tongue is near enough to magenta to come out half clear, and beige). dust: it hangs on
    to the plate by a thread"""
    lab, n = ndimage.label(a[..., 3] < 25)
    size = np.bincount(lab.ravel(), minlength=n + 1); size[0] = 0
    inside = ~ndimage.binary_dilation(size[lab] > 5, iterations=3)
    a = np.where(inside[..., None], np.dstack([img, np.full(img.shape[:2], 255.0)]), a)
    lab, n = ndimage.label(a[..., 3] > 140)
    size = np.bincount(lab.ravel(), minlength=n + 1); size[0] = 0
    keep = ndimage.binary_dilation(size[lab] >= size.max() * 0.05, iterations=2)
    if dust:  # what sticks out and has no dark outline, as a horn's tip has
        out = (a[..., 3] > 24) & ~ndimage.binary_dilation(ndimage.binary_opening(a[..., 3] > 140, iterations=5))
        lab, n = ndimage.label(out, np.ones((3, 3)))
        pale = 1 - ndimage.mean(img.max(2) < 120, lab, range(n + 1)) > 0.9; pale[0] = False
        keep &= ~ndimage.binary_dilation(pale[lab] & (np.bincount(lab.ravel())[lab] > 6), iterations=2, mask=out)
    # the magenta taken out of the edge's colour, which leaves its dark outline whole (unpink would break it up), and out of
    # a gap too small to be see-through, between two fingers
    over = np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, None)
    over *= (ndimage.distance_transform_edt(a[..., 3] * keep > 24) < 6) | ndimage.binary_dilation(over > 60, iterations=3)
    return np.dstack([a[..., 0] - over, a[..., 1], a[..., 2] - over, a[..., 3] * keep]).astype(np.float32)


@functools.lru_cache
def necklace():
    from build_fx import cut
    return [Image.fromarray(c).resize((round(1280 * NECK), round(720 * NECK)), Image.LANCZOS) for c in cut("item")[::24 // FPS]]


def hang(a, i=0):
    """the power's necklace (build_fx.py) over the FIRE PAW! plate's coin, its fire burning on: i, which of the plate's frames"""
    im, n = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), necklace()
    im.alpha_composite(n[i % len(n)], (0, 416 - round(444 * NECK)), (round(646 * NECK) - 243, 0))  # medal over coin
    return np.asarray(im).astype(np.float32)


def room(keyed, x0, y0, x1, y1, c):
    """px to add left and right, above and below: how far anything in the clip gets past the plate, up to ROOM"""
    seen = ndimage.binary_opening(np.max([a[..., 3] for a in keyed], 0) > 90)
    ys, xs = np.where(seen)
    over = max(x0 - xs.min(), xs.max() - x1), max(y0 - ys.min(), ys.max() - y1)
    return [0 if o * c < 2 else min(m, int(o * c) + FEATHER) for o, m in zip(over, ROOM)]


def build(name):
    m = json.load(open(f"{D}/meta.json"))[name]
    plate = Image.open(f"final/{name}.png").convert("RGBA")
    pw, ph = OUT_W, round(m["h"] * OUT_W / m["w"])
    k = m["s"] * CLIP_K  # plate px -> clip px
    x0, y0 = m["x"] * CLIP_K, m["y"] * CLIP_K
    x1, y1 = x0 + m["w"] * k, y0 + m["h"] * k
    shot, c = frames(name), pw / (x1 - x0)  # c: clip px -> cell px
    # room-raft: its red flowers are near the pink it was filmed on, and its fireflies came out as bees: solid, and alone
    keyed = [whole(leafy(f)) if name in LEAFY else dark_rim(alone(key(f), f, False)) if name in WHOLE else alone(key(f), f, name == "down-1") if name.startswith("down-") else alone(room_key(f, name), f, False) if name == "room-raft" else room_key(f, name) if name.startswith("room-") else hang(fire_plate(room_key(f, name)), i) if name == "item-fire" else unpink(key(f)) if name.startswith("goal-gate") else key(f) for i, f in enumerate(shot)]
    rx, ry = room(keyed, x0, y0, x1, y1, c)
    w, h = pw + 2 * rx, ph + 2 * ry
    still = np.zeros((h, w, 4), np.float32)
    still[ry:ry + ph, rx:rx + pw] = np.asarray(plate.resize((pw, ph), Image.LANCZOS))
    M = 200  # empty clip px round the frame: a cell may reach past it
    box = (x0 - rx / c + M, y0 - ry / c + M, x1 + rx / c + M, y1 + ry / c + M)
    yy, xx = np.mgrid[0:h, 0:w]
    # the fade: at the cell's edge or the clip's own, whichever comes first, never over the plate itself
    L, T, R, B = max(0, rx - x0 * c), max(0, ry - y0 * c), min(w, rx + (1280 - x0) * c), min(h, ry + (720 - y0) * c)
    fx = np.clip(np.minimum(xx - L, R - 1 - xx) / FEATHER, 0, 1) if rx else 1
    fy = np.clip(np.minimum(yy - T, B - 1 - yy) / FEATHER, 0, 1) if ry else 1
    fade = np.broadcast_to(fx * fy, (h, w)).copy()
    fade[ry:ry + ph, rx:rx + pw] = 1
    cells = []
    for a in keyed[:SHOWN.get(name, SHOWN_GATE if name.startswith("goal-gate") else SHOWN_GOAL)]:
        a = np.pad(a, ((M, M), (M, M), (0, 0)))
        a = np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS, box=box)).astype(np.float32)
        # where the clip moved away from the plate: colour or coverage changed (blurred, so edges blend)
        diff = np.maximum(np.abs(a[..., :3] - still[..., :3]).max(2) * (still[..., 3] / 255), np.abs(a[..., 3] - still[..., 3]))
        mv = np.clip((ndimage.gaussian_filter(diff, 1.5) - 28) / 30, 0, 1)
        mv = ndimage.gaussian_filter(ndimage.maximum_filter(mv, 3), 1)[..., None]
        out = still * (1 - mv) + a * mv
        out[..., 3] *= fade
        if name in OFF: out[OFF[name]] = 0
        if name.startswith(("goal-gate", "room-")): out[..., 3][np.minimum(out[..., 0], out[..., 2]) - out[..., 1] > 50] = 0  # magenta between two boards
        cells.append(np.clip(out, 0, 255).astype(np.uint8))
    cols = next(n for n in range(max(1, 2048 // w), 4096 // w + 1) if h * -(-len(cells) // n) <= 4096)
    sheet = Image.new("RGBA", (w * cols, h * -(-len(cells) // cols)))
    for i, c in enumerate(cells):
        sheet.paste(Image.fromarray(c), (i % cols * w, i // cols * h))
    sheet.save(f"final/{name}-anim.png", optimize=True)
    print(f'"{name}": [{w}, {h}], {len(cells)} frames, sheet {sheet.size}')


if __name__ == "__main__":
    for n in sys.argv[1:] or [p[len(D) + 6:-4] for p in sorted(glob.glob(f"{D}/clip-*.mp4"))]:
        build(n)
