"""Mochi with the necklace's power (platformer.js updatePower): final/hero-power.png, what glows on every picture of hers, laid
over it. h_<frame>: the tuft and the eyes with their light, at half size; g_<frame>: the gloves, lit, at full size, in front of
the fire round them. final/hero-power-phaser.json names the frames; its meta.hands is where the gloves are in each cell
(move-gen/hands.json, checked by eye). No picture for a frame without them (faint, sleep, wave, and the glide, another power).

    python build_power.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
FIN = ROOT / "final"
CELL = (656, 456)
WIDE = 2048
HEAD = 0.5  # the size of the h_ pictures: light has no edges to lose


def cells():
    """name, RGBA and hands of every frame of hers that has them, the idle's first once (heroIdle's)"""
    hands = json.loads((ROOT / "move-gen" / "hands.json").read_text())
    for sheet in ("hero-idle", "hero-teal", "hero-moves"):
        im = Image.open(FIN / f"{sheet}.png").convert("RGBA")
        for k, f in json.loads((FIN / f"{sheet}-phaser.json").read_text())["frames"].items():
            if k not in hands or (sheet == "hero-teal" and k == "idle_0"):
                continue
            q, s = f["frame"], f["spriteSourceSize"]
            c = Image.new("RGBA", CELL)  # her sheet's cell
            c.alpha_composite(im.crop((q["x"], q["y"] + max(0, -s["y"]), q["x"] + q["w"], q["y"] + q["h"])), (s["x"], max(0, s["y"])))
            yield k, np.asarray(c).astype(float), hands[k]


def parts(m, least):
    """the pieces of a mask: number, size, middle"""
    lab, n = ndimage.label(m)
    size = ndimage.sum(m, lab, range(1, n + 1)); mid = ndimage.center_of_mass(m, lab, range(1, n + 1))
    return lab, [(i + 1, size[i], mid[i][1], mid[i][0]) for i in range(n) if size[i] >= least]


def soft(m, s):
    return ndimage.gaussian_filter(m.astype(float), s)


def lit(c, hands):
    """the tuft and eyes alight, and the gloves, both RGBA in the cell; worked out on her part of it alone, to be quick"""
    ys, xs = np.nonzero(c[..., 3]); x, y = max(0, xs.min() - 30), max(0, ys.min() - 30)
    at = np.s_[y:ys.max() + 30, x:xs.max() + 30]
    out = np.zeros((2, *c.shape))
    out[(slice(None), *at)] = shine(c[at], [(u - x, v - y) for u, v in hands], x)
    return out


def shine(c, hands, left):
    r, g, b, al = (c[..., i] for i in range(4))
    solid, low, spread = al > 200, c[..., :3].min(-1), np.ptp(c[..., :3], axis=-1)
    lab, W = parts(ndimage.binary_opening(solid & (low > 188) & (spread < 34)), 45)
    head = np.zeros(al.shape, bool)
    face = max((e for e in W if e[1] > 500 and e[3] < 270 and e[2] > 300 - left and all(np.hypot(e[2] - x, e[3] - y) > 40 for x, y in hands)), key=lambda e: e[1], default=None)
    if face:
        xs = np.nonzero(lab == face[0])[1]
        head[max(0, int(face[3]) - 170):int(face[3]) + 2, max(0, xs.min() - 40):xs.max() + 24] = True
    blue = solid & head & (np.minimum(g, b) - r > 28)
    tl, T = parts(ndimage.binary_opening(blue & (np.maximum(g, b) > 100)), 260)
    tuft = tl == min(T, key=lambda e: e[3])[0] if T else np.zeros_like(blue)
    tuft = ndimage.binary_closing(tuft, iterations=2) & solid
    eyes = blue & (np.maximum(g, b) > 118) & ~ndimage.binary_dilation(tuft, iterations=5)
    if tuft.any():
        eyes[:int(np.nonzero(tuft)[0].mean())] = False
    el, E = parts(eyes, 10); eyes = np.isin(el, [e[0] for e in E])
    light = np.clip(soft(tuft, 9) * 1.5 + soft(eyes, 7) * 3.4, 0, 0.8)[..., None]  # round them
    core = np.clip(soft(tuft, 0.8) * 0.72 + soft(eyes, 0.8) * 0.9, 0, 1)[..., None]  # and themselves, nearly white-hot
    light *= 1 - 0.8 * (head & solid & (c[..., :3].max(-1) < 105) & (soft(eyes, 7) > 0.12))[..., None]  # but the pupils stay dark
    hot = np.array([150, 255, 240]) * np.clip((g + b) / 2 / 200, 0.5, 1)[..., None]
    a = core + light * (1 - core)
    out = np.dstack([(hot * core + np.array([45, 240, 220]) * light * (1 - core)) / np.maximum(a, 1e-3), a * 255])

    lab, W = parts(solid & (low > 150) & (spread < 45), 12)
    glove = np.zeros_like(solid)
    for x, y in hands:
        glove |= np.isin(lab, [i for i, n, u, v in W if (n < 1100 and np.hypot(u - x, v - y) < 34) or (x > 440 - left and np.hypot(u - x, v - y) < 52)])  # far out, the open claw is wide
    glove = ndimage.binary_dilation(ndimage.binary_fill_holes(ndimage.binary_closing(glove, iterations=3)), iterations=2) & solid
    tint = (c[..., :3].mean(-1, keepdims=True) / 255) ** 0.7 * np.array([184, 255, 246])
    return out, np.dstack([tint, np.clip(soft(glove, 0.7) * 1.3, 0, 1) * al])


def main():
    pics, hands = [], {}
    for k, c, h in cells():
        hands[k] = h
        for name, p, s in zip(("h_" + k, "g_" + k), lit(c, h), (HEAD, 1)):
            im = Image.fromarray(np.clip(p, 0, 255).astype(np.uint8))
            if s != 1:
                im = im.resize((round(CELL[0] * s), round(CELL[1] * s)), Image.BOX)
            box = Image.fromarray((np.asarray(im)[..., 3] > 6).astype(np.uint8)).getbbox()
            if box:
                pics.append((name, im.crop(box), box, im.size))
    pics.sort(key=lambda p: -p[1].height)
    frames, x, y, row = {}, 1, 1, 0
    for name, im, box, size in pics:
        if x + im.width + 1 > WIDE:
            x, y, row = 1, y + row + 2, 0
        frames[name] = dict(frame=dict(x=x, y=y, w=im.width, h=im.height), rotated=False, trimmed=True,
                            spriteSourceSize=dict(x=box[0], y=box[1], w=im.width, h=im.height), sourceSize=dict(w=size[0], h=size[1]))
        x += im.width + 2; row = max(row, im.height)
    sheet = Image.new("RGBA", (WIDE, y + row + 1))
    for name, im, *_ in pics:
        f = frames[name]["frame"]; sheet.paste(im, (f["x"], f["y"]))
    sheet.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(FIN / "hero-power.png", optimize=True)
    meta = dict(image="hero-power.png", format="RGBA8888", size=dict(w=sheet.width, h=sheet.height), scale="1", animations={}, hands=hands)
    (FIN / "hero-power-phaser.json").write_text(json.dumps(dict(frames=frames, meta=meta), separators=(",", ":")))
    print(sheet.size, (FIN / "hero-power.png").stat().st_size // 1024, "kB", len(frames), "pictures")


if __name__ == "__main__":
    main()
