"""Build final/pad-stick.png: the phone joystick, made of the same generated buttons as pad.png (run build_pad.py's sheet,
pad-gen/gen-pad.jpg) so the two match. Two frames, CELL px each (game.html drawStick):
0 the base: the gold rim round a dark see-through well, an arrow head to each way it works (up does nothing)
1 the knob: a button with Mochi's paw on it, KNOB px across, over its own soft shadow

    python build_stick.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import binary_dilation, gaussian_filter, label, find_objects

ROOT = Path(__file__).resolve().parent
CELL, KNOB, K = 288, 236, 4  # K: shapes are drawn this much larger, then shrunk, for smooth edges


def buttons():
    """The sheet's eight buttons, CELL px each, (8, CELL, CELL, 3)."""
    sheet = Image.open(ROOT / "pad-gen" / "gen-pad.jpg").convert("RGB")
    lab, _ = label(np.asarray(sheet).min(axis=2) < 200)
    boxes = [(s[1].start, s[0].start, s[1].stop, s[0].stop) for s in find_objects(lab) if s[0].stop - s[0].start > 200]
    assert len(boxes) == 8, f"found {len(boxes)} buttons, not 8"
    return np.stack([np.asarray(sheet.crop(b).resize((CELL, CELL), Image.LANCZOS)) for b in boxes]).astype(np.float32)


def shape(draw):
    im = Image.new("L", (CELL * K, CELL * K), 0)
    draw(ImageDraw.Draw(im))
    return im.resize((CELL, CELL), Image.LANCZOS)


def icon(im, mask):
    """mask in the buttons' own cream, with their orange glow."""
    flat = lambda rgb, a: Image.merge("RGBA", [Image.new("L", im.size, v) for v in rgb] + [a])  # noqa: E731
    im.alpha_composite(flat((255, 160, 70), mask.filter(ImageFilter.GaussianBlur(7))))
    im.alpha_composite(flat((255, 250, 232), mask))


def main():
    btns = buttons()
    disc = shape(lambda d: d.ellipse((0, 0, CELL * K - 1, CELL * K - 1), fill=255))
    yy, xx = (np.mgrid[:CELL, :CELL] - (CELL - 1) / 2) / (CELL / 2)
    r = np.hypot(xx, yy)
    # the icons are the brightest thing on the glass: the second darkest button at each pixel is mostly plain glass
    plain = np.take_along_axis(btns, np.argsort(btns.sum(axis=-1), axis=0)[1][None, ..., None], axis=0)[0]
    # what icon is left in the middle: a smooth surface through the clean glass round it (it is teal: little red)
    clean = (r < 0.72) & ~binary_dilation(plain[..., 0] > 70, iterations=12)
    terms = np.stack([xx ** p * yy ** q for p in range(5) for q in range(5 - p)], axis=-1)
    glass = terms @ np.linalg.lstsq(terms[clean], plain[clean], rcond=None)[0]
    shine = (r > 0.45) & (yy < -0.2) & (xx < -0.1)  # the glint at the top left stays
    w = gaussian_filter(((r < 0.62) & ~shine).astype(np.float32), 5)[..., None]
    knob = Image.fromarray((plain * (1 - w) + glass * w).clip(0, 255).astype(np.uint8)).convert("RGBA")
    knob.putalpha(disc)

    def paw(d):
        c = CELL * K / 2
        for x, y, rx, ry in ((0, 0.15, 0.22, 0.17), (-0.13, 0.23, 0.1, 0.09), (0.13, 0.23, 0.1, 0.09),  # the pad
                             (-0.29, -0.06, 0.082, 0.112), (-0.105, -0.2, 0.09, 0.125), (0.105, -0.2, 0.09, 0.125), (0.29, -0.06, 0.082, 0.112)):
            d.ellipse((c + (x - rx) * c, c + (y - ry) * c, c + (x + rx) * c, c + (y + ry) * c), fill=255)
    icon(knob, shape(paw))

    rim = np.clip((r - 0.755) / 0.02, 0, 1)[..., None]
    well = np.array([5, 28, 34]) + 26 * (r[..., None] ** 2)  # a little lighter toward the rim: hollow
    base = Image.fromarray((plain * rim + well * (1 - rim)).clip(0, 255).astype(np.uint8)).convert("RGBA")
    base.putalpha(Image.fromarray((np.asarray(disc) * (0.62 + 0.38 * rim[..., 0])).astype(np.uint8)))

    def arrows(d):
        c = CELL * K / 2
        for ux, uy in ((-1, 0), (1, 0), (0, 1)):
            at = lambda out, side: (c + (ux * out - uy * side) * c, c + (uy * out + ux * side) * c)  # noqa: E731
            d.polygon([at(0.7, 0), at(0.6, -0.085), at(0.6, 0.085)], fill=255)
    icon(base, shape(arrows))

    top = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    m = (CELL - KNOB) // 2
    shadow = Image.new("L", (CELL, CELL), 0)
    ImageDraw.Draw(shadow).ellipse((m, m + 12, m + KNOB, m + 12 + KNOB), fill=150)
    top.putalpha(shadow.filter(ImageFilter.GaussianBlur(7)))
    top.alpha_composite(knob.resize((KNOB, KNOB), Image.LANCZOS), (m, m))

    out = Image.new("RGBA", (CELL * 2, CELL))
    out.paste(base, (0, 0)); out.paste(top, (CELL, 0))
    out.save(ROOT / "final" / "pad-stick.png", optimize=True)
    print("wrote final/pad-stick.png", out.size)


if __name__ == "__main__":
    main()
