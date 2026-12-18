// Level 4, Rainforest: data only (platformer.js builds it), the same fields as level1.js (see there).
// Bouncy leaves (phase E, leaves: x): landing on one flings Mochi ~200 px up (jump held) to the high branches; the
// tree wall at 1900 is crossed only that way, and its top hides the secret stump. Pits 220-240; pangolin (walks,
// curls into a shell), monkey (hops at Mochi), hornbill (flies over the paths and the gaps).
// Written by build_layouts.js; blocks and secret by place_blocks.js.
const LEVEL4 = {
  width: 7000, time: 180, start: 170, gate: 6850, sign: 420, arena: 5700, bossX: 6450,
  ground: [
    [0, 1100], [1320, 2300], [2530, 3500], [3720, 4600], [4840, 5500], [5660, 7000],
  ],
  hills: [
    [1900, 2060, 164], [3900, 4040, 254], [4040, 4180, 204],
  ],
  platforms: [
    { x0: 860, x1: 1010, top: 110 },
    { x0: 3070, x1: 3210, top: 90 },
    { x0: 3290, x1: 3430, top: 120 },
    { x0: 4680, x1: 4810, top: 110 },
    { x0: 5320, x1: 5460, top: 100 },
  ],
  leaves: [800, 1780, 3000, 4520, 5250], // bouncy leaves
  coins: [
    { line: [250, 650, 290, 6] }, { line: [880, 990, 76, 3] }, { arc: [1110, 1310, 290, 170, 4] }, { line: [1400, 1700, 290, 5] },
    { line: [2100, 2280, 290, 3] }, { arc: [2310, 2520, 290, 160, 4] }, { line: [2600, 2900, 290, 5] }, { line: [3090, 3190, 60, 3] },
    { line: [3310, 3410, 86, 3] }, { arc: [3510, 3710, 290, 160, 4] }, { line: [3920, 4020, 220, 3] }, { line: [4060, 4160, 170, 3] },
    { line: [4700, 4790, 76, 2] }, { line: [4900, 5200, 290, 5] }, { line: [5340, 5440, 66, 3] },
  ],
  // the secret: entrance prop at x, comes out at exit (platformer.js createSecret)
  secret: { x: 1980, exit: 3300, prop: "puStump", room: "puRoom4", ladder: 0.85 },
  blocks: [
    { x: 450, top: 138, crate: true, item: "coin" }, { x: 498, top: 138, item: "wau" }, { x: 546, top: 138, crate: true }, { x: 594, top: 138, item: "coins" },
    { x: 1480, top: 138 }, { x: 1528, top: 138, item: "wau" }, { x: 1576, top: 138 },
    { x: 2120, top: 138, item: "coins" },
    { x: 2690, top: 138, crate: true, item: "coin" }, { x: 2738, top: 138 }, { x: 2786, top: 138, crate: true, item: "coin" },
    { x: 2560, top: 138, hidden: true, item: "1up" }, { x: 4320, top: 138, hidden: true, item: "coin" }, { x: 4870, top: 138, hidden: true, item: "coin" }],
  flowers: [
    [950, 70], [3360, 70], [4110, 120], [4745, 65], [5390, 60],
  ],
  enemies: [
    { type: "pangolin", x0: 300, x1: 600 },
    { type: "hornbill", from: [1150, 220], to: [1300, 170] },
    { type: "monkey", x: 1500 },
    { type: "pangolin", x0: 2100, x1: 2290 },
    { type: "hornbill", from: [2350, 200], to: [2500, 150] },
    { type: "monkey", x: 2700 },
    { type: "pangolin", x0: 3200, x1: 3480 },
    { type: "hornbill", from: [3550, 180], to: [3700, 220] },
    { type: "monkey", x: 3800 },
    { type: "pangolin", x0: 4200, x1: 4480 },
    { type: "hornbill", from: [4650, 200], to: [4850, 170] },
    { type: "monkey", x: 5000 },
    { type: "pangolin", x0: 4880, x1: 5200 },
    { type: "hornbill", from: [5250, 180], to: [5450, 140] },
  ],
  checkpoints: [1400, 2600, 4250, 5700],
};
