// Level 1, Kampung Adventure: data only (platformer.js builds it). World px; y grows downwards, GROUND (324) is the
// main floor. Every gap and pickup must stay inside Mochi's jump (platformer.js checkLevel(), open game.html?check).
// ground: [x0, x1] floor pieces at GROUND; the spaces between are pits
// hills: [x0, x1, top] solid raised blocks standing on the floor
// platforms: [x0, x1, top] floating one-way platforms (down drops through); move: { dx, dy, period (s) } slides them
// coins: { line: [x0, x1, y, n] } evenly spaced, or { arc: [x0, x1, base y, peak y, n] } along a jump curve
// enemies: snake (slithers between x0 and x1, on a hill when top is given), bee (flies between two points),
// squirrel (hops at Mochi when near)
// arena: the flat stretch at the end where the boss (game.html LEVELS[1].boss) waits at bossX; it never walks left of
// arena (the pit before it). The gate opens once the boss is down.
// Two halves: the first (to 5700) is the original course; the second (5860 to 12700) leads to the arena.
const LEVEL1 = {
  width: 14200, time: 420, start: 170, gate: 14050, sign: 420, arena: 12900, bossX: 13650,
  ground: [[0, 1250], [1380, 2500], [2640, 3500], [3860, 4700], [4880, 5700],
    [5860, 6700], [6860, 7800], [8160, 9000], [9400, 10200], [10380, 11500], [11660, 12700], [12860, 14200]],
  hills: [[820, 1000, 264], [1900, 2150, 244], [3050, 3250, 254], [4200, 4420, 234],
    [6150, 6350, 254], [7100, 7260, 264], [7260, 7420, 204], [9600, 9850, 244], [11900, 12100, 254]],
  platforms: [
    { x0: 1050, x1: 1210, top: 214 },
    { x0: 1260, x1: 1380, top: 150 },
    { x0: 1600, x1: 1760, top: 230 },
    { x0: 1820, x1: 1960, top: 170 },
    { x0: 2380, x1: 2560, top: 224 },
    { x0: 3350, x1: 3480, top: 190 },
    { x0: 3520, x1: 3660, top: 270, move: { dx: 180, dy: 0, period: 3.4 } },
    { x0: 4000, x1: 4140, top: 220 },
    { x0: 4500, x1: 4640, top: 280, move: { dx: 0, dy: -100, period: 3.0 } },
    { x0: 5000, x1: 5140, top: 230 },
    { x0: 5200, x1: 5340, top: 170 },
    { x0: 5420, x1: 5560, top: 160 },
    // second half
    { x0: 6450, x1: 6590, top: 224 },
    { x0: 7480, x1: 7620, top: 160 },
    { x0: 7820, x1: 7960, top: 280, move: { dx: 180, dy: 0, period: 3.6 } },
    { x0: 9050, x1: 9170, top: 250 },
    { x0: 9230, x1: 9350, top: 200 },
    { x0: 10700, x1: 10840, top: 280, move: { dx: 0, dy: -110, period: 3.2 } },
    { x0: 10900, x1: 11040, top: 150 },
    { x0: 11100, x1: 11240, top: 210 },
    { x0: 12150, x1: 12290, top: 214 },
    { x0: 12330, x1: 12470, top: 160 },
  ],
  coins: [
    { line: [400, 640, 290, 5] }, { arc: [780, 1060, 280, 190, 6] }, { line: [1070, 1190, 180, 3] },
    { arc: [1230, 1420, 280, 200, 5] }, { line: [1450, 1650, 290, 4] }, { arc: [1620, 1940, 196, 130, 6] },
    { arc: [1990, 2140, 210, 170, 4] }, { line: [2400, 2540, 190, 3] }, { arc: [2480, 2680, 280, 200, 5] },
    { line: [2720, 2980, 290, 5] }, { arc: [3020, 3280, 220, 170, 5] }, { line: [3360, 3470, 156, 3] },
    { line: [3560, 3800, 236, 5] }, { line: [3900, 4140, 290, 4] }, { arc: [4680, 4900, 280, 210, 5] },
    { line: [5010, 5130, 196, 3] }, { line: [5210, 5330, 136, 3] }, { arc: [5680, 5880, 280, 210, 5] },
    // second half
    { line: [5950, 6100, 290, 4] }, { line: [6170, 6330, 220, 4] }, { line: [6460, 6580, 190, 3] },
    { arc: [6680, 6880, 280, 200, 5] }, { line: [6900, 7060, 290, 4] }, { line: [7270, 7410, 170, 3] },
    { line: [7490, 7610, 126, 3] }, { line: [7860, 8100, 246, 5] }, { line: [8200, 8460, 290, 5] },
    { arc: [8980, 9420, 280, 150, 7] }, { line: [9620, 9830, 210, 4] }, { line: [9900, 10150, 290, 5] },
    { arc: [10180, 10400, 280, 210, 5] }, { line: [10910, 11030, 116, 3] }, { line: [11110, 11230, 176, 3] },
    { arc: [11480, 11680, 280, 210, 5] }, { line: [11920, 12080, 220, 4] }, { line: [12340, 12460, 126, 3] },
    { arc: [12680, 12880, 280, 210, 5] }, { line: [12950, 13150, 290, 4] },
  ],
  flowers: [[70, 280], [1320, 110], [3700, 150], [4570, 110], [5490, 100]],
  enemies: [
    { type: "snake", x0: 560, x1: 790 },
    { type: "snake", x0: 1400, x1: 1880 },
    { type: "snake", x0: 1910, x1: 2140, top: 244 },
    { type: "bee", from: [2200, 200], to: [2450, 150] },
    { type: "snake", x0: 2700, x1: 3040 },
    { type: "squirrel", x: 2950 },
    { type: "bee", from: [3550, 170], to: [3800, 200] },
    { type: "snake", x0: 3900, x1: 4190 },
    { type: "bee", from: [4300, 140], to: [4600, 180] },
    { type: "snake", x0: 4430, x1: 4690 },
    { type: "squirrel", x: 5100 },
    { type: "snake", x0: 5300, x1: 5690 },
    { type: "bee", from: [5600, 200], to: [5900, 160] },
    // second half
    { type: "snake", x0: 6360, x1: 6690 },
    { type: "bee", from: [6900, 180], to: [7200, 140] },
    { type: "snake", x0: 7430, x1: 7790 },
    { type: "snake", x0: 8500, x1: 8990 },
    { type: "bee", from: [9100, 160], to: [9350, 120] },
    { type: "snake", x0: 9610, x1: 9840, top: 244 },
    { type: "squirrel", x: 10050 },
    { type: "bee", from: [10900, 210], to: [11200, 160] },
    { type: "snake", x0: 11250, x1: 11490 },
    { type: "squirrel", x: 11800 },
    { type: "snake", x0: 12110, x1: 12690 },
  ],
  checkpoints: [2300, 3950, 4960, 8300, 10500, 12900],
};
