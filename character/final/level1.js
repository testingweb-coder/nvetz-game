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
// The basics (phase E), the easiest level: short pits, hill steps, platforms that stand still, a turtle whose shell clears
// the snakes behind it; the first squirrel comes late.
// Written by build_layouts.js; blocks and secret by place_blocks.js.
const LEVEL1 = {
  width: 14600, time: 300, start: 170, gate: 14450, sign: 420, arena: 13300, bossX: 14290,
  ground: [
    [0, 1100], [1230, 2100], [2250, 3300], [3460, 4540], [4700, 5500], [5660, 6700],
    [6860, 7700], [8240, 9300], [9460, 10500], [10680, 11600], [11780, 13100], [13260, 14600],
  ],
  hills: [
    [700, 860, 264], [1300, 1440, 264], [1440, 1580, 214], [2700, 2900, 254],
    [3700, 3850, 264], [3850, 4000, 214], [6260, 6400, 264], [6400, 6540, 214],
    [8500, 8640, 264], [8640, 8780, 214], [8780, 9060, 164], [9060, 9180, 234],
    [12000, 12140, 264],
  ],
  platforms: [
    { x0: 3000, x1: 3140, top: 210 },
    { x0: 3200, x1: 3340, top: 150 },
    { x0: 7760, x1: 7880, top: 260 },
    { x0: 7930, x1: 8050, top: 210 },
    { x0: 8100, x1: 8200, top: 250 },
    { x0: 10800, x1: 10940, top: 210 },
    { x0: 11000, x1: 11140, top: 150 },
    { x0: 11200, x1: 11340, top: 100 },
  ],
  coins: [
    { line: [398, 638, 290, 6] }, { arc: [1110, 1220, 290, 190, 3] }, { line: [1330, 1410, 230, 3] }, { line: [1470, 1550, 180, 2] },
    { line: [1808, 1952, 290, 4] }, { arc: [2110, 2240, 290, 170, 4] }, { line: [2720, 2880, 220, 5] }, { line: [3030, 3110, 176, 3] },
    { line: [3230, 3310, 116, 2] }, { arc: [3310, 3450, 290, 180, 4] }, { line: [3730, 3810, 230, 3] }, { line: [3885, 3965, 180, 3] },
    { arc: [4550, 4690, 290, 180, 4] }, { line: [4800, 4992, 290, 5] }, { line: [5136, 5376, 290, 6] }, { arc: [5510, 5650, 290, 180, 4] },
    { line: [5826, 6066, 290, 6] }, { line: [6290, 6370, 230, 3] }, { line: [6430, 6510, 180, 3] }, { line: [7226, 7418, 290, 5] },
    { line: [7780, 7860, 226, 3] }, { line: [7950, 8030, 176, 2] }, { line: [8530, 8610, 230, 3] }, { line: [8670, 8750, 180, 3] },
    { line: [8820, 9020, 130, 6] }, { arc: [9310, 9450, 290, 180, 4] }, { line: [9674, 9914, 290, 6] }, { line: [10290, 10434, 290, 4] },
    { arc: [10510, 10670, 290, 170, 4] }, { line: [10830, 10910, 176, 3] }, { line: [11030, 11110, 116, 3] }, { line: [11230, 11310, 66, 2] },
    { arc: [11610, 11770, 290, 170, 4] }, { line: [12030, 12110, 230, 3] }, { line: [12576, 12816, 290, 6] },
  ],
  // the secret: entrance prop at x, comes out at exit (platformer.js createSecret)
  secret: { x: 1730, exit: 2600, prop: "puWell", room: "puRoom1", ladder: 0.85, play: "swim" },
  blocks: [
    { x: 470, top: 162, crate: true }, { x: 518, top: 162, item: "fire" }, { x: 566, top: 162, crate: true },
    { x: 1880, top: 162, crate: true }, { x: 1928, top: 162, item: "coins" },
    { x: 2380, top: 162, crate: true, item: "coin" }, { x: 2428, top: 162, item: "ketupat" }, { x: 2476, top: 162, crate: true }, { x: 2524, top: 162, item: "coins" },
    { x: 4232, top: 162, item: "ketupat" },
    { x: 5160, top: 162, crate: true, item: "coin" }, { x: 5208, top: 162 }, { x: 5256, top: 162, crate: true, item: "coin" },
    { x: 5850, top: 162, crate: true }, { x: 5898, top: 162, item: "wau" }, { x: 5946, top: 162, crate: true }, { x: 5994, top: 162, item: "coins" },
    { x: 7250, top: 162 }, { x: 7298, top: 162, item: "fire" }, { x: 7346, top: 162 },
    { x: 9650, top: 162, crate: true, item: "coin" }, { x: 9698, top: 162, item: "fire" }, { x: 9746, top: 162, crate: true }, { x: 9794, top: 162, item: "coins" }, { x: 9842, top: 162 }, { x: 9890, top: 162, crate: true },
    { x: 11424, top: 162, item: "ketupat" },
    { x: 12600, top: 162, crate: true, item: "coin" }, { x: 12648, top: 162 }, { x: 12696, top: 162, crate: true, item: "coin" }, { x: 12744, top: 162, item: "coins" },
    { x: 3510, top: 162, hidden: true, item: "1up" }, { x: 4920, top: 162, hidden: true, item: "coin" }, { x: 10240, top: 162, hidden: true, item: "coin" }],
  flowers: [
    [1510, 180], [3270, 116], [7990, 176], [9120, 170], [11270, 66],
  ],
  enemies: [
    { type: "snake", x0: 450, x1: 680 },
    { type: "turtle", x0: 1620, x1: 1860 },
    { type: "bee", from: [2350, 200], to: [2600, 150] },
    { type: "snake", x0: 4080, x1: 4400 },
    { type: "bee", from: [5290, 190], to: [5530, 140] },
    { type: "snake", x0: 5760, x1: 6200 },
    { type: "turtle", x0: 6900, x1: 7160 },
    { type: "snake", x0: 7200, x1: 7400 },
    { type: "snake", x0: 7430, x1: 7660 },
    { type: "snake", x0: 8800, x1: 9040, top: 164 },
    { type: "turtle", x0: 9620, x1: 9900 },
    { type: "squirrel", x: 10150 },
    { type: "snake", x0: 10780, x1: 11150 },
    { type: "bee", from: [11370, 110], to: [11640, 160] },
    { type: "squirrel", x: 12500 },
    { type: "snake", x0: 12750, x1: 13070 },
  ],
  checkpoints: [2300, 3550, 4850, 7160, 8320, 9540, 11850, 13300],
};
