"""Build a creature's atlas (final/<key>.png + <key>-phaser.json) from a generated pose sheet (level<n>-gen/).

The sheet is one nexabot gpt_image_2_5_flare picture of the same creature in several poses, side view, on white, in
a grid (asked to face left, the model drew them facing right: `facing` says which). Each pose is found as the biggest blob in its grid cell, the white round it (and any large white
hole, like the gap between legs) becomes transparent, and every pose is scaled by one common factor (so their sizes
stay true to each other), facing right like the bulldog atlas, and stood on the cell's feet line.
meta.animations lists each animation's frames as [name, ms] pairs; game.html plays them for the creature.

    python build_poses.py rooster
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
FIN = ROOT / "final"
CREATURES = {
    # sheet, grid (cols, rows), frame name per cell (None: unused), cell (w, h), feet line y, animations
    "rooster": dict(
        sheet="level1-gen/nb21-rooster.jpg", facing="right", grid=(4, 2), cell=(320, 320), feet=304,
        names=["idle_0", "walk_0", "walk_1", "roar_0", "attack_0", "attack_1", "hurt_0", "faint_0"],
        grow={"faint_0": 70},  # sheet px the cell reaches left: the fainted rooster's feet cross the grid line
        anims={
            "idle": [["idle_0", 500]],
            "walk": [["walk_0", 160], ["idle_0", 110], ["walk_1", 160], ["idle_0", 110]],
            "roar": [["idle_0", 150], ["roar_0", 1100]],
            "attack": [["attack_0", 380], ["attack_1", 420]],
            "hurt": [["hurt_0", 420]],
            "faint": [["hurt_0", 250], ["faint_0", 100]],
        },
        loop=["idle", "walk"]),
    "hopper": dict(
        sheet="level1-gen/nb21-hopper.jpg", facing="right", grid=(3, 2), cell=(192, 192), feet=180,
        names=["idle_0", "crouch_0", "leap_0", "land_0", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 400], ["land_0", 400]],
            "hurt": [["hurt_0", 350]],
            "faint": [["hurt_0", 200], ["faint_0", 100]],
        },
        loop=["idle"]),
    "buffalo": dict(
        sheet="level1-gen/nb21-buffalo.jpg", facing="right", grid=(4, 2), cell=(320, 320), feet=304,
        names=["idle_0", "walk_0", "walk_1", "roar_0", "attack_0", "attack_1", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 500]],
            "walk": [["walk_0", 220], ["idle_0", 140], ["walk_1", 220], ["idle_0", 140]],
            "roar": [["idle_0", 150], ["roar_0", 1100]],
            "attack": [["attack_0", 380], ["attack_1", 420]],
            "hurt": [["hurt_0", 420]],
            "faint": [["hurt_0", 250], ["faint_0", 100]],
        },
        grow_right={"idle_0": 35, "walk_0": 35, "walk_1": 35, "attack_0": 35, "attack_1": 50,
                    "hurt_0": 20},  # horn tips and sweat drops cross the grid line
        grow={"faint_0": 85},  # the fainted buffalo's hind legs cross the grid line
        blank={"attack_1": [(0, 0, 38, 380)]},  # the horn tip of attack_0 crossing into this cell
        loop=["idle", "walk"]),
    "frog": dict(
        sheet="level1-gen/nb21-frog.jpg", facing="right", grid=(3, 2), cell=(192, 192), feet=180,
        names=["idle_0", "crouch_0", "leap_0", "land_0", "hurt_0", "faint_0"],
        anims={
            # idle_0 stands upright like a boxer; swapping it with the squatting poses made the frog change shape
            "idle": [["land_0", 600], ["crouch_0", 600]],
            "hurt": [["hurt_0", 350]],
            "faint": [["hurt_0", 200], ["faint_0", 100]],
        },
        loop=["idle"]),
    "snake": dict(
        sheet="level1-gen/nb21-snake.jpg", facing="right", grid=(3, 2), cell=(192, 192), feet=180, blobs=True,
        holes=False,  # eye whites are part of the snake
        names=["idle_0", "crouch_0", "leap_0", "land_0", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 500], ["land_0", 500]],  # two near-identical S poses: a small sway
            "hurt": [["hurt_0", 350]],
            "faint": [["hurt_0", 200], ["faint_0", 100]],
        },
        loop=["idle"]),
    "otter": dict(
        sheet="level3-gen/nb21-otter.jpg", facing="right", grid=(4, 2), cell=(320, 320), feet=304,
        names=["idle_0", "walk_0", "walk_1", "roar_0", "attack_0", "attack_1", "hurt_0", "faint_0"],
        # sheet px each cell reaches left / right: tails and whiskers cross the grid lines
        grow={"walk_0": 40, "walk_1": 50, "attack_1": 50, "faint_0": 130},
        grow_right={"idle_0": 35, "walk_0": 20, "attack_0": 40, "attack_1": 60},
        blank={"walk_0": [(685, 560, 770, 768)]},  # walk_1's tail tip, inside walk_0's widened cell
        anims={
            "idle": [["idle_0", 500]],
            "walk": [["walk_0", 160], ["idle_0", 110], ["walk_1", 160], ["idle_0", 110]],
            "roar": [["idle_0", 150], ["roar_0", 1100]],
            "attack": [["attack_0", 380], ["attack_1", 420]],
            "hurt": [["hurt_0", 420]],
            "faint": [["hurt_0", 250], ["faint_0", 100]],
        },
        loop=["idle", "walk"]),
    "octopus": dict(
        sheet="level3-gen/nb21-octopus.jpg", facing="right", grid=(4, 2), cell=(320, 320), feet=304, blobs=True,
        names=["idle_0", "walk_0", "walk_1", "roar_0", "attack_0", "attack_1", "hurt_0", "faint_0"],
        grow={"roar_0": 40},  # a raised tentacle crosses the grid line
        grow_right={"attack_1": 110},  # the lashing tentacles reach into the next cell
        anims={
            "idle": [["idle_0", 500]],
            "walk": [["walk_0", 200], ["idle_0", 130], ["walk_1", 200], ["idle_0", 130]],
            "roar": [["idle_0", 150], ["roar_0", 1100]],
            "attack": [["attack_0", 380], ["attack_1", 420]],
            "hurt": [["hurt_0", 420]],
            "faint": [["hurt_0", 250], ["faint_0", 100]],
        },
        loop=["idle", "walk"]),
    "crab": dict(
        sheet="level3-gen/nb21-crab.jpg", facing="right", grid=(3, 2), cell=(192, 192), feet=180,
        names=["idle_0", "crouch_0", "leap_0", "land_0", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 500]],  # land_0 faces the front: alternating with it would make the crab turn
            "hurt": [["hurt_0", 350]],
            "faint": [["hurt_0", 200], ["faint_0", 100]],
        },
        loop=["idle"]),
    "sunbear": dict(
        sheet="level4-gen/nb21-sunbear.jpg", facing="right", grid=(4, 2), cell=(320, 320), feet=304,
        names=["idle_0", "walk_0", "walk_1", "roar_0", "attack_0", "attack_1", "hurt_0", "faint_0"],
        grow={"faint_0": 80},  # the fainted bear's paws cross the grid line
        grow_right={"walk_1": 40, "attack_1": 150},  # snout, swiping paw and motion lines cross the grid line
        grow_down={"roar_0": 90},  # the standing bear's feet cross the row line
        anims={
            "idle": [["idle_0", 500]],
            "walk": [["walk_0", 180], ["idle_0", 120], ["walk_1", 180], ["idle_0", 120]],
            "roar": [["idle_0", 150], ["roar_0", 1100]],
            "attack": [["attack_0", 380], ["attack_1", 420]],
            "hurt": [["hurt_0", 420]],
            "faint": [["hurt_0", 250], ["faint_0", 100]],
        },
        loop=["idle", "walk"]),
    "monkey": dict(
        sheet="level4-gen/nb21-monkey.jpg", facing="right", grid=(3, 2), cell=(192, 192), feet=180,
        names=["idle_0", "crouch_0", "leap_0", "land_0", "hurt_0", "faint_0"],
        grow={"leap_0": 100, "faint_0": 70},  # the tail crosses the grid line
        anims={
            "idle": [["idle_0", 500], ["land_0", 500]],  # two near-identical crouches: a small shuffle
            "hurt": [["hurt_0", 350]],
            "faint": [["hurt_0", 200], ["faint_0", 100]],
        },
        loop=["idle"]),
    "croc": dict(
        sheet="level5-gen/nb21-croc.jpg", facing="right", grid=(4, 2), cell=(320, 320), feet=304, blobs=True,
        names=["idle_0", "walk_0", "walk_1", "roar_0", "attack_0", "attack_1", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 500]],
            "walk": [["walk_0", 200], ["idle_0", 130], ["walk_1", 200], ["idle_0", 130]],
            "roar": [["idle_0", 150], ["roar_0", 1100]],
            "attack": [["attack_0", 400], ["attack_1", 420]],
            "hurt": [["hurt_0", 420]],
            "faint": [["hurt_0", 250], ["faint_0", 100]],
        },
        loop=["idle", "walk"]),
    "mudskipper": dict(
        sheet="level5-gen/nb21-mudskipper.jpg", facing="right", grid=(3, 2), cell=(192, 192), feet=180, blobs=True,
        names=["idle_0", "crouch_0", "leap_0", "land_0", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 500], ["land_0", 500]],  # the same propped-up pose twice: a small shuffle
            "hurt": [["hurt_0", 350]],
            "faint": [["hurt_0", 200], ["faint_0", 100]],
        },
        loop=["idle"]),
    "spider": dict(
        sheet="level6-gen/nb21-spider.jpg", facing="right", grid=(4, 2), cell=(320, 320), feet=304, blobs=True,
        holes="all",  # no white on the spider: every enclosed white bit is a gap between its legs
        names=["idle_0", "walk_0", "walk_1", "roar_0", "attack_0", "attack_1", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 500]],
            "walk": [["walk_0", 150], ["idle_0", 100], ["walk_1", 150], ["idle_0", 100]],
            "roar": [["idle_0", 150], ["roar_0", 1100]],
            "attack": [["attack_0", 380], ["attack_1", 420]],
            "hurt": [["hurt_0", 420]],
            "faint": [["hurt_0", 250], ["faint_0", 100]],
        },
        loop=["idle", "walk"]),
    "bat": dict(
        sheet="level6-gen/nb21-bat.jpg", facing="right", grid=(3, 2), cell=(192, 192), feet=180, blobs=True,
        holes=False,  # the leaping bat's eye whites sit low in its box: the default rule cut them
        names=["idle_0", "crouch_0", "leap_0", "land_0", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 500]],  # land_0 has its wings spread: alternating with it would change the bat's shape
            "hurt": [["hurt_0", 350]],
            "faint": [["hurt_0", 200], ["faint_0", 100]],
        },
        loop=["idle"]),
    "gorilla": dict(
        sheet="level4-gen/nb21-gorilla.jpg", facing="right", grid=(4, 2), cell=(320, 320), feet=304, blobs=True,
        names=["idle_0", "walk_0", "walk_1", "roar_0", "attack_0", "attack_1", "hurt_0", "faint_0"],
        grow_right={"attack_1": 70},  # the punching fist crosses the grid line
        anims={
            "idle": [["idle_0", 500]],
            "walk": [["walk_0", 220], ["idle_0", 140], ["walk_1", 220], ["idle_0", 140]],
            "roar": [["idle_0", 150], ["roar_0", 1100]],
            "attack": [["attack_0", 380], ["attack_1", 420]],
            "hurt": [["hurt_0", 420]],
            "faint": [["hurt_0", 250], ["faint_0", 100]],
        },
        loop=["idle", "walk"]),
    "tiger": dict(
        sheet="level7-gen/nb21-tiger.jpg", facing="right", grid=(4, 2), cell=(320, 320), feet=304, blobs=True,
        holes=False,  # white muzzle and belly: the default rule would punch them out
        names=["idle_0", "walk_0", "walk_1", "roar_0", "attack_0", "attack_1", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 500]],
            "walk": [["walk_0", 200], ["idle_0", 130], ["walk_1", 200], ["idle_0", 130]],
            "roar": [["idle_0", 150], ["roar_0", 1100]],
            "attack": [["attack_0", 380], ["attack_1", 420]],
            "hurt": [["hurt_0", 420]],
            "faint": [["hurt_0", 250], ["faint_0", 100]],
        },
        loop=["idle", "walk"]),
    "queenbee": dict(
        sheet="level7-gen/nb21-queenbee.jpg", facing="right", grid=(4, 2), cell=(320, 320), feet=304, blobs=True,
        holes=False,  # pale wings and eye whites are part of the bee
        names=["idle_0", "walk_0", "walk_1", "roar_0", "attack_0", "attack_1", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 500]],
            "walk": [["walk_0", 160], ["walk_1", 160]],  # flying: two wing beats
            "roar": [["idle_0", 150], ["roar_0", 1100]],
            "attack": [["attack_0", 380], ["attack_1", 420]],
            "hurt": [["hurt_0", 420]],
            "faint": [["hurt_0", 250], ["faint_0", 100]],
        },
        loop=["idle", "walk"]),
    "hornet": dict(
        sheet="level7-gen/nb21-hornet.jpg", facing="right", grid=(3, 2), cell=(192, 192), feet=180, blobs=True,
        holes=False,  # pale wings and eye whites are part of the hornet
        names=["idle_0", "crouch_0", "leap_0", "land_0", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 500], ["land_0", 500]],  # near-identical standing poses: a small shuffle
            "hurt": [["hurt_0", 350]],
            "faint": [["hurt_0", 200], ["faint_0", 100]],
        },
        loop=["idle"]),
    "monitor": dict(
        sheet="level8-gen/nb21-monitor.jpg", facing="right", grid=(4, 2), cell=(320, 320), feet=304, blobs=True,
        names=["idle_0", "walk_0", "walk_1", "roar_0", "attack_0", "attack_1", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 500]],
            "walk": [["walk_0", 200], ["idle_0", 130], ["walk_1", 200], ["idle_0", 130]],
            "roar": [["idle_0", 150], ["roar_0", 1100]],
            "attack": [["attack_0", 400], ["attack_1", 420]],
            "hurt": [["hurt_0", 420]],
            "faint": [["hurt_0", 250], ["faint_0", 100]],
        },
        loop=["idle", "walk"]),
    "squirrel": dict(
        sheet="level8-gen/nb21-squirrel.jpg", facing="right", grid=(3, 2), cell=(192, 192), feet=180, blobs=True,
        names=["idle_0", "crouch_0", "leap_0", "land_0", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 500]],  # land_0 is on all fours: alternating would change the squirrel's shape
            "hurt": [["hurt_0", 350]],
            "faint": [["hurt_0", 200], ["faint_0", 100]],
        },
        loop=["idle"]),
    "crow": dict(
        sheet="level9-gen/nb21-crow.jpg", facing="right", grid=(4, 2), cell=(320, 320), feet=304, blobs=True,
        names=["idle_0", "walk_0", "walk_1", "roar_0", "attack_0", "attack_1", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 500]],
            "walk": [["walk_0", 200], ["idle_0", 130], ["walk_1", 200], ["idle_0", 130]],
            "roar": [["idle_0", 150], ["roar_0", 1100]],
            "attack": [["attack_0", 380], ["attack_1", 420]],
            "hurt": [["hurt_0", 420]],
            "faint": [["hurt_0", 250], ["faint_0", 100]],
        },
        loop=["idle", "walk"]),
    "rat": dict(
        sheet="level9-gen/nb21-rat.jpg", facing="right", grid=(3, 2), cell=(192, 192), feet=180, blobs=True,
        names=["idle_0", "crouch_0", "leap_0", "land_0", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 500]],  # land_0 lifts its front paws: alternating would change the rat's shape
            "hurt": [["hurt_0", 350]],
            "faint": [["hurt_0", 200], ["faint_0", 100]],
        },
        loop=["idle"]),
    "straycat": dict(
        sheet="level10-gen/nb21-straycat.jpg", facing="right", grid=(3, 2), cell=(192, 192), feet=180, blobs=True,
        names=["idle_0", "crouch_0", "leap_0", "land_0", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 500], ["land_0", 500]],  # both arched standing poses: a small shuffle
            "hurt": [["hurt_0", 350]],
            "faint": [["hurt_0", 200], ["faint_0", 100]],
        },
        loop=["idle"]),
    "goose": dict(
        sheet="level2-gen/nb21-goose.jpg", facing="right", grid=(4, 2), cell=(320, 320), feet=304,
        names=["idle_0", "walk_0", "walk_1", "roar_0", "attack_0", "attack_1", "hurt_0", "faint_0"],
        grow_right={"attack_0": 60, "attack_1": 140},  # sheet px the cell reaches right: the beak crosses the grid line
        holes=False,  # a white bird: enclosed white is its body, not a gap between legs
        anims={
            "idle": [["idle_0", 500]],
            "walk": [["walk_0", 160], ["idle_0", 110], ["walk_1", 160], ["idle_0", 110]],
            "roar": [["idle_0", 150], ["roar_0", 1100]],
            "attack": [["attack_0", 380], ["attack_1", 420]],
            "hurt": [["hurt_0", 420]],
            "faint": [["hurt_0", 250], ["faint_0", 100]],
        },
        loop=["idle", "walk"]),
    "duckling": dict(
        sheet="level2-gen/nb21-duckling.jpg", facing="right", grid=(3, 2), cell=(192, 192), feet=180,
        names=["idle_0", "crouch_0", "leap_0", "land_0", "hurt_0", "faint_0"],
        anims={
            "idle": [["idle_0", 400], ["land_0", 400]],
            "hurt": [["hurt_0", 350]],
            "faint": [["hurt_0", 200], ["faint_0", 100]],
        },
        loop=["idle"]),
}
MARGIN = 8  # px kept clear round the biggest pose in its cell


def cut_out(rgb, holes=True):
    """Alpha for a pose on white (facing right): background = near-white connected to the border, plus the white
    holes enclosed by the outline in the lower half or the back third of the body (the gaps between legs). Holes
    higher up and further forward are the eyes' whites and stay."""
    lo = rgb.min(axis=2)
    white = lo > 228
    lab, n = ndimage.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    ys, xs = np.nonzero(~np.isin(lab, list(border)) & ~white)  # the creature
    top, bot, left, right = ys.min(), ys.max(), xs.min(), xs.max()
    gaps = []
    for i, (sl_y, sl_x) in enumerate(ndimage.find_objects(lab), 1):
        if i in border:
            continue
        yy, xx = np.nonzero(lab[sl_y, sl_x] == i)
        cy, cx = (yy.mean() + sl_y.start - top) / (bot - top), (xx.mean() + sl_x.start - left) / (right - left)
        if holes == "all" or (holes and (cy >= 0.5 or cx < 0.35)):
            gaps.append(i)
    bg = np.isin(lab, list(border) + gaps)
    # soft edge: the light anti-aliased pixels next to the background fade with their lightness
    near = ndimage.binary_dilation(bg, iterations=2) & ~bg
    alpha = np.where(bg, 0.0, 1.0)
    alpha[near] = np.clip((250 - lo[near]) / 70, 0, 1)
    return (alpha * 255).astype(np.uint8)


