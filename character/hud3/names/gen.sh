# the bosses' names over their health bar, one drawn title each (KZMart Omni, t2v): bash hud3/names/gen.sh 5 [1 2 3 4]
# from character/. build_hud3.py names cuts them out -> final/hud-name-<n>.png
t=(x BUFFALO GOOSE "GIANT OCTOPUS" ORANGUTAN CROCODILE "GIANT SPIDER")
d=(x
"charcoal grey letters like heavy buffalo hide, lit warm orange at the foot; one big curved cream buffalo horn sweeps up and out from the left end of the word and its mirror twin from the right end"
"snow white letters shading to soft blue grey at the foot, with bold orange inner edges; one spread white goose wing sweeps out from the left end of the word and its mirror twin from the right end"
"deep purple letters shading to deep violet blue at the foot, round pale suckers on a few strokes; one thick purple octopus tentacle curls out from the left end of the words and its mirror twin from the right end"
"burnt orange letters like shaggy ape fur with a jagged furry lower edge; green jungle vines with a few leaves wrap the left end and the right end of the word"
"swamp green letters like crocodile skin with rows of bold scales, lighter yellow green at the top; the big first letter C is an open crocodile jaw lined with sharp white teeth, and a spiked green tail sweeps out from the last letter E"
"slate teal letters like short spider fur, lighter cream at the top; two long jointed furry spider legs with cream bands arch out from the left end of the words and their mirror twins from the right end, and a few thin white web threads hang between the letters")
for n in "$@"; do
  [ -f hud3/names/$n.mp4 ] && continue
  cat > hud3/names/$n.txt <<X
Flat solid pure magenta (#FF00FF) background everywhere, never changed. One 2D game boss title like the logo of a great fantasy adventure game, flat from the front, centred, 1100 pixels wide in a 1280 pixel wide picture, on ONE line. The lettering reads exactly: ${t[n]} and nothing else, spelled right, easy to read. Huge chunky custom capitals, bold, tight together, mighty and a little wild, thick bevelled edges: ${d[n]}. One thick dark outline round the whole title, then a slim bright gold rim. Bright cel-shaded cartoon game art, big simple shapes that stay clear when small. No board, no banner, no frame, no face, no extra words. Everything stays completely still and sharp from first frame to last. Camera locked. No shadow, glow, sparks or particles on the magenta.
X
  bash mon/l4/kz.sh hud3/names/$n.txt hud3/names/$n.mp4 t2v | tail -2
done
