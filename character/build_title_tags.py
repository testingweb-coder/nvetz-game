"""The two tags at the bottom of the title screen, from KZMart's clips (title2/gen.sh); and the name "Nvetz Fantasy", which the
game had for two days: it is "Nvetz Universe" again, final/logo.png is title2/logo-universe.png itself, so logo and icon run only when named.
  layout   the rough pictures the clips start from: title2/word.png (the logo's ribbon), title2/icon.png (the app icon's), title2/tags.png
  logo     final/logo.png: the crest as it was (title2/logo-universe.png), only the word in its ribbon is new
  icon     ../logo/Nvetz Fantasy RPG Icon.png: the same for the home-screen icon (build_web.py)
  tags     final/title-tags.png: the version's tag, a ribbon in three parts (its middle stretches), four keys and a pointing
           glove; prints where each lies (TAGS in game.html)
Run from character/: python build_title_tags.py [layout logo icon tags]"""
import base64
import io
import re
import sys
from pathlib import Path

import cv2
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from build_map import cut
from build_select import clip_frames

LOGO, ICON = Path("title2/logo-universe.png"), Path("../logo/Nvetz Universe Fantasy RPG Icon.png")
INK, GOLD, TEAL, CREAM, DARK = (38, 26, 20), (238, 178, 62), (12, 74, 82), (255, 246, 222), (10, 58, 66)
# each: the 16:9 part of the art that goes to the clip, the ribbon's inside (its new word may go nowhere else), the old word's
# box, the new word's middle and capital height, how far the upper gold rim and its shadow stay the art's own (x x, down to y), and
# where old letters covered them (x x y y): all in the art's own pixels
ART = {
    "word": (LOGO, (100, 27, 1014, 541), [(298, 360), (330, 354), (560, 347), (800, 354), (828, 361), (826, 440), (640, 444), (488, 444), (300, 446)],
             (298, 338, 828, 448), (562, 390), 73, (352, 828, 360), [(480, 515, 339, 367)]),
    "icon": (ICON, (90, 480, 1164, 1084), [(362, 712), (490, 706), (626, 704), (770, 706), (906, 712), (904, 836), (366, 838)],
             (366, 698, 908, 818), (628, 757), 80, (366, 905, 711), [(553, 594, 683, 718), (440, 484, 694, 718), (374, 416, 694, 718)]),
}


def part(name):
    src, box, *rest = ART[name]; a = np.array(Image.open(src).convert("RGBA")).astype(np.float32)
    for x0, x1, y0, y1 in rest[-1]:  # the rim runs level there: its colours go across, from one side's to the other's
        l, r = a[y0:y1, x0 - 2:x0].mean(1, keepdims=True), a[y0:y1, x1:x1 + 2].mean(1, keepdims=True); t = np.linspace(0, 1, x1 - x0)[None, :, None]
        a[y0:y1, x0:x1] = l * (1 - t) + r * t
    return Image.fromarray(a.round().astype(np.uint8), "RGBA"), box, *rest


def word(name):
    """the art with its old word painted out and the new one roughly drawn"""
    im, box, inside, old, mid, cap, *_ = part(name)
    bg = Image.new("RGBA", im.size, (52, 104, 150, 255)); bg.alpha_composite(im); a = np.array(bg.convert("RGB"))
    ribbon = Image.new("L", im.size); ImageDraw.Draw(ribbon).polygon(inside, fill=255)
    hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV); m = np.zeros(a.shape[:2], np.uint8); x0, y0, x1, y1 = old
    m[y0:y1, x0:x1] = ((hsv[y0:y1, x0:x1, 2] > 105) * 255).astype(np.uint8)
    m = cv2.dilate(m, np.ones((9, 9), np.uint8)) & np.array(ribbon)
    clean = Image.fromarray(cv2.inpaint(a, m, 7, cv2.INPAINT_TELEA))
    clean.paste(clean.filter(ImageFilter.GaussianBlur(9)), (0, 0), Image.fromarray(m).filter(ImageFilter.GaussianBlur(2)))
    k = 1280 / (box[2] - box[0]); big = clean.crop(box).resize((1280, 720), Image.LANCZOS)
    f = ImageFont.truetype("seguibli.ttf", round(cap * k / 0.7)); d = ImageDraw.Draw(big)
    at = ((mid[0] - box[0]) * k, (mid[1] - box[1]) * k + cap * k / 2)
    d.text(at, "Fantasy", font=f, anchor="ms", fill=(240, 250, 255), stroke_width=round(5 * k / 1.4), stroke_fill=(18, 150, 160))
    d.text(at, "Fantasy", font=f, anchor="ms", fill=(240, 250, 255))
    big.save(f"title2/{name}.png"); print(f"title2/{name}.png")