def main(key):
    c = CREATURES[key]
    sheet = np.asarray(Image.open(ROOT / c["sheet"]).convert("RGB"))
    h, w = sheet.shape[:2]
    cols, rows = c["grid"]
    if c.get("blobs"):  # poses that reach over the grid lines: each cell takes the whole shape centred in it
        fg = sheet.min(axis=2) <= 228
        blab, nb = ndimage.label(ndimage.binary_dilation(fg, iterations=2))
        ids = range(1, nb + 1)
        sizes = ndimage.sum(fg, blab, ids)
        centres = ndimage.center_of_mass(fg, blab, ids)
        boxes = ndimage.find_objects(blab)
    poses = []
    for i, name in enumerate(c["names"]):
        r, q = divmod(i, cols)
        x0, x1, y0, y1 = q * w // cols, (q + 1) * w // cols, r * h // rows, (r + 1) * h // rows
        if c.get("blobs"):
            inside = [j for j in ids if x0 <= centres[j - 1][1] < x1 and y0 <= centres[j - 1][0] < y1]
            main_id = max(inside, key=lambda j: sizes[j - 1])
            sy, sx = boxes[main_id - 1]
            x0, x1, y0, y1 = max(sx.start - 100, 0), min(sx.stop + 100, w), max(sy.start - 100, 0), min(sy.stop + 100, h)
            rgb = sheet[y0:y1, x0:x1].copy()
            crop = blab[y0:y1, x0:x1]
            for j in np.unique(crop):  # neighbouring poses reaching into the box: white them out
                if j and j != main_id and sizes[j - 1] > 0.05 * sizes[main_id - 1]:
                    rgb[crop == j] = 255
        else:
            x0 -= c.get("grow", {}).get(name, 0)
            x1 += c.get("grow_right", {}).get(name, 0)
            y1 += c.get("grow_down", {}).get(name, 0)
            rgb = sheet[y0:y1, x0:x1].copy()
        for bx0, by0, bx1, by1 in c.get("blank", {}).get(name, []):  # white out a neighbour's piece that crosses the grid line
            rgb[by0:by1, bx0:bx1] = 255
        a = cut_out(rgb, c.get("holes", True))
        lab, n = ndimage.label(a > 0)
        big = 1 + int(np.argmax(ndimage.sum(a > 0, lab, range(1, n + 1))))
        keep = ndimage.binary_dilation(lab == big, iterations=3)  # the pose, and its soft edge; specks dropped
        # small pieces near it (a loose feather, an antenna tip) stay if within 40 px of the body
        near = ndimage.binary_dilation(lab == big, iterations=40)
        for j in range(1, n + 1):
            if j != big and (near & (lab == j)).any():
                keep |= lab == j
        a = np.where(keep, a, 0).astype(np.uint8)
        ys, xs = np.nonzero(a > 16)
        box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        img = Image.fromarray(np.dstack([rgb, a]), "RGBA").crop(box)
        poses.append((name, img if c["facing"] == "right" else ImageOps.mirror(img)))  # the atlas faces right
    cw, ch = c["cell"]
    s = min(min((cw - 2 * MARGIN) / p.width, (c["feet"] - MARGIN) / p.height) for _, p in poses)
    atlas = Image.new("RGBA", (cw * len(poses), ch))
    frames = {}
    for i, (name, p) in enumerate(poses):
        p = p.resize((round(p.width * s), round(p.height * s)), Image.LANCZOS)
        x, y = i * cw + (cw - p.width) // 2, c["feet"] - p.height
        atlas.alpha_composite(p, (x, y))
        frames[name] = {"frame": {"x": i * cw, "y": 0, "w": cw, "h": ch}, "rotated": False, "trimmed": False,
                        "spriteSourceSize": {"x": 0, "y": 0, "w": cw, "h": ch}, "sourceSize": {"w": cw, "h": ch}}
    atlas.save(FIN / f"{key}.png", optimize=True)
    meta = {"image": f"{key}.png", "size": {"w": atlas.width, "h": ch}, "scale": 1, "feet": c["feet"],
            "animations": {k: {"frames": v, "loop": k in c["loop"]} for k, v in c["anims"].items()}}
    (FIN / f"{key}-phaser.json").write_text(json.dumps({"frames": frames, "meta": meta}, indent=1), encoding="utf-8")
    print(f"wrote final/{key}.png {atlas.size}, scale {s:.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
