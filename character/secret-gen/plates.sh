# the secret rooms' word plates (platformer.js ROOMS: say, done) on KZMart Omni 1.2, one job at a time: each made of its own room's stuff.
# pop3/clip-room-<name>.mp4, cut by build_rooms.py: a frame -> final/room-<name>.png, the first seconds -> final/room-<name>-anim.png.
#   sh secret-gen/plates.sh [name ...]    from character/
A="Static locked-off shot, no camera movement, no zoom. One wide game UI title plate, seen flat from the front and filling most of the width, bright cel-shaded 2D cartoon game art with thick dark outlines and glossy highlights."
L="Chunky bold cream-white capital letters with a thick dark outline, big, filling the plate, read exactly:"
Z="The plate and its letters stay centred, sharp and perfectly still the whole time from the first frame; only the small parts named move gently. No other text, no characters, no animals. The background is one flat solid pure magenta colour (#FF00FF) everywhere, no scenery, no shadow, no gradient, no particles, no pink or purple on the plate."
swim="$A The plate is a long slab of old teal-green well stones with moss in its joints; a small curling blue-green wave laps along its bottom edge, and two round green lily pads with one white water lily sit on its top left corner. The wave ripples and the lily pads bob. $L TAP JUMP TO SWIM! $Z"
rain="$A The plate is a long curved piece of a big brown glazed clay water jar with a carved wavy band along its top and bottom rim; fat gold coins stamped with a cat paw print lie along its top edge and hang at both ends. The gold coins glint and rock a little. $L COIN RAIN! $Z"
cannon="$A The plate is a long wide sign of three dark weathered ship planks held by two iron straps with rivets, thick rope wound round both ends. A small black ship cannon with gold bands on a little wooden carriage sits on its top left corner, no wider than a fifth of the sign, its short fuse burning with a tiny orange spark; the spark flickers. No smoke. The letters stand in two big lines across the whole sign. $L HOP INTO THE CANNON! $Z"
glow="$A The plate is a long slab of dark brown tree bark with green moss and small ferns along its top edge, and the round mushroom from the photo growing on its left end, its cap shining bright teal. The mushroom's cap glows softly brighter and dimmer and the ferns sway. $L LIGHT UP THE MUSHROOMS! $Z"
tree="$A The plate is a long slab of tree bark whose cracks shine with warm golden light, with a cluster of bright glowing teal mushrooms on each end and fresh green leaves along its top edge. The golden cracks and the mushrooms pulse brighter and dimmer and the leaves sway. $L THE TREE GLOWS! $Z"
coins="$A The plate is a long curved piece of a big brown glazed clay water jar with a carved wavy band along its top and bottom rim. On its left end is one big round medallion with a thick gold rim and a completely empty plain dark teal middle, nothing written or drawn in it. A small heap of fat gold coins stamped with a cat paw print sits on its right end. The gold coins glint. $L COINS! $Z"
raft="$A The plate is a long low sign of teal painted wooden boat planks with a yellow stripe along the bottom and a little Malay flower pattern at both ends, rope wound round its two ends. A round glowing yellow lantern hangs on a short bent pole at its top left corner and three tiny gold fireflies sit on its top right corner. The lantern glows softly brighter and dimmer. $L RIDE THE SAMPAN! $Z"
ref() { case $1 in glow) echo secret-gen/ref-shroom.png;; esac; }
for n in ${@:-swim rain cannon glow tree coins}; do
  [ -f pop3/clip-room-$n.mp4 ] && continue
  eval "p=\$$n"; printf %s "$p" > secret-gen/plate-$n.txt; echo "== $n $(date +%T)"
  r=$(ref $n)
  if [ "$r" ]; then bash mon/l4/kz.sh secret-gen/plate-$n.txt pop3/clip-room-$n.mp4 i2v $r; else bash mon/l4/kz.sh secret-gen/plate-$n.txt pop3/clip-room-$n.mp4 t2v; fi 2>&1 | tail -2
done
