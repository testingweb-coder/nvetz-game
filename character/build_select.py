"""Build the character-select assets:
  final/select-panel.png   the gold-framed panel from the generated mock-up ("select character/Fantasy RPG Character
                           Selection Screen.png"), characters and pedestals painted out (an empty panel to rotate them
                           over); cropped to CROP, the village around it made transparent so the game can size it freely
  final/select-<name>.png  each character, keyed off the magenta background of its own generated picture
                           ("select character/gen/gen-<name>.png": no glow, no pedestal), trimmed and sized to HEIGHT
game.html stands each character on its pedestal by its feet: if a picture changes, update the origins in buildSelect()
(printed here). The pedestals and the glow are drawn in game.html. Run build_standalone.py afterwards to embed them.
Needs numpy, scipy and Pillow.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent / "select character" / "Fantasy RPG Character Selection Screen.png"
GEN = ROOT.parent / "select character" / "gen"
FIN = ROOT / "final"
HEIGHT = {"bear": 300, "cat": 330, "crow": 300}  # character height in mock-up pixels, as drawn in the mock-up

# characters with their pedestals and glow, painted out of the panel: (left, top, right, bottom) in mock-up pixels (1672x941)
CHARS = {
    "bear": (330, 285, 652, 628),
    "cat":  (640, 192, 1032, 640),
    "crow": (1018, 285, 1340, 628),
}


PANEL = (255, 185, 1415, 655)                          # inner panel area the characters sit in
ARROWS = [(262, 388, 342, 472), (1330, 388, 1410, 472)]  # kept out of the background fit
FRAME = (227, 53, 1444, 864)   # outer edge of the panel's dark border (rounded corners, radius 32)
DIAMONDS = [[(835, 20), (868, 54), (835, 88), (802, 54)], [(835, 896), (864, 863), (835, 830), (806, 863)]]  # top/bottom gems
CROP = (220, 18, 1452, 898)    # game.html centres the panel on the middle of this box


def key_magenta(path):
    """RGBA from a picture on flat magenta: opacity from the distance to magenta, magenta spill taken out of the edges."""
    img = np.asarray(Image.open(path).convert("RGB"), np.float32)
    d = np.linalg.norm(img - (255, 0, 255), axis=-1)
    a = np.clip((d - 70) / 90, 0, 1)
    spill = np.clip(np.minimum(img[..., 0], img[..., 2]) - img[..., 1], 0, None) * (1 - a)  # only where see-through
    img[..., 0] -= spill
    img[..., 2] -= spill
    return np.dstack([np.clip(img, 0, 255), a * 255]).astype(np.uint8)


def fit_background(img, skip):
    """Smooth panel colour: a quadratic surface in x, y per channel, fitted to the panel pixels not in skip."""
    l, t, r, b = PANEL
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]].astype(np.float32)
    u, v = (xx - 836) / 836, (yy - 470) / 470
    basis = np.stack([np.ones_like(u), u, v, u * u, u * v, v * v], -1)
    use = np.zeros(skip.shape, bool)
    use[t:b, l:r] = True
    use &= ~skip
    coef, *_ = np.linalg.lstsq(basis[use], img[use], rcond=None)
    return basis @ coef


def main():
    img = np.asarray(Image.open(SRC).convert("RGB"), np.float32)
    h, w = img.shape[:2]
    hole = np.zeros((h, w), bool)
    skip = np.zeros((h, w), bool)  # holes grown a little so the glow around them stays out of the fit, plus the arrows
    for l, t, r, b in CHARS.values():
        hole[t:b, l:r] = True
        skip[max(t - 30, 0):b + 30, l - 30:r + 30] = True
    for l, t, r, b in ARROWS:
        skip[t:b, l:r] = True
    bg = fit_background(img, skip)

    for name in CHARS:
        rgba = key_magenta(GEN / f"gen-{name}.png")
        ys, xs = np.nonzero(rgba[..., 3] > 128)
        t, b, l, r = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        rgba = rgba[t:b, l:r]
        # feet: the middle of the solid pixels in the bottom 6% of the figure
        feet = np.nonzero(rgba[int((b - t) * 0.94):, :, 3] > 128)[1].mean()
        k = HEIGHT[name] / (b - t)
        out = Image.fromarray(rgba, "RGBA").resize((round((r - l) * k), HEIGHT[name]), Image.LANCZOS)
        out.save(FIN / f"select-{name}.png", optimize=True)
        print(f"{name}: origin {feet / (r - l):.3f}, 1  size {out.size}")

    # empty panel: the fitted colour inside the holes, blended into the real pixels over a soft edge
    k = np.clip(gaussian_filter(hole.astype(np.float32), 8) * 1.6, 0, 1)[..., None]
    k = np.where(hole[..., None], 1.0, k)
    panel = Image.fromarray(np.clip(img * (1 - k) + bg * k, 0, 255).astype(np.uint8))
    # keep only the framed panel and its two gems
    mask = Image.new("L", panel.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle(FRAME, radius=32, fill=255)
    for gem in DIAMONDS:
        draw.polygon(gem, fill=255)
    panel.putalpha(mask.filter(ImageFilter.GaussianBlur(0.8)))
    panel.crop(CROP).save(FIN / "select-panel.png", optimize=True)
    print("wrote select-panel.png, select-{bear,cat,crow}.png")


if __name__ == "__main__":
    main()
