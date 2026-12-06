"""Build the level-select pictures from Nano Banana 2.1 art on magenta (level-ui-gen/, made with gen_ai_era.py, the
character-select panel as style reference):
  final/level-panel.png        the empty gold-framed panel, cut to its frame
  final/level-tile-open.png    open level tile (teal stone, gold rim)
  final/level-tile-locked.png  locked level tile (grey slate)
  final/level-tile-on.png      chosen tile (gold rim and glow): scaled like the open one, so its stone lines up
game.html draws them at TILE px (the stone's width) and writes numbers, padlocks and stars over them.

    python build_levels.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from build_select import key_magenta_trim

ROOT = Path(__file__).resolve().parent
GEN = ROOT / "level-ui-gen"
FIN = ROOT / "final"
PANEL_W = 1200  # px saved; game.html draws it 540 wide, so phones' sharp canvas has detail to spare
TILE = 204      # px of the stone's width saved (game.html: 68, at 3x)


def trim(rgba):
    ys, xs = np.nonzero(rgba[..., 3] > 8)
    return rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def main():
    panel = Image.fromarray(trim(key_magenta_trim(GEN / "panel-new-2.png")), "RGBA")
    panel = panel.resize((PANEL_W, round(panel.height * PANEL_W / panel.width)), Image.LANCZOS)
    panel.save(FIN / "level-panel.png", optimize=True)
    print("level-panel.png", panel.size, f"ratio {panel.height / panel.width:.4f}")

    sheet = key_magenta_trim(GEN / "tiles.png")
    lab, n = ndimage.label(sheet[..., 3] > 128)
    sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    big = sorted(np.argsort(sizes)[-3:] + 1, key=lambda i: ndimage.find_objects(lab)[i - 1][1].start)
    assert len(big) == 3, "expected three tiles"
    # each tile: its solid stone box, then the box widened to take in the soft glow (the chosen tile's)
    tiles = []
    for i in big:
        sy, sx = ndimage.find_objects(lab)[i - 1]
        m = 0
        a = sheet[..., 3]
        while sx.start - m > 0 and a[sy.start:sy.stop, sx.start - m - 1].max() > 8 and m < 200:
            m += 1
        box = (slice(max(sy.start - m, 0), sy.stop + m), slice(max(sx.start - m, 0), sx.stop + m))
        tiles.append((sheet[box], sx.stop - sx.start))
    s = TILE / tiles[0][1]  # the open tile's stone width sets the scale for all three
    for name, (rgba, _) in zip(["open", "locked", "on"], tiles):
        if name == "on":  # the glow was drawn over magenta and keys out pink: make its see-through part warm gold
            rgba = rgba.copy()
            r, g, b = (rgba[..., k].astype(int) for k in range(3))
            pink = (rgba[..., 3] < 230) | ((r > 150) & (b > g - 25))  # teal stone has low red, gold has b well under g
            rgba[pink, :3] = (255, 196, 80)
        im = Image.fromarray(rgba, "RGBA")
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        im.save(FIN / f"level-tile-{name}.png", optimize=True)
        print(f"level-tile-{name}.png", im.size)


if __name__ == "__main__":
    main()
