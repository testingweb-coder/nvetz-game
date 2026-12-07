# Level 1 "Kampung Adventure" art

Built by `character/build_kampung.py` from `character/kampung-gen/` (Nano Banana 2.1, prompts in `kampung-gen/gen.sh`).
Sizes are width x height in px. PNGs have transparency. Layers marked "tiles" repeat sideways without a seam.

- `kp-sky.jpg` 913x440: sky and clouds, opaque, tiles. Furthest parallax layer.
- `kp-mountains.png` 913x440: distant green mountains, transparent above the ridge, tiles.
- `kp-fields.png` 913x440: paddy terraces, coconut palms, stilt kampung houses, scarecrow; transparent sky, tiles.
- `kp-front.png` 913x440: foreground plants, hibiscus, flowers and rocks in the bottom ~160 px (top of the leaves at about y 280), rest transparent, tiles.
- `kp-ground.png` 540x128: grass top over soil with rocks, tiles. Solid grass from about y 11 (a few tufts stick up above it).
- `kp-ledge-l.png` 122x128: rounded left end of the ground, same scale as `kp-ground.png`; put it left of the first ground tile, its inner edge runs on into the tile.
- `kp-ledge-r.png` 122x128: rounded right end of the ground; put it right of the last ground tile, its inner edge runs on from the tile.
- `kp-platform.png` 189x160: floating grass platform with wooden supports and hanging vines; solid grass top from about y 20.
- `kp-coin.png` 64x64: gold paw-print coin, front view.
- `kp-coin-spin.png` 256x64: spritesheet, 4 frames of 64x64: front, three-quarter, edge-on, three-quarter the other way.
- `kp-mist.png` 173x288: the pickup, Nvetz Skin Recovery Mist (product/) drawn in the level style (gen.sh mist), with a soft warm glow baked in.
- `kp-flag.png` 256x192: spritesheet, 2 frames of 128x192 standing on the bottom edge: frame 0 checkpoint down (grey flag), frame 1 up (teal paw flag).
- `kp-gate.png` 222x256: finish gate, thatched wooden archway with gold paw emblem and hibiscus, open in the middle.
- `kp-sign.png` 88x128: wooden signpost with an arrow pointing right.
- `kp-stick-base.png` 192x192: joystick base, dark teal pad with gold rim.
- `kp-stick-knob.png` 96x87: joystick knob, domed dark teal button with gold rim.
- `acorn.png` 1536x192 + `acorn-phaser.json`: walking acorn enemy with a leaf on its cap, Phaser atlas like `snake.png`, 192x192 frames facing right, feet at y 180. Frames `idle_0 crouch_0 leap_0 land_0 hurt_0 faint_0 walk_0 walk_1`; animations `idle`, `walk` (loop), `hurt`, `faint`.
- `bee.png` 1536x192 + `bee-phaser.json`: small flying bee enemy, same atlas format. Frames `idle_0 crouch_0 leap_0 land_0 hurt_0 faint_0 fly_0 fly_1`; animations `idle`, `fly` (loop, wings up/down), `hurt`, `faint`.
