"""Preview GIFs (one per state) from final/hero-teal.png. Run after build_final.py.

Matches final/phaser-test.html: ground shadow under the feet, and jump rises in code
(the jump row is drawn in place), then lands back on idle.
"""
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
FIN, OUT = ROOT / "final", ROOT / "gif"
BG = (246, 248, 251)  # same as the Phaser test canvas; GIF 1-bit alpha would make jagged edges
TOP = 64              # head room above the cell so the jump arc is not clipped
FEET = 232            # feet line in the cell (Phaser origin 232/256)
JUMP_H = 70           # same rise as the Phaser test

sheet = Image.open(FIN / "hero-teal.png").convert("RGBA")
man = json.loads((FIN / "hero-teal.manifest.json").read_text(encoding="utf-8"))
rows = man["frame_layout"]["rows"]


def cell(c):
    return sheet.crop((c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"]))


def frame(sprite, lift=0):
    w, h = sprite.size
    img = Image.new("RGBA", (w, h + TOP), BG + (255,))
    k = 1 - 0.4 * lift / JUMP_H  # shadow shrinks and fades in the air, like the Phaser tween
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    cx, cy, rx, ry = w / 2, TOP + FEET + 2, 95 * k, 11 * k
    ImageDraw.Draw(shadow).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(0, 0, 0, round(31 * k)))
    img.alpha_composite(shadow)
    img.alpha_composite(sprite, (0, TOP - round(lift)))
    return img.convert("RGB")


OUT.mkdir(exist_ok=True)
for state, cells in rows.items():
    fps = man["animation"]["rows"][state]["fps"]
    n = len(cells)
    lifts = [JUMP_H * math.sin(math.pi * i / n) for i in range(n)] if state == "jump" else [0] * n
    frames = [frame(cell(c), l) for c, l in zip(cells, lifts)]
    durations = [round(1000 / fps)] * n
    if state == "faint":
        durations[-1] = 1200  # stays down (game.html keeps the last frame until a key)
    elif not man["animation"]["rows"][state]["loop"]:
        frames.append(frame(cell(rows["idle"][0])))  # land / settle on idle before the GIF repeats
        durations.append(400)
    frames[0].save(OUT / f"{state}.gif", save_all=True, append_images=frames[1:],
                   duration=durations, loop=0, disposal=2)
    print(state, len(frames), "frames", fps, "fps")
