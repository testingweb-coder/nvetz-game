"""Contact sheet of final/hero-teal.png's animations as the game places them (red line: FEET_Y) -> asf/atlas-check.png"""
import json
from PIL import Image, ImageDraw
d = json.load(open("final/hero-teal-phaser.json")); at = Image.open("final/hero-teal.png")
rows = []
for an, v in d["meta"]["animations"].items():
    row = Image.new("RGB", (14 * 164, 114), (110, 170, 90))
    for k, n in enumerate([f[0] for f in v["frames"]][:14]):
        f = d["frames"][n]; c = Image.new("RGBA", (656, 456)); r = f["frame"]; ss = f["spriteSourceSize"]
        c.alpha_composite(at.crop((r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"])), (ss["x"], ss["y"]))
        ImageDraw.Draw(c).line((0, 420, 656, 420), fill=(255, 0, 0, 255), width=3)
        t = c.resize((164, 114)); row.paste(t, (k * 164, 0), t)
    ImageDraw.Draw(row).text((3, 3), an, fill=(0, 0, 0)); rows.append(row)
s = Image.new("RGB", (14 * 164, 114 * len(rows)))
for i, r in enumerate(rows): s.paste(r, (0, 114 * i))
s.save("asf/atlas-check.png")
