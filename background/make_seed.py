"""Seed canvas for generating the next scene to the right: the right OVERLAP px of a scene,
then flat grey for the model to fill. Usage: python make_seed.py <scene.png> <out.png>
"""
import sys

from PIL import Image

OVERLAP = 900  # px of the previous scene the model sees and must continue from

src = Image.open(sys.argv[1]).convert("RGB")
seed = Image.new("RGB", src.size, (128, 128, 128))
seed.paste(src.crop((src.width - OVERLAP, 0, src.width, src.height)), (0, 0))
seed.save(sys.argv[2])
print(f"{sys.argv[2]}: {src.size}, left {OVERLAP}px from {sys.argv[1]}")
