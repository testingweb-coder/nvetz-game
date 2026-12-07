// Level 1, Kampung Adventure: data only (platformer.js builds it). World px; y grows downwards, GROUND (324) is the
// main floor. Every gap and pickup must stay inside Mochi's jump (platformer.js checkLevel(), open game.html?check).
// ground: [x0, x1] floor pieces at GROUND; the spaces between are pits
// hills: [x0, x1, top] solid raised blocks standing on the floor
// platforms: [x0, x1, top] floating one-way platforms; move: { dx, dy, period (s) } slides them back and forth
// coins: { line: [x0, x1, y, n] } evenly spaced, or { arc: [x0, x1, base y, peak y, n] } along a jump curve
// enemies: acorn (walks between x0 and x1), bee (flies between two points), squirrel (hops at Mochi when near)
// arena: the flat stretch at the end where the boss (game.html LEVELS[1].boss) waits at bossX; it never walks left of
// arena (the pit before it). The gate opens once the boss is down.
const LEVEL1 = {
  width: 7200, time: 300, start: 170, gate: 7050, sign: 420, arena: 5900, bossX: 6650,
  ground: [[0, 1250], [1380, 2500], [2640, 3500], [3860, 4700], [4880, 5700], [5860, 7200]],
  hills: [[820, 1000, 264], [1900, 2150, 244], [3050, 3250, 254], [4200, 4420, 234]],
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
  ],
  coins: [
    { line: [400, 640, 290, 5] }, { arc: [780, 1060, 280, 190, 6] }, { line: [1070, 1190, 180, 3] },
    { arc: [1230, 1420, 280, 200, 5] }, { line: [1450, 1650, 290, 4] }, { arc: [1620, 1940, 196, 130, 6] },
    { arc: [1990, 2140, 210, 170, 4] }, { line: [2400, 2540, 190, 3] }, { arc: [2480, 2680, 280, 200, 5] },
    { line: [2720, 2980, 290, 5] }, { arc: [3020, 3280, 220, 170, 5] }, { line: [3360, 3470, 156, 3] },
    { line: [3560, 3800, 236, 5] }, { line: [3900, 4140, 290, 4] }, { arc: [4680, 4900, 280, 210, 5] },
    { line: [5010, 5130, 196, 3] }, { line: [5210, 5330, 136, 3] }, { arc: [5680, 5880, 280, 210, 5] },
    { line: [5950, 6150, 290, 4] },
  ],
  flowers: [[70, 280], [1320, 110], [3700, 150], [4570, 110], [5490, 100]],
  enemies: [
    { type: "acorn", x0: 560, x1: 790 },
    { type: "acorn", x0: 1400, x1: 1880 },
    { type: "acorn", x0: 1910, x1: 2140, top: 244 },
    { type: "bee", from: [2200, 200], to: [2450, 150] },
    { type: "acorn", x0: 2700, x1: 3040 },
    { type: "squirrel", x: 2950 },
    { type: "bee", from: [3550, 170], to: [3800, 200] },
    { type: "acorn", x0: 3900, x1: 4190 },
    { type: "bee", from: [4300, 140], to: [4600, 180] },
    { type: "acorn", x0: 4430, x1: 4690 },
    { type: "squirrel", x: 5100 },
    { type: "acorn", x0: 5300, x1: 5690 },
    { type: "bee", from: [5600, 200], to: [5900, 160] },
  ],
  checkpoints: [2300, 3950, 4960, 5900],
};
