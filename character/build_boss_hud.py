"""Build the boss plate of the top HUD: final/hud-boss-sharp.png + final/hud-boss-anim.png (light loop), hud-boss/piece.json.

hud-boss/kit.png is ms-flare's boss plate, the mirror of Mochi's panel: name plate on the left with three HP sockets,
a portrait ring on the right with buffalo horns and a bull-skull badge (prompt in hud-boss/prompt.txt, refs: the Mochi
panel and mon/buffalo-master.png). It came back on black (kit-black.png) and was redrawn on magenta like clear/kit-m.png.
piece.json holds where the game draws the boss's face, name and HP: in sharp-image pixels.

    python build_boss_hud.py [goose]

goose: level 2's plate, hud-boss/kit-goose.png (ms-flare redrew kit.png with goose wings and a footprint badge in
place of the horns and skull; its sockets and ring measured within 5 sheet px of kit.png's, so piece.json holds for
it too) into final/hud-boss-goose-*.png.
"""
import sys
import json

import numpy as np
from PIL import Image
from scipy import ndimage
from build_hud2 import key, light_loop, N, FPS

K, ANIM_K = 0.4, 0.5      # sharp piece at 0.4 of the 2688 sheet; the light loop at half that
BOX = (788, 77, 2550, 885)  # the piece on the sheet, with a margin
# measured on kit.png: the three HP sockets, the portrait ring's inside and the name half of the plate (sheet pixels)
SOCKETS = [(1181, 563), (1418, 563), (1642, 563)]
SOCKET_R, RING, RING_R, NAME = 80, (2132, 455), 222, (1410, 357)


def main(name=""):
    sfx = f"-{name}" if name else ""
    img = np.asarray(Image.open(f"hud-boss/kit{sfx}.png").convert("RGB")).astype(np.float32)
    x0, y0, x1, y1 = BOX
    p = key(img)[y0:y1, x0:x1].copy()
    lab, n = ndimage.label(p[..., 3] > 40)  # keep the piece and its stars, drop specks
    sizes = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
    p[~ndimage.binary_dilation(np.isin(lab, 1 + np.nonzero(sizes >= 60)[0]), iterations=4), 3] = 0
    im = Image.fromarray(np.clip(p, 0, 255).astype(np.uint8))
    w, h = round(im.width * K), round(im.height * K)
    im = im.resize((w, h), Image.LANCZOS)
    im.save(f"final/hud-boss{sfx}-sharp.png", optimize=True)
    aw, ah = round(w * ANIM_K), round(h * ANIM_K)
    frames, ns = light_loop(np.asarray(im.resize((aw, ah), Image.LANCZOS)).astype(float))
    cols = max(1, 2048 // aw)
    sheet = Image.new("RGBA", (cols * aw, ah * -(-N // cols)))
    for i, f in enumerate(frames):
        sheet.paste(Image.fromarray(f), (i % cols * aw, i // cols * ah))
    sheet.save(f"final/hud-boss{sfx}-anim.png", optimize=True)
    at = lambda x, y: [round((x - x0) * K, 1), round((y - y0) * K, 1)]
    meta = {"w": w, "h": h, "aw": aw, "ah": ah, "fps": FPS, "sockets": [at(*s) for s in SOCKETS], "socketR": SOCKET_R * K,
            "ring": at(*RING), "ringR": RING_R * K, "name": at(*NAME)}
    json.dump(meta, open("hud-boss/piece.json", "w"), indent=1)
    print(json.dumps(meta), "stars", ns, "sheet", sheet.size)


if __name__ == "__main__":
    main(*sys.argv[1:])
