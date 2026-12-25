"""Build the character-select screen (final/sel-*.png): a kampung green with three round wooden stages, the characters
alive on them.
  sel-land.png      level 1's hills and rice fields (kp-mountains, kp-fields) as one picture, a little out of focus behind
                    the characters; its ends join, its open valley is in the middle
  sel-floor.png     level 1's ground with its front plants, one strip; its ends join
  sel-stand.png     the wooden stage (KZMart clip select-gen/stand.mp4: the median of its still frames)
  sel-panel.png, sel-flower.png, sel-btn.png   the name board, its flower and its button (select-gen/panel.mp4)
  sel-mochi.png, sel-capybara.png, sel-bird.png   idle loops (24 fps sheets), sel-cheer.png Mochi's jump when picked:
                    KZMart clips through ASF (select-gen/plan.sh, then select-gen/queue.sh), keyed here from the raw
                    720p clip, sharper than ASF's 1:1 output

    python build_select.py [land stand panel mochi cheer capybara bird]   prints what game.html's SEL needs

Also holds the magenta and white keyers the other builders use. Needs ffmpeg, numpy, scipy, OpenCV and Pillow.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import binary_fill_holes, gaussian_filter, grey_dilation, grey_erosion, label

ROOT = Path(__file__).resolve().parent
FIN = ROOT / "final"
GEN = ROOT.parent / "select character" / "gen"  # nb21-capybara.png, nb21-bird.png: the full-body pictures the clips start from
LAND_H = 960     # sel-land.png's height: 440 world px, about 2.2x
SET = ROOT / "mon" / "asf"
EDGE = 34        # px of the ground tile's top that is grass blades; below it the floor is lawn
LAWN = np.array([[134, 208, 20], [62, 138, 34]])  # its green, near and at the bottom
BOARD, BOARD_H = (111, 103, 1171, 405), 160  # panel.mp4: the name board, and the height it is cut down to
BUTTON = (95, 507, 562, 667)
GAP = 2          # empty px round each cell: smoothing reads past a cell's edge
# sheet: (clip, size against the 720p clip, (first, last, step) frames, None: the best loop of 2 to 3.1 s)
CLIPS = {"mochi": (SET / "selmochi-w/actions/idle", 0.875, None), "cheer": (SET / "selmochi-w/actions/cast", 0.875, (16, 66, 2)),
         "capybara": (SET / "selcapy-w/actions/idle", 0.58, (46, 94, 1)), "bird": (SET / "selbird-w/actions/idle", 0.58, None)}


def key_magenta(path):
    """RGBA from a picture on flat magenta (a colour no character uses): opacity from the distance to magenta,
    magenta spill taken out of the edges."""
    img = np.asarray(Image.open(path).convert("RGB"), np.float32)
    d = np.linalg.norm(img - (255, 0, 255), axis=-1)
    a = np.clip((d - 70) / 90, 0, 1)
    spill = np.clip(np.minimum(img[..., 0], img[..., 2]) - img[..., 1], 0, None) * (1 - a)  # only where see-through
    img[..., 0] -= spill
    img[..., 2] -= spill
    return np.dstack([np.clip(img, 0, 255), a * 255]).astype(np.uint8)


def key_magenta_trim(path):
    """key_magenta, then 2 px off the edge: Nano Banana's outlines keep a purple tint there."""
    rgba = key_magenta(path)
    rgba[..., 3] = grey_erosion(rgba[..., 3], size=5)
    return rgba


