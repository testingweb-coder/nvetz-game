"""Mochi's fire burns teal: the generated orange fire (KZMart, Nexabot) with its reds, oranges and yellows moved to teal.
Used by build_fx.py, build_pad.py, build_powerups.py, build_rooms.py and build_pop3.py."""
import numpy as np
from PIL import Image, ImageDraw

# hue of the fire (degrees: red, orange, yellow) -> its new colour at full strength
STOPS = [0, 30, 60], np.array([[0, 112, 122], [0, 196, 190], [120, 255, 238]], float)


def teal(a, gold=None):
    """a: RGB or RGBA, any number type. gold: a mask where gold stays gold (a rim, letters, a paw) and only the reds turn"""
    c = np.asarray(a)[..., :3].astype(float)
    hi, lo = c.max(-1), c.min(-1)
    span = np.maximum(hi - lo, 1e-6)
    hue = np.where(hi == c[..., 0], (c[..., 1] - c[..., 2]) / span * 60, 999)  # a colour with no red on top is not fire
    sat = (hi - lo) / np.maximum(hi, 1)
    new = np.stack([np.interp(hue, STOPS[0], STOPS[1][:, i]) for i in range(3)], -1)
    new = (new * sat[..., None] + 255 * (1 - sat[..., None])) * hi[..., None] / 255
    w = np.clip((sat - np.where(hue < 25, 0.03, 0.12)) / 0.15, 0, 1) * (hue < 75) * (hue > -30)
    if gold is not None:
        w = w * np.where(gold, np.clip((20 - hue) / 5, 0, 1), 1)  # only its dark red outline
    out = np.array(a, copy=True)
    out[..., :3] = np.clip(c + (new - c) * w[..., None], 0, 255)
    return out


def disc(shape, x, y, r):
    yy, xx = np.mgrid[:shape[0], :shape[1]]
    return (xx - x) ** 2 + (yy - y) ** 2 < r * r


def coin(shape, x, y, r):
    """the gold of the paw coin of radius r at x, y: its rim and the paw's own shape, not the glass round it"""
    k = 4  # drawn 4x and shrunk
    m = Image.new("L", (shape[1] * k, shape[0] * k))
    d, at = ImageDraw.Draw(m), lambda px, py: ((x + px * r) * k, (y + py * r) * k)
    for dx, dy, tilt in ((-0.165, -0.303, -6), (0.163, -0.303, 6), (-0.395, -0.058, -20), (0.39, -0.06, 20)):  # toes
        c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
        d.polygon([at(dx + 0.125 * np.cos(a) * c - 0.19 * np.sin(a) * s, dy + 0.125 * np.cos(a) * s + 0.19 * np.sin(a) * c) for a in np.linspace(0, 6.28, 40)], fill=255)
    d.polygon([at(*p) for p in ((0, -0.07), (0.09, -0.045), (0.16, 0.04), (0.22, 0.12), (0.33, 0.22), (0.38, 0.32), (0.37, 0.43), (0.3, 0.505), (0.2, 0.51), (0.08, 0.485), (0, 0.48),
                                (-0.08, 0.485), (-0.2, 0.51), (-0.3, 0.505), (-0.38, 0.43), (-0.39, 0.32), (-0.33, 0.22), (-0.22, 0.12), (-0.15, 0.04), (-0.09, -0.045))], fill=255)
    paw = np.asarray(m.resize((shape[1], shape[0]), Image.LANCZOS)) > 127
    return paw | disc(shape, x, y, r) & ~disc(shape, x, y, r * 0.75)


def fire_plate(a):
    """a keyed frame of the FIRE PAW! clip (pop3/clip-item-fire.mp4, 1280x720): its coin's gold and its letters stay"""
    gold = coin(a.shape, 243, 416, 113)
    gold[324:530, 418:1060] = True
    return teal(a, gold)
