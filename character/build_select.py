"""Build the character-select assets:
  final/select-panel.png   the gold-framed panel, empty: "select character/gen/gen-panel.png", the mock-up ("select
                           character/Fantasy RPG Character Selection Screen.png") regenerated without its characters,
                           pedestals, glow and title (game.html writes the title as text, so it stays sharp), scaled back onto the mock-up's pixels; cropped to CROP, the village
                           around it made transparent so the game can size it freely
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
from scipy.ndimage import binary_dilation, gaussian_filter, grey_erosion, label

ROOT = Path(__file__).resolve().parent
FIN = ROOT / "final"
GEN = ROOT.parent / "select character" / "gen"
# gen-panel.png scaled to 1672x941 is a little taller than the mock-up it was made from: squash it by this and move it
# this many px down to land its frame on the mock-up's (frame lines measured at y 56.5/865 against 57/859)
PANEL_SQUASH = 0.992
PANEL_SHIFT = 1
# name: (picture on a flat background, keyer, height in mock-up pixels, locked); carousel order left, middle, right
# nb21-*.png: Nano Banana 2.1 redraws (gen_ai_era.py) of the earlier pictures, on magenta
FIGURES = {
    "capybara": (GEN / "nb21-capybara.png", "magenta", 310, True),
    "cat": (ROOT / "mochi-nb21" / "A.png", "magenta", 330, False),  # the in-game Mochi itself, idle_0 (CUT_OUT)
    "bird": (GEN / "nb21-bird.png", "magenta", 300, True),
}
# figures cut from a bigger sheet: (left, top, right, bottom) as shares of it. A.png's first cell is idle_0
CUT_OUT = {"cat": (0, 0, 1 / 4, 1 / 3)}
# the gold padlock in a gold diamond on gen-bear.png (the old locked bear): diamond centre and half-diagonal
BADGE = ((637, 720), 155)

FRAME = (227, 53, 1444, 864)   # outer edge of the panel's dark border (rounded corners, radius 32)
DIAMONDS = [[(835, 20), (868, 54), (835, 88), (802, 54)], [(835, 896), (864, 863), (835, 830), (806, 863)]]  # top/bottom gems
ARROWS = [(301, 430, 1), (1369, 430, -1)]  # arrow diamonds on gen-panel.png at 1672x941: centre, side facing inward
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


def key_magenta_trim(path):
    """key_magenta, then 2 px off the edge: Nano Banana's outlines keep a purple tint there."""
    rgba = key_magenta(path)
    rgba[..., 3] = grey_erosion(rgba[..., 3], size=5)
    return rgba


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
    """Locked look: the figure filled dark charcoal with only a faint trace of its shading, a light grey rim round the
    outside, and the padlock badge on its middle."""
    img = rgba[..., :3].astype(np.float32)
    a = rgba[..., 3].astype(np.float32) / 255
    lum = img @ np.array([0.299, 0.587, 0.114], np.float32) / 255
    col = np.array([42, 45, 51], np.float32) + (lum[..., None] - 0.5) * 24
    rim_w = max(3, round(rgba.shape[0] * 0.005))
    rim = binary_dilation(a > 0.5, iterations=rim_w)
    rim_a = gaussian_filter(rim.astype(np.float32), 1)
    out_a = np.maximum(a, rim_a)
    out_col = np.where(a[..., None] > 0.5, col, np.array([112, 116, 124], np.float32))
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


def main():
    badge = padlock_badge()
    for name, (path, keyer, height, locked) in FIGURES.items():
        rgba = key_magenta_trim(path) if keyer == "magenta" else key_white(path)
        if name in CUT_OUT:
            h, w = rgba.shape[:2]
            l, t, r, b = CUT_OUT[name]
            rgba = rgba[round(t * h):round(b * h), round(l * w):round(r * w)]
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

    # empty panel, on the mock-up's pixel grid (FRAME, CROP and game.html's positions are in it)
    # nb21-panel.png: Nano Banana 2.1 redraw of gen-panel.png, lands on the same pixels (no new offsets needed)
    gen = Image.open(GEN / "nb21-panel.png").convert("RGB").resize((1672, 941), Image.LANCZOS)
    # the arrow buttons' inner halves came out a faded grey: mirror the gold outer half of each ring over them
    g = np.asarray(gen).copy()
    yy, xx = np.mgrid[:g.shape[0], :g.shape[1]]
    for cx, cy, inner in ARROWS:
        d = np.abs(xx - cx) + np.abs(yy - cy)
        ring = (d > 21) & (d < 40) & (np.sign(xx - cx) == inner)
        g[ring] = g[yy[ring], 2 * cx - xx[ring]]
    gen = Image.fromarray(g).resize((1672, round(941 * PANEL_SQUASH)), Image.LANCZOS)
    panel = Image.new("RGB", (1672, 941))
    panel.paste(gen, (0, PANEL_SHIFT))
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
