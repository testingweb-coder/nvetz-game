"""Build final/hero-teal.png + hero-teal-phaser.json from the filmed Mochi clips in mochi2/.

Each state is a Nexabot omni_flash clip (gen_nexabot.py) started from mochi2/still.png (sprite-gen video route:
video-canvas, clip, video-frames). Frames come from nexa-<state>/frames/keyed (RGBA, clip pixels). Every frame keeps only
the cat (largest blob), which drops the clip's corner watermark and loose effects; the attack also loses its energy flash. Every clip opens on the still's pose, so each clip's
frame 0 height sets that clip's scale: all states end up the same size, idle as tall as the old atlas (IDLE_H),
in cells of 256 * RES px on the old feet line (game.html's HERO_RES must match RES). Cells are drawn at RES times
the game's 256 px so she stays sharp when the view is scaled up; each is trimmed to its pixels and packed (the
JSON keeps the cell as sourceSize, so Phaser places it as the whole cell).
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
RES = 1.5  # px per game cell px: 256 px cells drawn up to ~1.5x on screen looked blurred
CELL, FEET = round(256 * RES), round(232 * RES)
PADX = 136  # cell px added each side: the near-arm punch and the knocked-out pose reach past a square cell; narrower, they were shrunk and clamped to fit (game.html sizes her hitbox from it)
CELL_W = CELL + 2 * PADX
PADY = 72  # cell px added on top: the uppercut's fist rises past a square cell (game.html keeps the feet line from the bottom)
CELL_H, FEET_Y = CELL + PADY, FEET + PADY
IDLE_H, IDLE_CX = round(196 * RES), round(118 * RES)  # the old atlas's idle_0: height, bbox centre x
WIDE, PAD = 4096, 2  # atlas width; px between packed frames, so no neighbour bleeds in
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


def still_idle(n=48):
    """The idle drawn from one picture, mochi2/still.png (the start frame of every clip), so every frame is the same
    drawing: filmed idles redraw her lines each frame and she shook, and patching their halves together cut her.
    One 4 s loop of n frames: she breathes (above the belt the body lifts, most at the head), her tail turns whole
    from its root, and she blinks (mochi2/still-idle/blink.png, ms-flare's redraw with closed eyes: only its eyes are
    used). Returns RGBA frames placed as in the clips (1280x720), so main() sizes them like the filmed states."""
    from build_portrait_anim import key_green
    from PIL import ImageDraw, ImageFilter
    still = Image.open(SRC / "still.png").convert("RGB")
    shut = Image.open(SRC / "still-idle" / "blink.png").convert("RGB").resize(still.size, Image.LANCZOS)
    m = Image.new("L", still.size, 0)
    ImageDraw.Draw(m).ellipse((370, 168, 568, 268), fill=255)  # both eyes, still.png px
    shut = Image.composite(shut, still, m.filter(ImageFilter.GaussianBlur(6)))
    pics = []
    for im in (still, shut):
        k = key_green(np.asarray(im).astype(float))
        pics.append(np.dstack([k[..., :3] * k[..., 3:] / 255, k[..., 3]]))  # premultiplied for resampling
    TOP, BELT, LIFT = 22, 470, 6           # still px: her top, where the breath stops, how far the top lifts
    PIVOT, SWAY = (285, 510), 4.0          # tail root (behind her paw), degrees
    # still px: the whole tail, its own layer. It edges on open background all round (her head fur above, the
    # bandana and paw to the right, the boot below), only the root runs under her paw
    TAIL_AREA = [(0, 292), (215, 292), (228, 302), (262, 322), (281, 345), (285, 480), (286, 530), (275, 560),
                 (268, 590), (0, 590)]
    BLINK = (30, 31)                       # frames with closed eyes
    yy, xx = np.mgrid[0:768, 0:768].astype(float)
    up = np.clip((BELT - yy) / (BELT - TOP), 0, 1)
    # the tail turns whole around its root, under the body: warping it in place dragged the fur and paw beside it
    tm = Image.new("L", still.size, 0)
    ImageDraw.Draw(tm).polygon(TAIL_AREA, fill=255)
    tail = np.asarray(tm) > 0
    lab, _ = ndimage.label(tail & (pics[0][..., 3] > 20))
    tail &= lab == np.bincount(lab[lab > 0]).argmax()  # the tail alone: the bandana's tip and paw edge in it stay put
    tail = ndimage.binary_dilation(tail, iterations=2)[..., None].astype(float)  # with its soft edge
    tail_pic = pics[0] * tail
    pics = [p * (1 - tail) for p in pics]  # the body layers, the tail cut out
    f, off = 1280 / 2101, (420, 414)      # sprite-gen video-canvas: still at off on a 2101x1182 canvas, filmed at 1280x720
    size = round(768 * f)
    out = []
    for i in range(n):
        t = i / n
        sy = yy + LIFT * np.sin(2 * np.pi * t) * up  # output reads lower: the upper body rises
        th = np.radians(SWAY * np.sin(4 * np.pi * t + 0.6))  # two sways a loop
        dx, dy = xx - PIVOT[0], yy - PIVOT[1]
        turn = [PIVOT[1] + dx * np.sin(th) + dy * np.cos(th), PIVOT[0] + dx * np.cos(th) - dy * np.sin(th)]
        warp = lambda p, src: np.dstack([ndimage.map_coordinates(p[..., c], src, order=3, mode="constant")
                                         for c in range(4)]).clip(0, 255)
        body = warp(pics[1] if i in BLINK else pics[0], [sy, xx])
        q = body + warp(tail_pic, turn) * (1 - body[..., 3:] / 255)  # premultiplied: the tail behind the body
        a = q[..., 3:]
        fr = Image.fromarray(np.dstack([q[..., :3] * 255 / np.maximum(a, 1e-3), a]).clip(0, 255).astype(np.uint8))
        clip = Image.new("RGBA", (1280, 720))
        clip.alpha_composite(fr.resize((size, size), Image.LANCZOS), (round(off[0] * f), round(off[1] * f)))
        out.append(np.asarray(clip))
    return out


def idle_loop(least=240, starts=80):
    """Every 2nd keyed frame (12 fps) of the 15 s idle clip, from the start and end pair (at least `least` keyed
    frames apart) that look most alike, so the loop joins without a jump (cutting at frame 0 left a visible pop)."""
    n = len(keyed("idle15"))
    small = {i: np.asarray(Image.fromarray(load("idle15", i)).resize((160, 90), Image.BILINEAR)).astype(float)
             for i in range(0, n, 2)}
    a, b = min(((a, b) for a in range(0, starts, 2) for b in range(a + least, n, 2)),
               key=lambda p: np.abs(small[p[1]] - small[p[0]]).mean())
    return list(range(a, b, 2))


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
    # idle: the filmed 15 s clip at 12 fps, the user's call over still_idle (one drawing, no line boil, less life).
    # To go back: plan["idle"] = ("idle2", list(range(48)), 1000 / 12, True) and still_idle below
    plan["idle"] = ("idle15", idle_loop(), 1000 / 12, True)
    # sprite-gen video-loop's cycle: keyed 12..38, started at keyed 28, whose legs stand apart like idle's: from
    # keyed 12 (legs crossed) the first step out of the idle looked like her legs swapped
    # every keyed frame (24 fps): every 2nd stepped visibly
    plan["walk"] = ("walk", list(range(28, 38)) + list(range(12, 28)), MS, True)
    # one two-step cycle, all 35 keyed frames in 0.84 s (24 ms each): 12 of them looked choppy; 0.5 s looked
    # frantic, slower still slides the feet at RUN 260 px/s
    plan["run"] = ("run2", list(range(100, 135)), 24, True)
    # the punch: wind-up, strike (the clip's flash frames 110..116 are skipped), hold, pull-back: ~0.7 s
    plan["attack"] = ("attack", [98, 101, 104, 107, 119, 122, 125, 128, 131, 134, 137, 140],
                      [60] * 4 + [80] * 5 + [60] * 3, False)
    # the combo's second move, an uppercut (mochi2/nexa-upper2): crouch, spring up fist first, hold up high, then the
    # rise played back down to the stance (the clip lands a step forward, off the stance). nexa-upper drew the tail
    # plain grey in the air; a straight punch with the other arm (nexa-punch2) read as the first punch at game size
    rise = [4, 14, 24, 52, 54, 56, 58, 60, 64]
    plan["attack2"] = ("upper2", rise + [70, 78, 86, 92] + rise[::-1][1:-1] + [2],
                       [50] * 4 + [40] * 5 + [80] * 4 + [45] * 8, False)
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
        imgs = still_idle(len(idx)) if state == "idle2" else [load(state, i) for i in idx]
        boxes = [bbox(a) for a in imgs]
        per_frame_feet = anim in ("jump", "wave")
        ground = max(b[3] for b in boxes)
        if not per_frame_feet:  # one crop for every frame: each frame's own box resampled her a sub-pixel apart (jitter)
            U = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), ground)
            if (U[2] - U[0]) * s <= CELL_W:  # the knocked-out pose lies too wide for one shared box: it keeps its own
                boxes = [U] * len(boxes)
        # one horizontal anchor per state: the clip's first frame centre (the still pose) lands where idle_0 is
        fx0, _, fx1, _ = bbox(load(state, 0))
        cx = (fx0 + fx1) / 2
        for k, (a, (x0, y0, x1, y1)) in enumerate(zip(imgs, boxes)):
            p = Image.fromarray(a).crop((x0, y0, x1, y1))
            k_s = min(s, CELL_W / p.width)  # the knocked-out pose lies wider than a cell: only those frames shrink to fit
            p = p.resize((max(1, round(p.width * k_s)), max(1, round(p.height * k_s))), Image.LANCZOS)
            x = round(PADX + IDLE_CX + (x0 - cx) * s)
            # the bottom keeps its gap to the ground at the full scale, so a frame shrunk to fit still lies on the floor
            y = FEET_Y - p.height if per_frame_feet else round(FEET_Y - (ground - y1) * s) - p.height
            assert p.width <= CELL_W and y >= 0, f"{anim}_{k} does not fit its cell ({p.size}, y {y})"
            if not 0 <= x <= CELL_W - p.width:  # a clamped frame jumps sideways against the rest of its animation
                print(f"  {anim}_{k} clamped {x} into the cell")
            x = min(max(x, 0), CELL_W - p.width)
            cell = Image.new("RGBA", (CELL_W, CELL_H)); cell.alpha_composite(p, (x, y))
            cells.append(cell); names.append(f"{anim}_{k}")
        n = len(idx)
        each = ms if isinstance(ms, list) else [ms] * n
        anims[anim] = {"frames": [[f"{anim}_{k}", round(each[k])] for k in range(n)], "loop": loop}

    anims["attack"]["strike"] = "attack_4"
    anims["attack2"]["strike"] = "attack2_6"  # the fist first high above the head
    # the long idle gets its own atlas (game.html "heroIdle"); the main one keeps idle_0, the frame the sprite starts on
    idle = [i for i, n in enumerate(names) if n.startswith("idle_")]
    pack([cells[i] for i in idle], [names[i] for i in idle], {"idle": anims.pop("idle")}, "hero-idle")
    rest = [i for i, n in enumerate(names) if not n.startswith("idle_") or n == "idle_0"]
    pack([cells[i] for i in rest], [names[i] for i in rest], anims, "hero-teal")


def pack(cells, names, anims, stem):
    """Write final/<stem>.png + <stem>-phaser.json: shelf packing, in order, each frame trimmed to its pixels."""
    trims = [c.crop(c.getbbox() or (0, 0, 1, 1)) for c in cells]
    spots, x, y, row = [], 0, 0, 0
    for t in trims:
        if x + t.width > WIDE:
            x, y, row = 0, y + row + PAD, 0
        spots.append((x, y))
        x, row = x + t.width + PAD, max(row, t.height)
    atlas = Image.new("RGBA", (WIDE, y + row))
    assert atlas.height <= 4096, f"atlas {atlas.size}: past what phones load"
    frames = {}
    for c, t, (x, y), name in zip(cells, trims, spots, names):
        l, tp = (c.getbbox() or (0, 0))[:2]
        atlas.alpha_composite(t, (x, y))
        frames[name] = {"frame": {"x": x, "y": y, "w": t.width, "h": t.height}, "rotated": False, "trimmed": True,
                        "spriteSourceSize": {"x": l, "y": tp, "w": t.width, "h": t.height},
                        "sourceSize": {"w": CELL_W, "h": CELL_H}}
    atlas.save(FIN / f"{stem}.png", optimize=True)
    (FIN / f"{stem}-phaser.json").write_text(json.dumps(
        {"frames": frames, "meta": {"app": "build_hero_video.py", "image": f"{stem}.png", "format": "RGBA8888",
                                    "size": {"w": atlas.width, "h": atlas.height}, "scale": "1",
                                    "animations": anims}}, indent=1), encoding="utf-8")
    print(f"wrote {stem}.png {atlas.size}, {len(cells)} frames;",
          {a: len(v["frames"]) for a, v in anims.items()})


if __name__ == "__main__":
    main()
