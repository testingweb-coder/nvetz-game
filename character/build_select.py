"""Build the character-select assets:
  final/select-panel.png   the gold-framed panel from the generated mock-up ("select character/Fantasy RPG Character
                           Selection Screen.png"), characters and pedestals painted out (an empty panel to rotate them
                           over); cropped to CROP, the village around it made transparent so the game can size it freely
  final/select-<name>.png  each character in FIGURES, keyed off the flat background of its own picture (no glow, no
                           pedestal), trimmed and sized to its height; a locked one is turned into a dark
                           silhouette with a light rim and the gold padlock badge from gen-bear.png on its chest
game.html stands each character on its pedestal by its feet: if a picture changes, update the origins in buildSelect()
(printed here). The pedestals and the glow are drawn in game.html. Run build_standalone.py afterwards to embed them.
Needs numpy, scipy and Pillow.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import binary_dilation, gaussian_filter, label

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent / "select character" / "Fantasy RPG Character Selection Screen.png"
FIN = ROOT / "final"
GEN = ROOT.parent / "select character" / "gen"
# name: (picture on a flat background, keyer, height in mock-up pixels, locked); carousel order left, middle, right
FIGURES = {
    "capybara": (ROOT / "Chibi Capybara Explorer with Crystal Staff.png", "white", 310, True),
    "cat": (GEN / "gen-cat.png", "magenta", 330, False),
    "bird": (ROOT / "Floral Archer Bird Ranger.png", "white", 300, True),
}
# the gold padlock in a gold diamond on gen-bear.png (the old locked bear): diamond centre and half-diagonal
BADGE = ((637, 720), 155)

# the mock-up's characters with their pedestals and glow, painted out of the panel: (left, top, right, bottom) in
# mock-up pixels (1672x941)
HOLES = [(330, 285, 652, 628), (640, 192, 1032, 640), (1018, 285, 1340, 628)]


PANEL = (255, 185, 1415, 655)                          # inner panel area the characters sit in
ARROWS = [(262, 388, 342, 472), (1330, 388, 1410, 472)]  # kept out of the background fit
FRAME = (227, 53, 1444, 864)   # outer edge of the panel's dark border (rounded corners, radius 32)
DIAMONDS = [[(835, 20), (868, 54), (835, 88), (802, 54)], [(835, 896), (864, 863), (835, 830), (806, 863)]]  # top/bottom gems
CROP = (220, 18, 1452, 898)    # game.html centres the panel on the middle of this box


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


def padlock_badge():
    """The gold padlock badge cut out of gen-bear.png: its diamond plus the shackle that pokes above it."""
    img = np.asarray(Image.open(GEN / "gen-bear.png").convert("RGB"))
    (cx, cy), r = BADGE
    shape = Image.new("L", (img.shape[1], img.shape[0]), 0)
    ImageDraw.Draw(shape).polygon([(cx, cy - r - 4), (cx + r + 4, cy), (cx, cy + r + 4), (cx - r - 4, cy)], fill=255)
    gold = (img[..., 0] > 150) & (img[..., 1] > 100) & (img[..., 2] < 110) & (img[..., 0].astype(int) - img[..., 2] > 80)
    mask = np.asarray(shape) > 0
    mask |= binary_dilation(gold, iterations=6) & (np.abs(np.arange(img.shape[1]) - cx) < r)[None, :]
    a = gaussian_filter(mask.astype(np.float32), 0.8) * 255
    box = (slice(cy - r - 10, cy + r + 10), slice(cx - r - 10, cx + r + 10))
    return Image.fromarray(np.dstack([img, a]).astype(np.uint8)[box], "RGBA")


def lock(rgba, badge):
    """Locked look, like the generated bear: the figure filled dark charcoal, its dark line art redrawn in light grey so
    the shapes still read (a staff's crystal and knot, a bow), a light grey rim round the outside, and the padlock badge
    on its middle."""
    img = rgba[..., :3].astype(np.float32)
    a = rgba[..., 3].astype(np.float32) / 255
    lum = img @ np.array([0.299, 0.587, 0.114], np.float32) / 255
    fill, line_grey = np.array([42, 45, 51], np.float32), np.array([112, 116, 124], np.float32)
    line = np.clip((0.33 - lum) / 0.18, 0, 1)[..., None] * 0.75  # the picture's dark outlines
    col = fill + (lum[..., None] - 0.5) * 16 + line * (line_grey - fill)
    rim_w = max(3, round(rgba.shape[0] * 0.005))
    rim = binary_dilation(a > 0.5, iterations=rim_w)
    rim_a = gaussian_filter(rim.astype(np.float32), 1)
    out_a = np.maximum(a, rim_a)
    out_col = np.where(a[..., None] > 0.5, col, line_grey)
    out = Image.fromarray(np.dstack([np.clip(out_col, 0, 255), out_a * 255]).astype(np.uint8), "RGBA")
    ys, xs = np.nonzero(a > 0.5)
    w = xs.max() - xs.min()
    b = badge.resize((round(w * 0.32), round(w * 0.32)), Image.LANCZOS)
    out.alpha_composite(b, (round(xs.mean() - b.width / 2), round(ys.mean() - b.height / 2)))
    return np.asarray(out)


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
    for l, t, r, b in HOLES:
        hole[t:b, l:r] = True
        skip[max(t - 30, 0):b + 30, l - 30:r + 30] = True
    for l, t, r, b in ARROWS:
        skip[t:b, l:r] = True
    bg = fit_background(img, skip)

    badge = padlock_badge()
    for name, (path, keyer, height, locked) in FIGURES.items():
        rgba = key_magenta(path) if keyer == "magenta" else key_white(path)
        if locked:
            rgba = lock(rgba, badge)
        ys, xs = np.nonzero(rgba[..., 3] > 128)
        t, b, l, r = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        rgba = rgba[t:b, l:r]
        # feet: the middle of the solid pixels in the bottom 6% of the figure
        feet = np.nonzero(rgba[int((b - t) * 0.94):, :, 3] > 128)[1].mean()
        k = height / (b - t)
        out = Image.fromarray(rgba, "RGBA").resize((round((r - l) * k), height), Image.LANCZOS)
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
    print("wrote select-panel.png, select-{" + ",".join(FIGURES) + "}.png")


if __name__ == "__main__":
    main()
