"""The secret rooms (final/pu-room<n>.jpg), what is played with in them (props), and the Special World's picture puzzle (clue1-4,
special) on KZMartMY: one prompt file each, a clip that holds one still picture (gen.sh). Run from character/: python secret-gen/prompts.py"""
from pathlib import Path

STILL = ("This is one single still illustration held for the whole clip, like a printed picture: nothing in it moves, nothing appears, nothing changes. Camera completely locked: no zoom, no pan, no shake. "
         "No text, no letters, no numbers, no user interface, no border.")
ROOM = ("Finished background art for a 2D side-scrolling platform game: bright cel-shaded cartoon style with clean dark outlines, rich painted detail, vivid saturated colours and soft shading. Seen straight from the side, flat stage view. "
        "The lowest quarter of the picture is one flat, level, empty floor from the left edge to the right edge, with nothing standing on it. {scene} "
        "No characters, no animals, no people, no fish, no coins, no floating platforms. ")
ROOMS = {
    "room1": "The scene is completely UNDER WATER: the deep clear spring at the bottom of an old village well. Bright turquoise and aqua water fills the whole picture, with soft slanting sunbeams and a gentle light pattern. In the back, tall round walls of old mossy well bricks, thick tree roots hanging into the water, pale smooth boulders, long green water plants, "
             "pink lotus stems going up, some old sunken clay pots leaning on the back wall. The floor is pale rippled sand. On the far right a thick rope with a big wooden well bucket hangs straight down from the top edge to the sand, inside one broad bright shaft of daylight.",
    "room2": "The scene is INSIDE one gigantic round glazed clay water jar, as if the viewer were tiny. The smooth curved inside wall of glossy honey-brown and amber clay glows with warm light and shows wide throwing rings, a painted band of big cream flowers and leaves, and small cracks with green sprouts. At the top middle is the huge round open mouth of the jar with blue sky and palm leaves above it, and a broad beam of sunlight falls down from it. "
             "Low in the back lie heaps of giant fallen fruit: red rambutans, purple mangosteens and one spiky green durian, all bigger than a person, only along the back wall. The floor is smooth brown clay. On the far right a rope ladder with wooden rungs hangs straight down from the mouth's edge to the floor.",
    "room3": "The scene is the dark treasure hold INSIDE an old wooden pirate ship that lies wrecked: big curved ship ribs and planks of weathered brown wood along the back wall, a row of round portholes with deep blue sea behind the glass, hanging brass lanterns with warm orange light, ropes, a torn fishing net, stacked barrels and an old closed treasure chest along the back wall, some barnacles and red coral grown on the beams. "
             "The floor is a level deck of worn planks. On the far right a sturdy wooden ship's ladder leads straight up to an open square hatch in the ceiling with bright daylight falling through it.",
    "room4": "The scene is INSIDE a giant hollow old rainforest tree at night: high walls of twisted dark wood and roots in deep purple, indigo and midnight blue, layer behind layer, with moss, hanging vines, soft curled ferns, little pale fireflies far in the back, and dim blue moonlight mist between the roots. A mysterious magical mood, dark but clear. The floor is level packed dark earth with a thin edge of moss. "
             "On the far right a round hole in the tree wall is open to a bright golden sunrise, and a short wooden ladder leads from the floor up to it.",
}
# under 1000 characters, all of it: what comes later is cut off
RIVER = ("Finished background art for a 2D side-scrolling platform game, bright cel-shaded cartoon style, clean dark outlines, rich painted detail, seen straight from the side. "
         "The lowest quarter of the picture is only calm dark teal river water from the left edge to the right edge, level, with soft light ripples and nothing on it. THE SCENE: a tunnel of giant mangrove trees over a small river on a clear deep blue night, "
         "tall arching stilt roots and leafy branches closing overhead, layer behind layer in blue, teal and violet, and hundreds of tiny golden fireflies shining in the leaves like fairy lights, their gold light mirrored in the water. "
         "At the far right end a small lit wooden jetty with a short ladder and one warm hanging lantern. No boat, no moon, no characters, no animals, no people, no coins. "
         "One still illustration for the whole clip: nothing moves or appears, camera locked, no text, no border.")
