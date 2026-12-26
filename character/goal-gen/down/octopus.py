"""GIANT OCTOPUS DEFEATED! came with bubbles and confetti over the whole clip (goal-gen/down/3.mp4). So: the one frame where
they miss the plate but for a bubble on an eye, that eye from a frame a little later, cut out along its own dark outline (the
octopus is too near the magenta to go by colour). The clip's own movement can't be read through the confetti, so the head,
arms, tongue and pennant sway by turns of their own here; the board and its letters stay still.
-> final/down-3.png, final/down-3-anim.png.   python goal-gen/down/octopus.py, from character/"""
import subprocess, sys

import cv2
import numpy as np
from scipy import ndimage

sys.path.insert(0, ".")
import build_goal_plates as g
from build_pop3 import OUT_W, SHOWN_GOAL

Z = 3  # cut at three times the clip's size, for smooth edges
frame = lambda s: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(s), "-i", "goal-gen/down/3.mp4", "-frames:v", "1",
                                                "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout, np.uint8).reshape(720, 1280, 3)

# the clean plate: 3.5 s in, its left eye from 3.9 s (the head has moved by a pixel or so in between)
base, late = frame(3.5), frame(3.9)
box = np.s_[180:250, 460:575]  # the cheek under the eye, clear of the bubble in both
(dx, dy), _ = cv2.phaseCorrelate(*(cv2.cvtColor(a[box], cv2.COLOR_RGB2GRAY).astype(np.float32) for a in (base, late)))
late = cv2.warpAffine(late, np.float32([[1, 0, -dx], [0, 1, -dy]]), (1280, 720), flags=cv2.INTER_CUBIC)
eye = np.zeros((720, 1280), np.float32); cv2.circle(eye, (540, 156), 24, 1, -1); eye = cv2.GaussianBlur(eye, (0, 0), 3)[..., None]
base = np.clip(base * (1 - eye) + late * eye, 0, 255).astype(np.uint8)
base = cv2.resize(base, None, fx=Z, fy=Z, interpolation=cv2.INTER_LANCZOS4)

# off its background: what the frame's edge reaches without crossing the dark outline, and the magenta that shows through a gap
r, gr, b = (base[..., i].astype(int) for i in range(3))
lab, n = ndimage.label(cv2.morphologyEx((base.max(-1) > 135).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)))
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
size = np.bincount(lab.ravel()); deep = ndimage.mean((r > 200) & (gr < 100) & (b > 140), lab, range(n + 1))
bg = np.isin(lab, [i for i in range(1, n + 1) if i in edge or (size[i] > 25 * Z * Z and deep[i] > 0.6)])
lab, n = ndimage.label(cv2.morphologyEx((~bg).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))))
keep = (lab == 1 + np.argmax(ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1)))).astype(np.float32)
alpha = np.clip((cv2.GaussianBlur(keep, (0, 0), 3.5) - 0.5) * 3 + 0.4, 0, 1)  # its steps evened out, a hair inside
# the rim, where magenta mixes in, takes the colour of the outline just inside it
core = cv2.erode(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))[..., None]
rim = cv2.GaussianBlur(base * core, (0, 0), 4) / (cv2.GaussianBlur(core, (0, 0), 4)[..., None] + 1e-4)
soft = cv2.GaussianBlur(core, (0, 0), 1.2)[..., None]
plate = np.dstack([np.clip(base * soft + rim * (1 - soft), 0, 255), alpha * 255]).astype(np.uint8)
ys, xs = np.nonzero(alpha > 0.05); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
still = g.bk.fit(g.bk.Image.fromarray(plate[y0:y1, x0:x1], "RGBA"), 470 * g.R, 290 * g.R)
g.bk.save(still, "down-3.png")

# the sway, in the clip's own pixels
yy, xx = np.mgrid[0:720 * Z, 0:1280 * Z].astype(np.float32) / Z
ramp = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))  # 0 at a, 1 at b
PARTS = [  # what turns (how much of the turn each point takes), about where, degrees, when in the turn
    (ramp(yy, 262, 190) * ramp(xx, 425, 470) * ramp(xx, 760, 690), (590, 262), 1.8, 0),      # the head
    (ramp(yy, 255, 205) * ramp(xx, 435, 418), (385, 258), 4.5, 0.25),                         # the curled arms
    (ramp(yy, 225, 175) * ramp(xx, 735, 790), (822, 228), 4.5, 0.4),
    (ramp(yy, 400, 520) * ramp(xx, 232, 205), (195, 385), 3, 0.15),                           # the arms over the ends
    (ramp(yy, 370, 510) * ramp(xx, 1062, 1095), (1100, 350), 3, 0.55)]
tongue = ramp(yy, 262, 300) * ramp(yy, 322, 306) * ramp(np.abs(xx - 606), 44, 24)
flag = ramp(yy, 500, 605) * ramp(np.abs(xx - 646), 175, 120)
pre = plate.astype(np.float32); pre[..., :3] *= pre[..., 3:] / 255
k = OUT_W / (x1 - x0); ch = round((y1 - y0) * k); pad = 8; W, H = OUT_W + 2 * pad, ch + 2 * pad
to = np.float32([[2 * k, 0, 2 * (pad - x0 * k)], [0, 2 * k, 2 * (pad - y0 * k)]])
cells = []
for i in range(SHOWN_GOAL):
    turn = 2 * np.pi * i / 22  # 1.8 s a sway
    mx, my = np.zeros_like(xx), np.zeros_like(yy)
    for w, (cx, cy), deg, at in PARTS:
        a = np.radians(deg) * np.sin(turn - 2 * np.pi * at) * w
        mx -= (yy - cy) * a; my += (xx - cx) * a
    mx += 2.5 * np.sin(turn - 1.2) * tongue + 3 * np.sin(turn - yy / 22) * flag
    big = cv2.remap(pre, (xx - mx) * Z, (yy - my) * Z, cv2.INTER_CUBIC)
    c = np.clip(cv2.resize(cv2.warpAffine(big, to, (2 * W, 2 * H), flags=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_AREA), 0, 255)
    c[..., :3] = np.clip(c[..., :3] * 255 / np.maximum(c[..., 3:], 1), 0, 255)
    cells.append(c.astype(np.uint8))
sheet = np.zeros((H * -(-len(cells) // 4), W * 4, 4), np.uint8)
for i, c in enumerate(cells): sheet[i // 4 * H:i // 4 * H + H, i % 4 * W:i % 4 * W + W] = c
g.bk.Image.fromarray(sheet, "RGBA").save("final/down-3-anim.png", optimize=True)
print(f'"down-3": [{W}, {H}], {len(cells)} frames; the eye moved {dx:.1f}, {dy:.1f} px')
