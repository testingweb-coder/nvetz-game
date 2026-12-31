// Platform levels (LEVELS[n].type === "platform", data in level<n>.js): terrain with pits, solid hills, one-way and
// moving platforms, coins, hibiscus, checkpoints, the finish gate, a countdown, parallax and look-ahead camera.
// game.html copies these methods onto its Game scene (Object.assign) and branches to them in buildScene/update.
const PLAT = {
  // the jump is low, and pressed again in the air it goes high. The first one's height is how long it is held: light
  // gravity while rising with the button down, heavy the moment it is let go (the rest of the rise is short, so a tap
  // is a hop), in between once falling. On a touch screen every jump is a full one (moveHero)
  JUMP_V: 528, G_HOLD: 1320, G_CUT: 4000, G_FALL: 2200, // px/s, px/s²: the first jump, held: ~105 px
  // the second jump rises to JUMP_TOP above the take-off whenever it is pressed, so up onto a hit-block from the ground
  // (162 px), but by no less and no more than AIR_RISE: some lift at the very top, no rocket out of a pit
  // Up where it would leave the view it is a short hop, AIR_LOW
  JUMP_TOP: 180, AIR_RISE: [70, 175], AIR_LOW: 30, // px
  RUN_JUMP: 1.03, RUN_JUMP_AT: 190, // a take-off faster than this (px/s) jumps this much harder: ~112 px
  ACC: 1500, DEC: 2100, AIR: 0.65, // px/s² speeding up, braking; share of both in the air
  AIR_DRAG: 150,   // px/s² lost in the air with no direction held: a jump keeps its momentum
  SKID: 150,       // px/s: reversing faster than this on the ground skids (dust, a scrape, a braced pose)
  RUN_RAMP: 350,   // ms holding one direction before walk becomes run
  COYOTE: 100, BUFFER: 130, // ms: a jump still works this long after leaving a ledge / this long before landing
  LEDGE: 14,       // px: feet this little below a block's top while pressing into it: stepped up onto it
  STOMP_V: 520,    // px/s bounce off a stomped enemy: held ~102 px, tapped ~34 px (the jump's gravity rules)
  STOMP_DEPTH: 0.5, // a landing counts as a stomp while the feet are no lower than this share of the enemy's body
  CAM_TURN: 80,    // ms of steady movement the other way before the camera's lead swaps sides
  CAM_SWING: 6,    // how fast it swaps (1/s): over in about 5 / this, 0.8 s
  MAX_FALL: 900,
  REACH: 97,       // punch box: from 10 px behind Mochi's centre to just past the fist (77 px); 120 hit from afar
  LOOK: 0.17,      // camera leads by this share of the view: Mochi rides ~33% from the trailing edge, clear of the
                   // joystick going right and of the jump button going left
  // a touch screen: the view may go PAD_ROOM past the left end of a level or a secret room, and Mochi rides at least
  // PAD_CLEAR from the trailing edge, or the joystick covers them there
  PAD_ROOM: 280, PAD_CLEAR: 340,
  // the view of a level, taller than the menus' H: a jump off a hit-block (feet at ~50) still fits under its top, so the
  // camera stays still; at 440 the whole background rose with every such jump. A strip of the plants below is left out
  VIEW: 520, VIEW_TOP: -110,
  CAM_FEET: 142,   // the camera rises with Mochi only once the feet are nearer than this to the view's top (up to the ears
                   // it is 134 px, the head stays in view): a jump off level 4's high branches
  CAM_LAG: 0.06,   // s the camera trails a rising Mochi by: it aims this far ahead
  CAM_UP: 260,     // how far above the level's top the camera may rise (a jump off the highest platform)
  INVULN: 1500,    // ms safe after a respawn
  // points: a coin, a Nvetz Mist, an enemy clawed down, the first stomp of a chain (each next one doubles, past
  // STOMP_MAX an extra life instead), the boss, each second left on the clock at the gate
  SCORE: { coin: 10, mist: 500, kill: 100, stomp: 100, STOMP_MAX: 1600, boss: 2000, time: 10, power: 1000, crate: 50 },
  BLOCK: 48,        // hit-block size
  BLOCK_COINS: 6,   // a "coins" block: coins it gives, one a bump
  USES: { fire: 3, wau: 3 }, // throws or flights in a power, the only thing that ends it
  FIRE_V: 430, FIRE_LIFE: 1500, // the fire paw's shot: speed, ms
  // the big one: its button held this long (ms); how many enemies it goes through
  CHARGE: 800, PIERCE: 3,
  GLIDE_FALL: 105,  // the wau kite: fall speed with jump held
  GUST: 130, KITE_H: 226, // px the wind lifts it, once a jump: jump let go and pressed again while gliding; from Mochi's feet to the kite's top
  // a shell enemy (PLAT_ENEMY shell) stomped or clawed hides in its shell; walked into, stomped or clawed it's kicked
  // and slides at SHELL_V, off walls, knocking out every enemy in its way; a still shell wakes after SHELL_WAKE ms
  SHELL_V: 470, SHELL_WAKE: 7000, SHELL_SAFE: 260,
  LEAF_V: 730, LEAF_TAP_V: 700, // a bouncy leaf's fling: jump held (G_HOLD, apex ~200 px), not held (G_FALL, ~110 px)
  FRUIT_WARN: 300, FRUIT_G: 1500, FRUIT_GAP: 2200, // a durian: shadow before it drops (ms), its fall, ms till the next
  SPIKE_WARN: 650, SPIKE_H: 104, // a stalactite: how long it shakes before it drops (ms); how far it hangs into the view
  // the boss's arena: Mochi this far into its view starts it; how long the view takes to close in and open again (ms);
  // the story: ms a letter, then ms the finished line stays by itself
  ARENA_IN: 0.29, ARENA_MS: 750, STORY_LETTER: 26, TALK_UP: 100,
  ROOM_CUT: 0.7, ROOM_FLOOR: 0.835, PORTAL_BACK: 300, PORTAL_H: 190, PORTAL_STEP: 22, GATE_H: { kp: 240, ko: 215, kb: 205, kr: 235, km: 235, kv: 235 }, // a secret room: copies of its picture's left 70% (no way out) before the whole picture; where Mochi's feet stand in it
  // level 5's river, under every gap: its surface, px under the floor; an upturned boat (LV.platforms sink) goes down at SINK px/s under
  // Mochi and comes up at RISE; feet DROWN px under the floor are in too deep
  RIVER: 14, SINK: 62, RISE: 110, DROWN: 96,
  STAR_COINS: 0.8, // the clear card's stars: one for the clear, one for every Nvetz Mist, one for this share of the coins
};
// the secret rooms, each level its own play (LV.secret.play), px and s. mids: copies of the picture's left part before the whole
// one; zoom: how much larger than the view it is drawn; say: what to do there
const ROOMS = {
  swim: { mids: 2, zoom: 1, say: "TAP JUMP TO SWIM!", V: 265, G: 480, FALL: 125, X: 205 },       // a jump press is a stroke
  rain: { mids: 0, zoom: 1.36, say: "COIN RAIN!", MS: 12000, GAP: 150 },                          // coins fall for MS, one every GAP
  cannon: { mids: 2, zoom: 1, say: "HOP INTO THE CANNON!", at: [300, 900, 1500], VX: 338, VY: 663, G: 1100 }, // shot along an arc of coins
  glow: { mids: 2, zoom: 1, say: "LIGHT UP THE MUSHROOMS!", at: [320, 660, 1000, 1340, 1680], DARK: 0.6 },    // bouncy; each one lit takes some dark away
  chime: { mids: 2, zoom: 1, say: "REPEAT THE TUNE!", at: [420, 700, 980, 1260], TUNE: [3, 4, 5], NOTES: [392, 494, 587, 784], TINT: [0x4fe0e4, 0xffd24a, 0x8df07a, 0xff8a5a], BEAT: 620 }, // crystals sing a tune: strike or land on them in that order; notes a round, Hz, ms a note
  raft: { mids: 2, zoom: 1, say: "RIDE THE SAMPAN!", V: 112, DECK: 34, W: 176, ROW: 0.6 }, // the boat drifts to the way out by itself: px/s, its deck above the river's bed, its length, the deck's row in its picture
};
// the Special World's puzzle, by level: how its picture is cut (columns, rows), s to put it right, and what it tells
const PUZZLE = {
  1: { grid: [3, 2], time: 60, tell: "Ayah pakaikan loket ni masa aku kecil. Loket Penjaga Gerbang." },
  2: { grid: [3, 3], time: 75, tell: "Senja tu ayah pasang pelita. Esoknya dia dah tak ada." },
  3: { grid: [4, 3], time: 90, tell: "Ayah belayar seorang diri, ke sungai di hujung laut." },
  4: { grid: [4, 3], time: 90, tell: "Ayah masuk gerbang batu ni seorang diri. Demi aku." },
  5: { grid: [5, 3], time: 110, tell: "Ayah ikat loceng di dahan bakau, supaya aku jumpa jalan." },
  6: { grid: [5, 4], time: 140, tell: "Ayah bagi kunci pada anak labah-labah. Dia tahu aku akan datang." },
};
const PUZZLE_COINS = 20, PUZZLE_FRAME = [480, 157, 584, 403]; // the inside of the frame in special-world.jpg: x, y, w, h
// the boss's fight (bossTurn): a ketupat falls every so many hits; ms it draws back before a bite, ms it walks up before a move, ms it cannot be hit again after a hit, ms it does not
// stagger again; its run, its leap's height and longest reach, its landings' waves: speed, how far they run (px, px/s); its flight: how high, how far to Mochi's side, its swoop
const BOSS = { FEED: 5, DRAW: 400, WALK: 1200, SAFE: 750, FIRM: 2200, DASH: 430, LEAP: 200, FAR: 440, WAVE: 300, WAVE_LEN: 420, THROW: 330, HIGH: 113, ASIDE: 150, STOOP: 720 };
// the frames of each boss's own attack and roar that its moves are drawn with
const BOSS_POSE = {
  buffalo: { wind: "attack_1", leap: "attack_3", land: "attack_10", dash: ["attack_3", "attack_4", "attack_6", "attack_9"] },
  goose: { wind: "roar_0", leap: "roar_3", land: "roar_1", fly: ["fly_0", "fly_1", "fly_2", "fly_3", "fly_4", "fly_5", "fly_6", "fly_7", "fly_8"], rear: "fly_3", stoop: "stoop_0", aim: "attack_2", toss: "attack_5" },
  octopus: { wind: "roar_7", leap: "roar_3", land: "roar_0", dash: ["roar_2", "roar_3", "roar_5", "roar_3"], aim: "attack_2", toss: "attack_10" },
  orangutan: { wind: "roar_1", leap: "roar_4", land: "roar_1", aim: "attack_2", toss: "attack_6" },
  croc: { wind: "attack_2", leap: "roar_7", land: "roar_1", dash: ["walk_0", "walk_6", "walk_12", "walk_18"], aim: "attack_2", toss: "attack_6" },
  spider: { wind: "roar_1", leap: "roar_6", land: "roar_0", aim: "attack_2", toss: "attack_6" },
};
// S the scene, A this move's state, b the boss, P its poses, q its pace, less once it is quicker. A.left: rounds still to go
const BOSS_ACT = {
  // paws the ground, then runs through to the wall; hitting it, it is dazed for longest
  charge(S, A, b, P, q) {
    if (A.step === "wind") {
      if (!A.n++) S.faceHero();
      b.setFrame(P.wind).setAngle(Math.sin(A.t * 55) * 1.5); S.bossPuffs(A, 0.14, b.x - S.bossSide() * 45);
      if (A.t > 0.7 * q) { b.setAngle(0); S.actStep("dash"); Sfx[S.BC.call](); }
      return;
    }
    const dir = S.bossSide();
    b.body.setVelocityX(dir * BOSS.DASH / Math.sqrt(q)); b.setFrame(P.dash[Math.floor(A.t / 0.09) % P.dash.length]);
    S.bossPuffs(A, 0.09, b.x - dir * 50); S.bossTouch();
    if (A.t < 0.1 || !(dir < 0 ? b.body.blocked.left || b.x < S.LV.arena + 5 : b.body.blocked.right)) return;
    S.bossLand(); b.setFrame(P.land);
    if (--A.left > 0) S.actStep("wind"); else S.actStep("rest", 2);
  },
  // crouches, leaps at where Mochi will be, and sends a low wave out both ways
  slam(S, A, b, P, q) {
    if (A.step === "wind") {
      if (!A.n++) S.faceHero();
      b.setFrame(P.wind).setScale(S.BC.scale * 1.06, S.BC.scale * (1 - 0.12 * Math.min(1, A.t / 0.3)));
      if (A.t < 0.5 * q) return;
      const T = 0.85 * Math.sqrt(q), h = S.hero, to = S.bossClamp(b.x + Phaser.Math.Clamp(h.x + h.body.velocity.x * 0.35 - b.x, -BOSS.FAR, BOSS.FAR));
      b.setScale(S.BC.scale).setFrame(P.leap);
      b.body.setGravityY(8 * BOSS.LEAP / (T * T) - GRAVITY).setVelocity((to - b.x) / T, -4 * BOSS.LEAP / T);
      S.markSpot(to); S.dust(b.x, GROUND, 5); Sfx.boing(); S.actStep("air");
      return;
    }
    if (b.body.velocity.y > 0) S.bossTouch();
    if (A.t < 0.15 || !b.body.blocked.down) return;
    S.bossLand(true); b.setFrame(P.land);
    if (--A.left > 0) S.actStep("wind"); else S.actStep("rest", 1.6);
  },
  // takes off, flies beside Mochi with its beak over the spot it will hit, then rears up, tips over and swoops down on it.
  // A.side: the way it faces Mochi; A.nose: degrees its beak points down
  dive(S, A, b, P, q) {
    const h = S.hero, dt = Math.min(0.05, S.game.loop.delta / 1000), high = GROUND - b.y;
    const small = 1 - 0.26 * Phaser.Math.Clamp(high / BOSS.HIGH, 0, 1); // stretched out in flight it is twice as long as on its feet
    const flap = every => b.setFrame(P.fly[Math.floor(A.t / every) % P.fly.length]);
    const nose = (deg, rate) => { A.nose += (deg - A.nose) * Math.min(1, dt * rate); b.setAngle(A.nose * S.bossSide()); };
    const follow = () => {
      const x = h.x - A.side * BOSS.ASIDE;
      if (x !== S.bossClamp(x)) A.side = -A.side; // no room at the arena's end: round to the other side
      const v = Phaser.Math.Clamp((S.bossClamp(h.x - A.side * BOSS.ASIDE) - b.x) * 5, -270, 270);
      b.body.setVelocityX(v); b.setFlipX(Math.abs(v) > 60 ? v < 0 : A.side < 0);
    };
    b.setScale(S.BC.scale * small);
    if (A.step === "wind") {
      if (!A.n++) { S.faceHero(); A.side = S.bossSide(); A.nose = 0; }
      b.setFrame(P.wind);
      if (A.t > 0.35 * q) { b.body.setAllowGravity(false).setVelocityY(-330); S.dust(b.x, GROUND, 6); Sfx.wind(); S.actStep("up"); }
    } else if (A.step === "up") {
      if (A.t < 0.1) b.setFrame(P.leap); else { flap(0.045); follow(); }
      nose(-18, 9);
      if (high > BOSS.HIGH || A.t > 1) { S.markSpot(S.bossClamp(h.x)); S.actStep("hover"); }
    } else if (A.step === "hover" && A.t < 1.1 * q) {
      flap(0.066); nose(0, 8); follow(); b.body.setVelocityY(Math.sin(A.t * 10.5) * 40); S.bossMark.x = S.bossClamp(h.x);
    } else if (A.step === "hover") {
      const t = A.t - 1.1 * q;
      if (!A.n++) { Sfx[S.BC.call](); b.setFlipX(S.bossMark.x < b.x).body.setVelocity(0, -190); }
      b.setFrame(t < 0.14 ? P.rear : P.stoop); nose(t < 0.14 ? -22 : 50, 14);
      if (t > 0.4) { b.body.setVelocity((S.bossMark.x - S.bossSide() * 40 - b.x) * BOSS.STOOP / high, BOSS.STOOP); S.actStep("drop"); }
    } else {
      S.bossTouch();
      if (high > 35) nose(Math.min(50, Phaser.Math.RadToDeg(Math.asin(Math.min(1, (high + 30) / (195 * small))))), 30); // pulls out, its beak clear of the ground
      else b.setFrame(P.leap).setAngle(0);
      if (!b.body.blocked.down) return;
      S.bossLand(); b.setFrame(P.land).setScale(S.BC.scale);
      if (--A.left > 0) S.actStep("wind"); else S.actStep("rest", 1.7);
    }
  },
  // throws what it has, one after the other, at where Mochi stands
  throw(S, A, b, P, q) {
    S.faceHero();
    const every = 0.5 * q, due = Math.floor(Math.max(0, A.t - 0.45 * q) / every), n = S.BC.shot.n + (S.bossMad ? 2 : 0);
    b.setFrame(A.n && A.t - 0.45 * q - (A.n - 1) * every < every + 0.22 * q ? P.toss : P.aim);
    if (due > A.n && A.n < n) { A.n++; b.setFrame(P.toss); S.bossThrow(); }
    if (due > n || S.time.now < S.invulnUntil) S.actStep("rest", 1.4);
  },
  // sinks into the river mud, out of reach; bubbles follow Mochi, stop for a moment, and it bursts up there, jaws first
  lurk(S, A, b, P, q) {
    const deep = k => { // k: how far under, 0 to 1; only what is above the ground shows
      const under = k * 175; b.y = GROUND + under;
      b.setCrop(0, 0, S.BC.cell[0], Math.max(1, S.BC.feet - under / S.BC.scale + 4)).setVisible(k < 1); S.bossSafe = S.time.now + 150;
    };
    if (A.step === "wind") {
      if (!A.n++) { S.faceHero(); Sfx[S.BC.call](); }
      b.setFrame(P.wind); S.bossPuffs(A, 0.12, b.x + Phaser.Math.Between(-60, 60));
      if (A.t > 0.4 * q) { S.bossUnder = true; b.body.enable = false; b.body.position.set(-9999, -9999); Sfx.noise(0.5, 0.3, 500, "lowpass", 0, 120); S.actStep("sink"); } // nothing meets it down there
    } else if (A.step === "sink") {
      deep(Math.min(1, A.t / 0.45)); S.bossPuffs(A, 0.08, b.x + Phaser.Math.Between(-70, 70));
      if (A.t > 0.45) { S.markSpot(b.x); S.actStep("follow"); }
    } else if (A.step === "follow") {
      const still = A.t > 1.3 * q, dt = Math.min(0.05, S.game.loop.delta / 1000);
      deep(1);
      if (!still) b.x += Phaser.Math.Clamp(S.bossClamp(S.hero.x) - b.x, -235 * dt, 235 * dt);
      S.bossMark.x = b.x; S.bossPuffs(A, still ? 0.05 : 0.13, b.x + Phaser.Math.Between(-34, 34));
      if (still && !A.n++) { S.cameras.main.shake(420, 0.003); Sfx.noise(0.4, 0.25, 300, "lowpass", 0, 200); }
      if (A.t > 1.3 * q + 0.5) { S.faceHero(); b.setFrame(P.leap); S.actStep("up"); }
    } else if (A.step === "up") {
      deep(Math.max(0, 0.99 - A.t / 0.13));
      if (A.t < 0.13) return;
      S.surfaceBoss(); b.setFrame(P.leap).body.setVelocityY(-430); S.dust(b.x, GROUND, 9); Sfx[S.BC.call](); S.actStep("air");
    } else {
      S.bossTouch();
      if (A.t < 0.15 || !b.body.blocked.down) return;
      S.bossLand(); b.setFrame(P.land);
      if (--A.left > 0) S.actStep("wind"); else S.actStep("rest", 1.8);
    }
  },
  // up its thread and out of sight; its shadow follows Mochi, stops for a moment, and down it comes there. Quicker, its landing
  // shakes stalactites loose
  hang(S, A, b, P, q) {
    const roof = PLAT.VIEW_TOP - 60, h = S.hero, thread = () => {
      const top = PLAT.VIEW_TOP - PLAT.CAM_UP, end = b.y - 105 * S.BC.scale / 0.78;
      (S.bossThread ??= S.add.rectangle(0, top, 3, 1, 0xf2f7fa).setOrigin(0.5, 0).setDepth(b.depth - 0.01)).setPosition(b.x - S.bossSide() * 26, top).setSize(3, Math.max(1, end - top));
    };
    if (A.step === "wind") {
      if (!A.n++) { S.faceHero(); Sfx[S.BC.call](); }
      b.setFrame(P.wind).setScale(S.BC.scale * 1.05, S.BC.scale * (1 - 0.12 * Math.min(1, A.t / 0.3)));
      if (A.t > 0.45 * q) { b.setScale(S.BC.scale).setFrame(P.leap).body.setAllowGravity(false).setVelocity(0, -620); S.dust(b.x, GROUND, 6); Sfx.wind(); S.actStep("up"); }
    } else if (A.step === "up") {
      thread();
      if (b.y > roof && A.t < 1.5) return;
      S.markSpot(b.x); S.actStep("follow");
    } else if (A.step === "follow") {
      const still = A.t > 1.3 * q;
      b.body.reset(still ? b.x : b.x + Phaser.Math.Clamp(S.bossClamp(h.x) - b.x, -4.4, 4.4) * Math.min(3, S.game.loop.delta / 16.7), roof);
      S.bossSafe = S.time.now + 150; S.bossMark.x = b.x; thread();
      if (still && !A.n++) { S.faceHero(); Sfx.noise(0.3, 0.2, 2600, "bandpass", 0, 700); }
      if (A.t > 1.3 * q + 0.5) { b.setFrame(P.leap).body.setVelocityY(800); Sfx[S.BC.call](); S.actStep("drop"); }
    } else {
      thread(); S.bossTouch();
      if (!b.body.blocked.down) return;
      S.bossThread.destroy(); S.bossThread = null;
      S.bossLand(true); b.setFrame(P.land);
      if (S.bossMad) for (const [i, dx] of [-190, 190].entries()) S.fruits.push({ x: S.bossClamp(h.x + dx), next: S.time.now + 250 + i * 260, img: null, shadow: null, once: true });
      if (--A.left > 0) S.actStep("wind"); else S.actStep("rest", 1.8);
    }
  },
  // beats its chest until the durians fall
  rain(S, A, b) {
    if (A.n) return void (A.t > 1.6 && S.actStep("rest", 1.4));
    if (!b.anims.isPlaying) { b.play(S.bk("roar")); Sfx[S.BC.call](); S.cameras.main.shake(700, 0.004); }
    if (A.t < 0.45) return;
    A.n = 1;
    for (const [i, dx] of [0, -150, 150, -300, 300, 75, -75].slice(0, S.bossMad ? 7 : 5).entries()) S.fruits.push({ x: S.bossClamp(S.hero.x + dx), next: S.time.now + i * 230, img: null, shadow: null, once: true });
  },
};
// enemies by level-data type; atlas: the first one loaded wins (the generated art, else a stand-in already in the game)
// kind: walk (paces x0..x1), fly (eases from..to), hop (waits, then hops at Mochi)
const PLAT_ENEMY = {
  acorn: { kind: "walk", atlas: ["acorn", "rat"], scale: 0.42, body: [110, 90], hp: 1, speed: 70 },
  snake: { kind: "walk", atlas: ["snake", "rat"], scale: 0.55, body: [130, 80], hp: 1, speed: 70 },
  bee: { kind: "fly", atlas: ["bee", "hornet"], scale: 0.42, body: [100, 90], hp: 1, speed: 0 },
  squirrel: { kind: "hop", atlas: ["squirrel"], scale: 0.6, body: [100, 100], hp: 2, speed: 200, jump: 450, wake: 380 },
  duckling: { kind: "walk", atlas: ["duckling"], scale: 0.5, body: [100, 100], hp: 1, speed: 85 },
  turkey: { kind: "walk", atlas: ["turkey"], scale: 0.62, body: [130, 120], hp: 2, speed: 115 },
  rooster: { kind: "hop", atlas: ["rooster"], scale: 0.6, body: [100, 120], hp: 2, speed: 230, jump: 480, wake: 420 },
  crab: { kind: "walk", atlas: ["crab"], scale: 0.5, body: [120, 90], hp: 1, speed: 95 },
  turtle: { kind: "walk", atlas: ["turtle"], scale: 0.62, body: [150, 100], hp: 3, speed: 55, shell: "puShell" },
  seagull: { kind: "fly", atlas: ["seagull"], scale: 0.65, body: [110, 80], hp: 1, speed: 0 },
  monkey: { kind: "hop", atlas: ["monkey"], scale: 0.62, body: [90, 110], hp: 2, speed: 200, jump: 450, wake: 400 },
  seahorse: { kind: "hop", atlas: ["seahorse"], scale: 0.62, body: [76, 108], hp: 2, speed: 200, jump: 450, wake: 400 },
  hornbill: { kind: "fly", atlas: ["hornbill"], scale: 0.72, body: [110, 80], hp: 1, speed: 0 },
  // curls up instead of hiding in a shell; ball: the curled picture's width as a share of its frame, and it turns as it rolls
  pangolin: { kind: "walk", atlas: ["pangolin"], scale: 0.7, body: [120, 75], hp: 3, speed: 85, shell: "krBall", ball: 0.52 },
  mudskipper: { kind: "hop", atlas: ["mudskipper"], scale: 0.62, body: [100, 90], hp: 2, speed: 210, jump: 450, wake: 410 },
  horseshoe: { kind: "walk", atlas: ["horseshoe"], cell: [288, 270], scale: 0.5, body: [170, 125], hp: 3, speed: 70, shell: "kmShell", wide: 0.98 },
  kingfisher: { kind: "fly", atlas: ["kingfisher"], scale: 0.7, body: [110, 80], hp: 1, speed: 0 },
  scorpion: { kind: "walk", atlas: ["scorpion"], scale: 0.62, body: [130, 90], hp: 2, speed: 105 },
  cricket: { kind: "hop", atlas: ["cricket"], scale: 0.62, body: [100, 90], hp: 2, speed: 220, jump: 470, wake: 420 },
  bat: { kind: "fly", atlas: ["bat"], scale: 0.68, body: [110, 80], hp: 1, speed: 0 },
};
// terrain art (character/build_kampung.py): the grass surface's row in kp-ground / kp-ledge-*, their size, the ledge's
// lip past the block edge, the tile's width; kp-platform's grass surface row and grass width. The surface rows sit ~10
// px under the grass's top outline: feet on the outline itself looked as if they floated on the grass's back edge
// KP is in world px; the kp-* pictures are ART times that (sharp at the 2.5x+ zoom of a full-height window)
const ART = 3;
// what level 1 teaches (teach): the button, its presses in the demonstration, [from, to] in s, and how long that lasts;
// up: the take-off speeds of its two jumps, px/s; the words on a phone and with a keyboard
const LESSONS = {
  jump: { button: "jump", key: "Space", title: "Lompat dua kali", say: ["Tekan lompat, tekan\nlagi di udara!", "Tekan Space, tekan\nlagi di udara!"], taps: [[0.35, 0.5], [0.72, 0.87]], up: [75, 100], T: 2.3 },
  fire: { button: "fire", key: "C", title: "Kuasa api", say: ["Tekan: api.\nTahan: api besar!", "Tekan C: api.\nTahan: api besar!"], taps: [[0.35, 0.5]], T: 1.7 },
  wau: { button: "jump", key: "Space", title: "Kuasa wau", say: ["Di udara, tahan.\nTekan lagi: naik!", "Di udara, tahan.\nTekan lagi: naik!"], taps: [[0.35, 0.5], [0.72, 2.2]], up: [62, 80], T: 2.8 },
};
// fx-fire.png: how wide the ball in the middle of its cell is (px); its width in the game, thrown at a tap and after a hold
const FIRE = { ball: 58, SMALL: 22, BIG: 42 };
const TEACH = { window: [57, 156, 309, 236], socket: [1068, 273], r: 82, tab: [620, 100], words: [676, 273] }; // where they go on the board, px of teach.png (printed by build_teach.py)
const KP = { TOP: 22, H: 128, LEDGE: 122, LIP: 12, TILE: 540, PLAT_TOP: 28, PLAT_W: 180, PLAT_X: 4 };
// a level's terrain and scenery art (LEVELS[n].art): key prefix, grass surface row of its ground (KP.TOP for kp).
// The sky, coin, mist, flags and sign are kp's in every level; ko-platform is drawn on kp-platform's frame.
const PLAT_ART = { kp: { TOP: 22 }, ko: { TOP: 26, behind: true, mirror: ["Mountains"] }, kb: { TOP: 41, mirror: ["Mountains"] },
  kr: { TOP: 61, behind: true, mirror: ["Mountains", "Fields"] }, km: { TOP: 15, behind: true, mirror: ["Mountains", "Fields"] },
  kv: { TOP: 6, behind: true, mirror: ["Sky", "Mountains", "Fields"], back: 0x3d4241, leaf: "kvWeb", face: 40, drop: "kvSpike", bits: 0xe4d8bc } }; // TOP: build_terrain.py prints ko's and kr's (straw and ferns stand above the feet)
