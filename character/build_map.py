"""Cut the Select Level screen's pictures (final/map-*.png, sel-title.png) from KZMart's clips (map/gen.sh, laid out by map/layout.py).
  map-world.jpg       the empty meadow with its road, 2560x1440
  map-places.png      cells of one place each: levels 1-10, the Special World's island, the bay's boat; map-places-off.png: the
                      same, faded, for a level still locked. Every cell stands on its bottom middle
  map-swirl.png       the portal's swirl, to turn over its place
  map-mochi.png       Mochi small: her walk, then her idle (from the game's own sheets)
  map-stop.png        cells of the stage a level stands on: 1-10 with the number on its shield, the 11th still locked
  map-stone.png, map-star.png, map-star-off.png, map-back.png, map-close.png, map-title.png, sel-title.png, map-glow.png
Run from character/: python build_map.py [world places swirl mochi stops bits titles glow]"""
import json
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from scipy import ndimage

from build_pop3 import key, unpink
from build_select import FIN, clip_frames

CELL = (400, 330)
ORDER = {"up": (0, 1, 2, 3, 4, 11), "low": (5, 6, 7, 8, 9, 10)}  # the clips' six places, row by row, as cells of the sheet
_y, _x = np.mgrid[:720, :1280]
MARK = (np.sqrt(abs(_x - 1160.)) + np.sqrt(abs(_y - 600.)) < 6.2).astype(np.uint8)  # the clip maker's faint star


def still(name, t=2, n=3):
    """the clip's quiet seconds as one picture (their median: no codec noise)"""
    f = clip_frames(f"map/clip-{name}.mp4", t + n)[t * 24::6]; im = np.median(f, axis=0).astype(np.uint8)
    if name == "low": im[360:, 853:] = f[4, 360:, 853:]  # the portal's swirl turns: one frame of it
    return cv2.inpaint(im, MARK, 4, cv2.INPAINT_TELEA).astype(np.float32)


def cut(img):
    """RGBA off its magenta, none of it left in the edges or shining through: nothing here has pink of its own"""
    a = unpink(key(img)); over = np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, None)
    a[..., 0] -= over; a[..., 2] -= over
    return a


def pieces(a, cols, rows):
    """what stands in each cell of a cols x rows grid: every blob goes to the cell its middle is in; specks go"""
    lab, n = ndimage.label(ndimage.binary_dilation(a[..., 3] > 60, iterations=3)); out = []
    size = np.bincount(lab.ravel()); mid = ndimage.center_of_mass(lab > 0, lab, range(1, n + 1)); H, W = lab.shape
    for i in range(cols * rows):
        own = [j + 1 for j, (y, x) in enumerate(mid) if int(x * cols / W) + cols * int(y * rows / H) == i and size[j + 1] > 400]
        b = a.copy(); b[..., 3] *= np.isin(lab, own)
        ys, xs = np.nonzero(b[..., 3] > 40); box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        out.append((Image.fromarray(b.clip(0, 255).astype(np.uint8), "RGBA").crop(box), box))
    return out


def save(im, name): im.save(FIN / f"{name}.png", optimize=True); print(name, im.size)


def world():
    im = Image.fromarray(still("ground").clip(0, 255).astype(np.uint8)).resize((2560, 1440), Image.LANCZOS)
    im.filter(ImageFilter.UnsharpMask(2, 70, 2)).save(FIN / "map-world.jpg", quality=88); print("map-world", im.size)


def tidy(a):
    """map/clip-up.mp4: the mangrove pool's water stood up behind its disc as a box, and the boat came with a disc of its own"""
    x, y, al = _x, _y, a[..., 3]
    pool = (x > 440) & (x < 840) & (y > 575) & (y < 640) & (((x - 640) / 168) ** 2 + ((y - 636) / 45) ** 2 > 1)
    al[pool & (a[..., 2] > a[..., 0] - 8)] = 0
    hull = Image.new("L", (1280, 720)); ImageDraw.Draw(hull).polygon([(958, 597), (987, 635), (993, 637), (1167, 637), (1182, 623), (1195, 607), (1200, 597)], fill=1)
    al[(x > 860) & (y > 597) & (np.array(hull) == 0)] = 0
    return a


