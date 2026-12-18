#!/bin/sh
# The "DEFEAT THE <BOSS>!" plates shown when a platform level's boss fight starts (Nexabot NexaVids images, gen_nexavids.py).
# ref.png = the user's buffalo plate (style reference). build_goal_plates.py cuts them into final/goal-*.png
cd "$(dirname "$0")/.."
S="A wide game UI title plate in exactly the style of the reference image @image1: bright cel-shaded 2D cartoon game art, a long dark brown leather and riveted grey metal banner with thick dark outlines, glossy highlights, chunky bold cream-yellow capital letters with a dark brown outline and a soft drop shadow, small gold buckles and leather straps on both ends. The whole plate is centred with a wide margin all round, nothing cut off."
M="The background is one flat solid pure magenta colour (#FF00FF) everywhere else, with no scenery, no shadow, no gradient and no glow on it."
g() { python gen_nexavids.py "$2" "goal-gen/$1.png" --mode img --ref goal-gen/ref.png --aspect 16:9 > "goal-gen/log-$1.txt" 2>&1; }
for n in "$@"; do case $n in
buffalo) g buffalo "$S The text on the plate reads exactly: DEFEAT THE BUFFALO! Curved cream water-buffalo horns stick out of both ends and a horned helmet crest sits on top; a small red cloth pennant with a cream bull-skull emblem hangs from the bottom centre. $M";;
goose) g goose "$S The text on the plate reads exactly: DEFEAT THE GOOSE! Instead of horns, big white goose wings with grey-tipped feathers spread out of both ends, a white goose head and neck with a bright orange beak and a cross face peeks over the top centre (the first take had an orange duck head: it was redone as an edit of goose-orange.png with goose-ref.png, the boss idle_0); a small orange cloth pennant with a cream goose-footprint emblem hangs from the bottom centre; a few mangoes and leaves tucked by the buckles. $M";;
octopus) g octopus "$S The plate is painted sea blue and weathered driftwood instead of brown leather. The text on the plate reads exactly: DEFEAT THE GIANT OCTOPUS! Curling purple octopus tentacles with pale suckers wrap round both ends, a purple octopus head with big angry eyes peeks over the top centre; a small teal cloth pennant with a cream anchor emblem hangs from the bottom centre; a few starfish and shells by the buckles. $M";;
esac; done
# the Nvetz Mist pickup plate (platformer.js showMist): the count is drawn over its empty round badge in game
mist() { python gen_nexavids.py "$S The plate is painted soft mint teal and white with silver rivets instead of brown leather. The text on the plate reads exactly: NVETZ MIST and nothing else; it sits on the left two thirds. On the right end of the plate an empty round dark teal badge with a gold rim, with nothing written in it. A small white and teal Nvetz Mist spray bottle like @image2 leans on the left end of the plate, with a few pale green sparkles and mint leaves around it. $M" goal-gen/mist.png --mode img --ref goal-gen/ref.png --ref goal-gen/mist-ref.png --aspect 16:9 > goal-gen/log-mist.txt 2>&1; }
[ "$1" = mist ] && mist
# the clear card's "SPECIAL WORLD OPEN!" plate (platformer.js win: the run that made 5/5 Nvetz Mist in levels 1-3)
special() { python gen_nexavids.py "$S The plate is painted soft mint teal and white with silver rivets instead of brown leather, like the Nvetz Mist plate @image2. The text on the plate reads exactly: SPECIAL WORLD OPEN! and nothing else. A small floating island of green tea terraces wrapped in white mist, like @image3, sits on the right end of the plate; a few gold stars and pale green sparkles round the plate. $M" goal-gen/special.png --mode img --ref goal-gen/ref.png --ref goal-gen/mist.png --ref map/raw/special.png --aspect 16:9 > goal-gen/log-special.txt 2>&1; }
[ "$1" = special ] && special
# the "THE GATE IS OPEN!" plate (platformer.js openGate, once the boss is down): the boss plates' banner, dressed as the
# level's end gate (@image2): its gold paw medallion and hibiscus vines
gate() { python gen_nexavids.py "$S The text on the plate reads exactly: THE GATE IS OPEN! and nothing else. A round gold medallion with a raised paw print, like the one on the gate in @image2, sits on the top centre of the plate; climbing hibiscus vines with red flowers and green leaves wind round both ends, like the gate's posts in @image2; a few small gold sparkles. $M" goal-gen/gate.png --mode img --ref goal-gen/ref.png --ref goal-gen/gate-ref.png --aspect 16:9 > goal-gen/log-gate.txt 2>&1; }
[ "$1" = gate ] && gate
# the "CHECKPOINT!" plate: see gen-checkpoint.sh (KZMart, as Nexabot image jobs were failing)
