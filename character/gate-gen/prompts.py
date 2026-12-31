"""The gates' and the portal's prompts for KZMartMY (gen.sh), one file each. Run from character/: python gate-gen/prompts.py"""
from pathlib import Path

LOOK = ("2D platform game prop, bright cel-shaded cartoon game art with thick dark outlines, rich painted detail, crisp highlights and clean soft shading. "
        "The photo is a rough layout of ONE {what}, seen straight from the front. In the first second it is redrawn as finished, polished game art. "
        "Keep the layout exactly: the same shape, the same parts, in the same place, at the same size. ")
PAW = "The round gold medal with a cat's paw print stays exactly as it is in the photo. "
STILL = ("Camera completely locked, no zoom, no pan, no shake. The {what} itself never moves, grows or shrinks. The background stays one flat solid pure magenta (#FF00FF) everywhere "
         "for the whole clip: no scenery, no ground, no grass, no sky, no shadow, no particles, no sparkles, no dust, no smoke, no light rays, no glow around it. "
         "No text, no letters, no numbers, no characters, no animals, no people.")
OPEN = ("ACTION: from second 1 to second 4 {shut}, completely still. From second 4 to second 8 {move}. "
        "From second 8 to the end {done}, completely still. ")

GATES = {
    "gate1": ("carved wooden gate", "A grand traditional Malay carved timber gate of dark reddish-brown hardwood: a crown-shaped top panel covered in flowing Malay floral wood carving, two heavy square posts with golden carved "
              "diamond panels and pointed golden finials, two tall door leaves with carved flower panels, gold trim and small ruby-red studs, two brass ring handles in the middle. ",
              "the two door leaves are shut", "the two wooden door leaves slowly swing open on their hinges at the posts, the left one to the left and the right one to the right, turning narrow in perspective",
              "both leaves stand wide open, thin and edge-on against the posts"),
    "gate2": ("orchard gate", "Two old living fruit trees grow at the left and the right and bow towards each other into one round arch, their brown trunks thick and gnarled, their crowns joined into lush round clumps of bright green leaves with golden mangoes, "
              "spiky green durians and small red rambutans. Between the trunks hangs a blind of woven honey-coloured rattan with a diamond weave, on a bamboo roller at the top, with a bamboo bar at its lower edge. ",
              "the rattan blind hangs all the way down and closes the arch", "the rattan blind rolls itself up smoothly from the bottom to the top, onto its bamboo roller",
              "the blind is fully rolled up into one tight thick roll under the tree crowns"),
    "gate3": ("shipwreck gate", "A gate built from an old wooden shipwreck: two curved weathered hull ribs meet in a pointed arch at the ship's prow post, with broken planks, iron nails and barnacles, bright coral in red, pink and orange with small seashells round both feet. "
              "In the arch a door of sea-worn planks in two halves with an iron band, and a big polished wooden ship's wheel with a brass hub in the middle of it. ",
              "the plank door is shut and the ship's wheel is still", "the ship's wheel makes one turn, then the plank door parts in the middle and its two halves, each with half of the wheel, slide apart sideways and disappear behind the left and the right hull rib",
              "the door is completely gone behind the ribs and the arch is empty"),
    "gate4": ("stone doorway", "A massive old doorway sprite built of big weathered grey-green stone blocks with chipped edges and soft green moss on the ledges, and a heavy double stone beam on top. Two thick round twisting brown roots with rough bark grow down over the outer stone blocks at the left and the right, "
              "in soft natural curves, with a few small fresh green leaves; they never cover the doorway. In the doorway stands one heavy dark stone slab with a round carved spiral that shines softly in teal. ",
              "the stone slab stands down and closes the doorway", "nothing moves", "the stone slab still stands down and closes the doorway"),
    "gate5": ("timber water gate", "An old river lock gate of heavy weathered honey-brown timber posts and one thick carved beam on top, bolted with dark iron. Thick grey-brown arching mangrove stilt roots grow over the outside of both posts down to the ground, with a few clumps of shiny green oval leaves at the top corners, "
              "some oyster shells and moss on the feet. Between the posts stands one door of upright yellow bamboo poles lashed to three dark cross bars with rope. ",
              "the bamboo door stands down and closes the gate", "nothing moves", "the bamboo door still stands down and closes the gate"),
}
for name, (what, looks, shut, move, done) in GATES.items():
    Path(f"gate-gen/{name}.txt").write_text(LOOK.format(what=what) + looks + PAW + OPEN.format(shut=shut, move=move, done=done) + STILL.format(what="gate"), encoding="utf-8")
# level 6 has no layout: painted from words alone (gen.sh)
Path("gate-gen/gate6.txt").write_text(
    "The whole background is one flat solid pure magenta (#FF00FF) from the first second to the last: no sky, no ground, no cave, no mist, no glow, no light rays, no shadow, no particles on it. "
    "Richly painted 2D cartoon game art, clean dark outlines, deep light and shade, cracks and wax-like layers in the stone. "
    "ONE cave gate for a 2D platform game, seen straight from the front, whole, in the middle of the picture, 640 pixels wide and 600 high, plain magenta all round it. "
    "A pointed arch of pale cream and warm tan limestone, two thick columns that flow together at the top like melted wax, short stalactites hanging under the arch, clear blue crystal clusters at both feet. "
    "At the top of the arch one round shiny gold coin with a cat's paw print. "
    "The doorway is closed by six tall upright bars of shiny clear blue crystal with pointed tops, close side by side, deep blue behind them. "
    "Camera locked, a still picture: nothing moves or appears. No people, no animals, no text, no pink, no purple.", encoding="utf-8")

