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
         ("gate3", "goal-gate-kb.png", 320, 280), ("gate4", "goal-gate-kr.png", 320, 280),
         ("boss4", "goal-4.png", 470, 290),  # boss4.mp4: mon/l4/plate-goal.mp4
         *((f"down/{n}", f"down-{n}.png", 470, 290) for n in (1, 2, 4))]  # <BOSS> DEFEATED! (down/gen.sh; 3: down/octopus.py)
AT = {"ketupat": 5, "fire": 6, "wau": 3, "oneup": 2.5, "gate1": 5.5, "gate2": 5.5, "gate3": 1.5, "gate4": 5.5, "boss4": 11.0, "down/1": 3.0, "down/2": 3.5, "down/4": 2.0}
# a down- clip's clean piece, s: the boss flops from the first to the second, then to the third and back (rays and stars come after)
FLOP = {"down/1": (1.5, 4.5, 5.6), "down/2": (2.55, 3.15, 3.8), "down/4": (0.5, 3.5, 4.6)}  # seconds into each clip: a clean frame (no shine sweep, no dust)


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
    plate = bk.fit(bk.Image.fromarray(bk.trim(np.clip(a, 0, 255).astype(np.uint8)), "RGBA"), w * R, h * R)
    bk.save(plate, out)
    if name.startswith("down/"): moving(name, Path(out).stem, a[..., 3], plate)


def moving(name, stem, alpha, plate):
    """The same clip's FLOP, 4 s of it, for build_pop3.py: its piece in pop3/ and where the plate is in it (that script's 1920 px frame)."""
    import json, subprocess
    ys, xs = np.nonzero(alpha)
    a, rest, b = FLOP[name]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-i", str(GEN / f"{name}.mp4"), "-t", str(b - a), "-vf", "fps=24",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, 720, 1280, 3)
    n, k = len(f) - 1, round((rest - a) * 24)
    order = list(range(n)) + [n - i % (2 * (n - k)) if i % (2 * (n - k)) <= n - k else k + i % (2 * (n - k)) - (n - k) for i in range(96)]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "24", "-i", "-",
                    "-crf", "10", "-pix_fmt", "yuv444p", f"pop3/clip-{stem}.mp4"], input=f[order[:96]].tobytes(), check=True)
    meta = json.load(open("pop3/meta.json"))
    meta[stem] = {"s": (xs.max() + 1 - xs.min()) / plate.width * 1.5, "x": xs.min() * 1.5, "y": ys.min() * 1.5, "w": plate.width, "h": plate.height}
    json.dump(meta, open("pop3/meta.json", "w"))


if __name__ == "__main__":
    run()
