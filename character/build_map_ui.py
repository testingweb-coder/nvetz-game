"""Draw the world map's UI pieces (final/map-*.png): the level label pill, completed check, padlock, selection glow,
round back / close buttons, the Play button and the info panel. Each is its own transparent PNG so nothing is baked
into the map picture; the text (Lv.N, PLAY, level names) is written by game.html on top.

Drawn at 4x and scaled down for smooth edges. Sizes are the pixel size the game loads; game.html draws them at
about a third of that (the view is 440 px tall, so 3x covers high-density screens).

    python build_map_ui.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent / "final"
SS = 4  # supersampling
INK = (38, 52, 58, 255)        # outline colour, the dark teal-grey of the game's line art
SHADOW = (20, 35, 30, 90)


def canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def done(im, name):
    w, h = im.size
    im = im.resize((w // SS, h // SS), Image.LANCZOS)
    im.save(OUT / name, optimize=True)
    print(name, im.size)


def shadowed(im, dy=3, blur=3):
    """a soft drop shadow under the shape's alpha, below the shape"""
    a = im.getchannel("A")
    sh = Image.new("RGBA", im.size, SHADOW[:3] + (0,))
    sh.putalpha(a.point(lambda v: v * SHADOW[3] // 255))
    sh = sh.filter(ImageFilter.GaussianBlur(blur * SS))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (0, dy * SS))
    out.alpha_composite(im)
    return out


def pill(w, h, fill, rim, rim_w, pad=6):
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    p, r = pad * SS, (h - 2 * pad) * SS // 2
    d.rounded_rectangle((p, p, w * SS - p, h * SS - p - 3 * SS), r, fill=rim)
    rw = rim_w * SS
    d.rounded_rectangle((p + rw, p + rw, w * SS - p - rw, h * SS - p - 3 * SS - rw), r - rw, fill=fill)
    return im


def check(size):
    im = canvas(size, size)
    d = ImageDraw.Draw(im)
    s = size * SS
    d.ellipse((2 * SS, 2 * SS, s - 2 * SS, s - 2 * SS), fill=(255, 255, 255, 255))
    d.ellipse((6 * SS, 6 * SS, s - 6 * SS, s - 6 * SS), fill=(52, 168, 83, 255))
    pts = [(0.28 * s, 0.52 * s), (0.44 * s, 0.67 * s), (0.73 * s, 0.36 * s)]
    d.line(pts, fill=(255, 255, 255, 255), width=int(0.11 * s), joint="curve")
    for x, y in (pts[0], pts[2]):  # round line ends
        r = 0.055 * s
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255))
    return shadowed(im, 1, 1.5)


def lock(size):
    im = canvas(size, size)
    d = ImageDraw.Draw(im)
    s = size * SS
    body = (0.2 * s, 0.44 * s, 0.8 * s, 0.9 * s)
    # shackle: an outlined arch above the body
    sw, o = int(0.085 * s), 2 * SS  # shackle bar width, its outline
    box = (0.27 * s, 0.1 * s, 0.73 * s, 0.56 * s)
    for col, w in ((INK, sw + 2 * o), ((176, 184, 190, 255), sw)):
        d.arc(box, 180, 360, fill=col, width=w)
        for x in (box[0] + sw / 2 + o, box[2] - sw / 2 - o):
            d.line((x, 0.32 * s, x, 0.5 * s), fill=col, width=w)
    d.rounded_rectangle(body, int(0.1 * s), fill=INK)
    b = 2.5 * SS
    d.rounded_rectangle((body[0] + b, body[1] + b, body[2] - b, body[3] - b), int(0.08 * s), fill=(232, 176, 64, 255))
    d.rounded_rectangle((body[0] + b, body[1] + b, body[2] - b, body[1] + 0.12 * s), int(0.06 * s), fill=(246, 206, 110, 255))
    kx, ky = 0.5 * s, 0.63 * s  # keyhole
    d.ellipse((kx - 0.06 * s, ky - 0.06 * s, kx + 0.06 * s, ky + 0.06 * s), fill=INK)
    d.polygon([(kx - 0.03 * s, ky), (kx + 0.03 * s, ky), (kx + 0.045 * s, ky + 0.15 * s), (kx - 0.045 * s, ky + 0.15 * s)], fill=INK)
    # white sticker rim round the whole icon, like the markers
    a = im.getchannel("A").filter(ImageFilter.MaxFilter(2 * 3 * SS + 1))
    rim = Image.new("RGBA", im.size, (255, 255, 255, 0)); rim.putalpha(a)
    rim.alpha_composite(im)
    return shadowed(rim, 1, 1.5)


