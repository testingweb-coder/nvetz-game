"""Mochi's animated HUD portrait, filmed on Nexabot.

    python build_portrait_anim.py canvas   -> portrait/canvas.png, the start frame: base.png's upper body on green
    python gen_nexabot.py "$(cat portrait/loop-prompt.txt)" portrait/clip3.mp4 --start-frame portrait/canvas-smile.png --resolution 1080 --duration 5
    ffmpeg -i portrait/clip3.mp4 -vf fps=12,scale=1280:720 portrait/frames3/f%03d.png
    python build_portrait_anim.py sheet    -> final/hud-portrait-anim.png

game.html plays it straight round: the sheet is the stretch of the clip whose end runs on into its start (sheet()).
The first clip (portrait/clip.mp4, frames/) was played back and forth, and every motion turned back on itself. Started
from canvas.png (open mouth) Nexabot closed her mouth during the blink, so no stretch looped: canvas-smile.png is
clip2.mp4's frame 36, smiling with her mouth closed, and the prompt keeps that smile. Each frame: 256 px across the ring's inside (PORTRAIT_BOX of base.png), the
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
    fs = sorted(glob.glob(f"{D}/frames3/*.png"))
    frames = [np.asarray(Image.open(f).convert("RGB")).astype(float) for f in fs]
    # the loop: frames a .. b-1, b the frame most like a (at least 2.5 s on), so going from b-1 back to a looks like
    # one more step of the clip (compared on small copies, the step between neighbours printed alongside)
    sm = [np.asarray(Image.fromarray(f.astype(np.uint8)).resize((320, 180))).astype(float) for f in frames]
    d, a, b = min((np.abs(sm[j] - sm[i]).mean(), i, j) for i in range(len(sm)) for j in range(i + 30, len(sm)))
    step = np.mean([np.abs(sm[i + 1] - sm[i]).mean() for i in range(len(sm) - 1)])
    print("loop", a, "..", b - 1, "of", len(frames), "jump", round(d, 2), "step", round(step, 2))
    loop = frames[a:b]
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
