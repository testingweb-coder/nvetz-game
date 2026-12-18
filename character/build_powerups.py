"""Hit-blocks and power-ups (phase B) from powerup-gen/ (gen.sh blocks items): final/pu-*.png.

pu-block, pu-block-used, pu-crate: square blocks, 48 world px; pu-ketupat, pu-fire, pu-wau: pickups; pu-fireball: the
fire paw's shot, its tail to the left (the game flips it). pu-shell, pu-shell-peek: a stomped turtle (phase C), its
opening on the right like the turtle's head. pu-well, pu-jar, pu-rock, pu-stump: the secret entrances of levels 1-4
(phase D); pu-oneup: the hidden 1UP charm; pu-room1..4.jpg: the bonus rooms, the view's height. pu-durian: level 2's
falling durian (phase E). The soft glows round the ketupat and the fire paw key out
against the magenta: build_kampung.glow puts a clean one back.
Usage: python build_powerups.py
"""
from pathlib import Path

import build_kampung as bk
from build_select import key_magenta_trim

GEN = Path(__file__).parent / "powerup-gen"
R = bk.RES


def run():
    blocks = [img for _, img in sorted(bk.pieces(key_magenta_trim(GEN / "blocks.png"), 3), key=lambda p: p[0][0])]
    for img, name in zip(blocks, ("pu-block", "pu-block-used", "pu-crate")):
        bk.save(img.resize((48 * R, 48 * R), bk.Image.LANCZOS), f"{name}.png")
    items = [img for _, img in sorted(bk.pieces(key_magenta_trim(GEN / "items.png"), 4), key=lambda p: p[0][0])]
    ketupat, fire, wau, ball = items
    bk.save(bk.glow(bk.fit(ketupat, 40 * R, 40 * R), 8 * R, colour=(255, 170, 200), radius=6 * R), "pu-ketupat.png")
    bk.save(bk.glow(bk.fit(fire, 40 * R, 40 * R), 8 * R, colour=(255, 190, 90), radius=6 * R), "pu-fire.png")
    bk.save(bk.fit(wau, 56 * R, 56 * R), "pu-wau.png")
    bk.save(bk.fit(ball, 40 * R, 40 * R), "pu-fireball.png")
    shells = [img for _, img in sorted(bk.pieces(key_magenta_trim(GEN / "shell.png"), 2), key=lambda p: p[0][0])]
    for img, name in zip(shells, ("pu-shell", "pu-shell-peek")):
        bk.save(bk.fit(img, 100 * R, 100 * R), f"{name}.png")
    # by columns: the rock's and the stump's ferns nearly touch, too close for pieces()
    sheet = key_magenta_trim(GEN / "secrets.png")
    *props, charm = [bk.Image.fromarray(bk.trim(sheet[:, a:b]), "RGBA") for a, b in ((0, 420), (420, 805), (805, 1285), (1285, 1780), (1780, 2048))]
    for img, name, h in zip(props, ("pu-well", "pu-jar", "pu-rock", "pu-stump"), (118, 100, 104, 118)):
        bk.save(img.resize((round(img.width * h * R / img.height), h * R), bk.Image.LANCZOS), f"{name}.png")
    bk.save(bk.glow(bk.fit(charm, 40 * R, 40 * R), 8 * R, colour=(150, 255, 170), radius=6 * R), "pu-oneup.png")
    bk.save(bk.fit(bk.Image.fromarray(bk.trim(key_magenta_trim(GEN / "durian.png")), "RGBA"), 46 * R, 46 * R), "pu-durian.png")
    for i in range(1, 5):
        room = bk.Image.open(GEN / f"room{i}.png").convert("RGB")
        bk.save(room.resize((round(room.width * 440 * R / room.height), 440 * R), bk.Image.LANCZOS), f"pu-room{i}.jpg")


if __name__ == "__main__":
    run()
