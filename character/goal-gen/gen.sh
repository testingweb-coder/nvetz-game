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
