"""Build the platform levels' monster and boss atlases from Agent Sprite Forge sets: level 1 (final/snake, bee,
squirrel, buffalo .png + -phaser.json), level 2 (duckling, rooster, turkey, goose), level 3 (crab, seagull, turtle, octopus; seahorse, as level 4's: mon/l4/master-seahorse.txt),
level 4 (monkey, pangolin, hornbill, orangutan: stills and clips from KZMart, mon/l4/plan.sh and film.sh), level 5 the same
way (mudskipper, horseshoe, kingfisher, croc: mon/l4/refs5.py, masters5.sh).

Every monster went through ASF's full flow, as Mochi did: master_still.py approve (mon/asf/<name>-m, from the Nano
Banana 2.1 still mon/<name>-master.png), sprite_set.py plan, one Nexabot clip per action filmed from ASF's own job input
by asf/film.sh, then sprite_set.py run (keying, registration, QC). mon/asf/<name>-w holds the actions re-planned on ASF's
16:9 canvas (plan_wide.py): on a square canvas film.sh pads the input to 16:9 and crops the clip back, which cut tails.
Most Nexabot takes fail one of ASF's gates, so frames come from each take's keyed frames (its registered frames where
ASF registered the take) and the frames ASF's QC flagged (edge, turn, extra) are never used.

One-shots are cut automatically: the frames where the pose moves away from frame 0 (the master pose), sampled
evenly; a defeat runs until the body settles. Loops are cut where two frames match in pose AND motion. Every action
is placed by its own frame 0, the master pose, so actions filmed on different canvases line up.
The monsters' cells stay the old 192 px ones with the feet on y 180 (the bee's middle on 0.6 of the cell), and
each monster is scaled so its master pose is as wide as its old idle_0: platformer.js's scales and bodies stay.

    python build_monsters_asf.py [names]
"""
import io
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from build_pop3 import dark_rim

ROOT = Path(__file__).resolve().parent
MON, FIN, ASF = ROOT / "mon", ROOT / "final", ROOT / "mon" / "asf"
CELL, CH, FEET, COLS = 192, 192, 180, 8  # cell width, height, feet line; build() switches them to SIZE[name]
# level 1's boss: game.html LEVELS[1].boss cell and feet. Wider than its old 320 px square: the lunge and the fallen
# pose are longer than the standing buffalo
SIZE = {"buffalo": (440, 320, 304), "goose": (440, 320, 304), "octopus": (440, 320, 304), "orangutan": (440, 320, 304),   # levels 2 to 4's bosses the same
        "croc": (512, 320, 304), "spider": (512, 320, 304),  # the crocodile's bite stretches it half as long again
        "horseshoe": (288, 288, 270)}  # half as large again as the other monsters': its long tail takes half the width (platformer.js createEnemies)