def key_white(path):
    """RGBA from a picture on a flat background (its corner colour). Background is what touches the border, plus closed
    pockets that are big and exactly the background colour (inside a bow, between an arm and a staff); eye whites (small)
    and cream feathers (off-colour) stay. Opacity ramps over the colour distance so edges stay soft, and the background
    colour is un-mixed out of them."""
    img = np.asarray(Image.open(path).convert("RGB"), np.float32)
    bgc = img[:8, :8].reshape(-1, 3).mean(0)
    d = np.linalg.norm(img - bgc, axis=-1)
    near, _ = label(d < 40)
    lab = near
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    sizes = np.bincount(lab.ravel())
    mean_d = np.bincount(lab.ravel(), weights=d.ravel()) / np.maximum(sizes, 1)
    bg_ids = [i for i in range(1, len(sizes)) if i in border or (sizes[i] > 8000 and mean_d[i] < 10)]
    region = np.isin(lab, bg_ids)
    a = np.where(region, np.clip((d - 10) / 30, 0, 1), 1.0)
    col = np.where(a[..., None] > 0.02, bgc + (img - bgc) / np.maximum(a, 0.02)[..., None], img)
    return np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8)


def land():
    """The backdrop and the floor, from level 1's own layers."""
    hills, fields, front = (Image.open(FIN / f"kp-{n}.png").convert("RGBA") for n in ("mountains", "fields", "front"))
    w, h = fields.size
    a = hills.resize(fields.size)
    a.alpha_composite(fields)
    a = Image.fromarray(np.roll(np.asarray(a), w // 2 - round(w * 0.64), axis=1))  # the open valley to the middle
    wide = Image.new("RGBA", (w + 80, h))  # the blur reads past the ends: give it what joins there
    for x in (40 - w, 40, 40 + w):
        wide.paste(a, (x, 0))
    k = LAND_H / h
    wide.filter(ImageFilter.GaussianBlur(3.5)).crop((40, 0, 40 + w, h)).resize((round(w * k), LAND_H), Image.LANCZOS).save(FIN / "sel-land.png", optimize=True)
    # the floor: the ground tile's grass edge (twice, its own join at the ends) with lawn instead of its soil
    g = Image.open(FIN / "kp-ground.png").convert("RGBA")
    out = Image.new("RGBA", (w, 440))
    lawn = np.zeros((440, 1, 4), np.uint8)
    t = np.linspace(0, 1, 440 - EDGE)[:, None]
    lawn[EDGE:, 0, :3] = (1 - t) * LAWN[0] + t * LAWN[1]
    lawn[EDGE:, 0, 3] = 255
    out.alpha_composite(Image.fromarray(lawn).resize((w, 440)))
    edge = np.asarray(g.resize((w // 2, g.height), Image.LANCZOS).crop((0, 0, w // 2, EDGE + 30))).copy()
    edge[EDGE:, :, 3] = edge[EDGE:, :, 3] * np.linspace(1, 0, 30)[:, None]
    for x in (0, w // 2):
        out.alpha_composite(Image.fromarray(edge), (x, 0))
    plants = front.crop((0, h - 620, w, h)).resize((w // 2, 310), Image.LANCZOS)  # half size, as in the level
    for x in (0, w // 2):
        out.alpha_composite(plants, (x, 440 - 310))
    out.resize((round(w * k), round(440 * k)), Image.LANCZOS).save(FIN / "sel-floor.png", optimize=True)
    print("sel-land", Image.open(FIN / "sel-land.png").size, "sel-floor", Image.open(FIN / "sel-floor.png").size)


def clip_frames(path, seconds):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-t", str(seconds), "-i", str(path), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 720, 1280, 3)


def stand():
    """The empty stage: its clip's still seconds as one median (no codec noise, no falling leaf), cut off its flat backdrop."""
    im = np.median(clip_frames(ROOT / "select-gen" / "stand.mp4", 4)[24::6], axis=0).astype(np.float32)
    # its rose backdrop and the shade on it: the one colour here bluer than green and far redder (the hibiscus is not bluer)
    pink = np.clip((im[..., 2] - im[..., 1] - 4) / 14, 0, 1) * np.clip((im[..., 0] - im[..., 1] - 18) / 25, 0, 1)
    near, _ = label(pink > 0.5)
    sizes = np.bincount(near.ravel()); sizes[0] = 0
    # a petal's pink highlight is a patch of its own with far less green than the backdrop: it stays
    green = np.bincount(near.ravel(), im[..., 1].ravel()) / np.maximum(np.bincount(near.ravel()), 1)
    a = 1 - pink * np.isin(near, np.nonzero((sizes > 25) & (green > 55))[0])
    lab, _ = label(a > 0.5)  # the stage alone: not the generator's mark at its side
    a[lab != 1 + np.argmax(np.bincount(lab.ravel())[1:])] = 0
    save_cut(im, np.clip(gaussian_filter(grey_erosion(a, size=3), 0.7), 0, 1), "sel-stand")


def save_cut(im, a, name):
    img = Image.fromarray(np.dstack([im, a * 255]).clip(0, 255).astype(np.uint8), "RGBA")
    img = img.crop(img.split()[3].point(lambda v: 255 * (v > 40)).getbbox())
    img.save(FIN / f"{name}.png", optimize=True)
    print(name, img.size)


def rounded(rgb, r, name, rim=4):
    """A piece cut out as a rounded box, with a dark line round it like the other props."""
    h, w = rgb.shape[:2]
    def box(gap, r):
        m = Image.new("L", ((w + 2 * rim) * 4, (h + 2 * rim) * 4), 0)
        ImageDraw.Draw(m).rounded_rectangle([gap * 4, gap * 4, m.width - 1 - gap * 4, m.height - 1 - gap * 4], r * 4, fill=255)
        return m.resize((w + 2 * rim, h + 2 * rim), Image.LANCZOS)
    out = Image.new("RGBA", (w + 2 * rim, h + 2 * rim), (43, 21, 10, 255))
    out.paste(Image.fromarray(rgb.clip(0, 255).astype(np.uint8)), (rim, rim), box(rim + 1, r).crop((rim, rim, rim + w, rim + h)))
    out.putalpha(box(0, r + rim))
    out.save(FIN / f"{name}.png", optimize=True)
    print(name, out.size)


def panel():
    """The name board, its flower (apart: it sways) and the button, all empty: game.html writes on them."""
    f = clip_frames(ROOT / "select-gen" / "panel.mp4", 15)
    im = np.median(f[::8], axis=0).astype(np.float32)  # a beam of light sweeps over the wood: not in the median
    b = im[BOARD[1]:BOARD[3], BOARD[0]:BOARD[2]].copy()
    n, k = 240, np.clip((np.arange(240) - 200) / 40, 0, 1)[None, :, None]  # the flower's corner: the right one, mirrored
    b[:, :n] = b[:, :-n - 1:-1] * (1 - k) + b[:, :n] * k
    top, low, k = b[:BOARD_H // 2 + 12], b[-(BOARD_H // 2) - 12:], np.linspace(0, 1, 24)[:, None, None]  # lower: its middle taken out
    rounded(np.concatenate([top[:-24], top[-24:] * (1 - k) + low[:24] * k, low[24:]]), 62, "sel-panel")
    rounded(im[BUTTON[1]:BUTTON[3], BUTTON[0]:BUTTON[2]], 64, "sel-btn")
    one = f[48].astype(np.float32)  # it moves: one frame
    r, g, bl = one[..., 0], one[..., 1], one[..., 2]
    a = np.maximum(np.clip((r - g - 75) / 25, 0, 1), np.clip((g - np.maximum(r, bl) - 12) / 22, 0, 1) * np.clip((g - 62) / 25, 0, 1))
    a[:, 330:] = 0; a[290:] = 0
    lab, _ = label(a > 0.4)
    size = np.bincount(lab.ravel()); size[0] = 0
    a = binary_fill_holes(np.isin(lab, np.nonzero(size > 300)[0])).astype(np.float32)
    a = np.clip(gaussian_filter(grey_erosion(a, size=3), 0.7), 0, 1)
    rim = np.clip(gaussian_filter(grey_dilation(a, size=7), 1.0) * 1.3, 0, 1)  # the props' dark outline
    save_cut(one * a[..., None] + np.float32([43, 21, 10]) * (1 - a[..., None]), rim, "sel-flower")


def best_loop(path):
    """The stretch (first frame, frame after the last) of the whole 15 s whose end runs best into its start: the frame
    after it, and the ones either side, like the first and its neighbours. Its seam may not show: no bigger than a step."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", "scale=320:180:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         check=True, capture_output=True).stdout
    g = np.frombuffer(raw, np.uint8).reshape(-1, 320 * 180 * 3).astype(np.float32)
    sq = (g ** 2).mean(1)
    d = np.sqrt(np.maximum(sq[:, None] + sq[None] - 2 * (g @ g.T) / g.shape[1], 0))
    e, a, b = min((max(d[a, b], d[a - 1, b - 1], d[a + 1, b + 1]), a, b) for a in range(6, len(g) - 50) for b in range(a + 48, min(a + 76, len(g) - 1)))
    step = np.median([d[i, i + 1] for i in range(a, b)])
    print(f"  loop {a}..{b}, seam {e:.1f}, a step {step:.1f}")
    assert e < step * 1.2, "the loop would jerk: film it again, calmer"
    return a, b


def keyed_clip(path, first, last, step=1):
    """Frames off their magenta: a pixel goes as far as its red and blue lead its green."""
    out = []
    for f in clip_frames(path, last / 24 + 0.1)[first:last:step]:
        f = f.astype(np.float32)
        lead = np.minimum(f[..., 0], f[..., 2]) - f[..., 1]
        k = np.median(lead[:12])
        a = np.clip((0.72 * k - lead) / (0.4 * k), 0, 1)
        lab, _ = label(a > 0.15)
        size = np.bincount(lab.ravel()); size[0] = 0
        a[~np.isin(lab, np.nonzero(size >= size.max() * 0.004)[0])] = 0
        rim = gaussian_filter((a < 0.98).astype(np.float32), 2.5) > 0.02  # the edge and ~5 px in: no pink left on it
        spill = np.clip(lead, 0, None) * rim
        f[..., 0] -= spill; f[..., 2] -= spill
        out.append(np.dstack([f, a * 255]).clip(0, 255).astype(np.uint8))
    return out


def sheet(name):
    path, k, span = CLIPS[name]
    clip = path / "raw169.mp4"
    fr = keyed_clip(clip, *(span or best_loop(clip)))
    f0 = (keyed_clip(clip, 0, 1) if span else fr)[0][..., 3] > 128  # standing: where the feet are
    ys = np.nonzero(f0.any(1))[0]
    foot = np.nonzero(f0[ys[-1] - round((ys[-1] - ys[0]) * 0.06):ys[-1]])[1]
    ax, ay = (foot.min() + foot.max()) / 2, ys[-1] + 1
    box = np.nonzero(np.max([f[..., 3] for f in fr], axis=0) > 12)
    y0, y1, x0, x1 = box[0].min(), box[0].max() + 1, box[1].min(), box[1].max() + 1
    cw, ch = round((x1 - x0) * k) + 2 * GAP, round((y1 - y0) * k) + 2 * GAP
    cols = min(len(fr), 4096 // cw); rows = -(-len(fr) // cols)
    assert rows * ch <= 4096, (rows, ch)
    out = Image.new("RGBA", (cols * cw, rows * ch))
    for i, f in enumerate(fr):
        c = Image.fromarray(f[y0:y1, x0:x1], "RGBA").resize((cw - 2 * GAP, ch - 2 * GAP), Image.LANCZOS)
        out.paste(c, (i % cols * cw + GAP, i // cols * ch + GAP))
    out.save(FIN / f"sel-{name}.png", optimize=True)
    print(f"sel-{name}: cell {cw}, {ch}  frames {len(fr)}  origin {((ax - x0) * k + GAP) / cw:.3f}, {((ay - y0) * k + GAP) / ch:.3f}"
          f"  standing {round((ys[-1] - ys[0] + 1) * k)} px  sheet {out.size}")


def main():
    for part in sys.argv[1:] or ["land", "stand", "panel", *CLIPS]:
        {"land": land, "stand": stand, "panel": panel}.get(part, lambda: sheet(part))()


if __name__ == "__main__":
    main()
