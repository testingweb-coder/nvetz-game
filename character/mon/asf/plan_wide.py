"""sprite_set.py plan with every action on ASF's 16:9 "wide" canvas (argv passed through).

Nexabot films 16:9 only: on ASF's square or 3:4 canvas, asf/film.sh pads the input to 16:9 and crops the clip back,
which cuts a tail or a recoil that leaves the square. On a 16:9 canvas nothing is padded or cropped.
"""
import dataclasses, sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "tools/agent-sprite-forge/skills/video2dsprite/scripts"))
import sprite_set as m
m.ACTION_PRESETS = {k: dataclasses.replace(v, canvas="wide") for k, v in m.ACTION_PRESETS.items()}
sys.argv = ["sprite_set.py", "plan", *sys.argv[1:]]
sys.exit(m.main())
