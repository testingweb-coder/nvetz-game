"""The drawn effects (game.html fx): final/fx-dust.png, a landing's puff, final/fx-paw.png, Mochi's hit landing, and
final/fx-hurt.png, a blow to Mochi, fx-slash.png, the claw marks of her own, and fx-kick.png, the shock wave of her kicks and her third blow, and fx-whirl.png, the ribbon of wind she spins up into it; fx-fire.png, her fireball (a loop), fx-burst.png,
where it hits, fx-hand.png, the fire round her hands with the necklace's power (a loop), fx-item.png, the fire power's necklace waiting to be taken (a loop; one of it is final/pu-fire.png, the HUD's), and fx-gust.png, the wind under her kite.
One round of each is cut from its KZMart clip on magenta (mon/l4/fx/run.sh or move-gen/gen.sh repeats it), keyed and laid out as a sheet.

    python build_fx.py [name]    prints the cell sizes for game.html's spritesheet table
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from build_kampung import glow
from teal import teal

ROOT = Path(__file__).resolve().parent
# which of the clip's frames (24 a second), cell width, where the effect starts in the clip (its middle, px; with a y: the
# cell is even about that too), the clip's folder
FX = {"dust": (range(24, 46), 300, 640), "paw": ([52, 53, 54, 55, 56, 58, 60, 61, 62, 63, 64, 65, 67, 69], 440, 612),
      "hurt": (range(28, 42), 440, 624),
      "slash": (range(5, 19), 200, (640, 376), "move-gen"), "fire": ([50 + round(i * 26 / 24) for i in range(24)], 440, (842, 362), "move-gen"),
      "burst": (range(5, 23), 300, (640, 368), "move-gen"),
      "item": (range(66, 106), 130, (646, 315), "move-gen"),
      "hand": (range(20, 50), 72, (644, 446), "move-gen"),
      "kick": (range(2, 18), 300, (628, 360), "move-gen"),
      "whirl": (range(2, 20), 300, (634, 358), "move-gen"),
      "gust": (range(3, 23), 220, (640, 392), "move-gen")}
COIN, FIST = 152, 62  # px in the clip: the old coin the fire of "item.mp4" burned round, and what it is drawn in to
CLIPS = {"fire": "fireball2", "hand": "item", "item": "kalung"}
MARK = np.s_[560:640, 1120:1200]  # the clip maker's sparkle, bottom right of 1280 x 720


def key(img):
    """RGBA off the clip's own magenta, by distance from it, the edges unmixed"""
    M = np.median(np.concatenate([img[:8].reshape(-1, 3), img[-8:].reshape(-1, 3)]), axis=0)
    a = np.clip((np.linalg.norm(img - M, axis=-1) - 60) / 80, 0, 1)
    f = (img - (1 - a[..., None]) * M) / np.maximum(a, 0.05)[..., None]
    a[MARK] = np.where(a[MARK] < 0.6, 0, a[MARK])
    over = np.clip(np.minimum(f[..., 0], f[..., 2]) - f[..., 1], 0, None)  # a pink cast left on the cream and white
    f[..., 0] -= over; f[..., 2] -= over
    return np.dstack([np.clip(f, 0, 255), a * 255]).astype(np.uint8)


