"""Rough layout pictures of level 5's scenery (flat shapes on magenta) for KZMart to redraw as finished art (gen.sh).
Run from character/: python mangrove-gen/layout.py"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path("mangrove-gen")
W, H, K = 1280, 720, 2  # drawn at twice the size
INK = (38, 30, 26)


def new():
    im = Image.new("RGB", (W * K, H * K), (255, 0, 255))
    d = ImageDraw.Draw(im)
    s = lambda pts: [(x * K, y * K) for x, y in pts]  # noqa: E731
    return im, d, s


def poly(d, s, pts, fill, w=3):
    d.polygon(s(pts), fill=fill)
    if w:
        d.line(s([*pts, pts[0]]), fill=INK, width=w * K, joint="curve")


def crown(d, x, y, r, fill, seed):
    rnd = random.Random(seed)
    blobs = [(x + r * 0.75 * math.cos(a), y + r * 0.42 * math.sin(a), r * rnd.uniform(0.42, 0.55)) for a in [i * math.tau / 9 for i in range(9)]] + [(x, y, r * 0.7)]
    for grow, c in ((3, INK), (0, fill)):
        for bx, by, br in blobs:
            d.ellipse([(bx - br - grow) * K, (by - br * 0.8 - grow) * K, (bx + br + grow) * K, (by + br * 0.8 + grow) * K], fill=c)


def roots(d, s, x, y, foot, spread, n=7, col=(122, 84, 58), w=7):
    """a mangrove's stilt roots: arches from the trunk at y down to the water at foot"""
    for i in range(n):
        dx = (i - (n - 1) / 2) / ((n - 1) / 2) * spread
        pts = [(x + dx * (1 - (1 - t) ** 2), y + (foot - y) * t ** 1.6) for t in [j / 12 for j in range(13)]]
        d.line(s(pts), fill=INK, width=(w + 4) * K, joint="curve")
        d.line(s(pts), fill=col, width=w * K, joint="curve")


def mountains():
    im, d, s = new()
    wave = lambda x, a, b, p: a + b * math.sin(x / W * math.tau * 2 + p) + b * 0.5 * math.sin(x / W * math.tau * 5 + p * 2)  # noqa: E731
    xs = range(0, W + 1, 8)
    poly(d, s, [(-5, 460)] + [(x, wave(x, 250, 30, 0.3)) for x in xs] + [(W + 5, 460)], (150, 196, 190))
    # two steep limestone hills far off
    for x, h, w in ((330, 170, 80), (930, 145, 95)):
        poly(d, s, [(x - w, 330), (x - w * 0.8, h + 60), (x - w * 0.3, h), (x + w * 0.35, h + 8), (x + w * 0.8, h + 70), (x + w, 330)], (176, 198, 186))
    poly(d, s, [(-5, 460)] + [(x, wave(x, 340, 16, 2.0)) for x in xs] + [(W + 5, 460)], (92, 160, 120))
    poly(d, s, [(-5, 470)] + [(x, wave(x, 398, 12, 4.2)) for x in xs] + [(W + 5, 470)], (58, 128, 82))
    d.rectangle([0, 440 * K, W * K, H * K], fill=(74, 160, 170))
    for i in range(26):
        rnd = random.Random(i); x, y = rnd.randint(0, W - 160), rnd.randint(455, 705)
        d.line(s([(x, y), (x + rnd.randint(50, 150), y)]), fill=(150, 214, 214), width=4 * K)
    im.resize((W, H), Image.LANCZOS).save(OUT / "mountains.png")


def fields():
    im, d, s = new()
    d.rectangle([0, 470 * K, W * K, H * K], fill=(62, 142, 140))
    for i in range(40):
        rnd = random.Random(i + 50); x, y = rnd.randint(0, W - 160), rnd.randint(500, 712)
        d.line(s([(x, y), (x + rnd.randint(40, 140), y)]), fill=(140, 208, 196), width=4 * K)
    for i, (x, top, foot, r) in enumerate(((110, 250, 500, 105), (330, 300, 492, 80), (560, 235, 505, 110), (1010, 290, 494, 85), (1190, 240, 505, 100))):
        d.line(s([(x, top + 30), (x, foot - 70)]), fill=INK, width=30 * K); d.line(s([(x, top + 30), (x, foot - 70)]), fill=(122, 84, 58), width=22 * K)
        roots(d, s, x, foot - 95, foot + 8, r * 0.95)
        crown(d, x, top, r, ((74, 158, 70), (96, 176, 78))[i % 2], i)
    # a small fishing hut on stilts between the trees, and its sampan
    for x in (740, 790, 840, 890):
        d.line(s([(x, 430), (x, 512)]), fill=INK, width=12 * K); d.line(s([(x, 430), (x, 512)]), fill=(140, 100, 66), width=6 * K)
    poly(d, s, [(728, 425), (904, 425), (904, 440), (728, 440)], (164, 120, 78))
    poly(d, s, [(752, 360), (880, 360), (880, 425), (752, 425)], (188, 142, 92))
    poly(d, s, [(728, 364), (764, 306), (868, 306), (904, 364)], (206, 164, 92))
    poly(d, s, [(796, 378), (836, 378), (836, 425), (796, 425)], (84, 58, 44))
    poly(d, s, [(640, 530), (760, 530), (738, 556), (662, 556)], (60, 130, 170))
    for x, y in ((210, 590), (450, 640), (900, 600), (1080, 660)):
        d.ellipse([(x - 46) * K, (y - 12) * K, (x + 46) * K, (y + 12) * K], fill=(96, 176, 78), outline=INK, width=3 * K)
    im.resize((W, H), Image.LANCZOS).save(OUT / "fields.png")


