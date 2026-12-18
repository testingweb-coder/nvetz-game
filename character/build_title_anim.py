"""Title screen with moving characters: the key art without its four characters (final/menu-plate.jpg) and one looping
idle sheet per character (final/title-<name>.png) placed where it stood in the art. title-anim.json gives each sheet's
cell size, frame count and place: x, y = the cell's top-left in key-art pixels, k = key-art pixels per sheet pixel.

Inputs (all made on Nexabot):
  title3/vplate.mp4         the key art in which the characters fade away; its last frame is the empty plate
  title3/asf/<name>/...     ASF idle take of each character (keyed frames, 24 fps)
"""
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).parent
T3, FIN = ROOT / "title3", ROOT / "final"
ART = Image.open(ROOT / "title2" / "bg.png").convert("RGB")  # the key art, 2688x1520
AW, AH = ART.size
NAMES = ["bird", "capybara", "mochi", "bulldog"]
REGION = {"bird": (100, 60, 900, 700), "capybara": (0, 480, 620, 1320), "mochi": (380, 400, 1180, 1420),
          "bulldog": (1850, 330, 2688, 1080)}  # where to look for each character in the key art (x0, y0, x1, y1)
FRONT = (0, 1140, 480, 1520)  # the corner whose flowers stand in front of the capybara
TAKE = {"capybara": "n02"}  # refilmed holding still: its first take turned its head, so its paw jumped where the loop ran
# round, and blending the loop's end into its start left a double image
GAP = 2  # empty px round each cell: smoothing reads past a cell's edge, and the bulldog, cut off at the art's edge,
# touched its cell's right side and showed as a thin line beside the next frame
SHEET = 0.5  # sheet pixels per key-art pixel: the title shows the art at about 0.47 on a 720-high view
FPS = 24  # every frame of the clips: at 12 the slow moves stepped
HOLDS = {"capybara"}  # its head eases to a halt as it turns: those near-still frames go, else it seems to stick


def plate():
    """The empty plate: vplate.mp4's last frame over the art's 2688x1512 middle band (the art's 4-px top and bottom kept)."""
    png = T3 / "plate.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.1", "-i", str(T3 / "vplate.mp4"), "-frames:v", "1",
                    "-update", "1", str(png)], check=True)
    out = ART.copy()
    out.paste(Image.open(png).convert("RGB").resize((AW, 1512), Image.LANCZOS), (0, 4))
    out.save(FIN / "menu-plate.jpg", quality=92)


def front():
    """The plate's flowers and leaves in the bottom-left corner (final/title-front.png), drawn over the capybara as in the
    art, where the hibiscus stands in front of it. Cut by colour: leaf green, flower red and white; the top 40 px fade in."""
    x0, y0, x1, y1 = FRONT
    c = np.asarray(Image.open(FIN / "menu-plate.jpg").convert("RGB").crop((x0, y0, x1, y1)))
    hsv = cv2.cvtColor(c, cv2.COLOR_RGB2HSV_FULL).astype(int)
    h, s, v = hsv[..., 0] * 360 // 256, hsv[..., 1], hsv[..., 2]
    m = ((((h > 50) & (h < 170) & (s > 70)) | (((h > 320) | (h < 14)) & (s > 80)) | ((s < 60) & (v > 200))) * 255).astype(np.uint8)
    m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9))), cv2.MORPH_OPEN, np.ones((5, 5)))
    m = (cv2.GaussianBlur(m, (0, 0), 1.5) * np.clip(np.arange(y1 - y0) / 40, 0, 1)[:, None]).astype(np.uint8)
    Image.fromarray(np.dstack([c, m])).save(FIN / "title-front.png", optimize=True)


def frames(name):
    """The take's frames at FPS keyed off the green, each with only its big parts kept (the clip left a small sparkle
    beside some). Keyed here, not ASF's frames-clean: its soft matte read Mochi's grey fur as half green and let the
    scenery show through her. Here a pixel goes only as far as it is greener than its red and blue (G - max(R, B))."""
    d = T3 / "asf" / name / "actions" / "idle" / "takes" / TAKE.get(name, "t01") / "keyed" / "frames-raw"
    if not d.exists():  # a take filmed outside ASF: decode its clip here
        d.mkdir(parents=True)
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(d.parent.parent / "media" / "clip.mp4"), "-start_number", "0",
                        str(d / "frame_%06d.png")], check=True)
    out = []
    for f in sorted(d.glob("frame_*.png"))[::24 // FPS]:
        rgb = np.asarray(Image.open(f).convert("RGB")).astype(np.int16)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        green = g - np.maximum(r, b)
        k = np.median(np.concatenate([green[:8].ravel(), green[-8:].ravel()]))  # the backdrop's own lead (71 to 108)
        al = np.clip((0.75 * k - green) * 255 / (0.4 * k), 0, 255)  # lead under 35% of it: solid; over 75%: gone
        g2 = np.where((green > 0) & (al < 250), np.maximum(r, b), g)  # despill the edges: none left greener than its red or blue
        a = np.dstack([r, g2, b, al]).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 40).astype(np.uint8), connectivity=8)
        big = st[1:, cv2.CC_STAT_AREA].max()
        keep = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= big * 0.02]).astype(np.uint8)
        a[cv2.dilate(keep, np.ones((7, 7))) == 0] = 0  # faint specks away from the body go too, else they widen the cell
        out.append(a)
    return out


