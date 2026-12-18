// Phase E: writes the short courses of levels 1-4 (~5500 px of course, then the boss arena; 3 minutes; 3 flags
// before the arena's), one idea each. Then run place_blocks.js for the hit-blocks and the secret.
// Usage: node build_layouts.js && node place_blocks.js   (from character/), then open game.html?check.
// Mochi's reach (platformer.js checkLevel): full jump ~141 px up, ~253 px across flat; a leaf's fling ~200 px up.
const fs = require("fs");
const ARENA = { width: 7000, time: 180, start: 170, gate: 6850, sign: 420, arena: 5700, bossX: 6450 };

const LEVELS = {
  1: {
    exit: 2600, // the secret room's way out: a short skip past the entrance (place_blocks.js)
    hidden: [3510, 3000, 4760], // hidden blocks by hand: the first holds the 1UP, the others a coin (not over the 2700 hill's run-up: Mochi could not jump it)
    rows: [[500, "cPc"], [1880, "cO"], [2380, "CPcO"], [4210, "P"], [5160, "CoC"]], // hit-block rows by hand: [x, pattern] (place_blocks.js); 120+ px clear of pit edges, 60+ of hills
    head: `// Level 1, Kampung Adventure: data only (platformer.js builds it). World px; y grows downwards, GROUND (324) is the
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
// Written by build_layouts.js; blocks and secret by place_blocks.js.`,
    ground: [[0, 1100], [1230, 2100], [2250, 3300], [3460, 4400], [4700, 5500], [5660, 7000]],
    hills: [[700, 860, 264], [1300, 1440, 264], [1440, 1580, 214], [2700, 2900, 254], [3700, 3850, 264], [3850, 4000, 214], [4000, 4150, 164]],
    platforms: [{ x0: 3000, x1: 3140, top: 210 }, { x0: 3200, x1: 3340, top: 150 }, { x0: 4500, x1: 4610, top: 250 }],
    coins: [{ line: [350, 650, 290, 5] }, { arc: [1110, 1220, 290, 190, 3] }, { line: [1310, 1430, 230, 3] }, { line: [1460, 1570, 180, 3] },
      { line: [1700, 2050, 290, 6] }, { arc: [2110, 2240, 290, 170, 4] }, { line: [2720, 2880, 220, 4] }, { line: [3010, 3130, 176, 3] },
      { line: [3210, 3330, 116, 3] }, { arc: [3310, 3450, 290, 180, 4] }, { line: [3720, 3830, 230, 3] }, { line: [3870, 3980, 180, 3] },
      { line: [4020, 4130, 130, 3] }, { arc: [4420, 4680, 290, 190, 5] }, { line: [4800, 5400, 290, 8] }],
    flowers: [[1510, 140], [2175, 150], [3270, 90], [4075, 110], [5350, 190]],
    enemies: [
      { type: "snake", x0: 450, x1: 680 },
      { type: "turtle", x0: 1620, x1: 1760 }, // kick its shell right: it rolls through the snakes
      { type: "snake", x0: 1850, x1: 2080 },
      { type: "bee", from: [2350, 200], to: [2600, 150] },
      { type: "snake", x0: 2400, x1: 2680 },
      { type: "squirrel", x: 3150 },
      { type: "turtle", x0: 3480, x1: 3690 },
      { type: "bee", from: [3500, 190], to: [3650, 150] },
      { type: "snake", x0: 4170, x1: 4390 },
      { type: "bee", from: [4450, 170], to: [4650, 210] },
      { type: "squirrel", x: 4900 },
      { type: "turtle", x0: 5000, x1: 5250 },
      { type: "bee", from: [5150, 180], to: [5400, 150] },
      { type: "snake", x0: 5300, x1: 5480 },
    ],
    checkpoints: [2300, 3550, 4850, 5700],
  },
  2: {
    exit: 2120, // the secret room's way out: a short skip past the entrance (place_blocks.js)
    hidden: [2430, 3620, 4320], // hidden blocks by hand: the first holds the 1UP, the others a coin
    rows: [[500, "cPc"], [1550, "oPo"], [1900, "cOc"], [4160, "O"], [5020, "CPcO"]], // hit-block rows by hand: [x, pattern] (place_blocks.js); 120+ px clear of pit edges, 60+ of hills
    head: `// Level 2, Kampung Orchard: data only (platformer.js builds it), the same fields as level1.js (see there).
// Roosters and falling fruit (phase E): under each fruit tree (fruit: x) a durian drops again and again while Mochi is
// near, its shadow showing first; roosters charge, ducklings and turkeys walk, turtles give shells. Pits 160-180.
// Written by build_layouts.js; blocks and secret by place_blocks.js.`,
    ground: [[0, 1000], [1160, 2200], [2380, 3400], [3580, 4500], [4680, 5500], [5660, 7000]],
    hills: [[780, 930, 254], [2950, 3100, 264], [3800, 3960, 254], [3960, 4100, 204]],
    platforms: [{ x0: 2560, x1: 2700, top: 210 }, { x0: 2760, x1: 2900, top: 160 }],
    fruit: [1450, 1800, 2650, 3250, 4300, 4950, 5300],
    coins: [{ line: [300, 700, 290, 6] }, { line: [800, 910, 220, 3] }, { arc: [1010, 1150, 290, 180, 4] }, { line: [1300, 2100, 290, 10] },
      { arc: [2210, 2370, 290, 170, 4] }, { line: [2570, 2690, 176, 3] }, { line: [2770, 2890, 126, 3] }, { line: [2970, 3080, 230, 3] },
      { arc: [3410, 3570, 290, 170, 4] }, { line: [3820, 3940, 220, 3] }, { line: [3980, 4080, 170, 3] }, { line: [4150, 4450, 290, 5] },
      { arc: [4510, 4670, 290, 170, 4] }, { line: [4750, 5450, 290, 9] }],
    flowers: [[860, 150], [2830, 90], [3490, 150], [4030, 120], [5050, 180]],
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
  },
  3: {
    exit: 3060, // the secret room's way out: a short skip past the entrance (place_blocks.js)
    hidden: [1450, 4600, 4330], // hidden blocks by hand: the first holds the 1UP, the others a coin (none in a hill's run-up: a bumped head cannot clear it)
    rows: [[500, "CPcOoc"], [1570, "P"], [2980, "cPc"], [3400, "O"]], // hit-block rows by hand: [x, pattern] (place_blocks.js); 120+ px clear of pit edges, 60+ of hills
    head: `// Level 3, Kampung Beach: data only (platformer.js builds it), the same fields as level1.js (see there).
// Moving platforms over the sea (phase E): four wide stretches of water, crossed on sliding and rising platforms;
// crabs scuttle, turtles give shells, seagulls fly over the water.
// Written by build_layouts.js; blocks and secret by place_blocks.js.`,
    ground: [[0, 1000], [1420, 2200], [2800, 3600], [4300, 4900], [5250, 5500], [5660, 7000]],
    hills: [[1700, 1860, 254], [3200, 3340, 264], [4500, 4640, 254]],
    platforms: [
      { x0: 1060, x1: 1190, top: 270, move: { dx: 150, dy: 0, period: 2.8 } },
      { x0: 2280, x1: 2410, top: 250, move: { dx: 0, dy: -80, period: 2.4 } },
      { x0: 2500, x1: 2630, top: 220, move: { dx: 100, dy: 0, period: 2.6 } },
      { x0: 3680, x1: 3800, top: 240 },
      { x0: 3880, x1: 4010, top: 200, move: { dx: 140, dy: 0, period: 3 } },
      { x0: 4980, x1: 5110, top: 280, move: { dx: 0, dy: -110, period: 3 } },
    ],
    coins: [{ line: [300, 700, 290, 6] }, { line: [1080, 1300, 236, 4] }, { line: [1450, 1650, 290, 4] }, { line: [1720, 1840, 220, 3] },
      { line: [2300, 2390, 150, 2] }, { line: [2520, 2720, 180, 4] }, { line: [2900, 3150, 290, 4] }, { line: [3220, 3320, 230, 3] },
      { line: [3690, 3790, 200, 3] }, { line: [3900, 4140, 160, 5] }, { line: [4350, 4480, 290, 3] }, { line: [4520, 4620, 220, 3] },
      { line: [5000, 5100, 130, 3] }, { line: [5300, 5480, 290, 3] }],
    flowers: [[1250, 180], [2560, 120], [3940, 120], [4580, 150], [5040, 90]],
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
  },
  4: {
    exit: 3300, // the secret room's way out: a short skip past the entrance (place_blocks.js)
    hidden: [2560, 4320, 4870], // hidden blocks by hand: the first holds the 1UP, the others a coin
    rows: [[450, "CPcO"], [1480, "oPo"], [2120, "O"], [2690, "CoC"]], // hit-block rows by hand: [x, pattern] (place_blocks.js); 120+ px clear of pit edges, 60+ of hills
    head: `// Level 4, Rainforest: data only (platformer.js builds it), the same fields as level1.js (see there).
// Bouncy leaves (phase E, leaves: x): landing on one flings Mochi ~200 px up (jump held) to the high branches; the
// tree wall at 1900 is crossed only that way, and its top hides the secret stump. Pits 220-240; pangolin (walks,
// curls into a shell), monkey (hops at Mochi), hornbill (flies over the paths and the gaps).
// Written by build_layouts.js; blocks and secret by place_blocks.js.`,
    ground: [[0, 1100], [1320, 2300], [2530, 3500], [3720, 4600], [4840, 5500], [5660, 7000]],
    hills: [[1900, 2060, 164], [3900, 4040, 254], [4040, 4180, 204]],
    platforms: [{ x0: 860, x1: 1010, top: 110 }, { x0: 3070, x1: 3210, top: 90 }, { x0: 3290, x1: 3430, top: 120 },
      { x0: 4680, x1: 4810, top: 110 }, { x0: 5320, x1: 5460, top: 100 }],
    leaves: [800, 1780, 3000, 4520, 5250],
    coins: [{ line: [250, 650, 290, 6] }, { line: [880, 990, 76, 3] }, { arc: [1110, 1310, 290, 170, 4] }, { line: [1400, 1700, 290, 5] },
      { line: [2100, 2280, 290, 3] }, { arc: [2310, 2520, 290, 160, 4] }, { line: [2600, 2900, 290, 5] }, { line: [3090, 3190, 60, 3] },
      { line: [3310, 3410, 86, 3] }, { arc: [3510, 3710, 290, 160, 4] }, { line: [3920, 4020, 220, 3] }, { line: [4060, 4160, 170, 3] },
      { line: [4700, 4790, 76, 2] }, { line: [4900, 5200, 290, 5] }, { line: [5340, 5440, 66, 3] }],
    flowers: [[950, 70], [3360, 70], [4110, 120], [4745, 65], [5390, 60]],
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
  },
};