def front():
    im, d, s = new()
    poly(d, s, [(-5, 725)] + [(x, 676 + 9 * math.sin(x / 55)) for x in range(0, W + 1, 8)] + [(W + 5, 725)], (92, 78, 70))
    rnd = random.Random(7)
    for x in range(20, W, 34):  # pencil roots
        h = rnd.randint(16, 44)
        poly(d, s, [(x - 5, 690), (x, 690 - h), (x + 5, 690)], (130, 100, 78), 2)
    for x in (120, 520, 900, 1190):  # nipah fronds
        for a in (-62, -36, -12, 14, 40, 64):
            t = math.radians(a); L = 150
            tip = (x + L * math.sin(t), 688 - L * math.cos(t) * 0.95)
            nx, ny = math.cos(t) * 15, math.sin(t) * 15
            mid = ((x + tip[0]) / 2, (688 + tip[1]) / 2)
            poly(d, s, [(x, 688), (mid[0] - nx, mid[1] - ny), tip, (mid[0] + nx, mid[1] + ny)], (86, 170, 74), 2)
    for x in (300, 700, 1050):  # mangrove seedlings
        d.line(s([(x, 688), (x, 610)]), fill=(122, 84, 58), width=8 * K)
        for dx, dy in ((-26, -8), (26, -8), (-18, -34), (18, -34), (0, -50)):
            d.ellipse([(x + dx - 17) * K, (612 + dy - 9) * K, (x + dx + 17) * K, (612 + dy + 9) * K], fill=(120, 196, 90), outline=INK, width=2 * K)
    for x in (400, 800):
        d.ellipse([(x - 44) * K, 648 * K, (x + 44) * K, 704 * K], fill=(150, 150, 148), outline=INK, width=3 * K)
    im.resize((W, H), Image.LANCZOS).save(OUT / "front.png")


def terrain():
    """a boardwalk: worn planks end on, on beams, over grey mud held by mangrove roots"""
    im, d, s = new()
    x0, x1, top, low = 40, 1240, 270, 560
    poly(d, s, [(x0 + 12, top + 44), (x1 - 12, top + 44), (x1 - 26, low), (x0 + 26, low)], (104, 90, 86))
    for i in range(15):
        x = x0 + 60 + i * 78
        roots(d, s, x, top + 50, low - 6, 44, 4, (150, 108, 76), 9)
    poly(d, s, [(x0 + 4, top + 28), (x1 - 4, top + 28), (x1 - 4, top + 52), (x0 + 4, top + 52)], (128, 92, 62))
    n = 30; w = (x1 - x0) / n
    for i in range(n):
        poly(d, s, [(x0 + i * w, top), (x0 + (i + 1) * w, top), (x0 + (i + 1) * w, top + 30), (x0 + i * w, top + 30)], ((206, 172, 124), (190, 154, 108), (216, 184, 140))[i % 3])
    im.resize((W, H), Image.LANCZOS).save(OUT / "terrain.png")


def floats():
    """left: the raft on two blue drums (the platform); right: the log that sinks underfoot"""
    im, d, s = new()
    x0, x1, y = 70, 610, 300
    for x in (190, 490):
        d.rounded_rectangle([(x - 88) * K, (y + 40) * K, (x + 88) * K, (y + 128) * K], 26 * K, fill=(48, 116, 196), outline=INK, width=4 * K)
        for dx in (-42, 0, 42):
            d.line(s([(x + dx, y + 42), (x + dx, y + 126)]), fill=(30, 82, 150), width=6 * K)
    poly(d, s, [(x0, y), (x1, y), (x1, y + 44), (x0, y + 44)], (196, 156, 104), 4)
    for i in range(1, 9):
        x = x0 + i * (x1 - x0) / 9
        d.line(s([(x, y), (x, y + 44)]), fill=INK, width=3 * K)
    for x in (120, 560):
        d.line(s([(x - 8, y - 2), (x - 8, y + 48)]), fill=(232, 214, 170), width=12 * K)
    x0, x1 = 700, 1220
    d.rounded_rectangle([x0 * K, y * K, x1 * K, (y + 104) * K], 50 * K, fill=(126, 96, 74), outline=INK, width=4 * K)
    d.ellipse([(x1 - 66) * K, y * K, x1 * K, (y + 104) * K], fill=(214, 180, 132), outline=INK, width=4 * K)
    d.ellipse([(x1 - 48) * K, (y + 28) * K, (x1 - 18) * K, (y + 76) * K], outline=(150, 112, 76), width=4 * K)
    poly(d, s, [(x0 + 40, y + 2), (x1 - 90, y + 2), (x1 - 120, y + 26), (x0 + 200, y + 20), (x0 + 70, y + 30)], (112, 168, 74), 2)
    im.resize((W, H), Image.LANCZOS).save(OUT / "floats.png")


