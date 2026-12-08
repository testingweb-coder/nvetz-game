"""Build final/buffalo.png + buffalo-phaser.json (level 1's boss) from the filmed clips in boss2/.

The design is buffalo-boss-new.jpeg, used as the still (boss2/still.png, white background keyed to green). Each state
is a Nexabot omni_flash clip (gen_nexabot.py) started from it, cut by sprite-gen video-frames into
boss2/<state>/frames/keyed. Every frame keeps only the buffalo (largest blob): the clip's corner watermark and the
snort puffs and hit sparks Nexabot adds fall away. Each clip's frame 0 (the still's pose) sets that clip's scale, so
all states are one size; one placement per state (no per-frame re-centring, which would jitter), feet on the game's
feet line in 320 px cells, so LEVELS[1].boss's cell, feet, body and scale stay as they were.

    python build_buffalo_video.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "boss2"
FIN = ROOT / "final"
CELL, FEET, COLS = 320, 304, 8
IDLE_W = 270  # idle's body length in the cell: the old buffalo's idle_0 was 282 wide, this leaves room to lunge
MS = 1000 / 24  # the clips are cut at 24 fps


def keyed(state):
    return sorted((SRC / state / "frames" / "keyed").glob("*.png"))


def bbox(a):
    ys, xs = np.nonzero(a[..., 3] > 16)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def load(state, i):
    """Keyed frame i with only the largest blob (and what touches it) kept."""
    a = np.asarray(Image.open(keyed(state)[i]).convert("RGBA")).copy()
    lab, n = ndimage.label(a[..., 3] > 40)
    if n:
        big = 1 + int(np.argmax(ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))))
        a[~ndimage.binary_dilation(lab == big, iterations=6), 3] = 0
    return a


def even(start, length, n):
    """n keyed frame indices spread over [start, start+length)."""
    return [start + round(i * length / n) for i in range(n)]


# anim -> (clip, keyed indices, ms per frame or list, loop). The windows skip the frames where Nexabot drew snort
# puffs (idle), dizzy stars (death) or hit sparks (hurt) on the buffalo itself.
PLAN = {
    "idle": ("idle", even(113, 31, 12), 31 / 12 * MS, True),     # keyed 144 matches 113: one breath, ~1.3 s
    "walk": ("walk2", even(24, 37, 16), 60, True),  # one four-leg cycle (37 keyed frames, 24 matches 61) in ~1 s
    "roar": ("roar", list(range(32, 117, 5)), 70, False),        # rears up, bellows, settles: ~1.2 s
    # head down and a hoof scrape, the horn lunge (strike on attack_7, full reach), a short hold, back: ~1 s
    "attack": ("attack", [26, 56, 86, 110, 128, 136, 140, 144, 146, 152, 160, 168, 176],
               [80] * 5 + [60, 60, 60, 120] + [80] * 4, False),
    "hurt": ("hurt", [12, 14, 16, 18, 20, 22, 26, 30, 34], 50, False),  # flinches back from the hit, recovers
    "faint": ("death", list(range(90, 169, 6)), 100, False),     # legs buckle, it slumps onto its side
}
STRIKE = "attack_7"
# walk2 is a re-filmed walk (the first one snorted a puff every step) from the same canvas, keyed from a 3 s cut of
# its clip: its frame 0 is mid-stride, so it takes its scale and anchor from walk's frame 0 (the still's pose)
POSE0 = {"walk2": "walk"}


def main():
    scale, cells, names, anims = {}, [], [], {}
    for anim, (state, idx, ms, loop) in PLAN.items():
        if state not in scale:
            x0, _, x1, _ = bbox(load(POSE0.get(state, state), 0))
            scale[state] = IDLE_W / (x1 - x0)
        s = scale[state]
        imgs = [load(state, i) for i in idx]
        boxes = [bbox(a) for a in imgs]
        ground = max(b[3] for b in boxes)
        fx0, _, fx1, _ = bbox(load(POSE0.get(state, state), 0))
        cx = (fx0 + fx1) / 2  # the still pose's centre lands on the cell's centre
        for k, (a, (x0, y0, x1, y1)) in enumerate(zip(imgs, boxes)):
            p = Image.fromarray(a).crop((x0, y0, x1, y1))
            k_s = min(s, (CELL - 4) / p.width)  # a lunge or the fallen pose wider than a cell: only those frames shrink
            p = p.resize((max(1, round(p.width * k_s)), max(1, round(p.height * k_s))), Image.LANCZOS)
            x = round(CELL / 2 + (x0 - cx) * k_s)
            y = round(FEET - (ground - y0) * k_s)
            assert y >= 0, f"{anim}_{k} does not fit its cell ({p.size}, y {y})"
            x = min(max(x, 0), CELL - p.width)
            cell = Image.new("RGBA", (CELL, CELL)); cell.alpha_composite(p, (x, y))
            cells.append(cell); names.append(f"{anim}_{k}")
        each = ms if isinstance(ms, list) else [ms] * len(idx)
        anims[anim] = {"frames": [[f"{anim}_{k}", round(each[k])] for k in range(len(idx))], "loop": loop}

    anims["attack"]["strike"] = STRIKE
    rows = -(-len(cells) // COLS)
    atlas = Image.new("RGBA", (CELL * COLS, CELL * rows))
    frames = {}
    for i, (c, name) in enumerate(zip(cells, names)):
        x, y = i % COLS * CELL, i // COLS * CELL
        atlas.alpha_composite(c, (x, y))
        frames[name] = {"frame": {"x": x, "y": y, "w": CELL, "h": CELL}, "rotated": False, "trimmed": False,
                        "spriteSourceSize": {"x": 0, "y": 0, "w": CELL, "h": CELL}, "sourceSize": {"w": CELL, "h": CELL}}
    atlas.save(FIN / "buffalo.png", optimize=True)
    (FIN / "buffalo-phaser.json").write_text(json.dumps(
        {"frames": frames, "meta": {"app": "build_buffalo_video.py", "image": "buffalo.png",
                                    "size": {"w": atlas.width, "h": atlas.height}, "scale": 1, "feet": FEET,
                                    "animations": anims}}, indent=1), encoding="utf-8")
    print(f"wrote buffalo.png {atlas.size}, {len(cells)} frames;", {a: len(v["frames"]) for a, v in anims.items()})


if __name__ == "__main__":
    main()
