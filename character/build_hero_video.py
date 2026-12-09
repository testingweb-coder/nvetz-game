"""Build final/hero-teal.png + hero-teal-phaser.json from the filmed Mochi clips in mochi2/.

Each state is a Nexabot omni_flash clip (gen_nexabot.py) started from mochi2/still.png (sprite-gen video route:
video-canvas, clip, video-frames). Frames come from nexa-<state>/frames/keyed (RGBA, clip pixels). Every frame keeps only
the cat (largest blob), which drops the clip's corner watermark and loose effects; the attack also loses its energy flash. Every clip opens on the still's pose, so each clip's
frame 0 height sets that clip's scale: all states end up the same size, idle as tall as the old atlas (IDLE_H),
in 256 px cells on the old feet line, so the game's origin, hitbox and HERO_SCALE stay as they were.
A state keeps one placement for all its frames (no per-frame re-centring, which would jitter); only the jump
poses, which the game picks one at a time by vertical speed, stand each on the feet line.

    python build_hero_video.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "mochi2"
FIN = ROOT / "final"
CELL, FEET, COLS = 256, 232, 8
IDLE_H, IDLE_CX = 196, 118  # the old atlas's idle_0: height, bbox centre x
MS = 1000 / 24  # the clips are cut at 24 fps


def keyed(state):
    return sorted((SRC / f"nexa-{state}" / "frames" / "keyed").glob("*.png"))


def only_cat(a):
    """Keep the largest blob (and what touches it): drops the watermark, the hurt clip's flying fist, stray sparks."""
    a = a.copy()
    lab, n = ndimage.label(a[..., 3] > 40)
    if n:
        big = 1 + int(np.argmax(ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))))
        a[~ndimage.binary_dilation(lab == big, iterations=12), 3] = 0
    return a


def strip_fx(a):
    """The attack clip's bluish-white energy flash: gloves and fur are R >= B, the flash is clearly bluer."""
    a = a.copy()
    c = a[..., :3].astype(int)
    fx = (c[..., 2] - c[..., 0] > 20) & (c.min(-1) > 140)
    fx = ndimage.binary_dilation(fx, iterations=1) & (c.min(-1) > 110) & (c[..., 2] >= c[..., 0])
    a[fx, 3] = 0
    return a


def load(state, i):
    a = np.asarray(Image.open(keyed(state)[i]).convert("RGBA"))
    return only_cat(strip_fx(a) if state == "attack" else a)


def bbox(a):
    ys, xs = np.nonzero(a[..., 3] > 16)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def even(start, length, n):
    """n keyed frame indices spread over [start, start+length)."""
    return [start + round(i * length / n) for i in range(n)]


def jump_frames():
    """crouch, rise, apex, fall from one filmed hop (keyed 14..44): picked by how high the feet are."""
    idx = list(range(14, 45))
    boxes = [bbox(load("jump", i)) for i in idx]
    bottoms = np.array([b[3] for b in boxes])
    tops = np.array([b[1] for b in boxes])
    ground = bottoms.max()
    air = np.nonzero(bottoms < ground - 8)[0]
    a0, a1 = air[0], air[-1]
    apex = a0 + int(np.argmin(bottoms[a0:a1 + 1]))
    crouch = int(np.argmax(np.where(np.arange(len(idx)) < a0, tops, -1)))  # lowest head before take-off
    rise, fall = (a0 + apex) // 2, (apex + a1) // 2
    return [idx[crouch], idx[rise], idx[apex], idx[fall]]


