"""Level 6's title card: KZMart's clip (mon/l4/plate-card6b.mp4) -> frames/ and start.png for build_level_card.py 6. From character/:
python level6-card/make.py. The rope of shells left from the beach's sign goes: what hangs under the plank's right half, mirrored"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, ".")
from build_rooms import still
from build_select import ROOT, clip_frames

clip, out = ROOT / "mon/l4/plate-card6b.mp4", Path("level6-card/frames")
yy, xx = np.mgrid[:720, :1280]
m = np.clip((yy - 577 - 15 * ((xx - 640) / 380) ** 2) / 2, 0, 1) * ((xx >= 200) & (xx < 562))


def no_shells(f):
    f = f.astype(np.float32)
    mirror = f[:, np.clip(1279 - np.arange(1280), 0, 1279)]
    f = f * (1 - m[..., None]) + mirror * m[..., None]
    bg = np.median(f[:12].reshape(-1, 3), 0)  # the clip's pink is not the pure magenta key_magenta() takes away
    pink = lambda c: np.minimum(c[..., 0], c[..., 2]) - c[..., 1]  # noqa: E731
    p = np.clip(pink(f) / pink(bg), 0, 1); p[p > 0.9] = 1
    f = np.where((p == 1)[..., None], (255, 0, 255), f + p[..., None] * (np.float32([255, 0, 255]) - bg))
    return f.clip(0, 255).astype(np.uint8)


for old in out.glob("*.png"): old.unlink()
for i, f in enumerate(clip_frames(clip, 6)[48::2][:30]): Image.fromarray(no_shells(f)).save(out / f"f{i:03d}.png")
Image.fromarray(no_shells(still("card6", clip, 2))).save("level6-card/start.png")
