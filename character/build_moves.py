"""Mochi's newer moves: final/hero-moves.png + -phaser.json (game.html heroMoves), cut from KZMart clips (move-gen/gen.sh
repeats them): attack3, the whirl into a claw strike; airkick, the flying kick; glide, hanging from the wau kite.

They go into the cells of her other pictures (build_hero_video.py), as tall and with the same feet line, so game.html's
sizes and hitbox stay. The kite reaches past the cell's top: its frames are placed there with a negative offset.

    python build_moves.py
"""
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from build_hero_video import CELL_H, CELL_W, FEET_Y, FIN, IDLE_CX, IDLE_H, PADX, bbox, only_cat, pack
from build_pop3 import dark_rim, key

ROOT = Path(__file__).resolve().parent
JUMP_TOP = json.loads((FIN / "hero-teal-phaser.json").read_text(encoding="utf-8"))["frames"]["jump_4"]["spriteSourceSize"]["y"]
UP, SIDE = 320, 90  # cell px added on top and at both sides while packing, for the kite; taken off the offsets again
# the clip's first picture (move-gen/in-*.png): how tall she stands there, her feet, her middle; the frames, ms each
CLIP = {"attack3": ("spin", 400, 620, 560, [9, 11, 13, 18, 19, 21, 24, 27, 30, 33, 36, 54, 57, 60, 63], [50] * 7 + [80] * 4 + [50] * 4),
        "airkick": ("airkick-scarf", 360, 560, 560, [13, 14, 15, 16, 17, 18, 20, 22, 24, 26], [30] * 4 + [70] * 6),  # the later clip put her in a skirt
        "glide": ("glide", 340, 690, 640, None, None)}


KNOT = {13: (551, 304, 298), 14: (547, 305, 300), 16: (541, 315, 304), 17: (540, 319, 313)}  # unscarf
GROWS = [1, 1.02, 1.03, 1.06] + [1.1] * 6  # the kick's clip draws her bigger as the leg goes out: how much, each frame


def clip(name, pick=None, size=(1280, 720)):
    """the clip's frames (these ones of them), RGB floats"""
    only = "+".join(f"eq(n\\,{i})" for i in pick) if pick else "1"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / f"move-gen/{name}.mp4"), "-vf", f"select={only},scale={size[0]}:{size[1]}",
                          "-fps_mode", "vfr", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, size[1], size[0], 3).astype(np.float32)


def unscarf(a, knot):
    """the kick's clip gave her a long scarf: its two loose ends, behind her, go; the small knot of her bandana stays. knot: its
    leaf's tip (x, y) and top, in the frames whose scarf is one with it"""
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lab, n = ndimage.label((np.minimum(g, b) - r > 25) & (a[..., 3] > 100))
    keep = np.zeros(lab.shape, bool)
    if knot:
        x, y, top = knot
        yy, xx = np.mgrid[:lab.shape[0], :lab.shape[1]]
        keep = np.where(yy <= y, (yy >= top) & (yy >= y - 0.55 * (xx - x)), xx >= np.minimum(x + 1.3 * (yy - y), x + 11))
    for i, (ys, xs) in enumerate(ndimage.find_objects(lab), 1):
        if xs.start < 480 and ys.stop < 415 and (lab[ys, xs] == i).sum() > 150:
            loose = (lab == i) & ~keep
            fur = (np.abs(r - g) < 22) & (g > 70) & (b < g + 25) | (r > g + 8) & (g > 110)  # grey, cream, gold
            a[ndimage.binary_dilation(loose, iterations=5) & ~fur & ~keep | loose, 3] = 0
    a[~ndimage.binary_dilation(ndimage.binary_opening(a[..., 3] > 100, iterations=2), iterations=4), 3] = 0  # its thin rims
    lab, n = ndimage.label(a[..., 3] > 40)
    a[lab != 1 + np.argmax(np.bincount(lab.ravel())[1:]), 3] = 0


