"""The drawn effects (game.html fx): final/fx-dust.png, a landing's puff, final/fx-paw.png, Mochi's hit landing, and
final/fx-hurt.png, a blow to Mochi.
One round of each is cut from its KZMart clip on magenta (mon/l4/fx/run.sh repeats it), keyed and laid out as a sheet.

    python build_fx.py [name]    prints the cell sizes for game.html's spritesheet table
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
COLS = 6
# which of the clip's frames (24 a second), cell width, where the effect starts in the clip (its middle, px)
FX = {"dust": (range(24, 46), 300, 640), "paw": ([52, 53, 54, 55, 56, 58, 60, 61, 62, 63, 64, 65, 67, 69], 440, 612),
      "hurt": (range(28, 42), 440, 624)}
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


def build(name):
    pick, w, cx = FX[name]
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / f"mon/l4/fx/{name}.mp4"), "-frames:v", str(max(pick) + 1), f"{d}/%03d.png"], check=True)
        cells = [key(np.asarray(Image.open(f"{d}/{i + 1:03d}.png").convert("RGB")).astype(np.float32)) for i in pick]
    for c in cells:  # specks off by themselves
        lab, _ = ndimage.label(c[..., 3] > 30)
        c[..., 3][np.bincount(lab.ravel())[lab] < 150] = 0
    n = len(cells)
    ys, xs = np.nonzero(np.max([c[..., 3] for c in cells], axis=0) > 60)
    r = max(cx - xs.min(), xs.max() - cx) + 3  # the cell is even about the start, so it can be flipped
    box = (cx - r, ys.min() - 3, cx + r, ys.max() + 3)
    h = round((box[3] - box[1]) * w / (2 * r))
    sheet = Image.new("RGBA", (w * COLS, h * -(-n // COLS)))
    for i, c in enumerate(cells):
        sheet.paste(Image.fromarray(c).crop(box).resize((w, h), Image.LANCZOS), (i % COLS * w, i // COLS * h))
    sheet.save(ROOT / f"final/fx-{name}.png", optimize=True)
    print(name, w, h, "sheet", sheet.size)


if __name__ == "__main__":
    for k in sys.argv[1:] or FX:
        build(k)