const val = v => Array.isArray(v) ? `[${v.map(val).join(", ")}]`
  : typeof v === "object" ? `{ ${Object.entries(v).map(([k, x]) => `${k}: ${val(x)}`).join(", ")} }`
  : typeof v === "string" ? `"${v}"` : String(v);
const list = (name, a, per = 1) => {
  const rows = [];
  for (let i = 0; i < a.length; i += per) rows.push("    " + a.slice(i, i + per).map(val).join(", ") + ",");
  return `  ${name}: [\n${rows.join("\n")}\n  ],`;
};

module.exports = LEVELS;
if (require.main === module) for (const [n, L] of Object.entries(LEVELS)) {
  const path = `final/level${n}.js`, nl = fs.readFileSync(path, "utf8").includes("\r\n") ? "\r\n" : "\n";
  const out = [L.head, `const LEVEL${n} = {`,
    `  ${Object.entries(ARENA).map(([k, v]) => `${k}: ${v}`).join(", ")},`,
    list("ground", L.ground, 6), list("hills", L.hills, 4), list("platforms", L.platforms),
    L.fruit ? `  fruit: ${val(L.fruit)}, // durian trees` : null, L.leaves ? `  leaves: ${val(L.leaves)}, // bouncy leaves` : null,
    list("coins", L.coins, 4), "  blocks: [],", list("flowers", L.flowers, 5), list("enemies", L.enemies),
    `  checkpoints: ${val(L.checkpoints)},`, "};", ""].filter(l => l !== null).join("\n");
  fs.writeFileSync(path, out.replace(/\n/g, nl));
  console.log(`level${n}: ${L.ground.length} ground, ${L.hills.length} hills, ${L.platforms.length} platforms, ${L.enemies.length} enemies`);
}
