# Level 5 "Mangrove River" scenery on KZMart Omni 1.2, one job at a time, from layout.py's rough pictures; a job the server drops is
# refunded and tried again. mangrove-gen/<name>.mp4, cut by build_mangrove.py; the gate, room and puzzle picture go to their own
# folders (build_gates.py, build_rooms.py). Each brief under 1000 characters: the rest is cut off.
#   bash mangrove-gen/gen.sh [name ...]    from character/
S="bright cel-shaded 2D cartoon game art, clean dark outlines, vivid saturated colours, soft cel shading, rich painted detail"
B="In the first second it becomes finished art, then it is a still picture: nothing moves or appears. Camera locked."
M="Everything pure magenta (#FF00FF) in the photo stays one flat solid pure magenta to the end: no sky, no clouds, no sun, no mist, no glow, no particles there."
N="No people, no animals, no birds, no text, no pink."

mountains="Far background layer for a 2D platform game, $S. The photo is its rough layout, keep it exactly. $M $B Soft far-away colours: rolling blue-green jungle hills, two steep pale limestone hills with small trees on their tops, in front of them a long low dark green line of mangrove forest standing right on the water, and below it a wide calm turquoise river that fills the picture down to the bottom edge, with soft thin light ripples and a faint green reflection of the forest under the bank. The skyline is one clear crisp edge. $N"
fields="Middle background layer for a 2D platform game, $S. The photo is its rough layout, keep it exactly. $M $B A row of Malaysian mangrove trees, each whole, with round lush leafy crowns and brown trunks on tall arching stilt roots standing in the shallow river; between them a small old wooden fishing hut on stilts with an attap roof, a fishing net and a lantern, and a little blue sampan tied to it. The river is clear green-teal water with soft light ripples, dark reflections of the trees and a few round lily pads, and fills the picture down to the bottom edge. $N"
front="Foreground plant border for the bottom of a 2D platform game screen, $S. The photo is its rough layout, keep it exactly, all plants as low as in the photo. $M $B Along the bottom edge a low bank of wet grey-brown mud with many small upright mangrove pencil roots, bushy fans of bright green nipah palm fronds, small mangrove seedlings with shiny oval leaves, two smooth grey rocks with oyster shells, and a few empty spiral snail shells on the mud. $N"
terrain="One long side-view ground strip for a 2D platform game, $S. The photo is its rough layout, keep it exactly: the same size and place, the top perfectly flat and level, both ends neat. $M $B The top is an old boardwalk of thick sun-bleached honey and silver-brown wooden planks seen end-on, with iron nails and a few little tufts of moss in the gaps, lying on a long dark beam. Under it dark grey-brown river mud packed between thick tangled arching mangrove roots, with some oyster shells and small pebbles. No grass, no plants standing on top. $N"
floats="Two separate floating platforms for a 2D platform game, side view, far apart, $S. The photo is the rough layout, keep it exactly: the same places and sizes, both tops perfectly flat and level. $M $B Left: a small raft of thick honey-brown wooden planks tied with cream rope, lying on two big blue plastic barrels with ribs and a few barnacles. Right: a fat old floating mangrove log with rough dark brown bark, a pale cut end with rings on the right, and a thin flat carpet of bright green moss on its top. No water, no ground, no shadow. $N"
props="Three separate props for a 2D platform game, side view, far apart, $S. The photo is the rough layout, keep it exactly: the same places and sizes. $M $B Left: a small traditional Malay wooden sampan boat painted teal with a yellow stripe and a little flower pattern, a flat plank deck, and on a short pole at its right end a round glowing yellow lantern. Middle: a big upright woven bamboo fish trap basket, open and dark inside at its top, tied with rattan. Right: one round ball of wet sticky dark brown river mud with a shiny highlight. No water, no ground, no shadow, no rays. $N"
water="The river's surface for a 2D platform game, seen from the side, $S. The photo is its rough layout, keep it exactly. $M $B Clear teal-green river water fills the picture from the wavy line down to the bottom edge: a thin bright foamy edge along the small even waves on top, a lighter band under it, then calm deeper teal with a few soft wavy light lines, a little darker towards the bottom, the same all along from the left edge to the right edge. No plants, no fish, no rocks. $N"

ref() { echo mangrove-gen/$1.png; }
for n in ${@:-terrain floats fields mountains front props water}; do
  eval "p=\$$n"; printf %s "$p" > mangrove-gen/$n.txt; [ ${#p} -lt 1060 ] || echo "$n: ${#p} characters, too long"
  [ "$DRY" ] && continue
  for t in 1 2 3; do
    [ -f mangrove-gen/$n.mp4 ] && break
    echo "== $n $(date +%T)"; bash mon/l4/kz.sh mangrove-gen/$n.txt mangrove-gen/$n.mp4 sfv $(ref $n) 2>&1 | grep -v 409 | tail -2
  done
  [ -f mangrove-gen/$n.mp4 ] && ffmpeg -v error -y -ss 4 -i mangrove-gen/$n.mp4 -frames:v 1 mangrove-gen/see-$n.png
done
date +%T