# game action: (ASF set/action, how to cut, ms each). Cuts: ("loop", shortest, longest cycle) or
# ("shot", frames) for a move that returns to the master pose, ("fall", frames) for a defeat
SRC = {
    "snake": {"walk": ("snake-w/walk", ("loop", 24, 60), 1000 / 24),
              "hurt": ("snake-w/hurt", ("shot", 7), 70),
              "faint": ("snake/defeat", ("fall", 12), 80)},
    "bee": {"fly": ("bee/walk", ("loop", 8, 40), 1000 / 24),
            "hurt": ("bee-w/hurt", ("shot", 7), 70),
            "faint": ("bee/defeat", ("fall", 12), 80)},
    "squirrel": {"idle": ("squirrel/idle", ("loop", 36, 100), 1000 / 24),
                 "hurt": ("squirrel-w/hurt", ("shot", 7), 70),
                 "faint": ("squirrel/defeat", ("fall", 12), 80)},
    "buffalo": {"idle": ("buffalo/idle", ("loop", 48, 107), 1000 / 24),  # in its own atlas (OWN_IDLE), like Mochi's
                "walk": ("buffalo/walk", ("loop", 30, 60), 1000 / 27),  # 27 fps: the planted hooves go back about as fast as it walks
                "roar": ("buffalo/cast", ("shot", 15), 80),
                "attack": ("buffalo/attack", ("shot", 12), 60),
                "hurt": ("buffalo-w/hurt", ("shot", 8), 70),
                "faint": ("buffalo/defeat", ("fall", 14), 90)},
    # level 2 (mon/asf/<name>-w only)
    "duckling": {"walk": ("duckling-w/walk", ("loop", 12, 40), 1000 / 24),
                 "hurt": ("duckling-w/hurt", ("shot", 7), 70),
                 "faint": ("duckling-w/defeat", ("fall", 12), 80)},
    "turkey": {"walk": ("turkey-w/walk", ("loop", 12, 40), 1000 / 24),
               "hurt": ("turkey-w/hurt", ("shot", 7), 70),
               "faint": ("turkey-w/defeat", ("fall", 12), 80)},
    "rooster": {"idle": ("rooster-w/idle", ("loop", 36, 100), 1000 / 24),
                "hurt": ("rooster-w/hurt", ("shot", 7), 70),
                "faint": ("rooster-w/defeat", ("fall", 12), 80)},
    "goose": {"idle": ("goose-w/idle", ("loop", 48, 107), 1000 / 24),
              "walk": ("goose-w/walk", ("loop", 20, 60), 1000 / 24),
              "roar": ("goose-w/cast", ("shot", 15), 80),
              "attack": ("goose-w/attack", ("shot", 12), 60),
              "hurt": ("goose-w/hurt", ("shot", 8), 70),
              "faint": ("goose-w/defeat", ("fall", 14), 90)},
    # level 3 (the octopus keyed on green: it is pink-purple)
    "crab": {"walk": ("crab-w/walk", ("loop", 12, 40), 1000 / 24),
             "hurt": ("crab-w/hurt", ("shot", 7), 70),
             "faint": ("crab-w/defeat", ("fall", 12), 80)},
    "turtle": {"walk": ("turtle-w2/walk", ("loop", 16, 48), 1000 / 24),  # turtle-w2: refilmed, the legs melted into flippers
               "hurt": ("turtle-w/hurt", ("shot", 7), 70),
               "faint": ("turtle-w/defeat", ("fall", 12), 80)},
    "seagull": {"fly": ("seagull-w/walk", ("loop", 8, 40), 1000 / 24),
                "hurt": ("seagull-w/hurt", ("shot", 7), 70),
                "faint": ("seagull-w/defeat", ("fall", 12), 80)},
    "octopus": {"idle": ("octopus-w/idle", ("loop", 48, 107), 1000 / 24),
                "walk": ("octopus-w/walk", ("loop", 20, 40), 1000 / 24),  # up to 60 frames would not fit the 4096 px atlas
                "roar": ("octopus-w/cast", ("shot", 15), 80),
                "attack": ("octopus-w/attack", ("shot", 12), 60),
                "hurt": ("octopus-w/hurt", ("shot", 8), 70),
                "faint": ("octopus-w/defeat", ("fall", 14), 90)},
    "seahorse": {"idle": ("seahorse-w/idle", ("loop", 36, 100), 1000 / 24),
               "hurt": ("seahorse-w/hurt", ("shot", 7), 70),
               "faint": ("seahorse-w/defeat", ("fall", 12), 80)},
    # level 4
    "monkey": {"idle": ("monkey-w/idle", ("loop", 36, 100), 1000 / 24),
               "hurt": ("monkey-w/hurt", ("shot", 7), 70),
               "faint": ("monkey-w/defeat", ("fall", 12), 80)},
    "pangolin": {"walk": ("pangolin-w/walk", ("loop", 12, 48), 1000 / 24),
                 "hurt": ("pangolin-w/hurt", ("shot", 7), 70),
                 "faint": ("pangolin-w/defeat", ("fall", 12), 80)},
    "hornbill": {"fly": ("hornbill-w/walk", ("loop", 8, 40), 1000 / 24),
                 "hurt": ("hornbill-w/hurt", ("shot", 7), 70),
                 "faint": ("hornbill-w/defeat", ("fall", 12), 80)},
    "orangutan": {"idle": ("orangutan-w/idle", ("loop", 48, 107), 1000 / 24),
                  "walk": ("orangutan-w/walk", ("loop", 20, 40), 1000 / 24),
                  "roar": ("orangutan-w/cast", ("shot", 15), 80),
                  "attack": ("orangutan-w/attack", ("shot", 12), 60),
                  "hurt": ("orangutan-w/defeat", ("shot", 8), 70),
                  "faint": ("orangutan-w/defeat", ("fall", 14), 90)},
    # level 5
    "mudskipper": {"idle": ("mudskipper-w/idle", ("loop", 36, 100), 1000 / 24),
                   "hurt": ("mudskipper-w/hurt", ("shot", 7), 70),
                   "faint": ("mudskipper-w/defeat", ("fall", 12), 80)},
    "horseshoe": {"walk": ("horseshoe-w/walk", ("loop", 12, 40), 1000 / 24),
                  "hurt": ("horseshoe-w/hurt", ("shot", 7), 70),
                  "faint": ("horseshoe-w/defeat", ("fall", 12), 80)},
    "kingfisher": {"fly": ("kingfisher-w/walk", ("loop", 8, 40), 1000 / 24),
                   "hurt": ("kingfisher-w/hurt", ("shot", 7), 70),
                   "faint": ("kingfisher-w/defeat", ("fall", 12), 80)},
    "croc": {"idle": ("croc-w/idle", ("loop", 48, 95), 1000 / 24),
             "walk": ("croc-w/walk", ("loop", 20, 40), 1000 / 24),
             "roar": ("croc-w/cast", ("shot", 15), 80),
             "attack": ("croc-w/attack", ("shot", 12), 60),
             "hurt": ("croc-w/defeat", ("recoil", 5, 34), 70),
             "faint": ("croc-w/defeat", ("fall", 14), 90)},
    # level 6
    "cricket": {"idle": ("cricket-w/idle", ("loop", 36, 100), 1000 / 24),
                "hurt": ("cricket-w/hurt", ("shot", 7), 70),
                "faint": ("cricket-w/defeat", ("fall", 12), 80)},
    "scorpion": {"walk": ("scorpion-w/walk", ("loop", 12, 40), 1000 / 24),
                 "hurt": ("scorpion-w/hurt", ("shot", 7), 70),
                 "faint": ("scorpion-w/defeat", ("fall", 12), 80)},
    "bat": {"fly": ("bat-w/walk", ("loop", 8, 40), 1000 / 24),
            "hurt": ("bat-w/hurt", ("shot", 7), 70),
            "faint": ("bat-w/defeat", ("fall", 12), 80)},
    "spider": {"idle": ("spider-w/idle", ("loop", 48, 95), 1000 / 24),
               "walk": ("spider-w/walk", ("loop", 20, 40), 1000 / 24),
               "roar": ("spider-w/cast", ("shot", 15), 80),
               "attack": ("spider-w/attack", ("shot", 12), 60),
               "hurt": ("spider-w/defeat", ("recoil", 5, 34), 70),
               "faint": ("spider-w/defeat", ("fall", 14), 90)},
}
OWN_IDLE = {"buffalo": ("idle",), "goose": ("idle",), "octopus": ("idle",), "orangutan": ("idle",), "croc": ("idle",), "spider": ("idle",)}  # these in final/<name>-idle.png (atlas "<name>Idle" in game.html): no room in the main one
# the squirrel's hop poses (platformer.js sets them by name) from its jump: crouch, leap (highest), land
HOP = {"squirrel": "squirrel-w/jump", "rooster": "rooster-w/jump", "monkey": "monkey-w/jump", "mudskipper": "mudskipper-w/jump", "seahorse": "seahorse-w/jump", "cricket": "cricket-w/jump"}
# level 2 has no old atlas to match: the master pose's width in cell px (heights ~120, 150, 140, 270)
WANT = {"duckling": 75, "rooster": 116, "turkey": 123, "goose": 193, "crab": 110, "turtle": 130, "seagull": 110, "octopus": 210, "seahorse": 84,
        "monkey": 128, "pangolin": 175, "hornbill": 125, "orangutan": 162,
        "mudskipper": 135, "horseshoe": 276, "kingfisher": 150, "croc": 324,
        "cricket": 150, "scorpion": 150, "bat": 160, "spider": 330}
