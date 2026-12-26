"""Title screen with moving characters: the key art without its four characters (final/menu-plate.jpg) and one looping
idle sheet per character (final/title-<name>.png) placed where it stood in the art. title-anim.json gives each sheet's
cell size, frame count and place: x, y = the cell's top-left in key-art pixels, k = key-art pixels per sheet pixel.

Inputs (all made on Nexabot):
  title3/vplate.mp4         the key art in which the characters fade away; its last frame is the empty plate
  title3/asf/<name>/...     ASF idle take of each character (keyed frames, 24 fps)
"""
import json
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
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
SHEET = 0.7  # sheet pixels per key-art pixel: a 1080-high screen shows the art at 0.71, and at 0.5 the enlarged fur looked ragged
FPS = 24  # every frame of the clips: at 12 the slow moves stepped
BLINK = {"bird": (38, 46)}  # the take's one blink: the loop must hold it
REACH = {"bird": 5}  # frames mixed each side of a loop's join, else 12: further out its wings are out of step and show double
HOLDS = {"capybara"}  # its head eases to a halt as it turns: those near-still frames go, else it seems to stick


def save(im, name, **how):
    """Into final/. OneDrive holds a file a moment while it uploads the last one: try again."""
    for left in range(20, -1, -1):
        try:
            return im.save(FIN / name, **how)
        except OSError:
            if not left:
                raise
            time.sleep(1)


def plate():
    """The empty plate. The key art itself wherever no character stood (2688 px, clean), and only behind and close round
    them vplate.mp4's last frame, laid over the art's 2688x1512 middle band: a video frame drawn twice its size looks
    ragged. The frame is smoothed first and takes the art's colours, so no join shows. Needs the sheets cut (title-anim.json)."""
    png = T3 / "plate.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.1", "-i", str(T3 / "vplate.mp4"), "-frames:v", "1",
                    "-update", "1", str(png)], check=True)
    clip = cv2.bilateralFilter(np.array(Image.open(png).convert("RGB")), 7, 14, 3)
    art = np.asarray(ART).astype(np.float32); back = art.copy()
    back[4:1516] = np.asarray(Image.fromarray(clip).resize((AW, 1512), Image.LANCZOS))
    stood = np.zeros((AH + 800, AW + 800), np.uint8)  # 400 px of room: a cell may hang over the art's edge
    for name in NAMES:
        p = json.loads((FIN / "title-anim.json").read_text())[name]; x, y = round(p["x"]) + 400, round(p["y"]) + 400
        a = Image.open(FIN / f"title-{name}.png").getchannel("A").crop((0, 0, *p["cell"])); a = np.asarray(a.resize((round(a.width / SHEET), round(a.height / SHEET))))
        stood[y:y + a.shape[0], x:x + a.shape[1]] |= (a > 40).astype(np.uint8)
    far = cv2.distanceTransform(1 - stood[400:-400, 400:-400], cv2.DIST_L2, 5)
    sure = (far > 75).astype(np.float32); soft = lambda a: cv2.GaussianBlur(a, (0, 0), 70)
    back += soft((art - back) * sure[..., None]) / (soft(sure)[..., None] + 0.02)
    t = np.clip((far - 35) / 40, 0, 1)[..., None]; t = t * t * (3 - 2 * t)  # their white glow in the art reaches about 40 px
    save(Image.fromarray((art * t + back * (1 - t)).clip(0, 255).round().astype(np.uint8)), "menu-plate.jpg", quality=95, subsampling=0)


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
    save(Image.fromarray(np.dstack([c, m])), "title-front.png", optimize=True)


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


