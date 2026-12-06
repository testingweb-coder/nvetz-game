"""Pack audio-gen/raw/*.wav into final/sfx.js (window.SFX_DATA = {name: "data:audio/mpeg;base64,..."}).
Each clip: silence trimmed from both ends, short fade-out, loudness-matched, 22.05 kHz mono mp3 (plays on every browser,
Safari included). Needs ffmpeg on PATH. Run after gen_sfx.py:  python pack_sfx.py
"""
import base64
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "final" / "sfx.js"
TRIM = "silenceremove=start_periods=1:start_threshold=-40dB:stop_periods=1:stop_threshold=-40dB:stop_duration=0.2"


def pack(wav):
    out = HERE / "raw" / (wav.stem + ".mp3")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-af",
                    f"{TRIM},loudnorm=I=-18:TP=-2:LRA=7,afade=t=out:st=0:d=0.001,areverse,afade=t=in:d=0.04,areverse",
                    "-ac", "1", "-ar", "22050", "-codec:a", "libmp3lame", "-q:a", "5", str(out)], check=True)
    return out


def main():
    data = {}
    for wav in sorted((HERE / "raw").glob("*.wav")):
        mp3 = pack(wav)
        data[wav.stem] = "data:audio/mpeg;base64," + base64.b64encode(mp3.read_bytes()).decode("ascii")
        print(f"{wav.stem:8} {mp3.stat().st_size / 1e3:6.1f} KB")
    OUT.write_text("// made by audio-gen/pack_sfx.py (AudioGen clips, CC-BY-NC weights)\nwindow.SFX_DATA = "
                   + json.dumps(data, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size / 1e3:.0f} KB)")


if __name__ == "__main__":
    main()
