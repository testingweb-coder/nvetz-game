"""Build the pictures of the talk before a boss fight (platformer.js drawTalk):
  final/talk-mochi.png, talk-<boss>.png   whoever talks, waist up, 640 px tall, facing right; cut from the masters the
                                          sprites were made from. A body cut off on the left meets the screen's edge

    python build_talk.py      from character/. Needs numpy, scipy and Pillow (build_select.py's keyers).
"""
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter, grey_dilation, label

from build_select import FIN, ROOT, clip_frames, key_magenta_trim

TALL = 640


def key_clip(path):
    """Angry Mochi off her clip (KZMart, prompt mochi-angry.txt, first picture mochi-ref.png): the median of her longest shout,
    un-mixed from the clip's own magenta. The paper white her first picture had under the arm and the scarf's knot goes too."""
    im = np.median(clip_frames(path, 15)[330:343], axis=0)
    back = np.median(im[:200, 1000:1200].reshape(-1, 3), 0)
    a = np.clip((np.linalg.norm(im - back, axis=-1) - 45) / 85, 0, 1)
    lab, _ = label(a > 0.3)
    a[~(grey_dilation((lab == 1 + np.argmax(np.bincount(lab.ravel())[1:])).astype(np.uint8), size=5) > 0)] = 0  # not the generator's star
    img = np.clip((im - (1 - a[..., None]) * back) / np.maximum(a, 0.06)[..., None], 0, 255)
    rim = grey_dilation((a < 0.5).astype(np.uint8), size=9) > 0  # video keeps colour at half size: the magenta reaches into the outline
    spill = np.clip(np.minimum(img[..., 0], img[..., 2]) - img[..., 1], 0, None) * rim
    img[..., 0] -= spill; img[..., 2] -= spill
    white, _ = label(im.min(-1) > 222)
    for x, y in ((575, 575), (572, 469)):
        near = white[y - 3:y + 4, x - 3:x + 4]
        if near.any():
            hole = gaussian_filter((white == near.max()).astype(np.float32), 0.8)
            a *= 1 - np.clip(hole * 2, 0, 1)
            print("white pocket", x, y, int((white == near.max()).sum()), "px")
    return np.dstack([img, a * 255]).astype(np.uint8)


def key_unpink(path):
    """for one with nothing pink or purple on it: the magenta left in its outline goes too"""
    a = key_magenta_trim(path).astype(int)
    spill = np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, None)
    a[..., 0] -= spill; a[..., 2] -= spill
    return a.astype(np.uint8)


# master, its keyer, and the part kept (px of the master)
WHO = {
    "mochi": ("talk-gen/mochi-angry.mp4", key_clip, (100, 0, 1100, 720)),
    "buffalo": ("mon/buffalo-master.png", key_magenta_trim, (900, 40, 2440, 1130)),
    "goose": ("mon/goose-master.png", key_magenta_trim, (300, 90, 1660, 1290)),
    "octopus": ("mon/octopus-master-2.png", key_magenta_trim, (60, 180, 1990, 1500)),
    "orangutan": ("mon/orangutan-master.png", key_magenta_trim, (420, 50, 880, 440)),
    "croc": ("mon/croc-master.png", key_magenta_trim, (600, 190, 1130, 600)),
    "spider": ("mon/spider-master.png", key_unpink, (440, 150, 990, 572)),
}


def portrait(name):
    path, key, box = WHO[name]
    im = Image.fromarray(key(ROOT / path)).crop(box)
    left, top, right, _ = im.getchannel("A").point(lambda v: 255 * (v > 20)).getbbox()
    im = im.crop((left, top, right, im.height))
    big = im.height < TALL
    # premultiplied, so the resize does not pull the keyed-out colour into the edges
    a = np.asarray(im, np.float32); a[..., :3] *= a[..., 3:] / 255
    size = (round(im.width * TALL / im.height), TALL)
    ch = [np.asarray(Image.fromarray(a[..., i]).resize(size, Image.LANCZOS)) for i in range(4)]
    al = np.clip(ch[3], 0, 255)
    rgb = np.stack(ch[:3], -1) * 255 / np.maximum(al, 1)[..., None]
    out = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al]).astype(np.uint8))
    if big:  # enlarged: a little of the lost edge back
        sharp = out.convert("RGB").filter(ImageFilter.UnsharpMask(2, 70, 2)); sharp.putalpha(out.getchannel("A")); out = sharp
    out.save(FIN / f"talk-{name}.png", optimize=True)
    print(name, out.size)


if __name__ == "__main__":
    for who in WHO:
        portrait(who)
