"""Rough layout pictures of level 6's scenery (painted stone on magenta, rock.py) for KZMart to redraw as finished art (gen.sh), and two
cuts of the old cave picture (level6-gen/flareC.jpg) as its photos: sky.png (the far wall) and ref-rock.png (how the rock is painted).
Run from character/: python cave-gen/shapes.py"""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from rock import Canvas, H, W

OUT = Path("cave-gen")
ROCK, DARK, PALE, BLUE = (176, 172, 160), (128, 130, 128), (226, 216, 192), (70, 170, 232)


def curve(pts, n=10):
    """a smooth line through pts (Catmull-Rom)"""
    p = [pts[0], *pts, pts[-1]]; out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for t in (k / n for k in range(n)):
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out + [pts[-1]]


def spire(c, x, foot, h, w, fill=ROCK, seed=0, up=True):
    """a stalagmite standing at foot (up=False: a stalactite hanging from it), h tall, w wide: rings of flowstone, a blunt tip"""
    rnd = random.Random(seed); k = -1 if up else 1; L, R = [], []; n = max(4, round(h / 46))
    for i in range(n + 1):
        t = i / n; half = w / 2 * (1 - t) ** 0.85 + 5; ring = 1 if i % 2 else -0.6
        L.append((x - half - rnd.uniform(0, w * 0.06) * ring, foot + k * h * t)); R.append((x + half + rnd.uniform(0, w * 0.06) * ring, foot + k * h * t))
    c.stone(curve(L) + [(x, foot + k * (h + 9))] + curve(R[::-1]), fill, max(14, w * 0.36), seed=seed)


def crystal(c, x, foot, r, fill=BLUE):
    for a, L in ((-50, 0.62), (48, 0.66), (-24, 0.88), (22, 0.92), (0, 1.15)):
        t = math.radians(a); ux, uy = math.sin(t), -math.cos(t); nx, ny = -uy * r * 0.17, ux * r * 0.17; q = r * L
        up = lambda p: (p[0] + ux * q * 0.75, p[1] + uy * q * 0.75)
        tip, l, m, e = (x + ux * q, foot + uy * q), (x - nx, foot - ny), (x + nx * 0.15, foot + ny * 0.15), (x + nx, foot + ny)
        c.flat([l, up(l), tip, up(e), e], tuple(v * 0.72 for v in fill))  # its shaded side, then its lit one
        c.flat([(l[0] + 2, l[1]), up(l), tip, up(m), m], tuple(min(255, v * 1.12 + 26) for v in fill), 0)


def ground(c, y, amp, fill, seed):
    c.stone([(-5, 725)] + [(x, y + amp * math.sin(x / 90 + seed)) for x in range(-5, W + 6, 6)] + [(W + 5, 725)], fill, 30, seed=seed)


def boulder(c, x, y, rx, ry, fill, seed=0, rough=0.9):
    c.stone([(x + rx * math.cos(i / 40 * math.tau), y + ry * math.sin(i / 40 * math.tau)) for i in range(40)], fill, ry * 0.8, rough=rough, seed=seed)


