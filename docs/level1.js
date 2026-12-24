// Level 1, Kampung Adventure: data only (platformer.js builds it). World px; y grows downwards, GROUND (324) is the
// main floor. Every gap and pickup must stay inside Mochi's jump (platformer.js checkLevel(), open game.html?check).
// ground: [x0, x1] floor pieces at GROUND; the spaces between are pits
// hills: [x0, x1, top] solid raised blocks standing on the floor
// platforms: [x0, x1, top] floating one-way platforms (down drops through); move: { dx, dy, period (s) } slides them
// coins: { line: [x0, x1, y, n] } evenly spaced, or { arc: [x0, x1, base y, peak y, n] } along a jump curve
// enemies: snake (slithers between x0 and x1, on a hill when top is given), bee (flies between two points),
// squirrel (hops at Mochi when near), turtle (stomp it, kick the shell)
// arena: the flat stretch at the end where the boss (game.html LEVELS[1].boss) waits at bossX; it never walks left of
// arena (the pit before it). The gate opens once the boss is down.
// The basics (phase E): short pits, hill steps, two floating platforms, a turtle whose shell clears the snakes behind it.
// Written by build_layouts.js; blocks and secret by place_blocks.js.
const LEVEL1 = {
  width: 7000, time: 180, start: 270, gate: 6850, sign: 420, arena: 5700, bossX: 6450,
  ground: [
    [0, 1100], [1230, 2100], [2250, 3300], [3460, 4400], [4700, 5500], [5660, 7000],
  ],
  hills: [
    [700, 860, 264], [1300, 1440, 264], [1440, 1580, 214], [2700, 2900, 254],
    [3700, 3850, 264], [3850, 4000, 214], [4000, 4150, 164],
  ],
  platforms: [
    { x0: 3000, x1: 3140, top: 210 },
    { x0: 3200, x1: 3340, top: 150 },
    { x0: 4500, x1: 4610, top: 250 },
  ],
  coins: [
    { line: [398, 638, 290, 6] }, { arc: [1110, 1220, 290, 190, 3] }, { line: [1330, 1410, 230, 3] }, { line: [1470, 1550, 180, 2] },
    { line: [1808, 1952, 290, 4] }, { arc: [2110, 2240, 290, 170, 4] }, { line: [2720, 2880, 220, 5] }, { line: [3030, 3110, 176, 3] },
    { line: [3230, 3310, 116, 2] }, { arc: [3310, 3450, 290, 180, 4] }, { line: [3730, 3810, 230, 3] }, { line: [3885, 3965, 180, 3] },
    { line: [4035, 4115, 130, 2] }, { arc: [4420, 4680, 290, 190, 5] }, { line: [4800, 4992, 290, 5] }, { line: [5136, 5376, 290, 6] },
  ],
  // the secret: entrance prop at x, comes out at exit (platformer.js createSecret)
  secret: { x: 1730, exit: 2600, prop: "puWell", room: "puRoom1", ladder: 0.865 },
  blocks: [
    { x: 470, top: 162, crate: true }, { x: 518, top: 162, item: "fire" }, { x: 566, top: 162, crate: true },
    { x: 1880, top: 162, crate: true }, { x: 1928, top: 162, item: "coins" },
    { x: 2380, top: 162, crate: true, item: "coin" }, { x: 2428, top: 162, item: "ketupat" }, { x: 2476, top: 162, crate: true }, { x: 2524, top: 162, item: "coins" },
    { x: 4232, top: 162, item: "ketupat" },
    { x: 5160, top: 162, crate: true, item: "coin" }, { x: 5208, top: 162 }, { x: 5256, top: 162, crate: true, item: "coin" },
    { x: 3510, top: 162, hidden: true, item: "1up" }, { x: 4920, top: 162, hidden: true, item: "coin" }, { x: 4760, top: 162, hidden: true, item: "coin" }],
  flowers: [
    [1510, 180], [2175, 120], [3270, 116], [4075, 130], [5350, 190],
  ],
  enemies: [
    { type: "snake", x0: 450, x1: 680 },
    { type: "turtle", x0: 1620, x1: 1760 },
    { type: "snake", x0: 1850, x1: 2080 },
    { type: "bee", from: [2350, 200], to: [2600, 150] },
    { type: "snake", x0: 2400, x1: 2680 },
    { type: "squirrel", x: 3150 },
    { type: "turtle", x0: 3480, x1: 3690 },
    { type: "bee", from: [3580, 210], to: [3680, 160] },
    { type: "snake", x0: 4170, x1: 4390 },
    { type: "bee", from: [4450, 170], to: [4650, 210] },
    { type: "squirrel", x: 4900 },
    { type: "turtle", x0: 5000, x1: 5250 },
    { type: "bee", from: [5350, 190], to: [5470, 150] },
    { type: "snake", x0: 5300, x1: 5480 },
  ],
  checkpoints: [2300, 3550, 4850, 5700],
};
