"""Cut the empty board of level 1's lessons (platformer.js teach) out of its KZMartMY clip (teach-gen/panel.mp4, prompt
panel.txt, first picture layout.png: layout.py) into final/teach.png, its picture window cut out (Mochi shows the move
behind it), and print where its parts are, for platformer.js TEACH.

    python build_teach.py [from s] [to s]      from character/; the seconds of the clip in which the board stands still
"""
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, binary_fill_holes, gaussian_filter, label

from build_select import FIN, ROOT, clip_frames, key_magenta_trim

WIDE = 1200  # px of the picture: shown 400 wide, sharp on a phone's 3x screen
TOP, PADDY = 211, 12  # the board's upper edge, px of the clip; the frame in which the paddy at its corners is done and small
AT = {"window": (0.18, 0.6), "socket": (0.89, 0.6), "tab": (0.5, 0.2)}  # a point inside each, shares of the cut picture


def patch(rgb, alpha, at):
    """The part of one colour round a point (shares of the picture): the window's, the socket's, the tab's inside."""
    h, w = alpha.shape; x, y = int(at[0] * w), int(at[1] * h)
    c = gaussian_filter(rgb, (3, 3, 0))
    near = (np.linalg.norm(c - c[y, x], axis=-1) < 60) & (alpha > 250)
    lab, _ = label(near)
    m = binary_fill_holes(lab == lab[y, x])
    ys, xs = np.nonzero(m)
    return m, xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def run(a=2.0, b=8.0):
    clip = clip_frames(ROOT / "teach-gen" / "panel.mp4", b)
    still = np.median(clip[int(a * 24)::6], axis=0).astype(np.uint8)
    for side in (np.s_[:TOP, :360], np.s_[:TOP, 920:]): still[side] = clip[PADDY][side]  # later in the clip trees grow over the corners
    png = ROOT / "teach-gen" / "panel.png"
    Image.fromarray(still).save(png)
    im = key_magenta_trim(png).astype(int)
    over = np.clip(np.minimum(im[..., 0], im[..., 2]) - im[..., 1], 0, None)  # the magenta on its edges: nothing on it is purple
    im[..., 0] -= over; im[..., 2] -= over
    im[..., 3][im[..., 3] < 110] = 0
    lab, n = label(im[..., 3] > 0)
    im[..., 3][lab != 1 + np.argmax(np.bincount(lab.ravel())[1:])] = 0  # not the generator's star
    img = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    img = img.crop(img.getchannel("A").getbbox())
    # premultiplied, so the resize does not pull the keyed-out colour into the edges
    p = np.asarray(img, np.float32).copy(); p[..., :3] *= p[..., 3:] / 255
    size = (WIDE, round(img.height * WIDE / img.width))
    ch = [np.asarray(Image.fromarray(p[..., i]).resize(size, Image.LANCZOS)) for i in range(4)]
    al = np.clip(ch[3], 0, 255); rgb = np.clip(np.stack(ch[:3], -1) * 255 / np.maximum(al, 1)[..., None], 0, 255)
    y, x = np.indices(al.shape); al[(x + y < 146) & (y > 98)] = 0  # a scrap of leaf outside the top left corner's slant
    window, x0, y0, x1, y1 = patch(rgb, al, AT["window"])
    _, sx0, sy0, sx1, sy1 = patch(rgb, al, AT["socket"])
    _, tx0, ty0, tx1, ty1 = patch(rgb, al, AT["tab"])
    al = al * (1 - np.clip(gaussian_filter(binary_dilation(window, iterations=3).astype(np.float32), 1), 0, 1))
    Image.fromarray(np.dstack([rgb, al]).astype(np.uint8)).save(FIN / "teach.png", optimize=True)
    print("teach.png", size)
    print(f"{{ window: [{x0}, {y0}, {x1 - x0}, {y1 - y0}], socket: [{(sx0 + sx1) // 2}, {(sy0 + sy1) // 2}], r: {(sx1 - sx0) // 2}, "
          f"tab: [{(tx0 + tx1) // 2}, {(ty0 + ty1) // 2}], words: [{(x1 + sx0) // 2}, {(sy0 + sy1) // 2}] }}")


if __name__ == "__main__":
    run(*map(float, sys.argv[1:3]))
