"""The first pictures for the gates and the portal (gen.sh): their layout in plain shapes, with the gold paw off the old gate.
KZMartMY redraws them and opens the doors. Run from character/: python gate-gen/layout.py"""
import math

from PIL import Image, ImageDraw

K, INK, GOLD = 2, (44, 24, 14), (244, 184, 48)
paw = Image.open("gate-gen/paw.png").convert("RGBA")


def new():
    im = Image.new("RGB", (1280 * K, 720 * K), (255, 0, 255))
    return im, ImageDraw.Draw(im)


def poly(d, pts, fill, w=9):
    p = [(x * K, y * K) for x, y in pts]
    d.polygon(p, fill=fill)
    d.line(p + p[:2], fill=INK, width=w * K, joint="curve")


def box(d, x0, y0, x1, y1, fill, w=9, r=0):
    d.rounded_rectangle((x0 * K, y0 * K, x1 * K, y1 * K), r * K, fill=fill, outline=INK, width=w * K)


def oval(d, x, y, rx, ry, fill, w=8):
    d.ellipse(((x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K), fill=fill, outline=INK, width=w * K)


def ring(d, x, y, r, colour, w):
    d.ellipse(((x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K), outline=colour, width=w * K)


def stroke(d, pts, fill, w):
    for c, n in ((INK, w + 16), (fill, w)):
        d.line([(x * K, y * K) for x, y in pts], fill=c, width=n * K, joint="curve")
        for x, y in (pts[0], pts[-1]):
            d.ellipse(((x - n / 2) * K, (y - n / 2) * K, (x + n / 2) * K, (y + n / 2) * K), fill=c)


def medal(im, x, y, r):
    p = paw.resize((2 * r * K, 2 * r * K), Image.LANCZOS)
    im.paste(p, ((x - r) * K, (y - r) * K), p)


def save(im, name):
    im.resize((1280, 720), Image.LANCZOS).save(f"gate-gen/{name}.png")


def carved():  # level 1: a carved Malay timber gate, crown top, two leaves
    im, d = new()
    W, D, L = (122, 62, 30), (92, 44, 22), (166, 92, 44)
    for s in (-1, 1):
        x0, x1 = sorted((640, 640 + s * 172))
        box(d, x0, 262, x1, 690, L, 8)
        a, b = sorted((640 + s * 24, 640 + s * 148))
        box(d, a, 292, b, 452, D, 6)
        box(d, a, 482, b, 662, D, 6)
        m = (a + b) / 2
        for cy in (372, 572):
            poly(d, [(m, cy - 58), (b - 14, cy), (m, cy + 58), (a + 14, cy)], GOLD, 5)
            oval(d, m, cy, 16, 16, (196, 40, 36), 4)
        oval(d, 640 + s * 13, 470, 10, 14, GOLD, 4)
    for s in (-1, 1):
        a, b = sorted((640 + s * 168, 640 + s * 250))
        m = (a + b) / 2
        box(d, a, 210, b, 690, W)
        box(d, a - 12, 640, b + 12, 692, D)
        for y in range(330, 620, 84):
            poly(d, [(m, y - 32), (b - 18, y), (m, y + 32), (a + 18, y)], GOLD, 5)
        poly(d, [(m, 96), (b - 4, 178), (b - 16, 214), (a + 16, 214), (a + 4, 178)], GOLD, 8)
    poly(d, [(372, 262), (372, 214), (450, 196), (520, 120), (592, 104), (640, 30), (688, 104), (760, 120), (830, 196), (908, 214), (908, 262)], W)
    for s in (-1, 1):
        for x, y, r in ((226, 236, 17), (170, 214, 22), (116, 172, 27)):
            oval(d, 640 + s * x, y, r, r, GOLD, 5)
            oval(d, 640 + s * x, y, r * .4, r * .4, D, 3)
    medal(im, 640, 160, 58)
    save(im, "gate1")


def orchard():  # level 2: two fruit trees bowed into an arch, a rattan blind between them
    im, d = new()
    T, G = (134, 84, 44), [(72, 150, 44), (98, 180, 56), (56, 126, 40)]
    box(d, 470, 236, 810, 690, (226, 178, 98), 8)
    for i in range(-14, 12):
        for s in (1, -1):
            pts = [(640 + s * (-166 + i * 30 + t), 242 + t) for t in range(0, 442, 6) if abs(-166 + i * 30 + t) < 162]
            if len(pts) > 1: d.line([(a * K, b * K) for a, b in pts], fill=(178, 120, 54), width=6 * K)
    box(d, 462, 216, 818, 254, (190, 130, 62), 8, 14)
    box(d, 462, 660, 818, 692, (190, 130, 62), 8, 10)
    for s in (-1, 1):
        stroke(d, [(640 + s * x, y) for x, y in ((214, 688), (206, 560), (222, 430), (206, 300), (140, 204), (40, 150))], T, 62)
        poly(d, [(640 + s * x, y) for x, y in ((170, 692), (188, 632), (250, 632), (286, 692))], T, 8)
    for s in (-1, 1):
        for i, (x, y, r) in enumerate(((286, 250, 62), (250, 170, 76), (160, 110, 80), (60, 82, 66))):
            oval(d, 640 + s * x, y, r, r * .86, G[i % 3], 9)
    for x, y in ((372, 292), (468, 206), (842, 176)):
        oval(d, x, y, 30, 36, (150, 176, 52), 7)
        for a in range(0, 360, 45):
            oval(d, x + 17 * math.cos(math.radians(a)), y + 20 * math.sin(math.radians(a)), 5, 5, (104, 128, 34), 2)
    for x, y in ((420, 118), (908, 288), (790, 92)): oval(d, x, y, 25, 34, (252, 186, 40), 7)
    for x, y in ((360, 206), (386, 222), (922, 196), (896, 212), (520, 76)): oval(d, x, y, 19, 19, (214, 40, 46), 6)
    medal(im, 640, 120, 58)
    save(im, "gate2")


def wreck():  # level 3: a wreck's ribs and planks with coral, a door with a ship's wheel
    im, d = new()
    P, Q, C, W = (142, 104, 72), (176, 136, 96), [(240, 96, 84), (250, 150, 170), (246, 164, 60)], (188, 108, 48)
    poly(d, [(470, 690), (470, 380), (520, 280), (640, 214), (760, 280), (810, 380), (810, 690)], Q)
    for x in (526, 583, 697, 754):
        d.line([(x * K, (262 if 540 < x < 740 else 330) * K), (x * K, 686 * K)], fill=(112, 78, 52), width=6 * K)
    d.line([(640 * K, 220 * K), (640 * K, 686 * K)], fill=INK, width=9 * K)
    box(d, 474, 596, 806, 634, (120, 122, 128), 7)
    for a in range(0, 360, 45):
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        stroke(d, [(640, 440), (640 + 122 * x, 440 + 122 * y)], W, 13)
    for r, c, w in ((92, INK, 33), (84, W, 17)): ring(d, 640, 440, r, c, w)
    oval(d, 640, 440, 28, 28, GOLD, 7)
    for s in (-1, 1):
        stroke(d, [(640 + s * x, y) for x, y in ((214, 686), (226, 540), (212, 400), (160, 270), (84, 180), (0, 120))], P, 66)
        for y0, x in ((330, 236), (440, 262), (550, 262)):
            poly(d, [(640 + s * (x - 50), y0), (640 + s * (x + 46), y0 - 14), (640 + s * (x + 36), y0 + 34), (640 + s * (x - 50), y0 + 44)], Q, 7)
        for i, (x, y, h) in enumerate(((190, 690, 96), (236, 690, 150), (290, 690, 110))):
            for a in (-26, 0, 26): stroke(d, [(640 + s * x, y - 8), (640 + s * (x + a), y - h)], C[i], 17)
        oval(d, 640 + s * 166, 296, 20, 20, (250, 222, 190), 6)
    poly(d, [(640, 22), (708, 92), (694, 190), (640, 226), (586, 190), (572, 92)], P)
    medal(im, 640, 126, 56)
    save(im, "gate3")


def stone():  # level 4: an old stone gate, a slab that rises (the roots over it are left to the prompt)
    im, d = new()
    S, H, R, M = (128, 138, 130), (158, 168, 156), (120, 80, 48), (92, 160, 62)
    box(d, 478, 226, 802, 690, (104, 116, 112), 9)
    for y in (330, 450, 570): d.line([(486 * K, y * K), (794 * K, y * K)], fill=(78, 90, 88), width=6 * K)
    for r in (96, 66, 36): ring(d, 640, 450, r, (64, 200, 190), 11)
    for s in (-1, 1):
        for i, (y0, y1, x) in enumerate(((566, 692, 286), (430, 566, 264), (300, 430, 274), (214, 300, 258))):
            a, b = sorted((640 + s * 160, 640 + s * x))
            box(d, a, y0, b, y1, (S, H)[i % 2], 9, 12)
    box(d, 340, 108, 940, 228, H, 10, 16)
    box(d, 416, 48, 864, 116, S, 9, 14)
    for x0, y, w in ((352, 100, 170), (720, 100, 200), (430, 40, 120), (736, 42, 110)): box(d, x0, y, x0 + w, y + 26, M, 6, 13)
    medal(im, 640, 164, 58)
    save(im, "gate4")


def portal():  # the Special World: a ring of carved stone on two steps, a teal swirl
    im, d = new()
    cx, cy = 640, 338
    at = lambda r, deg: (cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg)))
    box(d, 410, 640, 870, 692, (132, 142, 140), 9, 10)
    box(d, 470, 596, 810, 648, (160, 170, 166), 9, 10)
    oval(d, cx, cy, 304, 304, (150, 160, 158), 11)
    for i in range(12):
        d.line([(x * K, y * K) for x, y in (at(222, i * 30 + 15), at(298, i * 30 + 15))], fill=INK, width=7 * K)
        x, y = at(261, i * 30)
        oval(d, x, y, 25, 25, GOLD, 6)
        oval(d, x, y, 10, 10, (30, 150, 146), 4)
    oval(d, cx, cy, 226, 226, GOLD, 8)
    oval(d, cx, cy, 208, 208, (14, 104, 112), 8)
    for k, (c, w) in enumerate((((30, 176, 172), 40), ((126, 236, 220), 20), ((236, 255, 250), 8))):
        for arm in range(3):
            d.line([(x * K, y * K) for x, y in (at(r, arm * 120 + r * 1.9 + k * 9) for r in range(8, 178, 4))], fill=c, width=w * K, joint="curve")
    d.ellipse(((cx - 24) * K, (cy - 24) * K, (cx + 24) * K, (cy + 24) * K), fill=(244, 255, 252))
    save(im, "portal")


