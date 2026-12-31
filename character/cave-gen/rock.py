"""Painted stone for shapes.py's layouts: a flat layout came back as flat art (terrain, first try: a picket fence). Each shape is filled
with stone cut from the old cave picture (level6-gen/flareC.jpg), lit from the upper left and rounded off, with a dark line round it."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

W, H = 1280, 720
_src = np.asarray(Image.open("level6-gen/flareC.jpg").convert("RGB")).astype(float)


def _tile(box, scale=1.0):
    x0, y0, x1, y1 = box
    a = Image.fromarray(_src[y0:y1, x0:x1].astype(np.uint8)).resize((round((x1 - x0) * scale), round((y1 - y0) * scale)), Image.LANCZOS)
    a = np.asarray(a).astype(float)
    a = np.concatenate([a, a[:, ::-1]], 1); a = np.concatenate([a, a[::-1]], 0)  # mirrored: no seams
    a = np.tile(a, (H // a.shape[0] + 2, W // a.shape[1] + 2, 1))
    g = a.mean(2, keepdims=True); return np.clip(g / ndimage.gaussian_filter(g[..., 0], 24)[..., None], 0.35, 1.3)  # its cracks alone, not its light or colour


STONE = _tile((806, 328, 934, 480), 1.3)


class Canvas:
    def __init__(self):
        self.a = np.empty((H, W, 3)); self.a[:] = (255, 0, 255)

    def mask(self, pts):
        im = Image.new("L", (W * 2, H * 2)); ImageDraw.Draw(im).polygon([(x * 2, y * 2) for x, y in pts], fill=255)
        return np.asarray(im.resize((W, H), Image.LANCZOS)) / 255

    def stone(self, pts, colour, round_=26, line=4, rough=0.9, seed=0):
        """round_: px from its edge to where it is full; the light falls from the upper left"""
        m = self.mask(pts); ys, xs = np.nonzero(m)
        if not len(ys): return
        b = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; m = m[b]; on = m > 0.5  # its own box alone: quicker
        h = np.sqrt(np.clip(ndimage.distance_transform_edt(np.pad(on, 1))[1:-1, 1:-1] / round_, 0, 1)); h = ndimage.gaussian_filter(h, 3)
        gy, gx = np.gradient(h * round_ * 0.9) if min(h.shape) > 1 else (0 * h, 0 * h)
        light = np.clip(0.86 + 0.42 * (gx * 0.75 + gy * 0.65), 0.42, 1.28)[..., None]
        t = np.roll(STONE, (seed * 97, seed * 61), (0, 1))[b]
        c = np.clip(np.array(colour, float) * (1 + (t - 1) * rough) * light, 0, 255)
        c[on & ~ndimage.binary_erosion(np.pad(on, line), iterations=line)[line:-line, line:-line]] = (46, 38, 36)
        k = m[..., None]; self.a[b] = self.a[b] * (1 - k) + c * k

    def flat(self, pts, colour, line=3):
        m = self.mask(pts); on = m > 0.5; c = np.empty_like(self.a); c[:] = colour
        if line: c[on & ~ndimage.binary_erosion(on, iterations=line)] = (24, 40, 62)
        k = m[..., None]; self.a = self.a * (1 - k) + c * k

    def save(self, name): Image.fromarray(np.clip(self.a, 0, 255).astype(np.uint8)).save(f"cave-gen/{name}.png")