def placed():
    """{cell: (picture, its box in the clip, its size against the clip)}"""
    out = {}
    for name, cells in ORDER.items():
        a = cut(still(name))
        for c, (im, box) in zip(cells, pieces(tidy(a) if name == "up" else a, 3, 2)):
            z = min((CELL[0] - 8) / im.width, (CELL[1] - 8) / im.height); out[c] = im, box, z
    return out


def places():
    sheet = Image.new("RGBA", (CELL[0] * 4, CELL[1] * 3))
    for c, (im, _, z) in placed().items():
        im = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS)
        sheet.paste(im, (c % 4 * CELL[0] + (CELL[0] - im.width) // 2, (c // 4 + 1) * CELL[1] - 4 - im.height))
    save(sheet, "map-places")
    rgb = ImageEnhance.Contrast(ImageEnhance.Color(sheet.convert("RGB")).enhance(0.3)).enhance(0.75)
    off = Image.blend(rgb, Image.new("RGB", sheet.size, (206, 222, 214)), 0.36).convert("RGBA"); off.putalpha(sheet.getchannel("A"))
    save(off, "map-places-off")


def swirl():
    """the portal's swirl, which game.html turns, to lie over its place; printed: where its middle is in the cell"""
    x, y, r = 1066, 513, 92; im, box, z = placed()[10]
    a = still("low")[y - r:y + r, x - r:x + r]; g = np.hypot(*(np.mgrid[:2 * r, :2 * r] - r + 0.5))
    out = Image.fromarray(np.dstack([a, 255 * np.clip((r - g) / 6, 0, 1)]).astype(np.uint8), "RGBA")
    save(out.resize((round(2 * r * z),) * 2, Image.LANCZOS), "map-swirl")
    print("middle", round((x - box[0]) * z + (CELL[0] - im.width * z) / 2), round(CELL[1] - 4 - (box[3] - y) * z))


def mochi():
    """walk: every frame of the game's; idle: every 2nd of the character screen's (12 a second). One size, feet on the middle of the cell's bottom (not body and tail: she stands on a stage)"""
    m = json.load(open(FIN / "hero-teal-phaser.json")); src = Image.open(FIN / "hero-teal.png")
    fr = m["frames"] if "frames" in m else m["textures"][0]["frames"]
    fr = {f["filename"]: f for f in fr} if isinstance(fr, list) else fr
    walk = []
    for n, _ in m["meta"]["animations"]["walk"]["frames"]:
        f, s = fr[n]["frame"], fr[n]["spriteSourceSize"]; im = Image.new("RGBA", (656, 456))
        im.paste(src.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"])), (s["x"], s["y"])); walk.append(im)
    s = Image.open(FIN / "sel-mochi.png").convert("RGBA"); w, h = 317, 438; cols = s.width // w
    idle = [s.crop((i % cols * w, i // cols * h, i % cols * w + w, i // cols * h + h)) for i in range(0, 60, 2)]
    out = []
    for set_ in (walk, idle):
        boxes = [f.getchannel("A").point(lambda v: 255 * (v > 40)).getbbox() for f in set_]
        x0, y0, x1, y1 = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
        tall = np.median([b[3] - b[1] for b in boxes]); z = 206 / tall
        out += [f.crop((x0, y0, x1, y1)).resize((round((x1 - x0) * z), round((y1 - y0) * z)), Image.LANCZOS) for f in set_]
    def feet(f):
        a = np.asarray(f)[..., 3] > 100; low = np.nonzero(a.any(1))[0].max(); x = np.nonzero(a[low - 22:low - 3].any(0))[0]; return (x.min() + x.max()) / 2
    n = len(walk); mid = [round(np.median([feet(f) for f in s])) for s in (out[:n], out[n:])]; mid = [mid[i >= n] for i in range(len(out))]
    W, H = 2 * max(max(m, f.width - m) for m, f in zip(mid, out)) + 4, max(f.height for f in out) + 4; cols = 2000 // W
    sheet = Image.new("RGBA", (W * cols, H * -(-len(out) // cols)))
    for i, f in enumerate(out): sheet.paste(f, (i % cols * W + W // 2 - mid[i], (i // cols + 1) * H - 2 - f.height))
    save(sheet, "map-mochi"); print("cell", W, H, "walk 0 -", len(walk) - 1, "idle -", len(out) - 1)


def fit(im, w, h):
    z = min(w / im.width, h / im.height); im = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS)
    out = Image.new("RGBA", (w, h)); out.paste(im, ((w - im.width) // 2, (h - im.height) // 2)); return out


STOP, SHIELD, TALL = (256, 212), (0.5, 0.525), 0.29  # a cell; its shield's middle and its number's height, as shares of the stage


def stops():
    (on, _), (off, _) = pieces(cut(still("stage")), 2, 1); (star, _), (hollow, _) = pieces(cut(still("stops"))[360:], 2, 1)
    nums = [im for im, _ in pieces(cut(still("nums")), 5, 2)]; tall = np.median([im.height for im in nums])
    W, H = STOP; sheet = Image.new("RGBA", (W * 4, H * 3))
    shade = Image.new("L", STOP); ImageDraw.Draw(shade).ellipse((4, 124, W - 4, 208), fill=120)  # on the road under it
    shade = Image.merge("RGBA", (Image.new("L", STOP, 58), Image.new("L", STOP, 44), Image.new("L", STOP, 24), shade.filter(ImageFilter.GaussianBlur(7))))
    for i in range(11):
        im = (on if i < 10 else off).copy()
        if i < 10:
            z = im.height * TALL / tall; n = nums[i].resize((round(nums[i].width * z * (0.86 if i == 9 else 1)), round(nums[i].height * z)), Image.LANCZOS)
            im.alpha_composite(n, (round(im.width * SHIELD[0] - n.width / 2), round(im.height * SHIELD[1] - n.height / 2)))
        z = (W - 24) / im.width; im = im.resize((W - 24, round(im.height * z)), Image.LANCZOS)
        # 23 down: Mochi's feet (game.html mapPlace: 9 of the map's 440 above the cell's middle) come on its top
        cell = shade.copy(); cell.alpha_composite(im, (12, 23)); sheet.paste(cell, (i % 4 * W, i // 4 * H))
    save(sheet, "map-stop"); print("stage in its cell: top 23, bottom", 23 + im.height, "of", H)
    save(fit(star, 96, 96), "map-star"); save(fit(hollow, 96, 96), "map-star-off")


def bits():
    a = cut(still("bits"))
    top, low = pieces(a[:360], 3, 1), pieces(a[360:], 2, 1)
    for (im, _), name, w in zip(top[:1] + low, ("map-stone", "map-back", "map-close"), (124, 120, 120)): save(fit(im, w, w), name)


def titles():
    for (im, _), name in zip(pieces(cut(still("signs")), 1, 2), ("map-title", "sel-title")): save(im.resize((900, round(im.height * 900 / im.width)), Image.LANCZOS), name)


def glow():
    """a soft warm ellipse of light, brightest in the middle: under the chosen medal, and tinted dark as a shade under feet"""
    im = Image.new("RGBA", (320, 128)); d = ImageDraw.Draw(im)
    for i in range(40):
        rx, ry = 160 * (1 - i / 40), 64 * (1 - i / 40); d.ellipse((160 - rx, 64 - ry, 160 + rx, 64 + ry), fill=(255, 214, 102, int(10 + 6 * i / 40)))
    save(im.filter(ImageFilter.GaussianBlur(320 / 30)), "map-glow")


if __name__ == "__main__":
    for step in sys.argv[1:] or ("world", "places", "swirl", "mochi", "stops", "bits", "titles", "glow"): globals()[step]()
