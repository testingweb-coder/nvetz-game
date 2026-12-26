# "<BOSS> DEFEATED!" plates, the pair of each level's DEFEAT THE <BOSS>! (KZMart Omni, i2v): the boss fainted on
# its board, eyes X, tongue out. build_goal_plates.py cuts the still, build_pop3.py the moving sheet.
#   bash goal-gen/down/gen.sh 1 [2 3 4]
# The first photo: a plate that already reads <BOSS> DEFEATED! (from-N.png, off the first, smiling, try) where there is one,
# so its letters stay; else the opener plate, with the boss as the second photo.
KO="comically fainted, the classic funny cartoon way: each eye is one big bold black letter X instead of an eyeball, the mouth hangs open and a long pink tongue lolls out of it, hanging down over the edge of the board; no smile, no blush on the cheeks"
Z="The redraw happens in the first second. After it only small motion: the hanging tongue swings a little, the head sways very slightly, the pennant sways softly; the eyes stay X the whole time. The design, its frame and every letter stay perfectly still, crisp and sharp, same position and size. Camera completely locked, no zoom, no pan. The background stays one flat solid pure magenta (#FF00FF) everywhere for the whole clip: no scenery, no shadow, no particles, no confetti, no fireworks, no bubbles, no smoke, no sparkles, no floating stars, no light rays, no falling leaves, no glow. No other text."
KEEP="2D game UI sign, bright cel-shaded cartoon game art with thick dark outlines. Keep the sign of the photo exactly as it is: the same board, frame, letters, pennant, colours, size and place; every letter stays as it is. Only the animal on top changes:"
NEW="2D game UI victory banner, bright cel-shaded cartoon game art with thick dark outlines. The FIRST photo is the banner shown before a boss fight: keep its board, frame, colours, size, place and its slanted chunky cream letters with dark outline. Redraw it as the banner for when that boss, the animal of the SECOND photo, has lost the match."
f1="$KEEP the dark grey buffalo is $KO. Its head has flopped down on the board between its limp front legs. $Z"
f2="$KEEP the white goose is $KO. Its long neck has gone limp and its head lies flopped on the board's top edge, the tongue hanging out of its open orange beak. $Z"
f4="$KEEP the orange-haired orangutan with its wide dark grey cheek pads is $KO. Its head has flopped to one side on the board's top edge, brows slack. Its two arms and two hands stay where they are at the board's ends, limp; no other arms, hands or feet. $Z"
p2="$NEW The white goose is $KO. Its long neck has gone limp and its head lies flopped on the middle of the board's top edge, the tongue hanging out of its open orange beak, its two white wings drooping at the ends. The text reads exactly: GOOSE DEFEATED! and nothing else, its words spelled G-O-O-S-E and D-E-F-E-A-T-E-D, every letter clear, large, evenly centred, filling the board. $Z"
p3="$NEW The purple octopus is $KO. Its round head lies flopped to one side on the middle of the board's top edge, its tentacles hanging limp over both ends. The text reads exactly: GIANT OCTOPUS DEFEATED! and nothing else, its words spelled G-I-A-N-T, O-C-T-O-P-U-S and D-E-F-E-A-T-E-D, every letter clear, on one line or two, large, evenly centred, filling the board. $Z"
p4="$NEW The orange-haired orangutan with its wide dark grey cheek pads is $KO. Its head lies flopped to one side on the middle of the board's top edge, its two long shaggy arms hanging limp over the board's ends. The text reads exactly: ORANGUTAN DEFEATED! and nothing else, its words spelled O-R-A-N-G-U-T-A-N and D-E-F-E-A-T-E-D, every letter clear, in two lines, large, evenly centred, filling the board. $Z"
b=(x buffalo goose octopus orangutan)
for n in "$@"; do
  [ -f goal-gen/down/$n.mp4 ] && continue
  if [ -f goal-gen/down/from-$n.png ]; then v=f$n; m=${ONE:-sfv}; set -- goal-gen/down/from-$n.png
  else v=p$n; m=i2v; s=pop3/start-goal-$n.png; [ -f $s ] || s=goal-gen/down/start-$n.png; set -- $s goal-gen/down/ref-${b[$n]}.png; fi
  echo "${!v}" > goal-gen/down/$n.txt; echo "== $n $*"
  bash mon/l4/kz.sh goal-gen/down/$n.txt goal-gen/down/$n.mp4 $m "$@"
done
