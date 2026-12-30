# nvetz-game

Sprite pipeline and keyboard test game for **hero-teal**, a side-view cat character with 9 animations.

## Play the test game

**Online:** https://nvetz-universe.pages.dev (Cloudflare Pages) or https://vibecodee00.github.io/nvetz-game/ (GitHub Pages). Both serve `docs/`.

**Offline:** double-click `character/final/game-standalone.html`. Phaser, every picture and every sound are embedded in it, so it runs with no server and can be shared as a single file (~35 MB).

**From the source files:** `game.html` loads the atlas with `fetch`, so it needs a local web server (opening it directly will not work):

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory character/final
```

Then open http://localhost:8765/game.html.

The game fills the browser window (it keeps its 960:440 shape, so a window of another shape gets dark bars). The title card lists the controls; all game text is in English.

| Key | Action |
|---|---|
| `←` `→` (or `A` `D`) | walk |
| `Shift` + arrow | run |
| `Space` (or `↑` `W`) | jump (short crouch on `jump_0`, then take-off) |
| `X` | attack |
| `Z` | wave |
| no input for 30 s | sleep; any key wakes up (`faint_2` → `faint_0`) |
| `M` | sound on/off |
| `R` | play again (on the win screen) |

On a phone (held sideways) on-screen buttons replace the keys: ◀ ▶ walk, RUN (hold), JUMP and CLAW; menus, the select screen and the win card are tapped.

Each level has its own music track (`mus1` to `mus10`, about 28 s, looped; made with Seed Audio 1.5 on Ark like the ambience). The title card's chiptune loop and the fallback effects are synthesized with Web Audio in `game.html` (the `Sfx` object). The animal calls, hit, bite, swipe and jump play recorded clips instead (`final/sfx.js`, base64 mp3), packed from `character/audio-gen/raw/` by `pack_sfx.py` (trims, fades out, normalises). The boss calls `moo`, `screech`, `snap`, `rawr` and `roar` were made with Higgsfield Seed Audio 1.0 (`higgsfield generate create seed_audio --prompt "..."`). Every other boss call (`honk`, `gurgle`, `beat`, `hiss`, `buzz`, `lizard`, `caw`), the small monsters' cries (named after their atlas, e.g. `snake`, played when one is knocked out, cut to 1.5 s) and the level ambience loops (`amb1` to `amb10`, about 18.5 s, played on repeat under the music during a level) were made with Seed Audio 1.5 on Ark (`gen_higgs.py`, which holds every prompt; it runs one job at a time, as Ark holds about Rp19k of balance per running job). `pack_sfx.py` crossfades each ambience and music track's end into its start so the loop has no seam. The others (`hit`, `swipe`, `bite`, `jump`) were made with AudioGen from Meta's AudioCraft (`gen_sfx.py`, needs a Python 3.9 venv with torch 2.1 and audiocraft; its weights are CC-BY-NC 4.0, non-commercial use only). `gen_nexa.py` targets nexabot's sound-effect API.

## Levels

After the character select comes the level select: ten levels, each a place with small monsters on the way and a boss at its end, stronger level by level. Clearing a level opens the next built one; progress is kept in the browser (`localStorage`, key `nvetz.best`).

| Level | Place | Small monsters | Boss | Boss HP | Bite |
|---|---|---|---|---|---|
| 1 | Paddy Fields | 3 small snakes (1 HP) | Water Buffalo | 3 | 1 |
| 2 | Kampung | 4 ducklings (1 HP) | Goose | 4 | 1 |
| 3 | Beach | 4 crabs (1 HP) | Giant Octopus | 5 | 1 |
| 4 | Rainforest | 4 monkeys (1 HP) | Gorilla | 6 | 1 |
| 5 | Mangrove River | 5 mudskippers (1 HP) | Crocodile | 7 | 1 |
| 6 | Limestone Cave | 5 bats (1 HP) | Giant Spider | 8 | 1 |
| 7 | Waterfall Mountain | 5 hornets (1 HP) | Queen Bee | 9 | 1 |
| 8 | Plantation | 6 squirrels (1 HP) | Monitor Lizard | 10 | 1 |
| 9 | Night Market | 6 rats (1 HP) | Giant Crow | 11 | 1 |
| 10 | Old Town (the station) | 6 stray cats (1 HP) | Bulldog | 12 | 2 |

- When the cat comes near, the boss calls out (the buffalo moos, the goose honks, the octopus gurgles, the gorilla beats its chest, the crocodile snaps, the spider and the monitor lizard hiss, the queen bee buzzes, the crow caws, the bulldog roars), then chases and bites.
- Small monsters hop at the cat once it is within 420 px; a bump costs a paw. One swipe each on levels 1 to 10.
- The cat has 5 HP. `X` hits the boss and every monster in reach in front of the cat.
- Each `X` swipe costs 25 mana (blue bar, 100 max, refills 18 per second). With too little mana the swipe does not happen.
- A boss bite misses if the cat is in the air (jump over it).
- If the cat runs more than 700 px away, the boss gives up, goes back and heals.
- The cat does not fall asleep while a fight is on.
- At 0 HP the cat faints ("Defeated!"). Any key gets it up, refills HP and resets the boss.
- The level is clear when the boss and every monster are down: `Enter` goes to the next level, `R` plays it again.

Each level's place, boss and monsters are in the `LEVELS` table at the top of `game.html`.

## Animations

9 states × 4 frames, 256×256 cells, atlas `character/final/hero-teal.png` (1024×2304).

| State | fps | Loop |
|---|---|---|
| idle | 4 | yes |
| walk | 8 | yes |
| run | 10 | yes |
| jump | 8 | no |
| attack | 8 | no |
| wave | 6 | no |
| hurt | 8 | no |
| faint | 6 | no |
| sleep | 3 | yes |

Feet line is at y = 232 in each cell (Phaser origin `0.5, 232/256`).

## Layout

```
character/
  base.png, base-real.png   source character art
  request-*.json            sprite generation requests
  run1/                     idle, attack, jump, wave (first run)
  run2/                     walk, run
  run3/                     all 9 states, side view (source of the final atlas)
  Boss/                     boss source art (bulldog)
  request-boss.json         boss sprite request (idle, walk, roar, attack, hurt, faint)
  boss-run1/                boss sprite-gen run (source of final/boss.png)
  backup-attack-v1/         older attack frames
  gif/                      preview GIFs (output of make_gifs.py)
  final/
    hero-teal.png           final atlas
    hero-teal.manifest.json frame layout + metadata
    hero-teal-phaser.json   Phaser atlas JSON, animations in meta.animations
    game.html               keyboard test game (Phaser 3)
    game-standalone.html    same game, Phaser + atlas + background inlined (generated, do not edit)
    boss.png                boss atlas, 6 states × 4 frames, 384×288 cells (feet at y = 261)
    boss-phaser.json        boss Phaser atlas JSON, animations in meta.animations
    logo.png                title card logo, cropped and resized from ../../logo/Nvetz Universe Fantasy Crest.png
    world-<n>.jpeg          level backgrounds (build_level_world.py + seamfix/)
    phaser-test.html        Phaser animation viewer
    test.html               plain canvas atlas viewer
    old/                    previous atlas built from run1 + run2
  build_final.py            builds final/ from run3 (fringe clean-up, fur colour, head size, sharpness)
  build_boss.py             builds final/boss.png from boss-run1 (evens out row sizes; runs build_standalone)
  build_standalone.py       builds final/game-standalone.html from game.html (run by build_final.py and build_boss.py)
  build_web.py              builds docs/ (the Pages site): game.html as index.html, pictures as WebP (~4 MB in all),
                            and the home-screen manifest and icons (Add to Home Screen opens it fullscreen)
  build_level_world.py      builds a level's background strip final/world-<n>.jpeg from its generated scenes
                            (level<n>-gen/): the path lined up with the game's floor, scenes joined
  build_poses.py            builds a creature's atlas (final/buffalo.png, snake.png, goose.png, duckling.png, octopus.png, crab.png, gorilla.png, monkey.png, croc.png, mudskipper.png, spider.png, bat.png, queenbee.png, hornet.png, monitor.png, squirrel.png, crow.png, rat.png, straycat.png + -phaser.json) from one
                            generated pose sheet (level<n>-gen/): poses cut out, sized alike, stood on one feet line
  build_pad.py              builds final/pad.png (phone buttons and the ⚙) from pad-gen/gen-pad.jpg,
                            a nexabot gpt_image_2_5_flare sheet of round teal-and-gold buttons
  make_gifs.py              preview GIFs per state from the final atlas