def tag_layout():
    woff = TTFont(io.BytesIO(base64.b64decode(re.search(r"data:font/woff;base64,([^)\"]+)", open("final/game.html", encoding="utf-8").read())[1])))
    woff.flavor = None; ttf = io.BytesIO(); woff.save(ttf); K = 2
    im = Image.new("RGB", (1280 * K, 720 * K), (255, 0, 255)); d = ImageDraw.Draw(im); s = lambda *v: [x * K for x in v]

    def ribbon(x0, x1, y, h):
        for g, c in ((0, INK), (6, GOLD), (17, INK), (20, TEAL)):  # pointed ends, as the logo's own ribbon has corners
            t, r = h / 2 - g, g * 1.25
            d.polygon(s(x0 + r, y, x0 + 46 + g * 0.5, y - t, x1 - 46 - g * 0.5, y - t, x1 - r, y, x1 - 46 - g * 0.5, y + t, x0 + 46 + g * 0.5, y + t), fill=c)

    def cap(x0, x1, y, h, draw):
        d.rounded_rectangle(s(x0, y - h / 2, x1, y + h / 2 + 12), 26 * K, fill=INK)
        d.rounded_rectangle(s(x0 + 6, y - h / 2 + 6, x1 - 6, y + h / 2 + 6), 21 * K, fill=GOLD)
        d.rounded_rectangle(s(x0 + 6, y - h / 2 + 6, x1 - 6, y + h / 2 - 8), 21 * K, fill=CREAM)
        draw((x0 + x1) / 2, y - 1)

    def arrow(up):
        q = -1 if up else 1
        return lambda x, y: d.polygon(s(x, y + 36 * q, x - 36, y, x - 14, y, x - 14, y - 32 * q, x + 14, y - 32 * q, x + 14, y, x + 36, y), fill=DARK)

    def letters(t):
        def draw(x, y):
            ttf.seek(0); d.text(s(x, y), t, font=ImageFont.truetype(ttf, 64 * K), anchor="mm", fill=DARK)
        return draw

    ribbon(60, 480, 120, 128); ribbon(50, 1230, 350, 128)
    for x, y, r in ((160, 120, 40), ):  # the paw jewel on the version's tag
        d.ellipse(s(x - r - 8, y - r - 8, x + r + 8, y + r + 8), fill=INK); d.ellipse(s(x - r - 3, y - r - 3, x + r + 3, y + r + 3), fill=GOLD); d.ellipse(s(x - r + 6, y - r + 6, x + r - 6, y + r - 6), fill=(70, 44, 22))
        d.ellipse(s(x - 16, y - 2, x + 16, y + 24), fill=(60, 236, 226))
        for dx, dy in ((-20, -5), (-8, -18), (8, -18), (20, -5)): d.ellipse(s(x + dx - 7, y + dy - 8, x + dx + 7, y + dy + 8), fill=(60, 236, 226))
    cap(60, 190, 580, 124, arrow(True)); cap(240, 370, 580, 124, arrow(False)); cap(420, 660, 580, 124, letters("Enter")); cap(710, 890, 580, 124, letters("Esc"))
    for g, c in ((9, INK), (0, CREAM)):  # a pointing hand, for touch
        d.rounded_rectangle(s(985 - g, 510 - g, 1017 + g, 610 + g), (16 + g) * K, fill=c); d.rounded_rectangle(s(972 - g, 570 - g, 1072 + g, 645 + g), (26 + g) * K, fill=c)
    im.resize((1280, 720), Image.LANCZOS).save("title2/tags.png"); print("title2/tags.png")