def glow(w, h):
    """warm light pooled on the ground under the chosen marker: a soft ellipse, brightest in the middle"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(40):
        t = i / 40
        rx, ry = w / 2 * (1 - t), h / 2 * (1 - t)
        d.ellipse((w / 2 - rx, h / 2 - ry, w / 2 + rx, h / 2 + ry), fill=(255, 214, 102, int(10 + 6 * t)))
    return im.filter(ImageFilter.GaussianBlur(w / 30))


def round_btn(size, icon):
    im = canvas(size, size)
    d = ImageDraw.Draw(im)
    s = size * SS
    m = 4 * SS
    d.ellipse((m, m, s - m, s - m - 2 * SS), fill=INK)
    d.ellipse((m + 3 * SS, m + 3 * SS, s - m - 3 * SS, s - m - 5 * SS), fill=(255, 255, 255, 255))
    d.ellipse((m + 6 * SS, m + 6 * SS, s - m - 6 * SS, s - m - 8 * SS), fill=(246, 241, 228, 255))
    c, lw = s / 2 - SS, int(0.1 * s)
    col = (46, 106, 112, 255)
    if icon == "back":  # a chevron pointing left with a stem
        d.line([(c + 0.02 * s, c - 0.17 * s), (c - 0.15 * s, c), (c + 0.02 * s, c + 0.17 * s)], fill=col, width=lw, joint="curve")
        d.line([(c - 0.13 * s, c), (c + 0.17 * s, c)], fill=col, width=lw)
        ends = [(c + 0.02 * s, c - 0.17 * s), (c + 0.02 * s, c + 0.17 * s), (c + 0.17 * s, c)]
    else:  # a cross
        k = 0.14 * s
        d.line([(c - k, c - k), (c + k, c + k)], fill=col, width=lw)
        d.line([(c - k, c + k), (c + k, c - k)], fill=col, width=lw)
        ends = [(c - k, c - k), (c + k, c + k), (c - k, c + k), (c + k, c - k)]
    for x, y in ends:
        r = lw / 2
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    return shadowed(im, 2, 2)


TEAL = (46, 106, 112, 255)       # Mochi's hair teal, the same as the back / close icons
TEAL_LIP = (28, 70, 76, 255)     # its shaded underside


def play_btn(w, h):
    """a flat teal key with a darker lip under it, like a button that can be pressed down; no gloss, no outline"""
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    p, lip, r = 8 * SS, 5 * SS, 22 * SS
    d.rounded_rectangle((p, p + lip, w * SS - p, h * SS - p), r, fill=TEAL_LIP)
    d.rounded_rectangle((p, p, w * SS - p, h * SS - p - lip), r, fill=TEAL)
    return shadowed(im, 2, 2)


def panel(w, h):
    """the info strip: a white sticker like the Lv labels (thin grey-green rim, soft shadow), not a framed box"""
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    p, r = 6 * SS, 26 * SS
    d.rounded_rectangle((p, p, w * SS - p, h * SS - p - 3 * SS), r, fill=(214, 220, 214, 255))
    d.rounded_rectangle((p + 2 * SS, p + 2 * SS, w * SS - p - 2 * SS, h * SS - p - 5 * SS), r - 2 * SS, fill=(255, 255, 255, 255))
    return shadowed(im, 3, 3)


if __name__ == "__main__":
    done(shadowed(pill(240, 84, (255, 255, 255, 255), (214, 220, 214, 255), 2), 3, 2), "map-label.png")
    done(check(72), "map-check.png")
    done(lock(72), "map-lock.png")
    glow(320, 128).save(OUT / "map-glow.png", optimize=True); print("map-glow.png")
    done(round_btn(120, "back"), "map-back.png")
    done(round_btn(120, "close"), "map-close.png")
    done(play_btn(330, 120), "map-play.png")
    done(panel(1500, 162), "map-panel.png")
    done(shadowed(pill(600, 120, (255, 255, 255, 255), (214, 220, 214, 255), 3), 3, 2), "map-title.png")
