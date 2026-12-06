"""Build a level's background strip (final/world-<n>.jpeg) from generated side-view scenes (level<n>-gen/).

Each scene is a nexabot gpt_image_2_5_flare picture with a level dirt path across it. The path is found by colour and
grass is cut off the bottom so the path's middle sits where game.html's GROUND is (324 of 440), then scaled to 900 px high like world.jpeg. Scenes are laid left to right; a mirrored copy of a scene
joins it seamlessly, two different scenes are crossfaded over FADE px.

    python build_level_world.py 1
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
GROUND_AT = 324 / 440  # the path's middle, as a share of the height (game.html GROUND / H)
OUT_H = 900
FADE = 140  # px (at OUT_H) over which two different scenes blend
# per level: the scenes in order, (file, mirrored)
LEVELS = {
    # ai-era ms-flare (gen_ai_era.py, paddyA3.jpg as style reference), 21:9 2k. One scene and its mirror only: a
    # crossfade to a second scene ghosted the palms. 3 copies keep the level's old length.
    1: [("flareA.jpg", False), ("flareA.jpg", True), ("flareA.jpg", False)],
    # ms-flare 21:9 2k kampung scene (stage2-preview/stage2.jpg for content, flareA.jpg for layout): stage2.jpg
    # itself has its path too low. Same scene-and-mirror layout as level 1.
    2: [("flareK.jpg", False), ("flareK.jpg", True), ("flareK.jpg", False)],
    # ms-flare 21:9 2k beach scene, flareA.jpg as layout reference
    3: [("flareB.jpg", False), ("flareB.jpg", True), ("flareB.jpg", False)],
    # ms-flare 21:9 2k rainforest scene, flareA.jpg as layout reference
    4: [("flareR.jpg", False), ("flareR.jpg", True), ("flareR.jpg", False)],
    # ms-flare 21:9 2k mangrove scene, flareA.jpg as layout reference
    5: [("flareM.jpg", False), ("flareM.jpg", True), ("flareM.jpg", False)],
    # ms-flare 21:9 2k limestone cave scene, flareA.jpg as layout reference
    6: [("flareC.jpg", False), ("flareC.jpg", True), ("flareC.jpg", False)],
    7: [("flareW.jpg", False), ("flareW.jpg", True), ("flareW.jpg", False)],
    8: [("flareP.jpg", False), ("flareP.jpg", True), ("flareP.jpg", False)],
    9: [("flareN.jpg", False), ("flareN.jpg", True), ("flareN.jpg", False)],
    10: [("flareT.jpg", False), ("flareT.jpg", True), ("flareT.jpg", False)],
}


def path_rows(img):
    """First and last row of the dirt path: rows mostly covered by reddish-brown."""
    a = np.asarray(img.convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dirt = (r > 130) & (g > 60) & (g < 150) & (b < 120) & (r - g > 40)
    rows = np.nonzero(dirt.mean(axis=1) > 0.5)[0]
    assert len(rows) > 20, "no dirt path found"
    return rows.min(), rows.max()


def place(img):
    """Cut grass off the bottom so the path's middle lands at GROUND_AT, then scale to OUT_H. Scenes are generated
    with the path a little above that spot (a deep meadow under it), so nothing is ever stretched or made up."""
    w, h = img.size
    top, bot = path_rows(img)
    keep = round((top + bot) / 2 / GROUND_AT)
    assert keep <= h, f"the path is too low in this scene ({keep - h} px short): generate it again"
    assert keep - bot > 0.12 * keep, "too little grass would be left under the path"
    return img.crop((0, 0, w, keep)).resize((round(w * OUT_H / keep), OUT_H), Image.LANCZOS)


def main(level):
    src = ROOT / f"level{level}-gen"
    strip, prev = None, None
    for name, mirror in LEVELS[level]:
        img = Image.open(src / name).convert("RGB")
        if mirror:
            img = ImageOps.mirror(img)
        img = place(img)
        if strip is None:
            strip = img
        elif prev == name:  # a scene and its mirror image meet edge to edge: no seam
            strip = concat(strip, img, 0)
        else:
            strip = concat(strip, img, FADE)
        prev = name
    out = ROOT / "final" / f"world-{level}.jpeg"
    strip.save(out, quality=90)
    print(f"wrote {out} {strip.size}")


def concat(a, b, fade):
    out = Image.new("RGB", (a.width + b.width - fade, OUT_H))
    out.paste(a, (0, 0))
    out.paste(b, (a.width - fade, 0))
    if fade:
        ramp = np.linspace(0, 1, fade)[None, :, None]
        left = np.asarray(a.crop((a.width - fade, 0, a.width, OUT_H))).astype(float)
        right = np.asarray(b.crop((0, 0, fade, OUT_H))).astype(float)
        out.paste(Image.fromarray((left * (1 - ramp) + right * ramp).astype(np.uint8)), (a.width - fade, 0))
    return out


if __name__ == "__main__":
    main(int(sys.argv[1]))
