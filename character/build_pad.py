"""Build final/pad.png: the phone control buttons, cut from a generated sheet (gen-pad.jpg, made with nexabot
gpt_image_2_5_flare: 8 round teal-and-gold buttons in a 4x2 grid on white). Each button is found in its grid cell, cropped
square round it and given a round alpha mask, then the six used are laid side by side, CELL px each, in this order:
left, right, run, jump, claw, gear (game.html loads pad.png as a spritesheet and picks frames by that order).
The seventh, fire, is a still off its KZMartMY clip (pad-gen/fire.mp4), which began as the claw button at FIRE_BOX.
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from teal import disc, teal

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "pad-gen" / "gen-pad.jpg"
OUT = ROOT / "final" / "pad.png"
CELL = 192
COLS, ROWS = 4, 2
FIRE_BOX, FIRE_FRAME = (384, 104, 896, 616), 120  # 4 px in from its rim: no magenta
PICK = [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (1, 1)]  # (row, col) of left, right, run, jump, claw, gear


def main():
    sheet = Image.open(SRC).convert("RGB")
    a = np.asarray(sheet).astype(int)
    h, w = a.shape[:2]
    ink = a.min(axis=2) < 200  # anything not near-white is button
    strip = Image.new("RGBA", (CELL * (len(PICK) + 1), CELL))
    k = 4  # mask drawn 4x and shrunk: smooth edge
    mask = Image.new("L", (CELL * k, CELL * k), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, CELL * k - 1, CELL * k - 1), fill=255)
    mask = mask.resize((CELL, CELL), Image.LANCZOS)
    def runs(counts):  # (start, end) of each stretch of lines holding 10+ button pixels, gaps between buttons split them
        on = np.concatenate([[0], (counts >= 10).astype(int), [0]])
        edges = np.nonzero(np.diff(on))[0]
        return [(s, e - 1) for s, e in zip(edges[::2], edges[1::2]) if e - s > 50]  # drop specks

    for i, (r, c) in enumerate(PICK):
        # buttons are found by the gaps between them, not by fixed grid cells: a rim may cross a cell's edge
        y0, y1 = r * h // ROWS, (r + 1) * h // ROWS
        cols = runs(ink[y0:y1].sum(axis=0))
        assert len(cols) == COLS, f"row {r}: found {len(cols)} buttons, not {COLS}"
        xa, xb = cols[c]
        ya, yb = max(runs(ink[:, xa:xb + 1].sum(axis=1)), key=lambda s: min(s[1], y1) - max(s[0], y0))  # the one in this row
        cx, cy, rad = (xa + xb) / 2, (ya + yb) / 2, max(xb - xa, yb - ya) / 2
        assert 100 < rad < min(w // COLS, h // ROWS) / 2, f"button {i}: odd size {rad}"
        btn = sheet.crop((round(cx - rad), round(cy - rad), round(cx + rad), round(cy + rad))).resize((CELL, CELL), Image.LANCZOS)
        btn = btn.convert("RGBA")
        btn.putalpha(mask)
        strip.paste(btn, (i * CELL, 0))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / "pad-gen" / "fire.mp4"), "-vf", f"select=eq(n\\,{FIRE_FRAME})", "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    btn = Image.frombytes("RGB", (1280, 720), raw).crop(FIRE_BOX).resize((CELL, CELL), Image.LANCZOS)
    glass = np.asarray(btn)
    btn = Image.fromarray(np.where(disc(glass.shape, CELL / 2, CELL / 2, 73)[..., None], teal(glass), glass)).convert("RGBA")
    btn.putalpha(mask)
    strip.paste(btn, (len(PICK) * CELL, 0))
    strip.save(OUT, optimize=True)
    print(f"wrote {OUT} {strip.size}")


if __name__ == "__main__":
    main()
