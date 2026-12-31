// Spreads hit-block rows along levels 1-6 (phase B): over plain ground only, clear of hills, platforms, coins, pits,
// flags, the sign, the gate and the boss arena; one row every ~SPACING px. Phase D: also the secret's entrance and
// exit (a fifth of the way in, then 600+ px on: a short skip, not most of the level) and three hidden blocks (one a 1UP). Rewrites each level's
// `secret:` and `blocks:` lines.
// Usage: node place_blocks.js   (from character/), after build_layouts.js.
const fs = require("fs"), LAYOUTS = require("./build_layouts.js"); // its rows: [x, pattern] by hand
global.GROUND = 324;
const S = 48, TOP = 162, SPACING = 300, EDGE = 110;
// row patterns: c = crate, C = crate with a coin, o = coin block, O = coins block, P = this row's power
const PATTERNS = ["CPcO", "oco", "cPc", "O", "ccCcc", "oPo", "cOc", "CoC"];
// the secret's look per level: entrance prop, bonus room, the room picture's way out (share of its width), its play (platformer.js ROOMS), and where
// the entrance stands (pinned, so moving coins cannot move it; level 4's: on top of the tree wall, reached by a bouncy leaf)
const SECRET = { 1: ["puWell", "puRoom1", 0.85, 1730, "swim"], 2: ["puJar", "puRoom2", 0.97, 1330, "rain"], 3: ["puRock", "puRoom3", 0.86, 1990, "cannon"], 4: ["puStump", "puRoom4", 0.85, 1980, "glow"], 5: ["puTrap", "puRoom5", 0.88, 3110, "raft"], 6: ["puGeode", "puRoom6", 0.86, 3070, "chime"] };
const POWERS = { 1: ["fire", "ketupat", "wau"], 2: ["wau", "ketupat", "fire"], 3: ["ketupat", "fire", "wau"], 4: ["wau", "fire", "ketupat"], 5: ["fire", "wau", "ketupat"], 6: ["wau", "ketupat", "fire"] };

