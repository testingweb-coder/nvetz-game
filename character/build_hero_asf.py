"""Build final/hero-teal.png + hero-idle.png (and their -phaser.json) from Mochi's keyed clips in asf/.

Each action is one Nexabot clip filmed from asf/master3q (the approved three-quarter still, both eyes showing) by
asf/film.sh, then keyed with Agent Sprite Forge's soft matte (github.com/0x0funky/agent-sprite-forge v0.7.0): by
its sprite_set.py for idle, walk and run (asf/q), by video2dsprite.py process for the rest (asf/qk; ASF keys one
clip at a time and its motion gates reject Nexabot clips anyway). Loops are cut where two frames match best; the
other actions' frames are picked by eye (asf/qsheet-*.png). Every clip opens on the master pose, so each action is
scaled and placed by its frame 0: as tall as the old idle (IDLE_H; ASF draws the master smaller on the tall jump
canvas), bbox centre on IDLE_CX, feet on FEET_Y. Cells, packing and the JSON layout are build_hero_video.py's, so
game.html's HERO_RES and hitboxes stay.

    python build_hero_asf.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from build_hero_video import CELL_H, CELL_W, FEET_Y, IDLE_CX, IDLE_H, PADX, bbox, only_cat, pack

ASF = Path(__file__).resolve().parent / "asf"
Q, K = ASF / "q" / "actions", ASF / "qk"
KEYED = {"idle": Q / "idle/takes/t01/keyed", "walk": Q / "walk/takes/t01/keyed", "run": Q / "run/takes/t01/keyed",
         "jump": K / "jump", "attack": K / "attack", "attack2": K / "kick", "hurt": K / "hurt",
         "faint": K / "defeat", "wave": K / "victory"}
# loops: (shortest and longest cycle in clip frames, every nth frame, ms each)
# idle: ASF's take 5 (sprite_set.py retake, prompt: breathing only, everything else holds the still's pose; takes 1-4
# swung the right hand out, turned, blinked or dipped at the knees), played as ASF's own package cuts it: its
# sourceIndices (a ping-pong over the calm opening) and durationsMs, on the full-size registered frames
IDLE_TAKE = Q / "idle/takes/t05"
REGISTERED = {"idle": IDLE_TAKE / "registered/frames"}
LOOP = {"walk": (16, 36, 1, 1000 / 24), "run": (10, 24, 1, 1000 / 24)}
# by eye from the keyed clips: clip frame numbers, ms each
PICK = {"attack": ([16, 24, 32, 36, 44, 48, 52, 60, 68, 76, 84, 92], [60] * 4 + [80] * 5 + [60] * 3),  # wind-up, punch, back
        "attack2": ([8, 16, 24, 32, 40, 44, 48, 52, 56, 60, 64, 72, 80, 88], [50] * 4 + [40] * 3 + [80] * 3 + [50] * 4),  # chamber, front kick, back
        "hurt": ([16, 20, 24, 28, 32, 36, 40], [70] * 7),  # the flinch
        "faint": (list(range(16, 80, 4)), [125] * 16),  # dizzy wobble, then the fall onto her back
        # the fist pump: from 24, the fist on its way up (12-22 crouch and turn her side-on, and 6 frames at 150 ms jerked)
        "wave": (list(range(24, 62, 2)), [55] * 19),
        # game.html jumpPose: 0 the crouch (eyes open), RISE and FALL poses picked by vertical speed (legs trailing, tucked,
        # reaching down), then the landing, played in order: the crouch from touchdown and back up
        "jump": ([15, 28, 30, 32, 34, 36, 38, 42, 46, 50, 54, 58, 61, 64, 67, 70, 74, 80, 82, 92, 96], [50] * 21)}
JUMP_AIR = range(1, 17)  # the airborne ones of "jump"


def n_frames(anim):
    return len(list((KEYED[anim] / "frames-clean").glob("clean_*.png")))


def loop_cut(anim):
    """The cycle (start, end), least..most frames long and starting in the first half, whose ends look most alike."""
    least, most, step, _ = LOOP[anim]
    n = n_frames(anim)
    small = {i: np.asarray(Image.fromarray(load(anim, i)).resize((128, 128), Image.BILINEAR)).astype(float)
             for i in range(0, n, step)}
    return min(((a, b) for a in range(0, n // 2, step) for b in range(a + least, min(n, a + most + 1), step)),
               key=lambda p: np.abs(small[p[1]] - small[p[0]]).mean())


def frames(anim):
    """(clip frame numbers, ms each, loop)."""
    if anim in PICK:
        return (*PICK[anim], False)
    if anim == "idle":
        pk = json.loads((IDLE_TAKE / "package/animation.json").read_text(encoding="utf-8"))
        start = json.loads((IDLE_TAKE / "motion/selection.json").read_text(encoding="utf-8"))["start"]
        idx = [start + i for i in pk["sourceIndices"]]  # sourceIndices count registered frames from the selection's start
        return idx, pk["durationsMs"], True
    a, b = loop_cut(anim)
    idx = list(range(a, b, LOOP[anim][2]))
    print(f"  {anim}: loop {a}..{b}")
    return idx, [LOOP[anim][3]] * len(idx), True


def load(anim, i):
    f = REGISTERED[anim] / f"frame_{i:06d}.png" if anim in REGISTERED else KEYED[anim] / "frames-clean" / f"clean_{i:04d}.png"
    a = np.asarray(Image.open(f).convert("RGBA"))
    a = only_cat(a)  # drops Nexabot's watermark
    if anim in ("walk", "run"):  # the key took a spot of the ear's pink with the backdrop's: closed with the colour around it
        y0, y1 = bbox(a)[1::2]; solid = a[..., 3] > 250; hole = ndimage.binary_fill_holes(solid) & ~solid; hole[y0 + (y1 - y0) * 3 // 10:] = False
        near = ndimage.distance_transform_edt(hole, return_distances=False, return_indices=True); a[hole] = a[tuple(near)][hole]
    return a


def head_x(a):
    """Centre x of the top 30% of the cat (ears and head): the tail swings, the head stays put."""
    x0, y0, x1, y1 = bbox(a)
    return np.nonzero(a[y0:y0 + (y1 - y0) * 3 // 10, :, 3] > 128)[1].mean()


def place(a, cx, ground, S, box=None):
    """One frame into a cell: the clip's still pose centre (cx) on IDLE_CX, its ground on FEET_Y. box: what is cut out, one
    for a whole action (each frame's own box, rounded to px, shook the body whenever the tail moved); none: this
    frame's own, standing on its own bottom."""
    own_feet = box is None
    x0, y0, x1, y1 = own = bbox(a)
    p = Image.fromarray(a).crop(own)  # without the matte's faint haze around her
    if box:
        whole = Image.new("RGBA", (box[2] - box[0], box[3] - box[1])); whole.paste(p, (x0 - box[0], y0 - box[1]))
        p, (x0, y0, x1, y1) = whole, box
    p = p.resize((max(1, round(p.width * S)), max(1, round(p.height * S))), Image.LANCZOS)
    p.putalpha(p.getchannel("A").point(lambda v: v * (v > 20)))  # the resize's fringe, unseen, would widen the sheet
    x = round(PADX + IDLE_CX + (x0 - cx) * S)
    y = FEET_Y - p.height if own_feet else round(FEET_Y - (ground - y1) * S) - p.height
    if p.width > CELL_W or y < 0 or not 0 <= x <= CELL_W - p.width:
        print(f"  frame clamped into the cell ({p.size}, x {x}, y {y})")
        k = min(1, CELL_W / p.width, CELL_H / p.height)
        if k < 1:
            p = p.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS)
        x, y = min(max(x, 0), CELL_W - p.width), min(max(y, 0), CELL_H - p.height)
    cell = Image.new("RGBA", (CELL_W, CELL_H))
    cell.alpha_composite(p, (x, y))
    return cell




