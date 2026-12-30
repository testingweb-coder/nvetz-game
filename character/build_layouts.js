// Writes the courses of levels 1-5: level 1 has ~13100 px of course, about a minute at a run, then the boss arena, and 5
// minutes on the clock; each next level is 3000 px longer (far) with a minute more. One idea each: taught in the first half (to 5500), grown in the second. Each level is fuller and harder than the
// one before: more monsters, more that chase, more to climb, fewer flags (audit_levels.js checks it).
// Then run place_blocks.js for the hit-blocks and the secret.
// Usage: node build_layouts.js && node place_blocks.js   (from character/), then open game.html?check.
// Mochi's reach (platformer.js checkLevel): full jump ~141 px up, ~253 px across flat; a leaf's fling ~200 px up.
const fs = require("fs");
const ARENA = { width: 14600, time: 300, start: 170, gate: 14450, sign: 420, arena: 13300, bossX: 14290 }; // level 1's; a level's `far` moves its end on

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
// The basics (phase E), the easiest level: short pits, hill steps, platforms that stand still, a turtle whose shell clears
// the snakes behind it; the first squirrel comes late.
// Written by build_layouts.js; blocks and secret by place_blocks.js.`,
    ground: [[0, 1100], [1230, 2100], [2250, 3300], [3460, 4540], [4700, 5500],
      [5660, 6700], [6860, 7700], [8240, 9300], [9460, 10500], [10680, 11600], [11780, 13100], [13260, 14600]],
    hills: [[700, 860, 264], [1300, 1440, 264], [1440, 1580, 214], [2700, 2900, 254], [3700, 3850, 264], [3850, 4000, 214],
      [6260, 6400, 264], [6400, 6540, 214], [8500, 8640, 264], [8640, 8780, 214], [8780, 9060, 164], [9060, 9180, 234], [12000, 12140, 264]],
    platforms: [{ x0: 3000, x1: 3140, top: 210 }, { x0: 3200, x1: 3340, top: 150 },
      // the wide pit: three steps
      { x0: 7760, x1: 7880, top: 260 }, { x0: 7930, x1: 8050, top: 210 }, { x0: 8100, x1: 8200, top: 250 },
      { x0: 10800, x1: 10940, top: 210 }, { x0: 11000, x1: 11140, top: 150 }, { x0: 11200, x1: 11340, top: 100 }],
    // coins on Mochi's 48 px block grid (floor rows under the block rows), rows on a hill or platform centred on it 40 apart,
    // a Nvetz Mist in the middle slot of its row; arcs over the pits
    coins: [{ line: [398, 638, 290, 6] }, { arc: [1110, 1220, 290, 190, 3] }, { line: [1330, 1410, 230, 3] }, { line: [1470, 1550, 180, 2] },
      { line: [1808, 1952, 290, 4] }, { arc: [2110, 2240, 290, 170, 4] }, { line: [2720, 2880, 220, 5] }, { line: [3030, 3110, 176, 3] },
      { line: [3230, 3310, 116, 2] }, { arc: [3310, 3450, 290, 180, 4] }, { line: [3730, 3810, 230, 3] }, { line: [3885, 3965, 180, 3] },
      { arc: [4550, 4690, 290, 180, 4] }, { line: [4800, 4992, 290, 5] }, { line: [5136, 5376, 290, 6] },
      { arc: [5510, 5650, 290, 180, 4] }, { line: [5826, 6066, 290, 6] }, { line: [6290, 6370, 230, 3] }, { line: [6430, 6510, 180, 3] },
      { line: [7226, 7418, 290, 5] }, { line: [7780, 7860, 226, 3] },
      { line: [7950, 8030, 176, 2] }, { line: [8530, 8610, 230, 3] }, { line: [8670, 8750, 180, 3] }, { line: [8820, 9020, 130, 6] },
      { arc: [9310, 9450, 290, 180, 4] }, { line: [9674, 9914, 290, 6] }, { line: [10290, 10434, 290, 4] }, { arc: [10510, 10670, 290, 170, 4] },
      { line: [10830, 10910, 176, 3] }, { line: [11030, 11110, 116, 3] }, { line: [11230, 11310, 66, 2] }, { arc: [11610, 11770, 290, 170, 4] },
      { line: [12030, 12110, 230, 3] }, { line: [12576, 12816, 290, 6] }],
    flowers: [[1510, 180], [3270, 116], [7990, 176], [9120, 170], [11270, 66]],
    enemies: [
      { type: "snake", x0: 450, x1: 680 },
      { type: "turtle", x0: 1620, x1: 1860 },
      { type: "bee", from: [2350, 200], to: [2600, 150] },
      { type: "snake", x0: 4080, x1: 4400 },
      { type: "bee", from: [5290, 190], to: [5530, 140] },
      { type: "snake", x0: 5760, x1: 6200 },
      { type: "turtle", x0: 6900, x1: 7160 }, // the bowling alley: its shell takes both snakes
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
  },
  2: {
    far: 3000, time: 360,
    exit: 2120, // the secret room's way out: a short skip past the entrance (place_blocks.js)
    hidden: [2430, 3620, 10040], // hidden blocks by hand: the first holds the 1UP, the others a coin (audit_levels.js: none by a hill's or platform's edge)
    rows: [[500, "cPc"], [1550, "oPo"], [1900, "cOc"], [4190, "O"], [5020, "CPcO"],
      [6220, "cPc"], [8400, "cOc"], [10290, "CPcO"], [12420, "oPoO"], [13440, "CPcO"], [14800, "cOc"]], // hit-block rows by hand: [x, pattern] (place_blocks.js); 120+ px clear of pit edges, 60+ of hills
    head: `// Level 2, Kampung Orchard: data only (platformer.js builds it), the same fields as level1.js (see there).
// Roosters and falling fruit (phase E): under each fruit tree (fruit: x) a durian drops again and again while Mochi is
// near, its shadow showing first; roosters charge, ducklings and turkeys walk, turtles give shells, bees fly over the
// pits and the terraces. Pits 160-180.
// Written by build_layouts.js; blocks and secret by place_blocks.js.`,
    ground: [[0, 1000], [1160, 2200], [2380, 3400], [3580, 4500], [4680, 5500],
      [5680, 6700], [6880, 8000], [8180, 8900], [9440, 10640], [10820, 11700], [11880, 13100], [13260, 14300], [14480, 15240], [15420, 16100], [16260, 17600]],
    hills: [[780, 930, 254], [2950, 3100, 264], [3800, 3960, 254], [3960, 4100, 204], [6490, 6640, 254],
      [7050, 7200, 264], [7200, 7350, 214], [7350, 7600, 164], [7600, 7750, 224], [9790, 9930, 254], [10960, 11100, 254], [11100, 11240, 204], [12170, 12310, 254],
      [13850, 13990, 254], [13990, 14130, 204], [15560, 15700, 254], [15700, 15840, 204], [15840, 15980, 154]], // the terraces
    platforms: [{ x0: 2560, x1: 2700, top: 210 }, { x0: 2760, x1: 2900, top: 160 }, { x0: 3290, x1: 3410, top: 200 }, { x0: 3480, x1: 3600, top: 140 },
      { x0: 6665, x1: 6775, top: 185 }, { x0: 6790, x1: 6890, top: 130 }, // the high road over the pit, off the terrace
      { x0: 8960, x1: 9080, top: 260 }, { x0: 9130, x1: 9250, top: 220, move: { dx: 0, dy: -80, period: 2.8 } }, { x0: 9300, x1: 9400, top: 250 },
      { x0: 11310, x1: 11450, top: 150 }, { x0: 11520, x1: 11660, top: 100 }, { x0: 12840, x1: 12980, top: 205 },
      { x0: 14200, x1: 14320, top: 150 }, { x0: 14400, x1: 14520, top: 110 }],
    fruit: [1450, 1800, 2650, 3250, 4300, 4950, 5300, 5900, 6100, 6450, 7860, 8310, 8640, 9680, 9975, 10160, 12080, 12350, 12740, 13720, 14700, 15030],
    // coins on Mochi's 48 px block grid (floor rows under the block rows), rows on a hill or platform centred on it 40 apart,
    // a Nvetz Mist in the middle slot of its row; arcs over the pits
    coins: [{ line: [380, 620, 290, 6] }, { line: [815, 895, 220, 2] }, { arc: [1010, 1150, 290, 180, 4] }, { line: [1430, 1670, 290, 6] },
      { line: [1924, 2020, 290, 3] }, { arc: [2210, 2370, 290, 170, 4] }, { line: [2590, 2670, 176, 3] },
      { line: [2790, 2870, 126, 3] }, { line: [2985, 3065, 230, 3] }, { line: [3310, 3390, 166, 3] }, { line: [3510, 3570, 106, 2] }, { arc: [3410, 3570, 290, 210, 4] }, { line: [3820, 3940, 220, 4] },
      { line: [3990, 4070, 170, 3] }, { line: [4166, 4406, 290, 6] }, { arc: [4510, 4670, 290, 170, 4] }, { line: [4756, 4948, 290, 5] },
      { arc: [5510, 5670, 290, 170, 4] }, { line: [5780, 6020, 290, 6] }, { line: [6196, 6388, 290, 5] }, { line: [6525, 6605, 220, 3] }, { line: [6685, 6755, 151, 3] }, { line: [6805, 6875, 96, 3] }, { arc: [6710, 6870, 290, 245, 3] },
      { line: [7085, 7165, 230, 3] }, { line: [7235, 7315, 180, 3] }, { line: [7390, 7560, 130, 4] }, { line: [7635, 7715, 190, 3] },
      { arc: [8010, 8170, 290, 170, 4] }, { line: [8376, 8568, 290, 5] }, { line: [8980, 9060, 226, 3] }, { line: [9150, 9230, 106, 2] },
      { line: [9600, 9696, 290, 3] }, { line: [9820, 9900, 220, 3] }, { line: [9984, 10128, 290, 4] }, { line: [10266, 10506, 290, 6] }, { arc: [10650, 10810, 290, 170, 4] }, { line: [10990, 11070, 220, 3] },
      { line: [11130, 11210, 170, 3] }, { line: [11340, 11420, 116, 3] }, { line: [11550, 11630, 66, 2] }, { arc: [11710, 11870, 290, 170, 4] },
      { line: [12200, 12280, 220, 3] }, { line: [12396, 12636, 290, 6] }, { line: [12870, 12950, 171, 3] },
      { arc: [13110, 13250, 290, 180, 4] }, { line: [13416, 13656, 290, 6] }, { line: [13880, 13960, 220, 3] }, { line: [14020, 14100, 170, 3] }, { line: [14220, 14300, 116, 3] },
      { line: [14420, 14500, 76, 3] }, { arc: [14310, 14470, 290, 170, 4] }, { line: [14776, 14968, 290, 5] }, { arc: [15250, 15410, 290, 170, 4] },
      { line: [15590, 15670, 220, 3] }, { line: [15730, 15810, 170, 3] }, { line: [15870, 15950, 120, 2] }],
    flowers: [[855, 220], [7475, 90], [9190, 106], [11590, 66], [15910, 120]],
    enemies: [
      { type: "duckling", x0: 380, x1: 700 },
      { type: "duckling", x0: 1250, x1: 1500 },
      { type: "rooster", x: 1950 },
      { type: "bee", from: [2180, 200], to: [2420, 150] },
      { type: "turtle", x0: 3120, x1: 3380 },
      { type: "duckling", x0: 4130, x1: 4420 },
      { type: "bee", from: [5240, 200], to: [5490, 150] },
      { type: "duckling", x0: 5760, x1: 6060 },
      { type: "turkey", x0: 7370, x1: 7580, top: 164 },
      { type: "duckling", x0: 7775, x1: 7975 },
      { type: "rooster", x: 8780 },
      { type: "bee", from: [9020, 150], to: [9380, 190] },
      { type: "turtle", x0: 9970, x1: 10250 }, // its shell clears the turkey under the blocks
      { type: "turkey", x0: 10300, x1: 10600 },
      { type: "rooster", x: 11340 },
      { type: "bee", from: [11690, 110], to: [11930, 170] },
      { type: "turkey", x0: 12350, x1: 12650 },
      { type: "bee", from: [12640, 190], to: [12900, 130] },
      { type: "rooster", x: 13760 },
      { type: "bee", from: [14230, 230], to: [14470, 190] },
      { type: "turtle", x0: 14990, x1: 15210 },
      { type: "rooster", x: 15770, top: 204 },
    ],
    checkpoints: [2450, 4750, 6930, 8230, 9500, 11930, 13300, 14540, 16300],
  },
  3: {
    far: 6000, time: 420,
    exit: 3060, // the secret room's way out: a short skip past the entrance (place_blocks.js)
    hidden: [5350, 4720, 9480, 16300], // hidden blocks by hand: the first holds the 1UP, the others a coin (audit_levels.js: none by a hill's or platform's edge)
    rows: [[500, "CPcOoc"], [1570, "P"], [2960, "cPc"], [3420, "O"],
      [5880, "cPc"], [7570, "oPo"], [9080, "CPcO"], [11020, "O"], [12180, "CoC"], [12640, "P"],
      [13440, "CPcO"], [14720, "cPc"], [17620, "CoC"], [18680, "P"]], // hit-block rows by hand: [x, pattern] (place_blocks.js); 120+ px clear of pit edges, 60+ of hills
    head: `// Level 3, Kampung Beach: data only (platformer.js builds it), the same fields as level1.js (see there).
// Moving platforms over the sea (phase E): four wide stretches of water, crossed on sliding and rising platforms;
// crabs scuttle, turtles give shells, seagulls fly over the water, seahorses hop at Mochi on their tails.
// Written by build_layouts.js; blocks and secret by place_blocks.js.`,
    ground: [[0, 1000], [1420, 2200], [2800, 3600], [4300, 4900], [5250, 5500],
      [5660, 6300], [7000, 7900], [8900, 9700], [10300, 11200], [11900, 13100], [13260, 14000], [14600, 15400], [16100, 16500], [17400, 18200], [18550, 19100], [19260, 20600]],
    hills: [[1700, 1860, 254], [3200, 3340, 264], [4500, 4640, 254],
      [7200, 7340, 264], [7340, 7480, 214], [10500, 10640, 264], [10640, 10780, 214], [10780, 10920, 164], [12420, 12560, 254],
      [14960, 15100, 264], [15100, 15240, 214], [17880, 18020, 254], [18840, 18980, 254]],
    platforms: [
      { x0: 1060, x1: 1190, top: 270, move: { dx: 150, dy: 0, period: 2.8 } },
      { x0: 2280, x1: 2410, top: 250, move: { dx: 0, dy: -80, period: 2.4 } },
      { x0: 2500, x1: 2630, top: 220, move: { dx: 100, dy: 0, period: 2.6 } },
      { x0: 3680, x1: 3800, top: 240 },
      { x0: 3880, x1: 4010, top: 200, move: { dx: 140, dy: 0, period: 3 } },
      { x0: 4980, x1: 5110, top: 280, move: { dx: 0, dy: -110, period: 3 } },
      { x0: 6110, x1: 6240, top: 195 },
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
      { x0: 12800, x1: 12930, top: 205 },
      { x0: 14080, x1: 14210, top: 250, move: { dx: 0, dy: -80, period: 2.4 } },
      { x0: 14300, x1: 14430, top: 220, move: { dx: 100, dy: 0, period: 2.6 } },
      { x0: 15470, x1: 15600, top: 260, move: { dx: 120, dy: 0, period: 2.8 } },
      { x0: 15800, x1: 15920, top: 200 },
      { x0: 16570, x1: 16700, top: 270, move: { dx: 0, dy: -100, period: 2.6 } },
      { x0: 16780, x1: 16910, top: 190, move: { dx: 130, dy: 0, period: 3 } },
      { x0: 17110, x1: 17230, top: 230 },
      { x0: 18310, x1: 18440, top: 280, move: { dx: 0, dy: -110, period: 3 } },
    ],
    // coins on Mochi's 48 px block grid (floor rows under the block rows), rows on a hill or platform centred on it 40 apart,
    // a Nvetz Mist in the middle slot of its row; arcs over the pits. A moving platform's row sits over the middle of its
    // path, above the highest it rises (audit_levels.js)
    coins: [{ line: [524, 764, 290, 6] }, { line: [1160, 1240, 236, 3] }, { arc: [1300, 1400, 236, 170, 3] }, { line: [1450, 1642, 290, 5] },
      { line: [1720, 1840, 220, 4] }, { line: [2305, 2385, 136, 3] }, { line: [2575, 2655, 186, 3] },
      { line: [2840, 2984, 290, 4] }, { line: [3230, 3310, 230, 3] }, { line: [3396, 3492, 290, 3] }, { line: [3700, 3780, 206, 3] },
      { line: [3975, 4055, 166, 3] }, { arc: [4170, 4290, 200, 140, 3] }, { line: [4354, 4450, 290, 3] }, { line: [4530, 4610, 220, 3] },
      { line: [5005, 5085, 136, 3] }, { line: [5303, 5447, 290, 4] }, { arc: [5510, 5650, 290, 170, 4] }, { line: [5856, 6048, 290, 5] }, { line: [6135, 6215, 161, 3] }, { line: [6096, 6240, 290, 4] }, { line: [6455, 6535, 236, 3] },
      { line: [6735, 6815, 126, 3] }, { line: [7230, 7310, 230, 3] }, { line: [7370, 7450, 180, 3] }, { line: [7546, 7738, 290, 5] },
      { line: [7995, 8075, 146, 3] }, { line: [8270, 8350, 166, 3] }, { line: [8540, 8620, 196, 2] }, { line: [8735, 8815, 136, 3] },
      { line: [9056, 9296, 290, 6] }, { line: [9785, 9865, 206, 3] }, { line: [10050, 10130, 156, 3] }, { line: [10530, 10610, 230, 3] },
      { line: [10670, 10750, 180, 3] }, { line: [10810, 10890, 130, 2] }, { line: [10996, 11092, 290, 3] }, { line: [11285, 11365, 136, 3] },
      { line: [11570, 11650, 146, 3] }, { arc: [11800, 11890, 236, 170, 3] }, { line: [12156, 12348, 290, 5] }, { line: [12450, 12530, 220, 3] }, { line: [12616, 12712, 290, 3] }, { line: [12825, 12905, 171, 3] },
      { arc: [13110, 13250, 290, 180, 4] }, { line: [13416, 13656, 290, 6] }, { line: [14105, 14185, 136, 3] }, { line: [14375, 14455, 186, 3] }, { line: [14696, 14888, 290, 5] },
      { line: [14990, 15070, 230, 3] }, { line: [15130, 15210, 180, 3] }, { line: [15555, 15635, 226, 3] }, { line: [15820, 15900, 166, 2] },
      { arc: [15950, 16070, 200, 140, 3] }, { line: [16216, 16360, 290, 4] }, { line: [16595, 16675, 136, 3] }, { line: [16870, 16950, 156, 3] },
      { line: [17130, 17210, 196, 2] }, { line: [17596, 17788, 290, 5] }, { line: [17910, 17990, 220, 3] }, { line: [18335, 18415, 136, 3] },
      { line: [18656, 18752, 290, 3] }, { line: [18870, 18950, 220, 3] }],
    flowers: [[1300, 135], [8580, 196], [10850, 130], [15860, 166], [17170, 196]],
    enemies: [
      { type: "crab", x0: 400, x1: 700 },
      { type: "seahorse", x: 880 },
      { type: "seahorse", x: 1780, top: 254 },
      { type: "turtle", x0: 1880, x1: 2180 },
      { type: "crab", x0: 2850, x1: 3180 },
      { type: "seagull", from: [3700, 170], to: [4100, 140] },
      { type: "turtle", x0: 4660, x1: 4880 },
      { type: "seagull", from: [5000, 220], to: [5250, 180] },
      { type: "crab", x0: 5780, x1: 6020 },
      { type: "seagull", from: [6400, 170], to: [6750, 110] },
      { type: "seahorse", x: 7410, top: 214 },
      { type: "crab", x0: 7510, x1: 7860 },
      { type: "seagull", from: [8000, 90], to: [8450, 130] },
      { type: "turtle", x0: 9020, x1: 9260 },
      { type: "seahorse", x: 9580 },
      { type: "seagull", from: [10430, 190], to: [10710, 110] },
      { type: "crab", x0: 10940, x1: 11170 },
      { type: "seagull", from: [11300, 100], to: [11800, 140] },
      { type: "seahorse", x: 12490, top: 254 },
      { type: "turtle", x0: 12600, x1: 12830 },
      { type: "crab", x0: 13440, x1: 13700 },
      { type: "seahorse", x: 13850 },
      { type: "crab", x0: 14720, x1: 14925 },
      { type: "seahorse", x: 15170, top: 214 },
      { type: "seagull", from: [15450, 170], to: [15850, 130] },
      { type: "crab", x0: 16230, x1: 16470 },
      { type: "seagull", from: [17050, 150], to: [17350, 190] },
      { type: "turtle", x0: 17560, x1: 17800 },
      { type: "seahorse", x: 17950, top: 254 },
      { type: "crab", x0: 18600, x1: 18800 },
    ],
    checkpoints: [1500, 4400, 7060, 8960, 10360, 11960, 14650, 16150, 17460, 19300],
  },
  4: {
    far: 9000, time: 480,
    exit: 3300, // the secret room's way out: a short skip past the entrance (place_blocks.js)
    hidden: [5050, 4320, 12180, 21340], // hidden blocks by hand: the first holds the 1UP, the others a coin
    rows: [[450, "CPcO"], [1480, "oPo"], [2690, "CoCO"],
      [5900, "oPo"], [7480, "cPc"], [9980, "CPcO"], [11850, "CoCO"], [12824, "P"],
      [13480, "oPo"], [14990, "CPc"], [17080, "CPcO"], [19760, "CoCO"], [21480, "cPcO"]], // hit-block rows by hand: [x, pattern] (place_blocks.js); 120+ px clear of pit edges, 60+ of hills
    head: `// Level 4, Rainforest: data only (platformer.js builds it), the same fields as level1.js (see there).
// Bouncy leaves (phase E, leaves: x): landing on one flings Mochi ~200 px up (jump held) to the high branches; the
// tree wall at 1900 is crossed only that way, and its top hides the secret stump. Pits 220-240; pangolin (walks,
// curls into a shell), monkey (hops at Mochi), hornbill (flies over the gaps, swoops along the paths). The
// hardest level: the most monsters, sliding high roads over the pits, the fewest flags.
// Written by build_layouts.js; blocks and secret by place_blocks.js.`,
    ground: [[0, 1100], [1320, 2300], [2530, 3500], [3720, 4600], [4840, 5500],
      [5720, 6600], [6840, 7800], [8340, 9000], [9240, 10300], [10540, 11400], [11620, 13100], [13260, 14200], [14430, 15300], [15840, 16700], [16940, 17900], [18130, 18900], [19600, 20500], [20740, 22100], [22260, 23600]],
    hills: [[1900, 2060, 164], [3900, 4040, 254], [4040, 4180, 204],
      [7200, 7360, 164], [9450, 9590, 254], [9590, 9730, 204], [9730, 9870, 154], [10820, 10980, 164],
      [14740, 14900, 164], [16050, 16190, 254], [16190, 16330, 204], [16330, 16470, 154], [18480, 18640, 164], [20980, 21120, 254], [21120, 21260, 204]], // 7200, 10820, 14740, 18480: tree walls, over them by leaf
    platforms: [{ x0: 860, x1: 1010, top: 110 }, { x0: 1090, x1: 1200, top: 150 }, { x0: 3070, x1: 3210, top: 90 }, { x0: 3290, x1: 3430, top: 120 }, { x0: 3500, x1: 3610, top: 150, move: { dx: 80, dy: 0, period: 2.8 } },
      { x0: 4680, x1: 4810, top: 110 }, { x0: 5320, x1: 5460, top: 100 }, { x0: 5530, x1: 5640, top: 140, move: { dx: 60, dy: 0, period: 2.6 } },
      { x0: 6330, x1: 6470, top: 110 }, { x0: 6560, x1: 6700, top: 90 }, { x0: 6770, x1: 6880, top: 130 },
      // the wide pit: a lift and a slide
      { x0: 7860, x1: 7990, top: 240, move: { dx: 0, dy: -80, period: 2.4 } }, { x0: 8060, x1: 8190, top: 180, move: { dx: 100, dy: 0, period: 2.8 } },
      { x0: 8560, x1: 8700, top: 110 }, { x0: 8790, x1: 8930, top: 80 }, { x0: 8990, x1: 9100, top: 120, move: { dx: 80, dy: 0, period: 2.8 } },
      { x0: 11140, x1: 11280, top: 100 }, { x0: 11350, x1: 11460, top: 130, move: { dx: 90, dy: 0, period: 2.8 } }, { x0: 12380, x1: 12520, top: 110 }, { x0: 12600, x1: 12740, top: 90 },
      { x0: 13920, x1: 14060, top: 110 }, { x0: 14150, x1: 14260, top: 150, move: { dx: 90, dy: 0, period: 2.8 } },
      { x0: 15360, x1: 15490, top: 240, move: { dx: 0, dy: -80, period: 2.4 } }, { x0: 15560, x1: 15690, top: 180, move: { dx: 100, dy: 0, period: 2.8 } },
      { x0: 16560, x1: 16680, top: 110 }, { x0: 16760, x1: 16870, top: 140, move: { dx: 60, dy: 0, period: 2.6 } },
      { x0: 17540, x1: 17680, top: 90 }, { x0: 17760, x1: 17880, top: 120 }, { x0: 17950, x1: 18060, top: 150, move: { dx: 80, dy: 0, period: 2.8 } },
      { x0: 18970, x1: 19090, top: 250, move: { dx: 0, dy: -90, period: 2.4 } }, { x0: 19160, x1: 19280, top: 190, move: { dx: 180, dy: 0, period: 3.6 } },
      { x0: 20200, x1: 20340, top: 110 }, { x0: 20420, x1: 20540, top: 80 }, { x0: 20600, x1: 20710, top: 120, move: { dx: 70, dy: 0, period: 2.8 } },
      { x0: 21900, x1: 22040, top: 110 }],
    leaves: [800, 1780, 3000, 4520, 5250, 6250, 7080, 8480, 10700, 11060, 12300, 13850, 14620, 17470, 18360, 20130, 21830],
    coins: [{ line: [250, 650, 290, 6] }, { line: [895, 975, 76, 2] }, { line: [1105, 1185, 116, 3] }, { arc: [1110, 1310, 290, 240, 4] }, { line: [1400, 1700, 290, 5] },
      { line: [2100, 2280, 290, 3] }, { arc: [2310, 2520, 290, 160, 4] }, { line: [2600, 2900, 290, 5] }, { line: [3090, 3190, 60, 3] },
      { line: [3320, 3400, 86, 3] }, { line: [3555, 3635, 116, 3] }, { arc: [3510, 3710, 290, 240, 4] }, { line: [3920, 4020, 220, 3] }, { line: [4060, 4160, 170, 3] },
      { line: [4705, 4785, 76, 3] }, { line: [4900, 5200, 290, 5] }, { line: [5350, 5430, 66, 3] }, { line: [5575, 5655, 106, 3] }, { arc: [5510, 5710, 290, 240, 4] },
      { line: [5876, 6068, 290, 5] }, { line: [6360, 6440, 76, 3] }, { line: [6590, 6670, 56, 3] }, { line: [6785, 6865, 96, 3] }, { line: [6900, 7020, 290, 4] },
      { line: [7240, 7320, 130, 3] }, { line: [7456, 7648, 290, 5] }, { line: [7885, 7965, 126, 3] }, { line: [8135, 8215, 146, 3] },
      { line: [8590, 8670, 76, 3] }, { line: [8820, 8900, 46, 2] }, { line: [9045, 9125, 86, 3] }, { arc: [9010, 9230, 290, 240, 4] }, { line: [9480, 9560, 220, 3] },
      { line: [9620, 9700, 170, 3] }, { line: [9760, 9840, 120, 3] }, { line: [9956, 10196, 290, 6] }, { arc: [10310, 10530, 290, 160, 4] },
      { line: [10860, 10940, 130, 3] }, { line: [11170, 11250, 66, 3] }, { line: [11410, 11490, 96, 3] }, { arc: [11410, 11610, 290, 240, 4] }, { line: [11826, 12066, 290, 6] },
      { line: [12410, 12490, 76, 3] }, { line: [12630, 12710, 56, 3] },
      { arc: [13110, 13250, 290, 180, 4] }, { line: [13456, 13648, 290, 5] }, { line: [13950, 14030, 76, 3] }, { line: [14210, 14290, 116, 3] }, { arc: [14210, 14420, 290, 240, 4] },
      { line: [14780, 14860, 130, 3] }, { line: [14966, 15158, 290, 5] }, { line: [15385, 15465, 126, 3] }, { line: [15635, 15715, 146, 3] },
      { line: [16080, 16160, 220, 3] }, { line: [16220, 16300, 170, 3] }, { line: [16360, 16440, 120, 2] }, { line: [16580, 16660, 76, 3] },
      { line: [16805, 16885, 106, 3] }, { arc: [16710, 16930, 290, 240, 4] }, { line: [17056, 17296, 290, 6] }, { line: [17570, 17650, 56, 3] },
      { line: [17780, 17860, 86, 3] }, { line: [18005, 18085, 116, 3] }, { arc: [17910, 18120, 290, 240, 4] }, { line: [18520, 18600, 130, 3] },
      { line: [18990, 19070, 126, 3] }, { line: [19235, 19315, 156, 3] }, { line: [19736, 19976, 290, 6] }, { line: [20230, 20310, 76, 3] },
      { line: [20440, 20520, 46, 2] }, { line: [20650, 20730, 86, 3] }, { arc: [20510, 20730, 290, 240, 4] }, { line: [21010, 21090, 220, 3] },
      { line: [21150, 21230, 170, 3] }, { line: [21456, 21696, 290, 6] }, { line: [21930, 22010, 76, 3] }],
    flowers: [[935, 76], [4110, 120], [8860, 46], [16400, 120], [20480, 46]],
    enemies: [
      { type: "pangolin", x0: 300, x1: 600 },
      { type: "hornbill", from: [1095, 220], to: [1345, 170] },
      { type: "pangolin", x0: 1560, x1: 1740 },
      { type: "pangolin", x0: 2100, x1: 2290 },
      { type: "pangolin", x0: 2740, x1: 2960 },
      { type: "pangolin", x0: 3200, x1: 3480 },
      { type: "monkey", x: 3800 },
      { type: "monkey", x: 4110, top: 204 },
      { type: "pangolin", x0: 4880, x1: 5200 },
      { type: "pangolin", x0: 5290, x1: 5470 },
      { type: "pangolin", x0: 5830, x1: 6120 },
      { type: "hornbill", from: [6600, 210], to: [6850, 170] },
      { type: "hornbill", from: [7430, 180], to: [7700, 265] },
      { type: "hornbill", from: [7830, 130], to: [8300, 100] },
      { type: "monkey", x: 8900 },
      { type: "monkey", x: 9660, top: 204 },
      { type: "monkey", x: 9920 },
      { type: "monkey", x: 10900, top: 164 },
      { type: "pangolin", x0: 11160, x1: 11380 },
      { type: "pangolin", x0: 11760, x1: 12060 }, // curled up and kicked, it clears the way to the monkey
      { type: "monkey", x: 12120 },
      { type: "pangolin", x0: 12420, x1: 12760 },
      { type: "pangolin", x0: 12800, x1: 13060 },
      { type: "monkey", x: 13760 },
      { type: "hornbill", from: [14100, 200], to: [14350, 250] },
      { type: "monkey", x: 14820, top: 164 },
      { type: "hornbill", from: [15330, 130], to: [15800, 100] },
      { type: "monkey", x: 16260, top: 204 },
      { type: "pangolin", x0: 16510, x1: 16690 },
      { type: "pangolin", x0: 17000, x1: 17280 },
      { type: "monkey", x: 17340 },
      { type: "hornbill", from: [17880, 190], to: [18140, 230] },
      { type: "pangolin", x0: 18690, x1: 18870 },
      { type: "hornbill", from: [18950, 120], to: [19400, 90] },
      { type: "pangolin", x0: 19700, x1: 20000 },
      { type: "hornbill", from: [20480, 200], to: [20740, 250] },
      { type: "monkey", x: 21190, top: 204 },
      { type: "hornbill", from: [21300, 180], to: [21560, 265] },
    ],
    checkpoints: [1400, 4250, 6900, 9300, 11680, 13300, 15900, 18190, 20800, 22300],
  },
  5: {
    far: 12500, time: 540,
    exit: 4250, // the secret room's way out: a short skip past the entrance (place_blocks.js)
    hidden: [7806, 16360, 21684], // hidden blocks by hand: the first holds the 1UP, the others a coin
    rows: [[450, "CPcO"], [1520, "oPo"], [5960, "cPc"], [7476, "CoCO"], [10956, "CPcO"], [12596, "oco"],
      [14642, "cPc"], [16080, "CoCO"], [17592, "oPo"], [21284, "CoCO"], [23466, "cPcO"], [23906, "cOc"],
      [25086, "CoCO"]], // hit-block rows by hand: [x, pattern] (place_blocks.js); 120+ px clear of pit edges, 60+ of hills
    head: `// Level 5, Mangrove River: data only (platformer.js builds it), the same fields as level1.js (see there).
// The river runs under every gap. Upturned boats (platforms with sink: true) go down under Mochi's weight, about two seconds
// to the water, and come up again once left: one, then two, then rows of up to five, with lifting rafts among them and
// kingfishers over them, high where there are boats: nobody can wait on one, so a low hop is always safe. Horseshoe crab (walks, hides under its shell, which rolls when kicked), mudskipper (hops at Mochi).
// Written by build_layouts.js; blocks and secret by place_blocks.js.`,
    ground: [[0, 1100], [1320, 2400], [2820, 3720], [3950, 5110], [5750, 6760], [6996, 7956], [8786, 9886],
      [10756, 11856], [12096, 12996], [14042, 15042], [15280, 16520], [17392, 18492], [19764, 20864], [21104, 22184],
      [23246, 24246], [24486, 25600], [25760, 27100]],
    hills: [[4430, 4570, 254], [4570, 4710, 204], [8986, 9126, 254], [9126, 9266, 204], [9266, 9406, 154], [12296, 12456, 224],
      [15460, 15600, 254], [15600, 15740, 204], [15740, 15880, 154], [20024, 20164, 254], [20164, 20324, 194], [24706, 24846, 254],
      [24846, 24986, 204]],
    platforms: [{ x0: 2540, x1: 2680, top: 292, sink: true }, { x0: 5230, x1: 5370, top: 292, sink: true }, { x0: 5490, x1: 5630, top: 292, sink: true }, { x0: 6270, x1: 6410, top: 206 },
      { x0: 6480, x1: 6620, top: 146 }, { x0: 6720, x1: 6850, top: 110, move: { dx: 90, dy: 0, period: 2.8 } }, { x0: 8066, x1: 8196, top: 292, sink: true }, { x0: 8306, x1: 8436, top: 292, sink: true },
      { x0: 8546, x1: 8676, top: 292, sink: true }, { x0: 9476, x1: 9606, top: 120 }, { x0: 10006, x1: 10136, top: 292, sink: true }, { x0: 10256, x1: 10386, top: 250, move: { dx: 0, dy: -70, period: 2.6 } },
      { x0: 10506, x1: 10636, top: 292, sink: true }, { x0: 11256, x1: 11396, top: 206 }, { x0: 11456, x1: 11596, top: 146 }, { x0: 11656, x1: 11796, top: 96 },
      { x0: 13106, x1: 13230, top: 292, sink: true }, { x0: 13340, x1: 13464, top: 276, sink: true }, { x0: 13574, x1: 13698, top: 292, sink: true }, { x0: 13808, x1: 13932, top: 276, sink: true },
      { x0: 14892, x1: 15022, top: 200 }, { x0: 16645, x1: 16769, top: 292, sink: true }, { x0: 16894, x1: 17018, top: 292, sink: true }, { x0: 17143, x1: 17267, top: 250, move: { dx: 0, dy: -70, period: 2.6 } },
      { x0: 17992, x1: 18122, top: 206 }, { x0: 18182, x1: 18312, top: 146 }, { x0: 18372, x1: 18482, top: 100, move: { dx: 90, dy: 0, period: 2.8 } }, { x0: 18604, x1: 18724, top: 292, sink: true },
      { x0: 18836, x1: 18956, top: 276, sink: true }, { x0: 19068, x1: 19188, top: 292, sink: true }, { x0: 19300, x1: 19420, top: 276, sink: true }, { x0: 19532, x1: 19652, top: 292, sink: true },
      { x0: 21824, x1: 21954, top: 206 }, { x0: 22014, x1: 22144, top: 146 }, { x0: 22302, x1: 22420, top: 292, sink: true }, { x0: 22538, x1: 22656, top: 250, move: { dx: 0, dy: -70, period: 2.6 } },
      { x0: 22774, x1: 22892, top: 276, sink: true }, { x0: 23010, x1: 23128, top: 292, sink: true }],
    coins: [{ line: [250, 650, 290, 6] }, { arc: [1110, 1310, 290, 190, 4] }, { line: [1800, 2040, 290, 5] }, { line: [2565, 2655, 252, 3] }, { line: [3300, 3540, 290, 5] },
      { arc: [3730, 3940, 290, 170, 4] }, { line: [4460, 4540, 220, 3] }, { line: [4600, 4680, 170, 3] }, { line: [4820, 5020, 290, 5] }, { line: [5255, 5345, 252, 3] },
      { line: [5515, 5605, 252, 3] }, { line: [6300, 6380, 172, 3] }, { line: [6510, 6590, 112, 3] }, { arc: [6770, 6986, 290, 170, 4] }, { line: [6785, 6865, 76, 3] },
      { line: [7476, 7668, 290, 5] }, { line: [8091, 8171, 252, 3] }, { line: [8331, 8411, 252, 3] }, { line: [8571, 8651, 252, 3] }, { line: [9016, 9096, 220, 3] },
      { line: [9156, 9236, 170, 3] }, { line: [9296, 9376, 120, 3] }, { line: [9506, 9576, 86, 3] }, { line: [9526, 9766, 290, 5] }, { line: [10031, 10111, 252, 3] },
      { line: [10281, 10361, 140, 3] }, { line: [10531, 10611, 252, 3] }, { line: [11286, 11366, 172, 3] }, { line: [11486, 11566, 112, 3] }, { arc: [11866, 12086, 290, 170, 4] },
      { line: [12336, 12416, 190, 3] }, { line: [12576, 12836, 290, 5] }, { line: [13131, 13205, 252, 3] }, { line: [13365, 13439, 222, 3] }, { line: [13599, 13673, 252, 3] },
      { line: [13833, 13907, 222, 3] }, { line: [14642, 14786, 290, 4] }, { line: [14922, 14992, 166, 3] }, { arc: [15052, 15270, 290, 170, 4] }, { line: [15490, 15570, 220, 3] },
      { line: [15630, 15710, 170, 3] }, { line: [15770, 15850, 120, 3] }, { line: [16080, 16272, 290, 5] }, { line: [16670, 16744, 252, 3] }, { line: [16919, 16993, 252, 3] },
      { line: [17168, 17242, 140, 3] }, { line: [18022, 18092, 172, 3] }, { line: [18212, 18282, 112, 3] }, { line: [18422, 18502, 66, 3] }, { line: [18629, 18699, 252, 3] },
      { line: [18861, 18931, 222, 3] }, { line: [19093, 19163, 252, 3] }, { line: [19325, 19395, 222, 3] }, { line: [19557, 19627, 252, 3] }, { line: [20054, 20134, 220, 3] },
      { line: [20504, 20744, 290, 5] }, { arc: [20874, 21094, 290, 170, 4] }, { line: [21854, 21924, 172, 3] }, { line: [22044, 22114, 112, 3] }, { line: [22327, 22395, 252, 3] },
      { line: [22563, 22631, 140, 3] }, { line: [22799, 22867, 222, 3] }, { line: [23035, 23103, 252, 3] }, { line: [23846, 24106, 290, 5] }, { arc: [24256, 24476, 290, 170, 4] },
      { line: [24736, 24816, 220, 3] }, { line: [24876, 24956, 170, 3] }, { line: [25086, 25278, 290, 5] }],
    flowers: [[4570, 120], [11726, 62], [13753, 150], [20244, 158], [24916, 118]],
    enemies: [
      { type: "horseshoe", x0: 660, x1: 960 },
      { type: "horseshoe", x0: 1720, x1: 1960 },
      { type: "mudskipper", x: 2180 },
      { type: "horseshoe", x0: 3260, x1: 3600 },
      { type: "kingfisher", from: [3690, 210], to: [3990, 170] },
      { type: "mudskipper", x: 4640, top: 204 },
      { type: "horseshoe", x0: 4780, x1: 5050 },
      { type: "kingfisher", from: [5130, 60], to: [5730, 35] },
      { type: "mudskipper", x: 6310 },
      { type: "horseshoe", x0: 6390, x1: 6710 },
      { type: "horseshoe", x0: 7116, x1: 7426 },
      { type: "kingfisher", from: [7296, 190], to: [7616, 262] },
      { type: "kingfisher", from: [7976, 60], to: [8766, 35] },
      { type: "mudskipper", x: 9196, top: 204 },
      { type: "horseshoe", x0: 9466, x1: 9826 },
      { type: "kingfisher", from: [9906, 60], to: [10736, 35] },
      { type: "mudskipper", x: 11296 },
      { type: "horseshoe", x0: 11396, x1: 11756 },
      { type: "kingfisher", from: [11826, 200], to: [12136, 160] },
      { type: "mudskipper", x: 12376, top: 224 },
      { type: "horseshoe", x0: 12536, x1: 12876 },
      { type: "kingfisher", from: [13016, 60], to: [14022, 35] },
      { type: "horseshoe", x0: 14222, x1: 14502 },
      { type: "mudskipper", x: 14602 },
      { type: "mudskipper", x: 15670, top: 204 },
      { type: "horseshoe", x0: 15930, x1: 16180 },
      { type: "horseshoe", x0: 16210, x1: 16460 },
      { type: "kingfisher", from: [16540, 60], to: [17372, 35] },
      { type: "mudskipper", x: 17822 },
      { type: "kingfisher", from: [17792, 180], to: [18092, 262] },
      { type: "horseshoe", x0: 17912, x1: 18292 },
      { type: "kingfisher", from: [18512, 60], to: [19744, 35] },
      { type: "mudskipper", x: 20384 },
      { type: "horseshoe", x0: 20464, x1: 20794 },
      { type: "kingfisher", from: [20834, 210], to: [21144, 170] },
      { type: "horseshoe", x0: 21244, x1: 21564 },
      { type: "mudskipper", x: 21624 },
      { type: "horseshoe", x0: 21764, x1: 22104 },
      { type: "kingfisher", from: [22204, 60], to: [23226, 35] },
      { type: "mudskipper", x: 23746 },
      { type: "horseshoe", x0: 23806, x1: 24166 },
      { type: "mudskipper", x: 24916, top: 204 },
      { type: "horseshoe", x0: 25026, x1: 25346 },
      { type: "mudskipper", x: 25446 },
      { type: "kingfisher", from: [25046, 262], to: [25386, 200] },
    ],
    checkpoints: [1410, 5840, 8876, 10846, 14132, 17482, 19854, 23336, 24576, 25800],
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
  const path = `final/level${n}.js`, nl = fs.existsSync(path) && !fs.readFileSync(path, "utf8").includes("\r\n") ? "\n" : "\r\n";
  const far = L.far || 0, arena = { ...ARENA, width: ARENA.width + far, time: L.time || ARENA.time, gate: ARENA.gate + far, arena: ARENA.arena + far, bossX: ARENA.bossX + far };
  const out = [L.head, `const LEVEL${n} = {`,
    `  ${Object.entries(arena).map(([k, v]) => `${k}: ${v}`).join(", ")},`,
    list("ground", L.ground, 6), list("hills", L.hills, 4), list("platforms", L.platforms),
    L.fruit ? `  fruit: ${val(L.fruit)}, // durian trees` : null, L.leaves ? `  leaves: ${val(L.leaves)}, // bouncy leaves` : null,
    list("coins", L.coins, 4), "  blocks: [],", list("flowers", L.flowers, 5), list("enemies", L.enemies),
    `  checkpoints: ${val(L.checkpoints)},`, "};", ""].filter(l => l !== null).join("\n");
  fs.writeFileSync(path, out.replace(/\n/g, nl));
  console.log(`level${n}: ${L.ground.length} ground, ${L.hills.length} hills, ${L.platforms.length} platforms, ${L.enemies.length} enemies`);
}
