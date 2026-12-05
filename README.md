# nvetz-game

Sprite pipeline and keyboard test game for **hero-teal**, a side-view cat character with 9 animations.

## Play the test game

**Online:** https://testingweb-coder.github.io/nvetz-game/ (GitHub Pages serves `docs/`).

**Offline:** double-click `character/final/game-standalone.html`. Phaser and every picture are embedded in it, so it runs with no server and can be shared as a single file (~14 MB).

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

Sound effects and the music loop are synthesized with Web Audio in `game.html` (the `Sfx` object), so there are no audio files.

## Boss fight

A bulldog boss waits at the station (right end of the world).

- When the cat comes within 520 px, the boss roars, then chases and bites.
- The cat has 5 HP and the boss has 6. `X` hits when the cat faces the boss and is close.
- Each `X` swipe costs 25 mana (blue bar, 100 max, refills 18 per second). With too little mana the swipe does not happen.
- A boss bite misses if the cat is in the air (jump over it).
- If the cat runs more than 700 px away, the boss gives up, goes back to the station and heals.
- The cat does not fall asleep while the boss is fighting.
- At 0 HP the cat faints ("Defeated!"). Any key gets it up, refills HP and resets the boss.
- At 0 HP the boss faints ("Bulldog defeated!").

Tuning constants (`BOSS_HP`, `HERO_HP`, `BOSS_WAKE`, `BOSS_SPEED`, `BOSS_REACH`, `HERO_REACH`, `BOSS_COOLDOWN`) are at the top of `game.html`.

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
    world.jpeg              game background: 4 scenes stitched (riverside, market, park, station)
    phaser-test.html        Phaser animation viewer
    test.html               plain canvas atlas viewer
    old/                    previous atlas built from run1 + run2
  build_final.py            builds final/ from run3 (fringe clean-up, fur colour, head size, sharpness)
  build_boss.py             builds final/boss.png from boss-run1 (evens out row sizes; runs build_standalone)
  build_standalone.py       builds final/game-standalone.html from game.html (run by build_final.py and build_boss.py)
  build_web.py              builds docs/ (the Pages site): game.html as index.html, pictures as WebP (~4 MB in all),
                            and the home-screen manifest and icons (Add to Home Screen opens it fullscreen)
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

After editing `game.html` or an asset, refresh the standalone copy and the site with `python build_standalone.py` and `python build_web.py`.

## Background

`character/final/world.jpeg` is stitched from four scenes generated with aiport image-to-image (`gpt-image-2-img2img`, 16:9, 1672x941): `background/gen/aiport2-1-river.png` (from `background/background-1.jpeg`), `aiport2-2-market.png`, `aiport2-3-park.png`, `aiport2-4-station.png`. Each next scene was generated from a seed (`seed2-*.png`): the right third of the previous scene plus grey to fill, so neighbours line up. `background/aiport_edit.py` runs one generation (needs `AIPORT_API_KEY`). `background/stitch.py` aligns and crossfades the scenes; its overlap scales with the scene width.

```powershell
python background/stitch.py background/gen/aiport2-1-river.png background/gen/aiport2-2-market.png background/gen/aiport2-3-park.png background/gen/aiport2-4-station.png
python character/build_standalone.py
```

The older Higgsfield scenes (`background/gen/background-2.png` … `background-5.png`, 2688x1152) are kept but no longer used. If the background changes, re-measure the pavement and update `GROUND` in `game.html`.
