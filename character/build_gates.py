"""The gates after the boss (platformer.js openGate) as sheets of their door opening, cut from their KZMartMY clips
(gate-gen/door<n>.mp4: gen.sh, prompts.py; its first picture door<n>.png is a still of gate<n>.mp4, off layout.py): the first cell shut, the last one open. SPAN: the seconds the door moves.
-> final/<art>-gate.png, gate-gen/open<n>.png (the open gate alone, for the plate: words.py). Prints the cell sizes for game.html.

    python build_gates.py [1 ...]    from character/
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

from build_pop3 import key, unpink
from build_select import FIN, ROOT, clip_frames

CELLS, COLS, CELL_H = 12, 4, 540  # px high: the game draws a gate ~230 high in its 520 px view, up to 2.5x
ART = {1: "kp", 2: "ko", 3: "kb", 4: "kr", 5: "km", 6: "kv"}
SPAN = {1: (0.4, 1.8, 6), 2: (1.3, 1.8, 6.2), 3: (0.4, 2.7, 5.6), 4: (0.4, 1.6, 6.4), 5: (0.4, 1.9, 6.6), 6: (0.1, 1.0, 5.6)}  # level: (s its shut picture is good from, s the door starts, s it is open)

# where a door moves in the clip (x0, y0, x1, y1): the rest is the same in every cell, off the open gate (a spark on gate 1's top, the
# first picture's leaves on gate 2's trees)
MOVES = {1: (0, 230, 1280, 720), 2: (430, 215, 850, 720), 5: (430, 206, 850, 720), 6: (470, 190, 815, 720)}


def cut(rgb):
    """keyed RGBA, its largest piece only (loose dots over the background go)"""
    a = key(rgb.astype(np.float32))
    a[..., 3][a[..., 3] < 24] = 0
    lab, n = ndimage.label(ndimage.binary_dilation(a[..., 3] > 60, iterations=3))
    size = np.bincount(lab.ravel(), minlength=n + 1); size[0] = 0
    a[..., 3] *= lab == size.argmax()
    return unpink(a).astype(np.uint8)


def build(n):
    shut, start, done = SPAN[n]
    f = clip_frames(ROOT / "gate-gen" / f"door{n}.mp4", done + 1)
    mid = lambda a, b: np.median(f[round(a * 24):round(b * 24)], axis=0)
    shots = [mid(shut, min(start, shut + 0.8))] + [f[round((start + (done - start) * i / (CELLS - 1)) * 24)] for i in range(1, CELLS - 1)] + [mid(done, done + 0.4)]
    if n in MOVES:
        x0, y0, x1, y1 = MOVES[n]
        for i, s in enumerate(shots):
            shots[i] = shots[-1].copy(); shots[i][y0:y1, x0:x1] = s[y0:y1, x0:x1]
    if n == 4:  # its light stops short of the floor
        shots = shots[:1] + [np.concatenate([s[:668], np.where((np.arange(1280) >= 484)[:, None] & (np.arange(1280) < 800)[:, None], s[667], s[668:])]) for s in shots[1:]]
    if n == 5:  # its light stops short of the lintel and the floor
        for s in shots[1:]:
            for y0, y1, y in ((206, 250, 252), (658, 686, 656)):
                g = s[y0:y1, 488:796]; pink = np.minimum(g[..., 0], g[..., 2]) - g[..., 1].astype(float) > 25
                g[pink] = np.broadcast_to(shots[-1][y, 488:796], g.shape)[pink]
            s[686:, 480:804] = s[20, 20]
    if n == 6:  # its doorway stops short of the floor: down to it, dark until the light is all the way down
        dark, light = np.median(shots[0][570:592, 545:555], (0, 1)) * 0.7, np.median(shots[-1][560:600, 520:760], (0, 1))
        for s in shots:
            g = s[604:657, 486:796].astype(float); pink = np.minimum(g[..., 0], g[..., 2]) - g[..., 1] > 12; pink &= g[..., 0] > 60; pink[18:, 16:294] |= (g[18:, 16:294, 0] > 170) & (np.minimum(g[..., 0], g[..., 2]) - g[..., 1] > -62)[18:, 16:294]
            s[604:657, 486:796][pink] = light if s[596, 545:555].mean(0)[0] > 170 else dark
    cells = [cut(s) for s in shots]
    if n in (5, 6):  # the backdrop's pink between its leaves and roots
        for c in cells:
            v = c[..., :3].astype(int); over = np.clip(np.minimum(v[..., 0], v[..., 2]) - v[..., 1], 0, None)
            c[..., 0] -= over.astype(np.uint8); c[..., 2] -= over.astype(np.uint8)
    ys, xs = np.nonzero(np.max([c[..., 3] for c in cells], 0) > 60)
    box = (xs.min() - 2, ys.min() - 2, xs.max() + 3, np.nonzero(cells[0][..., 3] > 60)[0].max() + 1)  # the bottom: the shut door's, the open one's light glows on under it
    w = round((box[2] - box[0]) * CELL_H / (box[3] - box[1]))
    small = [Image.fromarray(c).crop(box).resize((w, CELL_H), Image.LANCZOS) for c in cells]
    sheet = Image.new("RGBA", (w * COLS, CELL_H * -(-CELLS // COLS)))
    for i, c in enumerate(small): sheet.paste(c, (i % COLS * w, i // COLS * CELL_H))
    sheet.save(FIN / f"{ART[n]}-gate.png", optimize=True)
    Image.fromarray(cells[-1]).crop(box).save(ROOT / "gate-gen" / f"open{n}.png")
    print(f'"{ART[n]}Gate": ["{ART[n]}-gate.png", {w}, {CELL_H}]')


if __name__ == "__main__":
    for n in [int(v) for v in sys.argv[1:]] or SPAN: build(n)
