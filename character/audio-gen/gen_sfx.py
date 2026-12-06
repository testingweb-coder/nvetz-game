"""Render game SFX with AudioGen (audiocraft). Run with audio-gen/.venv:

    .venv/Scripts/python gen_sfx.py            # all clips
    .venv/Scripts/python gen_sfx.py moo hit    # only these

Writes raw wav to raw/<name>.wav (16 kHz mono). Weights are CC-BY-NC 4.0 (non-commercial).
"""
import sys
from pathlib import Path

import torch
from audiocraft.data.audio import audio_write
from audiocraft.models import AudioGen

# name: (prompt, seconds)
CLIPS = {
    "moo":     ("a cow mooing loudly, single moo, dry", 2.5),
    "honk":    ("a goose honking twice, dry", 2.0),
    "screech": ("an angry otter screeching, short", 2.0),
    "growl":   ("a bear growling deeply, short", 2.5),
    "snap":    ("a crocodile jaws snapping shut with a hiss", 2.0),
    "hiss":    ("a big spider hissing, short", 2.0),
    "rawr":    ("a tiger roaring once, dry", 2.5),
    "caw":     ("a crow cawing twice, dry", 2.0),
    "hit":     ("a cartoon punch impact, short thud", 1.0),
    "swipe":   ("a quick claw swipe whoosh", 1.0),
    "bite":    ("a small animal bite crunch, short", 1.0),
    "jump":    ("a cartoon boing jump sound, short", 1.0),
}


def main():
    names = sys.argv[1:] or list(CLIPS)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    try:
        model = AudioGen.get_pretrained("facebook/audiogen-medium", device=dev)
    except torch.cuda.OutOfMemoryError:
        torch.cuda.empty_cache()
        dev = "cpu"
        model = AudioGen.get_pretrained("facebook/audiogen-medium", device=dev)
    print("device", dev)
    out = Path(__file__).parent / "raw"
    out.mkdir(exist_ok=True)
    for n in names:
        prompt, secs = CLIPS[n]
        model.set_generation_params(duration=secs)
        wav = model.generate([prompt])
        audio_write(str(out / n), wav[0].cpu(), model.sample_rate, strategy="loudness")
        print("saved", n)


if __name__ == "__main__":
    main()