def renamed(name):
    """the art as it was, with the ribbon's inside taken from the clip: laid exactly over it, its cloth made the art's own"""
    im, box, inside, *_, (r0, r1, r2), _ = part(name); src = np.array(im).astype(np.float32); x0, y0, x1, y1 = box; soften = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
    f = np.median(clip_frames(f"title2/clip-{name}.mp4", 5)[48::6], axis=0).astype(np.uint8)
    new = np.array(Image.fromarray(f).resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(np.float32); old = src[y0:y1, x0:x1, :3]
    m = Image.new("L", im.size); ImageDraw.Draw(m).polygon(inside, fill=255); m = np.array(m)[y0:y1, x0:x1]; wide = cv2.dilate(m, np.ones((11, 11), np.uint8))
    grey = lambda a: cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32); out = (wide == 0) * 1.0
    (dx, dy), _ = cv2.phaseCorrelate(grey(old) * out.astype(np.float32), grey(new) * out.astype(np.float32)); print(name, "moved", round(dx, 2), round(dy, 2))
    new = cv2.warpAffine(new, np.float32([[1, 0, -dx], [0, 1, -dy]]), (x1 - x0, y1 - y0), borderMode=cv2.BORDER_REPLICATE)
    gold = lambda a: (a[..., 0] > a[..., 2] + 3) | ((a[..., 0] > a[..., 2] - 8) & (a.max(-1) < 120))  # and its brown haze
    lit = cv2.dilate(((new.max(-1) > 105) & ~gold(new)).astype(np.uint8), np.ones((9, 9), np.uint8)); side = cv2.dilate(m, np.ones((1, 11), np.uint8)) > 0
    bare = (side & (lit == 0) & ~gold(new)).astype(np.float32); cloth = soften(new * bare[..., None], 12) / (soften(bare, 12)[..., None] + 1e-4)
    c = (side & ((lit == 0) | gold(new))).astype(np.float32)  # the cloth, smoothed: traces of the old word go
    xs = np.nonzero(m.any(0))[0]; ends = []  # row by row, how the art's cloth differs from it just beside the word, left and right
    for a in (slice(xs[0] - 6, xs[0]), slice(xs[-1] + 1, xs[-1] + 7)):
        teal = (old[:, a, 0] < 45) & (old[:, a, 2] < 105) & (old[:, a, 2] > old[:, a, 0] + 12); ok = np.nonzero(teal.all(1) & m.any(1) & (soften(bare, 12)[:, a].min(1) > 0.02))[0]; d = (old[:, a] - cloth[:, a]).mean(1)
        ends.append(soften(np.stack([np.interp(np.arange(len(d)), ok, d[ok, i]) for i in range(3)], 1).astype(np.float32)[:, None], 5))
    t = np.clip((np.arange(x1 - x0) - xs[0]) / (xs[-1] - xs[0]), 0, 1)[None, :, None]; tone = ends[0] * (1 - t) + ends[1] * t
    c = soften(c, 1.2)[..., None]; new = new * (1 - c) + cloth * c + tone * (1 - new.min(-1) / 255)[..., None] ** 2  # the white letters stay white
    new *= 1 + 0.07 * np.clip((new.min(-1) - 150) / 60, 0, 1)[..., None]  # as white as the old word was
    y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32); own = np.clip((r2 + 3 - y) / 6, 0, 1) * np.clip((x - r0) / 8, 0, 1) * np.clip((r1 - x) / 8, 0, 1)  # the art's own rim
    word = cv2.dilate(((new[..., 2] > 105) & (new[..., 2] > new[..., 0]) & (m > 0)).astype(np.float32), np.ones((3, 3), np.uint8)); own *= 1 - soften(word, 0.8)
    jewel = ((old[..., 0] > old[..., 2] + 25) & (old[..., 0] > 80) & (y > r2 + 40)).astype(np.float32)
    jewel = cv2.dilate(cv2.morphologyEx(jewel, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))), np.ones((3, 3), np.uint8))  # the paw's setting stands before the word
    a = (soften(wide.astype(np.float32) / 255, 1.6) * (1 - own) * (1 - soften(jewel, 0.7)))[..., None]
    src[y0:y1, x0:x1, :3] = old * (1 - a) + new * a
    return Image.fromarray(src.clip(0, 255).astype(np.uint8), "RGBA")


def logo(): renamed("word").save("final/logo.png", optimize=True)


def icon(): renamed("icon").convert("RGB").save("../logo/Nvetz Fantasy RPG Icon.png", optimize=True)


def tags():
    clip = clip_frames("title2/clip-tags.mp4", 5); f = np.median(clip[48::6], axis=0).astype(np.uint8)
    f[440:700, 930:1260] = clip[72, 440:700, 930:1260]  # the glove moves a little: one frame of it
    a = cut(f.astype(np.float32)); a[..., 3][a[..., 3] < 24] = 0
    sheet = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")
    def piece(x0, y0, x1, y1):
        im = sheet.crop((x0, y0, x1, y1)); return im.crop(im.getbbox())
    bar = piece(20, 250, 1260, 450); got = {"ver": piece(20, 20, 520, 220), "barL": bar.crop((0, 0, 130, bar.height)), "barM": bar.crop((560, 0, 640, bar.height)), "barR": bar.crop((bar.width - 130, 0, bar.width, bar.height))}
    got |= {n: piece(x0, 500, x1, 680) for n, x0, x1 in (("up", 40, 215), ("down", 215, 395), ("enter", 395, 685), ("esc", 685, 915))} | {"tap": piece(930, 440, 1260, 700)}
    x = y = row = 0; at = {}; out = Image.new("RGBA", (512, 512))
    for n, im in got.items():
        im = im.resize((round(im.width * 0.7), round(im.height * 0.7)), Image.LANCZOS)
        if x + im.width > 512: x, y, row = 0, y + row + 3, 0
        out.paste(im, (x, y)); at[n] = [x, y, *im.size]; x += im.width + 3; row = max(row, im.height)
    out = out.crop((0, 0, 512, y + row)); out.save("final/title-tags.png", optimize=True); print(out.size, str(at).replace("'", ""))  # game.html TAGS


def layout():
    for n in ART: word(n)
    tag_layout()


if __name__ == "__main__":
    for step in sys.argv[1:] or ("tags",): globals()[step]()
