// Level 2, Kampung Orchard: data only (platformer.js builds it), the same fields as level1.js (see there).
// Roosters and falling fruit (phase E): under each fruit tree (fruit: x) a durian drops again and again while Mochi is
// near, its shadow showing first; roosters charge, ducklings and turkeys walk, turtles give shells. Pits 160-180.
// Written by build_layouts.js; blocks and secret by place_blocks.js.
const LEVEL2 = {
  width: 7000, time: 180, start: 270, gate: 6850, sign: 420, arena: 5700, bossX: 6450,
  ground: [
    [0, 1000], [1160, 2200], [2380, 3400], [3580, 4500], [4680, 5500], [5660, 7000],
  ],
  hills: [
    [780, 930, 254], [2950, 3100, 264], [3800, 3960, 254], [3960, 4100, 204],
  ],
  platforms: [
    { x0: 2560, x1: 2700, top: 210 },
    { x0: 2760, x1: 2900, top: 160 },
  ],
  fruit: [1450, 1800, 2650, 3250, 4300, 4950, 5300], // durian trees
  coins: [
    { line: [380, 620, 290, 6] }, { line: [815, 895, 220, 2] }, { arc: [1010, 1150, 290, 180, 4] }, { line: [1430, 1670, 290, 6] },
    { line: [1924, 2020, 290, 3] }, { arc: [2210, 2370, 290, 170, 4] }, { line: [2590, 2670, 176, 3] }, { line: [2790, 2870, 126, 2] },
    { line: [2985, 3065, 230, 3] }, { arc: [3410, 3570, 290, 170, 4] }, { line: [3820, 3940, 220, 4] }, { line: [3990, 4070, 170, 2] },
    { line: [4166, 4406, 290, 6] }, { arc: [4510, 4670, 290, 170, 4] }, { line: [4756, 4948, 290, 5] }, { arc: [5510, 5650, 290, 170, 4] },
  ],
  // the secret: entrance prop at x, comes out at exit (platformer.js createSecret)
  secret: { x: 1330, exit: 2120, prop: "puJar", room: "puRoom2", ladder: 0.91 },
  blocks: [
    { x: 500, top: 156, crate: true }, { x: 548, top: 156, item: "wau" }, { x: 596, top: 156, crate: true },
    { x: 1550, top: 156 }, { x: 1598, top: 156, item: "wau" }, { x: 1646, top: 156 },
    { x: 1900, top: 156, crate: true }, { x: 1948, top: 156, item: "coins" }, { x: 1996, top: 156, crate: true },
    { x: 4190, top: 156, item: "coins" },
    { x: 5020, top: 156, crate: true, item: "coin" }, { x: 5068, top: 156, item: "fire" }, { x: 5116, top: 156, crate: true }, { x: 5164, top: 156, item: "coins" },
    { x: 2430, top: 156, hidden: true, item: "1up" }, { x: 3620, top: 156, hidden: true, item: "coin" }, { x: 4320, top: 156, hidden: true, item: "coin" }],
  flowers: [
    [855, 220], [2830, 126], [3490, 150], [4030, 170], [5050, 236],
  ],
  enemies: [
    { type: "duckling", x0: 380, x1: 700 },
    { type: "duckling", x0: 1250, x1: 1500 },
    { type: "rooster", x: 1950 },
    { type: "turkey", x0: 2400, x1: 2550 },
    { type: "turtle", x0: 3120, x1: 3380 },
    { type: "rooster", x: 3700 },
    { type: "duckling", x0: 4120, x1: 4300 },
    { type: "rooster", x: 4450 },
    { type: "turkey", x0: 4750, x1: 5050 },
    { type: "turtle", x0: 5100, x1: 5450 },
    { type: "rooster", x: 5300 },
  ],
  checkpoints: [2450, 3650, 4750, 5700],
};