STEADY = {("buffalo", "walk")}  # the clip walks in place but sways back and forth: each frame shifted so its torso stays put
# area grows for real here (wings spread), not a generator zoom: frames are not scaled back. (The defeats are zooms:
# the goose's grew 2x, like the buffalo's, and drew it lying twice its size.)
NOZOOM = {("goose", "roar"), ("orangutan", "roar"), ("hornbill", "fly"), ("hornbill", "hurt"), ("hornbill", "faint"),
          ("croc", "roar"), ("kingfisher", "fly"), ("kingfisher", "hurt"), ("kingfisher", "faint"),
          ("spider", "roar"), ("bat", "fly"), ("bat", "hurt"), ("bat", "faint")}
# a shot cut by hand: (first, last) frame, or the frames in order. rooster hurt: a second rooster runs in at 23-32; the squawk after is the hurt
RANGE = {("cricket", "hurt"): (12, 27), ("scorpion", "hurt"): [22, 23, 24, 25, 26, 27, 30], ("spider", "roar"): (3, 57), ("spider", "attack"): (8, 58), ("scorpion", "faint"): [6, 12, 21, 27, 30, 33, 36, 39, 42, 45, 48, 54], ("spider", "hurt"): [7, 8, 9, 20, 21, 23, 25, 28, 39], ("spider", "faint"): [9, 20, 22, 24, 33, 42, 66, 72, 75, 78, 81, 84, 87, 93], ("bat", "hurt"): (29, 46), ("bat", "faint"): (18, 57), ("seahorse", "hurt"): (5, 36), ("seahorse", "faint"): (48, 84), ("rooster", "hurt"): (33, 50), ("crab", "hurt"): (27, 49), ("monkey", "hurt"): (21, 32), ("hornbill", "hurt"): (8, 30),
         ("orangutan", "attack"): [7, 12, 16, 20, 24, 26, 30, 36, 44, 51, 58, 65], ("orangutan", "hurt"): [22, 27, 31, 35, 37, 33, 28, 23]}  # monkey: a fist and a burst before 21; crab: frame 26 has an orange flame swoosh; orangutan: 27-29 of its swing have a pink smear; KZMart refused its hurt clip, so the dizzy stagger of its faint, down and up again
