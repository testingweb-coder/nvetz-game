"""Build the animated top HUD pieces: final/hud-<piece>-sharp.png (the piece, crisp, from the ms-flare kit) and
final/hud-<piece>-anim.png (an additive light loop drawn over it), hud2/pieces.json, and final/hud-portrait.png.

hud2/kit.png is the ms-flare kit on magenta (from the user's reference hud2/ref.jpg): the Mochi panel, the timer
plaque, a counter pill (coins and the mist bottle share it) and the gear button, all EMPTY so the game writes the
name, time and counts and draws the portrait and paws.

The Nexabot clip of the kit (hud2/clip.mp4) is not used any more: its soft, compressed pixels next to the sharp still
made the rims look broken, and no frame of it loops cleanly (the cross-fade left double wings). The loop is drawn
from the still instead, so it is as sharp as the still and loops exactly: a light sweep crosses the gold, the star
tips twinkle and light runs round the blue glow swirls.

    python build_hud2.py
"""
import json

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

D = "hud2"
N, FPS = 36, 12  # a 3 s loop
# each piece in clip pixels (1280x720 frame of the kit), the size the game's socket coordinates are measured in
PIECES = {"panel": (31, 65, 668, 296), "timer": (749, 105, 487, 194), "pill": (243, 431, 394, 180),
          "gear": (795, 445, 194, 188)}


def key(img):
    """RGBA from a picture on magenta. Every colour of the kit (teal, gold, white, cyan, red) has (R+B)/2 <= G or
    near it, so how far a pixel goes past that is its share of magenta: taken out of its colour and its opacity."""
    border = np.concatenate([img[:8].reshape(-1, 3), img[-8:].reshape(-1, 3)])
    M = np.median(border, axis=0)
    a = np.clip((np.linalg.norm(img - M, axis=-1) - 70) / 90, 0, 1)
    t = np.clip(((img[..., 0] + img[..., 2]) / 2 - img[..., 1]) / ((M[0] + M[2]) / 2 - M[1]), 0, 1)
    f = (img - t[..., None] * M) / np.maximum(1 - t, 0.05)[..., None]
    return np.dstack([np.clip(f, 0, 255), np.minimum(a, 1 - t) * 255])


def flare(size, r):
    """a soft four-point star of radius r, peak 1"""
    y, x = np.mgrid[-size:size + 1, -size:size + 1].astype(float)
    d = np.hypot(x, y)
    thin = r * 0.08 + 0.6
    rays = np.exp(-(x / thin) ** 2 - (y / r) ** 2) + np.exp(-(y / thin) ** 2 - (x / r) ** 2)
    return np.clip(rays * 0.8 + np.exp(-(d / (r * 0.25)) ** 2), 0, 1)


def light_loop(p, wood=False):
    """N frames of additive light (RGBA, alpha = brightness) for the piece p (float RGBA, 0..255)"""
    h, w = p.shape[:2]
    rgb, al = p[..., :3], p[..., 3] / 255
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    gold = ((R > 150) & (G > 90) & (B < 140) & (R > B + 60)).astype(float) * al
    if wood:  # light brown wood passes the test above: on wooden pieces only the bright yellow is gold
        gold *= (R > 200) & (G > 165) & (B < 120)
    gold = np.asarray(Image.fromarray((gold * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))) / 255
    # the blue glow swirls round each piece: bright and bluer than red (the dark teal plates are not bright)
    glow = ((B > R + 40) & (B >= G - 15) & (rgb @ [0.3, 0.55, 0.15] > 120)).astype(float) * al
    yy0, xx0 = np.mgrid[0:h, 0:w]
    theta = np.arctan2((yy0 - h / 2) / h, (xx0 - w / 2) / w)  # angle round the piece, the ellipse of its shape
    # star tips: small, very bright spots (the wings are bright too, but large)
    lum = rgb @ [0.3, 0.55, 0.15] * al
    lab, n = ndimage.label(lum > 225)
    stars = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        area = (lab[sl] == i).sum()
        if 4 <= area <= 0.0012 * w * h:
            cy, cx = ndimage.center_of_mass(lab == i)
            stars.append((area, cx, cy))
    stars = [(cx, cy) for _, cx, cy in sorted(stars, reverse=True)[:6]]  # the big star tips, not every rim glint
    rng = np.random.default_rng(7)
    phase = rng.random(len(stars))
    fl = flare(int(h * 0.09), h * 0.07)
    s = fl.shape[0] // 2
    yy, xx = np.mgrid[0:h, 0:w]
    frames = []
    for i in range(N):
        u = i / N
        light = np.zeros((h, w))
        # the sweep: a slanted band crosses the gold in the first 40% of the loop
        if u < 0.4:
            pos = -0.3 * w + (u / 0.4) * 1.6 * w
            light += 0.85 * np.exp(-((xx + 0.45 * yy - pos) / (0.045 * w)) ** 2) * gold
        # two bright spots run round the swirls once a loop, the rest of the glow a little lit
        band = sum(np.exp(-(np.angle(np.exp(1j * (theta - 2 * np.pi * u - c))) / 0.5) ** 2) for c in (0, np.pi))
        blue = glow * (0.1 + 0.9 * band)
        light += blue
        for (cx, cy), ph in zip(stars, phase):
            v = max(0.0, np.sin(2 * np.pi * (u + ph))) ** 3  # each star flashes once a loop, at its own time
            if v < 0.02:
                continue
            x0, y0 = int(cx) - s, int(cy) - s
            a0, b0 = max(0, -y0), max(0, -x0)
            a1, b1 = min(fl.shape[0], h - y0), min(fl.shape[1], w - x0)
            light[y0 + a0:y0 + a1, x0 + b0:x0 + b1] += v * fl[a0:a1, b0:b1]
        lit = np.clip(light, 0, 1)
        share = (blue / np.maximum(light, 1e-6))[..., None]  # the glow's light is cyan, the rest warm white
        tint = (1 - share) * np.array([255.0, 250, 225]) + share * np.array([150.0, 235, 255])
        frames.append(np.dstack([tint, lit * 255]).astype(np.uint8))
    return frames, len(stars)


