"""Build level 1's title card: final/level1-card-anim.png (the filmed loop) + final/level1-card-sharp.png.

level-card/sign-v2.png is the ms-flare still (on magenta); level-card/clip.mp4 is a 5 s Nexabot clip of it (leaves
sway, rice bobs). The clip is soft, so the game draws the parts that never move (plank, text, house, pennant) over
the loop from the sharp still. Those parts are found as pixels that stay within 45 of the still in most loop frames,
limited to the plank band, the house and the pennant (and not leaf green). The sharp layer's outer edge is the
still's own anti-aliased alpha: its mask is grown past the outline first, so the 1280 px mask never shows as steps.

    python build_level_card.py      (needs level-card/frames: ffmpeg -i clip.mp4 -vf fps=12 frames/f%03d.png)
"""
import glob
import json

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
from scipy.ndimage import grey_erosion

from build_select import key_magenta

D = "level-card"
LOOP = slice(4, 59)            # keyed frame 4 matches 59: a 4.6 s loop at 12 fps
CROP = (37, 141, 1260, 579)    # the sign in clip pixels, with every loop frame inside
W, COLS, SHARP_W = 760, 4, 1300  # loop frame width (soft leaves); sharp layer width (~560 px on screen x zoom)


def main():
    fs = sorted(glob.glob(f"{D}/frames/*.png"))[LOOP]
    frames = []
    for f in fs:
        a = key_magenta(f)
        a[..., 3] = grey_erosion(a[..., 3], size=3)
        lab, n = ndimage.label(a[..., 3] > 40)  # keep the sign, drop the leaves it lets fall
        big = 1 + int(np.argmax(ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))))
        a[~ndimage.binary_dilation(lab == big, iterations=4), 3] = 0
        frames.append(a)
    x0, y0, x1, y1 = CROP
    h = round((y1 - y0) * W / (x1 - x0))
    sheet = Image.new("RGBA", (W * COLS, h * -(-len(frames) // COLS)))
    for i, a in enumerate(frames):
        im = Image.fromarray(a).crop(CROP).resize((W, h), Image.LANCZOS)
        sheet.alpha_composite(im, (i % COLS * W, i // COLS * h))
    sheet.save("final/level1-card-anim.png", optimize=True)

    # the parts that hold still, from the sharp still
    still_rgb = Image.open(f"{D}/sign-v2.png").convert("RGB")
    still = np.asarray(still_rgb.resize((1280, 720), Image.LANCZOS)).astype(np.float32)
    V = np.stack([np.asarray(Image.open(f).convert("RGB")).astype(np.float32) for f in fs])
    moving = (np.abs(V - still).max(-1) > 45).mean(0)
    c = still.astype(int)
    green = (c[..., 1] > c[..., 0] + 20) & (c[..., 1] > c[..., 2] + 40)
    yy, xx = np.mgrid[:720, :1280]
    parts = ((yy >= 262) & (yy <= 452)) | ((xx >= 505) & (xx <= 760) & (yy >= 140) & (yy <= 300)) \
        | ((xx >= 540) & (xx <= 740) & (yy >= 440) & (yy <= 510))  # plank band | house | pennant
    m = (moving < 0.35) & (key_magenta(f"{D}/canvas.png")[..., 3] > 128) & ~green & parts
    m = ndimage.binary_opening(m, iterations=1)
    lab, n = ndimage.label(m)
    m = ndimage.binary_fill_holes(lab == 1 + int(np.argmax(ndimage.sum(m, lab, range(1, n + 1)))))
    m = ndimage.binary_dilation(m, iterations=3)  # past the outline: the still's own alpha draws the outer edge

    src = key_magenta(f"{D}/sign-v2.png")
    k = src.shape[1] / 1280
    mk = Image.fromarray((m * 255).astype(np.uint8)).resize((src.shape[1], src.shape[0]), Image.BILINEAR)
    mk = np.asarray(mk.filter(ImageFilter.GaussianBlur(1.5))).astype(float) / 255
    src[..., 3] = (src[..., 3] * mk).astype(np.uint8)
    im = Image.fromarray(src).crop(tuple(round(v * k) for v in CROP))
    im.resize((SHARP_W, round(im.height * SHARP_W / im.width)), Image.LANCZOS).save("final/level1-card-sharp.png", optimize=True)
    json.dump({"w": W, "h": h, "frames": len(frames), "fps": 12}, open(f"{D}/anim.json", "w"))
    print(f"loop {len(frames)} frames {W}x{h}, sheet {sheet.size}; sharp layer {SHARP_W} wide")


if __name__ == "__main__":
    main()
