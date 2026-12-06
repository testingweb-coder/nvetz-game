"""Replace the foreground (below the path) around a seam with unmirrored foreground from the same strip:
python fg.py <world.jpeg> <x0> <shift> <y_top> <out.jpeg>
The 2100 px wide span at x0 takes rows from y_top down from x0 + shift (pick a shift that stays inside one scene,
away from the mirror seam); the sides join along min-cut paths (blend.py) and the top is feathered."""
import sys

import numpy as np
from PIL import Image, ImageFilter

from blend import W, H, FEATHER, side_mask

world_p, x0, shift, y_top, out_p = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
world = Image.open(world_p).convert("RGB")
orig = np.asarray(world.crop((x0, 0, x0 + W, H)))
src = np.asarray(world.crop((x0 + shift, 0, x0 + shift + W, H)))
m = side_mask(orig, src, False) * side_mask(orig, src, True)
m *= np.clip((np.arange(H)[:, None] - y_top) / 30, 0, 1)
m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(FEATHER // 2))) / 255.0
mix = Image.fromarray((orig * (1 - m[..., None]) + src * m[..., None]).astype(np.uint8))
out = world.copy(); out.paste(mix, (x0, 0)); out.save(out_p, quality=90)
out.crop((x0 - 300, 0, x0 + W + 300, H)).save(out_p.replace(".jpeg", "-crop.jpg"), quality=85)