MID = {"bee": 0.6, "seagull": 0.6, "hornbill": 0.6, "kingfisher": 0.6, "bat": 0.6}  # flyers: the body's middle on this fraction of the cell, not the feet on FEET
BAD_GATES = ("edge", "turn", "extra")  # not "background": a few off-key backdrop pixels, the keyed body is fine


def bbox(a):
    ys, xs = np.nonzero(a[..., 3] > 16)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


class Take:
    """One ASF take: its frames (registered if ASF registered it, else keyed) and the frames its QC flagged."""

    def __init__(self, src):
        s, act = src.split("/")
        t = ASF / s / "actions" / act / "takes" / "t01"
        reg = sorted((t / "registered" / "frames").glob("frame_*.png"))
        self.files = reg or sorted((t / "keyed" / "frames-clean").glob("clean_*.png"))
        qc = json.loads((t / "qc.json").read_text(encoding="utf-8"))
        self.bad = {f for g in BAD_GATES if qc["gates"].get(g, {}).get("status") == "fail" for f in qc["gates"][g].get("frames", [])}
        if src == "orangutan-w/idle":  # flagged "edge" for green dust at the frame's edge, which __getitem__ drops: the body is clear of it
            self.bad.clear()
        # Nexabot's watermark (a sparkle, bottom right of a 16:9 frame) counts as an extra object to ASF on a small body:
        # a frame flagged "extra" stays bad only if something else besides it is detached from the body
        ex = qc["gates"].get("extra", {})
        if ex.get("status") == "fail":
            self.bad -= {f for f in ex.get("frames", []) if f not in self.bad_other(qc, f) and not self.extra(f)}
        # area out of band: the generator zoomed (the body cannot grow); those frames are scaled back (zoom())
        area = qc["gates"].get("area", {})
        self.zoomed = set(area.get("frames", [])) if area.get("status") == "fail" else set()
        # feet drift: the generator's camera moved, so each frame's feet go on the ground line, not frame 0's offset
        self.drift = qc["gates"].get("feet", {}).get("status") == "fail"
        self.n, self.cache, self.small, self.fxs = len(self.files), {}, {}, {}
        self.white = s.startswith(("goose", "seagull", "octopus", "hornbill", "kingfisher"))  # white or pink bodies: fx() would take the creature itself for a flash
        self.green = s.startswith("octopus")  # keyed on green: its shadow on the ground came out a darker green the key left

    def bad_other(self, qc, f):
        return {f for g in BAD_GATES if g != "extra" and f in qc["gates"].get(g, {}).get("frames", []) and qc["gates"][g].get("status") == "fail"}

    WATERMARK = (1590, 800, 1710, 905)  # x0, y0, x1, y1 on the 1820 x 1024 wide canvas

    def extra(self, i):
        """True if a blob other than the body and the watermark is over 1.5% of the body (ASF's extra threshold)."""
        al = np.asarray(Image.open(self.files[i]).convert("RGBA"))[..., 3] > 128
        if al.shape == (1024, 1820):
            x0, y0, x1, y1 = self.WATERMARK
            al = al.copy(); al[y0:y1, x0:x1] = False
        lab, n = ndimage.label(al)
        if n < 2:
            return False
        sizes = np.sort(ndimage.sum(al, lab, range(1, n + 1)))
        return sizes[-2] > 0.015 * sizes[-1]

    def __getitem__(self, i):
        """Frame i with only the creature (largest blob, and what touches it) kept: specks and watermarks fall away."""
        if i not in self.cache:
            a = np.asarray(Image.open(self.files[i]).convert("RGBA")).copy()
            if self.green:
                c = a[..., :3].astype(int)
                a[(c[..., 1] > c[..., 0] + 30) & (c[..., 1] > c[..., 2] + 30), 3] = 0
            lab, n = ndimage.label(a[..., 3] > 40)
            if n:
                big = 1 + int(np.argmax(ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))))
                a[~ndimage.binary_dilation(lab == big, iterations=8), 3] = 0
            self.cache[i] = a
        return self.cache[i]

    def fx(self, i):
        """Size of the largest near-white or pink-magenta blob (a flash or a swoosh the generator drew), as a share of
        the body, beyond what frame 0 (the master pose) has: such frames are not used."""
        if i not in self.fxs:
            a = self[i].astype(int)
            r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3] > 128
            flash = al & (((r > 240) & (g > 240) & (b > 240)) | ((r > 200) & (b > 190) & (g < 150)))  # not the pink inside a mouth
            lab, n = ndimage.label(flash)  # one solid blob: highlights on horns or teeth are many small ones
            self.fxs[i] = (ndimage.sum(flash, lab, range(1, n + 1)).max() if n else 0) / max(1, al.sum())
        return self.fxs[i] - self.fx(0) if i else 0.0

    def usable(self, i):
        return i not in self.bad and (self.white or self.fx(i) < 0.01)

    def zoom(self, i):
        """1, or for a zoomed frame the factor that gives it frame 0's opaque area back."""
        if i not in self.zoomed:
            return 1.0
        return float(np.sqrt((self[0][..., 3] > 128).sum() / max(1, (self[i][..., 3] > 128).sum())))

    def thumb(self, i):
        if i not in self.small:
            self.small[i] = np.asarray(Image.fromarray(self[i]).resize((160, 90), Image.BILINEAR)).astype(float)
        return self.small[i]

    def diff(self, i, j):
        return np.abs(self.thumb(i) - self.thumb(j)).mean()


