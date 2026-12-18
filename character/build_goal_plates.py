"""Cut the "DEFEAT THE <BOSS>!" plates (goal-gen/*.png, Nexabot NexaVids on magenta) into final/goal-1..3.png:
levels 1-3's boss fight openers (game.html showGoal). Run from character/: python build_goal_plates.py"""
from pathlib import Path

import build_kampung as bk
from build_select import key_magenta_trim

GEN = Path(__file__).parent / "goal-gen"
R = bk.RES


def run():
    for n, name in ((1, "buffalo"), (2, "goose"), (3, "octopus")):
        plate = bk.Image.fromarray(bk.trim(key_magenta_trim(GEN / f"{name}.png")), "RGBA")
        bk.save(bk.fit(plate, 470 * R, 200 * R), f"goal-{n}.png")  # shown up to 470 screen px wide


if __name__ == "__main__":
    run()
