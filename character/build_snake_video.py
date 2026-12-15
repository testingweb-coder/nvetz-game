"""Add a filmed slither ("walk") to level 1's snake atlas (final/snake.png + snake-phaser.json).

build_poses.py snake draws the snake's six poses from level1-gen/nb21-snake.jpg; its walk swapped two lying poses at
4 fps and looked stiff. snake2/still.png is that sheet's idle_0 pose keyed onto magenta (the snake is green, so no
green key), padded 16:9 into snake2/canvas.png (sprite-gen video-canvas), filmed slithering in place by Nexabot
omni_flash (snake2/clip.mp4, prompt in snake2/prompt.txt) and keyed by sprite-gen video-frames into
snake2/frames/keyed. One body wave (keyed 5..42, keyed 42 matches 5) becomes walk_0..; the clip's frame 0 (the still's
pose) sets the scale, so the snake stays the size of its idle_0 (a little smaller if its longest stretch would
not fit the 192 px cell), centred and on the same feet line.

Run after build_poses.py snake (it reads and rewrites that atlas):

    python build_snake_video.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "snake2" / "frames" / "keyed"
FIN = ROOT / "final"
CELL, FEET, COLS = 192, 180, 6
WALK = list(range(5, 42, 2))  # one body wave, every 2nd keyed frame (24 fps clip)
MS = 2 * 1000 / 24


def bbox(a):
    ys, xs = np.nonzero(a[..., 3] > 16)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def load(i):
    """Keyed frame i with only the snake (largest blob) kept: the clip's corner watermark falls away."""
    a = np.asarray(Image.open(sorted(SRC.glob("*.png"))[i]).convert("RGBA")).copy()
    lab, n = ndimage.label(a[..., 3] > 40)
    if n:
        big = 1 + int(np.argmax(ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))))
        a[~ndimage.binary_dilation(lab == big, iterations=6), 3] = 0
    return a


def main():
    meta = json.loads((FIN / "snake-phaser.json").read_text(encoding="utf-8"))
    atlas = Image.open(FIN / "snake.png").convert("RGBA")
    cells = {n: atlas.crop((f["frame"]["x"], f["frame"]["y"], f["frame"]["x"] + CELL, f["frame"]["y"] + CELL))
             for n, f in meta["frames"].items() if not n.startswith("walk_")}
    ix0, _, ix1, _ = bbox(np.asarray(cells["idle_0"]))
    f0 = bbox(load(0))
    s = (ix1 - ix0) / (f0[2] - f0[0])  # the still's pose as wide as idle_0
    imgs = [load(i) for i in WALK]
    boxes = [bbox(a) for a in imgs]
    U = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    s = min(s, (CELL - 4) / (U[2] - U[0]))  # stretched out mid-wave it is longer than idle_0: the walk shrinks to fit
    for k, a in enumerate(imgs):  # one shared crop: each frame's own box resampled it a sub-pixel apart (jitter)
        p = Image.fromarray(a).crop(U)
        p = p.resize((round(p.width * s), round(p.height * s)), Image.LANCZOS)
        x, y = (CELL - p.width) // 2, FEET - p.height  # the wave centred in the cell
        assert 0 <= x and x + p.width <= CELL and y >= 0, f"walk_{k} does not fit its cell ({p.size}, x {x}, y {y})"
        cell = Image.new("RGBA", (CELL, CELL)); cell.alpha_composite(p, (x, y))
        cells[f"walk_{k}"] = cell

    rows = -(-len(cells) // COLS)
    out = Image.new("RGBA", (CELL * COLS, CELL * rows))
    frames = {}
    for i, (name, c) in enumerate(cells.items()):
        x, y = i % COLS * CELL, i // COLS * CELL
        out.alpha_composite(c, (x, y))
        frames[name] = {"frame": {"x": x, "y": y, "w": CELL, "h": CELL}, "rotated": False, "trimmed": False,
                        "spriteSourceSize": {"x": 0, "y": 0, "w": CELL, "h": CELL}, "sourceSize": {"w": CELL, "h": CELL}}
    meta["frames"] = frames
    meta["meta"]["size"] = {"w": out.width, "h": out.height}
    meta["meta"]["animations"]["walk"] = {"frames": [[f"walk_{k}", round(MS)] for k in range(len(WALK))], "loop": True}
    out.save(FIN / "snake.png", optimize=True)
    (FIN / "snake-phaser.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"wrote snake.png {out.size}, walk {len(WALK)} frames")


if __name__ == "__main__":
    main()