def loop_cut(take, least, most):
    """Frames of the cycle whose ends match in pose and motion (3 frames each side), with no flagged frame in it."""
    best = None
    for a in range(3, take.n - least - 3):
        for b in range(a + least, min(take.n - 3, a + most + 1)):
            if take.bad & set(range(a, b)):
                continue
            d = sum(take.diff(a + k, b + k) for k in range(-3, 4))
            if best is None or d < best[0]:
                best = (d, a, b)
    return list(range(best[1], best[2]))


def shot_cut(take, count, fall):
    """count frames spread over the move: from just before the pose leaves frame 0 to its return (or, for a defeat,
    until it settles), skipping flagged frames."""
    d0 = [take.diff(0, i) for i in range(take.n)]
    moving = [i for i, d in enumerate(d0) if d > 0.25 * max(d0)]
    start = max(0, moving[0] - 2)
    if fall:  # settled: from here on the pose hardly changes
        last = take.n - 1
        end = next((i for i in range(start + 1, take.n) if all(take.diff(i, j) < 0.6 for j in range(i, last + 1, 4))), last)
    else:
        end = min(take.n - 1, moving[-1] + 2)
    ok = [i for i in range(start, end + 1) if take.usable(i)]
    return sorted({ok[round(k * (len(ok) - 1) / (count - 1))] for k in range(count)})


def recoil_cut(take, count, last):
    """count frames of a defeat's first jolt, up to frame last, and back: a hurt move for a creature without a clip of one"""
    out = [round(np.interp(k, (0, count - 1), (shot_cut(take, 9, True)[0], last))) for k in range(count)]
    return out + out[-2::-1]


def hop_poses(take):
    """crouch (lowest before the peak), leap (highest), land (lowest after it), by the bbox top."""
    ok = [i for i in range(take.n) if i not in take.bad]
    tops = {i: bbox(take[i])[1] for i in ok}
    peak = min(ok, key=tops.get)
    crouch = max((i for i in ok if i < peak), key=tops.get)
    land = max((i for i in ok if i > peak), key=tops.get)
    return crouch, peak, land


def torso_x(a):
    """Mean x of the creature's upper-middle band (back and shoulders): legs, head and tail swing, the torso does not."""
    m = a[..., 3] > 128
    ys, _ = np.nonzero(m)
    top, bot = ys.min(), ys.max()
    return np.nonzero(m[top + int((bot - top) * 0.25):top + int((bot - top) * 0.6)])[1].mean()


def steady(a, ref):
    """a shifted sideways so its torso sits where ref's does."""
    dx = int(round(torso_x(ref) - torso_x(a)))
    out = np.zeros_like(a)
    if dx >= 0:
        out[:, dx:] = a[:, :a.shape[1] - dx]
    else:
        out[:, :dx] = a[:, -dx:]
    return out


