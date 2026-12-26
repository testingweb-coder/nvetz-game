// Writes the courses of levels 1-4: ~13100 px of course, about a minute at a run, then the boss arena; 5 minutes on the
// clock; a flag every ~1500 px. One idea each: taught in the first half (to 5500), grown in the second.
// Then run place_blocks.js for the hit-blocks and the secret.
// Usage: node build_layouts.js && node place_blocks.js   (from character/), then open game.html?check.
// Mochi's reach (platformer.js checkLevel): full jump ~141 px up, ~253 px across flat; a leaf's fling ~200 px up.
const fs = require("fs");
const ARENA = { width: 14600, time: 300, start: 170, gate: 14450, sign: 420, arena: 13300, bossX: 14290 };

const LEVELS = {
  1: {
    exit: 2600, // the secret room's way out: a short skip past the entrance (place_blocks.js)
    hidden: [3510, 4920, 10240], // hidden blocks by hand: the first holds the 1UP, the others a coin (audit_levels.js: none by a hill's or platform's edge)
    rows: [[470, "cPc"], [1880, "cO"], [2380, "CPcO"], [4232, "P"], [5160, "CoC"],
      [5850, "cPcO"], [7250, "oPo"], [9650, "CPcOoc"], [11424, "P"], [12600, "CoCO"]], // hit-block rows by hand: [x, pattern] (place_blocks.js); 120+ px clear of pit edges, 60+ of hills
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
    ground: [[0, 1100], [1230, 2100], [2250, 3300], [3460, 4400], [4700, 5500],
      [5660, 6700], [6860, 7700], [8240, 9300], [9460, 10500], [10680, 11600], [11780, 13100], [13260, 14600]],
    hills: [[700, 860, 264], [1300, 1440, 264], [1440, 1580, 214], [2700, 2900, 254], [3700, 3850, 264], [3850, 4000, 214], [4000, 4150, 164],
      [6260, 6400, 264], [6400, 6540, 214], [8500, 8640, 264], [8640, 8780, 214], [8780, 9060, 164], [9060, 9180, 234], [12000, 12140, 264], [12300, 12440, 224]],
    platforms: [{ x0: 3000, x1: 3140, top: 210 }, { x0: 3200, x1: 3340, top: 150 }, { x0: 4500, x1: 4610, top: 250 },
      { x0: 6620, x1: 6760, top: 150 }, { x0: 6840, x1: 6980, top: 110 }, // the high road over the pit, off the hill
      // the wide pit: two steps and a lift between them
      { x0: 7760, x1: 7880, top: 260 }, { x0: 7930, x1: 8050, top: 230, move: { dx: 0, dy: -80, period: 2.8 } }, { x0: 8100, x1: 8200, top: 250 },
      { x0: 10800, x1: 10940, top: 210 }, { x0: 11000, x1: 11140, top: 150 }, { x0: 11200, x1: 11340, top: 100 }],
    // coins on Mochi's 48 px block grid (floor rows under the block rows), rows on a hill or platform centred on it 40 apart,
    // a Nvetz Mist in the middle slot of its row; arcs over the pits
    coins: [{ line: [398, 638, 290, 6] }, { arc: [1110, 1220, 290, 190, 3] }, { line: [1330, 1410, 230, 3] }, { line: [1470, 1550, 180, 2] },
      { line: [1808, 1952, 290, 4] }, { arc: [2110, 2240, 290, 170, 4] }, { line: [2720, 2880, 220, 5] }, { line: [3030, 3110, 176, 3] },
      { line: [3230, 3310, 116, 2] }, { arc: [3310, 3450, 290, 180, 4] }, { line: [3730, 3810, 230, 3] }, { line: [3885, 3965, 180, 3] },
      { line: [4035, 4115, 130, 3] }, { arc: [4420, 4680, 290, 190, 5] }, { line: [4800, 4992, 290, 5] }, { line: [5136, 5376, 290, 6] },
      { arc: [5510, 5650, 290, 180, 4] }, { line: [5826, 6066, 290, 6] }, { line: [6290, 6370, 230, 3] }, { line: [6430, 6510, 180, 3] },
      { line: [6650, 6730, 116, 3] }, { line: [6870, 6950, 76, 3] }, { line: [7226, 7418, 290, 5] }, { line: [7780, 7860, 226, 3] },
      { line: [7950, 8030, 116, 2] }, { line: [8530, 8610, 230, 3] }, { line: [8670, 8750, 180, 3] }, { line: [8820, 9020, 130, 6] },
      { arc: [9310, 9450, 290, 180, 4] }, { line: [9674, 9914, 290, 6] }, { line: [10290, 10434, 290, 4] }, { arc: [10510, 10670, 290, 170, 4] },
      { line: [10830, 10910, 176, 3] }, { line: [11030, 11110, 116, 3] }, { line: [11230, 11310, 66, 2] }, { arc: [11610, 11770, 290, 170, 4] },
      { line: [12030, 12110, 230, 3] }, { line: [12330, 12410, 190, 3] }, { line: [12576, 12816, 290, 6] }],
    flowers: [[1510, 180], [3270, 116], [7990, 116], [9120, 170], [11270, 66]],
    enemies: [
      { type: "snake", x0: 450, x1: 680 },
      { type: "turtle", x0: 1620, x1: 1760 }, // kick its shell right: it rolls through the snakes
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
      { type: "snake", x0: 5760, x1: 6200 },
      { type: "bee", from: [6560, 250], to: [6820, 210] },
      { type: "turtle", x0: 6980, x1: 7120 }, // the bowling alley: its shell takes both snakes
      { type: "snake", x0: 7200, x1: 7400 },
      { type: "snake", x0: 7430, x1: 7660 },
      { type: "bee", from: [7820, 150], to: [8180, 190] },
      { type: "squirrel", x: 8420 },
      { type: "snake", x0: 8800, x1: 9040, top: 164 },
      { type: "turtle", x0: 9620, x1: 9900 },
      { type: "bee", from: [9960, 200], to: [10200, 160] },
      { type: "squirrel", x: 10150 },
      { type: "snake", x0: 10260, x1: 10470 },
      { type: "snake", x0: 10780, x1: 11150 },
      { type: "bee", from: [11380, 110], to: [11560, 160] },
      { type: "squirrel", x: 11520 },
      { type: "snake", x0: 12150, x1: 12290 },
      { type: "turtle", x0: 12480, x1: 12700 },
      { type: "bee", from: [12820, 200], to: [13060, 160] },
      { type: "snake", x0: 12750, x1: 13070 },
    ],
    checkpoints: [2300, 3550, 4850, 7160, 8320, 9540, 11850, 13300],
  },
  2: {
    exit: 2120, // the secret room's way out: a short skip past the entrance (place_blocks.js)
    hidden: [2430, 3620, 10040], // hidden blocks by hand: the first holds the 1UP, the others a coin (audit_levels.js: none by a hill's or platform's edge)
    rows: [[500, "cPc"], [1550, "oPo"], [1900, "cOc"], [4190, "O"], [5020, "CPcO"],
      [6220, "cPc"], [8400, "cOc"], [10290, "CPcO"], [12420, "oPoO"]], // hit-block rows by hand: [x, pattern] (place_blocks.js); 120+ px clear of pit edges, 60+ of hills
    head: `// Level 2, Kampung Orchard: data only (platformer.js builds it), the same fields as level1.js (see there).
// Roosters and falling fruit (phase E): under each fruit tree (fruit: x) a durian drops again and again while Mochi is
// near, its shadow showing first; roosters charge, ducklings and turkeys walk, turtles give shells. Pits 160-180.
// Written by build_layouts.js; blocks and secret by place_blocks.js.`,
    ground: [[0, 1000], [1160, 2200], [2380, 3400], [3580, 4500], [4680, 5500],
      [5680, 6700], [6880, 8000], [8180, 8900], [9440, 10640], [10820, 11700], [11880, 13100], [13260, 14600]],
    hills: [[780, 930, 254], [2950, 3100, 264], [3800, 3960, 254], [3960, 4100, 204],
      [7050, 7200, 264], [7200, 7350, 214], [7350, 7600, 164], [7600, 7750, 224], [10960, 11100, 254], [11100, 11240, 204]], // the terraces
    platforms: [{ x0: 2560, x1: 2700, top: 210 }, { x0: 2760, x1: 2900, top: 160 },
      { x0: 8960, x1: 9080, top: 260 }, { x0: 9130, x1: 9250, top: 220, move: { dx: 0, dy: -80, period: 2.8 } }, { x0: 9300, x1: 9400, top: 250 },
      { x0: 11310, x1: 11450, top: 150 }, { x0: 11520, x1: 11660, top: 100 }],
    fruit: [1450, 1800, 2650, 3250, 4300, 4950, 5300, 5900, 6100, 6450, 7860, 8310, 8640, 9680, 9920, 10160, 12080, 12320, 12740],
    // coins on Mochi's 48 px block grid (floor rows under the block rows), rows on a hill or platform centred on it 40 apart,
    // a Nvetz Mist in the middle slot of its row; arcs over the pits
    coins: [{ line: [380, 620, 290, 6] }, { line: [815, 895, 220, 2] }, { arc: [1010, 1150, 290, 180, 4] }, { line: [1430, 1670, 290, 6] },
      { line: [1924, 2020, 290, 3] }, { arc: [2210, 2370, 290, 170, 4] }, { line: [2590, 2670, 176, 3] },
      { line: [2790, 2870, 126, 2] }, { line: [2985, 3065, 230, 3] }, { arc: [3410, 3570, 290, 170, 4] }, { line: [3820, 3940, 220, 4] },
      { line: [3990, 4070, 170, 3] }, { line: [4166, 4406, 290, 6] }, { arc: [4510, 4670, 290, 170, 4] }, { line: [4756, 4948, 290, 5] },
      { arc: [5510, 5670, 290, 170, 4] }, { line: [5780, 6020, 290, 6] }, { line: [6196, 6388, 290, 5] }, { arc: [6710, 6870, 290, 170, 4] },
      { line: [7085, 7165, 230, 3] }, { line: [7235, 7315, 180, 3] }, { line: [7390, 7560, 130, 4] }, { line: [7635, 7715, 190, 3] },
      { arc: [8010, 8170, 290, 170, 4] }, { line: [8376, 8568, 290, 5] }, { line: [8980, 9060, 226, 3] }, { line: [9150, 9230, 106, 2] },
      { line: [9620, 9980, 290, 7] }, { line: [10266, 10506, 290, 6] }, { arc: [10650, 10810, 290, 170, 4] }, { line: [10990, 11070, 220, 3] },
      { line: [11130, 11210, 170, 3] }, { line: [11340, 11420, 116, 3] }, { line: [11550, 11630, 66, 2] }, { arc: [11710, 11870, 290, 170, 4] },
      { line: [12396, 12636, 290, 6] }, { line: [12800, 12944, 290, 4] }],
    flowers: [[855, 220], [2830, 126], [7475, 90], [9190, 106], [11590, 66]],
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
      { type: "duckling", x0: 5760, x1: 6060 },
      { type: "rooster", x: 6540 },
      { type: "duckling", x0: 6920, x1: 7040 },
      { type: "turkey", x0: 7370, x1: 7580, top: 164 },
      { type: "rooster", x: 7900 },
      { type: "duckling", x0: 8300, x1: 8560 },
      { type: "rooster", x: 8780 },
      { type: "duckling", x0: 9600, x1: 9880 },
      { type: "turtle", x0: 9950, x1: 10250 }, // its shell clears the turkey under the blocks
      { type: "turkey", x0: 10300, x1: 10600 },
      { type: "rooster", x: 11340 },
      { type: "duckling", x0: 11950, x1: 12250 },
      { type: "turkey", x0: 12350, x1: 12650 },
      { type: "rooster", x: 12900 },
    ],
    checkpoints: [2450, 3650, 4750, 6930, 8230, 9500, 11930, 13300],
  },
  3: {
    exit: 3060, // the secret room's way out: a short skip past the entrance (place_blocks.js)
    hidden: [5350, 4720, 9480], // hidden blocks by hand: the first holds the 1UP, the others a coin (audit_levels.js: none by a hill's or platform's edge)
    rows: [[500, "CPcOoc"], [1570, "P"], [2960, "cPc"], [3420, "O"],
      [5880, "cPc"], [7570, "oPo"], [9080, "CPcO"], [11020, "O"], [12180, "CoC"], [12640, "P"]], // hit-block rows by hand: [x, pattern] (place_blocks.js); 120+ px clear of pit edges, 60+ of hills
    head: `// Level 3, Kampung Beach: data only (platformer.js builds it), the same fields as level1.js (see there).
// Moving platforms over the sea (phase E): four wide stretches of water, crossed on sliding and rising platforms;
// crabs scuttle, turtles give shells, seagulls fly over the water.
// Written by build_layouts.js; blocks and secret by place_blocks.js.`,
    ground: [[0, 1000], [1420, 2200], [2800, 3600], [4300, 4900], [5250, 5500],
      [5660, 6300], [7000, 7900], [8900, 9700], [10300, 11200], [11900, 13100], [13260, 14600]],
    hills: [[1700, 1860, 254], [3200, 3340, 264], [4500, 4640, 254],
      [7200, 7340, 264], [7340, 7480, 214], [10500, 10640, 264], [10640, 10780, 214], [10780, 10920, 164]],
    platforms: [
      { x0: 1060, x1: 1190, top: 270, move: { dx: 150, dy: 0, period: 2.8 } },
      { x0: 2280, x1: 2410, top: 250, move: { dx: 0, dy: -80, period: 2.4 } },
      { x0: 2500, x1: 2630, top: 220, move: { dx: 100, dy: 0, period: 2.6 } },
      { x0: 3680, x1: 3800, top: 240 },
      { x0: 3880, x1: 4010, top: 200, move: { dx: 140, dy: 0, period: 3 } },
      { x0: 4980, x1: 5110, top: 280, move: { dx: 0, dy: -110, period: 3 } },
      { x0: 6360, x1: 6490, top: 270, move: { dx: 140, dy: 0, period: 2.8 } },
      { x0: 6710, x1: 6840, top: 260, move: { dx: 0, dy: -100, period: 2.6 } },
      // the long crossing: a lift, a slide, a rest, a lift
      { x0: 7970, x1: 8100, top: 260, move: { dx: 0, dy: -80, period: 2.4 } },
      { x0: 8180, x1: 8310, top: 200, move: { dx: 130, dy: 0, period: 3 } },
      { x0: 8520, x1: 8640, top: 230 },
      { x0: 8710, x1: 8840, top: 270, move: { dx: 0, dy: -100, period: 2.6 } },
      { x0: 9770, x1: 9880, top: 240 },
      { x0: 9950, x1: 10080, top: 190, move: { dx: 150, dy: 0, period: 3 } },
      { x0: 11260, x1: 11390, top: 280, move: { dx: 0, dy: -110, period: 3 } },
      { x0: 11470, x1: 11600, top: 180, move: { dx: 150, dy: 0, period: 2.8 } },
    ],
    // coins on Mochi's 48 px block grid (floor rows under the block rows), rows on a hill or platform centred on it 40 apart,
    // a Nvetz Mist in the middle slot of its row; arcs over the pits. A moving platform's row sits over the middle of its
    // path, above the highest it rises (audit_levels.js)
    coins: [{ line: [524, 764, 290, 6] }, { line: [1160, 1240, 236, 3] }, { arc: [1300, 1400, 236, 170, 3] }, { line: [1450, 1642, 290, 5] },
      { line: [1720, 1840, 220, 4] }, { line: [2305, 2385, 136, 3] }, { line: [2575, 2655, 186, 3] },
      { line: [2840, 2984, 290, 4] }, { line: [3230, 3310, 230, 3] }, { line: [3396, 3492, 290, 3] }, { line: [3700, 3780, 206, 3] },
      { line: [3975, 4055, 166, 2] }, { arc: [4170, 4290, 200, 140, 3] }, { line: [4354, 4450, 290, 3] }, { line: [4530, 4610, 220, 3] },
      { line: [5005, 5085, 136, 3] }, { arc: [5510, 5650, 290, 170, 4] }, { line: [5856, 6048, 290, 5] }, { line: [6455, 6535, 236, 3] },
      { line: [6735, 6815, 126, 3] }, { line: [7230, 7310, 230, 3] }, { line: [7370, 7450, 180, 3] }, { line: [7546, 7738, 290, 5] },
      { line: [7995, 8075, 146, 3] }, { line: [8270, 8350, 166, 3] }, { line: [8540, 8620, 196, 2] }, { line: [8735, 8815, 136, 3] },
      { line: [9056, 9296, 290, 6] }, { line: [9785, 9865, 206, 3] }, { line: [10050, 10130, 156, 3] }, { line: [10530, 10610, 230, 3] },
      { line: [10670, 10750, 180, 3] }, { line: [10810, 10890, 130, 2] }, { line: [10996, 11092, 290, 3] }, { line: [11285, 11365, 136, 3] },
      { line: [11570, 11650, 146, 2] }, { arc: [11800, 11890, 236, 170, 3] }, { line: [12156, 12348, 290, 5] }, { line: [12616, 12712, 290, 3] }],
    flowers: [[1300, 135], [4015, 166], [8580, 196], [10850, 130], [11610, 146]],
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
      { type: "crab", x0: 5780, x1: 6020 },
      { type: "turtle", x0: 6070, x1: 6270 },
      { type: "seagull", from: [6400, 170], to: [6750, 110] },
      { type: "crab", x0: 7040, x1: 7180 },
      { type: "crab", x0: 7510, x1: 7860 },
      { type: "seagull", from: [8000, 90], to: [8450, 130] },
      { type: "turtle", x0: 9020, x1: 9260 }, // its shell clears the crab
      { type: "crab", x0: 9320, x1: 9660 },
      { type: "seagull", from: [9800, 130], to: [10200, 100] },
      { type: "crab", x0: 10320, x1: 10480 },
      { type: "crab", x0: 10940, x1: 11170 },
      { type: "seagull", from: [11300, 100], to: [11800, 140] },
      { type: "crab", x0: 12000, x1: 12150 },
      { type: "turtle", x0: 12300, x1: 12500 },
      { type: "crab", x0: 12560, x1: 12900 },
      { type: "seagull", from: [12700, 200], to: [13050, 170] },
    ],
    checkpoints: [1500, 2860, 4400, 5710, 7060, 8960, 10360, 11960, 13300],
  },
  4: {
    exit: 3300, // the secret room's way out: a short skip past the entrance (place_blocks.js)
    hidden: [5050, 4320, 12180], // hidden blocks by hand: the first holds the 1UP, the others a coin
    rows: [[450, "CPcO"], [1480, "oPo"], [2690, "CoCO"],
      [5900, "oPo"], [7480, "cPc"], [9980, "CPcO"], [11850, "CoCO"], [12824, "P"]], // hit-block rows by hand: [x, pattern] (place_blocks.js); 120+ px clear of pit edges, 60+ of hills
    head: `// Level 4, Rainforest: data only (platformer.js builds it), the same fields as level1.js (see there).
// Bouncy leaves (phase E, leaves: x): landing on one flings Mochi ~200 px up (jump held) to the high branches; the
// tree wall at 1900 is crossed only that way, and its top hides the secret stump. Pits 220-240; pangolin (walks,
// curls into a shell), monkey (hops at Mochi), hornbill (flies over the paths and the gaps).
// Written by build_layouts.js; blocks and secret by place_blocks.js.`,
    ground: [[0, 1100], [1320, 2300], [2530, 3500], [3720, 4600], [4840, 5500],
      [5720, 6600], [6840, 7800], [8340, 9000], [9240, 10300], [10540, 11400], [11620, 13100], [13260, 14600]],
    hills: [[1900, 2060, 164], [3900, 4040, 254], [4040, 4180, 204],
      [7200, 7360, 164], [9450, 9590, 254], [9590, 9730, 204], [9730, 9870, 154], [10820, 10980, 164]], // 7200, 10820: tree walls, over them by leaf
    platforms: [{ x0: 860, x1: 1010, top: 110 }, { x0: 3070, x1: 3210, top: 90 }, { x0: 3290, x1: 3430, top: 120 },
      { x0: 4680, x1: 4810, top: 110 }, { x0: 5320, x1: 5460, top: 100 },
      { x0: 6330, x1: 6470, top: 110 }, { x0: 6560, x1: 6700, top: 90 }, { x0: 7860, x1: 7990, top: 240 }, { x0: 8060, x1: 8190, top: 180 },
      { x0: 8560, x1: 8700, top: 110 }, { x0: 8790, x1: 8930, top: 80 }, { x0: 11140, x1: 11280, top: 100 }, { x0: 12380, x1: 12520, top: 110 }, { x0: 12600, x1: 12740, top: 90 }],
    leaves: [800, 1780, 3000, 4520, 5250, 6250, 7080, 8480, 10700, 11060, 12300],
    coins: [{ line: [250, 650, 290, 6] }, { line: [895, 975, 76, 2] }, { arc: [1110, 1310, 290, 170, 4] }, { line: [1400, 1700, 290, 5] },
      { line: [2100, 2280, 290, 3] }, { arc: [2310, 2520, 290, 160, 4] }, { line: [2600, 2900, 290, 5] }, { line: [3090, 3190, 60, 3] },
      { line: [3320, 3400, 86, 3] }, { arc: [3510, 3710, 290, 160, 4] }, { line: [3920, 4020, 220, 3] }, { line: [4060, 4160, 170, 3] },
      { line: [4705, 4785, 76, 3] }, { line: [4900, 5200, 290, 5] }, { line: [5350, 5430, 66, 3] }, { arc: [5510, 5710, 290, 170, 4] },
      { line: [5876, 6068, 290, 5] }, { line: [6360, 6440, 76, 3] }, { line: [6590, 6670, 56, 2] }, { line: [6900, 7020, 290, 4] },
      { line: [7240, 7320, 130, 3] }, { line: [7456, 7648, 290, 5] }, { line: [7885, 7965, 206, 3] }, { line: [8085, 8165, 146, 3] },
      { line: [8590, 8670, 76, 3] }, { line: [8820, 8900, 46, 2] }, { arc: [9010, 9230, 290, 160, 4] }, { line: [9480, 9560, 220, 3] },
      { line: [9620, 9700, 170, 3] }, { line: [9760, 9840, 120, 3] }, { line: [9956, 10196, 290, 6] }, { arc: [10310, 10530, 290, 160, 4] },
      { line: [10860, 10940, 130, 3] }, { line: [11170, 11250, 66, 2] }, { arc: [11410, 11610, 290, 160, 4] }, { line: [11826, 12066, 290, 6] },
      { line: [12410, 12490, 76, 3] }, { line: [12630, 12710, 56, 3] }],
    flowers: [[935, 76], [4110, 120], [6630, 56], [8860, 46], [11210, 66]],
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
      { type: "pangolin", x0: 5830, x1: 6120 },
      { type: "monkey", x: 6480 },
      { type: "hornbill", from: [6620, 210], to: [6820, 170] },
      { type: "pangolin", x0: 7410, x1: 7740 },
      { type: "hornbill", from: [7830, 130], to: [8300, 100] },
      { type: "pangolin", x0: 8580, x1: 8950 },
      { type: "hornbill", from: [9020, 200], to: [9220, 160] },
      { type: "monkey", x: 9920 },
      { type: "pangolin", x0: 9960, x1: 10240 },
      { type: "hornbill", from: [10330, 180], to: [10520, 210] },
      { type: "monkey", x: 11200 },
      { type: "pangolin", x0: 11160, x1: 11380 },
      { type: "pangolin", x0: 11760, x1: 12060 }, // curled up and kicked, it clears the way to the monkey
      { type: "monkey", x: 12120 },
      { type: "pangolin", x0: 12420, x1: 12760 },
      { type: "hornbill", from: [12760, 150], to: [13060, 190] },
    ],
    checkpoints: [1400, 2600, 4250, 5780, 6900, 9300, 11680, 13300],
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
