# Level 6 "Limestone Cave" scenery on KZMart Omni 1.2, one job at a time, from shapes.py's rough pictures; a job the server drops is
# refunded and tried again. cave-gen/<name>.mp4, cut by build_cave.py; the gate, room and puzzle picture go to their own folders
# (build_gates.py, build_rooms.py). Each brief under 1000 characters: the rest is cut off.
#   bash cave-gen/gen.sh [name ...]    from character/
S="richly painted 2D cartoon game art like the second photo: clean dark outlines, deep light and shade, cracks, layers and texture in the stone"
B="In the first second it becomes finished art, then it is a still picture: nothing moves or appears. Camera locked."
M="Everything pure magenta (#FF00FF) in the first photo stays one flat solid pure magenta to the end: no sky, no wall, no mist, no glow, no light rays, no particles there."
N="No people, no animals, no text, no pink, no purple."

sky="Far back wall of a huge limestone cave for a 2D platform game, painted cartoon art in the style of the photo, wide side view filling the whole picture. $B Along the top edge a ceiling of many pale hanging stalactites. Behind them a very large dim hall of soft blue-grey layered rock with tall far-away columns fading into cool blue haze; two round openings high up let in soft pale daylight in wide slanting beams, with a little green fern at their rims. The middle and the bottom are calm, darker and simple, slate blue-green, no ground line, no floor, no path. $N"
mountains="Far background layer for a 2D platform game, $S. The first photo is its rough layout, keep it exactly. $M $B A row of tall slender pale grey-blue limestone stalagmites and one natural stone arch, all with ringed layers of flowstone, cool soft far-away colours, big clear blue crystal clusters at their feet, and a low bank of blue-grey rock that fills the picture down to the bottom edge. Crisp clear edges. $N"
fields="Middle background layer for a 2D platform game, $S. The first photo is its rough layout, keep it exactly. $M $B Thick cream-grey limestone stalagmites with ringed layers; between them two tall old scaffolds of golden bamboo poles tied with rattan, with plank decks and ladders, used by birds'-nest collectors, each with one hanging warm yellow oil lantern and a coil of rope; clear blue crystal clusters and round boulders with a little green moss at their feet; a low bank of brown-grey rock fills the picture down to the bottom edge. $N"
front="Foreground border for the bottom of a 2D platform game screen, $S. The first photo is its rough layout, keep it exactly, everything as low as in the photo. $M $B Along the bottom edge a low bank of dark wet stones with small pointed stalagmites, bushy bright green cave ferns, small clear blue crystal clusters and a few round pebbles. $N"
terrain="One long side-view ground strip for a 2D platform game, $S. The first photo is its rough layout, keep it exactly: the same size and place, the top perfectly flat and level, both ends neat. $M $B The top is a smooth thick rounded lip of pale cream polished flowstone with a wet shine. Under it hang close-packed stone curtains, long rounded folds of cream, honey and tan limestone like draped cloth with thin mineral bands, dark gaps between the folds, and three small clusters of clear blue crystal growing in the gaps. No grass, no moss, no plants, no bricks. $N"
floats="Two separate things for a 2D platform game, side view, far apart, $S. The first photo is the rough layout, keep it exactly: the same places and sizes. $M $B Left: a floating platform, a thick slab of pale cream limestone, its top perfectly flat and level, its rounded edge ringed with layers, three clusters of clear bright blue crystals growing down from under it. Right: a springy trampoline of thick shiny white spider silk, a sagging web net with neat cross threads, tied between two short curved horns of tan stone. No ground, no shadow, no spider. $N"
props="Three separate props for a 2D platform game, side view, far apart, $S. The first photo is the rough layout, keep it exactly: the same places and sizes. $M $B Left: a big round geode rock standing on the ground, broken open at the front, lined with clear blue crystals round a dark cave hole. Middle: one long sharp pointed stalactite of cream and tan ringed limestone, broken off at its top, point down, with small cracks. Right: one round ball of wound sticky white spider silk with grey-blue shading. No ground, no shadow, no rays. $N"
chimes="Four separate crystals for a 2D game, in a row, far apart, $S. The first photo is the rough layout, keep it exactly: the same places, sizes and colours. $M $B Each is a tall cluster of five clear shiny cut crystals growing out of a round grey boulder: the first teal, the second golden yellow, the third leaf green, the fourth orange red. Bright facets and white highlights, no glow around them. No ground, no shadow. $N"

for n in ${@:-terrain floats sky fields mountains front props chimes}; do
  eval "p=\$$n"; printf %s "$p" > cave-gen/$n.txt; [ ${#p} -lt 1060 ] || echo "$n: ${#p} characters, too long"
  [ "$DRY" ] && continue
  m="i2v cave-gen/$n.png cave-gen/ref-rock.png"; [ $n = sky ] && m="sfv cave-gen/sky.png"
  for t in 1 2 3; do
    [ -f cave-gen/$n.mp4 ] && break
    echo "== $n $(date +%T)"; bash mon/l4/kz.sh cave-gen/$n.txt cave-gen/$n.mp4 $m 2>&1 | grep -v 409 | tail -2
  done
  [ -f cave-gen/$n.mp4 ] && ffmpeg -v error -y -ss 4 -i cave-gen/$n.mp4 -frames:v 1 cave-gen/see-$n.png
done
date +%T