for (const n of [1, 2, 3, 4, 5, 6]) {
  const path = `final/level${n}.js`, src = fs.readFileSync(path, "utf8");
  const L = eval(src.replace(/^const LEVEL\d+ =/m, "(") .replace(/};\s*$/, "})"));
  const coins = [];
  for (const c of L.coins) {
    if (c.line) { const [x0, x1, y, k] = c.line; for (let i = 0; i < k; i++) coins.push([x0 + (x1 - x0) * i / Math.max(1, k - 1), y]); }
    else { const [x0, x1, base, peak, k] = c.arc; for (let i = 0; i < k; i++) { const t = i / (k - 1); coins.push([x0 + (x1 - x0) * t, base - (base - peak) * 4 * t * (1 - t)]); } }
  }
  const marks = [L.start, L.sign, L.gate, ...L.checkpoints], leaves = L.leaves || [];
  // a prop ~130 wide standing on plain ground, nothing in front of it at its height
  const propClear = x =>
    L.ground.some(([g0, g1]) => x - 70 >= g0 + 60 && x + 70 <= g1 - 60) &&
    !L.hills.some(([h0, h1]) => h1 > x - 130 && h0 < x + 130) &&
    !L.platforms.some(p => { const dx = p.move?.dx || 0; return Math.max(p.x1, p.x1 + dx) > x - 100 && Math.min(p.x0, p.x0 + dx) < x + 100; }) &&
    !coins.some(([cx, cy]) => Math.abs(cx - x) < 30 && cy > 180) &&
    !L.flowers.some(([fx]) => Math.abs(fx - x) < 90) && !marks.some(m => Math.abs(m - x) < 140) && !leaves.some(l => Math.abs(l - x) < 160) && x < L.arena - 400 &&
    (LAYOUTS[n]?.rows || []).every(([rx, p]) => x < rx - 120 || x > rx + p.length * S + 120); // not under a block row
  const scan = (from, ok) => { for (let x = Math.round(from / 10) * 10; x < L.arena; x += 10) if (ok(x)) return x; };
  const [prop, room, ladder, at, play] = SECRET[n];
  const sx = at ?? scan(L.arena * 0.2, propClear), ex = LAYOUTS[n]?.exit ?? scan(sx + 600, propClear);
  const secret = { x: sx, exit: ex, prop, room, ladder, play };
  const clear = (x0, x1, loose) =>
    Math.abs((x0 + x1) / 2 - sx) > 180 && Math.abs((x0 + x1) / 2 - ex) > 180 &&
    L.ground.some(([g0, g1]) => x0 >= g0 + (loose ? 70 : EDGE) && x1 <= g1 - (loose ? 70 : EDGE)) &&
    !L.hills.some(([h0, h1]) => h1 > x0 - 50 && h0 < x1 + 50) &&
    !L.platforms.some(p => { const dx = p.move?.dx || 0; const m = loose ? 40 : 90; return Math.max(p.x1, p.x1 + dx) > x0 - m && Math.min(p.x0, p.x0 + dx) < x1 + m; }) &&
    !coins.some(([x, y]) => x > x0 - 20 && x < x1 + 20 && y > TOP - 30 && y < TOP + S + 20) &&
    !L.flowers.some(([x, y]) => x > x0 - 40 && x < x1 + 40 && y > TOP - 40) &&
    !marks.some(m => m > x0 - 70 && m < x1 + 70) && !leaves.some(l => l > x0 - 150 && l < x1 + 150) && // a fling through a block stops dead
    !(L.fruit || []).some(f => f > x0 - 60 && f < x1 + 60) &&
    x1 < L.arena - 200;
  // hidden blocks first (the rows keep clear of them): no picture until a head finds one from below
  const hidden = [], handX = (LAYOUTS[n]?.rows || []).map(([x, p]) => [x, x + p.length * S]);
  for (const [i, x] of (LAYOUTS[n]?.hidden || []).entries()) hidden.push({ x, top: TOP, hidden: true, item: i ? "coin" : "1up" });
  if (!hidden.length) for (const [i, f] of [0.35, 0.55, 0.75].entries()) {
    const ok = x => clear(x, x + S, true) && hidden.every(b => Math.abs(b.x - x) > 300) && handX.every(([a, b]) => x > b + 100 || x + S < a - 100);
    const x = scan(L.arena * f, ok) ?? scan(600, ok);
    if (x !== undefined) hidden.push({ x, top: TOP, hidden: true, item: i === n % 3 ? "1up" : "coin" });
  }
  const rows = [], free = (x0, x1) => clear(x0, x1) && hidden.every(b => b.x > x1 + 60 || b.x + S < x0 - 60);
  const hand = LAYOUTS[n]?.rows;
  let next = hand ? Infinity : 600, k = 0;
  for (const [x, pat] of hand || []) { // as laid out, in order: every other row's P is the next power
    const power = POWERS[n][Math.floor(k / 2) % 3];
    rows.push([...pat].map((ch, i) => ({ x: x + i * S, top: TOP, ...(ch === "c" ? { crate: true } : ch === "C" ? { crate: true, item: "coin" } : ch === "O" ? { item: "coins" } : ch === "P" ? { item: power } : {}) })));
    k++;
  }
  for (let x = next; x < L.arena; x += 20) {
    if (x < next) continue;
    // every other row has a power; where the row's pattern doesn't fit, a shorter one of its kind
    const want = k % 2 ? ["CPcO", "cPc", "oPo", "Pc", "cP", "P"] : [PATTERNS[k % PATTERNS.length], "ccCcc", "oco", "cOc", "CO", "Oc", "O"];
    const pat = want.find(p => free(x, x + p.length * S));
    if (!pat) continue;
    const x1 = x + pat.length * S;
    const power = POWERS[n][Math.floor(k / 2) % 3];
    rows.push([...pat].map((ch, i) => {
      const b = { x: x + i * S, top: TOP };
      if (ch === "c") b.crate = true;
      if (ch === "C") { b.crate = true; b.item = "coin"; }
      if (ch === "O") b.item = "coins";
      if (ch === "P") b.item = power;
      return b;
    }));
    k++; next = x1 + SPACING;
  }
  if (hidden.length) rows.push(hidden);
  // a solid block near a pit's edge stops the take-off (head) or the landing (side): Mochi drops in
  for (const b of rows.flat()) if (!b.hidden && L.ground.some(([g0, g1], i) => (i && b.x < g0 + 120 && b.x + S > g0 - 1) || (i < L.ground.length - 1 && b.x + S > g1 - 120 && b.x < g1 + 1)))
    console.log(`level${n}: WARNING block at ${b.x} is within 120 px of a pit edge`);
  const fmt = b => "{ " + Object.entries(b).map(([k, v]) => `${k}: ${typeof v === "string" ? `"${v}"` : v}`).join(", ") + " }";
  const line = "  blocks: [\n" + rows.map(r => "    " + r.map(fmt).join(", ")).join(",\n") + "],\n";
  const nl = src.includes("\r\n") ? "\r\n" : "\n";
  const sline = `  // the secret: entrance prop at x, comes out at exit (platformer.js createSecret)\n  secret: ${fmt(secret)},\n`;
  const out = src.replace(/(  \/\/ the secret:[^\n]*\n  secret: [^\n]*\n)?  blocks: \[[\s\S]*?\],\r?\n(?=  flowers:)/, (sline + line).replace(/\n/g, nl));
  if (!/  blocks: \[/.test(src)) throw new Error(`level${n}: no blocks line`);
  fs.writeFileSync(path, out);
  const items = rows.flat().map(b => b.item).filter(Boolean);
  console.log(`level${n}: secret ${sx} -> ${ex}, hidden at ${hidden.map(b => b.x + " " + b.item).join(", ")}`);
  console.log(`level${n}: ${rows.length} rows at`, rows.map(r => r[0].x).join(" "), "|", ["fire", "wau", "ketupat", "coins", "coin"].map(i => `${i} ${items.filter(t => t === i).length}`).join(", "));
}