def portrait():
    """Mochi's head from the ms-flare base (mochi2/base.png, on white), for the panel's ring"""
    img = np.asarray(Image.open("mochi2/base.png").convert("RGB")).astype(float)
    lab, _ = ndimage.label(img.min(-1) > 238)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    a = 1 - ndimage.gaussian_filter(np.isin(lab, list(edge)).astype(float), 1.0)  # the white around her, not her fur
    cat = Image.fromarray(np.dstack([img, a * 255]).astype(np.uint8))
    S = 512
    out = Image.new("RGBA", (S, S), (16, 72, 80, 255))
    out.alpha_composite(cat.crop((420, -130, 1760, 1210)).resize((S, S), Image.LANCZOS))
    y, x = np.mgrid[0:S, 0:S]
    circle = np.clip((S / 2 - np.hypot(x - S / 2 + 0.5, y - S / 2 + 0.5)) / 2, 0, 1)
    arr = np.asarray(out).copy()
    arr[..., 3] = (circle * 255).astype(np.uint8)
    Image.fromarray(arr).resize((256, 256), Image.LANCZOS).save("final/hud-portrait.png", optimize=True)


def main():
    kit = np.asarray(Image.open(f"{D}/kit.png").convert("RGB")).astype(np.float32)
    k = kit.shape[1] / 1280
    keyed = key(kit)
    meta = {}
    for name, (x, y, w, h) in PIECES.items():
        box = (round(x * k), round(y * k), round((x + w) * k), round((y + h) * k))
        p = keyed[box[1]:box[3], box[0]:box[2]].copy()
        # keep the piece and its own sparkles, drop specks
        lab, n = ndimage.label(p[..., 3] > 40)
        sizes = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
        keep = ndimage.binary_dilation(np.isin(lab, 1 + np.nonzero(sizes >= 60)[0]), iterations=4)
        p[~keep, 3] = 0
        im = Image.fromarray(p.astype(np.uint8)).resize((w, h), Image.LANCZOS)
        im.save(f"final/hud-{name}-sharp.png", optimize=True)
        frames, ns = light_loop(np.asarray(im).astype(float))
        cols = max(1, 2048 // w)
        sheet = Image.new("RGBA", (w * cols, h * -(-N // cols)))
        for i, f in enumerate(frames):
            sheet.paste(Image.fromarray(f), (i % cols * w, i // cols * h))
        sheet.save(f"final/hud-{name}-anim.png", optimize=True)
        meta[name] = {"w": w, "h": h, "frames": N, "fps": FPS, "size": [w, h], "origin": [x, y]}
        print(f"{name}: {w}x{h}, {ns} star tips, sheet {sheet.size}")
    json.dump(meta, open(f"{D}/pieces.json", "w"), indent=1)
    portrait()
    panel_front()


def panel_front():
    """final/hud-panel-front.png: the panel's ring, its top star and the paw badge, drawn over the portrait (which
    sits over the panel), so the badge is not covered. Everything round the ring but its dark inside."""
    a = np.asarray(Image.open("final/hud-panel-sharp.png")).copy()
    h, w = a.shape[:2]
    CX, CY = 151, 148  # the ring's centre
    y, x = np.mgrid[0:h, 0:w]
    d = np.hypot(x - CX, y - CY)
    lab, _ = ndimage.label((a[..., :3] @ [0.3, 0.55, 0.15] < 90) & (d < 90))
    inside = ndimage.binary_dilation(lab == lab[CY, CX], iterations=1)
    a[..., 3] = np.where((d <= 105) & ~inside, a[..., 3], 0)
    Image.fromarray(a).save("final/hud-panel-front.png", optimize=True)


if __name__ == "__main__":
    main()
