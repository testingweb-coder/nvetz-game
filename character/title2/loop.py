"""Title background (final/menu-loop.mp4): kling3.mp4, Higgsfield Kling 3.0 Omni (Frames), pro, 10 s, 1912x1080,
first and last frame both pinned to bg.png (kling-prompt3.txt), so it loops on its own. The characters move a little
in it, as asked; Kling left the waterfalls still and gave only Mochi an aura, so two effects are drawn over each frame:
- waterfalls flow down: two copies of the frame shifted down by a growing offset, crossfaded so each resets unseen,
  only on the water (bright blue-white pixels in FALLS), faded in below each crest so the crest stays sharp;
- each character glows: a soft coloured halo outside its outline (GrabCut cut-out of frame 0, grown), pulsing, with
  sparkles drifting up through it.
Every effect repeats a whole number of times in T frames; the clip's last frame (a copy of the first) is dropped."""
import subprocess
import cv2
import numpy as np

W, H = 1912, 1080
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "kling3.mp4", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                     capture_output=True, check=True).stdout
S = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
T = len(S) - 1  # 240: 10 s
f0 = S[0].astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
sx = W / 1920  # the boxes below were measured on the 1920-wide still

# ---- waterfalls
FALLS = [(870, 840, 960, 970), (1090, 880, 1200, 1080), (1250, 910, 1360, 1080), (1240, 690, 1370, 830),
         (1395, 190, 1510, 310), (1290, 590, 1340, 690)]
FALLS = [(round(x0 * sx), y0, round(x1 * sx), y1) for x0, y0, x1, y1 in FALLS]
FLOW, A = 24, 20.0  # one reset a second, 20 px of travel per reset
water = np.zeros((H, W), np.uint8)
for x0, y0, x1, y1 in FALLS:
    sub = f0[y0:y1, x0:x1]
    water[y0:y1, x0:x1] = ((sub[..., 0] > 170) & (sub[..., 1] > 150) & (sub[..., 0] >= sub[..., 2] - 10)) * 255
water = cv2.GaussianBlur(cv2.dilate(water, np.ones((5, 5), np.uint8)).astype(np.float32) / 255, (0, 0), 3)
top = np.full(W, H, np.float32)
for x0, y0, x1, y1 in FALLS:
    on = water[y0:y1, x0:x1] > 0.5
    col = np.argmax(on, axis=0).astype(np.float32) + y0
    col[~on.any(axis=0)] = H
    top[x0:x1] = np.minimum(top[x0:x1], col)
top = cv2.GaussianBlur(top[None], (0, 0), 6)[0]
water = (water * np.clip((yy - top[None, :] - 4) / (3 * A), 0, 1))[..., None]


# ---- auras: (GrabCut rect x, y, w, h on the 1920 still, colour BGR, pulse phase)
def cut(rect, add=(), drop=()):  # add: ellipses (cx, cy, rx, ry); drop: boxes
    m = np.zeros((H, W), np.uint8)
    x, y, w, h = rect
    cv2.grabCut(S[0].copy(), m, (round(x * sx), y, round(w * sx), h), np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_RECT)
    fg = ((m == 1) | (m == 3)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
    fg = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    for cx, cy, rx, ry in add: cv2.ellipse(fg, (round(cx * sx), cy), (rx, ry), 0, 0, 360, 1, -1)
    for x0, y0, x1, y1 in drop: fg[y0:y1, round(x0 * sx):round(x1 * sx)] = 0
    return fg


CHARS = [(cut((320, 340, 480, 630), add=[(722, 585, 48, 52)]), (210, 220, 40), 0.0),       # Mochi: teal (+ her raised fist)
         (cut((0, 430, 340, 620), drop=[(0, 820, 240, 1080)]), (60, 200, 255), 1.6),       # capybara: gold
         (cut((150, 70, 380, 340)), (200, 120, 255), 3.1),                                  # bird: pink
         (cut((1430, 280, 490, 440), drop=[(1790, 0, 1920, 395)]), (40, 110, 255), 4.7)]   # bulldog: orange-red
rng = np.random.default_rng(7)
auras = []
for fg, col, ph in CHARS:
    inside = cv2.GaussianBlur(cv2.dilate(fg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))).astype(np.float32), (0, 0), 3)
    halo = cv2.GaussianBlur(cv2.dilate(fg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (71, 71))).astype(np.float32), (0, 0), 22)
    ring = np.clip(halo - inside, 0, 1)  # only outside the outline: the character itself is not tinted
    ys, xs = np.nonzero(cv2.dilate(fg, np.ones((31, 31), np.uint8)) - fg)  # sparkles start just outside the outline
    pick = rng.choice(len(xs), 45)
    sparks = [(xs[i], ys[i], rng.random(), rng.integers(1, 3)) for i in pick]  # x, y, phase, loops per T
    auras.append((ring[..., None], np.array(col, np.float32), ph, sparks))

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                        "-c:v", "libx264", "-crf", "20", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                        "../final/menu-loop.mp4"], stdin=subprocess.PIPE)
for t in range(T):
    fr = S[t].astype(np.float32)
    f = (t % FLOW) / FLOW
    a = cv2.remap(fr, xx, yy - A * f, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    b = cv2.remap(fr, xx, yy - A * ((f + 0.5) % 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    k = abs(2 * f - 1)  # copy a is invisible (k=1) when its offset resets
    fr = fr * (1 - water) + ((1 - k) * a + k * b) * water
    glow = np.zeros((H, W, 3), np.float32)
    for ring, col, ph, sparks in auras:
        glow += ring * col * 1.8 * (0.65 + 0.35 * np.sin(2 * np.pi * 2 * t / T + ph))  # 2 pulses per loop
        dots = np.zeros((H, W), np.float32)
        for x, y, p0, n in sparks:
            p = (p0 + n * t / T) % 1  # 0..1 over its rise
            py, px = int(y - 140 * p), int(x + 6 * np.sin(2 * np.pi * (p * 2 + p0)))
            if 0 <= py < H and 0 <= px < W:
                dots[py, px] = np.sin(np.pi * p)  # fades in and out
        dots = cv2.GaussianBlur(dots, (0, 0), 3.0) * 70
        glow += np.clip(dots, 0, 1)[..., None] * (col * 0.6 + 100)
    fr = 255 - (255 - fr) * (1 - np.clip(glow, 0, 255) / 255)  # screen blend: light only adds
    enc.stdin.write(np.clip(fr + 0.5, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close()
assert enc.wait() == 0, "ffmpeg failed"
print(T, "frames,", T / 24, "s")