```

## Rebuild the atlas

Both scripts need Python with `numpy` and `Pillow`:

```powershell
cd character
python build_final.py
python build_boss.py
python make_gifs.py
```

After editing `game.html` or an asset, refresh the standalone copy and the site with `python build_standalone.py` and `python build_web.py`. Both read the files to include from the asset list in `game.html` (`<script id="assets">`): a new picture or atlas goes there.

## Background

Each level's background is `character/final/world-<n>.jpeg`, built by `character/build_level_world.py <n>` from one ms-flare scene (`level<n>-gen/`, `gen_ai_era.py`, 21:9 2k, `level1-gen/flareA.jpg` as layout reference) laid out as scene, mirror, scene. The two mirror seams are then redrawn: a 2100x900 strip around each seam is edited with nano-banana-2.1 so its halves no longer mirror each other, and `character/seamfix/blend.py` joins the edit back along a min-cut path (no see-through ghosting); `character/seamfix/fg.py` swaps a still-mirrored foreground for unmirrored foreground from the same strip.

```powershell
python character/build_level_world.py 10
python character/seamfix/blend.py character/final/world-10.jpeg <edited.png> <x0> <out.jpeg>
python character/build_standalone.py
```

The old Old Town strip (`world.jpeg`, four aiport scenes stitched by `background/stitch.py`) is no longer used.

The older Higgsfield scenes (`background/gen/background-2.png` … `background-5.png`, 2688x1152) are kept but no longer used. If the background changes, re-measure the pavement and update `GROUND` in `game.html`.