Path("secret-gen/room5.txt").write_text(RIVER, encoding="utf-8")
Path("secret-gen/room6.txt").write_text(
    "Finished background art for a 2D side-scrolling platform game, bright cel-shaded cartoon style, clean dark outlines, rich painted detail, seen straight from the side. "
    "The lowest quarter of the picture is one flat level empty floor of smooth pale stone from the left edge to the right edge, with nothing standing on it. THE SCENE: the inside of one gigantic round hollow geode deep under a mountain: the whole curved back wall is lined with thousands of clear crystals, "
    "deep blue in the shadows, bright sky blue and white where a soft light from above touches them, with bands of cream and honey-gold stone round the rim, calm and magical like a cathedral. The middle is a little darker and simple. "
    "At the far right a round hole in the wall is open to bright golden daylight with a short wooden ladder up to it. No characters, no animals, no people, no coins, no purple. "
    "One still illustration for the whole clip: nothing moves or appears, camera locked, no text, no border.", encoding="utf-8")
for name, scene in ROOMS.items():
    Path(f"secret-gen/{name}.txt").write_text(ROOM.format(scene=scene) + STILL, encoding="utf-8")

Path("secret-gen/props.txt").write_text(
    "Two separate finished 2D platform game props in bright cel-shaded cartoon style with thick clean dark outlines, side view, standing on the same invisible line, far apart from each other with a wide empty gap between them, both complete and not touching the picture's edges. "
    "LEFT: one short chubby old ship's cannon of dark iron with two gold rings and a gold paw print emblem on its side, its wide open round mouth pointing up to the right at 45 degrees, on a small sturdy wooden carriage with two wooden wheels. "
    "RIGHT: one big fat magic mushroom with a wide, soft, cushion-like round cap in glowing turquoise with pale mint spots, a thick cream stem, and two tiny mushrooms at its foot. "
    "The background is one flat solid pure magenta (#FF00FF) everywhere, with no ground, no shadow, no glow, no sparkles and no smoke. " + STILL, encoding="utf-8")

