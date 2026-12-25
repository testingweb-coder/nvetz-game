"""Build the two pictures of the studio intro (game.html #intro): final/studio-logo.webp, "logo studio/Venus LOGO.png"
seen in 3D, with a flat black STUDIO under Venus in the logo's own letters, and final/studio-run.webp, every other frame
of Mochi's run as one moving picture. (Not side by side in a strip slid along: on a phone that strip was a layer 7700
pixels wide, and Mochi vanished while pieces of it were still being drawn.)

    python build_studio.py    prints the sizes: game.html's #studio and .run aspect-ratio
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
FIN = ROOT / "final"

logo = Image.open(ROOT.parent / "logo studio" / "Venus LOGO.png").convert("RGBA")
a = np.asarray(logo)[..., 3]
CAP = 474  # BIOTECH's letters: rows 0-474, STROKE thick; Venus's start under row 570
STROKE = 82


def letter(x0, x1, y0=0, y1=CAP):
    """The logo's letter inside this box, trimmed, as tall as BIOTECH's: its shape only (alpha)."""
    im = Image.fromarray(a[y0:y1, x0:x1])
    im = im.crop(im.getbbox())
    return im.resize((round(im.width * CAP / im.height), CAP), Image.LANCZOS)


i, o, t = letter(4200, 4400), letter(4540, 5090), letter(5230, 5630)  # out of BIOTECH
u, s = letter(5380, 6470, 570, 1581), letter(6530, 7490, 570, 1581)  # out of Venus, whose stroke is as thick at this size
d = o.copy()  # O with a straight left side, like the B's
draw = ImageDraw.Draw(d)
draw.rectangle((0, 0, d.width // 2, CAP), fill=0)
for box in ((0, 0, d.width // 2, STROKE), (0, CAP - STROKE, d.width // 2, CAP), (0, 0, STROKE, CAP)):
    draw.rectangle(box, fill=255)
word = [s, t, u, d, i, o]
WIDE = 3877  # as wide as BIOTECH
gap = (WIDE - sum(im.width for im in word)) / (len(word) - 1)
full = Image.new("RGBA", (logo.width, logo.height + 105 + CAP), (255, 255, 255, 0))
full.paste(logo, (0, 0))
x = (1606 + 7484 - WIDE) / 2 + 170  # between the ends of Venus, a little right: its V is narrow at the foot
for im in word:
    full.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (round(x), logo.height + 105), im)
    x += im.width + gap

# the 3D: darker copies stacked in depth behind the face, tilted back; drawn at twice the size, so its edges are smooth
W = 3840
full = full.resize((W, round(full.height * W / full.width)), Image.LANCZOS)
H, PAD = full.height, 160
FAR, TILT, DEPTH = W * 90 / 64, np.radians(14), W * 1.5 / 64


def seen(im, z):
    """The flat picture im as seen at depth z (toward the viewer), on a canvas PAD larger all round."""
    rows = []
    for px, py in ((0, 0), (W, 0), (W, H), (0, H)):
        y, near = (py - H / 2) * np.cos(TILT) - z * np.sin(TILT), (py - H / 2) * np.sin(TILT) + z * np.cos(TILT)
        k = FAR / (FAR - near)
        qx, qy = k * (px - W / 2) + W / 2 + PAD, k * y + H / 2 + PAD
        rows += [[qx, qy, 1, 0, 0, 0, -px * qx, -px * qy, px], [0, 0, 0, qx, qy, 1, -py * qx, -py * qy, py]]
    m = np.array(rows)
    return im.transform((W + 2 * PAD, H + 2 * PAD), Image.PERSPECTIVE, np.linalg.solve(m[:, :8], m[:, 8]), Image.BICUBIC)


side = np.asarray(full).copy()
side[..., :3] = side[..., :3] * 0.6
side[int(H * 0.76):] = 0  # STUDIO stays flat, and so does the small (R), or its depth fills it in
side[:, int(W * 0.966):] = 0
side = Image.fromarray(side)
solid = Image.new("RGBA", (W + 2 * PAD, H + 2 * PAD), (255, 255, 255, 0))
for z in np.linspace(-DEPTH / 2, DEPTH / 2, 48, endpoint=False):
    solid.alpha_composite(seen(side, z))
solid.alpha_composite(seen(full, DEPTH / 2))
solid = solid.crop(solid.getbbox())
wide = 64 * solid.width / W
solid = solid.resize((1920, round(solid.height * 1920 / solid.width)), Image.LANCZOS)
solid.save(FIN / "studio-logo.webp", quality=92, method=6)
print(f"studio-logo.webp: {solid.width}x{solid.height}, {wide:.1f}vw wide, {(FIN / 'studio-logo.webp').stat().st_size // 1024} KB")

data = json.loads((FIN / "hero-teal-phaser.json").read_text(encoding="utf-8"))
frames = data.get("frames") or data["textures"][0]["frames"]
if isinstance(frames, list):
    frames = {f["filename"]: f for f in frames}
sheet = Image.open(FIN / "hero-teal.png").convert("RGBA")
run = [frames[f"run_{i}"] for i in range(0, 22, 2)]
at = [(f["spriteSourceSize"]["x"], f["spriteSourceSize"]["y"], f["frame"]) for f in run]
x0, y0 = min(x for x, _, _ in at), min(y for _, y, _ in at)
w, h = max(x + f["w"] for x, _, f in at) - x0, max(y + f["h"] for _, y, f in at) - y0
cells = [Image.new("RGBA", (w, h)) for _ in run]
for cell, (x, y, f) in zip(cells, at):
    cell.paste(sheet.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"])), (x - x0, y - y0))
cells[0].save(FIN / "studio-run.webp", save_all=True, append_images=cells[1:], duration=27, loop=0, quality=86, method=6)
print(f"studio-run.webp: {len(run)} frames of {w}x{h}, {(FIN / 'studio-run.webp').stat().st_size // 1024} KB")
