"""Contact sheet of the monster atlases (final/snake, bee, squirrel): poses, then every action, feet line in red."""
import json
from pathlib import Path

from PIL import Image, ImageDraw

FIN = Path(__file__).resolve().parent.parent / "final"
rows = []
for n in ["snake", "bee", "squirrel"]:
    d = json.loads((FIN / f"{n}-phaser.json").read_text(encoding="utf-8")); at = Image.open(FIN / f"{n}.png").convert("RGBA")
    an = d["meta"]["animations"]; names = ["idle_0", "crouch_0", "leap_0", "land_0"]
    for a in an:
        if a == "idle" and n != "squirrel":
            continue
        fr = [f for f, _ in an[a]["frames"]]; names += fr[:: max(1, len(fr) // 6)][:6]
    rows.append((names, d, at))
W = max(len(r[0]) for r in rows)
s = Image.new("RGB", (W * 192, 3 * 192), (110, 170, 90)); dr = ImageDraw.Draw(s)
for r, (names, d, at) in enumerate(rows):
    for k, nm in enumerate(names):
        q = d["frames"][nm]["frame"]; c = at.crop((q["x"], q["y"], q["x"] + 192, q["y"] + 192))
        s.paste(c, (k * 192, r * 192), c); dr.text((k * 192 + 3, r * 192 + 3), nm, fill=(0, 0, 0))
        dr.line([(k * 192, r * 192 + 180), (k * 192 + 191, r * 192 + 180)], fill=(200, 0, 0))
s.save(Path(__file__).resolve().parent / "atlas-check.png")
print(s.size)
