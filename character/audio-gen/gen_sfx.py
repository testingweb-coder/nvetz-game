"""Render game SFX with AudioGen (audiocraft). Run with audio-gen/.venv:

    .venv/Scripts/python gen_sfx.py            # all clips
    .venv/Scripts/python gen_sfx.py moo hit    # only these
    .venv/Scripts/python gen_sfx.py snap -v 3  # 3 variants: raw/snap-1.wav ... (copy the chosen one to raw/snap.wav)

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
    "snap":    ("a big crocodile hissing angrily then a loud jaw snap, fading out", 4.0),
    "hiss":    ("a big spider hissing, short", 2.0),
    "rawr":    ("a tiger roaring, one long growl-roar, fading out", 4.0),
    "roar":    ("a large angry bulldog barking and growling, deep, fading out", 4.0),
    "caw":     ("a crow cawing twice, dry", 2.0),
    "hit":     ("a cartoon punch impact, short thud", 1.0),
    "swipe":   ("a quick claw swipe whoosh", 1.0),
    "bite":    ("a small animal bite crunch, short", 1.0),
    "jump":    ("a cartoon boing jump sound, short", 1.0),
}


def main():
    args = sys.argv[1:]
    variants = 0
    if "-v" in args:
        i = args.index("-v")
        variants = int(args[i + 1])
        del args[i:i + 2]
    names = args or list(CLIPS)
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
        for v in range(1, variants + 1) if variants else [0]:
            torch.manual_seed(v)  # fixed seed: a variant renders the same again
            wav = model.generate([prompt])
            stem = f"{n}-{v}" if v else n
            audio_write(str(out / stem), wav[0].cpu(), model.sample_rate, strategy="loudness")
            print("saved", stem)


if __name__ == "__main__":
    main()
