"""The buffalo's clip came back as BUFEALO DEFEATEO!: its own F over the E, its own first D over the last O, on every
frame (the board stands still). goal-gen/down/smile/1-raw.mp4 -> 1.mp4.   python goal-gen/down/fix_letters.py, from character/"""
import io, subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

D = Path(__file__).parent / "smile"  # the first try; the plate now starts from it (from-1.png)
AT = 4.0  # s: a frame with no sparkle on the letters
# from -> to: how far the letter moves, its turn (degrees clockwise, about its middle), the patch's outline on the clip
FIX = [((43.2, -2.1), 0, (373, 357), [(397.5, 314), (440, 314), (440, 341), (435, 355), (433.4, 368), (433.2, 395), (391, 397), (393, 360)]),
       ((346.6, 5.6), 3, (652.2, 351), [(971.5, 313), (1010, 312), (1027, 326), (1028.5, 350), (1026, 385), (1005, 404), (970, 403), (965.5, 385), (965.5, 360), (968, 342), (971, 330)])]


def patch(frame):
    out = Image.new("RGBA", frame.size)
    for (dx, dy), turn, mid, outline in FIX:
        moved = frame.rotate(-turn, Image.BICUBIC, center=mid) if turn else frame
        moved = moved.transform(frame.size, Image.AFFINE, (1, 0, -dx, 0, 1, -dy), Image.BICUBIC)
        m = Image.new("L", (frame.width * 4, frame.height * 4))
        ImageDraw.Draw(m).polygon([(x * 4, y * 4) for x, y in outline], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(5)).resize(frame.size, Image.LANCZOS)
        moved.putalpha(m)
        out.alpha_composite(moved)
    return out


if __name__ == "__main__":
    raw, png = D / "1-raw.mp4", D / "1-fix.png"
    if not raw.exists(): (D / "1.mp4").rename(raw)
    shot = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(AT), "-i", str(raw), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout
    patch(Image.open(io.BytesIO(shot)).convert("RGB")).save(png)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-i", str(png), "-filter_complex", "overlay=format=rgb", "-an", "-crf", "10", str(D / "1.mp4")], check=True)