def cut(name):
    """the effect's frames as they are in its clip (1280 x 720, RGBA), keyed"""
    pick, _, at, *where = FX[name]
    cx, cy = at if isinstance(at, tuple) else (at, None)
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / (where[0] if where else "mon/l4/fx") / f"{CLIPS.get(name, name)}.mp4"), "-frames:v", str(max(pick) + 1), f"{d}/%03d.png"], check=True)
        raw = [np.asarray(Image.open(f"{d}/{i + 1:03d}.png").convert("RGB")).astype(np.float32) for i in pick]
    cells = [key(f) for f in raw]
    if name == "burst":
        cells = [teal(c) for c in cells]
    if name in ("fire", "item", "hand"):  # teal in its clip already: only the magenta's purple off its outline
        for c in cells:
            c[..., 0] = np.where(c[..., 2] > c[..., 0], np.minimum(c[..., 0], c[..., 1]), c[..., 0]); c[..., 2] = np.minimum(c[..., 2], c[..., 1])
    if name in ("item", "hand"):  # the backdrop in the flames' shade, between two of them, is darker than the rest: by its hue it goes as well
        for f, c in zip(raw, cells):
            pink = (np.minimum(f[..., 0], f[..., 2]) - f[..., 1]) / np.maximum(f.max(-1), 1)
            c[..., 3] = np.minimum(c[..., 3], 255 * np.clip((0.5 - pink) / 0.35, 0, 1))
    if name == "hand":  # the fire round Mochi's hands: the coin out and the fire drawn in to a fist's size, the glove goes over its heart (build_power.py)
        dy, dx = np.ogrid[-cy:720 - cy, -cx:1280 - cx]
        d = np.hypot(dx, dy); from_ = d + (COIN - FIST) * np.exp(-np.maximum(d - FIST, 0) / 150)  # how far out each pixel's fire burned
        k = from_ / np.maximum(d, 1); at = [cy + dy * k, cx + dx * k]
        heart = np.clip((FIST + 8 - d) / 16, 0, 1)[..., None]
        for i, c in enumerate(cells):
            m = c.astype(float); m[..., :3] *= m[..., 3:] / 255
            m = np.dstack([ndimage.map_coordinates(m[..., n], at, order=1) for n in range(4)])
            m[..., :3] *= 255 / np.maximum(m[..., 3:], 1)
            cells[i] = np.clip(m * (1 - heart) + np.array([70, 222, 212, 255]) * heart, 0, 255).astype(np.uint8)
    if name == "item":  # the logo's own V on the medal's empty face (move-gen/ref_kalung.py)
        v = Image.open(ROOT / "move-gen/v-mark.png"); v = v.resize((round(v.width * 172 / v.height), 172), Image.LANCZOS)
        for i, c in enumerate(cells):
            cells[i] = Image.fromarray(c); cells[i].alpha_composite(v, (643 - v.width // 2, 443 - v.height // 2)); cells[i] = np.array(cells[i])
    for c in cells:  # specks off by themselves
        lab, _ = ndimage.label(c[..., 3] > 30)
        c[..., 3][np.bincount(lab.ravel())[lab] < 150] = 0
    return cells


def build(name):
    _, w, cx, *_ = FX[name]
    COLS = 5 if name == "item" else 6  # no cell left empty: a loop would blink
    cx, cy = cx if isinstance(cx, tuple) else (cx, None)
    cells = cut(name); n = len(cells)
    ys, xs = np.nonzero(np.max([c[..., 3] for c in cells], axis=0) > 60)
    r = max(cx - xs.min(), xs.max() - cx) + 3  # the cell is even about the start, so it can be flipped
    v = cy and max(cy - ys.min(), ys.max() - cy) + 3
    if name == "item":  # room for its light
        r += 40; v += 40
    box = (cx - r, cy - v if cy else ys.min() - 3, cx + r, cy + v if cy else ys.max() + 3)
    h = round((box[3] - box[1]) * w / (2 * r))
    sheet = Image.new("RGBA", (w * COLS, h * -(-n // COLS)))
    for i, c in enumerate(cells):
        cell = Image.fromarray(c).crop(box).resize((w, h), Image.LANCZOS)
        if name == "item":  # the soft light of a pick-up (build_powerups.py), within the cell
            cell = glow(cell.crop((11, 11, w - 11, h - 11)), 11, colour=(90, 240, 225), radius=9, strength=1.2)
            if not i:
                still = cell.crop((0, h // 2 - 86, w, h // 2 + 86))
        sheet.paste(cell, (i % COLS * w, i // COLS * h))
    if name == "item":
        still.save(ROOT / "final/pu-fire.png", optimize=True)
    sheet.save(ROOT / f"final/fx-{name}.png", optimize=True)
    print(name, w, h, "sheet", sheet.size)


if __name__ == "__main__":
    for k in sys.argv[1:] or FX:
        build(k)