Path("gate-gen/portal.txt").write_text(LOOK.format(what="round magic portal") +
    "A ring of big carved pale grey stone blocks standing upright on two low stone steps, with flowing leaf carving in the stone, round gold studs with teal gems, and a thin bright gold inner rim. "
    "The whole inside of the ring is filled by one solid, fully opaque whirlpool of teal, turquoise and pale mint light with a bright white centre: nothing can be seen through it. "
    "ACTION: from second 1 to the end the whirlpool turns round its centre, smoothly and at one steady speed, clockwise, like water going down a drain; it always stays inside the gold rim and keeps the same size and colours. The stone ring, the studs and the steps never move. "
    + STILL.format(what="stone ring"), encoding="utf-8")

# the second step: the finished gate (a still of the first clip, on flat magenta: door<n>.png) opens its door on plain golden light.
# No word of a place: "rainforest" or "shipwreck" brings the scenery with it
SPRITE = ("A single game sprite asset on a chroma-key screen: the photo is the finished art of ONE {what}, seen straight from the front, on a flat pure magenta (#FF00FF) screen. "
          "Keep the art exactly as it is, every part, every colour, the same size and the same place in the picture. {fix}"
          "ACTION: from second 0 to second 2 nothing moves, {shut}. From second 2 to second 6 {move}. From second 6 to the end nothing moves, {done}. "
          "Directly behind the door is one flat, plain, bright sheet of warm golden-yellow light that fills the doorway completely, like a lit paper screen: no scenery, no path, no trees, no sky, no depth and no view behind it. The light stays inside the doorway and does not shine outside it. "
          "The picture is flat 2D. The camera is a fixed tripod shot: it never moves, never zooms in and never goes through the door; the whole gate with its magenta border stays in view from the first to the last second. "
          "The screen round the gate stays one flat even magenta all the time: no background, no scenery, no particles, no sparkles, no bokeh, no dust, no leaves, no bubbles, no smoke, no rays, no glow, no shadow. No text, no letters, no characters.")
DOORS = {
    "door1": ("carved wooden double door in its frame", "",
              "both door leaves are shut", "the two door leaves swing open slowly and evenly on their hinges at the left and right posts, turning narrower and narrower in perspective",
              "both leaves stand open, thin and edge-on beside the posts"),
    "door2": ("garden arch with a rattan blind", "Only the flat simple green circles at the top of the arch are repainted as thick clumps of green leaves in the same painted style as the two trees, with the same small fruits. ",
              "the woven blind hangs all the way down", "the woven blind rolls itself up slowly and evenly from the bottom to the top into one roll",
              "the blind is one tight roll at the top of the opening"),
    "door3": ("wooden arch with a plank door and a steering wheel", "The outlines are cleaned up to crisp dark lines and the small round bubbles are gone. ",
              "the plank door is shut", "the wheel makes one turn, then the plank door parts in the middle and its two halves slide apart sideways, slowly and evenly, behind the left and the right side of the arch",
              "the door is gone and the arch is open"),
    "door4": ("stone doorway with a carved stone slab", "",
              "the stone slab stands down and closes the doorway", "the stone slab rises straight up, slowly and evenly, and disappears behind the stone beam above the doorway",
              "the slab is gone behind the beam and the doorway is open"),
    "door5": ("timber gate with a bamboo door", "",
              "the bamboo door stands down and closes the gate", "the bamboo door rises straight up, slowly and evenly, and disappears behind the thick beam on top",
              "the door is gone behind the beam and the gate is open"),
}
for name, (what, fix, shut, move, done) in DOORS.items():
    Path(f"gate-gen/{name}.txt").write_text(SPRITE.format(what=what, fix=fix, shut=shut, move=move, done=done), encoding="utf-8")

# the cave gate's inside starts dark, not lit: a brief of its own
Path("gate-gen/door6.txt").write_text('A flat 2D game sprite on a flat solid pure magenta (#FF00FF) screen: the photo is the finished art of ONE cave gate, a limestone arch with a door of six blue crystal bars. Keep the arch, the gold paw coin, the stalactites and the crystals at its feet exactly as they are, same size, same place, never moving. ACTION: second 0 to 1, nothing moves, the crystal bars are up. Second 1 to 5, all six crystal bars with their cross rails sink straight down together, slowly and evenly, into the ground at the foot of the arch until nothing of them is left, while the dark inside of the arch lights up into one flat, plain, even sheet of warm golden-yellow light that fills the whole doorway. Second 5 to the end, nothing moves: the doorway is open and all golden. No scenery, path or view inside it. The light stays inside the arch. Camera locked on a tripod, no zoom, the whole gate stays in view. The magenta stays flat and even: no particles, sparkles, dust, rays, glow or shadow. No text, no characters.', encoding="utf-8")