# the clues. clue1 is made from Mochi's picture (mochi.png); the others from the father as clue1 drew him (father.png), who stays
# alone in 3 and 4: given Mochi's picture, KZMart always puts Mochi in; given one with scenery, it keeps the scenery (clue2 was made so,
# at the house, and its line in platformer.js PUZZLE goes with that). The puzzle's frame cuts the sides: nothing that matters there
CLUE = "One beautiful finished storybook illustration for a cartoon game, full picture from edge to edge, bright cel-shaded style with clean dark outlines, rich painted light and strong clear shapes and colours in every part of the picture. "
FATHER = "a tall, broad and strong grown-up cartoon cat, dark grey fur with silver-grey cheeks, a bright teal hair tuft, a long dark teal cloak with gold trim, and a round gold medal with a cat's paw print on his chest"
MOCHI = "MOCHI, a dark grey cartoon cat with a white muzzle, a bright teal hair tuft and a teal neckerchief"
ALONE = f"The photo shows THE FATHER, {FATHER}; it is only a character reference on blank paper: draw a completely new picture of him, in a new place and a new pose, with the same face, colours and clothes. He is the only character in the picture: no other cat, no child, no person, no animal. "
MIDDLE = "He stands large in the middle of the picture; everything important is in the middle, the left and right edges show only scenery. "
CLUES = {
    "clue1": f"The photo shows {MOCHI}; draw the cats in exactly this style. MOCHI'S FATHER is the same kind of cat, grown up: {FATHER}. THE SCENE: a warm golden sunset in a Malay village. On the wooden steps of a stilt house the father kneels, seen from the side and a little from behind, and gently hangs a small round gold locket on the neck of MOCHI as a tiny kitten, who looks up at him with big happy eyes. Coconut palms, rice fields and orange clouds behind them, a lit oil lamp on the steps. Only the cats named here, no other person or animal. ",
    "clue2": ALONE + MIDDLE + "THE SCENE: a quiet blue night in a fruit orchard with a big full moon. The father walks away along a path between mango trees, his body turned away from us, a glowing lantern in his raised hand, and he turns his head back one last time with sad loving eyes towards a small wooden stilt house on the hill behind him, where one small window is lit in warm yellow. Fireflies, long blue shadows. ",
    "clue3": ALONE + MIDDLE + "THE SCENE: a wide moonlit sea at night, far from land. The father sits in a small wooden boat in the middle of the sea, seen from the side, rowing to the right with both oars, his cloak blowing in the wind, tears shining in his eyes. The gold medal on his chest shines and paints a golden path of light on the dark teal water. Far away at the right a misty dark green river mouth between tall jungle trees. A big moon, big stars, soft waves. ",
    "clue4": ALONE + MIDDLE + "THE SCENE: deep in the rainforest at dawn. A gigantic round old stone gate, covered with moss and roots, with a big gold paw print on its stone door, stands almost shut. The father stands inside the gate in its narrow opening, facing us with a brave sad face, and pulls the heavy round stone door shut from the inside with both hands; bright teal light pours out around him. On the stone floor in front of the gate lies his lantern, still burning. ",
}
Path("secret-gen/clue5.txt").write_text(
    f"One finished storybook illustration for a cartoon game, full picture from edge to edge, bright cel-shaded style, clean dark outlines, rich painted light. The photo shows THE FATHER, {FATHER}; it is only a character reference on blank paper: draw a new picture of him with the same face, colours and clothes. He is the only character: no other cat, no child, no animal. "
    "He stands large in the middle. THE SCENE: a mangrove river at night full of golden fireflies. The father stands in a small wooden sampan and ties a small golden bell with a teal ribbon to a mangrove branch above him with both hands, looking at it with a brave, loving, sad smile. A lantern glows in the boat, gold light on the dark teal water, arching roots on both sides. "
    "One still picture for the whole clip: nothing moves, camera locked, no text.", encoding="utf-8")
Path("secret-gen/clue6.txt").write_text(
    f"One finished storybook illustration for a cartoon game, full picture from edge to edge, bright cel-shaded style, clean dark outlines, rich painted light. The photo shows THE FATHER, {FATHER}; draw a new picture of him with the same face, colours and clothes. He is the only cat; no person. "
    "He kneels large in the middle. THE SCENE: a limestone cave with blue crystals and tall stalagmites, one warm beam of daylight from above. The father kneels, seen from the side, and with a gentle smile ties a brown cord with a small brass key round the neck of one little fluffy slate-blue baby spider with big friendly amber eyes, on a stone in front of him. His lantern stands beside him. Far behind them the cave opens on a tall waterfall. "
    "One still picture for the whole clip: nothing moves, camera locked, no text.", encoding="utf-8")
for name, scene in CLUES.items():
    Path(f"secret-gen/{name}.txt").write_text(CLUE + scene + STILL, encoding="utf-8")

Path("secret-gen/special.txt").write_text(
    "Finished background art for a cartoon puzzle game, bright cel-shaded style with clean dark outlines, rich painted detail and soft magical light. The scene: a dreamlike other world floating high in a deep teal and turquoise night sky with big soft mint-coloured clouds, glowing stars and slow swirls of light. "
    "Exactly in the middle stands one big wide rectangular picture frame of carved pale stone with flowing leaf carving and thin gold inner trim, seen straight from the front, upright, with perfectly straight edges; it takes up a little more than half of the picture's width and three quarters of its height. Inside the frame is only one flat plain very dark teal panel, completely empty. "
    "At the left and the right of the frame small floating islands with grass, glowing teal crystals, little waterfalls falling into the clouds and pale trees. The picture is the same on both sides, balanced and calm. No characters, no animals, no people. " + STILL, encoding="utf-8")
