// Level 3, Kampung Beach: data only (platformer.js builds it), the same fields as level1.js (see there).
// Moving platforms over the sea (phase E): four wide stretches of water, crossed on sliding and rising platforms;
// crabs scuttle, turtles give shells, seagulls fly over the water.
// Written by build_layouts.js; blocks and secret by place_blocks.js.
const LEVEL3 = {
  width: 7000, time: 180, start: 170, gate: 6850, sign: 420, arena: 5700, bossX: 6450,
  ground: [
    [0, 1000], [1420, 2200], [2800, 3600], [4300, 4900], [5250, 5500], [5660, 7000],
  ],
  hills: [
    [1700, 1860, 254], [3200, 3340, 264], [4500, 4640, 254],
  ],
  platforms: [
    { x0: 1060, x1: 1190, top: 270, move: { dx: 150, dy: 0, period: 2.8 } },
    { x0: 2280, x1: 2410, top: 250, move: { dx: 0, dy: -80, period: 2.4 } },
    { x0: 2500, x1: 2630, top: 220, move: { dx: 100, dy: 0, period: 2.6 } },
    { x0: 3680, x1: 3800, top: 240 },
    { x0: 3880, x1: 4010, top: 200, move: { dx: 140, dy: 0, period: 3 } },
    { x0: 4980, x1: 5110, top: 280, move: { dx: 0, dy: -110, period: 3 } },
  ],
  coins: [
    { line: [524, 764, 290, 6] }, { line: [1085, 1165, 236, 3] }, { arc: [1200, 1400, 250, 170, 4] }, { line: [1450, 1642, 290, 5] },
    { line: [1720, 1840, 220, 4] }, { line: [2305, 2385, 216, 3] }, { line: [2525, 2605, 186, 2] }, { arc: [2660, 2790, 220, 160, 3] },
    { line: [2840, 2984, 290, 4] }, { line: [3230, 3310, 230, 3] }, { line: [3396, 3492, 290, 3] }, { line: [3700, 3780, 206, 3] },
    { line: [3905, 3985, 166, 2] }, { arc: [4040, 4280, 200, 130, 4] }, { line: [4354, 4450, 290, 3] }, { line: [4530, 4610, 220, 2] },
    { line: [5005, 5085, 246, 2] }, { line: [5300, 5444, 290, 4] },
  ],
  // the secret: entrance prop at x, comes out at exit (platformer.js createSecret)
  secret: { x: 1990, exit: 3060, prop: "puRock", room: "puRoom3", ladder: 0.885 },
  blocks: [
    { x: 500, top: 138, crate: true, item: "coin" }, { x: 548, top: 138, item: "ketupat" }, { x: 596, top: 138, crate: true }, { x: 644, top: 138, item: "coins" }, { x: 692, top: 138 }, { x: 740, top: 138, crate: true },
    { x: 1570, top: 138, item: "ketupat" },
    { x: 2960, top: 138, crate: true }, { x: 3008, top: 138, item: "fire" }, { x: 3056, top: 138, crate: true },
    { x: 3420, top: 138, item: "coins" },
    { x: 1450, top: 138, hidden: true, item: "1up" }, { x: 4720, top: 138, hidden: true, item: "coin" }, { x: 4330, top: 138, hidden: true, item: "coin" }],
  flowers: [
    [1300, 135], [2565, 186], [3945, 166], [4570, 220], [5045, 246],
  ],
  enemies: [
    { type: "crab", x0: 400, x1: 700 },
    { type: "seagull", from: [1100, 200], to: [1350, 160] },
    { type: "crab", x0: 1450, x1: 1680 },
    { type: "turtle", x0: 1880, x1: 2180 },
    { type: "seagull", from: [2350, 150], to: [2700, 190] },
    { type: "crab", x0: 2850, x1: 3180 },
    { type: "turtle", x0: 3360, x1: 3580 },
    { type: "seagull", from: [3700, 170], to: [4100, 140] },
    { type: "crab", x0: 4320, x1: 4490 },
    { type: "turtle", x0: 4660, x1: 4880 },
    { type: "seagull", from: [5000, 220], to: [5250, 180] },
  ],
  checkpoints: [1500, 2860, 4400, 5700],
};
