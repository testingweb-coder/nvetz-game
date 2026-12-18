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
    { line: [300, 700, 290, 6] }, { line: [1080, 1300, 236, 4] }, { line: [1450, 1650, 290, 4] }, { line: [1720, 1840, 220, 3] },
    { line: [2300, 2390, 150, 2] }, { line: [2520, 2720, 180, 4] }, { line: [2900, 3150, 290, 4] }, { line: [3220, 3320, 230, 3] },
    { line: [3690, 3790, 200, 3] }, { line: [3900, 4140, 160, 5] }, { line: [4350, 4480, 290, 3] }, { line: [4520, 4620, 220, 3] },
    { line: [5000, 5100, 130, 3] }, { line: [5300, 5480, 290, 3] },
  ],
  // the secret: entrance prop at x, comes out at exit (platformer.js createSecret)
  secret: { x: 1990, exit: 4770, prop: "puRock", room: "puRoom3", ladder: 0.885 },
  blocks: [
    { x: 500, top: 138, crate: true, item: "coin" }, { x: 548, top: 138, item: "ketupat" }, { x: 596, top: 138, crate: true }, { x: 644, top: 138, item: "coins" }, { x: 692, top: 138 }, { x: 740, top: 138, crate: true },
    { x: 1570, top: 138, item: "ketupat" },
    { x: 2980, top: 138, crate: true }, { x: 3028, top: 138, item: "fire" }, { x: 3076, top: 138, crate: true },
    { x: 3400, top: 138, item: "coins" },
    { x: 1450, top: 138, hidden: true, item: "1up" }, { x: 3130, top: 138, hidden: true, item: "coin" }, { x: 4330, top: 138, hidden: true, item: "coin" }],
  flowers: [
    [1250, 180], [2560, 120], [3940, 120], [4580, 150], [5040, 90],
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
  checkpoints: [1500, 2900, 4400, 5700],
};
