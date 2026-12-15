"""Build level 1 "Kampung Adventure" art (final/kp-*.png, acorn/bee atlases) from kampung-gen/.

Raw pictures are Nano Banana 2.1 (gen_ai_era.py, kampung-gen/ref.webp as the target look; prompts in
kampung-gen/gen.sh), all but the sky on flat magenta. Re-runnable:

    python build_kampung.py            # everything, then kampung-gen/contact.png
    python build_kampung.py acorn bee  # only some parts (layers terrain items props acorn bee contact)

Layers that repeat sideways are made seamless by cutting the overlap of their two ends along a min-cut path
(seamfix/blend.py's min_cut): a plain crossfade ghosts palms and houses.
"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

import build_poses
from build_levels import trim
from build_select import key_magenta_trim

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "seamfix"))
from blend import min_cut  # noqa: E402

GEN = ROOT / "kampung-gen"
FIN = ROOT / "final"
RES = 3         # art px per world px: the game zooms the 440-high world up to the screen (2.5x on a 1080p window)
LAYER_H = 440 * RES   # parallax layers: the world height
GROUND_H = 128 * RES  # kp-ground.png height


def keyed(name):
    return key_magenta_trim(GEN / f"{name}.png")


def join(a, b):
    """Two same-size overlapping strips as one: a on the left, b on the right, meeting along the column path where
    they differ least, feathered 3 px."""
    a, b = a.astype(np.float32), b.astype(np.float32)
    k = a.shape[1]
    pa, pb = a[..., :3] * a[..., 3:] / 255, b[..., :3] * b[..., 3:] / 255
    cost = np.abs(pa - pb).sum(2) + np.abs(a[..., 3] - b[..., 3])
    cost = ndimage.uniform_filter1d(cost, 9, axis=1)
    cost[:, :k // 8] += 1e6  # keep the cut off the band's edges
    cost[:, -k // 8:] += 1e6
    path = min_cut(cost)
    m = (np.arange(k)[None, :] >= path[:, None]).astype(np.float32)  # 0 = a, 1 = b
    m = ndimage.gaussian_filter(m, (0, 1.5))[..., None]
    return a * (1 - m) + b * m


def seamless(rgba, frac=0.12):
    """Width minus the overlap; its right edge runs on into its left edge. The two ends overlap by frac of the width
    and are joined with join()."""
    h, w = rgba.shape[:2]
    k = int(w * frac)
    out = rgba[:, :w - k].astype(np.float32)
    out[:, :k] = join(rgba[:, w - k:], rgba[:, :k])  # the end, and the start it becomes
    return out.astype(np.uint8)


def to_height(rgba, h):
    img = Image.fromarray(rgba, "RGBA" if rgba.shape[2] == 4 else "RGB")
    return img.resize((round(img.width * h / img.height), h), Image.LANCZOS)


def fit(img, w, h):
    """img scaled to fit w x h, kept in proportion."""
    s = min(w / img.width, h / img.height)
    return img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.LANCZOS)


def pieces(rgba, n):
    """The n biggest separate shapes (pieces less than 30 px apart count as one), as (box, RGBA crop),
    sorted top row first, then left to right."""
    solid = rgba[..., 3] > 128
    lab, k = ndimage.label(ndimage.binary_dilation(solid, iterations=15))
    sizes = ndimage.sum(solid, lab, range(1, k + 1))
    ids = np.argsort(sizes)[::-1][:n] + 1
    out = []
    for i in ids:
        sy, sx = ndimage.find_objects(lab)[i - 1]
        crop = rgba[sy, sx].copy()
        crop[..., 3] = np.where(lab[sy, sx] == i, crop[..., 3], 0)
        out.append(((sx.start, sy.start, sx.stop, sy.stop), Image.fromarray(trim(crop), "RGBA")))
    rows = sorted(out, key=lambda p: p[0][1])
    top_h = rows[0][0][3]
    return sorted(out, key=lambda p: (p[0][1] >= top_h, p[0][0]))


def strip(frames, w, h, bottom=False):
    """Frames fitted into w x h cells side by side, centred (bottom=True: standing on the cell's bottom)."""
    sheet = Image.new("RGBA", (w * len(frames), h))
    for i, f in enumerate(frames):
        f = fit(f, w, h)
        sheet.alpha_composite(f, (i * w + (w - f.width) // 2, h - f.height if bottom else (h - f.height) // 2))
    return sheet


def save(img, name):
    img.save(FIN / name, quality=88, optimize=True) if name.endswith(".jpg") else img.save(FIN / name, optimize=True)
    print(f"final/{name} {img.size[0]}x{img.size[1]}")


def layers():
    sky = np.asarray(Image.open(GEN / "sky.png").convert("RGB"))
    sky = np.dstack([sky, np.full(sky.shape[:2], 255, np.uint8)])
    save(to_height(seamless(sky), LAYER_H).convert("RGB"), "kp-sky.jpg")
    for name in ("mountains", "fields", "front"):
        save(to_height(seamless(keyed(name)), LAYER_H), f"kp-{name}.png")


def terrain():
    block = trim(keyed("terrain-wide"))  # a long thin strip: a wider tile than terrain.png's gave (356 px)
    h, w = block.shape[:2]
    end = round(h * 0.95)  # the rounded ends; the flat middle between them becomes the tile
    s = GROUND_H / h
    to = lambda a: to_height(a, GROUND_H)  # noqa: E731
    tile = seamless(block[:, end:w - end], 0.15)
    k = end // 2  # the inner half of each end turns into the tile, which repeats, so the join continues into it
    left, right = block[:, :end].copy(), block[:, w - end:].copy()
    left[:, end - k:] = join(left[:, end - k:], tile[:, -k:]).astype(np.uint8)
    right[:, :k] = join(tile[:, :k], right[:, :k]).astype(np.uint8)
    save(to(left), "kp-ledge-l.png")
    save(to(right), "kp-ledge-r.png")
    save(to(tile), "kp-ground.png")
    print(f"  terrain scale {s:.3f}")


def glow(img, pad, colour=(255, 236, 150), radius=10, strength=1.6):
    """img on a canvas pad px bigger each side, with a soft warm glow round it."""
    c = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad))
    c.alpha_composite(img, (pad, pad))
    a = np.asarray(c.split()[3].filter(ImageFilter.GaussianBlur(radius)), np.float32) * strength
    # the blur reaches past pad: fade it out before the canvas edge, which otherwise cut it off square
    yy, xx = np.mgrid[0:c.height, 0:c.width]
    edge = np.minimum(np.minimum(xx, c.width - 1 - xx), np.minimum(yy, c.height - 1 - yy)) / pad
    a *= np.clip(edge, 0, 1) ** 2 * (3 - 2 * np.clip(edge, 0, 1))  # smoothstep: 0 at the edge, 1 at the img
    g = Image.fromarray(np.dstack([np.broadcast_to(np.array(colour, np.uint8), a.shape + (3,)),
                                   np.clip(a, 0, 255).astype(np.uint8)]), "RGBA")
    g.alpha_composite(c)
    return g


def items():
    p = [img for _, img in pieces(keyed("items"), 7)]
    coins, (flower, base, knob) = p[:4], p[4:]
    save(fit(coins[0], 64 * RES, 64 * RES), "kp-coin.png")
    save(strip(coins, 64 * RES, 64 * RES), "kp-coin-spin.png")  # front, 3/4, edge, 3/4 other way
    save(fit(base, 192, 192), "kp-stick-base.png")
    save(fit(knob, 96, 96), "kp-stick-knob.png")


def mist():
    """The pickup: Nvetz Skin Recovery Mist (product/), drawn in the level's style (gen.sh mist), with a glow."""
    rgba = trim(keyed("mist")).astype(np.float32)
    r, g, b = rgba[..., 0], rgba[..., 1], rgba[..., 2]
    purple = (r - g > 20) & (b - g > 20)  # the clear cap came out lilac off the magenta: make it clear blue-white
    lum = (r + g + b) / 3
    for i, k in enumerate((0.93, 0.98, 1.04)):
        rgba[..., i] = np.where(purple, np.clip(lum * k, 0, 255), rgba[..., i])
    bottle = Image.fromarray(rgba.astype(np.uint8), "RGBA")
    save(glow(fit(bottle, 64 * RES, 64 * RES), 16 * RES, radius=10 * RES), "kp-mist.png")


def props():
    flag_down, flag_up, gate, sign, platform = [img for _, img in sorted(pieces(keyed("props"), 5),
                                                                          key=lambda q: q[0][0])]
    save(strip([flag_down, flag_up], 128 * RES, 192 * RES, bottom=True), "kp-flag.png")  # frame 0 down, frame 1 up
    save(fit(gate, 320 * RES, 256 * RES), "kp-gate.png")
    save(fit(sign, 128 * RES, 128 * RES), "kp-sign.png")
    save(fit(platform, 256 * RES, 160 * RES), "kp-platform.png")


def magenta_cut_out(rgb, holes=True):
    """build_poses.cut_out for a cell on magenta: alpha from key_magenta_trim; rgb is despilled in place."""
    buf = io.BytesIO()
    Image.fromarray(rgb).save(buf, "PNG")
    rgba = key_magenta_trim(buf)
    rgb[...] = rgba[..., :3]
    return rgba[..., 3]


SMALL = dict(facing="right", grid=(4, 2), cell=(192, 192), feet=180)
build_poses.CREATURES.update({
    "acorn": dict(SMALL, sheet="kampung-gen/acorn.png",
                  names=["idle_0", "crouch_0", "leap_0", "land_0", "hurt_0", "faint_0", "walk_0", "walk_1"],
                  anims={"idle": [["idle_0", 500]],
                         "walk": [["walk_0", 180], ["idle_0", 120], ["walk_1", 180], ["idle_0", 120]],
                         "hurt": [["hurt_0", 350]],
                         "faint": [["hurt_0", 200], ["faint_0", 100]]},
                  loop=["idle", "walk"]),
    "bee": dict(SMALL, sheet="kampung-gen/bee.png",
                names=["idle_0", "crouch_0", "leap_0", "land_0", "hurt_0", "faint_0", "fly_0", "fly_1"],
                anims={"idle": [["idle_0", 90], ["fly_1", 90]],  # a hovering bee still beats its wings
                       "fly": [["fly_0", 80], ["fly_1", 80]],
                       "hurt": [["hurt_0", 350]],
                       "faint": [["hurt_0", 200], ["faint_0", 100]]},
                loop=["idle", "fly"]),
})


# the boss: redrawn in the level's style (gen.sh buffalo), flat side view so all four hooves meet the ground line
build_poses.CREATURES["buffalo"].update(sheet="kampung-gen/buffalo.png", grow={"faint_0": 60}, grow_right={"attack_0": 70, "attack_1": 70, "roar_0": 40}, blank={})


def creature(key):
    build_poses.cut_out = magenta_cut_out
    build_poses.main(key)


WALK = ROOT / "buffalo-video" / "loop"  # sprite-gen video route: wan-3 clip of idle_0 walking, cut by video-loop
ATLAS_COLS = 8  # cells per atlas row: 35 cells in one row (11200 px) is past some phones' texture limit


def buffalo():
    """Still poses from the pose sheet; the walk from buffalo-video/loop/side-walk.strip.png (a filmed walk cycle cut
    by sprite-gen video-loop, every leg stepping in turn, which still pose sheets never drew). The whole strip is
    scaled by one factor so its tallest pose matches idle_0, and every cell moves by the same offset (sprite-gen
    already stood the cycle on one foot line), so the gait's own sway and bob stay. The sheet's walk_0/walk_1 cells
    are dropped."""
    creature("buffalo")
    import json
    c = build_poses.CREATURES["buffalo"]
    cw, ch = c["cell"]
    atlas = Image.open(FIN / "buffalo.png")
    meta = json.loads((FIN / "buffalo-phaser.json").read_text(encoding="utf-8"))
    keep = [n for n in c["names"] if n not in ("walk_0", "walk_1")]
    cells = [atlas.crop((c["names"].index(n) * cw, 0, c["names"].index(n) * cw + cw, ch)) for n in keep]
    idle_h = np.ptp(np.nonzero(np.asarray(cells[0])[..., 3] > 16)[0]) + 1

    info = json.loads((WALK / "side-walk.strip.json").read_text(encoding="utf-8"))
    strip = Image.open(WALK / "side-walk.strip.png").convert("RGBA")
    sw, n, ms = info["w"], info["frames"], round(info["delay_ms"])
    steps = [strip.crop((i * sw, 0, (i + 1) * sw, strip.height)) for i in range(n)]
    boxes = [p.getchannel("A").point(lambda v: 255 if v > 16 else 0).getbbox() for p in steps]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    s = idle_h / max(b[3] - b[1] for b in boxes)
    s = min(s, (cw - 4) / (x1 - x0))  # the whole stride fits the cell
    ox = (cw - round((x1 - x0) * s)) // 2  # one offset for every cell: the union of the cycle centred, feet on the line
    for p in steps:
        p = p.crop((x0, y0, x1, y1))
        p = p.resize((round(p.width * s), round(p.height * s)), Image.LANCZOS)
        cell = Image.new("RGBA", (cw, ch))
        cell.alpha_composite(p, (ox, c["feet"] - p.height))
        cells.append(cell)

    names = keep + [f"walk_{i}" for i in range(n)]
    rows = -(-len(cells) // ATLAS_COLS)
    out = Image.new("RGBA", (cw * ATLAS_COLS, ch * rows))
    for i, cell in enumerate(cells):
        out.alpha_composite(cell, (i % ATLAS_COLS * cw, i // ATLAS_COLS * ch))
    out.save(FIN / "buffalo.png", optimize=True)
    meta["frames"] = {nm: {"frame": {"x": i % ATLAS_COLS * cw, "y": i // ATLAS_COLS * ch, "w": cw, "h": ch},
                           "rotated": False, "trimmed": False, "spriteSourceSize": {"x": 0, "y": 0, "w": cw, "h": ch},
                           "sourceSize": {"w": cw, "h": ch}}
                      for i, nm in enumerate(names)}
    meta["meta"]["size"] = {"w": out.width, "h": out.height}
    meta["meta"]["animations"]["walk"] = {"frames": [[f"walk_{i}", ms] for i in range(n)], "loop": True}
    (FIN / "buffalo-phaser.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"buffalo walk: {n} frames at {ms} ms, scale {s:.3f}, atlas {out.size}")


def contact():
    """kampung-gen/contact.png: every final file on a checkerboard, labelled."""
    names = ["kp-sky.jpg", "kp-mountains.png", "kp-fields.png", "kp-front.png", "kp-ground.png", "kp-ledge-l.png",
             "kp-ledge-r.png", "kp-platform.png", "kp-coin.png", "kp-coin-spin.png", "kp-mist.png", "kp-flag.png",
             "kp-gate.png", "kp-sign.png", "kp-stick-base.png", "kp-stick-knob.png", "acorn.png", "bee.png"]
    imgs = [(n, Image.open(FIN / n).convert("RGBA")) for n in names]
    W = 2200
    rows, row, x = [], [], 0
    for n, im in imgs:
        im = fit(im, min(im.width, W - 20, 1100), min(im.height, 300))
        if x + im.width + 20 > W and row:
            rows.append(row)
            row, x = [], 0
        row.append((n, im))
        x += im.width + 20
    rows.append(row)
    H = sum(max(im.height for _, im in r) + 40 for r in rows) + 10
    sheet = Image.new("RGBA", (W, H), (60, 60, 60, 255))
    tile = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(tile)
    for yy in range(0, H, 16):
        for xx in range(0, W, 16):
            d.rectangle((xx, yy, xx + 15, yy + 15), fill=(200, 200, 200, 255) if (xx + yy) // 16 % 2 else (235, 235, 235, 255))
    sheet.alpha_composite(tile)
    d = ImageDraw.Draw(sheet)
    y = 10
    for r in rows:
        x = 10
        for n, im in r:
            sheet.alpha_composite(im, (x, y + 22))
            d.text((x, y + 4), n, fill=(0, 0, 0, 255))
            x += im.width + 20
        y += max(im.height for _, im in r) + 40
    sheet.convert("RGB").save(GEN / "contact.png")
    print("kampung-gen/contact.png", sheet.size)


PARTS = {"layers": layers, "terrain": terrain, "items": items, "mist": mist, "props": props,
         "acorn": lambda: creature("acorn"), "bee": lambda: creature("bee"), "buffalo": buffalo, "contact": contact}

if __name__ == "__main__":
    for part in sys.argv[1:] or PARTS:
        PARTS[part]()
