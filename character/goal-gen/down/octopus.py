"""GIANT OCTOPUS DEFEATED! came with bubbles and confetti over the whole clip (goal-gen/down/3.mp4). Its plate hardly moves, so:
every frame is laid on the first guess of the plate, the middle value taken (what drifts past is gone), and that clean plate
swayed by the clip's own movement. -> final/down-3.png, final/down-3-anim.png.   python goal-gen/down/octopus.py, from character/"""
import subprocess, sys

import cv2
import numpy as np
from scipy import ndimage

sys.path.insert(0, ".")
import build_goal_plates as g
from build_pop3 import OUT_W, SHOWN_GOAL

raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "2", "-i", "goal-gen/down/3.mp4", "-vf", "fps=12", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
f = np.frombuffer(raw, np.uint8).reshape(-1, 720, 1280, 3)
yy, xx = np.mgrid[0:720, 0:1280].astype(np.float32)
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
gray = lambda a: cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)


def flow(base, frame, soft):
    d = np.clip(dis.calc(gray(base), gray(frame), None), -12, 12)
    return np.dstack([cv2.GaussianBlur(ndimage.median_filter(d[::4, ::4, i], 7), (0, 0), soft / 4).repeat(4, 0).repeat(4, 1) for i in (0, 1)]).astype(np.float32)


# the clean plate
base = np.median(f[60::2], 0).astype(np.uint8)
for soft in (10, 7, 5):
    laid = []
    for a in f[::3]:
        d = cv2.GaussianBlur(flow(base, a, soft), (0, 0), 3)
        laid.append(cv2.remap(a, xx + d[..., 0], yy + d[..., 1], cv2.INTER_CUBIC))
    base = np.median(laid, 0).astype(np.uint8)
cv2.imwrite("goal-gen/down/3-clean.png", base[..., ::-1])

# off its magenta: that is bright red + blue and reaches the frame's edge, or shows through a gap
r, gr, b = (base[..., i].astype(int) for i in range(3))
near = ndimage.binary_opening((r > 208) & (gr < 165) & (b > 125) & (r - gr > 60), iterations=2)
lab, n = ndimage.label(near)
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
size = np.bincount(lab.ravel()); deep = ndimage.mean((r > 212) & (gr < 90) & (b > 160), lab, range(n + 1))
bg = np.isin(lab, [i for i in range(1, n + 1) if i in edge or (size[i] > 25 and deep[i] > 0.6)])
bg[544:580, 370:445] = True  # a star that hung under the left buckle most of the clip
lab, n = ndimage.label(ndimage.binary_opening(~bg, iterations=3))
keep = lab == 1 + np.argmax(ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1)))
# its edge, unmixed from the magenta right behind it
w = cv2.GaussianBlur((~ndimage.binary_dilation(keep, iterations=4)).astype(np.float32), (0, 0), 9)[..., None] + 1e-4
back = cv2.GaussianBlur(base.astype(np.float32) * (~ndimage.binary_dilation(keep, iterations=4))[..., None], (0, 0), 9) / w
inner = ndimage.binary_erosion(keep, iterations=4)
alpha = np.where(inner, 1, np.clip((np.linalg.norm(base - back, axis=-1) - 25) / 85, 0, 1) * ndimage.binary_dilation(keep, iterations=1))
rgb = np.clip((base - (1 - alpha[..., None]) * back) / np.maximum(alpha, 0.1)[..., None], 0, 255)
plate = np.dstack([rgb, alpha * 255]).astype(np.uint8)
ys, xs = np.nonzero(alpha > 0.05); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
still = g.bk.fit(g.bk.Image.fromarray(plate[y0:y1, x0:x1], "RGBA"), 470 * g.R, 290 * g.R)
g.bk.save(still, "down-3.png")

# the sway: the clip's movement, evened out over time, on the clean plate
moves = [flow(base, a, 14) for a in f[:SHOWN_GOAL + 4]]
solid = cv2.GaussianBlur(ndimage.binary_dilation(keep, iterations=14).astype(np.float32), (0, 0), 5)[..., None]
pre = plate.astype(np.float32); pre[..., :3] *= pre[..., 3:] / 255
k = OUT_W / (x1 - x0); ch = round((y1 - y0) * k); pad = 8; W, H = OUT_W + 2 * pad, ch + 2 * pad
cells = []
for i in range(SHOWN_GOAL):
    d = np.median(moves[max(0, i - 2):i + 3], 0) * solid
    a = cv2.remap(pre, xx - d[..., 0], yy - d[..., 1], cv2.INTER_CUBIC)  # shortcut: the flow's own inverse, fine for these 8 px
    big = cv2.warpAffine(a, np.float32([[2 * k, 0, (pad / k - x0) * 2 * k], [0, 2 * k, (pad / k - y0) * 2 * k]]), (2 * W, 2 * H), flags=cv2.INTER_LINEAR)
    c = np.clip(cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA), 0, 255)
    c[..., :3] = np.clip(c[..., :3] * 255 / np.maximum(c[..., 3:], 1), 0, 255)
    cells.append(c.astype(np.uint8))
sheet = np.zeros((H * -(-len(cells) // 4), W * 4, 4), np.uint8)
for i, c in enumerate(cells): sheet[i // 4 * H:i // 4 * H + H, i % 4 * W:i % 4 * W + W] = c
g.bk.Image.fromarray(sheet, "RGBA").save("final/down-3-anim.png", optimize=True)
print(f'"down-3": [{W}, {H}], {len(cells)} frames; moved up to {max(np.abs(m).max() for m in moves):.1f} px')