def loop(fr, blink, reach):
    """Where the take runs into itself: a, b so that frames b-3..b+3 look like a-3..a+3 (at least 40 frames apart). One
    frame alone is not enough: it can match while moving the other way, and the loop jerks there. blink: frames it must
    hold, clear of the reach frames each side that seam mixes."""
    small = np.array([cv2.resize(f, (f.shape[1] // 8, f.shape[0] // 8), interpolation=cv2.INTER_AREA) for f in fr]).astype(np.float32)
    n = len(fr)
    first, last = (blink[0] - reach, blink[1] + reach) if blink else (n, 0)
    d = np.array([np.abs(small - f).mean((1, 2, 3)) for f in small])
    cost, a, b = min((np.mean([d[a + k, b + k] for k in range(-3, 4)]), a, b) for a in range(3, min(n - 43, first + 1)) for b in range(max(a + 40, last), n - 3))
    print(f"  loop {a}..{b} of {n}, unlike by {cost:.2f}")
    return a, b


def grey(f):
    """A keyed frame on grey at half size, for flow()."""
    c = cv2.resize(f, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA).astype(np.float32)
    return cv2.cvtColor((c[..., :3] * (c[..., 3:] / 255) + 128 * (1 - c[..., 3:] / 255)).astype(np.uint8), cv2.COLOR_RGB2GRAY)


def flow(p, q, size):
    """How far each point of p (grey) has moved in q, in full-size pixels."""
    f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(p, q, None)
    return cv2.resize(cv2.GaussianBlur(f, (0, 0), 3), size, interpolation=cv2.INTER_LINEAR) * 2


def moved(f, d):
    """Frame f with its points moved by d; colours times alpha (floats), ready to be mixed."""
    f, d = f.astype(np.float32), np.float32(d)
    f[..., :3] *= f[..., 3:] / 255
    y, x = np.mgrid[:f.shape[0], :f.shape[1]].astype(np.float32)
    return cv2.remap(f, x - d[..., 0], y - d[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def plain(f):
    f = np.dstack([f[..., :3] * 255 / np.maximum(f[..., 3:], 1), f[..., 3]])
    return f.clip(0, 255).round().astype(np.uint8)


def seam(fr, a, b, reach):
    """The loop a..b-1. Round its join the take's end turns into its start point by point (each moved part of the way to
    the other, then mixed), so nothing jumps and nothing shows double."""
    out, p, q = fr[a:b], min(a, reach), min(len(fr) - b, reach)
    for i in range(-p, q):
        t = (i + p + 0.5) / (p + q); t = t * t * (3 - 2 * t)
        end, start = fr[b + i], fr[a + i]
        ge, gs, size = grey(end), grey(start), end.shape[1::-1]
        out[i % len(out)] = plain(moved(end, flow(ge, gs, size) * t) * (1 - t) + moved(start, flow(gs, ge, size) * (1 - t)) * t)
    return out


def steady(fr, reach=4):
    """The clip itself hitches now and then (a part jumps a few pixels between two frames): every point goes to its mean
    place over the 9 frames round it, the loop's ends joined."""
    g, n, size = [grey(f) for f in fr], len(fr), fr[0].shape[1::-1]
    w = {k: np.exp(-k * k / 8) for k in range(-reach, reach + 1)}
    return [plain(moved(f, sum(w[k] * flow(g[i], g[(i + k) % n], size) for k in w if k) / sum(w.values()))) for i, f in enumerate(fr)]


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


def calm(a):
    """A keyed frame without the clip's harsh sharpening, which drew every hair as a black and white line (noise at the
    title's size): faint grain smoothed, then the finest detail turned down to about the key art's. Only the body's own
    pixels count, so no green comes in at its edge."""
    al = a[..., 3:].astype(np.float32) / 255
    rgb = cv2.bilateralFilter(a[..., :3].copy(), 9, 60, 3).astype(np.float32)
    soft = cv2.GaussianBlur(rgb * al, (0, 0), 2) / np.maximum(cv2.GaussianBlur(al, (0, 0), 2), 1e-3)[..., None]
    return np.dstack([(soft + (rgb - soft) * 0.45).clip(0, 255), a[..., 3]]).round().astype(np.uint8)


def fade_rock(im):
    """One of the bulldog's cells: the strip of rock cut off straight under its paws thins out downwards, so no line shows
    where the scenery's own rock goes on. Right under the left paw, which ends there, only over the last 6 art px."""
    a = np.array(im); h, w = a.shape[:2]
    deep = np.interp(np.arange(w) / SHEET, (196, 252), (6, 44)) * SHEET; up = h - GAP - np.arange(h)[:, None]  # px above the strip's lower edge
    t = np.clip(up / deep, 0, 1); a[..., 3] = (a[..., 3] * t * t * (3 - 2 * t)).round()
    return Image.fromarray(a, "RGBA")


def sheet(name):
    fr = frames(name)
    s, fx, fy = place(name, fr[0])
    ys, xs = np.nonzero(np.max([f[..., 3] for f in fr], axis=0) > 0)
    x0, y0 = max(0, xs.min() - 16), max(0, ys.min() - 16)  # only the part it moves in, with room to be moved
    fr = [f[y0:ys.max() + 17, x0:xs.max() + 17] for f in fr]
    fx, fy = fx + x0 * s, fy + y0 * s
    reach = REACH.get(name, 12)
    fr = seam(fr, *loop(fr, BLINK.get(name), reach), reach)
    if name in HOLDS:  # drop the frames where it all but halts, so it never seems to stick
        sm = [cv2.resize(f, (f.shape[1] // 8, f.shape[0] // 8), interpolation=cv2.INTER_AREA).astype(np.float32) for f in fr]
        step = np.median([np.abs(sm[i + 1] - sm[i]).mean() for i in range(len(sm) - 1)])
        keep = [0]
        for i in range(1, len(fr)):
            if np.abs(sm[i] - sm[keep[-1]]).mean() >= step * 0.6:
                keep.append(i)
        print(f"  {len(fr) - len(keep)} near-still frames dropped")
        fr = [fr[i] for i in keep]
    if name != "bird":  # its wings beat too fast for this
        fr = steady(fr)
    al = np.max([f[..., 3] for f in fr], axis=0)
    ys, xs = np.nonzero(al > 8)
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
            im = Image.fromarray(calm(f)[by0:by1, bx0:bx1]).resize((iw, ih), Image.LANCZOS)
            out.paste(im, ((i % cols) * cw + GAP, (i // cols) * ch + GAP))
        if name == "bulldog":
            for i in range(len(part)):
                x, y = (i % cols) * cw, (i // cols) * ch
                out.paste(fade_rock(out.crop((x, y, x + cw, y + ch))), (x, y))
        save(out, f"title-{name}{'-%d' % (j // per + 1) if j else ''}.png")
        counts.append(len(part))
        print(f"  sheet {out.size}, cell {cw}x{ch}, {len(part)} frames")
    return {"cell": [cw, ch], "frames": counts, "fps": FPS, "x": round(fx + bx0 * s - GAP * k, 1), "y": round(fy + by0 * s - GAP * k, 1), "k": round(k, 4)}


if __name__ == "__main__":  # python build_title_anim.py [name ...]: these characters, or all
    todo, js = sys.argv[1:] or NAMES, FIN / "title-anim.json"
    info = json.loads(js.read_text()) | {"front": {"x": FRONT[0], "y": FRONT[1]}}
    with ProcessPoolExecutor(2) as ex:  # a take's frames fill about 1 GB
        info |= zip(todo, ex.map(sheet, todo))
    js.write_text(json.dumps(info, indent=1))
    plate()  # it looks where the characters stand
    front()
    print(json.dumps(info))
