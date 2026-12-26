"""The Select Level screen's first pictures for KZMartMY (gen.sh), in flat shapes and the game's own colours; it paints them.
  map/ground.png  the meadow, sky, bay and road, with no places on it (those are clips of their own)
  map/up.png, map/low.png   six round pieces of grass each, for the places to stand on; the last of up.png is the bay's boat
  map/stage.png   the stage a level stands on, open and locked; map/nums.png the ten numbers for its shield; map/stops.png the two stars
  map/bits.png    the character screen's locked stone, the back and close buttons (and two stars no longer used)
  map/signs.png   the title signs of this screen and of the character screen
The road and its stops are final/game.html's MAP_ROAD and MAP_STOPS, printed here. Run from character/: python map/layout.py"""
import base64
import io
import math
import re

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator

K, W, H = 2, 1280, 720
INK, GOLD, TEAL, CREAM = (44, 24, 14), (246, 190, 52), (32, 132, 140), (255, 246, 222)
GRASS, DARK, ROAD, EDGE = (158, 212, 92), (104, 172, 66), (246, 222, 164), (198, 150, 86)
XS, ROWS = (0.17, 0.335, 0.5, 0.665, 0.83), (0.395, 0.695)
STOPS = [(x * W, ROWS[0] * H) for x in XS] + [(x * W, ROWS[1] * H) for x in reversed(XS)]


def new(c):
    global im, d
    im = Image.new("RGB", (W * K, H * K), c); d = ImageDraw.Draw(im)


def s(*v): return [x * K for x in v]
def oval(x, y, rx, ry, c, line=0): d.ellipse(s(x - rx, y - ry, x + rx, y + ry), fill=c, outline=INK if line else None, width=line * K)
def poly(p, c, line=0):
    p = [(x * K, y * K) for x, y in p]; d.polygon(p, fill=c)
    if line: d.line(p + p[:2], fill=INK, width=line * K, joint="curve")
def save(n): im.resize((W, H), Image.LANCZOS).save(f"map/{n}.png")


def road():
    """the road's middle line: along the top row, round the right side, back along the lower one, in soft waves"""
    (x4, y4), (_, y5) = STOPS[4], STOPS[5]
    r = (y5 - y4) / 2
    p = [(-20, y4 + 18)] + STOPS[:5] + [(x4 + math.sin(a) * r * 1.02, y4 + r - math.cos(a) * r) for a in [i * math.pi / 40 for i in range(1, 40)]] + STOPS[5:] + [(-20, y5 + 18)]
    out, up = [], 1
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        n = max(1, round(math.hypot(x1 - x0, y1 - y0) / 6)); wave = 11 * up if n > 10 else 0; up = -up if n > 10 else up
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n + math.sin(i / n * math.pi) * wave) for i in range(n)]
    return out + [p[-1]]


def star(x, y, r, c, line=5):
    poly([(x + math.sin(i * math.pi / 5) * r * (0.5 if i % 2 else 1), y - math.cos(i * math.pi / 5) * r * (0.5 if i % 2 else 1)) for i in range(10)], c, line)


def ground():
    new((150, 218, 246))
    for x, y, rx in ((190, 48, 90), (1050, 40, 110), (700, 26, 60)): oval(x, y, rx, 20, (244, 252, 255))
    for x, y, rx, ry, c in ((60, 130, 250, 66, (126, 194, 158)), (360, 126, 190, 46, (142, 208, 168)), (960, 122, 220, 60, (132, 200, 162)), (1230, 134, 220, 70, (120, 188, 150))): oval(x, y, rx, ry, c)
    d.rectangle(s(0, 128, W, H), fill=GRASS)
    d.rectangle(s(470, 98, 810, 130), fill=(52, 158, 206))  # the bay, open to the sea
    for rx, ry, c in ((172, 66, (250, 232, 180)), (152, 54, (118, 214, 226)), (138, 44, (52, 158, 206))): d.pieslice(s(640 - rx, 129 - ry, 640 + rx, 129 + ry), 0, 180, fill=c)
    for x, y, r in ((40, 706, 62), (150, 730, 52), (1130, 734, 50), (1244, 706, 62)):
        for i in (-1, 0, 1): oval(x + i * r * 0.7, y - (i == 0) * r * 0.3, r * 0.62, r * 0.55, DARK)
    for c, w in ((EDGE, 60), (ROAD, 49)):  # no round clearings: they came back as stone medals all over the meadow
        for x, y in road(): oval(x, y, w / 2, w * 0.4, c)
    save("ground")


def discs(name, boat):
    new((255, 0, 255))
    for i in range(6):
        x, y = 213 + i % 3 * 427, 286 + i // 3 * 350
        if i == 5 and boat:
            poly([(x - 110, y - 60), (x + 116, y - 66), (x + 74, y + 4), (x - 70, y + 4)], (32, 132, 140), 6); poly([(x - 114, y - 72), (x + 122, y - 78), (x + 112, y - 54), (x - 104, y - 50)], (206, 60, 46), 5)
            poly([(x - 6, y - 262), (x + 4, y - 262), (x + 4, y - 70), (x - 6, y - 70)], (126, 82, 46), 4); poly([(x + 8, y - 250), (x + 96, y - 96), (x + 8, y - 90)], CREAM, 5)
            continue
        oval(x, y + 16, 168, 44, (132, 84, 46), 5); oval(x, y, 168, 44, (122, 186, 66), 5)
    save(name)


