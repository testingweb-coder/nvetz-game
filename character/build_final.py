"""Build final/hero-teal.png (+ manifest, Phaser JSON) from run3's composed atlas.

Steps, all relative to the idle row:
  1. green fringe: semi-transparent pixels with green excess lose alpha, then despill
  2. fur colour: grey fur in each row is shifted to idle's fur median
  3. head size: each row scaled (about the feet) so its head matches idle
  4. sharpness: each row's edge strength matched to idle with a mild unsharp mask
Run with the sprite-gen venv python:  python build_final.py
"""
import copy
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent
RUN = ROOT / "run3"
FIN = ROOT / "final"
CELL = 256
ANCH = (128, 231)  # feet line, centre
# head-IoU misreads poses whose head shape differs a lot from idle (lying down);
# these factors were judged by eye against idle on a grid. Re-check after regenerating the row.
SCALE_OVERRIDE = {"sleep": 0.92}


def fringe_and_despill(img):
    a = np.array(img).astype(float)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    excess = g - np.maximum(r, b)
    semi = al < 250
    # chroma-key leftovers: fade them out instead of darkening them into a jagged outline
    fade = np.clip(1 - excess / 60.0, 0, 1)
    al = np.where(semi & (excess > 15), al * fade, al)
    a[..., 1] = np.minimum(g, np.maximum(r, b) + 4)  # teal keeps g~b; only green spill moves
    a[..., 3] = al
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def fur_median(cell):
    px = np.array(cell).astype(int)
    px = px[..., :3][px[..., 3] > 200]
    lum, sat = px.mean(1), px.max(1) - px.min(1)
    return np.median(px[(lum > 60) & (lum < 130) & (sat < 40)], 0)


def match_fur(cell, target):
    a = np.array(cell).astype(float)
    delta = target - fur_median(cell)
    rgb = a[..., :3]
    lum, sat = rgb.mean(2), rgb.max(2) - rgb.min(2)
    # full shift on grey fur, fading out for whites, darks and saturated colours (teal, pink)
    w = np.clip(1 - sat / 60.0, 0, 1) * np.clip((200 - lum) / 60.0, 0, 1) * np.clip(lum / 40.0, 0, 1)
    a[..., :3] = rgb + w[..., None] * delta
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def neutralize_lavender(cell):
    """Tail tip drifts to purple in some rows; idle's tip is near-white. Pink (ears, nose, pads) has b << r and is kept."""
    a = np.array(cell).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a[..., :3].mean(2)
    purple = (r > 110) & (b > 110) & (b > 0.8 * r) & (g < np.minimum(r, b) - 15)
    strength = np.clip((np.minimum(r, b) - g - 15) / 30.0, 0, 1) * purple
    keep = 1 - 0.8 * strength  # keep 20% of the tint at full strength
    for ch in range(3):
        a[..., ch] = lum + (a[..., ch] - lum) * keep
    a[..., :3] += (strength * 12)[..., None]  # lift slightly toward idle's whiter tip
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def pink_pads(cell, box, pad=(235, 149, 145)):
    """Recolour dark-red pixels inside box to the pad pink (median of wave's pads), keeping their shading."""
    a = np.array(cell).astype(float)
    x0, y0, x1, y1 = box
    sub = a[y0:y1, x0:x1]
    r, g, b = sub[..., 0], sub[..., 1], sub[..., 2]
    m = (sub[..., 3] > 0) & (r > 60) & (r > 1.8 * g) & (r > 1.4 * b)
    shade = np.clip(sub[..., :3].mean(2) / 75.0, 0.72, 1.0)  # crimson lum ~50-90: keep some shading, end up pink not brown
    sub[..., :3] = np.where(m[..., None], np.array(pad) * shade[..., None], sub[..., :3])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def solid(cell):
    al = cell.getchannel("A").point(lambda v: 255 if v > 128 else 0)
    return np.array(al.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))) > 0  # drop whiskers


def head_mask(cell, s, H=80, W=110):
    if s != 1.0:
        cell = cell.resize((round(CELL * s), round(CELL * s)), Image.LANCZOS)
    m = solid(cell)
    ys, _ = np.nonzero(m)
    top = ys.min()
    band = m[top:top + H]
    right = np.nonzero(band.any(0))[0].max()
    win = np.zeros((H, W), bool)
    sub = band[:, max(0, right - W + 1):right + 1]
    win[:sub.shape[0], W - sub.shape[1]:] = sub
    return win


def head_scale(cell, ref, scales=np.arange(0.80, 1.30, 0.01)):
    ious = [((m := head_mask(cell, s)) & ref).sum() / max(1, (m | ref).sum()) for s in scales]
    return float(scales[int(np.argmax(ious))])


def scale_about_feet(cell, f):
    big = cell.resize((round(CELL * f), round(CELL * f)), Image.LANCZOS)
    ox, oy = round(ANCH[0] * (1 - f)), round(ANCH[1] * (1 - f))
    new = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    new.paste(big, (ox, oy), big)
    ys, xs = np.nonzero(np.array(new)[..., 3] > 8)
    dx = (251 - xs.max()) if xs.max() > 251 else ((4 - xs.min()) if xs.min() < 4 else 0)
    if dx:
        shifted = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
        shifted.paste(new, (dx, 0), new)
        new = shifted
    return new


def edge(img):
    g = np.array(img.convert("L")).astype(float)
    al = np.array(img)[..., 3] > 8
    lap = np.abs(g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:])
    return lap[al[1:-1, 1:-1]].mean()


