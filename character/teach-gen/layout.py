"""The first picture for panel.txt: the board's layout, laid out from the level sign's own colours, leaves and paddy
(level-card/sign-v2.png). KZMartMY redraws it: with the sign itself as the picture it gave the sign back. Run from character/: PYTHONPATH=. python teach-gen/layout.py"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from build_select import key_magenta_trim
K = 2
im = Image.new("RGB", (1280 * K, 720 * K), (255, 0, 255))
def grad(box, top, low):
    w, h = box[2] - box[0], box[3] - box[1]
    t = np.linspace(0, 1, h)[:, None, None]
    return Image.fromarray(np.broadcast_to(np.array(top) * (1 - t) + np.array(low) * t, (h, w, 3)).astype(np.uint8))
def shape(box, cut, fill, low=None, round_=False):
    x0, y0, x1, y1 = [v * K for v in box]; c = cut * K
    m = Image.new("L", im.size); d = ImageDraw.Draw(m)
    if round_: d.rounded_rectangle((x0, y0, x1, y1), c, fill=255)
    else: d.polygon([(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)], fill=255)
    layer = im.copy(); layer.paste(grad((x0, y0, x1, y1), fill, low or fill), (x0, y0)); im.paste(layer, (0, 0), m)
def rim(box, cut, w, inner, low=None, round_=False):
    g = lambda n: tuple(v + n * s for v, s in zip(box, (1, 1, -1, -1)))
    c = lambda n: max(4, round(cut - n * (1 if round_ else 0.59)))
    shape(box, cut, (44, 20, 8), None, round_); shape(g(5), c(5), (255, 214, 74), (232, 146, 20), round_)
    shape(g(w - 5), c(w - 5), (150, 74, 10), None, round_); shape(g(w), c(w), inner, low, round_)
sign = Image.fromarray(key_magenta_trim("level-card/sign-v2.png")).resize((1344, 760), Image.LANCZOS)
B = (60, 215, 1220, 552)
def leaves(box, at, flip=False, turn=0, size=1.0):
    p = sign.crop(box)
    keep = Image.new("L", p.size); w, h = p.size # without the half leaf that stands behind the sign's house
    ImageDraw.Draw(keep).polygon([(0, 0), (w * 0.68, 0), (w * 0.71, h * 0.44), (w * 0.84, h * 0.58), (w * 0.84, h), (0, h)], fill=255)
    p.putalpha(Image.composite(p.getchannel("A"), keep, keep))
    if flip: p = p.transpose(Image.FLIP_LEFT_RIGHT)
    p = p.resize((round(p.width * K * size), round(p.height * K * size)), Image.LANCZOS).rotate(turn, expand=True, resample=Image.BICUBIC)
    im.paste(p, (at[0] * K, at[1] * K), p)
for side in (0, 1): # paddy and leaves off the sign's top left, behind both top corners
    leaves((255, 165, 530, 302), (70 if not side else 1210 - 300, 118), bool(side), 0, 1.05)
rim(B, 46, 24, (150, 74, 30), (122, 56, 22))
d = ImageDraw.Draw(im)
for y in (330, 440): d.line((450 * K, y * K, 985 * K, y * K), fill=(104, 46, 18), width=3 * K)
rim((98, 252, 432, 516), 44, 16, (150, 214, 240), (196, 234, 246), True)
rim((998, 290, 1186, 478), 94, 15, (64, 30, 14), None, True)
rim((452, 172, 868, 262), 26, 15, (20, 140, 132), (8, 98, 98))
im.resize((1280, 720), Image.LANCZOS).save("teach-gen/layout.png")