def baloo(px):
    """the game's own font, out of game.html"""
    woff = TTFont(io.BytesIO(base64.b64decode(re.search(r"data:font/woff;base64,([^)\"]+)", open("final/game.html", encoding="utf-8").read())[1])))
    woff.flavor = None; ttf = io.BytesIO(); woff.save(ttf); ttf.seek(0)
    return ImageFont.truetype(ttf, px * K)


def signs():
    new((255, 0, 255))
    for x, y, word, px in ((190, 190, "SELECT LEVEL", 118), (90, 530, "SELECT CHARACTER", 100)):
        for g, c in ((0, INK), (8, (122, 74, 40)), (30, (226, 176, 70)), (36, (206, 146, 84))):
            d.rounded_rectangle(s(x + g, y - 90 + g, 1280 - x - g, y + 90 - g), (44 - g * 0.6) * K, fill=c)
        for a in range(5): oval(x + 22 + math.sin(a * 1.257) * 30, y - 72 - math.cos(a * 1.257) * 30, 26, 26, (214, 52, 44), 4)
        for dx, dy in ((-62, -4), (52, -36), (-20, 60)): oval(x + 22 + dx, y - 72 + dy, 30, 14, (84, 158, 60), 4)
        for i in range(7): oval(1200 - x + i * 12, y - 104 + (i - 3) ** 2 * 2.4, 11, 8, GOLD, 3)
        f = baloo(px); b = d.textbbox((0, 0), word, font=f)
        d.text((640 * K - (b[0] + b[2]) / 2, y * K - (b[1] + b[3]) / 2), word, font=f, fill=CREAM, stroke_width=8 * K, stroke_fill=INK)
    save("signs")


def fat(x, y, r, c, inner=0.6):
    """a chubby star with round points"""
    p = [((x + math.sin(i * math.pi / 5) * r * (inner if i % 2 else 1)) * K, (y - math.cos(i * math.pi / 5) * r * (inner if i % 2 else 1)) * K) for i in range(10)]
    for w, q in ((52, INK), (36, c)):
        d.line(p + p[:2], fill=q, width=w * K, joint="curve")
        for u, v in p: d.ellipse((u - w * K / 2, v - w * K / 2, u + w * K / 2, v + w * K / 2), fill=q)
    d.polygon(p, fill=c)


def blend(p, stops, across=False):
    """a polygon filled with a run of colours, top to bottom (or left to right)"""
    m = Image.new("L", im.size); ImageDraw.Draw(m).polygon([(x * K, y * K) for x, y in p], fill=255); x0, y0, x1, y1 = m.getbbox()
    n = x1 - x0 if across else y1 - y0; strip = Image.new("RGB", (n, 1))
    for i in range(n):
        t = i / n * (len(stops) - 1); j = int(t); f = t - j; q = stops[min(j + 1, len(stops) - 1)]
        strip.putpixel((i, 0), tuple(round(u + (v - u) * f) for u, v in zip(stops[j], q)))
    im.paste((strip if across else strip.rotate(-90, expand=True)).resize((x1 - x0, y1 - y0)), (x0, y0), m.crop((x0, y0, x1, y1)))


