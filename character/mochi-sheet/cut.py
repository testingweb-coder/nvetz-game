"""Cut a 4x2 ms-flare sheet on magenta (mochi-sheet/<name>.png) into frames: keyed (build_select.key_magenta), the
biggest blob kept, feet on one line and head centre on one x so the cat does not slide between frames.
Writes mochi-sheet/<name>-frames/NN.png (all one canvas size) and a preview GIF.

    python mochi-sheet/cut.py walk2
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from build_select import key_magenta

D = Path(__file__).resolve().parent
name = sys.argv[1]
img = key_magenta(D / f"{name}.png")
img[..., 3] = ndimage.grey_erosion(img[..., 3], size=5)  # edge pixels keep a purple tint
h, w = img.shape[:2]
cuts = []
for r in range(2):
    for q in range(4):
        c = img[r * h // 2:(r + 1) * h // 2, q * w // 4:(q + 1) * w // 4].copy()
        lab, n = ndimage.label(c[..., 3] > 128)
        big = 1 + int(np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))))
        keep = ndimage.binary_dilation(lab == big, iterations=6)
        c[..., 3] = np.where(keep, c[..., 3], 0)
        ys, xs = np.nonzero(c[..., 3] > 128)
        top, bot = ys.min(), ys.max()
        head = c[top:top + (bot - top) * 3 // 10, :, 3] > 128  # top 30%: ears and head
        hx = np.nonzero(head)[1].mean()
        cuts.append((c, bot, hx))
W, H = 760, 700
out = D / f"{name}-frames"; out.mkdir(exist_ok=True)
frames = []
for i, (c, bot, hx) in enumerate(cuts):
    can = Image.new("RGBA", (W, H))
    can.alpha_composite(Image.fromarray(c), (int(round(W / 2 - hx)), int(H - 20 - bot)))
    can.save(out / f"{i:02d}.png"); frames.append(can)
bg = Image.new("RGBA", (W, H), (120, 190, 90, 255))
gif = [Image.alpha_composite(bg, f).convert("RGB").resize((W // 2, H // 2)) for f in frames]
gif[0].save(D / f"{name}.gif", save_all=True, append_images=gif[1:], duration=110, loop=0)
print(len(frames), "frames ->", out)
