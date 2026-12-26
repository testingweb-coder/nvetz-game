# the title's new word and its bottom tags on KZMart Omni 1.2, one job at a time; layout pictures and cutting: build_title_tags.py
# title2/clip-<name>.mp4.   bash title2/gen.sh [name ...]   from character/. Each brief stays under 1000 characters (the rest is cut off)
W="In the first second only the word on the dark teal ribbon becomes finished art, then nothing changes or moves: it reads exactly Fantasy, in bold rounded slanted letters, glossy white fading to pale ice blue at the bottom, with a crisp thin teal outline and a soft dark shadow on the ribbon, the same finish and sharpness as the rest of the picture. The word keeps its place and size. The ribbon behind it is smooth clean dark teal cloth with an unbroken golden rim all round, no smudges. Everything else stays exactly as in the photo: the big Nvetz letters, the wings, the paw jewel, the gold, the stars. Locked camera, no zoom, no sparkle animation, no other text."
word="Close-up of a finished fantasy game logo, a still picture. $W"
icon="Close-up of a finished fantasy game app icon, a still picture. $W"
tags="Eight separate user interface pieces for a fantasy game's title screen, polished glossy 2D game art. The photo is the rough layout: in the first second it becomes finished art, then nothing changes or moves. The background stays one flat solid pure magenta (#FF00FF): no shadow, no glow, no sparkles. Same places, same sizes, same shapes. Two pointed ribbons of smooth dark teal enamel in a bevelled carved golden rim, each with a tiny four-point gold star at its pointed ends: the short one carries a round golden jewel with a glowing turquoise cat paw at its left, the long one is empty and plain all along. Below them chunky cream keyboard keys with a golden lower edge and a dark outline: an arrow up, an arrow down, Enter, Esc, their dark teal signs exactly as in the photo. Last a white cartoon glove pointing up with one finger, dark outline, gold cuff. No other text, no pink."

for n in ${@:-word tags icon}; do
  eval "p=\$$n"; printf %s "$p" > title2/$n.txt; [ ${#p} -lt 1000 ] || echo "$n: ${#p} characters, too long"
  for t in 1 2 3; do
    [ -f title2/clip-$n.mp4 ] && break
    echo "== $n $(date +%T)"; bash mon/l4/kz.sh title2/$n.txt title2/clip-$n.mp4 sfv title2/$n.png 2>&1 | tail -2
  done
  [ -f title2/clip-$n.mp4 ] && ffmpeg -v error -y -ss 3 -i title2/clip-$n.mp4 -frames:v 1 title2/see-$n.png
done
date +%T