def stage():
    """what a level stands on: a low round stage with an empty shield in front, open and still locked"""
    new((255, 0, 255))
    def ring(x, y, rx, ry, a0=0, a1=360): return [(x + math.cos(math.radians(a)) * rx, y + math.sin(math.radians(a)) * ry) for a in range(a0, a1 + 1, 3)]
    def shield(x, y, w, h):  # curved: two horns on top, bellied sides, one point below
        def run(*p): u, v = PchipInterpolator(range(len(p)), p)(np.linspace(0, len(p) - 1, 40)).T; return list(zip(u, v))
        half = run((0, 0.05), (0.3, 0.07), (0.65, 0.03), (1, -0.1)) + run((1, -0.1), (0.98, 0.14), (0.99, 0.42), (0.86, 0.7), (0.5, 0.92), (0, 1.05))
        return [(x + u * w, y + v * h) for u, v in half] + [(x - u * w, y + v * h) for u, v in half[::-1]]
    gold, stone = ((255, 244, 170), (250, 200, 62), (206, 128, 24)), ((214, 220, 208), (158, 166, 154), (98, 106, 98))
    for x, rim, wall, top, face in ((322, gold, ((112, 62, 30), (206, 138, 72), (228, 164, 92), (176, 108, 54), (96, 52, 26)), ((24, 132, 142), (64, 204, 200), (128, 236, 222)), ((10, 62, 76), (22, 104, 116), (40, 150, 156))),
                                    (958, stone, ((74, 82, 76), (136, 144, 134), (150, 158, 146), (118, 126, 116), (66, 72, 66)), ((112, 120, 112), (146, 154, 142), (174, 182, 168)), ((52, 58, 56), (76, 84, 80), (98, 106, 100)))):
        y, d_ = 230, 84
        body = lambda g: ring(x, y, 298 + g, 104 + g, 180, 360) + ring(x, y + d_, 298 + g, 104 + g, 0, 180)
        blend(body(7), (INK, INK)); blend(body(0), wall, True)
        low = ring(x, y + d_, 298, 104, 0, 180) + ring(x, y + d_ - 20, 298, 104, 0, 180)[::-1]
        blend(low, rim[::-1] + rim, True); d.line([(u * K, v * K) for u, v in ring(x, y + d_ - 20, 298, 104, 0, 180)], fill=INK, width=5 * K)
        blend(ring(x, y + 13, 303, 108), (INK, INK)); blend(ring(x, y + 8, 298, 104), (rim[2], rim[2])); blend(ring(x, y, 298, 102), rim)  # the rim, thick and round
        blend(ring(x, y, 252, 80), (INK, INK)); blend(ring(x, y + 3, 246, 75), top)
        for a in (28, 48, 132, 152):  # studs
            u, v = x + math.cos(math.radians(a)) * 294, y + 50 + math.sin(math.radians(a)) * 104; oval(u, v, 12, 13, rim[2], 4); oval(u - 2, v - 3, 6, 6, rim[0])
        blend(shield(x, 262, 160, 232), (INK, INK)); blend(shield(x, 270, 151, 216), rim); blend(shield(x, 292, 124, 176), (INK, INK)); blend(shield(x, 298, 118, 165), face)
        oval(x, 270, 26, 24, INK); oval(x, 270, 20, 18, rim[1]); oval(x - 4, 265, 10, 7, rim[0])  # its boss
    x = 958  # the padlock
    d.arc(s(x - 38, 312, x + 38, 400), 180, 360, fill=INK, width=26 * K); d.arc(s(x - 32, 318, x + 32, 398), 180, 360, fill=(222, 228, 230), width=14 * K)
    q = [(x - 54, 364), (x + 54, 364), (x + 54, 440), (x - 54, 440)]
    d.rounded_rectangle(s(x - 61, 357, x + 61, 447), 16 * K, fill=INK); blend(q, gold); oval(x, 394, 11, 11, INK); d.rectangle(s(x - 5, 396, x + 5, 422), fill=INK)
    save("stage")


def stars():
    new((255, 0, 255)); fat(320, 556, 108, GOLD); fat(960, 556, 108, (96, 72, 54)); save("stops")


def nums():
    f = baloo(190)
    new((255, 0, 255))
    for i in range(10):
        x, y = 138 + i % 5 * 251, 170 + i // 5 * 290  # the lower row stays above the clip maker's faint star
        b = d.textbbox((0, 0), str(i + 1), font=f)
        d.text((x * K - (b[0] + b[2]) / 2, y * K - (b[1] + b[3]) / 2), str(i + 1), font=f, fill=CREAM, stroke_width=11 * K, stroke_fill=INK)
    save("nums")


def bits():
    new((255, 0, 255))
    oval(230, 190, 120, 120, (128, 136, 128), 8); oval(230, 190, 92, 92, (98, 106, 102), 5)  # the locked stone, its padlock
    d.arc(s(196, 116, 264, 200), 180, 360, fill=INK, width=24 * K); d.arc(s(202, 122, 258, 200), 180, 360, fill=(214, 220, 222), width=12 * K)
    d.rounded_rectangle(s(178, 168, 282, 250), 14 * K, fill=GOLD, outline=INK, width=7 * K); oval(230, 202, 11, 11, INK); d.rectangle(s(225, 206, 235, 230), fill=INK)
    star(640, 200, 130, GOLD, 8); star(1050, 200, 130, (112, 84, 62), 8)
    for x in (400, 880):
        oval(x, 530, 122, 122, (176, 112, 56), 8); oval(x, 530, 94, 94, TEAL, 5)
    poly([(340, 530), (404, 474), (404, 508), (456, 508), (456, 552), (404, 552), (404, 586)], CREAM, 6)
    for w, c, q in ((44, INK, 40), (26, CREAM, 38)):
        for a in (1, -1):
            d.line(s(880 - q, 530 - q * a, 880 + q, 530 + q * a), fill=c, width=w * K)
            for e in (1, -1): oval(880 + q * e, 530 + q * a * e, w / 2, w / 2, c)
    save("bits")


if __name__ == "__main__":
    ground(); discs("up", True); discs("low", False); stage(); stars(); nums(); bits(); signs()
    print("MAP_STOPS", [[round(x / W, 4), round(y / H, 4)] for x, y in STOPS])
    print("MAP_ROAD", [[round(x / W, 3), round(y / H, 3)] for x, y in road()][::5])
