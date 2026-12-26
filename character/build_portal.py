"""The Special World portal's loop (platformer.js makePortal): gate-gen/portal.mp4 (KZMartMY, gate-gen/gen.sh; only the
whirlpool in the ring and the studs' light move) cut into LOOP seconds at FPS, its end faded into its start so it runs round with no jump, keyed off
the magenta and laid out as one sheet, final/portal-sheet.png (COLS frames a row). Prints the cell size for the game.

    python build_portal.py
"""
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from build_select import key_magenta

ROOT = Path(__file__).resolve().parent
CLIP, OUT = ROOT / "gate-gen" / "portal.mp4", ROOT / "final" / "portal-sheet.png"
START, LOOP, FPS = 5.375, 5 / 3, 12   # s into the clip, s of loop (a quarter turn of the four arms, so it runs round), frames a second
FADE = 6                          # frames of the end crossfaded into the start
CELL_H = 340                      # px: the game draws it 190 high in its 440 px view
COLS = 5


def frames():
    """every frame from START for LOOP s plus the fade, as RGB arrays on the clip's magenta"""
    with tempfile.TemporaryDirectory() as d:
        n = round(LOOP * FPS) + FADE
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(START), "-i", str(CLIP), "-vf", f"fps={FPS}", "-frames:v", str(n),
                        str(Path(d) / "%03d.png")], check=True)
        return [np.asarray(Image.open(p).convert("RGB")).astype(np.float32) for p in sorted(Path(d).glob("*.png"))]


def key(rgb):
    """keyed RGBA: the magenta out, its cast on the soft light pulled back (red and blue down to green), and only
    the gateway's blob kept (loose sparkles over the background go)"""
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as t:
        Image.fromarray(rgb.astype(np.uint8)).save(t.name)
    a = key_magenta(t.name).astype(int)
    Path(t.name).unlink()
    over = np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, None)
    a[..., 0] -= over; a[..., 2] -= over
    m = a[..., 3] > 40
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=4))
    if n > 1:
        a[lab != 1 + int(np.argmax(ndimage.sum(m, lab, range(1, n + 1)))), 3] = 0
    return a.astype(np.uint8)


def run():
    f = frames()
    n = len(f) - FADE
    assert n == round(LOOP * FPS), len(f)
    # the loop's first FADE frames are the clip's last FADE ones fading into them: frame n-1 then runs on into frame 0
    loop = [f[n + i] * (1 - (i + 1) / (FADE + 1)) + f[i] * ((i + 1) / (FADE + 1)) if i < FADE else f[i] for i in range(n)]
    keyed = [key(x) for x in loop]
    ys, xs = np.nonzero(np.max([k[..., 3] for k in keyed], axis=0) > 16)
    box = (xs.min() - 2, ys.min() - 2, xs.max() + 3, ys.max() + 3)
    cells = [Image.fromarray(k).crop(box) for k in keyed]
    w = round(cells[0].width * CELL_H / cells[0].height)
    cells = [c.resize((w, CELL_H), Image.LANCZOS) for c in cells]
    rows = -(-n // COLS)
    sheet = Image.new("RGBA", (w * COLS, CELL_H * rows))
    for i, c in enumerate(cells):
        sheet.paste(c, (i % COLS * w, i // COLS * CELL_H))
    sheet.save(OUT, optimize=True)
    print(f"{OUT.name}: {n} frames of {w}x{CELL_H} at {FPS} fps, {COLS} a row")


if __name__ == "__main__":
    run()
