"""Build level 1's title card: final/level1-card-anim.png (the filmed loop) + final/level1-card-sharp.png.

level-card/sign-v2.png is the ms-flare still (on magenta); level-card/clip.mp4 is a 5 s Nexabot clip of it (leaves
sway, rice bobs). The clip is soft, so the game draws the parts that never move (plank, text, house, pennant) over
the loop from the sharp still. Those parts are found as pixels that stay within 45 of the still in most loop frames,
limited to the plank band, the house and the pennant (and not leaf green). The sharp layer's outer edge is the
still's own anti-aliased alpha: its mask is grown past the outline first, so the 1280 px mask never shows as steps.

    python build_level_card.py [1|2|3|4|5|6]   (needs <dir>/frames: ffmpeg -i clip.mp4 -vf fps=12 frames/f%03d.png)

Level 2's card (level2-card/v2: still.png, ms-flare's 2K redraw of the first sign, its clip filmed from that)
goes the same way with its own loop, crop and still-part boxes (CARDS).
"""
import glob
import json

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
from scipy.ndimage import grey_erosion

from build_select import key_magenta

SHOWN = 24  # loop frames kept: the card is up 2 s (levelCard, game.html)
W, COLS, SHARP_W = 760, 4, 1300  # loop frame width (soft leaves); sharp layer width (~560 px on screen x zoom)
# dir, still (the sharp picture the clip was filmed from), loop frames, the sign in clip pixels (every loop frame
# inside), and the boxes (x0, y0, x1, y1; 1280 x 720) where the still parts are: plank band, house, pennant
CARDS = {
    1: dict(D="level-card", still="sign-v2.png", out="level1", loop=slice(4, 59),  # keyed frame 4 matches 59: 4.6 s
            crop=(37, 141, 1260, 579), parts=[(0, 262, 1280, 452), (505, 140, 760, 300), (540, 440, 740, 510)]),
    # v2: ms-flare's 2K redraw of Nexabot's sign (that one was 768 px, upscaled it broke up on phones), filmed again
    2: dict(D="level2-card/v2", still="still.png", canvas="start.png", out="level2", loop=slice(2, 56),  # frame 2 matches 56: 4.5 s
            w=600, cols=6, crop=(120, 20, 1160, 700), parts=[(0, 460, 1280, 615), (490, 225, 790, 475), (560, 585, 720, 670)]),
    # Higgsfield's Nano Banana 2 redrew level 2's sign for the beach (2K); start.png and still.png are it resized
    3: dict(D="level3-card", still="still.png", canvas="start.png", out="level3", loop=slice(0, 57),  # frame 0 matches 57: 4.75 s
            w=600, cols=6, crop=(110, 20, 1190, 720), parts=[(0, 455, 1280, 605), (490, 215, 795, 475), (560, 580, 720, 660)]),
    # KZMart redrew level 3's sign (mon/l4/plates.sh); its tree house turns into a beach hut after 4 s, so 2 to 4 s only
    4: dict(D="level4-card", still="start.png", canvas="start.png", out="level4", loop=slice(0, 24),
            w=600, cols=6, despill=True, crop=(140, 40, 1140, 700), parts=[(0, 465, 1280, 620), (480, 85, 800, 480), (555, 585, 725, 680)]),
    # KZMart kept level 4's plank and grew mangroves on it (mon/l4/plate-card5b.txt)
    5: dict(D="level5-card", still="start.png", canvas="start.png", out="level5", loop=slice(0, 24),
            w=600, cols=6, despill=True, crop=(80, 10, 1200, 690), parts=[(0, 465, 1280, 620), (440, 408, 780, 480), (555, 585, 725, 680)]),
    # and the cave on the same plank (mon/l4/plate-card6b.txt, level6-card/make.py)
    6: dict(D="level6-card", still="start.png", canvas="start.png", out="level6", loop=slice(0, 24),
            w=600, cols=6, despill=True, crop=(80, 10, 1200, 700), parts=[(0, 465, 1280, 620), (555, 585, 725, 680)]),
}


def despill(a):
    """the magenta cast left on a sign's edges, for one with nothing pink or purple on it"""
    f = a.astype(int)
    over = np.clip(np.minimum(f[..., 0], f[..., 2]) - f[..., 1], 0, None)
    f[..., 0] -= over; f[..., 2] -= over
    a[..., :3] = f[..., :3]


def main(n=1):
    cfg = CARDS[n]
    D, LOOP, CROP = cfg["D"], cfg["loop"], cfg["crop"]
    W, COLS = cfg.get("w", 760), cfg.get("cols", 4)  # a taller sign: smaller frames, so the sheet fits 4096 px
    fs = sorted(glob.glob(f"{D}/frames/*.png"))[LOOP][:SHOWN]
    frames = []
    for f in fs:
        a = key_magenta(f)
        a[..., 3] = grey_erosion(a[..., 3], size=3)
        if cfg.get("despill"): despill(a)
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
    sheet.save(f"final/{cfg['out']}-card-anim.png", optimize=True)

    # the parts that hold still, from the sharp still
    still_rgb = Image.open(f"{D}/{cfg['still']}").convert("RGB")
    still = np.asarray(still_rgb.resize((1280, 720), Image.LANCZOS)).astype(np.float32)
    V = np.stack([np.asarray(Image.open(f).convert("RGB")).astype(np.float32) for f in fs])
    moving = (np.abs(V - still).max(-1) > 45).mean(0)
    c = still.astype(int)
    green = (c[..., 1] > c[..., 0] + 20) & (c[..., 1] > c[..., 2] + 40)
    yy, xx = np.mgrid[:720, :1280]
    parts = np.zeros((720, 1280), bool)
    for x0, y0, x1, y1 in cfg["parts"]:  # plank band | house | pennant
        parts |= (xx >= x0) & (xx <= x1) & (yy >= y0) & (yy <= y1)
    m = (moving < 0.35) & (key_magenta(f"{D}/{cfg.get('canvas', 'canvas.png')}")[..., 3] > 128) & ~green & parts
    m = ndimage.binary_opening(m, iterations=1)
    lab, n = ndimage.label(m)
    m = ndimage.binary_fill_holes(lab == 1 + int(np.argmax(ndimage.sum(m, lab, range(1, n + 1)))))
    m = ndimage.binary_dilation(m, iterations=3)  # past the outline: the still's own alpha draws the outer edge

    src = key_magenta(f"{D}/{cfg['still']}")
    if cfg.get("despill"): despill(src)
    k = src.shape[1] / 1280
    mk = Image.fromarray((m * 255).astype(np.uint8)).resize((src.shape[1], src.shape[0]), Image.BILINEAR)
    mk = np.asarray(mk.filter(ImageFilter.GaussianBlur(1.5))).astype(float) / 255
    src[..., 3] = (src[..., 3] * mk).astype(np.uint8)
    im = Image.fromarray(src).crop(tuple(round(v * k) for v in CROP))
    im.resize((SHARP_W, round(im.height * SHARP_W / im.width)), Image.LANCZOS).save(f"final/{cfg['out']}-card-sharp.png", optimize=True)
    json.dump({"w": W, "h": h, "frames": len(frames), "fps": 12}, open(f"{D}/anim.json", "w"))
    print(f"loop {len(frames)} frames {W}x{h}, sheet {sheet.size}; sharp layer {SHARP_W} wide")


if __name__ == "__main__":
    import sys
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