// back: the colour behind everything (the sky's top); leaf, drop: what flings Mochi up and what falls, where not a leaf and a durian; face: how far under the picture's top the leaf throws him; bits: what it breaks into
// behind: raised blocks stand behind the floor, whose straw or moss covers their foot (kp's and kb's are drawn over it)

// the scenery moves: the sky drifts (px/s), the front plants sway and water glints; hills, trees and houses stand still
// (a wind over their greens made whole hillsides slide about behind their own trunks). Per layer picture: rows (share
// of its height) the wind is full at and none below, its reach in art px; water: glints and ripples from this row down,
// on every pixel there or (blue) only blue ones; fall: a waterfall's box (x0, y0, x1, y1), light running down it
const SKY_DRIFT = 5;
const WIND = {
  kpFront: { top: 0.55, base: 0.95, amp: 7 }, koFront: { top: 0.65, base: 0.9, amp: 7 }, kbFront: { top: 0.55, base: 0.9, amp: 7 }, krFront: { top: 0.55, base: 0.95, amp: 7 }, kmFront: { top: 0.62, base: 0.97, amp: 7 }, kvFront: { top: 0.62, base: 0.95, amp: 5 },
  koMountains: { fall: [0.53, 0.38, 0.59, 0.82] }, krMountains: { fall: [0.735, 0.42, 0.765, 0.59] },
  kbMountains: { water: 0.54 }, krFields: { water: 0.6, blue: true }, kmMountains: { water: 0.62 }, kmFields: { water: 0.68 }, kmWater: { water: 0.06 },
};

// small animals in the scenery (build_life.py), per art: move (how they go, see moveLife), n of them, w world px wide,
// y, f the share of the camera's scroll they follow, depth between the layers. They are scenery: nothing touches them
const LIFE = {
  kp: { move: "flutter", n: 4, w: 24, y: 225, f: 0.55, d: -9.5 },
  ko: { move: "flock", n: 3, w: 30, y: 118, f: 0.25, d: -10.5 },
  kb: { move: "leap", n: 1, w: 100, y: 279, f: 0.18, d: -10.5, gap: 0.6 }, // y: the splash, on the sea behind the beach
};

// one small shader per layer picture, made the first time a level shows it. null where there is no WebGL: it stands still
function windPipeline(game, key, w, h) {
  const W = WIND[key], P = game.renderer.pipelines;
  if (!W || !P) return null;
  const name = "wind-" + key, f = v => Number(v).toFixed(4);
  if (P.has(name)) return name;
  const fragShader = `
#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
uniform sampler2D uMainSampler;
uniform float uTime;
varying vec2 outTexCoord;
varying float outTintEffect;
varying vec4 outTint;
void main() {
  vec2 uv = outTexCoord, size = vec2(${f(w)}, ${f(h)}), px = uv * size;
  vec4 a = texture2D(uMainSampler, uv);
  vec4 c = a;
${W.amp ? `  float reach = ${f(W.amp)} * (1.0 - smoothstep(${f(W.top)}, ${f(W.base)}, uv.y)) * smoothstep(0.0, 0.03, min(uv.x, 1.0 - uv.x));
  c = texture2D(uMainSampler, uv + vec2(reach * sin(uTime * 1.2 + px.x * 0.003) / size.x, 0.0)); // long waves: a leaf leans, it does not stretch
` : ""}${W.water ? `  float wet = smoothstep(${f(W.water)}, ${f(W.water + 0.03)}, uv.y)${W.blue ? " * smoothstep(0.08, 0.2, a.b - a.r)" : ""};
  vec4 r = texture2D(uMainSampler, uv + vec2(sin(px.y * 0.09 + uTime * 1.7) * 5.0, sin(px.x * 0.015 + uTime) * 2.0) / size);
  float glint = smoothstep(0.55, 0.9, r.r) * sin(uTime * 2.6 + px.x * 0.03 + px.y * 0.11);
  c = mix(c, vec4(min(r.rgb * (1.0 + 0.22 * glint), r.aaa), r.a), wet);
` : ""}${W.fall ? `  vec4 box = vec4(${W.fall.map(f).join(", ")});
  float in_ = step(box.x, uv.x) * step(uv.x, box.z) * step(box.y, uv.y) * step(uv.y, box.w) * smoothstep(0.6, 0.85, a.r);
  c.rgb = min(c.rgb * (1.0 - in_ * 0.13 * (0.5 + 0.5 * sin(px.y * 0.09 - uTime * 9.0 + sin(px.x * 0.25) * 3.0))), c.aaa);
` : ""}  gl_FragColor = c * vec4(outTint.bgr * outTint.a, outTint.a);
}`;
  const pipe = new Phaser.Renderer.WebGL.Pipelines.SinglePipeline({ game, fragShader });
  pipe.onPreRender = function () { this.set1f("uTime", (game.loop.time / 1000) % 3600); };
  P.add(name, pipe);
  return name;
}

