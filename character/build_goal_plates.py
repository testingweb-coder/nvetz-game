"""Cut the "DEFEAT THE <BOSS>!" plates (goal-gen/*.png, Nexabot NexaVids on magenta) into final/goal-1..3.png:
levels 1-3's boss fight openers (game.html showGoal). Run from character/: python build_goal_plates.py"""
from pathlib import Path
import numpy as np
from scipy import ndimage

import build_kampung as bk
from build_select import key_magenta_trim

GEN = Path(__file__).parent / "goal-gen"
R = bk.RES


def run():
    for n, name in ((1, "buffalo"), (2, "goose"), (3, "octopus")):
        plate = bk.Image.fromarray(bk.trim(key_magenta_trim(GEN / f"{name}.png")), "RGBA")
        bk.save(bk.fit(plate, 470 * R, 200 * R), f"goal-{n}.png")  # shown up to 470 screen px wide
    # the Nvetz Mist pickup plate: the count goes in its empty round badge; print where that badge is, as shares of the
    # plate (platformer.js MIST_BADGE): the dark teal pixels in its right third
    plate = bk.Image.fromarray(bk.trim(key_magenta_trim(GEN / "mist.png")), "RGBA")
    a = bk.np.asarray(plate).astype(int); h, w = a.shape[:2]
    dark = (a[..., 3] > 200) & (a[..., 0] < 40) & (a[..., 1] > 40) & (a[..., 1] < 90) & (a[..., 2] > 50) & (a[..., 2] < 100)
    dark[:, : w * 2 // 3] = False
    ys, xs = bk.np.nonzero(dark)
    print(f"mist badge at {xs.mean() / w:.3f}, {ys.mean() / h:.3f}, radius {(xs.max() - xs.min()) / 2 / w:.3f} of the width")
    bk.save(bk.fit(plate, 360 * R, 120 * R), "goal-mist.png")
    # the clear card's SPECIAL WORLD OPEN! plate: its island's see-through mist keeps a magenta cast, pulled out here
    a = key_magenta_trim(GEN / "special.png").astype(int)
    over = bk.np.clip(bk.np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, None)
    a[..., 0] -= over; a[..., 2] -= over
    plate = bk.Image.fromarray(bk.trim(a.astype(bk.np.uint8)), "RGBA")
    bk.save(bk.fit(plate, 420 * R, 140 * R), "goal-special.png")
    # THE GATE IS OPEN! (openGate): plain key, like the boss plates (its red hibiscus would lose colour to the mist fix)
    plate = bk.Image.fromarray(bk.trim(key_magenta_trim(GEN / "gate.png")), "RGBA")
    bk.save(bk.fit(plate, 420 * R, 160 * R), "goal-gate.png")
    # CHECKPOINT! (updateCheckpoints), shown in every level so nothing on it belongs to one: a frame at 2 s of the
    # KZMart Omni clip (gen-checkpoint.sh), before its sparkle dust drifts in; cropped off the stray star at bottom right
    im = bk.Image.open(GEN / "checkpoint.png").convert("RGB").crop((100, 55, 1170, 585))
    im.save(GEN / "checkpoint-cut.png")
    a = key_magenta_trim(GEN / "checkpoint-cut.png").astype(int)
    # the clip's magenta has a soft glow behind the flag: despill it (no reds on this plate) and drop the faint haze
    over = np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, None)
    a[..., 0] -= over; a[..., 2] -= over
    a[..., 3][a[..., 3] < 110] = 0
    plate = bk.Image.fromarray(bk.trim(np.clip(a, 0, 255).astype(np.uint8)), "RGBA")
    bk.save(bk.fit(plate, 420 * R, 180 * R), "goal-checkpoint.png")

    # the item plates (platformer.js plate) and each art's THE GATE IS OPEN! (openGate): gen-plates.sh clips
    for name, out, w, h in CLIPS:
        if (GEN / f"{name}.mp4").exists(): clip_plate(name, out, w, h)


# goal-gen name, final file, fit box (px at R 1)
CLIPS = [("ketupat", "item-ketupat.png", 380, 170), ("fire", "item-fire.png", 400, 170), ("wau", "item-wau.png", 400, 170),
         ("oneup", "item-oneup.png", 300, 130), ("gate1", "goal-gate-kp.png", 320, 280), ("gate2", "goal-gate-ko.png", 320, 280),
         ("gate3", "goal-gate-kb.png", 320, 280), ("gate4", "goal-gate-kr.png", 320, 280)]
AT = {"ketupat": 5, "fire": 6, "wau": 3, "oneup": 2.5, "gate1": 5.5, "gate2": 5.5, "gate3": 1.5, "gate4": 5.5}  # seconds into each clip: a clean frame (no shine sweep, no dust)


def clip_plate(name, out, w, h):
    """A frame of a KZMart Omni clip on magenta: cropped to what is not magenta, keyed, despilled (the clips' magenta
    glows a little behind the art), its faint haze dropped."""
    import subprocess
    png = GEN / f"{name}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(AT.get(name, 2.0)), "-i", str(GEN / f"{name}.mp4"),
                    "-frames:v", "1", str(png)], check=True)
    a = key_magenta_trim(png).astype(int)
    over = np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, None)
    a[..., 0] -= over; a[..., 2] -= over
    a[..., 3][a[..., 3] < 110] = 0
    # the sparkle dust and smoke puffs round it: keep only pieces of a fair size (flames touch the plate, so they stay)
    lab, n = ndimage.label(a[..., 3] > 0)
    size = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
    a[..., 3][~np.isin(lab, 1 + np.flatnonzero(size >= size.max() * 0.01))] = 0
    plate = bk.Image.fromarray(bk.trim(np.clip(a, 0, 255).astype(np.uint8)), "RGBA")
    bk.save(bk.fit(plate, w * R, h * R), out)


if __name__ == "__main__":
    run()
