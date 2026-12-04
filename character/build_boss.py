"""Build final/boss.png + boss-phaser.json from boss-run1's atlas.

sprite-gen fits each row to the cell on its own, so a row with a wide pose (the attack lunge)
comes out smaller than idle. Each row is scaled about the feet so a reference pose matches
idle's body length (frame width): REF names that pose per row; rows within 3% are left alone.
Run after editing boss-run1:  python build_boss.py  (also rebuilds game-standalone.html)
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
RUN = ROOT / "boss-run1"
FIN = ROOT / "final"
FEET_Y = 261  # baseline every extracted frame stands on (cell px)
# reference frame per row: a standing pose comparable with idle (None = median of all frames)
REF = {"walk": None, "roar": 0, "attack": 3, "hurt": 3, "faint": 0}


def bbox(cell):
    return Image.fromarray((np.asarray(cell)[..., 3] > 8).astype(np.uint8) * 255).getbbox()


def main():
    man = json.loads((RUN / "manifest.json").read_text(encoding="utf-8"))
    sheet = Image.open(RUN / "sprite-sheet-alpha.png").convert("RGBA")
    rows = man["frame_layout"]["rows"]
    anim = man["animation"]["rows"]
    cw, ch = man["frame_layout"]["cellWidth"], man["frame_layout"]["cellHeight"]
    cells = {s.removeprefix("side_"): [sheet.crop((c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"])) for c in cs]
             for s, cs in rows.items()}

    width = lambda im: (lambda b: b[2] - b[0])(bbox(im))
    idle_w = float(np.median([width(c) for c in cells["idle"]]))
    out = Image.new("RGBA", sheet.size)
    frames, anims = {}, {}
    for r, (name, cs) in enumerate(cells.items()):
        ref = REF.get(name, "idle")
        if ref == "idle":
            k = 1.0
        else:
            w = float(np.median([width(c) for c in cs])) if ref is None else width(cs[ref])
            k = idle_w / w if abs(idle_w / w - 1) > 0.03 else 1.0
        for i, c in enumerate(cs):
            if k != 1.0:
                big = c.resize((round(cw * k), round(ch * k)), Image.LANCZOS)
                # keep the centre column and the feet line where they were
                x0, y0 = round(cw / 2 * k - cw / 2), round(FEET_Y * k - FEET_Y)
                c = big.crop((x0, y0, x0 + cw, y0 + ch))  # outside the image crops to transparent
                top = bbox(c)[1]
                assert top > 0, f"{name}_{i} clipped at the top after scaling by {k:.2f}"
            out.alpha_composite(c, (i * cw, r * ch))
            frames[f"{name}_{i}"] = {"frame": {"x": i * cw, "y": r * ch, "w": cw, "h": ch}, "rotated": False,
                                     "trimmed": False, "spriteSourceSize": {"x": 0, "y": 0, "w": cw, "h": ch},
                                     "sourceSize": {"w": cw, "h": ch}}
        a = anim["side_" + name]
        anims[name] = {"fps": a["fps"], "loop": a["loop"], "frames": [f"{name}_{i}" for i in range(len(cs))]}
        print(f"{name:7s} scale {k:.2f}")

    out.save(FIN / "boss.png", optimize=True)
    (FIN / "boss-phaser.json").write_text(json.dumps(
        {"frames": frames, "meta": {"app": "sprite-gen", "image": "boss.png", "format": "RGBA8888",
                                    "size": {"w": out.width, "h": out.height}, "scale": "1",
                                    "feet_y": FEET_Y, "animations": anims}}, indent=2), encoding="utf-8")
    print(f"wrote {FIN / 'boss.png'} {out.size}")


if __name__ == "__main__":
    main()
    import build_standalone  # keep final/game-standalone.html in step with the new atlas
    build_standalone.main()
