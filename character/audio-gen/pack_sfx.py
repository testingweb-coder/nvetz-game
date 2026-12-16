"""Pack audio-gen/raw/<name>.wav into final/sfx.js (window.SFX_DATA = {name: "data:audio/mpeg;base64,..."}).
Each clip: start trimmed to where the sound begins (no lag), end trimmed where it has died away, then a fade-out so it
never stops while still loud, peak-normalised, 22.05 kHz mono mp3 (plays on every browser, Safari included).
Variant files (raw/<name>-1.wav ...) are skipped. Needs ffmpeg on PATH and numpy. Run after gen_sfx.py:  python pack_sfx.py
"""
import base64
import json
import re
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "final" / "sfx.js"
SR = 22050
PEAK_DB = -1.5
CRIES = {"snake", "bee", "frog", "duckling", "rooster", "turkey", "seagull", "turtle", "crab", "monkey", "mudskipper", "bat", "hornet", "squirrel", "rat", "straycat"}
CRY_MAX = 1.5  # seconds: a small monster's cry plays on every knock-out, so it stays short
AMB_PEAK_DB, LOOP_XF = -3.0, 1.5  # ambience loops: peak, and the seconds crossfaded from the end into the start
START_DB, END_DB = -30, -35  # vs the clip's own peak: where the sound starts / has died away
LONG_FADE = {"moo", "rawr", "roar", "growl", "snap", "hiss", "screech", "honk"}  # boss calls get a longer tail


def samples(path):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32)


def bounds(x):
    """(start, end) in seconds: first/last 10 ms window whose level is above START_DB/END_DB of the peak."""
    win = SR // 100
    env = np.abs(x[: len(x) // win * win]).reshape(-1, win).max(axis=1)
    peak = env.max()
    loud = np.nonzero(env > peak * 10 ** (START_DB / 20))[0]
    alive = np.nonzero(env > peak * 10 ** (END_DB / 20))[0]
    start = max(0, loud[0] - 0.5) * win / SR  # keep 5 ms before the onset
    end = (alive[-1] + 1) * win / SR
    return start, end


def pack_loop(wav, out):
    """Ambience and music loops (amb*, mus*): no trim and no fade; the last LOOP_XF seconds are crossfaded into the start, so playing it
    on repeat has no seam."""
    x = samples(wav).astype(np.float64)
    n = int(LOOP_XF * SR)
    ramp = np.linspace(0, 1, n)
    y = x[:-n].copy()
    y[:n] = x[:n] * ramp + x[-n:] * (1 - ramp)
    y *= 10 ** (AMB_PEAK_DB / 20) / np.abs(y).max()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-codec:a", "libmp3lame", "-q:a", "6", str(out)], input=y.astype(np.float32).tobytes(), check=True)
    return out


def pack(wav):
    out = HERE / "raw" / (wav.stem + ".mp3")
    if wav.stem.startswith(("amb", "mus")):
        return pack_loop(wav, out)
    x = samples(wav)
    start, end = bounds(x)
    if wav.stem in CRIES:
        end = min(end, start + CRY_MAX)
    dur = end - start
    gain = 10 ** (PEAK_DB / 20) / np.abs(x[int(start * SR):int(end * SR)]).max()  # plain peak gain: loudnorm pumps short clips
    fade = min(0.25 if wav.stem in LONG_FADE else 0.12, dur * 0.3)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-af",
                    f"atrim={start:.3f}:{end:.3f},asetpts=PTS-STARTPTS,volume={gain:.4f},"
                    f"afade=t=in:d=0.003,afade=t=out:st={dur - fade:.3f}:d={fade:.3f}",
                    "-ac", "1", "-ar", str(SR), "-codec:a", "libmp3lame", "-q:a", "5", str(out)], check=True)
    return out


def main():
    data = {}
    for wav in sorted((HERE / "raw").glob("*.wav")):
        if re.search(r"-\d+$", wav.stem):
            continue
        mp3 = pack(wav)
        data[wav.stem] = "data:audio/mpeg;base64," + base64.b64encode(mp3.read_bytes()).decode("ascii")
        print(f"{wav.stem:8} {mp3.stat().st_size / 1e3:6.1f} KB")
    OUT.write_text("// made by audio-gen/pack_sfx.py (AudioGen, Higgsfield and Ark Seed Audio clips)\nwindow.SFX_DATA = "
                   + json.dumps(data, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size / 1e3:.0f} KB)")


if __name__ == "__main__":
    main()