def main():
    plan = {}  # anim -> (state clip, keyed indices, ms per frame or list, loop)
    plan["idle"] = ("idle", even(6, 98, 49), 98 / 49 * MS, True)  # keyed 104 matches 6: a seamless 4 s breath, at 12 fps (6 fps looked jerky)
    plan["walk"] = ("walk", list(range(12, 38, 2)), 2 * MS, True)  # sprite-gen video-loop's cycle: keyed 12..38
    plan["run"] = ("run2", even(100, 35, 12), 70, True)  # one two-step cycle (35 keyed frames) in 0.84 s: 0.5 s looked frantic, slower still slides the feet at RUN 260 px/s
    # the punch: wind-up, strike (the clip's flash frames 110..116 are skipped), hold, pull-back: ~0.7 s
    plan["attack"] = ("attack", [98, 101, 104, 107, 119, 122, 125, 128, 131, 134, 137, 140],
                      [60] * 4 + [80] * 5 + [60] * 3, False)
    plan["jump"] = ("jump", jump_frames(), 125, False)
    plan["hurt"] = ("hurt", [15, 17, 19, 21, 23, 24], 2 * MS, False)  # flinch after the first hit, back to the guard
    plan["faint"] = ("death", list(range(98, 146, 3)), 3 * MS, False)  # dizzy wobble, then the fall onto its back
    # no filmed wave or sleep: the win/wave plays the hop's arms-up apex poses, sleep holds the knocked-out pose
    tops = [(bbox(load("jump", i))[1], i) for i in range(14, 45)]
    apex_i = min(tops)[1]
    plan["wave"] = ("jump", [apex_i - 4, apex_i - 2, apex_i, apex_i + 2], 150, False)
    plan["sleep"] = ("death", [200], 1000, True)

    scale, cells, names, anims = {}, [], [], {}
    for anim, (state, idx, ms, loop) in plan.items():
        if state not in scale:
            x0, y0, x1, y1 = bbox(load(state, 0))
            scale[state] = IDLE_H / (y1 - y0)
        s = scale[state]
        imgs = [load(state, i) for i in idx]
        boxes = [bbox(a) for a in imgs]
        per_frame_feet = anim in ("jump", "wave")
        ground = max(b[3] for b in boxes)
        # one horizontal anchor per state: the clip's first frame centre (the still pose) lands where idle_0 is
        fx0, _, fx1, _ = bbox(load(state, 0))
        cx = (fx0 + fx1) / 2
        for k, (a, (x0, y0, x1, y1)) in enumerate(zip(imgs, boxes)):
            p = Image.fromarray(a).crop((x0, y0, x1, y1))
            k_s = min(s, CELL / p.width)  # the knocked-out pose lies wider than a cell: only those frames shrink to fit
            p = p.resize((max(1, round(p.width * k_s)), max(1, round(p.height * k_s))), Image.LANCZOS)
            x = round(IDLE_CX + (x0 - cx) * s)
            y = FEET - p.height if per_frame_feet else round(FEET - (ground - y0) * s)
            assert p.width <= CELL and y >= 0, f"{anim}_{k} does not fit its cell ({p.size}, y {y})"
            x = min(max(x, 0), CELL - p.width)  # shortcut: clamps a frame past the cell edge, check the atlas by eye
            cell = Image.new("RGBA", (CELL, CELL)); cell.alpha_composite(p, (x, y))
            cells.append(cell); names.append(f"{anim}_{k}")
        n = len(idx)
        each = ms if isinstance(ms, list) else [ms] * n
        anims[anim] = {"frames": [[f"{anim}_{k}", round(each[k])] for k in range(n)], "loop": loop}

    anims["attack"]["strike"] = "attack_4"
    rows = -(-len(cells) // COLS)
    atlas = Image.new("RGBA", (CELL * COLS, CELL * rows))
    frames = {}
    for i, (c, name) in enumerate(zip(cells, names)):
        x, y = i % COLS * CELL, i // COLS * CELL
        atlas.alpha_composite(c, (x, y))
        frames[name] = {"frame": {"x": x, "y": y, "w": CELL, "h": CELL}, "rotated": False, "trimmed": False,
                        "spriteSourceSize": {"x": 0, "y": 0, "w": CELL, "h": CELL}, "sourceSize": {"w": CELL, "h": CELL}}
    atlas.save(FIN / "hero-teal.png", optimize=True)
    (FIN / "hero-teal-phaser.json").write_text(json.dumps(
        {"frames": frames, "meta": {"app": "build_hero_video.py", "image": "hero-teal.png", "format": "RGBA8888",
                                    "size": {"w": atlas.width, "h": atlas.height}, "scale": "1",
                                    "animations": anims}}, indent=1), encoding="utf-8")
    print(f"wrote hero-teal.png {atlas.size}, {len(cells)} frames;",
          {a: len(v["frames"]) for a, v in anims.items()})


if __name__ == "__main__":
    main()