def bar(c, x0, y0, x1, y1, fill): c.stone([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, max(4, min(x1 - x0, y1 - y0) / 2), 2, 0.4)


def mountains():
    """far: a row of stalagmites, a stone arch and big blue crystals"""
    c = Canvas(); f = (138, 158, 164)
    for i, (x, h, w) in enumerate(((60, 330, 150), (190, 190, 110), (300, 430, 180), (430, 230, 120), (905, 260, 130), (1010, 450, 200), (1130, 280, 130), (1235, 370, 150))):
        spire(c, x, 610, h, w, f, i)
    c.stone(curve([(500, 610), (520, 420), (572, 312), (668, 276), (766, 312), (822, 420), (838, 610)]) + curve([(752, 610), (742, 440), (704, 376), (668, 360), (632, 376), (598, 440), (590, 610)]), f, 34, seed=9)
    for x, r in ((250, 90), (470, 70), (860, 100), (1180, 80)): crystal(c, x, 612, r)
    ground(c, 588, 12, (112, 130, 136), 2); c.save("mountains")


def fields():
    """nearer: the birds'-nest collectors' bamboo scaffolds with lanterns, between thick stalagmites"""
    c = Canvas(); B, B2 = (206, 164, 92), (180, 138, 74)
    for i, (x, h, w) in enumerate(((90, 300, 200), (540, 390, 220), (660, 220, 130), (1130, 340, 210), (1250, 230, 140))): spire(c, x, 620, h, w, ROCK, i + 20)
    for x0, top, n in ((250, 180, 3), (830, 260, 2)):  # posts, decks, a ladder
        w = 170
        for x in (x0, x0 + w): bar(c, x - 9, top - 40, x + 9, 620, B)
        for i in range(n):
            y = top + i * 130
            for lx in (x0 + 60, x0 + 96): bar(c, lx - 5, y + 10, lx + 5, y + 132, B2)
            for r in range(5): bar(c, x0 + 56, y + 28 + r * 22, x0 + 100, y + 37 + r * 22, B2)
            bar(c, x0 - 24, y, x0 + w + 24, y + 18, B)
        boulder(c, x0 + w + 4, top + 48, 16, 22, (255, 206, 92))
    for x, r in ((190, 60), (480, 74), (750, 56), (1050, 80)): crystal(c, x, 622, r)
    for i, (x, rx) in enumerate(((40, 90), (700, 90), (1190, 100))): boulder(c, x, 616, rx, 48, DARK, i)
    ground(c, 612, 8, (146, 138, 122), 5); c.save("fields")


def front():
    c = Canvas()
    for i, (x, h, w) in enumerate(((60, 90, 56), (112, 56, 42), (430, 104, 64), (690, 64, 46), (742, 96, 58), (1060, 84, 52), (1240, 100, 60))): spire(c, x, 706, h, w, ROCK, i + 40)
    for x in (230, 560, 890, 1160):  # ferns
        for a in (-70, -46, -20, 8, 34, 60):
            t = math.radians(a); L = 118
            at = lambda k, o: (x + L * k * math.sin(t) + o * math.cos(t), 700 - L * k * math.cos(t) + o * math.sin(t) + 20 * k * k * abs(math.sin(t)))
            c.flat([at(0, 0), at(0.3, -11), at(0.6, -13), at(1, 0), at(0.6, 13), at(0.3, 11)], (82, 158, 78), 2)
    for x, r in ((330, 80), (800, 66), (990, 88)): crystal(c, x, 710, r)
    for i, (x, rx) in enumerate(((160, 60), (380, 74), (640, 60), (850, 66), (1110, 60))): boulder(c, x, 706, rx, 26, (118, 122, 122), i)
    ground(c, 692, 6, (104, 108, 110), 7); c.save("front")


def terrain():
    """a floor of flowstone: a thick pale lip that has run over the edge like wax, under it a cliff of layered limestone with hollows and
    crystals"""
    c = Canvas(); x0, x1, top, low = 40, 1240, 270, 560; rnd = random.Random(8)
    bar_ = lambda y, h, f: c.stone([(x, y + 8 * math.sin(x / 70 + y)) for x in range(x0 + 14, x1 - 13, 8)] + [(x, y + h + 7 * math.sin(x / 50 + y)) for x in range(x1 - 14, x0 + 13, -8)], f, 12, 2, 1.3, seed=y)
    c.stone([(x0 + 8, top + 20), (x1 - 8, top + 20), (x1 - 16, low), (x0 + 16, low)], (150, 128, 100), 24, rough=1.5)
    for y, h, f in ((410, 26, (184, 158, 120)), (478, 20, (120, 102, 84)), (520, 30, (168, 146, 112))): bar_(y, h, f)
    for x, y, rx, ry in ((210, 470, 56, 40), (560, 486, 66, 44), (890, 462, 60, 42), (1130, 492, 44, 34)): boulder(c, x, y, rx, ry, (66, 58, 56), 3)
    for x, r in ((212, 58), (566, 64), (892, 60)): crystal(c, x, 506, r)
    edge = [(x0, top + 24)]; x = x0 + 8  # the lip and its runs, one smooth line
    while x < x1 - 90:
        w, d = rnd.randint(34, 74), rnd.choice((34, 48, 70, 104, 140, 178))
        edge += [(x + w * 0.16, top + 44 + d * 0.7), (x + w * 0.5, top + 50 + d), (x + w * 0.84, top + 44 + d * 0.7), (x + w + 7, top + 46)]; x += w + 14
    c.stone([(x0 + 14, top), (x1 - 14, top), (x1, top + 24)] + curve(edge + [(x1 - 6, top + 44)], 8)[::-1], PALE, 20, rough=0.45, seed=4); c.save("terrain")


def floats():
    """left: the platform, a slab of limestone with crystals under it; right: a spider's web stretched between two stone horns, a trampoline"""
    c = Canvas(); y = 300
    for x, r in ((210, 90), (340, 130), (470, 96)): crystal(c, x, H - y - 60, r)
    c.a = c.a[::-1].copy()  # hanging: drawn upside down
    c.stone(curve([(76, y + 22), (84, y + 4), (100, y)]) + curve([(580, y), (598, y + 4), (606, y + 22), (596, y + 46), (520, y + 78), (430, y + 74), (350, y + 96), (250, y + 78), (160, y + 80), (88, y + 48), (76, y + 22)]), PALE, 30, rough=0.6, seed=2)
    for k in (-1, 1):  # the horns
        cx = 960 + k * 215
        c.stone(curve([(cx - 58, 520), (cx - 40 + k * 14, 400), (cx + k * 34 - 8, 300), (cx + k * 26 + 22, 300), (cx + 44 + k * 14, 410), (cx + 62, 520)]), ROCK, 24, seed=6)
    im = Image.fromarray(np.clip(c.a, 0, 255).astype(np.uint8)).resize((W * 2, H * 2)); d = ImageDraw.Draw(im); T = [i / 24 for i in range(25)]
    rows = [[(745 + 14 * j + (430 - 28 * j) * t, yy + sag * 4 * t * (1 - t)) for t in T] for j, (sag, yy) in enumerate(((16, 318), (30, 350), (44, 386), (56, 424)))]
    ups = [[r[i] for r in rows] for i in range(1, 24, 3)]
    for ink, more in (((52, 60, 72), 8), ((246, 250, 252), 0)):  # a dark line under each thread
        for j, r in enumerate(rows): d.line([(x * 2, yy * 2) for x, yy in r], fill=ink, width=20 - 3 * j + more, joint="curve")
        for r in ups: d.line([(x * 2, yy * 2) for x, yy in r], fill=ink, width=9 + more, joint="curve")
    im.resize((W, H), Image.LANCZOS).save(OUT / "floats.png")


def props():
    """the geode that hides the way into the secret room; the stalactite that falls; the ball of web the boss spits"""
    c = Canvas()
    c.stone(curve([(90, 562), (66, 440), (112, 300), (236, 218), (372, 230), (478, 322), (512, 450), (484, 562)]), ROCK, 60, 5)
    c.flat(curve([(150, 556), (136, 440), (176, 336), (262, 284), (352, 298), (424, 372), (440, 470), (424, 556)]), (40, 116, 184), 4)
    for x, y, r in ((160, 520, 60), (170, 430, 64), (214, 350, 60), (290, 312, 60), (370, 350, 60), (412, 430, 64), (420, 520, 60)): crystal(c, x, y + 26, r)
    c.flat(curve([(206, 562), (200, 460), (232, 396), (288, 366), (342, 392), (376, 460), (370, 562)]), (16, 30, 50), 4)
    spire(c, 760, 190, 380, 150, PALE, 5, up=False)
    boulder(c, 1080, 420, 92, 90, (236, 242, 246), 2, 0.1)
    im = Image.fromarray(np.clip(c.a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for q in range(-3, 4): d.arc([994, 334 + q * 9, 1166, 506 + q * 9], 200 + q * 12, 330 + q * 12, fill=(150, 168, 182), width=5)
    for q in range(-2, 3): d.arc([1000 + q * 16, 336, 1160 + q * 16, 504], 100, 250, fill=(178, 194, 204), width=4)
    im.save(OUT / "props.png")


def chimes():
    """the secret room's four singing crystals"""
    c = Canvas()
    for i, (x, f) in enumerate(((180, (44, 190, 196)), (490, (246, 186, 50)), (800, (96, 190, 84)), (1110, (232, 92, 52)))): boulder(c, x, 566, 110, 44, ROCK, i); crystal(c, x, 556, 300, f)
    c.save("chimes")


if __name__ == "__main__":
    a = Image.open("level6-gen/flareC.jpg").convert("RGB")
    a.crop((980, 0, 980 + 1271, 715)).resize((W, H), Image.LANCZOS).save(OUT / "sky.png")
    a.crop((1240, 180, 1240 + 960, 720)).resize((W, H), Image.LANCZOS).save(OUT / "ref-rock.png")
    names = ("mountains", "fields", "front", "terrain", "floats", "props", "chimes")
    for f in names: globals()[f]()
    sheet = Image.new("RGB", (1290, 735))
    for i, n in enumerate((*names, "sky", "ref-rock")):
        im = Image.open(OUT / f"{n}.png"); im.thumbnail((425, 240)); sheet.paste(im, (i % 3 * 430, i // 3 * 245))
    sheet.save(OUT / "see-layout.png")