def old_width(name):
    if name in WANT:  # the old atlas's meta block is only a template (frames and animations are replaced)
        return WANT[name], json.loads((MON / "old" / "snake-phaser.json").read_text(encoding="utf-8"))
    meta = json.loads((MON / "old" / f"{name}-phaser.json").read_text(encoding="utf-8"))
    f = meta["frames"]["idle_0"]["frame"]
    a = np.asarray(Image.open(MON / "old" / f"{name}.png").convert("RGBA").crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"])))
    x0, _, x1, _ = bbox(a)
    return x1 - x0, meta


def cells_for(name, imgs, s, ref, zooms=None, pin=False):
    """Frames into cells at scale s, placed by ref (the action's frame 0, the master pose): its centre on the cell's
    centre, its ground on FEET (flyers: its middle on MID). pin: each frame's own bottom on FEET instead."""
    r = bbox(ref)
    cx, ground = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2 if name in MID else r[3]
    out = []
    for a, z in zip(imgs, zooms or [1.0] * len(imgs)):
        x0, y0, x1, y1 = bbox(a)
        p = Image.fromarray(a).crop((x0, y0, x1, y1))
        k = min(s * z, (CELL - 2) / p.width, (CH - 2) / p.height)  # shortcut: a pose too big for the cell shrinks alone
        box = (cx - CELL / 2 / k, ground - (CH * MID[name] if name in MID else FEET) / k)
        box += (box[0] + CELL / k, box[1] + CH / k)
        # the cell cut straight out of the frame, to a fraction of a pixel: rounded to whole ones, a calm pose shivers
        if not pin and k == s * z and x0 >= box[0] and y0 >= box[1] and x1 <= box[2] and y1 <= box[3] and min(box[:2]) >= 0 and box[2] <= a.shape[1] and box[3] <= a.shape[0]:
            out.append(Image.fromarray(a).resize((CELL, CH), Image.LANCZOS, box=box)); continue
        p = p.resize((max(1, round(p.width * k)), max(1, round(p.height * k))), Image.LANCZOS)
        x = round(CELL / 2 + (x0 - cx) * k)
        y = round(CH * MID[name] - (ground - y0) * k) if name in MID else (FEET if pin else round(FEET - (ground - y1) * k)) - p.height
        x, y = min(max(x, 0), CELL - p.width), min(max(y, 0), CH - p.height)
        c = Image.new("RGBA", (CELL, CH)); c.alpha_composite(p, (x, y)); out.append(c)
    return out


def build(name):
    global CELL, CH, FEET
    CELL, CH, FEET = SIZE.get(name, (192, 192, 180))
    want, meta = old_width(name)
    acts = SRC[name]
    first = next(iter(acts))
    takes = {a: Take(src) for a, (src, _, _) in acts.items()}
    f0 = bbox(takes[first][0])
    s = want / (f0[2] - f0[0])
    cells, anims = {}, {}
    master = cells_for(name, [takes[first][0]], s, takes[first][0])[0]
    cells["idle_0"] = master  # the pose the sprite starts on (and the boss's HUD portrait)
    for pose in ("crouch_0", "leap_0", "land_0"):
        cells[pose] = master
    if name in HOP:
        hop = Take(HOP[name])
        for pose, i in zip(("crouch_0", "leap_0", "land_0"), hop_poses(hop)):
            cells[pose] = cells_for(name, [hop[i]], s, hop[0])[0]
    for action, (src, cut, ms) in acts.items():
        t = takes[action]
        if (name, action) in RANGE:
            idx = RANGE[name, action]
            if isinstance(idx, tuple):
                ok = [i for i in range(idx[0], idx[1] + 1) if t.usable(i)]
                idx = sorted({ok[round(k * (len(ok) - 1) / (cut[1] - 1))] for k in range(cut[1])})
        else:
            idx = loop_cut(t, *cut[1:]) if cut[0] == "loop" else recoil_cut(t, *cut[1:]) if cut[0] == "recoil" else shot_cut(t, cut[1], cut[0] == "fall")
        print(f"  {name} {action}: {src} frames {idx[0]}..{idx[-1]} ({len(idx)})")
        imgs = [t[i] for i in idx]
        if (name, action) in STEADY:
            imgs = [steady(a, t[0]) for a in imgs]
        for k, c in enumerate(cells_for(name, imgs, s, t[0], None if (name, action) in NOZOOM else [t.zoom(i) for i in idx], t.drift)):
            cells[f"{action}_{k}"] = c
        anims[action] = {"frames": [[f"{action}_{k}", round(ms)] for k in range(len(idx))], "loop": cut[0] == "loop"}
        if action == "attack":  # the horns furthest forward (game.html LEVELS[1].boss.strike names it)
            anims["attack"]["strike"] = f"attack_{int(np.argmax([bbox(t[i])[2] for i in idx]))}"
    if "idle" not in anims:  # the snake's and bee's idle is their walk or flight
        anims["idle"] = anims[first]

    if name in OWN_IDLE:  # idle_0 stays in the main atlas too
        own_acts = OWN_IDLE[name]
        own = {n: cells.pop(n) for n in [n for n in cells if n.rsplit("_", 1)[0] in own_acts and n != "idle_0"]}
        write(name + "-idle", {"idle_0": cells["idle_0"], **own}, {a: anims.pop(a) for a in own_acts}, json.loads(json.dumps(meta)))
    write(name, cells, anims, meta)
    if name == "goose":
        air()


def stand(name, a, cut=212, low=24):
    """The spider on the floor (feet line 304): KZMart drew it from above, only its front foot was down and the other
    seven hung 20-60 px over the line. The body comes down `low` px, and each leg under row `cut` is made longer or
    shorter until its foot is on the ground: a hand's breadth from the front feet (314) to the far ones (298). A foot
    lifted in a step stays lifted; the key, and the jaws' feelers, only come down with the body"""
    act, k = name.rsplit("_", 1)
    w = float(np.interp(int(k), [6, 10], [1, 0])) if act == "faint" else 1  # on its back it lies on the line already
    low = round(6 + (low - 6) * w)
    H, W = a.shape[:2]
    out = np.zeros_like(a, np.float32)
    top = a.astype(np.float32); top[..., :3] *= top[..., 3:] / 255  # premultiplied: no dark fringe where rows are blended
    legs = top.copy(); top[cut:] = 0
    out[low:] = top[:H - low]
    solid = a[..., 3] > 60; solid[:cut] = False
    lab, n = ndimage.label(solid)
    lab = np.where(np.arange(H)[:, None] >= cut, ndimage.grey_dilation(lab, size=(5, 5)), 0)  # their soft edges too
    r, b = a[..., 0].astype(int), a[..., 2].astype(int)
    bronze = (r > b + 30) & (r < 215) & solid
    ys = np.arange(H, dtype=np.float32)
    for i in range(1, n + 1):
        m = lab == i
        cols = np.flatnonzero((m & solid).any(0))
        if not len(cols):
            continue
        x0, x1 = cols[0], cols[-1] + 1
        foot = np.array([np.flatnonzero(m[:, x] & solid[:, x]).max() + 1 if (m[:, x] & solid[:, x]).any() else cut for x in range(x0, x1)])
        key = (bronze & m)[:, x0:x1].any(0)
        if x1 - x0 < 62:  # one leg, or the key on its cord
            tips = [(int(foot.argmax()), int(foot.max()), key.sum() > 6 or (foot.max() < 237 and x0 > 274 and x1 < 353))]
        else:  # legs that touch each other, the key or the belly: every low point of the outline is a foot
            tips = [(x, int(foot[x]), key[max(0, x - 4):x + 5].any()) for x in range(len(foot))
                    if foot[x] == foot[max(0, x - 14):x + 15].max() and foot[x] > cut + 12 and (x == 0 or foot[x - 1] != foot[x])]
        if not tips:
            tips = [(0, int(foot.max()), True)]
        at = lambda y: float(np.interp(y, [cut, 240, 256, 266, 289, 304], [cut + low, 298, 300, 306, 309, 314]))  # noqa: E731
        grow = [0 if still else ((at(y) - cut - low) / max(y - cut, 1) - 1) * w for _, y, still in tips]
        px, gy = [], []  # a leg is stretched as a whole: the change from one to the next lies in the gap between them
        for j, (x, _, _) in enumerate(tips):
            before = (x - tips[j - 1][0]) * 0.4 if j else 99
            after = (tips[j + 1][0] - x) * 0.4 if j + 1 < len(tips) else 99
            px += [x - min(16, before), x + min(16, after)]; gy += [grow[j]] * 2
        g = np.interp(np.arange(W) - x0, px, gy)
        g[x0:x1] = np.minimum(g[x0:x1], (H - 5 - cut - low) / np.maximum(foot - cut, 1) - 1)  # none goes below the cell
        for x in range(max(0, x0 - 3), min(W, x1 + 3)):
            src = cut + (ys - cut - low) / (1 + g[x])
            col = np.where(m[:, x, None], legs[:, x], 0)
            y0 = np.clip(np.floor(src).astype(int), 0, H - 1); f = (src - y0)[:, None]
            leg = col[y0] * (1 - f) + col[np.minimum(y0 + 1, H - 1)] * f
            leg[ys < cut + low] = 0
            out[:, x] = leg + out[:, x] * (1 - leg[:, 3:] / 255)
    out[..., :3] /= np.maximum(out[..., 3:], 1) / 255
    return out.clip(0, 255).astype(np.uint8)


def write(fname, cells, anims, meta):
    if fname.startswith(("seahorse", "mudskipper", "kingfisher", "horseshoe", "croc", "bat", "cricket", "scorpion", "spider")):  # level 5's and 6's: a fast tail or wing keeps the backdrop's pink at its edge
        cells = {n: Image.fromarray(dark_rim(np.asarray(c).astype(np.float32)).clip(0, 255).astype(np.uint8)) for n, c in cells.items()}
    if fname.startswith("spider"):
        cells = {n: Image.fromarray(stand(n, np.asarray(c))) for n, c in cells.items()}
    cols = 4096 // CELL if CELL > 192 else COLS  # the boss: as many columns as 4096 px holds
    rows = -(-len(cells) // cols)
    assert CH * rows <= 4096, f"{fname}: {len(cells)} cells do not fit a 4096 px atlas"
    out = Image.new("RGBA", (CELL * cols, CH * rows))
    frames = {}
    for i, (n, c) in enumerate(cells.items()):
        x, y = i % cols * CELL, i // cols * CH
        out.alpha_composite(c, (x, y))
        frames[n] = {"frame": {"x": x, "y": y, "w": CELL, "h": CH}, "rotated": False, "trimmed": False,
                     "spriteSourceSize": {"x": 0, "y": 0, "w": CELL, "h": CH}, "sourceSize": {"w": CELL, "h": CH}}
    meta["frames"] = frames
    meta["meta"]["size"] = {"w": out.width, "h": out.height}
    meta["meta"]["animations"] = anims
    meta["meta"]["image"] = f"{fname}.png"
    out.save(FIN / f"{fname}.png", optimize=True)
    (FIN / f"{fname}-phaser.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"wrote {fname}.png {out.size}, strike {anims.get('attack', {}).get('strike')}: " + ", ".join(f"{a} {len(v['frames'])}" for a, v in anims.items()))


def ball(name="pangolin", out="kr-ball", scale=0.7):
    """The curled pangolin (platformer.js krBall, krBallPeek): the end of its guard clip, and the frame before the tail
    closes over its face. Both at one scale, 3 art px a world px; prints the ball's width as a share of the atlas cell.
    The horseshoe crab on the ground under its shell the same way (kmShell, kmShellPeek)"""
    CELL = SIZE.get(name, (192,))[0]
    t = Take(f"{name}-w/guard")
    shut, peek = t[t.n - 6], t[BALL_PEEK[name]]
    f0 = bbox(t[0])
    s = WANT[name] / (f0[2] - f0[0])  # take px to cell px
    k = s * scale * 3  # platformer.js draws the cell at this scale
    w = 0
    for a, out in ((shut, out), (peek, out + "-peek")):
        if name == "horseshoe":  # its shadow on the backdrop, under the legs
            a = a.copy(); v = a.astype(int); a[ndimage.binary_dilation(np.minimum(v[..., 0], v[..., 2]) - v[..., 1] > 14), 3] = 0
            lab, _ = ndimage.label(a[..., 3] > 60); a[lab != np.bincount(lab.ravel())[1:].argmax() + 1, 3] = 0
        x0, y0, x1, y1 = bbox(a)
        im = Image.fromarray(a).crop((x0, y0, x1, y1))
        w = w or im.width * s / CELL
        im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).save(FIN / f"{out}.png", optimize=True)
        print(f"wrote {out}.png {round(im.width * k)}x{round(im.height * k)}")
    print(f"ball: {w:.3f}")


def air():
    """The goose in the air (platformer.js BOSS_ACT.dive): one beat of its wings (fly_0..) and the wings folded back (stoop_0),
    from two KZMart clips (mon/goose-air/), set in rows under the cells of final/goose.png. They are larger than a cell: each
    is a trimmed frame that reaches past its 440x320 source, the feet line and the scale as in the others"""
    from build_pop3 import key
    K, X, BELLY = 0.82, 600, 500  # cell px a clip px: the head as large as on the ground; the trunk's middle and the belly in the clip
    clip = lambda name, t: np.asarray(Image.open(io.BytesIO(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", str(MON / "goose-air" / name),
        "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout)).convert("RGB")).astype(np.float32)
    shots = {f"fly_{k}": ("fly.mp4", 4 + (1 + 2 * k) / 24) for k in range(9)} | {"stoop_0": ("dive.mp4", 0.5 + 9 / 24)}
    W, H, FEET = SIZE["goose"]
    meta = json.loads((FIN / "goose-phaser.json").read_text(encoding="utf-8"))
    meta["frames"] = {n: f for n, f in meta["frames"].items() if n not in shots}
    top = max(f["frame"]["y"] + f["frame"]["h"] for f in meta["frames"].values())
    old = Image.open(FIN / "goose.png").convert("RGBA")
    out = Image.new("RGBA", (old.width, 4096)); out.paste(old.crop((0, 0, old.width, top)), (0, 0))
    x, y, row = 0, top, 0
    for n, (name, t) in shots.items():
        a = dark_rim(key(clip(name, t)))
        a[..., [0, 2]] -= np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, None)[..., None]  # the backdrop's pink between its feathers: it has none of its own
        a = a.clip(0, 255).astype(np.uint8)
        lab, _ = ndimage.label(a[..., 3] > 40)
        a[~ndimage.binary_dilation(lab == np.bincount(lab.ravel())[1:].argmax() + 1, iterations=3), 3] = 0
        x0, y0, x1, y1 = bbox(a)
        p = Image.fromarray(a).crop((x0, y0, x1, y1)).resize((round((x1 - x0) * K), round((y1 - y0) * K)), Image.LANCZOS)
        if x + p.width > out.width:
            x, y, row = 0, y + row + 2, 0
        out.paste(p, (x, y)); row = max(row, p.height)
        meta["frames"][n] = {"frame": {"x": x, "y": y, "w": p.width, "h": p.height}, "rotated": False, "trimmed": True,
                             "spriteSourceSize": {"x": round(W / 2 + (x0 - X) * K), "y": round(FEET - 20 + (y0 - BELLY) * K), "w": p.width, "h": p.height},
                             "sourceSize": {"w": W, "h": H}}
        x += p.width + 2
    out = out.crop((0, 0, out.width, y + row))
    meta["meta"]["size"] = {"w": out.width, "h": out.height}
    out.save(FIN / "goose.png", optimize=True)
    (FIN / "goose-phaser.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"wrote goose.png {out.size} with {', '.join(shots)}")


BALL_PEEK = {"pangolin": 36, "horseshoe": 24}  # 1.5 s: the ball is round, the tail not yet over the snout


if __name__ == "__main__":
    import sys
    for name in sys.argv[1:] or [*SRC, "ball", "shell"]:  # python build_monsters_asf.py buffalo: just that one; ball: the curled pangolin, shell: the horseshoe crab's, air: the goose's flight alone
        air() if name == "air" else ball() if name == "ball" else ball("horseshoe", "km-shell", 0.41) if name == "shell" else build(name)