def main():
    cells, names, anims = [], [], {}
    for anim in KEYED:
        idx, ms, loop = frames(anim)
        f0 = bbox(load(anim, 0))
        cx, ground, S = (f0[0] + f0[2]) / 2, f0[3], IDLE_H / (f0[3] - f0[1])
        imgs = [load(anim, i) for i in idx]
        bs = [bbox(a) for a in imgs]; box = (*(min(b[i] for b in bs) for i in (0, 1)), *(max(b[i] for b in bs) for i in (2, 3)))
        for k, a in enumerate(imgs):
            # the clip hops forward: each jump pose keeps its head where frame 0's head is, so she does not slide
            c = cx + head_x(a) - head_x(load(anim, 0)) if anim == "jump" else cx
            cells.append(place(a, c, ground, S, None if anim == "jump" else box)); names.append(f"{anim}_{k}")
        if anim == "jump":  # in the air the head stays level and only the legs move: the air poses' tops go to jump_1's
            first = len(cells) - len(imgs)
            top = bbox(np.asarray(cells[first + JUMP_AIR[0]]))[1]
            for j in (first + i for i in JUMP_AIR[1:]):
                dy = bbox(np.asarray(cells[j]))[1] - top
                cells[j] = cells[j].transform(cells[j].size, Image.AFFINE, (1, 0, 0, 0, 1, dy))
        anims[anim] = {"frames": [[f"{anim}_{k}", round(m)] for k, m in enumerate(ms)], "loop": loop}
        if anim == "attack":  # the fist furthest forward
            anims[anim]["strike"] = f"attack_{int(np.argmax([bbox(a)[2] for a in imgs]))}"
        if anim == "attack2":  # the foot furthest forward
            anims[anim]["strike"] = f"attack2_{int(np.argmax([bbox(a)[2] for a in imgs]))}"
    # sleep holds the knocked-out pose: the faint's last frame
    last = len(anims["faint"]["frames"]) - 1
    cells.append(cells[names.index(f"faint_{last}")]); names.append("sleep_0")
    anims["sleep"] = {"frames": [["sleep_0", 1000]], "loop": True}

    idle = [i for i, n in enumerate(names) if n.startswith("idle_")]
    pack([cells[i] for i in idle], [names[i] for i in idle], {"idle": anims.pop("idle")}, "hero-idle")
    rest = [i for i, n in enumerate(names) if not n.startswith("idle_") or n == "idle_0"]
    pack([cells[i] for i in rest], [names[i] for i in rest], anims, "hero-teal")


if __name__ == "__main__":
    main()
