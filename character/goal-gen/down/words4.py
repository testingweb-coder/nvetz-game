"""The orangutan's opener plate (start-4.png) with its own letters set anew as ORANGUTAN / DEFEATED!, for gen.sh to start from:
the clip then only has the face to change. -> from-4.png.   python goal-gen/down/words4.py, from character/"""
from pathlib import Path

import cv2
import numpy as np

D = Path(__file__).parent
a = cv2.imread(str(D / "start-4.png")).astype(np.float32)
X0, X1, Y0, Y1 = 584, 1350, 432, 694  # the words and a little board round them
box = a[Y0:Y1, X0:X1].copy(); h, w = box.shape[:2]
light = box.max(2)
text = cv2.dilate(((light > 95) & (box[..., 2] > box[..., 1] + 6)).astype(np.uint8), np.ones((19, 19), np.uint8)) > 0  # cream and brown, not leaves
# the bare board: each row carried across the letters (its grain runs that way)
clean = box.copy()
for y in range(h):
    ok = np.flatnonzero(~text[y])
    if len(ok) < 2: ok = np.array([0, w - 1])
    for c in range(3): clean[y, :, c] = np.interp(np.arange(w), ok, cv2.blur(box[y:y + 1, ok, c], (5, 1))[0])
clean = np.where(text[..., None], cv2.GaussianBlur(clean, (0, 0), 1.2), box)
alpha = cv2.GaussianBlur(np.clip((np.abs(box - clean).max(2) - 9) / 22, 0, 1), (0, 0), .6) * text
out = clean.copy()


def put(x0, x1, y0, y1, dx, dy, turn=0):
    """the letters in that part of the picture, moved by dx, dy and turned clockwise"""
    global out
    m = np.zeros((h, w), np.float32); m[max(0, y0 - Y0):y1 - Y0, max(0, x0 - X0):x1 - X0] = 1
    M = cv2.getRotationMatrix2D(((x0 + x1) / 2 - X0, (y0 + y1) / 2 - Y0), -turn, 1); M[:, 2] += dx, dy
    k = cv2.warpAffine(alpha * m, M, (w, h), flags=cv2.INTER_CUBIC).clip(0, 1)[..., None]
    out = out * (1 - k) + cv2.warpAffine(box, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) * k


TOP, LOW = (430, 562), (558, 694)
put(584, 1298, *LOW, 21, -127)            # ORANGUTAN
put(626, 1048, *TOP, 34, 124)             # DEFEAT
put(1223, 1300, *TOP, -143, 124)          # E, from THE
put(626, 712, *TOP, 517, 127, 6)          # D again
put(1298, 1346, *LOW, -64, -2)            # !
a[Y0:Y1, X0:X1] = out
cv2.imwrite(str(D / "from-4.png"), np.clip(a, 0, 255).astype(np.uint8))