const PlatformMixin = {
  // what the camera shows of the world, at rest: its top, height and width
  viewTop() { return PLAT.VIEW_TOP; },
  viewH() { return PLAT.VIEW; },
  viewMid() { return this.viewTop() + this.viewH() / 2; },
  worldW() { return this.viewW() * this.viewH() / H; },
  padRoom() { return this.touch ? PLAT.PAD_ROOM : 0; },
  lead() { const W = this.worldW(); return this.touch ? Phaser.Math.Clamp(W / 2 - PLAT.PAD_CLEAR, 0, W * PLAT.LOOK) : W * PLAT.LOOK; },

  drawPlatWorld() {
    const LV = this.LV = this.L.data, A = this.art = this.L.art || "kp";
    WORLD = LV.width;
    // parallax: each layer repeats sideways and moves at its share of the camera's scroll; the plants pass in front
    // of the terrain faster than it, along the bottom (half size: their leaves stay below the grass line).
    // Each is a row of plain copies of its picture kept under the camera (scrollParallax), not a TileSprite: that
    // copies its picture into a power-of-two canvas (4096 wide for these, the limit on many phones), and its
    // up-and-down repeat drew the picture's bottom row as a line along its top.
    // fy: share of the camera's rise the layer follows (the sky stays put on screen, the rest drop away by depth)
    // The cave has a wall of its own for a sky: it does not drift
    const skyKey = this.textures.exists(A + "Sky") ? A + "Sky" : "kpSky";
    this.parallax = [[skyKey, 0.04, 0, -12, 1], [A + "Mountains", 0.18, 0.18, -11, 1], [A + "Fields", 0.42, 0.42, -10, 1], [A + "Front", 1.2, 1.2, 6, 0.5]].map(([key, f, fy, d, s]) => {
      const t = this.textures.get(key).getSourceImage(), sky = key === skyKey, h = sky ? PLAT.VIEW : H * s, sc = h / t.height;
      // mirror (PLAT_ART): a picture whose ends do not join: every other copy is drawn flipped, each end meets its mirror
      return { key, f, fy, d, sc, y0: sky ? PLAT.VIEW_TOP : H - h, tw: t.width * sc, imgs: [], pipe: windPipeline(this.game, key, t.width, t.height), mirror: PLAT_ART[A].mirror?.includes(key.slice(A.length)) };
    });
    const C = LIFE[A], key = A + "Life";
    this.life = [];
    if (!C || !this.textures.exists(key)) return;
    const leap = C.move === "leap";
    if (!this.anims.exists(key)) this.anims.create({ key, frames: this.anims.generateFrameNumbers(key), frameRate: 24, repeat: leap ? 0 : -1 });
    for (let i = 0; i < C.n; i++) {
      const a = this.add.sprite(0, 0, key).setDepth(C.d).setOrigin(0.5, leap ? 1 : 0.5);
      a.setScale(C.w * (1 - i * 0.12) / a.width);
      if (!leap) a.play(key).anims.setProgress(i / C.n); // not all on the same beat
      this.life.push(a);
    }
  },

  // every frame, once the camera has its scroll (followupdate): the layers sit under it, their pictures scroll at f
  scrollParallax() {
    // the view's top left in the world: scroll is offset from it by the zoom (worldView is a frame behind here)
    const c = this.cameras.main, k = 1 - 1 / c.zoom;
    const drift = this.time.now / 1000 * SKY_DRIFT;
    const x = c.scrollX + c.width * c.originX * k, y = c.scrollY + c.height * c.originY * k, w = c.width / c.zoom;
    for (const L of this.parallax) {
      while (L.imgs.length < Math.ceil(w / L.tw) + 1) {
        const im = this.add.image(0, 0, L.key).setOrigin(0).setScale(L.sc).setDepth(L.d);
        if (L.pipe) im.setPipeline(L.pipe);
        L.imgs.push(im);
      }
      const at = x * L.f + (L.key === "kpSky" ? drift : 0);
      const m = (at % L.tw + L.tw) % L.tw, x0 = x - m; // the picture moves at f of the camera's scroll
      // the first copy's number along the row: odd ones are flipped. From m, not floor(x*f/tw): at the start x is a
      // hair below 0, m rounds to 0 but floor gave -1, and the first copy showed flipped until Mochi moved
      const n = Math.round((at - m) / L.tw);
      L.imgs.forEach((im, i) => im.setPosition(x0 + i * L.tw, L.y0 + (y - PLAT.VIEW_TOP) * (1 - L.fy)).setFlipX(L.mirror && (n + i) % 2 !== 0).setVisible(!this.inRoom));
    }
    this.moveLife(x, y, w);
  },

  // the scenery's animals, under a view whose left top is x, y and width w. They go round a strip wider than the view
  moveLife(x, y, w) {
    const C = LIFE[this.art], t = this.time.now / 1000, span = Math.max(1300, w + 200);
    this.life.forEach((a, i) => {
      let u, v = 0;
      if (C.move === "flutter") { // each wanders about its own spot
        const p = t * 0.45 + i * 2.1;
        u = i * span / C.n + Math.sin(p) * 70 + Math.sin(p * 2.7) * 18;
        v = Math.sin(p * 1.9) * 26 + Math.sin(t * 5 + i) * 4 - (i % 2) * 34;
        a.setFlipX(Math.cos(p) * 70 + Math.cos(p * 2.7) * 48.6 < 0);
      } else if (C.move === "flock") { // the first leads, the others behind it to either side
        u = t * 42 - i * 36; v = Math.sin(t * 1.4 + i) * 5 + (i % 2 ? 18 : i * -7);
      } else { // a jump every few seconds, where the sea shows between the beach's boats and huts (gap: a share of its picture)
        const F = this.parallax[2], gaps = F.imgs.map(im => im.x + F.tw * C.gap - x).filter(g => g > 40 && g < w - 40);
        if (!a.anims.isPlaying && t > (a.next || 0) && gaps.length) {
          a.next = t + 2.5 + Math.random() * 2; a.u = x * C.f + 100 + Phaser.Utils.Array.GetRandom(gaps);
          a.setFlipX(Math.random() < 0.5).play(this.art + "Life");
        }
        u = a.u || 0;
      }
      a.setPosition(x - 100 + (((u - x * C.f) % span) + span) % span, C.y + v + (y - PLAT.VIEW_TOP) * (1 - C.f));
      a.setVisible(!this.inRoom && (C.move !== "leap" || a.anims.isPlaying));
    });
  },

  // a block's grass top at top, x0..x1: rounded ends with whole ground tiles between, all stretched sideways to fit
  // (the ends run on into the tile, so no seam shows). Plain dark soil behind fills what the art leaves below.
  // the fill under the floor: the colour of the floor picture's bottom rows (the beach's is short: its fill shows
  // between the front plants), worked out once per art
  floorFill(A) {
    this.fills ??= {};
    if (this.fills[A] !== undefined) return this.fills[A];
    const im = this.textures.get(A + "Ground").getSourceImage(), c = document.createElement("canvas");
    c.width = im.width; c.height = im.height;
    const g = c.getContext("2d"); g.drawImage(im, 0, 0);
    const d = g.getImageData(0, Math.round(im.height * 0.8), im.width, Math.round(im.height * 0.12)).data, t = [0, 0, 0, 0];
    for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 250) { t[0] += d[i]; t[1] += d[i + 1]; t[2] += d[i + 2]; t[3]++; }
    return (this.fills[A] = t[3] ? (t[0] / t[3] << 16) | (t[1] / t[3] << 8) | (t[2] / t[3]) : 0x6e3a17);
  },

  drawBlock(x0, x1, top) {
    const A = this.art, tex = k => this.textures.get(A + k).getSourceImage().width / ART;
    const ledge = tex("LedgeL"), TILE = tex("Ground"), d = PLAT_ART[A].behind && top < GROUND ? -0.5 : 0; // KP.LEDGE and KP.TILE, as exported
    const w = x1 - x0 + 2 * KP.LIP, ends = ledge + tex("LedgeR");
    let n = Math.max(0, Math.round((w - ends) / TILE));
    if (n > 0 && w / (ends + n * TILE) < 0.75) n--; // squashing more than this crowds the rocks
    const sx = (w + (n + 1) / 2) / (ends + n * TILE), TOP = PLAT_ART[A].TOP; // the pieces lap half a px: edge to edge, a hairline showed between them
    // kp's picture is 106 px deep under the feet: a hill taller than that (top 164) would end in mid-air over the flat
    // fill, so it is drawn deeper, down to the floor's grass. A `behind` floor reaches the view's bottom the same way
    const deep = this.textures.get(A + "Ground").getSourceImage().height / ART - TOP;
    const sy = Math.max(1, ((top < GROUND ? GROUND - 4 : PLAT_ART[A].behind ? H : 0) - top) / deep), y = top - TOP * sy;
    let x = x0 - KP.LIP;
    // under the floor only: the picture stops 10 px short of the view's bottom; kept 30 px in from each end, where the
    // picture's bottom corners round off over a pit. Not behind a raised block, whose picture always reaches the
    // floor's grass: its rounded bottom corners showed the flat fill at the sides
    if (top >= GROUND && !PLAT_ART[A].behind) this.add.graphics().setDepth(-1).fillStyle(this.floorFill(A), 1).fillRect(x0 + 30, top + 80, x1 - x0 - 60, H - top);
    this.add.image(x, y, A + "LedgeL").setOrigin(0).setScale(sx / ART, sy / ART).setDepth(d); x += ledge * sx - 0.5;
    for (let i = 0; i < n; i++, x += TILE * sx - 0.5) this.add.image(x, y, A + "Ground").setOrigin(0).setScale(sx / ART, sy / ART).setDepth(d);
    this.add.image(x, y, A + "LedgeR").setOrigin(0).setScale(sx / ART, sy / ART).setDepth(d);
  },

  createPlat() {
    const LV = this.LV, h = this.hero;
    this.physics.world.setBoundsCollision(true, true, false, false); // open top, open bottom: pits fall out of the world
    this.solids = []; this.oneWays = []; this.movers = []; this.surfaces = [];
    this.floats = { "1UP": [this.newFloat("1UP", "#7dff8a")] };
    for (const p of [50, 100, 200, 400, 500, 800, 1000, 1600, 2000]) this.floats[p] = [this.newFloat(String(p), "#ffffff")];
    const solid = (x0, x1, top, bare) => { // bare: not drawn
      const z = this.add.zone((x0 + x1) / 2, (top + H + 200) / 2, x1 - x0, H + 200 - top);
      this.physics.add.existing(z, true);
      this.solids.push(z); this.surfaces.push({ x0, x1, top });
      if (!bare) this.drawBlock(x0, x1, top);
    };
    for (const [x0, x1] of LV.ground) solid(x0 || -this.padRoom() * 1.2, x1, GROUND);
    for (const [x0, x1, top] of LV.hills) solid(x0, x1, top);
    this.river = this.textures.exists(this.art + "Water");
    if (this.river) this.pourRiver();
    this.createSecret(solid);
    for (const p of LV.platforms) {
      // the picture's grass reaches 8 px past each end; body offsets are in texture px (ART per KP px), scaled with it.
      // 40 deep (one-way, so only its top counts): a fast fall on a slow frame can't step over it
      const w = p.x1 - p.x0, sc = (w + 16) / KP.PLAT_W;
      const img = this.physics.add.image(p.x0 - 8 - KP.PLAT_X * sc, p.top - KP.PLAT_TOP * sc, this.art + (p.sink ? "Hull" : "Platform")).setOrigin(0).setScale(sc / ART).setDepth(1);
      img.body.setAllowGravity(false).setImmovable(true).setSize(w / sc * ART, 40 / sc * ART).setOffset((KP.PLAT_X + 8 / sc) * ART, KP.PLAT_TOP * ART);
      img.body.friction.x = 0; // riders are carried by stepMovers, not by the physics too
      this.oneWays.push(img);
      if (p.move || p.sink) this.movers.push({ img, p });
      else { img.body.moves = false; this.surfaces.push({ x0: p.x0, x1: p.x1, top: p.top }); }
    }
    // one-way: only from above, not rising (or, on a rising platform, not rising faster than it: it lends its speed
    // to its rider),
    // feet at or over the top last step
    if (this.room?.boat) { this.oneWays.push(this.room.boat.img); this.movers.push(this.room.boat); }
    const fromAbove = (o, p) => this.time.now >= this.dropUntil && o.body.velocity.y >= Math.min(0, p.body.velocity.y) - 1 && o.body.prev.y + o.body.height <= p.body.y + 8 + Math.abs(p.body.deltaY());
    this.physics.add.collider(h, this.solids);
    this.physics.add.collider(h, this.oneWays, null, fromAbove);
    this.createBlocks(fromAbove);
    this.createHazards();
    this.platT = 0; this.rideAt = 0; this.dropUntil = 0;
    this.physics.world.on("worldstep", d => this.stepMovers(d)); // per physics step: several can run in one frame

    // sign, checkpoints, gate
    // still surfaces only: a mover's body is not in place yet while the level is built
    const topAt = x => this.surfaceTopAt(x, 0, true) ?? GROUND;
    this.add.image(LV.sign, topAt(LV.sign) + 4, "kpSign").setOrigin(0.5, 1).setScale(0.7 / ART).setDepth(1);
    const flag = this.textures.get("kpFlag"); // two 128x192 frames (times ART): lowered, raised
    if (!flag.has("down")) { flag.add("down", 0, 0, 0, 128 * ART, 192 * ART); flag.add("up", 0, 128 * ART, 0, 128 * ART, 192 * ART); }
    this.checkpoints = LV.checkpoints.map(x => {
      const f = this.add.image(x, topAt(x) + 4, "kpFlag", "down").setOrigin(0.5, 1).setScale(0.6 / ART).setDepth(1);
      f.cpX = x; f.on = false;
      return f;
    });
    // each level's own gate (build_gates.py): its first frame shut, the last one open. Shut until the boss is down: openGate
    this.gate = this.add.sprite(LV.gate, topAt(LV.gate) + 6).setOrigin(0.5, 1).setDepth(1).setVisible(false);
    this.whenHere([this.art + "Gate"], () => {
      this.gate.setTexture(this.art + "Gate").setVisible(true);
      this.gate.setScale(PLAT.GATE_H[this.art] / this.gate.height).setFrame(this.BC ? 0 : this.gate.texture.frameTotal - 2);
    });

    // coins and hibiscus
    const pts = [];
    for (const c of [...LV.coins, ...this.secretCoins]) {
      if (c.line) { const [x0, x1, y, n] = c.line; for (let i = 0; i < n; i++) pts.push([x0 + (x1 - x0) * i / Math.max(1, n - 1), y]); }
      else { const [x0, x1, base, peak, n] = c.arc; for (let i = 0; i < n; i++) { const t = i / (n - 1); pts.push([x0 + (x1 - x0) * t, base - (base - peak) * 4 * t * (1 - t)]); } }
    }
    if (!this.anims.exists("coinSpin")) this.anims.create({ key: "coinSpin", frames: this.anims.generateFrameNumbers("kpCoinSpin"), frameRate: 8, repeat: -1 });
    this.coins = pts.map(([x, y], i) => this.add.sprite(x, y, "kpCoinSpin").setScale(28 / 64 / ART).setDepth(2).play({ key: "coinSpin", startFrame: i % 4 }));
    this.coinsTotal = this.coins.length + this.blockCoins;
    const fk = "kpMist", fs = 72 / this.textures.get(fk).getSourceImage().height; // 72 px tall with its glow: the bottle ~48 px
    this.flowers = LV.flowers.map(([x, y]) => this.add.image(x, y, fk).setScale(fs).setDepth(2));
    // one tween per bottle: picking one up kills its tweens, and a shared tween would stop them all
    this.flowers.forEach((f, i) => {
      this.tweens.add({ targets: f, y: "-=6", duration: 900, yoyo: true, repeat: -1, ease: "Sine.easeInOut", delay: i * 170 });
      this.tweens.add({ targets: f, angle: 8, duration: 1300, yoyo: true, repeat: -1, ease: "Sine.easeInOut", delay: i * 170 });
    });
    this.coinCount = 0; this.flowerCount = 0; this.score = 0;

    this.createEnemies();
    this.boss = null; this.bossUnder = false; this.gateOpen = false; // the scene object is reused on restart
    this.inArena = false; this.story = null; this.storyTold = false; this.talk = null; this.haze = null;
    this.heroHP = HERO_HP; this.heroKO = false; this.invulnUntil = 0; this.mana = MANA_MAX; this.manaFlash = 0;
    this.bossMode = "wait"; // keeps the boss bar hidden
    if (this.BC) this.whenHere([this.BC.atlas, this.BC.atlas + "Idle"], () => {
      this.createAnims(); this.createBoss(this.solids);
      if (this.inRoom) { this.bossBody = true; this.boss.body.enable = false; } // as setRoom does
    });
    this.timeLeft = LV.time; this.over = false;
    this.respawn = { x: LV.start, y: GROUND };
    h.setPosition(LV.start, GROUND);
    this.lastGround = 0; this.jumpBuffer = 0; this.jumping = false; this.holdDir = 0; this.holdSince = 0;
    this.wasGround = true; this.airVy = 0; this.landUntil = 0;
    this.jumpCut = false; this.thrown = false; this.stompChain = 0; this.stompSafe = 0; this.skidDust = 0; this.skidding = false;
    this.leadDir = 1; this.leadTurn = 0; this.lookV = 0; // the camera's lead: the way Mochi has been moving (right at the start)
    this.lookX = -this.lead(); this.camSet = false;
    // the camera may rise above the level when Mochi jumps high (followOffset y, set in aimCamera)
    this.cameras.main.setBounds(-this.padRoom(), -PLAT.CAM_UP, WORLD + this.padRoom(), PLAT.CAM_UP + PLAT.VIEW_TOP + PLAT.VIEW).startFollow(h, true, 0.1, 0.3, this.lookX, 0);
    this.cameras.main.on("followupdate", this.scrollParallax, this).on("followupdate", this.blurView, this);
    this.events.on("postupdate", this.aimCamera, this).once("shutdown", () => this.events.off("postupdate", this.aimCamera, this));
    // no pixel snapping here: it rounds Mochi and a moving platform separately, so a rider flickered by a pixel
    this.cameras.main.setRoundPixels(false);
    this.cameras.main.setBackgroundColor(PLAT_ART[this.art].back ?? 0x3494e1); // kp-sky's top colour: a rising camera can lead the sky by a pixel
    this.createPlatHud();
    this.drawHud();
    this.lesson = null; this.lessons = []; this.learnt = new Set();
    this.teach("jump", 2.4); // once the level's sign has gone up
    if (/[?&]check\b/.test(location.search)) this.checkLevel();
  },

  // the river in every gap, in front of whoever falls in: copies of its picture, the last one cut to fit
  pourRiver() {
    const key = this.art + "Water", t = this.textures.get(key).getSourceImage(), pipe = windPipeline(this.game, key, t.width, t.height), w = t.width / ART;
    this.LV.ground.forEach(([, end], i, G) => {
      if (!G[i + 1]) return;
      const to = G[i + 1][0] - KP.LIP + 3; // just under the ends of the two banks
      for (let x = end + KP.LIP - 3; x < to; x += w) {
        const im = this.add.image(x, GROUND + PLAT.RIVER, key).setOrigin(0).setScale(1 / ART).setDepth(3.4).setCrop(0, 0, Math.min(w, to - x) * ART, t.height);
        if (pipe) im.setPipeline(pipe);
      }
    });
  },

  // highest surface top at x that is at or below y (null: a pit)
  surfaceTopAt(x, y, still) {
    let best = null;
    const take = (x0, x1, top) => { if (x >= x0 && x <= x1 && top >= y - 4 && (best === null || top < best)) best = top; };
    for (const s of this.surfaces) take(s.x0, s.x1, s.top);
    if (!still) for (const m of this.movers) { const b = m.img.body; take(b.x, b.x + b.width, b.y); }
    return best;
  },

  createEnemies() {
    this.enemies = this.LV.enemies.map(e => {
      const C = PLAT_ENEMY[e.type], atlas = C.atlas.find(a => this.textures.exists(a));
      const [bw, bh] = C.body, [cw, feet] = C.cell || [192, 180], fly = C.kind === "fly";
      const x = fly ? e.from[0] : e.x ?? (e.x0 + e.x1) / 2, y = fly ? e.from[1] : (e.top ?? GROUND);
      const m = this.physics.add.sprite(x, y, atlas, "idle_0").setOrigin(0.5, fly ? 0.6 : feet / cw).setScale(C.scale).setDepth(2);
      m.body.setSize(bw, bh).setOffset((cw - bw) / 2, fly ? cw * 0.6 - bh / 2 : feet - bh);
      if (fly) { m.body.setAllowGravity(false); m.body.moves = false; }
      else { this.physics.add.collider(m, this.solids); this.physics.add.collider(m, this.blockGroup, (m, b) => {
        if (m.mode === "roll" && (m.body.touching.left || m.body.touching.right) && this.time.now - b.bumpAt > 300) this.bumpBlock(b, this.time.now);
      }, (m, b) => !b.hidden); this.physics.add.collider(m, this.oneWays, null, (o, p) => o.body.velocity.y >= 0 && o.body.prev.y + o.body.height <= p.body.y + 8); }
      Object.assign(m, { E: e, C, atlas, hp: C.hp, mode: C.kind === "hop" ? "wait" : "go", dir: -1, hurtUntil: 0, nextHop: 0, hopAt: 0, t: Math.random() * 6 });
      m.play(this.anims.exists(`${atlas}_walk`) ? `${atlas}_walk` : this.anims.exists(`${atlas}_fly`) ? `${atlas}_fly` : `${atlas}_idle`);
      m.anims.setProgress(Math.random()); // out of step with each other: in step they moved like one machine
      return m;
    });
  },

  updateEnemies(dt) {
    const h = this.hero, now = this.time.now, hb = this.inset(h.body, 12);
    const v = this.cameras.main.worldView, reach = v.width / 2 + 600; // further than a rolling shell gets (updateShell)
    for (const m of this.enemies) {
      if (m.mode === "dead") continue;
      const E = m.E, C = m.C, dx = h.x - m.x;
      if (m.shellImg) { this.updateShell(m, now, hb); continue; }
      const rests = Math.abs(m.x - v.centerX) > reach; // far out of view: no moving, no picture (level 4 has 75 of them)
      if (rests !== !!m.rests) { m.rests = rests; m.body.enable = !rests; m.setVisible(!rests); if (rests) m.anims.pause(); else m.anims.resume(); }
      if (rests) continue;
      if (now < m.hurtUntil) { m.body.setVelocityX(m.body.velocity.x * 0.9); }
      else if (C.kind === "walk") {
        // turns at either end of its walk, or at a wall (a hill) in the way (the snake walks the same way)
        const { left, right } = m.body.blocked;
        if (left && E.x1 - m.x < 120 || right && m.x - E.x0 < 120) m.E = this.walkFrom(m, left ? 1 : -1);
        if (m.x <= m.E.x0 || left) m.dir = 1; else if (m.x >= m.E.x1 || right) m.dir = -1;
        m.body.setVelocityX(m.dir * C.speed); m.setFlipX(m.dir < 0);
        if (m.anims.currentAnim?.key !== `${m.atlas}_walk` && this.anims.exists(`${m.atlas}_walk`)) m.play(`${m.atlas}_walk`); // back from hurt
      } else if (C.kind === "fly") { // eases between its two points and bobs
        m.t += dt;
        const period = Math.hypot(E.to[0] - E.from[0], E.to[1] - E.from[1]) / 60, k = (1 - Math.cos(m.t * Math.PI * 2 / period)) / 2;
        const tx = E.from[0] + (E.to[0] - E.from[0]) * k, ty = E.from[1] + (E.to[1] - E.from[1]) * k + Math.sin(m.t * 5) * 8;
        m.setFlipX(tx < m.x - 0.5 ? true : tx > m.x + 0.5 ? false : m.flipX);
        m.setPosition(tx, ty); // body.moves is off: the body follows the sprite
      } else this.updateHopper(m, dx, now);
      if (m.y > H + 100) { m.mode = "dead"; m.body.enable = false; m.setVisible(false); continue; } // hopped into a pit
      if (this.down || this.won) continue;
      // landing on it: a stomp. Otherwise touching it hurts (not just after a stomp: the bounce may still be leaving it)
      if (this.stomping(m)) { if (C.shell) this.stomp(m, () => this.shellUp(m)); else this.stomp(m); continue; }
      if (now >= this.stompSafe && this.overlaps(hb, m.body)) {
        this.hitHero(Math.sign(dx) || 1, 1, m.x);
        if (C.kind !== "fly") { m.body.setVelocityX(-Math.sign(dx) * 140); m.hurtUntil = now + 300; m.dir = -Math.sign(dx) || m.dir; }
      }
    }
  },

  // m was knocked or kicked past a hill that now shuts it out of its walk (it turned on the spot every frame): a new walk
  // as long, from that hill the way dir points, up to the next higher hill or a pit
  walkFrom(m, dir) {
    const x = m.x, W = m.E.x1 - m.E.x0, side = dir > 0 ? 0 : 1, ground = this.LV.ground.find(([a, b]) => x >= a && x <= b);
    const ends = this.LV.hills.filter(h => h[2] < m.body.bottom - 8).map(h => h[side]);
    if (ground) ends.push(ground[1 - side]);
    let room = Math.min(W, ...ends.map(e => (e - x) * dir).filter(d => d > 0).map(d => d - 40));
    if (room < 60) room = W; // a ledge too short to pace on: off it, or to and fro between two walls
    return { ...m.E, x0: dir > 0 ? x : x - room, x1: dir > 0 ? x + room : x };
  },

  // hides in its shell: the enemy's sprite is hidden (its body stays, and moves) and the shell picture sits on the body
  shellUp(m) {
    const now = this.time.now;
    m.mode = "shell"; m.shellAt = now; m.kickSafe = now + PLAT.SHELL_SAFE; m.hurtUntil = 0; m.hopAt = 0;
    m.body.setVelocityX(0);
    if (!m.shellImg) {
      m.shellImg = this.add.image(m.x, m.body.bottom, m.C.shell).setOrigin(0.5, m.C.ball ? 0.5 : 0.97).setDepth(2);
      m.shellImg.setScale(m.displayWidth * (m.C.ball || m.C.wide || 0.5) / m.shellImg.width); // the shell on the walking turtle's back is half its frame; the horseshoe crab's (wide) has its tail too
    }
    m.shellImg.setTexture(m.C.shell).setFlipX(m.flipX).setAngle(0);
    m.setVisible(false);
  },

  kickShell(m, dir) {
    const now = this.time.now;
    m.mode = "roll"; m.dir = dir; m.chain = 0; m.kickSafe = now + PLAT.SHELL_SAFE;
    m.shellImg.setTexture(m.C.shell);
    Sfx.kick(); this.dust(m.x, m.body.bottom, 4);
    this.addScore(PLAT.SCORE.kill, m.x, m.y - 50);
  },

  // back out of its shell, walking
  shellDown(m) {
    m.shellImg.destroy(); m.shellImg = null;
    m.mode = "go"; m.hp = m.C.hp; m.setVisible(true).setAlpha(1);
    m.play(`${m.atlas}_walk`);
  },

  updateShell(m, now, hb) {
    const b = m.body, img = m.shellImg, h = this.hero;
    img.setPosition(b.center.x, m.C.ball ? b.bottom - img.displayHeight / 2 : b.bottom);
    if (m.y > H + 100) { img.destroy(); m.shellImg = null; m.mode = "dead"; b.enable = false; return; } // slid into a pit
    if (m.mode === "shell") {
      b.setVelocityX(b.velocity.x * 0.8);
      const t = now - m.shellAt;
      if (t > PLAT.SHELL_WAKE - 1200) { img.setTexture(m.C.shell + "Peek"); img.x += Math.sin(now / 25) * 2; } // peeks out, shaking
      if (t > PLAT.SHELL_WAKE) return this.shellDown(m);
    } else {
      if (b.blocked.left || b.blocked.right) { m.dir = b.blocked.left ? 1 : -1; Sfx.clack(); this.dust(b.center.x, b.bottom, 3); }
      b.setVelocityX(m.dir * PLAT.SHELL_V);
      if (m.C.ball) img.rotation += m.dir * PLAT.SHELL_V * this.game.loop.delta / 1000 / (img.displayHeight / 2);
      else img.setFlipX(m.dir < 0).setAngle(Math.sin(now / 35) * 5);
      // everything in its way is knocked out: the points double each time, past STOMP_MAX an extra life
      for (const o of this.enemies) if (o !== m && o.mode !== "dead" && this.overlaps(b, o.body)) {
        m.chain++;
        const pts = PLAT.SCORE.kill * 2 ** (m.chain - 1);
        if (pts > PLAT.SCORE.STOMP_MAX) this.oneUp(o.x, o.y - 60); else this.addScore(pts, o.x, o.y - 60);
        o.hp = 1; this.hitEnemy(o, m.dir, true);
      }
      if (this.boss && this.bossMode !== "dead" && this.bossMode !== "wait" && this.overlaps(b, this.boss.body) && now > (m.bossHitAt || 0)) {
        m.bossHitAt = now + 500; m.dir = -m.dir; this.strikeBoss();
      }
      // far out of view: gone, so it can't clear the level ahead unseen
      const v = this.cameras.main.worldView;
      if (m.x < v.x - 500 || m.x > v.right + 500) { img.destroy(); m.shellImg = null; m.mode = "dead"; b.enable = false; m.setVisible(false); return; }
    }
    if (this.down || this.won) return;
    if (this.stomping(m)) { // landing on it: a sliding shell stops, a still one is kicked
      this.stomp(m, () => { if (m.mode === "roll") { this.shellUp(m); Sfx.kick(); } else this.kickShell(m, Math.sign(m.x - h.x) || 1); });
      return;
    }
    if (!this.overlaps(hb, b) || now < m.kickSafe) return;
    if (m.mode === "shell") this.kickShell(m, Math.sign(m.x - h.x) || 1); // walked into: kicked
    else if (now >= this.stompSafe) this.hitHero(Math.sign(h.x - m.x) || 1, 1, m.x);
  },

  // the squirrel: waits, then hops at Mochi with a crouch before each leap (the boss levels' monster hop)
  updateHopper(m, dx, now) {
    const C = m.C, ground = m.body.blocked.down || m.body.touching.down;
    if (m.mode === "wait") { if (Math.abs(dx) < C.wake) { m.mode = "hop"; m.nextHop = now + 300; } return; }
    if (!ground) { m.anims.stop(); m.setFrame("leap_0"); m.wasAir = true; return; }
    if (m.wasAir) { m.wasAir = false; m.body.setVelocityX(0); m.anims.stop(); m.setFrame("land_0"); m.landUntil = now + 160; return; }
    if (m.hopAt) { if (now >= m.hopAt) { m.hopAt = 0; m.body.setVelocity(this.leapSpeed(m, Math.sign(dx)), -C.jump); } return; }
    if (now >= m.nextHop && !this.down) { m.setFlipX(dx < 0).anims.stop(); m.setFrame("crouch_0"); m.hopAt = now + 220; m.nextHop = now + 1100 + Math.random() * 500; }
    else if (now >= m.landUntil && !m.anims.isPlaying) { m.body.setVelocityX(0); m.play(`${m.atlas}_idle`); }
  },

  // how fast m leaps sideways: to land short of the end of the ground it is on, else it leapt into the pit after a Mochi on
  // a platform. At the edge it hops on the spot
  leapSpeed(m, dir) {
    const { speed, jump } = m.C, ground = this.LV.ground.find(([a, b]) => m.x > a - 60 && m.x < b + 60);
    if (!ground) return 0;
    const drop = Math.max(0, GROUND - m.body.bottom), t = (jump + Math.sqrt(jump * jump + 2 * GRAVITY * drop)) / GRAVITY; // down to the floor, off a hill too
    const room = dir > 0 ? ground[1] - 45 - m.x : m.x - ground[0] - 45;
    return dir * Math.min(speed, Math.max(0, room) / t);
  },

  inset(b, d) { return { x: b.x + d, y: b.y + d, width: b.width - 2 * d, height: b.height - 2 * d }; },
  overlaps(a, b) { return a.x < b.x + b.width && b.x < a.x + a.width && a.y < b.y + b.height && b.y < a.y + a.height; },

  // a move of Mochi's lands: a throw is fire alone, the others are the claw's
  platStrike() {
    const { throwing } = this;
    this.throwing = null;
    if (throwing) return this.shootFire(throwing === "big");
    this.struck = new Set();
    this.strikeFx(); this.sweep();
  },

  // the claw (or the foot) lands on every enemy inside a box in front of Mochi, on each once a move: the flying kick sweeps
  // on until she lands (updatePlat)
  sweep() {
    const h = this.hero, dir = h.flipX ? -1 : 1, move = h.anims.currentAnim.key, air = move === "airkick", hits = move === STRONG ? 2 : 1;
    const reach = PLAT.REACH + (move === STRONG ? 20 : 0), once = o => !this.struck.has(o) && this.struck.add(o);
    const box = { x: dir > 0 ? h.x - 10 : h.x - reach + 10, y: h.y - (air ? 85 : 105), width: reach, height: 115 }; // in the air it reaches lower
    for (const m of this.enemies) if (m.mode !== "dead" && this.overlaps(box, m.body) && once(m)) {
      if (!m.C.shell) this.hitEnemy(m, dir, false, hits);
      else if (m.shellImg) this.kickShell(m, dir); // a shell: sent the claw's way
      else { this.impact(m, m.x - dir * 15, m.y - 25, 0.004); Sfx.hit(); this.shellUp(m); }
    }
    for (const b of this.blockGroup.getChildren().slice()) if (b.D.crate && this.overlaps(box, b.body)) this.breakCrate(b);
    for (const f of this.fruits) if (f.img && this.overlaps(box, { x: f.img.x - 22, y: f.img.y - 22, width: 44, height: 44 })) { this.addScore(PLAT.SCORE.crate, f.img.x, f.img.y - 30); this.smashFruit(f); }
    for (const s of this.bossShots) if (this.overlaps(box, { x: s.img.x - 20, y: s.img.y - 20, width: 40, height: 40 })) { this.addScore(PLAT.SCORE.crate, s.img.x, s.img.y - 30); this.breakShot(s); }
    if (this.inRoom && this.room.bells) for (const c of this.room.bells) if (this.overlaps(box, { x: c.x - 38, y: GROUND - 118, width: 76, height: 118 }) && once(c)) this.ringBell(c);
    if (this.boss && this.bossMode !== "dead" && this.overlaps(box, this.boss.body) && once(this.boss)) this.strikeBoss(false, hits);
  },

  // landed on an enemy: one hit (the claw's: hit, the arena's monsters have their own), a bounce off it that follows
  // the jump button (held: high, tapped: low), and stomps strung together without landing ring higher
  stomp(m, hit = () => this.hitEnemy(m, Math.sign(m.x - this.hero.x) || (this.hero.flipX ? -1 : 1), true)) {
    const h = this.hero, now = this.time.now;
    this.stompChain++;
    h.body.setVelocityY(-PLAT.STOMP_V);
    this.jumping = true; this.jumpCut = false; this.lastGround = 0; this.dropAt = 0;
    this.airJump = true; this.jumpFrom = h.y; // the bounce can be jumped off again
    this.stompSafe = now + 200;
    const f = 520 * Math.pow(2, Math.min(this.stompChain - 1, 8) / 6); // up a whole tone per stomp in the chain
    Sfx.tone(f, f * 1.6, 0.09, "square", 0.09); Sfx.noise(0.06, 0.25, 900);
    this.dust(h.x, h.y, 4);
    if (this.stompChain > 1) this.sparkle(m.x, m.y - 30, 0xffe066, 4 + 2 * this.stompChain);
    const pts = PLAT.SCORE.stomp * 2 ** (this.stompChain - 1);
    if (pts > PLAT.SCORE.STOMP_MAX) this.oneUp(m.x, m.y - 60); else this.addScore(pts, m.x, m.y - 60);
    const sy = m.scaleY; // squashed under the feet, then back
    this.tweens.add({ targets: m, scaleY: sy * 0.65, duration: 70, yoyo: true, onComplete: () => m.setScale(m.scaleX, sy) });
    hit();
  },

  // Mochi falling onto m (an enemy or a monster): coming down, feet still in its upper part at the last step
  stomping(m) {
    const b = this.hero.body, hb = this.inset(b, 12);
    return b.velocity.y > 60 && b.prev.y + b.height <= m.body.y + m.body.height * PLAT.STOMP_DEPTH
      && this.overlaps({ x: hb.x, y: hb.y, width: hb.width, height: b.bottom - hb.y }, m.body); // the test reaches the soles
  },

  // walking, running, skidding and the jump, for both kinds of level. steer: the walk is Mochi's to set (not mid-hurt
  // or mid-move: the caller sets that speed); stop: stand still on the ground (a punch, a crouch); canJump: a jump may
  // start; jumpV: its full speed.
  // Speeds up towards the wanted speed and brakes harder; the air gives less of both and, with no direction held (or
  // already faster than the wanted speed that way), keeps the jump's momentum, losing only a little to drag. Reversing
  // fast on the ground skids. The jump: a buffered press, coyote time after a ledge, a fast take-off a little harder;
  // its height is how long it is held (PLAT's three gravities). Once more in the air: the second jump, the high one
  moveHero({ dt, now, onGround, dir, running, jumpHeld, steer, stop, canJump, jumpV }) {
    const h = this.hero, body = h.body;
    let vx = body.velocity.x;
    this.skidding = false;
    if (steer) {
      const want = stop && onGround ? 0 : dir * (running ? RUN : WALK);
      if (!onGround && (dir === 0 || (dir === Math.sign(vx) && Math.abs(vx) >= Math.abs(want)))) {
        vx = Math.sign(vx) * Math.max(0, Math.abs(vx) - PLAT.AIR_DRAG * dt);
      } else {
        const a = (want !== 0 && Math.sign(want) === Math.sign(vx) && Math.abs(want) > Math.abs(vx) ? PLAT.ACC : PLAT.DEC) * (onGround ? 1 : PLAT.AIR);
        vx = vx < want ? Math.min(want, vx + a * dt) : Math.max(want, vx - a * dt);
      }
      this.skidding = onGround && !this.busy && dir === -Math.sign(vx) && Math.abs(vx) > PLAT.SKID;
      if (dir && !this.busy) h.setFlipX(dir < 0);
      body.setVelocityX(vx);
    }
    if (this.skidding) {
      if (!this.wasSkidding) Sfx.noise(0.14, 0.22, 2200, "bandpass", 0, 500); // a scrape of claws on the dirt
      if (now > this.skidDust) { this.dust(h.x + Math.sign(vx) * 22, h.y, 2); this.skidDust = now + 70; }
    }
    this.wasSkidding = this.skidding;

    if (canJump && this.jumpBuffer && now - this.jumpBuffer < PLAT.BUFFER && now - this.lastGround < PLAT.COYOTE) {
      body.setVelocityY(-jumpV * (Math.abs(body.velocity.x) > PLAT.RUN_JUMP_AT ? PLAT.RUN_JUMP : 1));
      this.jumpBuffer = 0; this.lastGround = 0; this.jumping = true; this.jumpCut = false; this.dropAt = 0;
      if (this.busy === "attack") this.busy = null;
      Sfx.jump(); this.dust(h.x, h.y, 3);
    } else if (canJump && this.airJump && !onGround && this.jumpBuffer && now - this.jumpBuffer < PLAT.BUFFER) {
      const full = Phaser.Math.Clamp(PLAT.JUMP_TOP - (this.jumpFrom - h.y), ...PLAT.AIR_RISE);
      const rise = Math.max(PLAT.AIR_LOW, Math.min(full, h.y - this.viewTop() - PLAT.CAM_FEET));
      body.setVelocityY(-Math.sqrt(2 * PLAT.G_HOLD * rise));
      this.learn("jump");
      this.airJump = false; this.jumpBuffer = 0; this.jumping = "air"; this.jumpCut = false; this.dropAt = 0;
      this.glideArmed = true; // the wau kite opens on the way down while this press is held
      if (this.busy === "attack") this.busy = null;
      Sfx.jump(); Sfx.tone(620, 990, 0.1, "square", 0.05); // no dust: nothing underfoot
    }
    // gravity by phase: rising with the button held, light; let go while rising, heavy for the rest of the rise (a tap
    // is a hop, and the arc stays smooth: no speed is cut); falling, in between. A rise that is no jump (a knock-back
    // hop) falls by the falling rule. A stomp's bounce is a jump too (stomp). A thumb taps rather than holds: on a touch
    // screen a tap is the full jump, and so is the second jump ("air") everywhere
    if (this.jumping === true && body.velocity.y < 0 && !jumpHeld && !this.touch) { this.jumping = false; this.jumpCut = true; }
    if (body.velocity.y >= 0 || this.busy === "hurt") { this.jumping = false; this.jumpCut = false; }
    body.setGravityY((this.jumping ? PLAT.G_HOLD : this.jumpCut ? PLAT.G_CUT : PLAT.G_FALL) - GRAVITY);
    if (body.velocity.y > PLAT.MAX_FALL) body.setVelocityY(PLAT.MAX_FALL);
    // no rise takes the head out of the view where the camera can rise no further (at once in a secret room or a boss level)
    const left = h.y - PLAT.CAM_FEET + (!this.plat ? 0 : this.inRoom ? -PLAT.VIEW_TOP : PLAT.CAM_UP);
    body.setVelocityY(Math.max(body.velocity.y, -Math.sqrt(2 * PLAT.G_HOLD * Math.max(0, left))));
  },

  // a landing after a real drop: a brief crouch, a thud and a puff of dust (both kinds of level); feeds coyote time
  landHero(onGround, now) {
    const h = this.hero;
    if (onGround) { this.lastGround = now; this.stompChain = 0; this.airJump = true; this.thrown = false; this.jumpFrom = h.y; }
    if (onGround && !this.wasGround && this.airVy > 250) { this.landUntil = now + LAND_MS; Sfx.land(); this.dust(h.x, h.y, 5); }
    if (!onGround) this.airVy = h.body.velocity.y;
    this.wasGround = onGround;
  },

  // stomped: the stomp scored it already (stomp); hits: 2 for the whirl and the big fire, which throw it back further
  hitEnemy(m, dir, stomped, hits = 1) {
    if (m.shellImg) { m.shellImg.destroy(); m.shellImg = null; m.setVisible(true); }
    m.hp -= hits;
    this.impact(m, m.x - dir * 15, m.y - 25, 0.004);
    Sfx.hit();
    if (m.hp > 0) { m.hurtUntil = this.time.now + 350; m.hopAt = 0; m.play(`${m.atlas}_hurt`); m.body.setVelocity(dir * 180 * hits, m.C.kind === "fly" ? 0 : -120 * hits); return; }
    if (!stomped) this.addScore(PLAT.SCORE.kill, m.x, m.y - 50);
    // a flyer's body was still (moves off, the sprite set by hand): its last-step record is from its spawn, and the
    // first physics step would carry the sprite that far. reset starts it from where it is now
    m.mode = "dead"; m.body.reset(m.x, m.y); m.body.moves = true; m.body.setAllowGravity(true).setVelocity(dir * 140 * hits, -180 - 60 * (hits - 1)); m.play(`${m.atlas}_faint`);
    m.body.checkCollision.none = true; // falls through the floor as it fades
    if (!Sfx.sample(m.atlas, 0.7)) Sfx.pop();
    this.time.delayedCall(500, () => this.tweens.add({ targets: m, alpha: 0, duration: 350, onComplete: () => { m.body.enable = false; m.setVisible(false); } }));
  },

  updatePlat() {
    const k = this.keys, h = this.hero, body = h.body, JD = Phaser.Input.Keyboard.JustDown, now = this.time.now;
    const dt = Math.min(0.05, this.game.loop.delta / 1000);
    this.lesson?.setVisible(false); // updateLesson shows it again: not over a talk, a card or a way through
    this.chargeBall.setVisible(false); // and chargeFire this
    if (this.over) {
      if (this.boss) { this.updateBoss(); this.bossShadow.setVisible(this.boss.visible); } // it roars over the fainted cat and walks home
      const go = JD(k.ENTER) || JD(k.SPACE); // JustDown is used up when read: once
      if (go && this.lives > 0) this.continuePlat();
      else if (go || JD(k.R)) this.playLevel(this.levelN); // no lives left: Enter starts the level afresh too
      return;
    }
    if (this.won) { body.setVelocityX(body.velocity.x * 0.85); body.setGravityY(0); return this.updatePlatShadow(); } // the victory hops at plain gravity
    if (this.puzzle) return this.updatePuzzle(dt);
    if (this.warping) return;
    if (this.story) return this.updateStory(dt);
    this.mana = Math.min(MANA_MAX, this.mana + MANA_REGEN * dt);
    this.drawMana();
    if (!this.inRoom) this.timeLeft = Math.max(0, this.timeLeft - dt); // a secret room is a bonus: no clock
    this.drawTimer();
    if (this.timeLeft <= 0) return this.gameOver("Time's up!", true);
    this.updateEnemies(dt);
    if (this.boss && !this.inRoom) {
      if (!this.inArena && this.bossMode === "wait" && body.blocked.down && !this.heroKO && h.x > Math.max(this.arenaLeft(0) + this.worldW() * PLAT.ARENA_IN, this.arenaLeft() + 90)) return this.enterArena();
      this.updateBoss();
      if (!["wait", "dead"].includes(this.bossMode) && !this.down && !this.thrown && this.stomping(this.boss)) this.stompBoss();
      this.bossShadow.setVisible(this.boss.visible);
      // the arena's left edge is a pit: the boss stops there (knock-back too)
      if (this.boss.x < this.LV.arena) this.boss.body.setVelocityX(Math.max(0, this.boss.body.velocity.x));
    }
    this.updatePickups();
    this.updateBlocks(now);
    this.updateFire(now);
    this.updateHazards(now, dt);
    this.updateLesson(dt);
    if (h.y > (this.river && !this.inRoom ? GROUND + PLAT.DROWN : H + 60)) return this.fallOut();
    if (this.down) { body.setVelocityX(0); return this.updatePlatShadow(); }

    // riding a platform that moves down leaves the feet a hair above it after each step: stepMovers puts them back
    const onGround = body.blocked.down || body.touching.down || now - this.rideAt < 50;
    this.landHero(onGround, now);
    if (this.updatePortal(onGround, now) || this.updateSecret(onGround, now, dt)) return;
    // down on a floating platform (not on the ground or a hill): drop through it; the one-way test and the
    // mover carry ignore it for a moment, long enough for the feet to pass its top
    const walls = [...this.solids, ...this.blockGroup.getChildren()];
    const onSolid = walls.some(z => Math.abs(z.body.top - body.bottom) < 3 && body.right > z.body.left && body.x < z.body.right);
    // a short crouch first (dropAt: when it ends), so the drop reads as hopping off, not falling out
    if ((JD(k.DOWN) || JD(k.S)) && onGround && !onSolid && !this.busy && !this.dropAt) this.dropAt = now + 120;
    if (this.dropAt && this.busy) this.dropAt = 0; // a bite mid-crouch: no drop
    if (this.dropAt && now >= this.dropAt) {
      this.dropAt = 0; this.dropUntil = now + 250; this.rideAt = 0; this.lastGround = 0;
      body.y += 4; body.setVelocityY(80);
    }
    // down held on the ground or a hill: crouch in place (a pose only, the body keeps its size)
    const crouch = (k.DOWN.isDown || k.S.isDown) && onGround && onSolid && !this.busy && !this.dropAt;

    const left = k.LEFT.isDown || k.A.isDown, right = k.RIGHT.isDown || k.D.isDown, dir = this.thrown ? 0 : (right ? 1 : 0) - (left ? 1 : 0);
    const jumpHeld = k.SPACE.isDown || k.UP.isDown || k.W.isDown;
    if (JD(k.SPACE) || JD(k.UP) || JD(k.W)) this.jumpBuffer = now;
    this.attackCancel(dir, now);
    // read only when free: a tap late in a punch waits for it to end, then throws the combo's next punch
    const attack = !this.busy && this.attackPressed();
    if (dir !== this.holdDir) { this.holdDir = dir; this.holdSince = now; }
    const running = k.SHIFT.isDown || (dir !== 0 && now - this.holdSince > PLAT.RUN_RAMP);

    // a jump that nearly made it: in the air, pressing into a block's side with the feet only just under its top,
    // Mochi is stepped up onto it rather than sliding down its face
    if (!onGround && dir && !this.busy && body.velocity.y > -120 && (dir > 0 ? body.blocked.right : body.blocked.left)) {
      for (const z of walls) {
        const zb = z.body, up = body.bottom - zb.top;
        const side = dir > 0 ? Math.abs(body.right - zb.left) < 4 : Math.abs(body.x - zb.right) < 4;
        if (side && up > 0 && up <= PLAT.LEDGE) { body.y -= up + 1; body.setVelocity(dir * WALK * 0.6, 0); break; }
      }
    }

    if (this.busy === "hurt") body.setVelocityX(body.velocity.x * 0.94); // the knock-back slides out
    const swims = this.inRoom && this.room.play === "swim";
    this.moveHero({ dt, now, onGround, dir, running, jumpHeld, steer: this.busy !== "hurt",
      stop: this.busy === "attack" || this.dropAt || crouch, canJump: this.busy !== "hurt" && !swims, jumpV: PLAT.JUMP_V });
    if (swims) this.swim(now, jumpHeld);
    const vx = body.velocity.x;
    // the wau kite: a jump press in the air (the second jump's too) opens it, and it glides while jump stays held on the way down. Not
    // the held jump itself: that is every jump's, and the kite came out at the top of each (or on a head bump)
    const pressed = !onGround && this.jumpBuffer && now - this.jumpBuffer < 100; // a press the jump did not use
    if (onGround) { this.glideArmed = this.glided = false; this.gusts = 1; }
    if (this.power && !this.powerLeft && (onGround || this.power === "fire")) this.endPower(); // the last flight is flown to its landing
    else if (pressed) this.glideArmed = true;
    if (pressed && this.glided && this.gusts && this.power === "wau" && !this.busy) this.rideGust();
    const gliding = this.power === "wau" && this.glideArmed && jumpHeld && !onGround && body.velocity.y >= 0 && !this.busy && !swims;
    if (gliding && body.velocity.y > PLAT.GLIDE_FALL) body.setVelocityY(PLAT.GLIDE_FALL);
    if (gliding) this.learn("wau");
    if (gliding && !this.glided) this.usePower();
    if (gliding && !this.gliding) Sfx.wind();
    this.gliding = gliding; this.glided ||= gliding;

    if (attack && !this.busy) {
      if (this.mana >= MANA_ATTACK) { this.mana -= MANA_ATTACK; this.oneShot("attack", onGround ? null : "airkick"); }
      else { this.manaFlash = now; Sfx.tone(220, 160, 0.09, "square", 0.08); }
    }
    if (this.busy === "attack" && h.anims.currentAnim.key === "airkick") {
      if (onGround) { this.busy = null; this.comboEnd = now; } // down: the landing's crouch, and the next press goes on with the combo
      else if (this.attackCancelAt) this.sweep();
    }
    this.chargeFire(now);
    if (!this.busy && this.attackPressed("throwAt")) this.throwFire();

    // pressing into a wall: the wall stops Mochi each step and the key speeds it up again, so the speed flickers
    // around the walk threshold; standing still reads right and stays steady
    const pushing = (dir > 0 && body.blocked.right) || (dir < 0 && body.blocked.left), av = pushing ? 0 : Math.abs(vx);
    if (!this.busy) {
      h.anims.timeScale = 1;
      // 80 ms grace: a platform moving down lifts the feet for a frame
      if (this.dropAt || crouch) { h.anims.stop(); h.setTexture("hero", "jump_0"); } // crouching, or about to hop off
      else if (gliding || (!this.gusts && jumpHeld && !onGround)) this.playIf("glide"); // hanging from the kite, which is in the picture; the wind lifts both
      else if (!onGround && now - this.lastGround > 80) this.jumpPose(true, now);
      else if (this.skidding || (now < this.landUntil && av < 15)) this.jumpPose(false, now); // a landing at a run runs on
      // the stride keeps pace with the ground speed, so the feet don't slide while speeding up or slowing down
      else if (av > 170) { this.playIf("run"); h.anims.timeScale = Phaser.Math.Clamp(av / RUN, 0.75, 1.2); }
      else if (av > 15) { this.playIf("walk"); h.anims.timeScale = Phaser.Math.Clamp(av / WALK, 0.55, 1.3); }
      else this.playIf("idle");
    }

    this.updateCheckpoints();
    if (Math.abs(h.x - this.LV.gate) < 40 && onGround) {
      if (!this.BC || this.gateOpen) { if (!this.gate.anims.isPlaying) this.winPlat(); } // not through a door still moving
      else if (now > (this.gateNagAt || 0)) { this.bossSign("goal" + this.levelN, 340, 1500, `DEFEAT THE ${this.BC.name.toUpperCase()} FIRST!`); this.gateNagAt = now + 2500; }
    }
    // camera leads the way Mochi is moving, not facing: it swaps sides only after CAM_TURN of steady movement the other
    // way, so turning round, a step back or a skid doesn't swing the view. A spring that never overshoots: it starts the
    // swap gently and is done in half the time of easing out, which began with a jerk and crept for two seconds
    const mv = Math.abs(vx) > 60 && !pushing ? Math.sign(vx) : 0;
    if (mv && mv !== this.leadDir) {
      if (!this.leadTurn) this.leadTurn = now;
      else if (now - this.leadTurn > PLAT.CAM_TURN) { this.leadDir = mv; this.leadTurn = 0; }
    } else this.leadTurn = 0;
    const lead = -this.leadDir * this.lead();
    this.lookV += ((lead - this.lookX) * PLAT.CAM_SWING - 2 * this.lookV) * PLAT.CAM_SWING * dt;
    this.lookX += this.lookV * dt;
    this.updatePlatShadow();
  },

  // after the physics has moved Mochi, just before the camera follows: aimed in updatePlat, it was a frame behind and the
  // background jerked at every take-off. Vertical: it stays at the level's own view (viewTop) until the feet pass
  // CAM_FEET, then rises with them. Catching up is by time, not by frame: a phone's uneven frames made it stutter
  aimCamera(time, delta) {
    const n = this.camSet ? Math.min(50, delta) * 0.06 : Infinity; this.camSet = true; // 60ths of a second; the first frame: straight there
    const y = this.hero.y + Math.min(0, this.hero.body.velocity.y) * PLAT.CAM_LAG;
    const c = this.cameras.main, feet = this.viewTop() + PLAT.CAM_FEET, mid = this.viewMid();
    c.setFollowOffset(this.lookX, Math.max(y, feet) - mid).setLerp(1 - 0.9 ** n, 1 - 0.7 ** n);
    c.scrollY = Math.min(c.scrollY, this.hero.y - feet + mid - c.height / 2); // whatever is left of the lag: the head never leaves the view
  },

  // after each physics step (several can run in one frame): a rider moves exactly as far as its platform did, then
  // each platform gets the velocity that lands it where it should be after the next step. Both read the bodies, not
  // the pictures: those catch up only once a frame. The physics clock, so they stop while paused.
  stepMovers(d) {
    this.platT += d;
    const hb = this.hero.body;
    for (const m of this.movers) {
      const b = m.img.body, top = Math.min(b.prev.y, b.y) - 3, low = Math.max(b.prev.y, b.y) + 3;
      let ridden = false;
      if (!this.down && this.time.now >= this.dropUntil && hb.velocity.y >= Math.min(0, b.velocity.y) - 1 && hb.right > b.x && hb.x < b.right && hb.bottom >= top && hb.bottom <= low) {
        hb.x += b.x - b.prev.x;
        if (hb.bottom < b.y) { hb.y += b.y - hb.bottom; hb.velocity.y = 0; } // it moved down: feet back on it
        this.rideAt = this.time.now; ridden = true;
      }
      if (m.boat) { m.gone ||= ridden; b.setVelocity(m.gone && b.right < this.ladderX + 46 ? ROOMS.raft.V : 0, 0); continue; } // the secret room's sampan
      if (m.p.sink) { b.setVelocity(0, ridden ? PLAT.SINK : -Math.min(PLAT.RISE, Math.max(0, b.y - m.p.top) / d)); continue; } // an upturned boat
      const { dx, dy, period } = m.p.move, k = (1 - Math.cos((this.platT + d) * Math.PI * 2 / period)) / 2;
      b.setVelocity((m.p.x0 + dx * k - b.x) / d, (m.p.top + dy * k - b.y) / d);
    }
  },

  updatePlatShadow() {
    const h = this.hero, top = this.surfaceTopAt(h.x, h.y);
    if (top === null || h.y > H) return void this.shadow.setVisible(false);
    const s = Math.max(0.4, 1 - (top - h.y) / 250);
    this.shadow.setVisible(true).setPosition(h.x, top + 2).setScale(s).setAlpha(s);
  },

  updatePickups() {
    const b = this.hero.body, cx = b.x + b.width / 2, cy = b.y + b.height / 2, hw = b.width / 2 + 12, hh = b.height / 2 + 12;
    const near = o => o.visible && o.active && Math.abs(o.x - cx) < hw && Math.abs(o.y - cy) < hh;
    for (const c of this.coins) if (!c.taken && near(c)) {
      c.taken = true; this.gainCoin(c.x, c.y);
      this.tweens.killTweensOf(c);
      this.tweens.add({ targets: c, y: c.y - 40, alpha: 0, duration: 300, ease: "Quad.easeOut", onComplete: () => c.setVisible(false) });
      this.paintCounters(true);
    }
    for (const it of this.items) if (it.ready && !it.taken && near(it)) this.takeItem(it);
    for (const f of this.flowers) if (!f.taken && near(f)) {
      f.taken = true; this.flowerCount++; Sfx.flower(); this.addScore(PLAT.SCORE.mist, f.x, f.y - 30);
      this.sparkle(f.x, f.y, 0xff6a8a, 12);
      this.tweens.killTweensOf(f);
      this.tweens.add({ targets: f, scale: f.scale * 1.8, alpha: 0, duration: 400, onComplete: () => f.setVisible(false) });
      if (this.flowerCount === this.flowers.length) this.openPortal(); // all 5: SPECIAL WORLD OPEN!
      else this.countPlate("goalMist", `${this.flowerCount}/${this.flowers.length}`, 280, 1300); // game.html; small and high: Mochi is often up on a hill under it
      this.paintCounters(false, true);
    }
  },

  updateCheckpoints() {
    const h = this.hero;
    if (this.inRoom) return; // the room is past the level's end: past every flag
    for (const f of this.checkpoints) if (!f.on && h.x > f.cpX - 20) {
      f.on = true; f.setFrame("up");
      this.tweens.add({ targets: f, scaleY: f.scaleY * 1.15, duration: 140, yoyo: true });
      this.respawn = { x: f.cpX, y: f.y - 4 };
      this.heroHP = HERO_HP; this.drawHud(); // a checkpoint heals
      Sfx.checkpoint(); this.sparkle(f.x, f.y - 60, 0x7ff5e6, 10);
      this.popPlate([this.add.image(0, 0, "goalCheckpoint")], 300, 1100); // game.html: CHECKPOINT!, drawn
    }
  },

  // fell into a pit: one paw lost, back to the last checkpoint
  fallOut() {
    this.heroHP = Math.max(0, this.heroHP - 1);
    this.drawHud(); this.hudHit(1); Sfx.yelp();
    if (this.river) this.splash(this.hero.x, GROUND + PLAT.RIVER);
    if (this.heroHP <= 0) return this.gameOver(`Mochi fell into the ${this.river ? "river" : this.art === "kv" ? "dark" : "paddy"}!`, true);
    this.cameras.main.flash(250, 255, 255, 255);
    this.placeAtRespawn();
  },

  placeAtRespawn() {
    const h = this.hero;
    if (this.inRoom) this.setRoom(false);
    if (this.inArena) this.setArena(false);
    this.warping = false; h.body.moves = true;
    for (const f of this.fruits) { this.clearFruit(f); f.next = this.time.now + 1500; }
    h.body.reset(this.respawn.x, this.respawn.y); // reset, not setPosition: a stale previous position would push the body down through the floor
    h.setFlipX(false).setAlpha(1).play("idle");
    this.busy = null; this.down = false; this.heroKO = false; this.landUntil = 0; this.dropAt = 0;
    this.jumping = false; this.jumpCut = false; this.stompChain = 0; this.leadDir = 1; this.leadTurn = 0; // faces right again
    this.safeFor(PLAT.INVULN);
  },

  // costs a life; with none left the card offers only a fresh start of the level
  gameOver(why, sound) {
    if (this.over) return;
    this.over = true; this.down = true; this.heroKO = true;
    this.lives = Math.max(0, this.lives - 1); this.paintLives(); this.setPower(null);
    if (sound) Sfx.lose();
    this.banner.setText("");
    if (this.pad) for (const id of [...this.padTouch.keys()]) this.padRelease({ id });
    this.padBox?.setVisible(false);
    this.whenHere(picturesLike(/^over/), () => { if (this.over) this.overShown = this.overCard(why); });
  },

  continuePlat() {
    if (this.lives <= 0) return;
    this.overShown?.destroy(); this.overShown = null; this.overBtns = null; this.over = false;
    this.heroHP = HERO_HP; this.mana = MANA_MAX; this.timeLeft = Math.max(this.timeLeft, 150);
    this.placeAtRespawn();
    if (this.boss && this.bossMode !== "dead") this.resetBoss(); // back to its spot, full health
    this.setHudVisible(true); // the card hid it
    this.drawHud();
    this.padBox?.setVisible(true);
  },

  // the boss's arena: the level's end, one still view of it. Mochi walks in and the view closes round the place, the two
  // have a few words (LEVELS[n].boss.story, once a run), then the fight; it opens again when the boss is down (bossDown),
  // or at once when Mochi goes back to the flag (placeAtRespawn)
  // the side wall, for both: never past the pit's edge, and right of the joystick (clear), as long as 640 px are left to fight in
  arenaLeft(clear = this.padRoom()) { const W = this.worldW(); return Math.max(this.LV.arena - 40, WORLD - W + Math.min(clear, Math.max(0, W - 640))); },

  // the room to fight in that the joystick takes (1 without one: 1.33 on an iPhone): the boss walks this much slower and draws
  // back and rests this much longer. At its full pace a test player won 1 fight in 6 there, and 4 in 6 with all the room.
  // Times the boss's own pace (LEVELS[n].boss.pace): the first bosses are the slowest
  bossEase() { return this.plat ? this.BC.pace * (WORLD - this.arenaLeft(0)) / (WORLD - this.arenaLeft()) : 1; },

  // on: nobody leaves, the camera keeps still. ms: the camera's left limit slides there, so the view never jumps
  setArena(on, ms = 0) {
    this.inArena = on;
    const c = this.cameras.main, x = on ? this.arenaLeft() : 0, end = on ? WORLD - this.worldW() : -this.padRoom();
    const limit = left => c.setBounds(left, -PLAT.CAM_UP, WORLD - left, PLAT.CAM_UP + PLAT.VIEW_TOP + PLAT.VIEW);
    this.physics.world.setBounds(x + 40, 0, WORLD - 80 - x, H);
    this.arenaMove?.remove(); this.arenaMove = null;
    if (!ms) return void limit(end);
    const from = c.worldView.x, to = on ? end : from - this.worldW(); // opening: no further than the camera goes anyway
    this.arenaMove = this.tweens.addCounter({ from, to, duration: ms, ease: on ? "Sine.easeInOut" : "Sine.easeIn",
      onUpdate: t => limit(t.getValue()), onComplete: () => limit(end) });
  },

  enterArena() {
    this.setArena(true, PLAT.ARENA_MS);
    if (this.storyTold || !this.BC.story) return this.wakeBoss(); // game.html
    this.storyTold = true; this.boss.setFlipX(true);
    this.tellStory(this.BC.story, () => this.wakeBoss());
  },

  // the talk: it holds the clock and the fight until its last line is read, then done()
  tellStory(lines, done) {
    this.busy = null; this.hero.setFlipX(this.hero.x > this.boss.x);
    if (this.pad) { for (const id of [...this.padTouch.keys()]) this.padRelease({ id }); this.padBox.setVisible(false); }
    this.story = { lines, done, i: -1, up: 0 };
    this.hudDrawn = -Infinity; // drawn once more, then held (flatHud)
    this.tweens.add({ targets: this.story, up: 1, duration: 450, ease: "Sine.easeInOut", onUpdate: () => this.liftView() });
    this.storyNext();
  },

  // the next line, or on with the game
  storyNext() {
    const S = this.story;
    if (S.over) return;
    if (S.i + 1 < S.lines.length) {
      const [who] = S.lines[++S.i];
      if (who === "boss" && !S.i) Sfx[this.BC.call](); else Sfx.tone(520, 620, 0.05, "square", 0.05);
      S.at = S.born = this.time.now; S.shown = 0;
      return this.drawTalk(who !== S.lines[S.i - 1]?.[0]);
    }
    S.over = true;
    this.tweens.add({ targets: S, up: 0, duration: 350, ease: "Sine.easeInOut", onUpdate: () => this.liftView(), onComplete: () => {
      this.story = null; this.lastInput = this.time.now;
      this.closeTalk(); this.liftView();
      this.padBox?.setVisible(true);
      S.done();
    } });
  },

  // a tap or a key: the line is written out at once; again: the next one. Not in a line's first moment: a claw still
  // striking at the boss that just fell must not skip its last words
  storySkip() {
    const S = this.story;
    if (this.time.now - S.born < 250) return;
    if (S.shown < S.lines[S.i][1].length) S.at = -Infinity; else this.storyNext();
  },

  // each line writes itself out, then waits for a tap or a key
  updateStory(dt) {
    const h = this.hero, k = this.keys, JD = Phaser.Input.Keyboard.JustDown, S = this.story, vx = h.body.velocity.x * 0.82 ** (dt * 60);
    h.body.setVelocityX(Math.abs(vx) < 12 ? 0 : vx).setGravityY(0);
    this.playIf(Math.abs(vx) > 60 ? "walk" : "idle"); h.anims.timeScale = 1;
    this.updateEnemies(dt); this.updatePlatShadow();
    this.boss.body.setVelocityX(0); this.bossShadow.setPosition(this.boss.x, GROUND + 2);
    if (S.over) return;
    const line = S.lines[S.i][1], n = Math.min(line.length, Math.floor((this.time.now - S.at) / PLAT.STORY_LETTER));
    if (n !== S.shown) { S.shown = n; this.talk.words.setText(this.talk.line.slice(0, n)); this.talk.hint.setVisible(n === line.length); }
    if ([k.ENTER, k.SPACE, k.X, k.J].filter(JD).length) this.storySkip(); // every one read: a JustDown left over would act in the fight
  },

  // the talk needs the view's bottom: the level's picture is lifted off it whole (its camera's window, so nothing
  // in it shifts), and the talk rises into its place
  liftView() {
    const up = this.story?.up ?? 0, c = this.cameras.main;
    c.setPosition(0, -Math.round(up * PLAT.TALK_UP * c.height / H));
    if (this.talk) this.talk.y = (1 - up) * (PLAT.TALK_UP + 6);
  },

  // while they talk, all behind the talk goes a little out of focus: the level, Mochi, the boss and the HUD. Phaser's own blur is
  // off in this game (it holds a dozen screen-sized pictures, game.html): the screen is drawn into a picture 440 high instead,
  // smeared twice (each time the mean of nine copies, round a ring) and laid over the sharp one, under the talk. It goes
  // on moving: drawn anew every frame (after scrollParallax) while the camera moves, then 12 times a second, the pace of
  // the characters' own pictures. In between only this one picture is drawn, not the level: lighter than without the blur
  blurView() {
    const up = this.story?.up ?? 0, c = this.cameras.main, DEPTH = 27; // the talk: 28
    if (!up) {
      if (this.haze) for (const o of [this.haze, ...this.haze.stamps]) o.destroy();
      this.haze = null;
      return;
    }
    const w = Math.round(this.viewW()), keys = ["hazeA", "hazeB", "hazeHud"], [A, B, HUD] = keys.map(key => {
      const t = this.textures.exists(key) ? this.textures.get(key) : this.textures.addDynamicTexture(key, w, H);
      return t.width === w ? t : t.setSize(w, H);
    });
    if (!this.haze) {
      this.haze = this.add.image(0, 0, "hazeA").setOrigin(0).setScrollFactor(0).setDepth(DEPTH);
      this.haze.stamps = keys.map(key => this.make.image({ key }, false).setOrigin(0));
    }
    const draw = (to, zoom, x, y, list) => {
      to.camera.setOrigin(0).setZoom(zoom).setScroll(x, y);
      to.draw(list.filter(o => o.willRender(to.camera)));
    };
    const smear = (from, to, r) => {
      to.camera.setOrigin(0).setZoom(1).setScroll(0, 0);
      to.beginDraw();
      for (let i = 0; i < 9; i++) to.batchDraw(from.setAlpha(1 / (i + 1)), i && r * Math.cos(i * Math.PI / 4), i && r * Math.sin(i * Math.PI / 4));
      to.endDraw();
    };
    const k = 1 - 1 / c.zoom, x = c.scrollX + c.width * c.originX * k, y = c.scrollY + c.height * c.originY * k - c.y / c.zoom;
    const level = [], hud = [], at = [x, y, w, up].join(), old = !(this.time.now - this.haze.drawn < 80);
    for (const o of this.children.list) if (o.scrollFactorX !== 0) level.push(o); else if (o.depth < DEPTH && !this.hudParts.includes(o)) hud.push(o);
    this.haze.setAlpha(up);
    if (up === 1) { // wholly covered: not drawn sharp as well (splitCameras shows it all again). The gear must take a tap
      for (const o of level) o.cameraFilter |= c.id;
      for (const o of hud) if (o !== this.gear) o.cameraFilter |= this.uiCam.id;
    }
    if (at === this.haze.at && !old) return;
    this.haze.at = at;
    if (old) {
      this.haze.drawn = this.time.now;
      HUD.clear(); draw(HUD, 1, 0, 0, hud);
    }
    // the level as the camera shows it (its window lifted: liftView), then the HUD over it
    // Without what is small (a coin, an enemy) and more than a view away
    const mid = x + c.width / c.zoom / 2, far = c.width / c.zoom;
    draw(A, H * c.zoom / c.height, x, y, level.filter(o => !(o.displayWidth < 300 && Math.abs(o.x - mid) > far)));
    draw(A, 1, 0, 0, [this.haze.stamps[2]]);
    smear(this.haze.stamps[0], B, 1); smear(this.haze.stamps[1], A, 1.9); // how far, in game pixels: the look of the blur
  },

  // a comic balloon from x0 to x1 (h tall, its top at Y) with the characters' own dark line: its tail at whoever talks
  // (right: they stand on its right), their name on a tag over the rim. Drawn at the screen's own sharpness
  balloon(x0, x1, Y, h, right, name) {
    const key = right ? "talkBalloonBoss" : "talkBalloon", res = this.textRes || 1, up = 22, ink = "#1a2028";
    const shown = () => this.add.image(0, Y - up, key).setOrigin(0).setScale(1 / res);
    const at = [x0, x1, h, res, name, this.viewW(), document.fonts?.check("bold 17px Baloo")].join();
    if (this.textures.exists(key)) { // one for each who talks, drawn again only when the window has changed
      if (this.textures.get(key).at === at) return shown();
      this.textures.remove(key);
    }
    const t = this.textures.createCanvas(key, Math.ceil(this.viewW() * res), Math.ceil((h + up + 12) * res)), g = t.getContext();
    const shape = new Path2D(`M${x0 + 27} 0H${x1 - 27}Q${x1} 0 ${x1} 27V32Q${x1 + 18} 35 ${x1 + 40} 27Q${x1 + 24} 53 ${x1} 56V${h - 27}Q${x1} ${h} ${x1 - 27} ${h}H${x0 + 27}Q${x0} ${h} ${x0} ${h - 27}V27Q${x0} 0 ${x0 + 27} 0Z`);
    g.scale(res, res); g.translate(0, up); g.lineJoin = "round"; g.strokeStyle = ink;
    g.save();
    if (!right) { g.translate(x0 + x1, 0); g.scale(-1, 1); }
    g.translate(0, 5.5); g.fillStyle = "rgba(0,0,0,0.22)"; g.fill(shape); g.translate(0, -5.5);
    g.fillStyle = "#fffdf6"; g.fill(shape); g.lineWidth = 3.6; g.stroke(shape);
    g.restore();
    g.font = "bold 17px " + FONT; g.textAlign = "center"; g.textBaseline = "alphabetic";
    const w = g.measureText(name).width + 24;
    g.translate(x0 + 21 + w / 2, -2); g.rotate(-0.035);
    g.beginPath(); g.roundRect(-w / 2, -14, w, 28, 8.5); g.fillStyle = "#12a5a6"; g.fill(); g.lineWidth = 3; g.stroke();
    g.fillStyle = "#ffffff"; g.fillText(name, 0, 5.8);
    t.refresh(); t.at = at;
    return shown();
  },

  // the first talk took the time of five frames to put up (its fonts, shapes, balloons), and the blur as much again: all is
  // put up once while the level is built
  readyTalk() {
    for (const who of new Set(this.BC.story.map(l => l[0]))) { this.story = { lines: [[who, "..."]], i: 0, shown: 0, up: 0 }; this.drawTalk(); }
    this.closeTalk();
    this.story.up = 0.5; this.blurView(); this.story = null; this.blurView();
  },

  closeTalk() {
    if (!this.talk) return;
    this.tweens.killTweensOf([this.talk.blink, this.talk.face, this.talk.bubble]);
    this.talk.destroy(); this.talk = null;
  },

  // the talk as it stands: dark plants along the bottom, whoever talks large at their own side (Mochi left, the boss right),
  // a comic balloon with the name, the words and how to go on. Drawn anew for each line and on a resize
  drawTalk(enter) {
    const S = this.story, [who, line] = S.lines[S.i], boss = who === "boss", VW = this.viewW(), res = this.textRes || 1;
    const text = (x, y, str, style) => this.add.text(x, y, str, style).setResolution(res);
    this.closeTalk();
    const c = this.talk = this.add.container(0, 0).setScrollFactor(0).setDepth(28); // over the HUD, under the settings card
    // the level's own front plants, in the shade, over a dark ground
    c.add(this.add.graphics().fillGradientStyle(0x0a2a26, 0x0a2a26, 0x0a2a26, 0x0a2a26, 0, 0, 1, 1).fillRect(0, 272, VW, 62).fillStyle(0x0a2a26, 1).fillRect(0, 333.5, VW, 220));
    const plants = this.art + "Front", src = this.textures.get(plants).getSourceImage(), fs = 200 / src.height;
    for (let x = 0; x < VW; x += src.width * fs - 1) c.add(this.add.image(x, H + 4, plants).setOrigin(0, 1).setScale(fs).setTint(0x1f4a40));
    // the balloon: beside whoever talks, to the other side's edge
    const k = Math.min(1, VW / 760), key = "talk" + (boss ? this.BC.atlas : "Mochi"), P = this.textures.get(key).getSourceImage();
    const ps = Math.min(232 * k / P.height, 290 * k / P.width), body = P.width * ps, Y = 328, h = 94;
    const at = x => boss ? VW - x : x; // measured from the side of the one who talks
    const [x0, x1] = [at(body + 14 * k), at(VW - 24 * k - (boss ? this.barW() : 0))].sort((a, b) => a - b), room = x1 - x0 - 46;
    const b = c.bubble = this.add.container(0, 0, [this.balloon(x0, x1, Y, h, boss, boss ? this.BC.nama : "Mochi")]);
    // the words in two lines at most; broken up now, so no word jumps to the next line while it is written
    c.words = text(x0 + 25, 0, "", { fontFamily: FONT, fontSize: "24px", fontStyle: "bold", color: "#1a2028", lineSpacing: -6, wordWrap: { width: room } });
    for (let px = 23; c.words.getWrappedText(line).length > 2 && px > 12; px--) c.words.setFontSize(px).setLineSpacing(-px / 4);
    let lines = c.words.getWrappedText(line);
    for (let w = room - 15; lines.length === 2; w -= 15) { // both about as long: no lone word on the second
      c.words.style.wordWrapWidth = w; // setWordWrapWidth would draw the words anew at each try
      const even = c.words.getWrappedText(line);
      if (even.length > 2) break;
      lines = even;
    }
    c.line = lines.map(l => l.trim()).join("\n");
    c.words.style.wordWrapWidth = null; c.words.setText(c.line);
    c.words.setY(Y + 4 + (h - c.words.height) / 2).setText(c.line.slice(0, S.shown));
    // how to go on: a button on the lower rim, in once the line is all there
    c.blink = this.add.container(x1 - 27, Y + h - 2, [this.add.graphics().fillStyle(0x1a2028).fillCircle(0, 0, 16).fillStyle(0xffc93c).fillCircle(0, 0, 12.8)
      .fillStyle(0x1a2028).lineStyle(2.6, 0x1a2028).fillTriangle(-3, -5, 5, 0, -3, 5).strokeTriangle(-3, -5, 5, 0, -3, 5)]);
    b.add([c.words, c.hint = this.add.container(0, 0, [c.blink]).setVisible(S.shown === line.length)]);
    c.add(b);
    this.tweens.add({ targets: c.blink, scale: 1.14, duration: 480, yoyo: true, repeat: -1, ease: "Sine.easeInOut" });
    if (enter) { // it pops out of the mouth
      const tx = boss ? x1 : x0, ty = Y + 44;
      this.tweens.add({ targets: b, scale: { from: 0.8, to: 1 }, duration: 240, ease: "Back.easeOut", onUpdate: () => b.setPosition(tx * (1 - b.scaleX), ty * (1 - b.scaleX)) });
      b.setScale(0.8).setPosition(tx * 0.2, ty * 0.2);
    }
    // whoever talks, over the tail's tip; breathing
    const p = c.face = this.add.image(at(body / 2), H + 2, key).setOrigin(0.5, 1).setScale(ps).setFlipX(boss);
    c.add(p);
    if (enter) { p.x += boss ? 60 : -60; p.setAlpha(0); this.tweens.add({ targets: p, x: at(body / 2), alpha: 1, duration: 260, ease: "Cubic.easeOut" }); }
    this.tweens.add({ targets: p, scaleY: ps * 1.015, duration: 1100, yoyo: true, repeat: -1, ease: "Sine.easeInOut" });
    this.liftView();
  },

  // the boss is down (game.html strikeBoss): its last words while it lies there, then the gate and the way back open
  bossDown() {
    const open = () => { this.setArena(false, 1100); this.openGate(); };
    if (this.heroKO || this.over) open(); else this.tellStory([["boss", this.BC.beaten]], open);
  },

  // ---- the boss's fight on a platform level: moves in turn (LEVELS[n].boss.moves), a bite in between when Mochi stands
  // close. Each shows first what comes (wind), and leaves the boss out of breath after (rest), when a hit makes it give
  // way. A stomp hurts it as the claw does. From half its health on it is quicker and does each move twice

  // game.html updateBoss, on the boss's feet and at Mochi: true when a move (or the roar at half its health) takes over
  bossTurn(dist) {
    const now = this.time.now, b = this.boss, near = dist <= this.BC.reach - 25;
    if (!this.bossMad && b.hp * 2 <= this.BC.hp) {
      this.bossMad = true; this.bossMode = "roar"; b.body.setVelocityX(0); b.play(this.bk("roar"));
      Sfx[this.BC.call](); this.cameras.main.shake(400, 0.006);
      return true;
    }
    if (now < this.bossReadyAt || now < this.invulnUntil) return false; // Mochi blinks from a hit: it holds off
    if (near && !this.bossBit) { this.bossBit = true; return false; } // it bites
    if (!near && now < this.bossReadyAt + BOSS.WALK) return false; // it walks up first
    this.bossBit = false;
    this.bossMode = "move";
    this.bossAct = { name: this.BC.moves[this.bossTurns++ % this.BC.moves.length], step: "wind", t: 0, n: 0, puff: 0, left: this.bossMad ? 2 : 1 };
    b.body.setVelocityX(0); b.anims.stop();
    b.setTexture(this.BC.atlas, "idle_0"); // its long idle is an atlas of its own, without the moves' frames
    return true;
  },

  updateAct() {
    const b = this.boss, A = this.bossAct, dt = Math.min(0.05, this.game.loop.delta / 1000);
    this.bossShadow.setScale(Math.max(0.45, 1 - (GROUND - b.y) / 420));
    if (this.heroKO) { // won: down to the ground, and it gloats
      this.surfaceBoss();
      b.body.setAllowGravity(true).setVelocityX(0);
      return void (b.body.blocked.down && this.endAct());
    }
    A.t += dt;
    if (this.time.now < this.invulnUntil) A.left = 1; // it has just hit Mochi: no second round
    if (A.step === "rest") {
      b.body.setVelocityX(0); b.setScale(this.BC.scale).setAngle(0);
      if (A.t > 0.25) this.playBoss(this.bk("idle"));
      return void (A.t > A.rest * this.BC.pace && this.endAct());
    }
    BOSS_ACT[A.name](this, A, b, BOSS_POSE[this.BC.atlas], this.BC.pace * (this.bossMad ? 0.75 : 1));
  },

  actStep(step, rest) { Object.assign(this.bossAct, { step, t: 0, n: 0, puff: 0, rest }); },

  endAct() {
    this.boss.setScale(this.BC.scale).setAngle(0).body.setAllowGravity(true).setGravityY(0);
    this.bossMark?.destroy(); this.bossMark = null; this.bossThread?.destroy(); this.bossThread = null;
    this.bossMode = "chase"; this.bossReadyAt = this.time.now + 300;
  },

  // a hit staggers it on its feet or out of breath, not in the middle of a move, nor again right after: no beating it without an answer
  bossGivesWay() {
    const now = this.time.now;
    if (this.bossMode !== "chase" && !(this.bossMode === "move" && this.bossAct.step === "rest") || now < this.bossFirm) return false;
    this.bossFirm = now + BOSS.FIRM; this.boss.setScale(this.BC.scale).setAngle(0);
    return true;
  },

  // all of the fight that is not the boss's health: at its start, for a new try, and when the boss falls
  calmBoss() {
    const b = this.boss;
    this.tweens.killTweensOf(b); this.surfaceBoss();
    b.setAlpha(1).setScale(this.BC.scale).setAngle(0).body.setAllowGravity(true).setGravityY(0);
    this.bossShadow.setScale(1);
    this.bossShots?.forEach(s => s.img.destroy()); this.bossMark?.destroy(); this.bossThread?.destroy(); this.bossThread = null;
    this.fruits = this.fruits.filter(f => !f.once || void this.clearFruit(f));
    Object.assign(this, { bossShots: [], bossWaves: [], bossMark: null, bossAct: null, bossMad: false, bossBit: false, bossTurns: 0, bossSafe: 0, bossFirm: 0 });
  },

  // up out of the mud (BOSS_ACT.lurk): whole, solid and on the ground again
  surfaceBoss() {
    if (!this.bossUnder) return;
    const b = this.boss;
    this.bossUnder = false; b.setCrop().setVisible(true); b.body.enable = true; b.body.reset(b.x, GROUND);
  },

  faceHero() { this.boss.setFlipX(this.hero.x < this.boss.x); },
  bossSide() { return this.boss.flipX ? -1 : 1; },
  // the ground the boss may land on
  bossClamp(x) { return Phaser.Math.Clamp(x, Math.max(this.LV.arena, this.arenaLeft() + 40) + 70, WORLD - 110); },

  // running into Mochi, or coming down on it
  bossTouch() {
    const h = this.hero, b = this.boss;
    if (this.down || this.time.now < this.stompSafe || (!this.thrown && this.stomping(b))) return;
    if (this.overlaps(this.inset(h.body, 12), this.inset(b.body, 12))) this.hitHero(Math.sign(h.x - b.x) || 1, this.BC.dmg, b.x);
  },

  // Mochi lands on the boss: a hit, and thrown well clear: to its own side, away from a wall close by, or behind a boss on
  // the run. No steering, second jump or stomp until the feet touch the ground (thrown), or Mochi bounced on its back to the end
  stompBoss() {
    const h = this.hero, b = this.boss;
    this.stompChain = 0; b.setScale(this.BC.scale);
    this.stomp(b, () => this.strikeBoss(true));
    const run = b.body.velocity.x, dir = h.x < b.x ? -1 : 1, W = this.physics.world.bounds;
    const wall = (dir < 0 ? h.x - W.x : W.right - h.x) < 170;
    h.body.setVelocityX((Math.abs(run) > 200 ? -Math.sign(run) : wall ? -dir : dir) * BOSS.THROW);
    this.airJump = false; this.thrown = true;
  },

  // where it will come down
  markSpot(x) {
    this.bossMark?.destroy();
    this.bossMark = this.add.ellipse(x, GROUND + 3, 130, 20, 0x5a1408, 0.45).setScale(0.3).setDepth(1);
    this.tweens.add({ targets: this.bossMark, scale: 1, duration: 500 });
  },

  bossPuffs(A, every, x) {
    if (A.t < A.puff) return;
    A.puff = A.t + every;
    this.fx("fxDust", x, GROUND - 10, 80).setTint(this.BC.dust ?? 0xffffff);
  },

  // it comes down hard; waves: a low wave runs off to both sides, to be jumped
  bossLand(waves) {
    const b = this.boss;
    b.body.setAllowGravity(true).setGravityY(0).setVelocity(0, 0); b.setAngle(0);
    this.bossMark?.destroy(); this.bossMark = null;
    this.cameras.main.shake(220, 0.011); Sfx.thud(); this.dust(b.x, GROUND, 8);
    if (waves) for (const dir of [-1, 1]) this.bossWaves.push({ x: b.x + dir * 40, dir, left: BOSS.WAVE_LEN, puff: 0 });
  },

  bossThrow() {
    const b = this.boss, h = this.hero, S = this.BC.shot, x = b.x + this.bossSide() * 55, y = b.y - 95, T = 0.95, g = 1100;
    const to = h.x + h.body.velocity.x * 0.35 + Phaser.Math.Between(-35, 35);
    const img = this.add.image(x, y, S.key).setDepth(3); img.setScale(40 / img.height);
    this.bossShots.push({ img, vx: (to - x) / T, vy: (GROUND - 16 - y - g * T * T / 2) / T, g, bounce: S.bounce });
    Sfx.noise(0.12, 0.2, 1400, "bandpass", 0, 500);
  },

  breakShot(s) {
    const { x, y } = s.img;
    Sfx.smash(); this.fx("fxDust", x, Math.min(GROUND - 10, y + 8), 70).setTint(this.BC.shot.bits); this.sparkle(x, y, this.BC.shot.bits, 8);
    s.img.destroy(); s.gone = true;
  },

  // what the boss threw and the waves of its landings
  updateShots() {
    if (!this.bossShots.length && !this.bossWaves.length) return;
    const h = this.hero, dt = Math.min(0.05, this.game.loop.delta / 1000), body = this.inset(h.body, 12);
    for (const s of this.bossShots) {
      s.vy += s.g * dt; s.img.x += s.vx * dt; s.img.y += s.vy * dt; s.img.angle += Math.sign(s.vx) * 300 * dt;
      if (!this.down && this.time.now >= this.invulnUntil && this.overlaps(body, { x: s.img.x - 14, y: s.img.y - 14, width: 28, height: 28 })) { this.hitHero(Math.sign(s.vx) || 1, this.BC.dmg, s.img.x); this.breakShot(s); }
      else if (s.img.y >= GROUND - 16 && s.vy > 0) {
        if (s.bounce-- <= 0) this.breakShot(s);
        else { s.img.y = GROUND - 16; s.vy *= -0.55; Sfx.tone(260, 160, 0.06, "triangle", 0.12); }
      }
    }
    this.bossShots = this.bossShots.filter(s => !s.gone);
    for (const w of this.bossWaves) {
      w.x += w.dir * BOSS.WAVE * dt; w.left -= BOSS.WAVE * dt; w.puff -= dt;
      if (w.puff <= 0) { w.puff = 0.07; this.fx("fxDust", w.x, GROUND - 14, 110).setTint(this.BC.dust ?? 0xffffff); }
      if (Math.abs(h.x - w.x) < 24 && h.y > GROUND - 24) this.hitHero(w.dir, this.BC.dmg, w.x);
    }
    this.bossWaves = this.bossWaves.filter(w => w.left > 0 && w.x > this.LV.arena && w.x < WORLD - 40);
  },

  // the boss is down: the gate's door opens and lets Mochi through
  openGate() {
    if (this.gateOpen) return;
    const key = this.art + "Gate";
    if (!this.anims.exists(key)) this.anims.create({ key, frames: this.anims.generateFrameNumbers(key), frameRate: 10 });
    this.gateOpen = true; this.gate.play(key);
    for (let i = 0; i < 3; i++) this.time.delayedCall(i * 200, () => this.sparkle(this.gate.x + Phaser.Math.Between(-50, 50), this.gate.y - Phaser.Math.Between(60, 180), 0xffe066, 12));
    Sfx.checkpoint();
    // THE GATE IS OPEN!, drawn in each art's own look (goal-gate-kp.png ...): under the clock, the tall ones a little smaller
    const plate = this.add.image(0, 0, "goalGate" + this.art), tall = plate.height / plate.width, w = tall > 0.8 ? 200 : 230;
    this.popPlate([plate], w, 1800, 62 + w * tall / 2);
  },

  winPlat() {
    if (this.won) return;
    const h = this.hero;
    this.won = true; this.busy = "wave";
    if (this.pad) { for (const id of [...this.padTouch.keys()]) this.padRelease({ id }); this.padBox.setVisible(false); }
    h.setFlipX(false).play("wave"); h.body.setVelocityY(-380);
    this.time.delayedCall(700, () => h.body.setVelocityY(-300)); // a second hop; the fist pump plays on, not from its start
    for (let i = 0; i < 4; i++) this.time.delayedCall(i * 250, () => this.sparkle(h.x + Phaser.Math.Between(-60, 60), h.y - Phaser.Math.Between(40, 130), 0xffe066, 10));
    Sfx.music.stop(); Sfx.win();
    progress.clear(this.levelN);
    const time = this.LV.time - this.timeLeft, bonus = Math.ceil(this.timeLeft) * PLAT.SCORE.time;
    const stars = 1 + (this.flowerCount === this.flowers.length) + (this.coinCount >= PLAT.STAR_COINS * this.coinsTotal);
    const best = progress.record(this.levelN, { coins: this.coinCount, flowers: this.flowerCount, stars, score: this.score + bonus });
    this.gear.setVisible(false);
    const next = nextLevel(this.levelN);
    this.time.delayedCall(1600, () => this.whenHere(picturesLike(/^clear/), () => this.clearCard({ coins: this.coinCount, coinsTotal: this.coinsTotal,
      flowers: this.flowerCount, flowersTotal: this.flowers.length, time, best, next, score: this.score, bonus, stars })));
  },

  // the drawn puff on the ground at x, y: n 1 (a running step) to 6 (a big landing)
  dust(x, y, n) {
    this.fx("fxDust", x, y + 5, 34 + n * 13).setOrigin(0.5, 1).setDepth(2).setFlipX(Math.random() < 0.5);
  },

  sparkle(x, y, color, n) {
    for (let i = 0; i < n; i++) {
      const a = Math.random() * Math.PI * 2, d = 30 + Math.random() * 40;
      const p = this.add.star(x, y, 4, 2, 6, color).setDepth(20);
      this.tweens.add({ targets: p, x: x + Math.cos(a) * d, y: y + Math.sin(a) * d, angle: 180, scale: 0.2, alpha: 0, duration: 520, ease: "Quad.easeOut", onComplete: () => p.destroy() });
    }
  },

  fmtTime(s) { s = Math.ceil(s); return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`; },

  // top centre: countdown; top right: coins and hibiscus beside the ⚙. Animated hudTimer / hudPill pieces (plain
  // capsules, a light sweep over the gold: build_hud3.py), the counters written over them
  createPlatHud() {
    const font = { font: "bold 16px " + FONT, color: "#ffffff", stroke: "#06121a", strokeThickness: 3 };
    this.timerPiece = this.hudPiece("hudTimer", 0, 0, ROW_S);
    this.coinPiece = this.hudPiece("hudPill", 0, 0, ROW_S);
    this.flowerPiece = this.hudPiece("hudPill", 0, 0, ROW_S);
    this.timerText = this.add.text(0, 0, "", font).setOrigin(0.5, 0.5);
    this.coinText = this.add.text(0, 0, "", font).setOrigin(0, 0.5);
    this.flowerText = this.add.text(0, 0, "", font).setOrigin(0, 0.5);
    this.coinIcon = this.add.image(0, 0, "kpCoin");
    this.flowerIcon = this.add.image(0, 0, "kpMist");
    // lives on the right of the Mochi panel's name plate; the score under the timer
    this.livesText = this.add.text(0, 0, "", { ...font, font: "bold 14px " + FONT }).setOrigin(1, 0.5);
    this.powerIcon = this.add.image(0, 0, "puFire").setVisible(false);
    this.powerText = this.add.text(0, 0, "", { ...font, font: "bold 18px " + FONT, strokeThickness: 3 }).setOrigin(0, 0.5).setVisible(false); // how many uses are left
    this.scoreText = this.add.text(0, 0, "", { ...font, font: "bold 14px " + FONT }).setOrigin(0.5, 0.5);
    this.platHud = this.add.container(0, 0, [this.timerPiece, this.coinPiece, this.flowerPiece, this.coinIcon, this.flowerIcon, this.timerText, this.coinText, this.flowerText, this.livesText, this.scoreText, this.powerIcon, this.powerText]).setScrollFactor(0).setDepth(10);
    this.layoutPlatHud();
  },

  layoutPlatHud() {
    // GAP between pieces (their side sparkles included). Narrow views: the row (two 389-wide pills, the 473-wide
    // timer) shrinks to fit beside the Mochi panel
    const GAP = 8, VW = this.viewW(), y = GEAR_Y, gearL = this.gearX() - 96 * GEAR_S * this.gearK();
    const S = Math.min(ROW_S, (gearL - (PANEL_X + this.barW() + 657 * PANEL_S) - 4 * GAP) / 1251);
    for (const p of [this.timerPiece, this.coinPiece, this.flowerPiece]) p.setScale(S);
    // a pill whose art ends at right: returns its icon socket's centre x (art 1..390 wide, socket at 86,113)
    const pill = (p, right) => { const x = right - 390 * S; p.setPosition(x, y - 113 * S); return x + 86 * S; };
    const fx = pill(this.flowerPiece, gearL - GAP), cx = pill(this.coinPiece, fx - 85 * S - GAP);
    // the timer plaque (art 4..477 wide, its middle at 240; clock at 66,110, the time centred at 293 in the rest) centred on the view,
    // kept clear of the coin pill on narrow views
    const tc = Math.min(VW / 2, cx - 85 * S - GAP - 237 * S), tx = tc - 240 * S;
    this.timerPiece.setPosition(tx, y - 109 * S);
    this.timerText.setPosition(tx + 293 * S, y);
    this.scoreText.setPosition(tx + 240 * S, y + 25);
    this.livesText.setPosition(LIVES_X * HUD_S + this.barW(), LIVES_Y * HUD_S);
    this.powerIcon.setPosition(POWER_X * HUD_S + this.barW(), POWER_Y * HUD_S);
    this.powerText.setPosition(this.powerIcon.x + 25, this.powerIcon.y - 1.5); // Baloo's figures sit that much low in their line
    const size = (img, px) => img.setDisplaySize(px, px * img.height / img.width);
    const k = S / 0.36; // icon sizes below are for the pills at 0.36
    size(this.coinIcon.setPosition(cx, y), 22 * k); this.flowerIcon.setPosition(fx, y).setDisplaySize(30 * k * this.flowerIcon.width / this.flowerIcon.height, 30 * k); // a tall bottle: sized by height
    this.coinText.setPosition(cx + 50 * S, y); this.flowerText.setPosition(fx + 50 * S, y);
    this.paintCounters(); this.drawTimer(true); this.paintLives(); this.addScore(0);
  },

  paintLives(pop) {
    this.livesText?.setText(`x${this.lives}`);
    if (pop) { this.hudLive = this.time.now + 600; this.tweens.killTweensOf(this.livesText); this.livesText.setScale(1); this.tweens.add({ targets: this.livesText, scale: 1.5, duration: 120, yoyo: true, repeat: 1 }); }
  },

  // p points; at x,y (world) they float up from where they were won
  addScore(p, x, y) {
    this.score += p;
    this.scoreText?.setText(String(this.score).padStart(6, "0"));
    if (x !== undefined) this.floatText(x, y, String(p), "#ffffff");
  },

  gainCoin(x, y) {
    this.coinCount++; Sfx.coin(); this.addScore(PLAT.SCORE.coin); this.paintCounters(true);
    if (this.coinCount % LIFE_COINS === 0) this.oneUp(x, y - 20);
  },

  // hit-blocks (LV.blocks: { x: left edge, top, item, crate }): solid squares. A bonus block bumped from below gives its
  // item (coin, coins: one a bump, ketupat, fire, wau; none: a coin) and goes dull; a crate breaks (bump, claw, fire),
  // with a coin when item is coin. fromAbove: the one-way platforms' test (createPlat)
  createBlocks(fromAbove) {
    const S = PLAT.BLOCK;
    this.blockGroup = this.physics.add.staticGroup(); this.items = []; this.bumped = []; this.blockCoins = 0;
    this.power = null; this.emberAt = 0;
    for (const d of this.LV.blocks || []) {
      const b = this.blockGroup.create(d.x + S / 2, d.top + S / 2, d.crate ? "puCrate" : "puBlock").setDisplaySize(S, S).setDepth(2).refreshBody();
      b.D = d; b.bumpAt = 0; b.home = b.y;
      b.left = d.crate ? 1 : d.item === "coins" ? PLAT.BLOCK_COINS : 1; // gifts left
      b.surf = { x0: d.x, x1: d.x + S, top: d.top };
      b.hidden = !!d.hidden;
      if (b.hidden) b.setVisible(false); else this.surfaces.push(b.surf);
      if (d.item === "coin" || d.item === "coins" || (!d.crate && !d.item)) this.blockCoins += b.left;
    }
    // a head bump; several blocks touched at once: updateBlocks takes the one nearest Mochi's middle
    this.physics.add.collider(this.hero, this.blockGroup, (h, b) => { if (h.body.touching.up || h.body.blocked.up) this.bumped.push(b); },
      (h, b) => !b.hidden || (h.body.velocity.y < 0 && h.body.prev.y >= b.body.bottom - 6));
    this.fireGroup = this.physics.add.group({ allowGravity: false }); // flies straight, past one-way platforms
    this.physics.add.collider(this.fireGroup, this.solids);
    this.physics.add.collider(this.fireGroup, this.blockGroup, (f, b) => {
      if (!f.body.touching.left && !f.body.touching.right) return; // only skims its top or bottom: it flies on
      if (b.D.crate) this.breakCrate(b);
      if (!(b.D.crate && f.big)) f.dead = true;
    }, (f, b) => !b.hidden);
    for (const key of ["fxFire", "fxItem", "fxHand"]) this.fx(key, 0, 0, 1).destroy(); // makes its animation
    this.chargeBall = this.add.sprite(0, 0, "fxFire").setDepth(this.hero.depth - 0.01).setVisible(false).play({ key: "fxFire", repeat: -1 });
    this.keepOn(this.chargeBall, 0, 0);
    const lay = (z, key) => this.add.sprite(0, 0, key).setDepth(this.hero.depth + z).setVisible(false);
    this.handFires = [0, 13].map(startFrame => lay(0.001, "fxHand").play({ key: "fxHand", repeat: -1, startFrame }));
    this.gloves = lay(0.002, "heroPower"); this.headLight = lay(0.003, "heroPower");
    const paint = () => this.paintPowered();
    this.events.on("prerender", paint).once("shutdown", () => this.events.off("prerender", paint));
  },

  // level 2's durians (LV.fruit: x): while Mochi is near, one falls at x again and again, its shadow showing first, past the monsters;
  // level 4's bouncy leaves (LV.leaves: x): on the surface at x, they fling a Mochi landing on them high. Level 6: stalactites, which
  // hang from the roof and shake before they fall, and spiders' webs (PLAT_ART drop, leaf)
  createHazards() {
    const { drop = "puDurian", leaf = "krLeaf", face = 10, bits = 0xd8d040 } = PLAT_ART[this.art];
    this.drop = { key: drop, bits, hangs: drop === "kvSpike" };
    this.fruits = (this.LV.fruit || []).map(x => ({ x, next: 0, img: null, shadow: null }));
    if (this.drop.hangs) for (const f of this.fruits) this.hangSpike(f);
    this.leaves = (this.LV.leaves || []).map(x => {
      const ground = this.surfaceTopAt(x, 160, true) ?? GROUND; // on the floor or a hill, like the secret props
      const img = this.add.image(x, ground + 4, leaf).setOrigin(0.5, 1).setScale(1 / ART).setDepth(1.6);
      return { x, top: ground + 4 - img.displayHeight + face, img, s: 1 / ART };
    });
    if (this.room?.play === "glow") this.leaves.push(...this.room.shrooms); // level 4's secret room: they fling the same way
  },

  updateHazards(now, dt) {
    const h = this.hero, b = h.body, k = this.keys;
    for (const l of this.leaves) if (!this.down && b.velocity.y > 0 && Math.abs(h.x - l.x) < 62 && b.prev.y + b.height <= l.top + 10 && b.bottom >= l.top) {
      const held = this.touch || k.SPACE.isDown || k.UP.isDown || k.W.isDown; // a touch screen: always the high fling
      b.y = l.top - b.height; b.setVelocityY(held ? -PLAT.LEAF_V : -PLAT.LEAF_TAP_V);
      this.jumping = held; this.jumpCut = false; this.lastGround = 0; this.stompChain = 0; this.jumpBuffer = 0; this.airJump = true; this.jumpFrom = l.top;
      Sfx.boing(); this.dust(h.x, l.top, 4);
      this.tweens.killTweensOf(l.img); l.img.setScale(l.s);
      this.tweens.add({ targets: l.img, scaleY: 0.7 * l.s, scaleX: 1.08 * l.s, duration: 80, yoyo: true, ease: "Quad.easeOut" });
      if (l.glow) this.lightShroom(l);
    }
    const top = this.cameras.main.worldView.y;
    for (const f of this.fruits) {
      if (!f.shadow && now >= f.next && (f.once || h.x > f.x - 420 && h.x < f.x + 120) && !this.inRoom && !this.down) {
        f.top = this.surfaceTopAt(f.x, -400) ?? H + 80;
        f.shadow = this.add.ellipse(f.x, f.top + 2, 56, 14, 0x000000, 0.28).setScale(0.15).setDepth(1);
        this.tweens.add({ targets: f.shadow, scale: 1, duration: PLAT.FRUIT_WARN + 750 });
        f.dropAt = now + (this.drop.hangs ? PLAT.SPIKE_WARN : PLAT.FRUIT_WARN);
        if (this.drop.hangs) { if (!f.spike) this.hangSpike(f); Sfx.noise(0.35, 0.16, 700, "bandpass", 0, 300); }
      }
      if (f.spike && !f.img) { // hangs from the view's top edge, grown out again after a fall; shakes, dust trickling, before it lets go
        const s = f.spike, shakes = f.shadow && now < f.dropAt;
        f.out = Math.min(1, f.out + dt * (f.once ? 6 : 1.2));
        s.setPosition(f.x + (shakes ? Math.sin(now / 14) * 2.6 : 0), top - 12 - (1 - f.out) * PLAT.SPIKE_H).setVisible(!this.inRoom);
        if (shakes && now > (f.puff || 0)) { f.puff = now + 170; this.dust(f.x, top + PLAT.SPIKE_H * 0.6, 1); }
      }
      if (f.shadow && !f.img && now >= f.dropAt) {
        f.img = this.drop.hangs ? f.spike : this.add.image(f.x, top - 40, this.drop.key).setScale(1 / ART).setDepth(2.5); f.vy = 0; f.spike = null;
        if (this.drop.hangs) f.img.setOrigin(0.5).setY(f.img.y + f.img.displayHeight / 2); // from its middle now, as a durian
        Sfx.tone(900, 500, 0.25, "sine", 0.05);
      }
      if (!f.img) continue;
      f.vy += PLAT.FRUIT_G * dt; f.img.y += f.vy * dt; if (!this.drop.hangs) f.img.angle += 160 * dt;
      const tall = this.drop.hangs ? f.img.displayHeight * 0.44 : 18, box = { x: f.img.x - 18, y: f.img.y - tall, width: 36, height: 2 * tall };
      if (!this.down && now >= this.invulnUntil && this.overlaps(box, this.inset(b, 12))) { this.hitHero(Math.sign(h.x - f.x) || 1, 1, f.x); this.smashFruit(f); continue; }
      if (f.img.y + (this.drop.hangs ? f.img.displayHeight / 2 : 20) >= f.top) this.smashFruit(f);
    }
    this.fruits = this.fruits.filter(f => !(f.once && f.fell)); // the boss's
  },

  smashFruit(f) {
    const x = f.img.x, y = f.img.y;
    Sfx.smash(); this.dust(x, y + 16, 6); this.sparkle(x, y, this.drop.bits, 6);
    this.clearFruit(f); f.fell = true; f.next = this.time.now + PLAT.FRUIT_GAP + Math.random() * 600;
  },

  clearFruit(f) {
    f.img?.destroy(); f.shadow?.destroy(); f.img = null; f.shadow = null;
    if (f.once) { f.spike?.destroy(); f.spike = null; } else if (this.drop.hangs && !f.spike) this.hangSpike(f);
  },

  // the stalactite of the fall spot f, still drawn back into the roof (updateHazards lets it out)
  hangSpike(f) {
    f.spike = this.add.image(f.x, -9999, this.drop.key).setOrigin(0.5, 0).setDepth(2.5); f.out = 0;
    f.spike.setScale(PLAT.SPIKE_H / f.spike.height);
  },

  // the secret (LV.secret: { x, exit, prop, room, ladder, play }): the prop stands on the ground at x and again at exit. Down on it
  // (on a touch screen: standing still on it) takes Mochi into a room built past the level's end, each level's with a play
  // of its own (ROOMS); the way out at its far end (ladder: its share of the picture) brings Mochi up out of the prop at exit,
  // further on. solid: createPlat's, for the room's floor
  createSecret(solid) {
    this.secretCoins = []; this.inRoom = false; this.room = null; this.puzzle = null; this.portal = null; this.portalUsed = false;
    this.warping = false; this.stillSince = 0; this.hintAt = 0;
    const S = this.LV.secret;
    if (!S) return;
    const rx = this.roomX = WORLD + 2000, f = x => rx + x, D = ROOMS[S.play];
    // a prop stands on the floor or a hill (the highest surface top under 160), never on a block row or a platform
    const prop = x => this.add.image(x, (this.surfaceTopAt(x, 160, true) ?? GROUND) + 6, S.prop).setOrigin(0.5, 1).setScale(1 / ART).setDepth(1);
    prop(S.x); prop(S.exit);
    // copies of the picture's left part, every other one mirrored so the seams match, then the whole picture with the way
    // out at the far end. Its floor lies under Mochi's feet
    const tex = this.textures.get(S.room), src = tex.getSourceImage(), scale = PLAT.VIEW * D.zoom / src.height, cut = Math.round(src.width * PLAT.ROOM_CUT);
    if (!tex.has("mid")) tex.add("mid", 0, 0, 0, cut, src.height);
    const midW = cut * scale, fullW = src.width * scale, L = this.roomL = D.mids * midW + fullW, y = GROUND - PLAT.ROOM_FLOOR * src.height * scale;
    for (let i = this.touch ? -1 : 0; i < D.mids; i++) this.add.image(rx + i * midW, y, S.room, "mid").setOrigin(0).setScale(scale).setFlipX(i % 2 !== 0).setDepth(-9);
    this.add.image(rx + L - fullW, y, S.room, "__BASE").setOrigin(0).setScale(scale).setDepth(-9);
    this.ladderX = rx + L - fullW + fullW * S.ladder;
    solid(rx - 200, rx + L + 2000, GROUND, true); // past L too: a window wider than the room (fitRoom)
    const R = this.room = { play: S.play, D }, veil = (color, alpha, depth) => this.add.rectangle(rx - 300, PLAT.VIEW_TOP, L + 1750, PLAT.VIEW, color, alpha).setOrigin(0).setDepth(depth);
    if (S.play === "swim") {
      veil(0x2fd6e0, 0.12, 3.6); R.strokeAt = 0; R.bubbleAt = 0; // Mochi is in the water too
      this.secretCoins = [{ arc: [f(220), f(640), 270, 60, 9] }, { arc: [f(740), f(1160), 40, 250, 9] }, { arc: [f(1260), f(1680), 270, 60, 9] }, { line: [f(1780), f(1960), 60, 5] }];
    } else if (S.play === "rain") Object.assign(R, { drops: [], n: 0, until: 0, next: 0 });
    else if (S.play === "cannon") {
      R.shot = null;
      R.guns = D.at.map(x => { const img = this.add.image(f(x), GROUND + 6, "puCannon").setOrigin(0.5, 1).setDepth(3.2); return { x: f(x), img: img.setScale(112 / img.height) }; });
      // the coins hang on the shot's path: a parabola round its highest point, at Mochi's middle
      const T = D.VY / D.G, top = GROUND - 70 - D.VY * T / 2 - 40;
      this.secretCoins = R.guns.map(g => ({ arc: [g.x + 30 + D.VX * T - 200, g.x + 30 + D.VX * T + 200, top + D.G / 2 * (200 / D.VX) ** 2, top, 9] }));
    } else if (S.play === "raft") {
      const img = this.physics.add.image(0, 0, "puSampan").setOrigin(0).setDepth(3.3), s = D.W / img.width; // in front of Mochi's feet
      const deck = img.height * D.ROW;
      img.setScale(s).setPosition(f(30), GROUND - D.DECK - deck * s);
      img.body.setAllowGravity(false).setImmovable(true).setSize(img.width * 0.86, 40 / s).setOffset(img.width * 0.07, deck); img.body.friction.x = 0;
      R.boat = { img, x: img.x, y: img.y, boat: true, gone: false };
      this.secretCoins = [0, 1, 2, 3, 4].map(i => ({ arc: [f(330 + i * 330), f(530 + i * 330), i % 2 ? 230 : 190, i % 2 ? 110 : 70, 6] }));
    } else if (S.play === "chime") {
      this.softGlow();
      R.bells = D.at.map((x, i) => {
        const img = this.add.image(f(x), GROUND + 6, "puChime" + (i + 1)).setOrigin(0.5, 1).setDepth(1.6), s = 118 / img.height;
        const lit = this.add.image(f(x), GROUND - 62, "softGlow").setDisplaySize(290, 290).setAlpha(0).setTint(D.TINT[i]).setBlendMode("ADD").setDepth(1.7);
        return { i, x: f(x), top: GROUND - 92, img: img.setScale(s), s, bell: true, lit };
      });
      Object.assign(R, { round: 0, tune: [], step: 0, at: 0, sing: -1 });
      this.secretCoins = [{ line: [f(130), f(290), 250, 4] }, { line: [f(1480), f(1760), 250, 6] }];
    } else {
      this.softGlow();
      R.dark = veil(0x05030f, D.DARK, -8); R.lit = 0;
      R.shrooms = D.at.map(x => {
        const img = this.add.image(f(x), GROUND + 6, "puShroom").setOrigin(0.5, 1).setDepth(1.6), s = 96 / img.height;
        return { x: f(x), top: GROUND + 6 - 96 + 12, img: img.setScale(s).setTint(0x5a6088), s, glow: true, on: false };
      });
      this.secretCoins = D.at.map(x => ({ line: [f(x - 40), f(x + 40), 70, 3] }));
    }
  },

  // a soft round light: mint for the mushrooms, white for the crystals, which tint it
  softGlow() {
    if (this.textures.exists("softGlow")) this.textures.remove("softGlow");
    const t = this.textures.createCanvas("softGlow", 128, 128), g = t.getContext(), a = g.createRadialGradient(64, 64, 0, 64, 64, 64), c = this.LV.secret.play === "chime" ? "255,255,255" : "95,255,224";
    a.addColorStop(0, `rgba(${c},1)`); a.addColorStop(0.4, `rgba(${c},0.4)`); a.addColorStop(1, `rgba(${c},0)`);
    g.fillStyle = a; g.fillRect(0, 0, 128, 128); t.refresh();
  },

  // water: every press of jump (or holding it) is a stroke up; Mochi sinks slowly
  swim(now, held) {
    const D = ROOMS.swim, R = this.room, h = this.hero, b = h.body;
    if ((this.jumpBuffer && now - R.strokeAt > 150) || (held && now - R.strokeAt > 430)) {
      this.jumpBuffer = 0; R.strokeAt = now; b.setVelocityY(-D.V); Sfx.tone(260, 520, 0.14, "sine", 0.1);
      for (let i = 0; i < 3; i++) this.bubble(h.x + Phaser.Math.Between(-16, 16), h.y - Phaser.Math.Between(10, 40));
    }
    b.setGravityY(D.G - GRAVITY).setVelocity(Phaser.Math.Clamp(b.velocity.x, -D.X, D.X), Math.min(b.velocity.y, D.FALL));
    if (h.y < this.viewTop() + PLAT.CAM_FEET) b.setVelocityY(Math.max(0, b.velocity.y));
    if (now > R.bubbleAt) { R.bubbleAt = now + 650; this.bubble(h.x + (h.flipX ? -22 : 22), h.y - 58); }
  },

  bubble(x, y) {
    const c = this.add.circle(x, y, Phaser.Math.Between(2, 6), 0xffffff, 0.2).setStrokeStyle(1.5, 0xffffff, 0.8).setDepth(3.5);
    this.tweens.add({ targets: c, y: y - Phaser.Math.Between(90, 170), x: x + Phaser.Math.Between(-14, 14), alpha: 0, duration: 1500, onComplete: () => c.destroy() });
  },

  // the play of the room Mochi is in; true while it moves Mochi itself
  updateRoom(onGround, now, dt) {
    const R = this.room, D = R.D, h = this.hero, b = h.body;
    if (R.play === "rain" && !R.done) {
      if (now < R.until && now > R.next) {
        R.next = now + D.GAP;
        const c = this.add.sprite(this.roomX + Phaser.Math.Between(60, this.roomL - 60), PLAT.VIEW_TOP - 20, "kpCoinSpin").setScale(28 / 64 / ART).setDepth(2).play("coinSpin");
        c.vy = Phaser.Math.Between(190, 330); R.drops.push(c);
      }
      for (const c of R.drops) {
        c.y += c.vy * dt;
        if (this.overlaps({ x: c.x - 16, y: c.y - 16, width: 32, height: 32 }, b)) { this.coinsTotal++; R.n++; this.gainCoin(c.x, c.y); this.sparkle(c.x, c.y, 0xffe066, 4); c.destroy(); }
        else if (c.y > GROUND + 4) { this.dust(c.x, GROUND, 1); c.destroy(); }
      }
      R.drops = R.drops.filter(c => c.active);
      if (now > R.until && !R.drops.length) { R.done = true; this.countPlate("roomCoins", R.n, 280, 1600, 130); this.time.delayedCall(1300, () => { if (this.inRoom && !this.down) this.exitRoom(); }); } // up and out of the jar
    }
    if (R.play === "raft") {
      const boat = R.boat.img.body;
      if (onGround && b.bottom > GROUND - 6) { // in the river: back on the boat, wet
        this.splash(h.x, GROUND - D.DECK + 8); Sfx.yelp(); this.busy = null; this.lastGround = 0; b.reset(boat.center.x, boat.y - 90);
      } else if (!onGround && R.boat.gone && boat.right < this.ladderX + 46) h.x += D.V * dt; // the air drifts along with the boat: a jump comes down on it again
    }
    if (R.play === "chime") {
      this.singTune(now);
      for (const c of R.bells) if (b.velocity.y > 60 && Math.abs(h.x - c.x) < 46 && b.prev.y + b.height <= c.top + 12 && b.bottom >= c.top) { // landed on: it rings and tosses Mochi up
        b.y = c.top - b.height; b.setVelocityY(-PLAT.STOMP_V); this.jumping = true; this.jumpCut = false; this.lastGround = 0; this.airJump = true; this.jumpFrom = c.top;
        this.ringBell(c);
      }
    }
    const s = R.shot;
    if (R.play !== "cannon" || this.busy === "hurt") return false;
    if (!s) {
      const g = onGround && !this.busy && R.guns.find(g => Math.abs(h.x - g.x) < 24);
      if (!g) return false;
      R.shot = { g, at: now + 520 }; b.setVelocity(0, 0); b.moves = false; h.setVisible(false);
      Sfx.tone(180, 420, 0.5, "triangle", 0.12);
      this.tweens.add({ targets: g.img, scaleX: g.img.scaleX * 1.06, scaleY: g.img.scaleY * 0.92, duration: 130, yoyo: true, repeat: 1 });
      return true;
    }
    if (!s.fired) {
      if (now < s.at) return true;
      s.fired = now; h.setVisible(true).setFlipX(false); b.moves = true; b.reset(s.g.x + 30, GROUND - 70);
      b.setGravityY(D.G - GRAVITY).setVelocity(D.VX, -D.VY);
      Sfx.noise(0.35, 0.5, 260, "lowpass", 0, 60); this.dust(s.g.x + 44, GROUND - 66, 6); this.sparkle(s.g.x + 44, GROUND - 80, 0xffc04a, 10);
      this.tweens.add({ targets: s.g.img, x: s.g.x - 12, duration: 70, yoyo: true, ease: "Quad.easeOut" });
      return true;
    }
    if (onGround && now - s.fired > 250) { R.shot = null; return false; }
    this.jumpPose(true, now);
    return true;
  },

  // the crystals sing the round's tune, one lighting up after the other; then they wait for Mochi to ring it back
  singTune(now) {
    const R = this.room, D = R.D;
    if (R.at && now >= R.at && R.sing < R.tune.length) {
      if (R.sing >= 0) this.lightBell(R.bells[R.tune[R.sing]]);
      R.sing++; R.at = now + D.BEAT;
    }
  },

  lightBell(c, wrong) {
    const f = ROOMS.chime.NOTES[c.i];
    if (wrong) Sfx.tone(170, 120, 0.3, "sawtooth", 0.08); else { Sfx.tone(f, f, 0.5, "sine", 0.2); Sfx.tone(f * 2, f * 2, 0.3, "triangle", 0.06); }
    this.tweens.killTweensOf([c.lit, c.img]); c.img.setScale(c.s); c.lit.setAlpha(wrong ? 0.25 : 0.95);
    this.tweens.add({ targets: c.lit, alpha: 0, duration: 520, ease: "Quad.easeIn" });
    this.tweens.add({ targets: c.img, scaleY: c.s * 1.08, duration: 90, yoyo: true, ease: "Quad.easeOut" });
  },

  // Mochi rang crystal c. The right one: on to the next note, coins at the end of each round, an extra life after the last;
  // a wrong one: the same tune again
  ringBell(c) {
    const R = this.room, now = this.time.now;
    if (R.won || !R.tune.length || R.sing < R.tune.length) return void this.lightBell(c); // not its turn yet: only the sound
    if (R.tune[R.step] !== c.i) { this.lightBell(c, true); R.step = 0; R.sing = -1; R.at = now + 900; return; }
    this.lightBell(c);
    this.sparkle(c.x, c.top, ROOMS.chime.TINT[c.i], 8);
    if (++R.step < R.tune.length) return;
    for (let i = 0; i < 5; i++) this.time.delayedCall(200 + i * 90, () => { this.coinsTotal++; this.popCoin(c.x + (i - 2) * 30, c.top - 10); });
    if (++R.round < R.D.TUNE.length) return this.newTune(now + 1500);
    R.won = true; Sfx.checkpoint();
    for (const [i, b] of R.bells.entries()) this.time.delayedCall(500 + i * 130, () => this.lightBell(b));
    this.spawnItem("1up", { x: this.ladderX - 150, home: GROUND - 90, D: { top: GROUND - 24 } });
  },

  // no crystal twice running: the second flash could not be told from the first
  newTune(at) {
    const R = this.room, t = [];
    while (t.length < R.D.TUNE[R.round]) { const i = Phaser.Math.Between(0, R.bells.length - 1); if (i !== t[t.length - 1]) t.push(i); }
    Object.assign(R, { tune: t, step: 0, sing: -1, at });
  },

  splash(x, y) {
    Sfx.noise(0.45, 0.4, 900, "lowpass", 0, 250);
    for (let i = 0; i < 9; i++) this.bubble(x + Phaser.Math.Between(-34, 34), y - Phaser.Math.Between(0, 14));
    this.fx("fxDust", x, y - 4, 100).setTint(0xbdf3ee).setDepth(3.5);
  },

  // a room's drawn plate (room-<name>.png, build_rooms.py), under the clock and the score
  roomSign(name, ms, text) { this.bossSign("room" + name, 260, ms, text, 64); },

  // a dark mushroom landed on lights up for good: coins jump out, and the tree gets lighter. All of them: an extra life
  lightShroom(l) {
    if (l.on) return;
    const R = this.room, n = R.shrooms.length;
    l.on = true; R.lit++; l.img.clearTint();
    this.add.image(l.x, l.top + 26, "softGlow").setDisplaySize(330, 330).setAlpha(0.6).setBlendMode("ADD").setDepth(1.5);
    this.tweens.add({ targets: R.dark, fillAlpha: R.D.DARK * (1 - R.lit / n), duration: 500 });
    this.sparkle(l.x, l.top, 0x9ffff0, 14); Sfx.tone(440 * 1.19 ** R.lit, 880 * 1.19 ** R.lit, 0.25, "sine", 0.14);
    for (let i = 0; i < 3; i++) this.time.delayedCall(i * 110, () => { this.coinsTotal++; this.popCoin(l.x + (i - 1) * 34, l.top); });
    if (R.lit < n) return;
    this.roomSign("Tree", 1800, "THE TREE GLOWS!");
    this.spawnItem("1up", { x: this.ladderX - 150, home: GROUND - 90, D: { top: GROUND - 24 } });
  },

  // the room is as long as its pictures, or the window if wider; called on entering and on a resize while inside
  // (game.html fitCams)
  fitRoom() {
    if (!this.inRoom) return;
    const W = Math.max(this.roomL, Math.ceil(this.worldW()));
    this.cameras.main.setBounds(this.roomX - this.padRoom(), PLAT.VIEW_TOP, W + this.padRoom(), PLAT.VIEW);
    this.physics.world.setBounds(this.roomX, 0, W, H);
  },

  // true while it has taken over the frame (going in or out)
  updateSecret(onGround, now, dt) {
    const S = this.LV.secret, h = this.hero, k = this.keys, JD = Phaser.Input.Keyboard.JustDown;
    if (!S) return false;
    if (this.inRoom) {
      if (this.updateRoom(onGround, now, dt)) return true;
      if (this.room.play !== "rain" && h.x > this.ladderX - 30 && (onGround || this.room.play === "swim")) { this.exitRoom(); return true; } // at the way out, or past it to the wall (the jar: when its rain is over)
      return false;
    }
    if (this.room.done) return false; // the jar has rained: empty
    if (Math.abs(h.body.velocity.x) > 5 || !onGround) this.stillSince = now;
    const near = Math.abs(h.x - S.x);
    if (near < 400 && now > this.hintAt) { // a glint now and then over the prop
      this.hintAt = now + 1600;
      this.sparkle(S.x + Phaser.Math.Between(-30, 30), GROUND - Phaser.Math.Between(60, 100), 0xffe066, 4);
    }
    if (near < 26 && onGround && !this.busy && ((JD(k.DOWN) || JD(k.S)) || (this.touch && now - this.stillSince > 700))) { this.enterRoom(); return true; }
    return false;
  },

  // body.moves off while the picture is tweened: the body follows it
  warp(tween, then) {
    const h = this.hero;
    this.warping = true; this.busy = null; h.body.moves = false; h.body.setVelocity(0, 0);
    h.anims.stop(); h.setTexture("hero", "jump_0");
    this.tweens.add({ targets: h, ...tween, duration: 380, ease: "Quad.easeIn", onComplete: () => {
      this.cameras.main.fadeOut(180, 0, 0, 0);
      this.time.delayedCall(200, () => { then(); this.cameras.main.fadeIn(250, 0, 0, 0); });
    } });
  },

  enterRoom() {
    const h = this.hero;
    Sfx.warpDown();
    this.warp({ y: h.y + 50, alpha: 0 }, () => {
      this.setRoom(true);
      h.setAlpha(1); h.body.moves = true; h.body.reset(this.roomX + 70, GROUND - 170);
      this.cameras.main.centerOn(h.x, this.viewMid());
      this.warping = false;
      const R = this.room;
      if (R.boat) { R.boat.gone = false; R.boat.img.body.reset(R.boat.x, R.boat.y); } // a second visit
      if (R.play === "chime" && !R.won) this.newTune(this.time.now + 2200);
      if (R.play === "rain" && !R.until) { R.next = this.time.now + 700; R.until = R.next + R.D.MS; }
      this.roomSign(R.play[0].toUpperCase() + R.play.slice(1), 2600, R.D.say);
    });
  },

  exitRoom() {
    const h = this.hero, x = this.LV.secret.exit, top = this.surfaceTopAt(x, 160, true) ?? GROUND;
    Sfx.warpUp();
    this.warp({ y: h.y - 140, alpha: 0 }, () => {
      this.setRoom(false);
      h.setPosition(x, top + 50).setAlpha(1).setFlipX(false);
      this.cameras.main.centerOn(x, this.viewMid());
      this.tweens.add({ targets: h, y: top - 30, duration: 300, ease: "Quad.easeOut", onComplete: () => {
        h.body.moves = true; h.body.reset(x, top - 30); this.warping = false; this.lastGround = 0;
      } });
    });
  },

  // the portal: a ring of carved stone on two steps, full of a turning teal swirl (portal-sheet.png, build_portal.py from a
  // KZMartMY clip), standing on the surface at x (top). Closed (scale 0) until openPortal grows it; ready once grown
  makePortal(x, top, open) {
    if (!this.anims.exists("portalMist")) this.anims.create({ key: "portalMist", frames: this.anims.generateFrameNumbers("portalSheet"), frameRate: 12, repeat: -1 });
    const p = this.add.sprite(x, top + 4, "portalSheet").setOrigin(0.5, 0.97).setDepth(1).play("portalMist");
    p.full = PLAT.PORTAL_H / p.height; p.sparkAt = 0; p.ready = open;
    p.setScale(open ? p.full : 0);
    return p;
  },

  // the 5th Mist: SPECIAL WORLD OPEN! (game.html showSpecial); the camera glides to the portal as it opens, then back.
  // A held moment: the clock, the enemies and Mochi wait (warping)
  openPortal() {
    const x = this.LV.arena - PLAT.PORTAL_BACK, top = this.surfaceTopAt(x, 160, true) ?? GROUND, h = this.hero, c = this.cameras.main;
    this.portal = this.makePortal(x, top, false);
    this.portalTop = top;
    this.showSpecial();
    this.warping = true; h.body.moves = false;
    c.stopFollow();
    c.pan(x, this.viewMid(), 700, "Sine.easeInOut", true, (cam, t) => {
      this.scrollParallax(); // followupdate is silent while the camera pans
      if (t < 1) return;
      Sfx.warpUp();
      this.tweens.add({ targets: this.portal, scale: this.portal.full, duration: 500, ease: "Back.easeOut", onComplete: () => { this.portal.ready = true; } });
      for (let i = 0; i < 3; i++) this.time.delayedCall(i * 180, () => this.sparkle(x + Phaser.Math.Between(-40, 40), top - Phaser.Math.Between(30, 130), 0xd8fff0, 12));
      this.time.delayedCall(1300, () => c.pan(h.x, this.viewMid(), 600, "Sine.easeInOut", true, (cam2, t2) => {
        this.scrollParallax();
        if (t2 < 1) return;
        c.startFollow(h, true, 0.1, 0.3, this.lookX, 0);
        this.warping = false; h.body.moves = true;
      }));
    });
  },

  // true while it has taken over the frame: Down on the open portal (Up is jump) (a touch screen: standing still on it) goes
  // in, once a run
  updatePortal(onGround, now) {
    const h = this.hero, k = this.keys, JD = Phaser.Input.Keyboard.JustDown;
    const p = this.portal;
    if (!p || this.portalUsed || this.inRoom || this.warping || !p.ready) return false;
    if (now > p.sparkAt) { p.sparkAt = now + 500; this.sparkle(p.x + Phaser.Math.Between(-30, 30), p.y - Phaser.Math.Between(30, 110), 0xd8fff0, 3); }
    if (Math.abs(h.x - p.x) < 34 && onGround && !this.busy
      && (JD(k.DOWN) || JD(k.S) || (this.touch && now - this.stillSince > 700))) { this.enterSpecial(); return true; }
    return false;
  },

  // in and out by walking: into a portal Mochi walks to its middle, up its steps, and fades into the swirl, a little
  // smaller as if going deeper; out of one Mochi steps from it the other way. No spin
  stepInto(x, then) {
    const h = this.hero, sx = h.scaleX, sy = h.scaleY;
    this.warping = true; this.busy = null; h.body.moves = false; h.body.setVelocity(0, 0);
    h.setFlipX(x < h.x).play("walk", true);
    this.tweens.add({ targets: h, x, duration: Math.max(120, Math.abs(x - h.x) * 6) });
    this.tweens.add({ targets: h, y: h.y - PLAT.PORTAL_STEP, delay: 150, duration: 260 });
    this.tweens.add({ targets: h, alpha: 0, scaleX: sx * 0.82, scaleY: sy * 0.82, delay: 150, duration: 520, ease: "Quad.easeIn", onComplete: () => {
      for (let i = 0; i < 2; i++) this.sparkle(x + Phaser.Math.Between(-24, 24), h.y - Phaser.Math.Between(30, 90), 0xd8fff0, 8);
      this.cameras.main.fadeOut(200, 255, 255, 255); // into white mist, not to black
      this.time.delayedCall(220, () => { h.setScale(sx, sy); then(); this.cameras.main.fadeIn(300, 255, 255, 255); });
    } });
  },

  stepOutOf(x, top, then) {
    const h = this.hero, sx = h.scaleX, sy = h.scaleY;
    h.body.reset(x, top - 4); h.body.moves = false;
    h.setFlipX(false).setAlpha(0).setScale(sx * 0.82, sy * 0.82).play("walk", true);
    this.cameras.main.centerOn(x + 60, this.viewMid());
    h.y -= PLAT.PORTAL_STEP;
    this.tweens.add({ targets: h, x: x + 60, y: top - 4, alpha: 1, scaleX: sx, scaleY: sy, duration: 560, ease: "Quad.easeOut", onComplete: () => {
      h.body.reset(h.x, top - 4); h.body.moves = true; h.play("idle");
      this.warping = false; this.lastGround = 0;
      then?.();
    } });
  },

  enterSpecial() {
    this.portalUsed = true; Sfx.warpDown();
    this.stepInto(this.portal.x, () => { progress.found(this.levelN); this.openPuzzle(); });
  },

  // won: Mochi comes back with a life and coins; not won: with nothing lost
  exitSpecial(won) {
    const p = this.portal;
    this.cameras.main.fadeOut(1, 255, 255, 255); this.cameras.main.fadeIn(300, 255, 255, 255);
    Sfx.warpUp();
    this.stepOutOf(p.x, this.portalTop, () => {
      if (won) {
        this.oneUp(this.hero.x, this.hero.y - 60);
        for (let i = 0; i < PUZZLE_COINS; i++) this.time.delayedCall(i * 70, () => { this.coinsTotal++; this.popCoin(p.x + Phaser.Math.Between(-70, 70), this.portalTop - 40); });
      }
      this.tweens.add({ targets: p, scale: 0, duration: 400, delay: won ? 1500 : 300, ease: "Back.easeIn" }); // used: it closes
    });
  },

  // the Special World's hidden game: a picture out of Mochi's father's story, cut up and mixed (PUZZLE). Two pieces tapped
  // (or picked with the arrows and Space) change places; put right in time, it is Mochi's to keep. The level waits meanwhile
  openPuzzle() {
    const Q = PUZZLE[this.levelN], [C, Rw] = Q.grid, n = C * Rw, order = [...Array(n).keys()];
    do Phaser.Utils.Array.Shuffle(order); while (order.some((k, i) => k === i)); // no piece starts at home
    this.physics.world.pause(); this.setHudVisible(false);
    this.puzzle = { Q, C, Rw, order, left: Q.time, cur: 0, pick: -1, busy: false, over: null };
    this.drawPuzzle();
    Sfx.flower();
  },

  // laid out for the window: also called again when its size changes (game.html fitCams)
  drawPuzzle() {
    const Z = this.puzzle, { C, Rw } = Z, VW = this.viewW(), res = this.textRes || 1;
    Z.box?.destroy();
    const c = Z.box = this.add.container(0, 0).setScrollFactor(0).setDepth(28);
    const bg = this.add.image(VW / 2, H / 2, "specialWorld"), ky = H / bg.height, k = Math.max(VW / bg.width, ky), [px, py, pw, ph] = PUZZLE_FRAME; // a very wide window: only wider
    c.add(bg.setScale(k, ky));
    const X = VW / 2 + (px - bg.width / 2) * k, Y = py * ky, W = pw * k, T = ph * ky; // the frame's inside
    const key = "clue" + this.levelN, im = this.textures.get(key).getSourceImage(), sc = Math.max(W / im.width, T / im.height), cw = W / C, ch = T / Rw;
    const ox = (im.width - W / sc) / 2, oy = (im.height - T / sc) / 2, sw = W / sc / C, sh = T / sc / Rw; // the picture fills it: what is over at the sides is cut
    Z.at = i => [X + (i % C + 0.5) * cw, Y + (Math.floor(i / C) + 0.5) * ch];
    Z.hit = (x, y) => x < X || y < Y || x >= X + W || y >= Y + T ? -1 : Math.floor((y - Y) / ch) * C + Math.floor((x - X) / cw);
    Z.tiles = Z.order.map((p, i) => {
      const name = `${C}x${Rw}-${p}-${Math.round(sw)}`, tex = this.textures.get(key);
      if (!tex.has(name)) tex.add(name, 0, Math.round(ox + p % C * sw), Math.round(oy + Math.floor(p / C) * sh), Math.floor(sw), Math.floor(sh));
      const t = this.add.image(...Z.at(i), key, name); t.p = p;
      c.add(t); return t;
    });
    const text = (x, y, str, size, color) => this.add.text(x, y, str, { fontFamily: FONT, fontSize: size + "px", fontStyle: "bold", color, stroke: "#06242a", strokeThickness: 5, align: "center", wordWrap: { width: VW - 60 } }).setOrigin(0.5).setResolution(res);
    // a piece at home is bright and joins its neighbours, the others are dimmer and apart: two dark bits of sky look alike
    (Z.seat = () => Z.tiles.forEach((t, i) => { const at = t.p === i; t.setDisplaySize(cw + (at ? 0.8 : -3), ch + (at ? 0.8 : -3)); at ? t.clearTint() : t.setTint(0xb8c2d0); }))();
    Z.ring = this.add.rectangle(0, 0, cw - 1, ch - 1).setStrokeStyle(4, 0xffe066);
    Z.mark = this.add.rectangle(0, 0, cw - 1, ch - 1).setStrokeStyle(3, 0xffffff, 0.75).setVisible(!this.touch);
    Z.bar = this.add.graphics(); Z.barAt = [VW / 2 - 90, H - 13];
    Z.words = text(VW / 2, H - 34, "Susun gambar! Tekan dua keping untuk tukar tempat.", 17, "#fff3c4");
    Z.close = { x: VW - this.sideW() - 34, y: 32 };
    c.add([Z.ring, Z.mark, Z.bar, Z.words, this.add.image(Z.close.x, Z.close.y, "mapClose").setScale(this.roundR() / 60)]);
    if (Z.over) this.endPuzzle(Z.over === "won");
    this.paintPuzzle();
  },

  paintPuzzle() {
    const Z = this.puzzle, [x, y] = Z.barAt, on = !Z.over;
    Z.ring.setVisible(on && Z.pick >= 0); if (Z.pick >= 0) Z.ring.setPosition(...Z.at(Z.pick));
    Z.mark.setPosition(...Z.at(Z.cur)).setVisible(on && !this.touch);
    Z.bar.clear();
    if (on) Z.bar.fillStyle(0x06242a, 0.8).fillRoundedRect(x - 3, y - 3, 186, 14, 7).fillStyle(Z.left < 10 ? 0xff6a4a : 0x3fe0cf, 1).fillRoundedRect(x, y, Math.max(8, 180 * Z.left / Z.Q.time), 8, 4);
  },

  updatePuzzle(dt) {
    const Z = this.puzzle, k = this.keys, JD = Phaser.Input.Keyboard.JustDown, go = [k.SPACE, k.ENTER, k.X].filter(q => JD(q)).length > 0;
    if (Z.over) { Z.since += dt; if (go || Z.since > 9) this.leavePuzzle(); return; }
    Z.left -= dt;
    if (Z.left <= 0) return this.endPuzzle(false);
    const dx = (JD(k.RIGHT) || JD(k.D) ? 1 : 0) - (JD(k.LEFT) || JD(k.A) ? 1 : 0), dy = (JD(k.DOWN) || JD(k.S) ? 1 : 0) - (JD(k.UP) || JD(k.W) ? 1 : 0), { C, Rw } = Z;
    if (dx || dy) { Z.cur = (Z.cur % C + dx + C) % C + ((Math.floor(Z.cur / C) + dy + Rw) % Rw) * C; Sfx.tone(520, 520, 0.03, "square", 0.04); }
    if (go) this.pickPiece(Z.cur);
    this.paintPuzzle();
  },

  // game.html onTap
  tapPuzzle(x, y) {
    const Z = this.puzzle, i = Z.hit(x, y);
    if (Z.over) return this.leavePuzzle();
    if (Math.hypot(x - Z.close.x, y - Z.close.y) < Math.max(28, this.tapR())) return this.quitPuzzle();
    if (i >= 0) { Z.cur = i; this.pickPiece(i); }
  },

  pickPiece(i) {
    const Z = this.puzzle;
    if (Z.busy) return;
    if (Z.pick < 0 || Z.pick === i) { Z.pick = Z.pick === i ? -1 : i; Sfx.tone(660, 660, 0.05, "square", 0.05); return this.paintPuzzle(); }
    const a = Z.pick, A = Z.tiles[a], B = Z.tiles[i];
    Z.pick = -1; Z.busy = true; Z.tiles[a] = B; Z.tiles[i] = A; Z.order[a] = B.p; Z.order[i] = A.p;
    const go = (t, q) => { const [x, y] = Z.at(q); Z.box.bringToTop(t); this.tweens.add({ targets: t, x, y, duration: 190, ease: "Quad.easeInOut" }); };
    go(B, a); go(A, i); Sfx.tone(420, 700, 0.1, "triangle", 0.1);
    this.time.delayedCall(210, () => {
      if (this.puzzle !== Z) return;
      Z.busy = false; Z.seat();
      const home = [a, i].filter(q => Z.order[q] === q);
      for (const q of home) { const f = this.add.rectangle(...Z.at(q), Z.ring.width, Z.ring.height, 0xffffff, 0.7); Z.box.add(f); this.tweens.add({ targets: f, fillAlpha: 0, duration: 320, onComplete: () => f.destroy() }); }
      if (home.length) Sfx.tone(784, 1175, 0.12, "sine", 0.12);
      if (Z.order.every((p, q) => p === q)) this.endPuzzle(true); else this.paintPuzzle();
    });
  },

  // the picture whole, with what Mochi remembers of it; or the time over
  endPuzzle(won) {
    const Z = this.puzzle, first = !Z.over;
    Z.over = won ? "won" : "lost"; Z.since ??= 0; Z.pick = -1;
    if (!won) for (const t of Z.tiles) t.setTint(0x55607a);
    Z.words.setText(won ? `"${Z.Q.tell}"\n+1 nyawa   +${PUZZLE_COINS} syiling` : "Masa tamat! Cuba lagi lain kali.").setFontSize(won ? 16 : 20).setY(H - 25);
    this.paintPuzzle();
    if (!first) return;
    won ? Sfx.win() : Sfx.tone(330, 160, 0.4, "triangle", 0.14);
  },

  // its close button, and Esc (game.html update)
  quitPuzzle() {
    const Z = this.puzzle;
    if (!Z.over) { Z.over = "left"; Z.since = 9; }
    this.leavePuzzle();
  },

  leavePuzzle() {
    const Z = this.puzzle;
    if (Z.since < 0.8) return; // a tap meant for a piece
    Z.box.destroy(); this.puzzle = null;
    this.physics.world.resume(); this.setHudVisible(true);
    this.exitSpecial(Z.over === "won");
  },

  // the room: the camera and the world's side walls close round it, the level's scenery layers hide
  setRoom(on) {
    this.inRoom = on;
    const c = this.cameras.main;
    c.setBackgroundColor(on ? 0x140d08 : 0x3494e1);
    if (on) this.fitRoom();
    else { c.setBounds(-this.padRoom(), -PLAT.CAM_UP, WORLD + this.padRoom(), PLAT.CAM_UP + PLAT.VIEW_TOP + PLAT.VIEW); this.physics.world.setBounds(40, 0, WORLD - 80, H); }
    if (this.boss) { // it would be pushed inside the room's walls: it waits, still
      if (on) { this.bossBody = this.boss.body.enable; this.boss.body.enable = false; } else this.boss.body.enable = this.bossBody ?? true;
    }
    this.scrollParallax();
  },

  updateBlocks(now) {
    if (!this.bumped.length) return;
    // Arcade stops the head at the first block in the group it touches, maybe one only grazed at the edge: every block
    // along the head counts, so the one over Mochi's middle is the one bumped
    const h = this.hero, top = h.body.top, near = this.blockGroup.getChildren().filter(c => c.active
      && Math.abs(c.body.bottom - top) < 8 && c.body.right > h.body.x && c.body.x < h.body.right);
    const b = [...this.bumped, ...near].reduce((a, c) => Math.abs(c.x - h.x) < Math.abs(a.x - h.x) ? c : a);
    this.bumped.length = 0;
    if (b.active && now - b.bumpAt > 200) this.bumpBlock(b, now);
  },

  bumpBlock(b, now) {
    const S = PLAT.BLOCK, d = b.D;
    b.bumpAt = now;
    if (b.hidden) { b.hidden = false; b.setVisible(true); this.surfaces.push(b.surf); this.sparkle(b.x, b.y, 0xffe066, 8); }
    // an enemy standing on it is knocked out
    for (const m of this.enemies) if (m.mode !== "dead" && m.C.kind !== "fly" && Math.abs(m.body.bottom - d.top) < 8 && m.body.right > d.x && m.body.x < d.x + S) {
      m.hp = 1; this.hitEnemy(m, Math.sign(m.x - b.x) || 1);
    }
    if (d.crate) return this.breakCrate(b);
    if (!b.left) return Sfx.knock();
    Sfx.bump();
    this.tweens.add({ targets: b, y: b.home - 10, duration: 70, yoyo: true, ease: "Quad.easeOut", onComplete: () => { b.y = b.home; } });
    b.left--;
    const item = d.item || "coin";
    if (item.startsWith("coin")) this.popCoin(b.x, d.top); else this.spawnItem(item, b);
    if (!b.left) b.setTexture("puBlockUsed");
  },

  // a coin jumps out of a block's top and is Mochi's
  popCoin(x, top) {
    this.gainCoin(x, top - 40);
    const c = this.add.sprite(x, top - 12, "kpCoinSpin").setScale(28 / 64 / ART).setDepth(3).play("coinSpin");
    this.tweens.add({ targets: c, y: top - 84, duration: 240, ease: "Quad.easeOut", yoyo: true, onComplete: () => { this.sparkle(c.x, c.y, 0xffe066, 5); c.destroy(); } });
  },

  breakCrate(b) {
    const d = b.D, S = PLAT.BLOCK, cx = b.x, cy = b.y;
    Sfx.crack(); this.addScore(PLAT.SCORE.crate, cx, cy - 30);
    this.surfaces.splice(this.surfaces.indexOf(b.surf), 1);
    b.destroy();
    for (let i = 0; i < 4; i++) { // four quarters fly apart and fall
      const q = this.add.image(cx, cy, "puCrate").setCrop((i % 2) * 72, (i >> 1) * 72, 72, 72).setDisplaySize(S, S).setDepth(3);
      const sx = i % 2 ? 1 : -1;
      this.tweens.add({ targets: q, x: cx + sx * Phaser.Math.Between(40, 80), angle: sx * Phaser.Math.Between(90, 240), duration: 700 });
      this.tweens.add({ targets: q, y: { value: cy + 260, ease: "Quad.easeIn" }, alpha: { value: 0, ease: "Quad.easeIn" }, duration: 700, onComplete: () => q.destroy() });
      this.tweens.add({ targets: q, y: cy - Phaser.Math.Between(40, 70) - (i >> 1 ? 0 : 20), duration: 180, ease: "Quad.easeOut" });
    }
    if (d.item === "coin") this.popCoin(cx, d.top);
  },

  // a power-up rises out of the block's top and waits there, bobbing
  spawnItem(kind, b) {
    const it = this.add.sprite(b.x, b.home, { ketupat: "puKetupat", fire: "puFire", wau: "puWau", "1up": "puOneUp" }[kind]).setScale(0.9 / ART).setDepth(1.5);
    const up = it.displayHeight / 2 - 2;
    if (kind === "fire") it.setTexture("fxItem").play({ key: "fxItem", repeat: -1 }); // its fire burns: the same necklace in the same place
    it.kind = kind; it.ready = false; it.taken = false;
    Sfx.sprout();
    this.tweens.add({ targets: it, y: b.D.top - up, duration: 500, ease: "Quad.easeOut", onComplete: () => {
      it.ready = true;
      this.tweens.add({ targets: it, y: "-=6", duration: 700, yoyo: true, repeat: -1, ease: "Sine.easeInOut" });
    } });
    this.items.push(it);
  },

  takeItem(it) {
    it.taken = true; this.tweens.killTweensOf(it);
    this.tweens.add({ targets: it, scale: it.scale * 1.6, alpha: 0, duration: 300, onComplete: () => it.destroy() });
    this.sparkle(it.x, it.y, it.kind === "ketupat" || it.kind === "1up" ? 0x7dff8a : it.kind === "fire" ? 0x5fe8dc : 0xffc04a, 12);
    if (it.kind === "1up") return this.oneUp(it.x, it.y - 30);
    Sfx.power(); this.addScore(PLAT.SCORE.power, it.x, it.y - 30);
    if (it.kind === "ketupat") { if (this.heroHP < HERO_HP) { this.heroHP++; this.drawHud(); } this.itemPlate("itemKetupat", "KETUPAT!  +1 PAW", 1500); }
    else { this.setPower(it.kind); it.kind === "fire" ? this.itemPlate("itemFire", "FIRE PAW!  3 FIREBALLS", 2200) : this.itemPlate("itemWau", "WAU KITE!  JUMP AGAIN IN THE AIR TO GLIDE", 2200); this.teach(it.kind); }
  },

  // level 1 shows how: a board like the level's own title sign (build_teach.py), where the plates pop up. In its window Mochi does the move over and over
  // while its button is pressed, there and on the screen. It goes once the player has done it (learn), or after a while;
  // a power's lesson goes before the double jump's, which then comes back. wait: s before it shows
  teach(name, wait = 0) {
    if (this.levelN !== 1 || this.learnt.has(name) || !this.textures.exists("level1Teach")) return;
    this.lessons = [name, ...this.lessons.filter(n => n !== name)];
    this.dropLesson();
    const L = LESSONS[name], P = this.textures.get("level1Teach").getSourceImage(), W = 380, s = W / P.width, res = this.textRes || 1;
    const px = ([x, y]) => [x * s - W / 2, y * s], [wx, wy, ww, wh] = TEACH.window;
    const c = this.lesson = this.add.container(0, 0).setScrollFactor(0).setDepth(11).setVisible(false);
    const text = (at, str, size, color, line) => this.add.text(...px(at), str, { fontFamily: FONT, fontSize: size + "px", fontStyle: "bold", color, stroke: line, strokeThickness: line ? 4 : 0, lineSpacing: -5, align: "center" }).setOrigin(0.5).setResolution(res);
    // the little picture, behind the board's window: 116 x 90, from its top's middle; Mochi's ground at GND
    const GND = 80, img = (key, w, x, y) => { const o = this.add.image(x, y, key); return o.setScale(w / o.width); };
    const part = (key, x, y, w, h) => this.add.image(-62 - x * 0.125, -3 - y * 0.125, key).setOrigin(0).setScale(0.125).setCrop(x, y, w, h); // the level's own scenery
    const land = this.add.image(0, GND - 6, "kpPlatform").setOrigin(0.5, 0).setScale(124 / 568).setCrop(0, 0, 568, 84);
    c.hero = this.add.image(0, GND, "hero", "idle_0").setOrigin(this.hero.originX, this.hero.originY).setScale(0.17);
    c.prize = name === "fire" ? img("puCrate", 20, 44, GND - 10) : img("kpCoin", 14, name === "jump" ? 0 : 40, name === "jump" ? 9 : GND - 34);
    c.extra = name === "fire" ? img("puFireball", 20, 0, GND - 14) : name === "wau" ? img("puWau", 21, 0, 0) : this.add.container();
    const scene = this.add.container(...px([wx + ww / 2, wy]), [part("kpSky", 520, 560, 992, 760), part("kpMountains", 520, 560, 992, 760).setAlpha(0.4), land, c.prize, c.hero, c.extra]).setScale(ww * s / 116, wh * s / 90);
    c.words = text(TEACH.words, L.say[this.touch ? 0 : 1], 17, "#fff3c4", "#3b1c0a");
    c.button = this.add.container(...px(TEACH.socket));
    if (this.touch) c.button.add(this.add.image(0, 0, "pad", PAD_FRAME[L.button]).setDisplaySize(TEACH.r * 2 * s, TEACH.r * 2 * s));
    else c.button.add(text([P.width / 2, 0], L.key, L.key.length > 1 ? 15 : 24, "#fff3c4"));
    const title = text(TEACH.tab, L.title, 16, "#fff3c4", "#06343a");
    title.setScale(Math.min(1, 100 / title.width)); // between the tab's screws
    c.ring = this.add.circle(c.button.x, c.button.y, 30).setStrokeStyle(4, 0xffe066);
    c.add([scene, this.add.image(-W / 2, 0, "level1Teach").setOrigin(0).setScale(s), c.words, title, c.ring, c.button]);
    Object.assign(c, { name, L, GND, t: -wait });
  },

  dropLesson() { this.lesson?.hint?.destroy(); this.lesson?.destroy(); this.lesson = null; },

  // done: the card says so and goes; the one it put off comes back
  learn(name) {
    if (this.levelN !== 1 || this.learnt.has(name)) return;
    this.learnt.add(name); this.lessons = this.lessons.filter(n => n !== name);
    if (this.lesson?.name !== name) return;
    if (this.lesson.t < 0) return this.dropLesson(); // known before it was shown
    this.lesson.over = this.lesson.t + 0.7; this.lesson.words.setText("Bagus!");
    Sfx.tone(880, 1320, 0.12, "sine", 0.12);
  },

  updateLesson(dt) {
    const c = this.lesson;
    if (!c) return;
    const { L, name } = c, wide = this.viewW();
    if (this.mistPlate?.active || this.banner.text || this.inArena) return void c.hint?.setVisible(false); // a plate or a message has the place, or the boss
    c.t += dt;
    if (name !== "jump" && this.power !== name && !c.over) { this.lessons = this.lessons.filter(n => n !== name); c.over = c.t; } // the power is gone: no use now
    if (c.t > 14 && !c.over) { this.lessons = this.lessons.filter(n => n !== name); c.over = c.t; }
    if (c.over && c.t > c.over + 0.25) { this.dropLesson(); if (this.lessons[0]) this.teach(this.lessons[0], 0.6); return; }
    if (c.t < 0) return void c.hint?.setVisible(false);
    // in with a small pop, out with a fade; under the clock, on a narrow view under Mochi's panel too
    const k = Math.min(1, wide / 760) * (1 - 0.12 * Math.max(0, 1 - c.t / 0.2));
    c.setVisible(true).setPosition(wide / 2, wide < 700 ? 96 : 68).setScale(k).setAlpha(Math.min(1, c.t / 0.15, c.over ? Math.max(0, 1 - (c.t - c.over) / 0.25) : 1));
    const t = c.t % L.T, press = L.taps.find(([a, b]) => t >= a && t < b), since = Math.min(...L.taps.map(([a]) => t < a ? 9 : t - a)) / 0.45;
    c.button.setScale(press ? 0.86 : 1);
    const ring = (o, r) => o.setVisible(since < 1).setRadius(r * (1 + 0.35 * since)).setAlpha(1 - since);
    ring(c.ring, 27);
    if (this.pad) { // and round the real button (made here: the first lesson is set before the buttons are)
      if (!c.hint) this.padBox.add(c.hint = this.add.circle(0, 0, 40).setStrokeStyle(5, 0xffe066));
      const b = this.pad.find(b => b.icon === L.button);
      ring(c.hint.setPosition(b.x, b.y), b.r);
    }
    // Mochi in the little picture: up: px over the ground, v: its speed upwards
    let up = 0, v = 0, x = 0, frame = "idle_0";
    if (name === "fire") {
      const n = Math.floor((t - 0.35) / 0.06), fx = -14 + (t - 0.6) * 130;
      x = -32; if (n >= 0 && n < 12) frame = "attack_" + n;
      c.extra.setVisible(t > 0.6 && fx < 36).setX(fx);
      const hit = (t - 0.6) * 130 - 50; // the crate goes when the fire reaches it
      c.prize.setVisible(hit < 14).setAlpha(hit < 0 ? 1 : 1 - hit / 14).setScale(20 / c.prize.width * (hit < 0 ? 1 : 1 + hit / 28));
    } else {
      const G = 240, [t1, t2] = L.taps.map(p => p[0]), leg = (s, v0) => [v0 * s - G / 2 * s * s, v0 - G * s];
      if (t >= t2) { const [y0] = leg(t2 - t1, L.up[0]); [up, v] = leg(t - t2, L.up[1]); up += y0; }
      else if (t >= t1) [up, v] = leg(t - t1, L.up[0]);
      const top = t2 + L.up[1] / G, glide = name === "wau" && t > top;
      if (glide) { up = leg(t2 - t1, L.up[0])[0] + leg(top - t2, L.up[1])[0] - 17 * (t - top); v = -20; }
      up = Math.max(0, up);
      if (name === "wau") { x = -34 + 68 * Phaser.Math.Clamp((t - t1) / 1.9, 0, 1); c.extra.setVisible(glide && up > 0).setPosition(x - 5, c.GND - up - 52).setRotation(Math.sin(t * 6) * 0.12); }
      if (up > 0) frame = "jump_" + (v > 0 ? Math.max(1, 8 - Math.ceil(v / 14)) : Math.min(16, 8 + Math.floor(-v / 14)));
      const got = name === "jump" ? t2 + 0.3 : 2.05; // the coin only the second jump reaches; the one the kite brings her to
      c.prize.setVisible(t < got);
    }
    c.hero.setTexture("hero", frame).setPosition(x, c.GND - up);
  },

  // a drawn plate under the HUD (game.html popPlate, build_goal_plates.py), or the words in the banner if it is missing
  itemPlate(key, text, ms) {
    if (this.textures.exists(key)) this.popPlate([this.add.image(0, 0, key)], 300, ms); else if (text) this.say(text, ms);
  },

  // a power, whole (null: none)
  setPower(p) {
    if (!this.powerIcon) return;
    this.power = p; this.poweredAt = this.time.now; this.powerLeft = p ? PLAT.USES[p] : 0; this.fireAt = -Infinity; // a press from before it throws nothing
    this.powerIcon.setVisible(!!p); this.powerText.setVisible(!!p);
    if (this.pad) this.drawPad(); // the fire's button comes and goes with it
    if (!p) return;
    this.powerIcon.setTexture(p === "fire" ? "puFire" : "puWau").setScale(1).setOrigin(0.5, p === "fire" ? 0.69 : 0.5); // the necklace: by its medal's middle, level with the count
    const s = 46 / this.powerIcon.height;
    this.tweens.killTweensOf(this.powerIcon);
    this.tweens.add({ targets: this.powerIcon, scale: { from: s * 1.8, to: s }, duration: 300, ease: "Back.easeOut" });
    this.paintPower();
  },

  paintPower() {
    const t = this.powerText.setText(`x${this.powerLeft}`).setColor(this.powerLeft > 1 ? "#ffffff" : "#ffb03a").setScale(1);
    this.hudLive = this.time.now + 350;
    this.tweens.killTweensOf(t);
    this.tweens.add({ targets: t, scale: 1.4, duration: 90, yoyo: true });
  },

  // one throw or flight spent
  usePower() {
    this.powerLeft--; this.paintPower();
  },

  endPower() { Sfx.powerDown(); this.setPower(null); },

  // a punch that lets a ball of fire go (platStrike)
  throwFire() { this.oneShot("attack", "attack"); this.throwing = this.throwBig ? "big" : "small"; },

  // the fire paw's shot: from the claw, straight ahead, low enough for the smallest enemy (38 px); walls and
  // enemies put it out. The big one goes through crates and PLAT.PIERCE enemies, with two hits for each
  shootFire(big) {
    if (this.power !== "fire") return;
    this.usePower();
    const h = this.hero, dir = h.flipX ? -1 : 1, s = (big ? FIRE.BIG : FIRE.SMALL) / FIRE.ball;
    const f = this.fireGroup.create(h.x + dir * (big ? 62 : 46), h.y - (big ? 44 : 38), "fxFire").setScale(s).setFlipX(dir < 0).setDepth(h.depth - 0.01).play({ key: "fxFire", repeat: -1 });
    const r = FIRE.ball * 0.32;
    f.body.setCircle(r, f.width / 2 - r, f.height / 2 - r).setVelocity(dir * PLAT.FIRE_V, 0);
    f.dir = dir; f.until = this.time.now + PLAT.FIRE_LIFE; f.dead = false; f.big = big; f.hit = new Set();
    Sfx.fire(); if (big) { Sfx.tone(260, 90, 0.35, "sawtooth", 0.14); this.cameras.main.shake(120, 0.004); }
    this.learn("fire");
  },

  updateFire(now) {
    if (this.power === "fire" && now > this.emberAt) { // embers off her hands
      this.emberAt = now + 90;
      const s = Phaser.Utils.Array.GetRandom(this.handFires.filter(s => s.visible));
      if (s) this.ember(s.x + Phaser.Math.Between(-7, 7), s.y - 14, Phaser.Math.FloatBetween(1.2, 2.6), 0, -30);
    }
    for (const f of this.fireGroup.getChildren().slice()) {
      const b = f.body, hits = f.big ? 2 : 1, r = f.big ? 24 : 12;
      if (f.dead || b.blocked.left || b.blocked.right || now > f.until) { this.fizzle(f); continue; }
      b.setVelocity(f.dir * PLAT.FIRE_V, 0);
      f.setRotation(0.13 * Math.sin(now / 45)); // its tail whips about, and sheds fire
      if (now > (f.shed ?? 0)) {
        f.shed = now + 40;
        this.ember(f.x - f.dir * r * 2.2, f.y + Phaser.Math.Between(-r, r) * 0.7, r * Phaser.Math.FloatBetween(0.14, 0.27), -f.dir * 26, Phaser.Math.Between(-26, 8));
      }
      const box = { x: f.x - r, y: f.y - r, width: 2 * r, height: 2 * r };
      const m = this.enemies.find(m => m.mode !== "dead" && !f.hit.has(m) && this.overlaps(box, m.body));
      if (m) {
        if (m.C.shell) m.hp = 1;
        f.hit.add(m); this.hitEnemy(m, f.dir, false, hits);
        if (!f.big || f.hit.size >= PLAT.PIERCE) { this.fizzle(f); continue; }
        this.burst(f);
      }
      if (this.boss && this.bossMode !== "dead" && this.overlaps(box, this.boss.body)) { this.strikeBoss(false, hits); this.fizzle(f); }
    }
  },

  // the necklace's power on Mochi: her tuft, eyes and gloves alight, each picture of hers with its own (build_power.py), and fire round
  // both hands, blazing up as she takes it and swept back as she goes. Right before each frame is drawn: she has moved by then
  paintPowered() {
    const h = this.hero, t = this.textures.get("heroPower"), f = h.frame.name, on = this.power === "fire" && h.visible, now = this.time.now;
    const dir = h.flipX ? -1 : 1, up = Math.max(0, 1 - (now - this.poweredAt) / 600), turn = Phaser.Math.Clamp(-h.body.velocity.x / 700, -0.4, 0.4);
    [[this.gloves, "g_", 1], [this.headLight, "h_", 0.88 + 0.12 * Math.sin(now / 160)]].forEach(([s, part, alpha]) => {
      if (s.setVisible(on && t.has(part + f)).visible) s.setFrame(part + f).setOrigin(h.originX, h.originY).setPosition(h.x, h.y).setFlipX(h.flipX)
        .setScale(h.displayWidth / s.width, h.displayHeight / s.height).setRotation(h.rotation).setAlpha(alpha * h.alpha);
    });
    const hands = on && t.customData.meta.hands[f] || [];
    this.handFires.forEach((s, i) => {
      if (!s.setVisible(!!hands[i]).visible) return;
      const [x, y] = hands[i];
      s.setPosition(h.x + (x - h.width * h.originX) * h.scaleX * dir, h.y + (y - h.height * h.originY) * h.scaleY).setScale(0.42 * (1 + 0.5 * up), 0.32 * (1 + 0.5 * up)).setRotation(turn).setAlpha(h.alpha)
        .setDepth(h.depth + (x > 385 ? -0.001 : 0.001)); // a hand held out in front: its fire is behind her face
    });
  },

  // a spark of teal fire, r px, going out as it drifts dx, dy
  ember(x, y, r, dx, dy) {
    const e = this.add.circle(x, y, r, Phaser.Utils.Array.GetRandom([0xc8fff6, 0x2fe0d0, 0x12a8a8])).setDepth(this.hero.depth - 0.02);
    this.tweens.add({ targets: e, x: x + dx, y: y + dy, alpha: 0, scale: 0.3, duration: 450, onComplete: () => e.destroy() });
  },

  // the fire's button down: a ball of fire grows at the paw. Let go it is thrown, big once it was whole: one press, one throw
  chargeFire(now) {
    const k = this.keys, h = this.hero, held = k.C.isDown || k.K.isDown, frame = this.game.loop.frame, idle = frame - this.chargeSeen > 6; // back from a talk or a pause: afresh (by frames: one slow frame is no pause)
    this.chargeSeen = frame;
    if (this.power !== "fire" || this.busy === "hurt" || idle) this.chargeAt = 0;
    else if (this.attackPressed("fireAt")) this.chargeAt = now; // a tap shorter than a frame counts too
    const t = now - this.chargeAt, full = !!this.chargeAt && t > PLAT.CHARGE;
    if (full && !this.chargeFull) Sfx.tone(520, 1040, 0.16, "sine", 0.14);
    this.chargeFull = full;
    if (!this.chargeAt) return;
    if (!held) { this.chargeAt = 0; this.throwAt = now; this.throwBig = full; return; }
    const dir = h.flipX ? -1 : 1, size = Phaser.Math.Linear(6, FIRE.BIG * 0.75, full ? 1 : t / PLAT.CHARGE * 0.75) * (full ? 1 + 0.08 * Math.sin(now / 45) : 1);
    this.chargeBall.setVisible(true).setScale(size / FIRE.ball).setFlipX(dir < 0);
    this.chargeBall.off = [dir * 44, -48];
  },

  // fire bursting where it hits (build_fx.py)
  burst(f) { this.fx("fxBurst", f.x, f.y, f.big ? 190 : 95); Sfx.fizzle(); if (f.big) Sfx.noise(0.25, 0.35, 500, "lowpass"); },

  fizzle(f) { this.burst(f); f.destroy(); },

  // the wind under the kite: up once more, by no more than the view has room for
  rideGust() {
    const h = this.hero, rise = Math.max(PLAT.AIR_LOW, Math.min(PLAT.GUST, h.y - this.viewTop() - PLAT.KITE_H));
    this.gusts = 0; this.jumpBuffer = 0; this.jumping = "air"; this.jumpCut = false; this.glideArmed = true;
    h.body.setVelocityY(-Math.sqrt(2 * PLAT.G_HOLD * rise));
    this.fx("fxGust", h.x, h.y + 6, 88).setDepth(h.depth - 0.01).setAlpha(0.9);
    Sfx.wind(); Sfx.tone(520, 1180, 0.22, "sine", 0.1);
  },

  oneUp(x, y) {
    this.lives++; Sfx.life(); this.paintLives(true); this.itemPlate("itemOneUp", null, 1200);
    this.floatText(x, y, "1UP", "#7dff8a");
  },

  // a text costs a few frames' time to make: each is kept and used again, and the usual ones are made with the level (createPlat)
  floatText(x, y, str, color) {
    const idle = this.floats[str] ??= [], t = idle.pop() ?? this.newFloat(str, color);
    t.setPosition(x, y).setVisible(true);
    this.tweens.add({ targets: t, y: y - 46, alpha: { from: 1, to: 0 }, duration: 900, ease: "Cubic.easeOut", onComplete: () => { t.setVisible(false); idle.push(t); } });
  },

  newFloat(str, color) {
    return this.add.text(0, 0, str, { font: "bold 19px " + FONT, color, stroke: "#06121a", strokeThickness: 4 }).setOrigin(0.5).setDepth(21).setVisible(false);
  },

  paintCounters(coinPop, flowerPop) {
    this.coinText.setText(String(this.coinCount).padStart(3, "0"));
    this.flowerText.setText(`${this.flowerCount}/${this.flowers.length}`);
    const pop = o => { this.hudLive = this.time.now + 250; this.tweens.killTweensOf(o); o.setScale(1); this.tweens.add({ targets: o, scale: 1.25, duration: 80, yoyo: true }); };
    if (coinPop) pop(this.coinText);
    if (flowerPop) pop(this.flowerText);
  },

  drawTimer(force) {
    const s = Math.ceil(this.timeLeft);
    if (!force && s === this.timerShown) return;
    this.timerShown = s;
    this.timerText.setText(this.fmtTime(s)).setColor(s <= 30 ? "#ff6a5a" : "#ffffff");
    if (s <= 30 && s > 0 && !force) { this.hudLive = this.time.now + 250; Sfx.tone(880, 880, 0.04, "square", 0.04); this.tweens.add({ targets: this.timerText, scale: 1.2, duration: 90, yoyo: true }); }
  },

  // ?check in the URL: every surface reachable from the start with the jump above, every pickup reachable from a
  // surface. Logs problems to the console and returns them.
  checkLevel() {
    // both jumps, counted as one straight up to JUMP_TOP (in truth they stay up longer, so they also reach further),
    // from a high place less: the second one stays in the view (AIR_LOW)
    const LV = this.LV, g = PLAT.G_HOLD, APEX = PLAT.JUMP_TOP, V = Math.sqrt(2 * g * APEX);
    const apexFrom = top => Math.min(APEX, Math.max(top - PLAT.VIEW_TOP - PLAT.CAM_FEET, PLAT.JUMP_V ** 2 / (2 * g) + PLAT.AIR_LOW));
    // v: the take-off speed (a bouncy leaf's is its fling)
    const reach = (up, v = V) => { const apex = v * v / (2 * g); return up > apex - 12 ? -1 : RUN * (v / g + Math.sqrt(2 * (apex - up) / PLAT.G_FALL)) + 40; }; // +40: the body hangs over edges
    const S = [...LV.ground.map(([x0, x1]) => ({ x0, x1, top: GROUND, name: `ground ${x0}` })),
      ...LV.hills.map(([x0, x1, top]) => ({ x0, x1, top, name: `hill ${x0}` }))];
    for (const p of LV.platforms) {
      const m = p.move || { dx: 0, dy: 0 };
      S.push({ x0: p.x0, x1: p.x1, top: p.top, name: `platform ${p.x0}` });
      if (p.move) S.push({ x0: p.x0 + m.dx, x1: p.x1 + m.dx, top: p.top + m.dy, name: `platform ${p.x0} far end`, same: S.length - 1 });
    }
    for (const l of this.leaves) S.push({ x0: l.x - 50, x1: l.x + 50, top: l.top, v: PLAT.LEAF_V, name: `leaf ${l.x}` });
    const reached = new Set([0]), queue = [0];
    while (queue.length) {
      const t = S[queue.shift()];
      S.forEach((s, i) => {
        if (reached.has(i)) return;
        const gap = Math.max(0, s.x0 - t.x1, t.x0 - s.x1), r = reach(t.top - s.top, t.v ?? Math.sqrt(2 * g * apexFrom(t.top)));
        if (s.same === S.indexOf(t) || t.same === i || (r >= 0 && gap <= r)) { reached.add(i); queue.push(i); }
      });
    }
    const problems = S.filter((s, i) => !reached.has(i)).map(s => `unreachable: ${s.name}`);
    const pick = (x, y, what) => {
      if (!S.some((s, i) => reached.has(i) && x >= s.x0 - 100 && x <= s.x1 + 100 && s.top >= y - 10 && s.top - y <= (s.v ? s.v * s.v / (2 * g) : apexFrom(s.top)) + 85)) problems.push(`out of reach: ${what} at ${Math.round(x)},${Math.round(y)}`);
    };
    this.coins.forEach(c => c.x < WORLD && pick(c.x, c.y, "coin")); // past WORLD: the secret room's, laid out by hand
    LV.flowers.forEach(([x, y]) => pick(x, y, "hibiscus"));
    console.log(problems.length ? problems.join("\n") : `level check: all ${S.length} surfaces, ${this.coins.length} coins and ${LV.flowers.length} hibiscus reachable (apex ${APEX.toFixed(0)} px, flat jump ${reach(0).toFixed(0)} px)`);
    window.levelProblems = problems;
    return problems;
  },
};
