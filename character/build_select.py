"""Build the character-select assets from the generated mock-up ("select character/Fantasy RPG Character Selection Screen.png"):
  final/select-panel.png   the gold-framed panel alone, characters painted out (an empty panel to rotate them over);
                           cropped to CROP, the village around it made transparent so the game can size it freely
  final/select-<name>.png  each character with its pedestal, cut out with feathered edges
game.html lines each cut-out up on its pedestal centre: if CHARS changes, update the origins in buildSelect() (printed here).
Run build_standalone.py afterwards to embed them. Needs numpy, scipy and Pillow.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent / "select character" / "Fantasy RPG Character Selection Screen.png"
FIN = ROOT / "final"
FEATHER = 24  # px of soft edge on each cut-out

# name: (box left, top, right, bottom), pedestal centre; all in mock-up pixels (1672x941)
CHARS = {
    "bear": ((330, 285, 652, 628), (487, 575)),
    "cat":  ((640, 192, 1032, 640), (835, 585)),
    "crow": ((1018, 285, 1340, 628), (1180, 575)),
}


PANEL = (255, 185, 1415, 655)                          # inner panel area the characters sit in
ARROWS = [(262, 388, 342, 472), (1330, 388, 1410, 472)]  # kept out of the background fit
FRAME = (227, 53, 1444, 864)   # outer edge of the panel's dark border (rounded corners, radius 32)
DIAMONDS = [[(835, 20), (868, 54), (835, 88), (802, 54)], [(835, 896), (864, 863), (835, 830), (806, 863)]]  # top/bottom gems
CROP = (220, 18, 1452, 898)    # game.html centres the panel on the middle of this box


def box_alpha(shape, box, feather):
    """1 inside the box shrunk by feather, fading to 0 at its edge."""
    a = np.zeros(shape, np.float32)
    l, t, r, b = box
    a[t + feather:b - feather, l + feather:r - feather] = 1
    return np.clip(gaussian_filter(a, feather / 2), 0, 1)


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
    for (l, t, r, b), _ in CHARS.values():
        hole[t:b, l:r] = True
        skip[max(t - 30, 0):b + 30, l - 30:r + 30] = True
    for l, t, r, b in ARROWS:
        skip[t:b, l:r] = True
    bg = fit_background(img, skip)

    for name, (box, (px, py)) in CHARS.items():
        l, t, r, b = box
        pix, back = img[t:b, l:r], bg[t:b, l:r]
        # opacity from how far each pixel is from the panel colour, softened at the box edge; colour un-mixed from the
        # panel so the cut-out composited over the panel gives back the original pixel
        d = np.linalg.norm(pix - back, axis=-1)
        a = np.clip((d - 12) / 20, 0, 1) * box_alpha((h, w), box, FEATHER)[t:b, l:r]
        col = np.where(a[..., None] > 0.02, back + (pix - back) / np.maximum(a, 0.02)[..., None], pix)
        rgba = np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8)
        Image.fromarray(rgba, "RGBA").save(FIN / f"select-{name}.png", optimize=True)
        print(f"{name}: origin {(px - l) / (r - l):.3f}, {(py - t) / (b - t):.3f}")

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
