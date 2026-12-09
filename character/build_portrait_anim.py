"""Mochi's animated HUD portrait, filmed on Nexabot.

    python build_portrait_anim.py canvas   -> portrait/canvas.png, the start frame: base.png's upper body on green
    python gen_nexabot.py "<portrait/clip-prompt.txt>" portrait/clip.mp4 --start-frame portrait/canvas.png --duration 5
    ffmpeg -i portrait/clip.mp4 -vf fps=12 portrait/frames/f%03d.png
    python build_portrait_anim.py sheet    -> final/hud-portrait-anim.png

game.html plays it back and forth (the clip's end is not its start). Each frame: 256 px across the ring's inside (PORTRAIT_BOX of base.png), the
picture reaching POP above it. Green, not magenta: magenta keying eats her pink ears; nothing on her is green.
"""
import glob
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

from build_hud2 import PORTRAIT_BOX, POP

D = "portrait"
CROP = (300, -60, 1860, 1280)   # base.png px put on the canvas: her whole tail, her body running off the bottom
K, AT = 0.5, (250, 50)           # its scale and top-left on the 1280x720 canvas
GREEN = (0, 255, 0)


def canvas():
    img = np.asarray(Image.open("mochi2/base.png").convert("RGB")).astype(float)
    lab, _ = ndimage.label(img.min(-1) > 238)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    a = 1 - ndimage.gaussian_filter(np.isin(lab, list(edge)).astype(float), 1.0)
    cat = Image.fromarray(np.dstack([img, a * 255]).astype(np.uint8)).crop(CROP)
    cat = cat.resize((round(cat.width * K), round(cat.height * K)), Image.LANCZOS)
    out = Image.new("RGBA", (1280, 720), GREEN + (255,))
    out.alpha_composite(cat, AT)
    out.convert("RGB").save(f"{D}/canvas.png")


def key_green(img):
    """RGBA from a frame on green: how far G stands over R and B is its share of green, taken out (unmixed)"""
    border = np.concatenate([img[:6].reshape(-1, 3), img[:, :6].reshape(-1, 3), img[:, -6:].reshape(-1, 3)])
    M = np.median(border, axis=0)
    t = np.clip((img[..., 1] - img[..., [0, 2]].max(-1)) / (M[1] - M[[0, 2]].max()), 0, 1)
    f = (img - t[..., None] * M) / np.maximum(1 - t, 0.05)[..., None]
    return np.dstack([np.clip(f, 0, 255), (1 - t) * 255])


def sheet():
    fs = sorted(glob.glob(f"{D}/frames/*.png"))
    frames = [np.asarray(Image.open(f).convert("RGB")).astype(float) for f in fs]
    # the loop: from frame 0, end on the later frame most like it (after 3 s), so the jump back is not seen
    end = min(range(36, len(frames)), key=lambda i: np.abs(frames[i] - frames[0]).mean())
    print("loop 0 ..", end, "of", len(frames), "diff", round(np.abs(frames[end] - frames[0]).mean(), 2))
    loop = frames[:end]
    # canvas px of the portrait layout: base px b -> AT + (b - CROP corner) * K
    l, t, r, b = PORTRAIT_BOX
    box = (AT[0] + (l - CROP[0]) * K, AT[1] + (t - POP - CROP[1]) * K, AT[0] + (r - CROP[0]) * K, AT[1] + (b - CROP[1]) * K)
    w, h = 256, round(256 * (b - t + POP) / (r - l))
    cols = 2048 // w
    out = Image.new("RGBA", (cols * w, -(-len(loop) // cols) * h))
    for i, f in enumerate(loop):
        fr = Image.fromarray(key_green(f).astype(np.uint8)).resize((w, h), Image.LANCZOS, box=box)
        out.paste(fr, ((i % cols) * w, (i // cols) * h))
    out.save("final/hud-portrait-anim.png", optimize=True)
    print("sheet", out.size, "frames", len(loop), "frame", (w, h))


if __name__ == "__main__":
    {"canvas": canvas, "sheet": sheet}[sys.argv[1]]()
