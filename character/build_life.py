"""The small animals in the scenery (platformer.js LIFE), one sheet per level's art: final/kp-life.png (level 1's
butterfly) and ko-life.png (level 2's bird), one round of their wing beat; kb-life.png (level 3's fish), one jump.
Cut from their KZMart clips on magenta (mon/life/run.sh), keyed as the effects are. No blank cells: the game plays them all.

    python build_life.py    prints the cell sizes for game.html's spritesheet table
"""
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from build_fx import key

ROOT = Path(__file__).resolve().parent
# sheet: clip, s into it, cell width; frames (24 a second), or the shortest and longest beat to look for; keep every nth
LIFE = {"kp-life": ("butterfly", 1, 72, (5, 30), 2), "ko-life": ("bird", 1, 104, (5, 30), 2), "kb-life": ("fish", 0.04, 200, 32, 1)}


def frames(clip, t, n):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(ROOT / f"mon/life/{clip}.mp4"), "-frames:v", str(n), f"{d}/%03d.png"], check=True)
        return [key(np.asarray(Image.open(p).convert("RGB")).astype(np.float32)) for p in sorted(Path(d).glob("*.png"))]


def beat(cells, lo, hi):
    """The run whose end meets its start best in pose and in motion"""
    s = [np.asarray(Image.fromarray(c).resize((160, 90)))[..., 3].astype(int) for c in cells]
    diff = lambda a, b: np.abs(s[a] - s[b]).mean()
    best = min((diff(i, i + n) + diff(i + 1, i + n + 1), i, n) for n in range(lo, hi + 1) for i in range(len(s) - n - 1))
    print("  beat", best)
    return cells[best[1]:best[1] + best[2]]


def build(name):
    clip, t, w, n, every = LIFE[name]
    cells = frames(clip, t, 60 if isinstance(n, tuple) else n)
    if isinstance(n, tuple):
        cells = beat(cells, *n)
    cells = cells[::every]
    a = np.max([c[..., 3] for c in cells], axis=0) > 60
    ys, xs = np.nonzero(a)
    box = (xs.min() - 3, ys.min() - 3, xs.max() + 4, ys.max() + 4)
    h = round((box[3] - box[1]) * w / (box[2] - box[0]))
    cols = 8 if len(cells) % 8 == 0 else len(cells)
    sheet = Image.new("RGBA", (w * cols, h * (len(cells) // cols)))
    for i, c in enumerate(cells):
        sheet.paste(Image.fromarray(c).crop(box).resize((w, h), Image.LANCZOS), (i % cols * w, i // cols * h))
    assert sheet.width <= 4096, sheet.size
    sheet.save(ROOT / f"final/{name}.png", optimize=True)
    print(name, w, h, len(cells), "frames, sheet", sheet.size)


if __name__ == "__main__":
    import sys
    for k in sys.argv[1:] or LIFE:
        build(k)
