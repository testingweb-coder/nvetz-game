// Audits final/level1-6.js for layout traps the jump check (platformer.js checkLevel) does not see:
//  - a hit-block too close to a raised surface (hill or platform): Mochi standing there, or jumping up onto it, has
//    the block at body or head height, so it walls him in or bumps his head short of the top
//  - a coin inside a hill, a block or a platform, or two coins / a coin and a Nvetz Mist on top of each other
//  - a level no longer, fuller or harder than the one before it: its course, monsters (in all and per screen), those that
//    chase, hills and platforms, and the way from one flag to the next
//  - a monster with too little room between its two ends (hills and pits cut a walk short): it paces on the spot
// Usage (from character/): node audit_levels.js   -- prints every problem, exits 1 if there is one
const fs = require("fs");
const GROUND = 324, BLOCK = 48, BODY_W = 66, BODY_H = 90, COIN = 28, CLEAR = 80; // CLEAR: a body width and some room

const load = n => {
  const src = fs.readFileSync(`${__dirname}/final/level${n}.js`, "utf8");
  return eval("(" + src.match(/=\s*(\{[\s\S]*\})\s*;?\s*$/)[1] + ")");
};
const coinPoints = coins => coins.flatMap(c => {
  if (c.line) { const [x0, x1, y, n] = c.line; return [...Array(n)].map((_, i) => [x0 + (x1 - x0) * i / Math.max(1, n - 1), y]); }
  const [x0, x1, base, peak, n] = c.arc;
  return [...Array(n)].map((_, i) => { const t = i / (n - 1); return [x0 + (x1 - x0) * t, base - (base - peak) * 4 * t * (1 - t)]; });
});

let total = 0, before = null;
for (const n of [1, 2, 3, 4, 5, 6]) {
  const L = load(n), out = [];
  // raised surfaces: where Mochi stands with his body above GROUND - BODY_H
  const raised = [...L.hills.map(([x0, x1, top]) => ({ x0, x1, top, what: `hill ${x0}-${x1} top ${top}` })),
    ...L.platforms.map(p => ({ x0: p.x0, x1: p.x1, top: p.top, what: `platform ${p.x0}-${p.x1} top ${p.top}` }))];
  for (const b of L.blocks || []) {
    const bx0 = b.x, bx1 = b.x + BLOCK, by0 = b.top, by1 = b.top + BLOCK;
    for (const s of raised) {
      const bodyTop = s.top - BODY_H, gap = Math.max(s.x0 - bx1, bx0 - s.x1);
      if (by1 <= bodyTop - 4 && gap < 0) continue; // high above a surface's whole body: free
      if (by0 >= s.top) continue; // below the surface's top: not in the way of standing on it
      if (gap < CLEAR) out.push(`block ${b.x}${b.hidden ? " (hidden)" : ""} is ${gap} px from ${s.what}: walls in or bumps Mochi's head`);
    }
  }
  // coins against solids and each other
  const pts = coinPoints(L.coins), r = COIN / 2;
  const solids = [...L.hills.map(([x0, x1, top]) => [x0, x1, top, GROUND, `hill ${x0}-${x1}`]),
    ...(L.blocks || []).map(b => [b.x, b.x + BLOCK, b.top, b.top + BLOCK, `block ${b.x}`]),
    // a moving platform: the whole box it sweeps (move.dx / dy from its home)
    ...L.platforms.map(p => { const dx = p.move?.dx || 0, dy = p.move?.dy || 0;
      return [p.x0 + Math.min(0, dx), p.x1 + Math.max(0, dx), p.top + Math.min(0, dy), p.top + 24 + Math.max(0, dy), `platform ${p.x0}-${p.x1}${p.move ? " (its path)" : ""}`]; })];
  pts.forEach(([x, y], i) => {
    for (const [x0, x1, y0, y1, what] of solids)
      if (x + r > x0 + 4 && x - r < x1 - 4 && y + r > y0 + 4 && y - r < y1) out.push(`coin ${Math.round(x)},${Math.round(y)} is inside ${what}`);
    for (let j = i + 1; j < pts.length; j++) {
      const d = Math.hypot(x - pts[j][0], y - pts[j][1]);
      if (d < COIN) out.push(`coins ${Math.round(x)},${Math.round(y)} and ${Math.round(pts[j][0])},${Math.round(pts[j][1])} overlap (${Math.round(d)} px)`);
    }
    for (const [fx, fy] of L.flowers) if (Math.hypot(x - fx, y - fy) < 40) out.push(`coin ${Math.round(x)},${Math.round(y)} sits on the Nvetz Mist at ${fx},${fy}`);
    for (const px of L.secret ? [L.secret.x, L.secret.exit] : []) // the well, jar, rock or stump (~80 px wide, on the floor)
      if (Math.abs(x - px) < 50 && y > 230) out.push(`coin ${Math.round(x)},${Math.round(y)} covers the secret's prop at ${px}`);
  });
  for (const [fx, fy] of L.flowers) for (const [x0, x1, y0, y1, what] of solids)
    if (fx + 18 > x0 && fx - 18 < x1 && fy + 24 > y0 && fy - 24 < y1) out.push(`Nvetz Mist ${fx},${fy} is inside ${what}`);
  for (const e of L.enemies) {
    if (e.from) { const d = Math.abs(e.to[0] - e.from[0]); if (d < 230) out.push(`${e.type} ${e.from[0]} flies only ${d} px`); continue; }
    if (e.x0 === undefined || e.top) continue;
    const mid = (e.x0 + e.x1) / 2, HALF = 35, SLOW = ["turtle", "pangolin", "horseshoe"].includes(e.type); // HALF: about half its body
    const g = L.ground.find(([x0, x1]) => mid > x0 && mid < x1) || [mid, mid];
    const x0 = Math.max(e.x0, g[0], ...L.hills.filter(h => h[1] <= mid).map(h => h[1] + HALF)), x1 = Math.min(e.x1, g[1], ...L.hills.filter(h => h[0] >= mid).map(h => h[0] - HALF));
    if (x1 - x0 < (SLOW ? 150 : 190)) out.push(`${e.type} ${e.x0} walks only ${Math.round(x1 - x0)} px`);
  }
  const now = { "px of course": L.arena, "px per monster": -Math.round(L.arena / L.enemies.length), monsters: L.enemies.length,
    chasers: L.enemies.filter(e => ["squirrel", "rooster", "seahorse", "monkey", "mudskipper", "cricket"].includes(e.type)).length,
    "hills and platforms": L.hills.length + L.platforms.length, "px per flag": Math.round(L.arena / L.checkpoints.length) };
  for (const k in before) if (now[k] <= before[k]) out.push(`${Math.abs(now[k])} ${k}, after ${Math.abs(before[k])} in level ${n - 1}`);
  before = now;
  console.log(`level${n}: ${out.length ? out.length + " problem(s)" : "ok"}`);
  out.forEach(s => console.log("  " + s));
  total += out.length;
}
process.exitCode = total ? 1 : 0;
