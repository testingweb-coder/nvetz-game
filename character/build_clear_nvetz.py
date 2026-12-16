"""clear/kit-m-nvetz.png: the LEVEL CLEAR kit with the Nvetz bottle (the level's pickup, kampung-gen/mist.png) in the
bar's second slot instead of the purple potion. No generator: the potion's patch is rebuilt from the same bar (the
socket's middle columns further right; its rounded left end is its right end mirrored), then the bottle goes on top
with a thick dark outline like the other slot icons. build_clear.py reads the result.

    python build_clear_nvetz.py && python build_clear.py
"""
import numpy as np
from PIL import Image
from scipy import ndimage

from build_kampung import keyed

SRC, OUT = "clear/kit-m.png", "clear/kit-m-nvetz.png"
X0, X1, Y0, Y1 = 866, 1014, 718, 908   # the potion with its cork and outline
L, R, CAP = 869, 1373, 64              # the socket's outer left edge, its right edge, the rounded end's width
SHIFT = 160                            # middle columns from here: clean socket, wood and rims
CX, BOTTOM, HEIGHT, LINE = 936, 900, 176, 6  # the bottle: centre, bottom, height (the potion's), outline px


def main():
    img = np.asarray(Image.open(SRC).convert("RGB")).copy()
    for x in range(X0, X1):
        src = R - (x - L) if L <= x < L + CAP else x + SHIFT if x >= L else x
        img[Y0:Y1, x] = img[Y0:Y1, src]
    # the bottle as the pickup draws it (build_kampung.mist): the clear cap came out lilac off the magenta
    b = keyed("mist").astype(np.float32)
    r, g, bl = b[..., 0], b[..., 1], b[..., 2]
    purple = (r - g > 20) & (bl - g > 20)
    lum = (r + g + bl) / 3
    for i, k in enumerate((0.93, 0.98, 1.04)):
        b[..., i] = np.where(purple, np.clip(lum * k, 0, 255), b[..., i])
    bottle = Image.fromarray(b.astype(np.uint8), "RGBA")
    bottle = bottle.resize((round(bottle.width * HEIGHT / bottle.height), HEIGHT), Image.LANCZOS)
    alpha = np.asarray(bottle)[..., 3] > 128
    pad = LINE + 2
    ring = ndimage.binary_dilation(np.pad(alpha, pad), iterations=LINE)
    icon = Image.new("RGBA", (bottle.width + 2 * pad, bottle.height + 2 * pad))
    icon.paste(Image.new("RGBA", icon.size, (30, 15, 5, 255)), (0, 0), Image.fromarray((ring * 255).astype(np.uint8)))
    icon.alpha_composite(bottle, (pad, pad))
    out = Image.fromarray(img).convert("RGBA")
    out.alpha_composite(icon, (CX - icon.width // 2, BOTTOM + pad - icon.height))
    out.convert("RGB").save(OUT)
    print("wrote", OUT, "bottle", icon.size)


if __name__ == "__main__":
    main()