def hull():
    """the upturned boat that sinks underfoot, in place of floats' log, too like level 4's platform"""
    im, d, s = new()
    y = 300
    poly(d, s, [(222, y + 8), (250, y), (1030, y), (1058, y + 8), (1078, y + 70), (1090, y + 150), (190, y + 150), (202, y + 70)], (196, 62, 44), 5)
    poly(d, s, [(196, y + 104), (1084, y + 104), (1090, y + 150), (190, y + 150)], (238, 226, 200), 5)
    d.line(s([(204, y + 76), (1076, y + 76)]), fill=(150, 40, 30), width=5 * K)
    poly(d, s, [(250, y - 12), (1030, y - 12), (1046, y + 6), (234, y + 6)], (122, 84, 54), 5)
    im.resize((W, H), Image.LANCZOS).save(OUT / "hull.png")


def props():
    """the sampan of the secret room; the fish trap that leads into it; the mud ball the boss spits"""
    im, d, s = new()
    poly(d, s, [(60, 380), (110, 418), (560, 418), (640, 356), (600, 486), (540, 520), (150, 520), (96, 478)], (52, 140, 150), 4)
    poly(d, s, [(110, 418), (560, 418), (552, 436), (118, 436)], (226, 178, 74), 3)
    d.line(s([(560, 418), (560, 250)]), fill=INK, width=14 * K); d.line(s([(560, 418), (560, 250)]), fill=(150, 104, 66), width=8 * K)
    d.ellipse([(530) * K, 244 * K, 590 * K, 316 * K], fill=(255, 206, 92), outline=INK, width=4 * K)
    x, w = 860, 120
    poly(d, s, [(x - w * 0.62, 240), (x + w * 0.62, 240), (x + w, 420), (x + w * 0.86, 560), (x - w * 0.86, 560), (x - w, 420)], (206, 160, 92), 4)
    for i in range(-4, 5):
        d.line(s([(x + i * 17, 244), (x + i * 27, 420), (x + i * 23, 556)]), fill=(140, 98, 58), width=4 * K)
    for y, k in ((300, 0.78), (360, 0.9), (420, 1), (490, 0.94)):
        d.line(s([(x - w * k, y), (x + w * k, y)]), fill=(120, 80, 50), width=8 * K)
    d.ellipse([(x - w * 0.66) * K, 216 * K, (x + w * 0.66) * K, 266 * K], fill=(58, 40, 34), outline=INK, width=5 * K)
    d.ellipse([1080 * K, 400 * K, 1220 * K, 540 * K], fill=(112, 88, 72), outline=INK, width=4 * K)
    d.ellipse([1110 * K, 424 * K, 1156 * K, 456 * K], fill=(160, 134, 112))
    im.resize((W, H), Image.LANCZOS).save(OUT / "props.png")


def water():
    im, d, s = new()
    pts = [(x, 250 + 10 * math.sin(x / W * math.tau * 8)) for x in range(0, W + 1, 4)]
    poly(d, s, [(-5, 725), *pts, (W + 5, 725)], (58, 150, 150), 0)
    d.line(s(pts), fill=(214, 246, 240), width=10 * K)
    for i in range(34):
        rnd = random.Random(i + 9); x, y = rnd.randint(0, W - 160), rnd.randint(300, 700)
        d.line(s([(x, y), (x + rnd.randint(50, 150), y)]), fill=(116, 200, 194), width=5 * K)
    im.resize((W, H), Image.LANCZOS).save(OUT / "water.png")


if __name__ == "__main__":
    for f in (mountains, fields, front, terrain, floats, props, water):
        f()
    sheet = Image.new("RGB", (1290, 1100))
    for i, n in enumerate(("mountains", "fields", "front", "terrain", "floats", "props", "water")):
        im = Image.open(OUT / f"{n}.png"); im.thumbnail((425, 240)); sheet.paste(im, (i % 3 * 430, i // 3 * 245))
    sheet.crop((0, 0, 1290, 735)).save(OUT / "see-layout.png")
