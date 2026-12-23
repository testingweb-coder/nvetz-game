"""Atlases packed tight for the built games (build_standalone.py, build_web.py): every frame cut to what is drawn in it
and laid close to the next. The monsters' and bosses' cells are mostly empty, and empty pixels cost as much graphics
memory as drawn ones. Phaser puts a trimmed frame back in its place in the cell, so nothing in the game changes.
final/ keeps the plain cells: the other builders read them.

    python pack_atlas.py    self-check: every packed frame, put back in its cell, is the frame it came from
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

FIN = Path(__file__).resolve().parent / "final"
PAD = 4  # clear px between frames, so the smoothing at an edge never takes a neighbour's colour (some are shrunk in the game first)


def pack(png, js):
    """(picture, json) of final/<png> and final/<js>, packed"""
    im = Image.open(FIN / png).convert("RGBA")
    j = json.loads((FIN / js).read_text(encoding="utf-8"))
    boxes = {}  # the same cell used by two animations is kept once
    for f in j["frames"].values():
        r, s = f["frame"], f["spriteSourceSize"]
        key = (r["x"], r["y"], r["w"], r["h"])
        if key not in boxes:
            b = im.crop((key[0], key[1], key[0] + key[2], key[1] + key[3])).getchannel("A").getbbox() or (0, 0, 1, 1)
            boxes[key] = (key[0] + b[0], key[1] + b[1], b[2] - b[0], b[3] - b[1], b[0], b[1])
    order = sorted(boxes, key=lambda k: -boxes[k][3])
    area = sum((boxes[k][2] + PAD) * (boxes[k][3] + PAD) for k in order)
    widest = max(boxes[k][2] for k in order) + 2 * PAD
    best = None
    for W in range(max(widest, 256), 4097, 64):  # rows of falling height; the width that wastes least, 4096 at most
        x = y = PAD; h = 0; at = {}
        for k in order:
            w, hh = boxes[k][2], boxes[k][3]
            if x + w + PAD > W:
                x = PAD; y += h + PAD; h = 0
            at[k] = (x, y); x += w + PAD; h = max(h, hh)
        H = y + h + PAD
        if H <= 4096 and W * W >= area * 0.5 and (best is None or W * H < best[0]):
            best = (W * H, W, H, at)
    if best is None or best[0] >= im.width * im.height:
        return im, j
    _, W, H, at = best
    out = Image.new("RGBA", (W, H))
    for k in order:
        x, y, w, h, *_ = boxes[k]
        out.paste(im.crop((x, y, x + w, y + h)), at[k])
    for f in j["frames"].values():
        r, s = f["frame"], f["spriteSourceSize"]
        k = (r["x"], r["y"], r["w"], r["h"]); _, _, w, h, dx, dy = boxes[k]
        f["frame"] = {"x": at[k][0], "y": at[k][1], "w": w, "h": h}
        f["spriteSourceSize"] = {"x": s["x"] + dx, "y": s["y"] + dy, "w": w, "h": h}
        f["trimmed"] = True
    j["meta"]["size"] = {"w": W, "h": H}
    return out, j


def cell(im, f):
    r, s, z = f["frame"], f["spriteSourceSize"], f["sourceSize"]
    c = Image.new("RGBA", (z["w"], z["h"]))
    c.paste(im.crop((r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"])), (s["x"], s["y"]))
    return np.asarray(c)


def check(pair):
    png, js = pair
    a, ja = Image.open(FIN / png).convert("RGBA"), json.loads((FIN / js).read_text(encoding="utf-8"))
    b, jb = pack(png, js)
    assert ja["frames"].keys() == jb["frames"].keys() and max(b.size) <= 4096
    for k in ja["frames"]:
        assert np.array_equal(cell(a, ja["frames"][k]), cell(b, jb["frames"][k])), (png, k)
    return f"{png:24} {a.width}x{a.height} -> {b.width}x{b.height}", a.width * a.height * 4e-6, b.width * b.height * 4e-6


if __name__ == "__main__":
    import re
    from concurrent.futures import ProcessPoolExecutor
    html = (FIN / "game.html").read_text(encoding="utf-8")
    atlases = json.loads(re.search(r'id="assets">(.*?)</script>', html, re.S).group(1))["atlas"].values()
    with ProcessPoolExecutor(5) as ex:
        rows = list(ex.map(check, atlases))
    for r, x, y in rows:
        print(f"{r}  {x:5.1f} -> {y:5.1f} MB")
    print(f"all: {sum(r[1] for r in rows):.0f} -> {sum(r[2] for r in rows):.0f} MB of graphics memory; every frame unchanged")