def cut(img, trails=False, scarf=None):
    """her (and the kite) off the magenta. trails: the whirl's pale streaks go too, round her shoulders in the frames picked: from
    behind she has no white of her own there (13-16 have them over her white boots)"""
    a = key(img)
    if scarf is not None:
        unscarf(a, KNOT.get(scarf))
    if trails:
        pale = a[..., :3].min(-1) > 110
        streak = ndimage.binary_dilation(pale & (np.minimum(a[..., 0], a[..., 2]) - a[..., 1] > 9), iterations=2)
        her = ndimage.binary_dilation(ndimage.binary_opening((a[..., 3] > 200) & ~streak, iterations=4), iterations=6)  # nothing thin
        a[:375, :, 3] *= (her & ~(streak & pale))[:375]
        thick = ndimage.binary_dilation(ndimage.binary_opening(a[..., 3] > 200, iterations=9), iterations=12)
        a[375:, 630:, 3] *= thick[375:, 630:]  # behind her, past the boots: the tail stays
    a = dark_rim(a)
    over = np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, None)
    a[..., 0] -= over; a[..., 2] -= over
    return only_cat(np.clip(a, 0, 255).astype(np.uint8))


def loop(name, first, least, most):
    """the cycle (start, end) from frame first on, least..most long, whose ends look most alike, going the same way"""
    s = clip(name, size=(160, 90))
    n = len(s) - 1
    return min(((a, b) for a in range(first, n - least) for b in range(a + least, min(n, a + most))),
               key=lambda p: np.abs(s[p[0]] - s[p[1]]).mean() + np.abs(s[p[0] + 1] - s[p[1] + 1]).mean())


def place(a, tall, feet, cx):
    """one frame into a cell UP taller and 2 SIDE wider than the others"""
    S = IDLE_H / tall
    x0, y0, x1, y1 = bbox(a)
    p = Image.fromarray(a).crop((x0, y0, x1, y1)).resize((round((x1 - x0) * S), round((y1 - y0) * S)), Image.LANCZOS)
    x, y = round(SIDE + PADX + IDLE_CX + (x0 - cx) * S), round(UP + FEET_Y - (feet - y0) * S)
    assert x >= 0 and y >= 0 and x + p.width <= CELL_W + 2 * SIDE and y + p.height <= UP + CELL_H, (x, y, p.size)
    cell = Image.new("RGBA", (CELL_W + 2 * SIDE, UP + CELL_H))
    cell.alpha_composite(p, (x, y))
    return cell


def main():
    cells, names, anims = [], [], {}
    for anim, (name, tall, feet, cx, pick, ms) in CLIP.items():
        if anim == "glide":  # a loop, every third frame
            a, b = loop(name, 60, 42, 100)
            pick = list(range(a, b, 3)); ms = [3000 / 24] * len(pick); ms[-1] = (b - pick[-1]) * 1000 / 24
            print(f"glide: loop {a}..{b}")
        imgs = [cut(f, anim == "attack3" and i in (18, 19), i if anim == "airkick" else None) for i, f in zip(pick, clip(name, pick))]
        if anim == "glide":  # her feet hang on the feet line, the lowest she lets them
            feet = max(bbox(a)[3] for a in imgs)
        for k, a in enumerate(imgs):
            high = tall
            if anim == "airkick":  # her head stays where the jump's pictures have it
                high *= GROWS[k]
                feet = bbox(a)[1] + (FEET_Y - JUMP_TOP) * high / IDLE_H
            cells.append(place(a, high, feet, cx))
        names += [f"{anim}_{k}" for k in range(len(imgs))]
        anims[anim] = {"frames": [[f"{anim}_{k}", round(m)] for k, m in enumerate(ms)], "loop": anim == "glide"}
        if anim != "glide":  # the paw or the foot first at full reach
            reach = np.array([bbox(a)[2] for a in imgs])
            anims[anim]["strike"] = f"{anim}_{int(np.argmax(reach >= reach.max() - 12))}"
            print(anim, "strikes on", anims[anim]["strike"])
    pack(cells, names, anims, "hero-moves")
    f = FIN / "hero-moves-phaser.json"
    d = json.loads(f.read_text(encoding="utf-8"))
    for v in d["frames"].values():
        v["spriteSourceSize"]["x"] -= SIDE; v["spriteSourceSize"]["y"] -= UP
    d["meta"]["app"] = "build_moves.py"
    f.write_text(json.dumps(d, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