def sharpen(img, pct):
    """pct > 0: unsharp mask; pct < 0: soften (rows drawn with finer detail than idle), alpha kept."""
    if pct == 0:
        return img
    f = ImageFilter.GaussianBlur(-pct / 100) if pct < 0 else ImageFilter.UnsharpMask(radius=1, percent=pct, threshold=2)
    out = img.convert("RGB").filter(f).convert("RGBA")
    out.putalpha(img.getchannel("A"))
    return out


def main():
    sheet = fringe_and_despill(Image.open(RUN / "sprite-sheet-alpha.png").convert("RGBA"))
    man = json.loads((RUN / "manifest.json").read_text(encoding="utf-8"))
    rows = {k.replace("side_", "", 1): v for k, v in man["frame_layout"]["rows"].items()}
    crop = lambda c: sheet.crop((c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"]))
    cells = {n: [crop(c) for c in cs] for n, cs in rows.items()}

    cells = {n: [neutralize_lavender(c) for c in cs] for n, cs in cells.items()}
    fur_ref = np.median([fur_median(c) for c in cells["idle"]], 0)
    cells = {n: [match_fur(c, fur_ref) for c in cs] for n, cs in cells.items()}

    ref = head_mask(cells["idle"][1], 1.0)
    rel = {n: float(np.median([head_scale(c, ref) for c in cs])) for n, cs in cells.items()}
    for n in cells:
        f = SCALE_OVERRIDE.get(n, rel[n] / rel["idle"])
        if abs(f - 1) >= 0.03:
            cells[n] = [scale_about_feet(c, f) for c in cells[n]]

    row_img = lambda cs: Image.fromarray(np.hstack([np.array(c) for c in cs]))
    target = edge(row_img(cells["idle"]))
    for n in cells:
        if n == "idle":
            continue
        base = row_img(cells[n])
        pct = min(range(-80, 201, 5), key=lambda p: abs(edge(sharpen(base, p)) - target))
        cells[n] = [sharpen(c, pct) for c in cells[n]]

    # second fur pass: the soft weighting and the resampling leave a residual tint
    for _ in range(2):
        cells = {n: cs if n == "idle" else [match_fur(c, fur_ref) for c in cs] for n, cs in cells.items()}

    # attack frame 1: the raised paw's pads came out dark crimson (reads as blood); idle/wave pads are pink.
    # shortcut: fixed box for this generation of the attack row, re-check the box if the row is regenerated
    cells["attack"][1] = pink_pads(cells["attack"][1], box=(215, 160, 256, 200))

    out = Image.new("RGBA", sheet.size, (0, 0, 0, 0))
    for n, cs in rows.items():
        for c, cell in zip(cs, cells[n]):
            out.alpha_composite(cell, (c["x"], c["y"]))
    FIN.mkdir(exist_ok=True)
    out.save(FIN / "hero-teal.png")

    m = copy.deepcopy(man)
    m["frame_layout"]["rows"] = rows
    m["animation"]["rows"] = {k.replace("side_", "", 1): v for k, v in man["animation"]["rows"].items()}
    for k in ("game_input", "sprite_sheet_alpha", "atlas", "sprite_sheet"):
        if k in m:
            m[k] = "hero-teal.png"
    m.pop("sprite_sheet_alpha_report", None)
    m["source"] = "run3 via build_final.py"
    (FIN / "hero-teal.manifest.json").write_text(json.dumps(m, indent=2), encoding="utf-8")

    frames = {}
    for st, cs in rows.items():
        for i, c in enumerate(cs):
            frames[f"{st}_{i}"] = {"frame": {k: c[k] for k in ("x", "y", "w", "h")}, "rotated": False,
                                   "trimmed": False, "spriteSourceSize": {"x": 0, "y": 0, "w": c["w"], "h": c["h"]},
                                   "sourceSize": {"w": c["w"], "h": c["h"]}}
    anims = {s: {"fps": a["fps"], "loop": a["loop"], "frames": [f"{s}_{i}" for i in range(a["frames"])]}
             for s, a in m["animation"]["rows"].items()}
    (FIN / "hero-teal-phaser.json").write_text(json.dumps(
        {"frames": frames, "meta": {"app": "sprite-gen", "image": "hero-teal.png", "format": "RGBA8888",
                                    "size": {"w": out.width, "h": out.height}, "scale": "1", "animations": anims}},
        indent=2), encoding="utf-8")

    # report: every row against idle
    o = np.array(out).astype(int)
    print(f"{'row':7s} {'fur RGB':14s} {'head':6s} {'edge':5s} green-fringe clip")
    for n, cs in rows.items():
        y = cs[0]["y"]
        r = out.crop((0, y, out.width, y + CELL))
        fur = np.median([fur_median(out.crop((c['x'], c['y'], c['x'] + CELL, c['y'] + CELL))) for c in cs], 0).astype(int)
        head = np.median([head_scale(out.crop((c['x'], c['y'], c['x'] + CELL, c['y'] + CELL)), ref) for c in cs]) / rel["idle"]
        px = o[y:y + CELL][..., :3][o[y:y + CELL][..., 3] > 8]
        fringe = int(((px[:, 1] - px[:, 0] > 50) & (px[:, 1] - px[:, 2] > 50)).sum())
        clip = 0
        for c in cs:
            ys, xs = np.nonzero(o[c["y"]:c["y"] + CELL, c["x"]:c["x"] + CELL, 3] > 8)
            clip += int(xs.min() == 0 or xs.max() == CELL - 1 or ys.min() == 0)
        print(f"{n:7s} {str(list(fur)):14s} {head:5.2f}  {edge(r):5.1f} {fringe:6d}      {clip}")


if __name__ == "__main__":
    main()
    import build_standalone  # keep final/game-standalone.html in step with the new atlas
    build_standalone.main()
