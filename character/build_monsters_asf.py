"""Build level 1's monster and boss atlases (final/snake, bee, squirrel, buffalo .png + -phaser.json) from filmed, keyed clips in mon/.

Each monster's still (mon/<name>-master.png) is its old idle_0 redrawn by Nano Banana 2.1 in Mochi's HD style
(refs: the old pose and asf/master3q). Each action is one Nexabot clip filmed from that still by asf/film.sh and
keyed with Agent Sprite Forge's soft matte (video2dsprite.py process) into mon/<name>-<action>/keyed. Frames are
picked by eye (mon/sheet-*.png). The monsters' cells stay the old 192 px ones with the feet on y 180 (the bee's middle on
0.6 of the cell), and each monster is scaled so its still is as wide as its old idle_0: platformer.js's scales and
bodies stay. Every frame of an action shares one crop, so nothing jitters.

    python build_monsters_asf.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
MON, FIN = ROOT / "mon", ROOT / "final"
CELL, CH, FEET, COLS = 192, 192, 180, 8  # cell width, height, feet line; build() switches them to SIZE[name]
# level 1's boss: game.html LEVELS[1].boss cell and feet. Wider than its old 320 px square: the lunge and the fallen
# pose are longer than the standing buffalo, and in a square cell those frames had to shrink
SIZE = {"buffalo": (440, 320, 304)}

# per monster: {action: (clip frame numbers, ms each, loop)}; the poses platformer.js sets by name come from
# POSE: {frame name: (action, clip frame)}
LOOP = 0  # marks a loop: its frames are cut from the clip where two frames match best (loop_cut)
PLAN = {
    "snake": {"walk": (LOOP, 1000 / 24, True), "hurt": ([12, 32, 36, 40, 48], 70, False),
              "faint": ([4, 12, 20, 28, 36, 44, 52, 56, 60, 64], 80, False)},
    "bee": {"fly": (LOOP, 1000 / 24, True), "hurt": ([68, 72, 76, 80, 88], 70, False),
            "faint": ([4, 8, 16, 24, 32, 36, 40, 44, 48, 56], 80, False)},
    "squirrel": {"idle": (LOOP, 1000 / 12, True), "hurt": ([24, 28, 32, 36, 44], 70, False),
                 "faint": ([4, 16, 24, 40, 56, 60, 64, 68, 72, 76, 80, 88], 80, False)},
    # the boss: idle is the calm second half of its clip (the first half paws up a dust puff)
    "buffalo": {"idle": (list(range(76, 118, 2)), 1000 / 12, True), "walk": (LOOP, 1000 / 12, True),
                "roar": ([12, 20, 24, 28, 32, 40, 48, 56, 64, 72, 76, 80, 88, 96, 104, 112, 116], 80, False),
                # a headbutt (mon/buffalo-attack: the first take, buffalo-attack-spear, stretched the horns into lances)
                "attack": ([6, 12, 18, 24, 30, 33, 36, 39, 45, 54, 66, 78, 87, 96], 70, False),
                "hurt": ([8, 20, 24, 28, 32, 40, 48, 56, 64], 70, False),
                "faint": ([4, 12, 20, 28, 36, 40, 44, 48, 52, 56, 60, 64, 72, 80], 90, False)},
}
# (shortest, longest cycle in clip frames, every nth frame) per loop
CYCLE = {"snake": (24, 60, 1), "bee": (8, 30, 1), "squirrel": (36, 100, 2), "buffalo": (40, 70, 2)}  # the boss walks one stride (the clip has two)
POSE = {
    "snake": {"idle_0": ("walk", 0), "crouch_0": ("walk", 0), "leap_0": ("walk", 0), "land_0": ("walk", 0)},
    "bee": {"idle_0": ("fly", 0), "crouch_0": ("fly", 0), "leap_0": ("fly", 0), "land_0": ("fly", 0)},
    "squirrel": {"idle_0": ("idle", 0), "crouch_0": ("hop", 32), "leap_0": ("hop", 36), "land_0": ("hop", 80)},
    "buffalo": {},
}
MID = {"bee": 0.6}  # flyers: the body's middle on this fraction of the cell, not the feet on FEET


def bbox(a):
    ys, xs = np.nonzero(a[..., 3] > 16)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def load(name, action, i):
    """Keyed frame i with only the creature (largest blob, and what touches it) kept: the watermark falls away."""
    a = np.asarray(Image.open(MON / f"{name}-{action}" / "keyed" / "frames-clean" / f"clean_{i:04d}.png").convert("RGBA")).copy()
    lab, n = ndimage.label(a[..., 3] > 40)
    if n:
        big = 1 + int(np.argmax(ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))))
        a[~ndimage.binary_dilation(lab == big, iterations=8), 3] = 0
    return a


def loop_cut(name, action):
    """Clip frame numbers of the cycle whose two ends look most alike (it starts in the clip's first half)."""
    least, most, step = CYCLE[name]
    n = len(list((MON / f"{name}-{action}" / "keyed" / "frames-clean").glob("clean_*.png")))
    small = {i: np.asarray(Image.fromarray(load(name, action, i)).resize((96, 96), Image.BILINEAR)).astype(float)
             for i in range(0, n, step)}
    a, b = min(((a, b) for a in range(0, n // 2, step) for b in range(a + least, min(n, a + most + 1), step)),
               key=lambda p: np.abs(small[p[1]] - small[p[0]]).mean())
    print(f"  {name} {action}: loop {a}..{b}")
    return list(range(a, b, step))


def old_width(name):
    meta = json.loads((MON / "old" / f"{name}-phaser.json").read_text(encoding="utf-8"))
    f = meta["frames"]["idle_0"]["frame"]
    a = np.asarray(Image.open(MON / "old" / f"{name}.png").convert("RGBA").crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"])))
    x0, _, x1, _ = bbox(a)
    return x1 - x0, meta


def cells_for(name, imgs, s, cx, ground):
    """Frames into cells at scale s, the still's centre cx on the cell's centre, its ground on FEET (or MID)."""
    out = []
    for a in imgs:
        x0, y0, x1, y1 = bbox(a)
        p = Image.fromarray(a).crop((x0, y0, x1, y1))
        k = min(s, (CELL - 2) / p.width, (CH - 2) / p.height)  # shortcut: a pose too big for the cell shrinks alone
        p = p.resize((max(1, round(p.width * k)), max(1, round(p.height * k))), Image.LANCZOS)
        x = round(CELL / 2 + (x0 - cx) * k)
        y = round(CH * MID[name] - (ground - y0) * k) if name in MID else round(FEET - (ground - y1) * k) - p.height
        x, y = min(max(x, 0), CELL - p.width), min(max(y, 0), CH - p.height)
        c = Image.new("RGBA", (CELL, CH)); c.alpha_composite(p, (x, y)); out.append(c)
    return out


def build(name):
    global CELL, CH, FEET
    CELL, CH, FEET = SIZE.get(name, (192, 192, 180))
    want, meta = old_width(name)
    first = next(iter(PLAN[name]))
    f0 = bbox(load(name, first, 0))
    s = want / (f0[2] - f0[0])
    cx = (f0[0] + f0[2]) / 2
    ground = (f0[1] + f0[3]) / 2 if name in MID else f0[3]  # flyers: the still's middle
    cells, anims = {}, {}
    for pose, (action, i) in POSE[name].items():
        cells[pose] = cells_for(name, [load(name, action, i)], s, cx, ground)[0]
    for action, (idx, ms, loop) in PLAN[name].items():
        idx = loop_cut(name, action) if idx == LOOP else idx
        for k, c in enumerate(cells_for(name, [load(name, action, i) for i in idx], s, cx, ground)):
            cells[f"{action}_{k}"] = c
        anims[action] = {"frames": [[f"{action}_{k}", round(ms)] for k in range(len(idx))], "loop": loop}
    if "attack" in anims:  # the horns furthest forward in the clip (game.html LEVELS[1].boss.strike names it)
        idx = PLAN[name]["attack"][0]
        anims["attack"]["strike"] = f"attack_{int(np.argmax([bbox(load(name, 'attack', i))[2] for i in idx]))}"
    if "idle" not in anims:  # the snake's and bee's idle is their walk or flight
        anims["idle"] = anims[first]

    cols = 4096 // CELL if CELL > 192 else COLS  # the boss: as many columns as 4096 px holds
    rows = -(-len(cells) // cols)
    out = Image.new("RGBA", (CELL * cols, CH * rows))
    frames = {}
    for i, (n, c) in enumerate(cells.items()):
        x, y = i % cols * CELL, i // cols * CH
        out.alpha_composite(c, (x, y))
        frames[n] = {"frame": {"x": x, "y": y, "w": CELL, "h": CH}, "rotated": False, "trimmed": False,
                     "spriteSourceSize": {"x": 0, "y": 0, "w": CELL, "h": CH}, "sourceSize": {"w": CELL, "h": CH}}
    meta["frames"] = frames
    meta["meta"]["size"] = {"w": out.width, "h": out.height}
    meta["meta"]["animations"] = anims
    out.save(FIN / f"{name}.png", optimize=True)
    (FIN / f"{name}-phaser.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"wrote {name}.png {out.size}, strike {anims.get('attack', {}).get('strike')}: " + ", ".join(f"{a} {len(v['frames'])}" for a, v in anims.items()))


if __name__ == "__main__":
    import sys
    for name in sys.argv[1:] or PLAN:  # python build_monsters_asf.py buffalo: just that one
        build(name)