def sluice():  # level 5: a river lock of old timber, mangrove roots over it, a bamboo door that rises
    im, d = new()
    T, U, R = (172, 128, 82), (142, 102, 66), (128, 92, 64)
    box(d, 478, 226, 802, 690, (212, 176, 104), 9)
    for x in range(506, 800, 34): d.line([(x * K, 232 * K), (x * K, 684 * K)], fill=(150, 112, 58), width=6 * K)
    for y in (300, 450, 610): box(d, 478, y - 15, 802, y + 15, U, 7)
    for s in (-1, 1):
        a, b = sorted((640 + s * 160, 640 + s * 232)); box(d, a, 150, b, 692, T, 9, 8)
        for x1, y1 in ((330, 690), (292, 690), (258, 690)): stroke(d, [(640 + s * (232 + (x1 - 232) * (1 - (1 - t) ** 2)), 330 + (y1 - 330) * t ** 1.7) for t in [i / 14 for i in range(15)]], R, 24)
    box(d, 372, 96, 908, 214, T, 10, 14)
    for s in (-1, 1): stroke(d, [(640 + s * x, y) for x, y in ((300, 214), (292, 120), (240, 66), (150, 50), (70, 62))], R, 30)
    for s in (-1, 1):
        for x, y in ((300, 92), (252, 40), (180, 26)): oval(d, 640 + s * x, y, 44, 26, (96, 172, 78), 6)
    medal(im, 640, 154, 58)
    save(im, "gate5")


import sys  # noqa: E402
for f in (carved, orchard, wreck, stone, sluice, portal):
    if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f()