def loop(fr, n):
    """The stretch a..b-1 whose end runs best into its start: frames b and a most alike (b at least n after a)."""
    small = [cv2.resize(f, (f.shape[1] // 8, f.shape[0] // 8), interpolation=cv2.INTER_AREA).astype(np.float32) for f in fr]
    best = None
    for a in range(0, len(fr) - n):
        for b in range(a + n, len(fr)):
            d = np.abs(small[a] - small[b]).mean()
            if best is None or d < best[0]:
                best = (d, a, b)
    print(f"  loop {best[1]}..{best[2]} of {len(fr)}, jump {best[0]:.2f}")
    return fr[best[1]:best[2]]


def place(name, f0):
    """Scale and offset that lay the take's first frame best over the character in the key art (masked template match)."""
    x0, y0, x1, y1 = REGION[name]
    q = 4  # match at a quarter size
    art = np.asarray(ART.crop((x0, y0, x1, y1)).resize(((x1 - x0) // q, (y1 - y0) // q), Image.LANCZOS)).astype(np.float32)
    ys, xs = np.nonzero(f0[..., 3] > 200)
    cut = f0[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    best = None
    for s in np.arange(0.5, 1.6, 0.02):  # key-art pixels per frame pixel
        w, h = round(cut.shape[1] * s / q), round(cut.shape[0] * s / q)
        if w >= art.shape[1] or h >= art.shape[0]:
            continue
        t = cv2.resize(cut, (w, h), interpolation=cv2.INTER_AREA)
        m = (t[..., 3] > 200).astype(np.float32)
        r = cv2.matchTemplate(art, t[..., :3].astype(np.float32), cv2.TM_SQDIFF, mask=cv2.merge([m, m, m]))
        v, _, loc, _ = cv2.minMaxLoc(r)
        v /= m.sum()
        if best is None or v < best[0]:
            best = (v, s, x0 + loc[0] * q - xs.min() * s, y0 + loc[1] * q - ys.min() * s)
    print(f"  fit scale {best[1]:.2f}, error {best[0]:.0f}")
    return best[1:]  # s, and where the frame's top-left corner lands in the key art


def sheet(name):
    fr = frames(name)
    s, fx, fy = place(name, fr[0])
    fr = loop(fr, 2 * FPS if name in HOLDS else FPS * 5 // 2)  # capybara 2 s: its best seam (51..103)
    if name in HOLDS:  # drop the frames where it all but halts, so it never seems to stick
        sm = [cv2.resize(f, (f.shape[1] // 8, f.shape[0] // 8), interpolation=cv2.INTER_AREA).astype(np.float32) for f in fr]
        step = np.median([np.abs(sm[i + 1] - sm[i]).mean() for i in range(len(sm) - 1)])
        keep = [0]
        for i in range(1, len(fr)):
            if np.abs(sm[i] - sm[keep[-1]]).mean() >= step * 0.6:
                keep.append(i)
        print(f"  {len(fr) - len(keep)} near-still frames dropped")
        fr = [fr[i] for i in keep]
    al = np.max([f[..., 3] for f in fr], axis=0)
    ys, xs = np.nonzero(al > 0)
    bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1  # every frame's parts fit in this box
    k = 1 / SHEET  # key-art pixels per sheet pixel
    iw, ih = round((bx1 - bx0) * s * SHEET), round((by1 - by0) * s * SHEET)
    cw, ch = iw + 2 * GAP, ih + 2 * GAP
    cols = max(1, min(len(fr), 4096 // cw))
    per = cols * (4096 // ch)  # frames one sheet holds: at most 4096 square, the texture limit on many phones
    counts = []
    for j in range(0, len(fr), per):  # title-<name>.png, then title-<name>-2.png, ... when the frames need more than one
        part = fr[j:j + per]
        out = Image.new("RGBA", (cols * cw, -(-len(part) // cols) * ch))
        for i, f in enumerate(part):
            im = Image.fromarray(f[by0:by1, bx0:bx1]).resize((iw, ih), Image.LANCZOS)
            out.paste(im, ((i % cols) * cw + GAP, (i // cols) * ch + GAP))
        out.save(FIN / f"title-{name}{'-%d' % (j // per + 1) if j else ''}.png", optimize=True)
        counts.append(len(part))
        print(f"  sheet {out.size}, cell {cw}x{ch}, {len(part)} frames")
    return {"cell": [cw, ch], "frames": counts, "fps": FPS, "x": round(fx + bx0 * s - GAP * k, 1), "y": round(fy + by0 * s - GAP * k, 1), "k": round(k, 4)}


if __name__ == "__main__":
    plate()
    front()
    info = {"front": {"x": FRONT[0], "y": FRONT[1]}}
    for n in NAMES:
        print(n)
        info[n] = sheet(n)
    (FIN / "title-anim.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info))
