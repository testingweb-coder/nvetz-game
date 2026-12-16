// Platform levels (LEVELS[n].type === "platform", data in level<n>.js): terrain with pits, solid hills, one-way and
// moving platforms, coins, hibiscus, checkpoints, the finish gate, a countdown, parallax and look-ahead camera.
// game.html copies these methods onto its Game scene (Object.assign) and branches to them in buildScene/update.
const PLAT = {
  JUMP_V: 650,     // apex ~141 px: one floating platform up, never two
  FALL_G: 0.25,    // extra gravity share while falling: a quicker drop, less floaty
  ACC: 1500, DEC: 2100, AIR: 0.65, // px/s² speeding up, braking; share of both in the air
  RUN_RAMP: 350,   // ms holding one direction before walk becomes run
  COYOTE: 100, BUFFER: 130, // ms: a jump still works this long after leaving a ledge / this long before landing
  JUMP_CUT: 0.45,  // jump released while rising: rise speed kept, so a tap gives a short hop
  MAX_FALL: 900,
  REACH: 97,       // punch box: from 10 px behind Mochi's centre to just past the fist (77 px); 120 hit from afar
  LOOK: 0.2,       // camera leads by this share of the view: Mochi rides ~30% from the trailing edge
  CAM_FEET: 175,   // the camera rises with Mochi once the feet are higher than this on screen (the head stays in view)
  CAM_UP: 200,     // how far above the level's top the camera may rise (a jump off the highest platform)
  INVULN: 1500,    // ms safe after a respawn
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
  turtle: { kind: "walk", atlas: ["turtle"], scale: 0.62, body: [150, 100], hp: 3, speed: 55 },
  seagull: { kind: "fly", atlas: ["seagull"], scale: 0.65, body: [110, 80], hp: 1, speed: 0 },
};
// terrain art (character/build_kampung.py): the grass surface's row in kp-ground / kp-ledge-*, their size, the ledge's
// lip past the block edge, the tile's width; kp-platform's grass surface row and grass width. The surface rows sit ~10
// px under the grass's top outline: feet on the outline itself looked as if they floated on the grass's back edge
// KP is in world px; the kp-* pictures are ART times that (sharp at the 2.5x+ zoom of a full-height window)
const ART = 3;
const KP = { TOP: 22, H: 128, LEDGE: 122, LIP: 12, TILE: 540, PLAT_TOP: 28, PLAT_W: 180, PLAT_X: 4 };
// a level's terrain and scenery art (LEVELS[n].art): key prefix, grass surface row of its ground (KP.TOP for kp).
// The sky, coin, mist, flags and sign are kp's in every level; ko-platform is drawn on kp-platform's frame.
const PLAT_ART = { kp: { TOP: 22 }, ko: { TOP: 31 }, kb: { TOP: 41 } }; // ko-ground's grass sits 26 art px lower than kp-ground's, kb-ground's sand 57

const PlatformMixin = {
  drawPlatWorld() {
    const LV = this.LV = this.L.data, A = this.art = this.L.art || "kp";
    WORLD = LV.width;
    // parallax: each layer repeats sideways and moves at its share of the camera's scroll; the plants pass in front
    // of the terrain faster than it, along the bottom (half size: their leaves stay below the grass line).
    // Each is a row of plain copies of its picture kept under the camera (scrollParallax), not a TileSprite: that
    // copies its picture into a power-of-two canvas (4096 wide for these, the limit on many phones), and its
    // up-and-down repeat drew the picture's bottom row as a line along its top.
    // fy: share of the camera's rise the layer follows (the sky stays put on screen, the rest drop away by depth)
    this.parallax = [["kpSky", 0.04, 0, -12, 1], [A + "Mountains", 0.18, 0.18, -11, 1], [A + "Fields", 0.42, 0.42, -10, 1], [A + "Front", 1.2, 1.2, 6, 0.5]].map(([key, f, fy, d, s]) => {
      const t = this.textures.get(key).getSourceImage(), sc = H * s / t.height;
      return { key, f, fy, d, sc, y0: H - H * s, tw: t.width * sc, imgs: [] };
    });
  },

  // every frame, once the camera has its scroll (followupdate): the layers sit under it, their pictures scroll at f
  scrollParallax() {
    // the view's top left in the world: scroll is offset from it by the zoom (worldView is a frame behind here)
    const c = this.cameras.main, k = 1 - 1 / c.zoom;
    const x = c.scrollX + c.width * c.originX * k, y = c.scrollY + c.height * c.originY * k, w = c.width / c.zoom;
    for (const L of this.parallax) {
      while (L.imgs.length < Math.ceil(w / L.tw) + 1) L.imgs.push(this.add.image(0, 0, L.key).setOrigin(0).setScale(L.sc).setDepth(L.d));
      const x0 = x - ((x * L.f) % L.tw + L.tw) % L.tw; // the picture moves at f of the camera's scroll
      L.imgs.forEach((im, i) => im.setPosition(x0 + i * L.tw, L.y0 + y * (1 - L.fy)));
    }
  },

  // a block's grass top at top, x0..x1: rounded ends with whole ground tiles between, all stretched sideways to fit
  // (the ends run on into the tile, so no seam shows). Plain dark soil behind fills what the art leaves below.
  drawBlock(x0, x1, top) {
    const A = this.art, tex = k => this.textures.get(A + k).getSourceImage().width / ART;
    const ledge = tex("LedgeL"), TILE = tex("Ground"); // KP.LEDGE and KP.TILE, as exported
    const w = x1 - x0 + 2 * KP.LIP, ends = 2 * ledge;
    let n = Math.max(0, Math.round((w - ends) / TILE));
    if (n > 0 && w / (ends + n * TILE) < 0.75) n--; // squashing more than this crowds the rocks
    const sx = w / (ends + n * TILE), y = top - PLAT_ART[A].TOP;
    let x = x0 - KP.LIP;
    this.add.graphics().setDepth(-1).fillStyle(0x6e3a17, 1).fillRect(x0, top + 80, x1 - x0, H - top);
    this.add.image(x, y, A + "LedgeL").setOrigin(0).setScale(sx / ART, 1 / ART); x += ledge * sx;
    for (let i = 0; i < n; i++, x += TILE * sx) this.add.image(x, y, A + "Ground").setOrigin(0).setScale(sx / ART, 1 / ART);
    this.add.image(x, y, A + "LedgeR").setOrigin(0).setScale(sx / ART, 1 / ART);
  },

  createPlat() {
    const LV = this.LV, h = this.hero;
    this.physics.world.setBoundsCollision(true, true, false, false); // open top, open bottom: pits fall out of the world
    this.solids = []; this.oneWays = []; this.movers = []; this.surfaces = [];
    const solid = (x0, x1, top) => {
      const z = this.add.zone((x0 + x1) / 2, (top + H + 200) / 2, x1 - x0, H + 200 - top);
      this.physics.add.existing(z, true);
      this.solids.push(z); this.surfaces.push({ x0, x1, top });
      this.drawBlock(x0, x1, top);
    };
    for (const [x0, x1] of LV.ground) solid(x0, x1, GROUND);
    for (const [x0, x1, top] of LV.hills) solid(x0, x1, top);
    for (const p of LV.platforms) {
      // the picture's grass reaches 8 px past each end; body offsets are in texture px (ART per KP px), scaled with it.
      // 40 deep (one-way, so only its top counts): a fast fall on a slow frame can't step over it
      const w = p.x1 - p.x0, sc = (w + 16) / KP.PLAT_W;
      const img = this.physics.add.image(p.x0 - 8 - KP.PLAT_X * sc, p.top - KP.PLAT_TOP * sc, this.art + "Platform").setOrigin(0).setScale(sc / ART).setDepth(1);
      img.body.setAllowGravity(false).setImmovable(true).setSize(w / sc * ART, 40 / sc * ART).setOffset((KP.PLAT_X + 8 / sc) * ART, KP.PLAT_TOP * ART);
      img.body.friction.x = 0; // riders are carried by stepMovers, not by the physics too
      this.oneWays.push(img);
      if (p.move) this.movers.push({ img, p });
      else { img.body.moves = false; this.surfaces.push({ x0: p.x0, x1: p.x1, top: p.top }); }
    }
    // one-way: only from above, not rising (or, on a rising platform, not rising faster than it: it lends its speed
    // to its rider),
    // feet at or over the top last step
    const fromAbove = (o, p) => this.time.now >= this.dropUntil && o.body.velocity.y >= Math.min(0, p.body.velocity.y) - 1 && o.body.prev.y + o.body.height <= p.body.y + 8 + Math.abs(p.body.deltaY());
    this.physics.add.collider(h, this.solids);
    this.physics.add.collider(h, this.oneWays, null, fromAbove);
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
    this.gate = this.add.image(LV.gate, topAt(LV.gate) + 6, this.art + "Gate").setOrigin(0.5, 1).setScale(0.85 / ART).setDepth(1);
    if (this.BC) this.gate.setTint(0x8a8a8a); // shut (greyed) until the boss is down: openGate

    // coins and hibiscus
    const pts = [];
    for (const c of LV.coins) {
      if (c.line) { const [x0, x1, y, n] = c.line; for (let i = 0; i < n; i++) pts.push([x0 + (x1 - x0) * i / Math.max(1, n - 1), y]); }
      else { const [x0, x1, base, peak, n] = c.arc; for (let i = 0; i < n; i++) { const t = i / (n - 1); pts.push([x0 + (x1 - x0) * t, base - (base - peak) * 4 * t * (1 - t)]); } }
    }
    if (!this.anims.exists("coinSpin")) this.anims.create({ key: "coinSpin", frames: this.anims.generateFrameNumbers("kpCoinSpin"), frameRate: 8, repeat: -1 });
    this.coins = pts.map(([x, y], i) => this.add.sprite(x, y, "kpCoinSpin").setScale(28 / 64 / ART).setDepth(2).play({ key: "coinSpin", startFrame: i % 4 }));
    this.coinsTotal = this.coins.length;
    const fk = "kpMist", fs = 72 / this.textures.get(fk).getSourceImage().height; // 72 px tall with its glow: the bottle ~48 px
    this.flowers = LV.flowers.map(([x, y]) => this.add.image(x, y, fk).setScale(fs).setDepth(2));
    // one tween per bottle: picking one up kills its tweens, and a shared tween would stop them all
    this.flowers.forEach((f, i) => {
      this.tweens.add({ targets: f, y: "-=6", duration: 900, yoyo: true, repeat: -1, ease: "Sine.easeInOut", delay: i * 170 });
      this.tweens.add({ targets: f, angle: 8, duration: 1300, yoyo: true, repeat: -1, ease: "Sine.easeInOut", delay: i * 170 });
    });
    this.coinCount = 0; this.flowerCount = 0;

    this.createEnemies();
    this.boss = null; this.gateOpen = false; // the scene object is reused on restart
    if (this.BC) this.createBoss(this.solids);
    this.heroHP = HERO_HP; this.heroKO = false; this.invulnUntil = 0; this.mana = MANA_MAX; this.manaFlash = 0;
    this.bossMode = "wait"; // keeps the boss bar hidden
    this.timeLeft = LV.time; this.over = false;
    this.respawn = { x: LV.start, y: GROUND };
    h.setPosition(LV.start, GROUND);
    this.lastGround = 0; this.jumpBuffer = 0; this.jumping = false; this.holdDir = 0; this.holdSince = 0;
    this.wasGround = true; this.airVy = 0; this.landUntil = 0; this.nextStep = 0;
    this.lookX = -this.viewW() * PLAT.LOOK;
    // the camera may rise above the level when Mochi jumps high (followOffset y, set in updatePlat)
    this.cameras.main.setBounds(0, -PLAT.CAM_UP, WORLD, H + PLAT.CAM_UP).startFollow(h, true, 0.1, 0.3, this.lookX, 0);
    this.cameras.main.on("followupdate", this.scrollParallax, this);
    // no pixel snapping here: it rounds Mochi and a moving platform separately, so a rider flickered by a pixel
    this.cameras.main.setRoundPixels(false);
    this.cameras.main.setBackgroundColor(0x3494e1); // kp-sky's top colour: a rising camera can lead the sky by a pixel
    this.createPlatHud();
    this.drawHud();
    if (/[?&]check\b/.test(location.search)) this.checkLevel();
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
      const [bw, bh] = C.body, fly = C.kind === "fly";
      const x = fly ? e.from[0] : e.x ?? (e.x0 + e.x1) / 2, y = fly ? e.from[1] : (e.top ?? GROUND);
      const m = this.physics.add.sprite(x, y, atlas, "idle_0").setOrigin(0.5, fly ? 0.6 : 180 / 192).setScale(C.scale).setDepth(2);
      m.body.setSize(bw, bh).setOffset((192 - bw) / 2, fly ? 192 * 0.6 - bh / 2 : 180 - bh);
      if (fly) { m.body.setAllowGravity(false); m.body.moves = false; }
      else { this.physics.add.collider(m, this.solids); this.physics.add.collider(m, this.oneWays, null, (o, p) => o.body.velocity.y >= 0 && o.body.prev.y + o.body.height <= p.body.y + 8); }
      Object.assign(m, { E: e, C, atlas, hp: C.hp, mode: C.kind === "hop" ? "wait" : "go", dir: -1, hurtUntil: 0, nextHop: 0, hopAt: 0, t: Math.random() * 6 });
      m.play(this.anims.exists(`${atlas}_walk`) ? `${atlas}_walk` : this.anims.exists(`${atlas}_fly`) ? `${atlas}_fly` : `${atlas}_idle`);
      m.anims.setProgress(Math.random()); // out of step with each other: in step they moved like one machine
      return m;
    });
  },

  updateEnemies(dt) {
    const h = this.hero, now = this.time.now, hb = this.inset(h.body, 12);
    for (const m of this.enemies) {
      if (m.mode === "dead") continue;
      const E = m.E, C = m.C, dx = h.x - m.x;
      if (now < m.hurtUntil) { m.body.setVelocityX(m.body.velocity.x * 0.9); }
      else if (C.kind === "walk") {
        // turns at either end of its walk, or at a wall (a hill) in the way (the snake walks the same way)
        if (m.x <= E.x0 || m.body.blocked.left) m.dir = 1; else if (m.x >= E.x1 || m.body.blocked.right) m.dir = -1;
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
      if (!this.down && !this.won && this.overlaps(hb, m.body)) {
        this.hitHero(Math.sign(dx) || 1, 1, m.x);
        if (C.kind !== "fly") { m.body.setVelocityX(-Math.sign(dx) * 140); m.hurtUntil = now + 300; m.dir = -Math.sign(dx) || m.dir; }
      }
    }
  },

  // the squirrel: waits, then hops at Mochi with a crouch before each leap (the boss levels' monster hop)
  updateHopper(m, dx, now) {
    const C = m.C, ground = m.body.blocked.down || m.body.touching.down;
    if (m.mode === "wait") { if (Math.abs(dx) < C.wake) { m.mode = "hop"; m.nextHop = now + 300; } return; }
    if (!ground) { m.anims.stop(); m.setFrame("leap_0"); m.wasAir = true; return; }
    if (m.wasAir) { m.wasAir = false; m.body.setVelocityX(0); m.anims.stop(); m.setFrame("land_0"); m.landUntil = now + 160; return; }
    if (m.hopAt) { if (now >= m.hopAt) { m.hopAt = 0; m.body.setVelocity(Math.sign(dx) * C.speed, -C.jump); } return; }
    if (now >= m.nextHop && !this.down) { m.setFlipX(dx < 0).anims.stop(); m.setFrame("crouch_0"); m.hopAt = now + 220; m.nextHop = now + 1100 + Math.random() * 500; }
    else if (now >= m.landUntil && !m.anims.isPlaying) { m.body.setVelocityX(0); m.play(`${m.atlas}_idle`); }
  },

  inset(b, d) { return { x: b.x + d, y: b.y + d, width: b.width - 2 * d, height: b.height - 2 * d }; },
  overlaps(a, b) { return a.x < b.x + b.width && b.x < a.x + a.width && a.y < b.y + b.height && b.y < a.y + a.height; },

  // the claw lands on every enemy inside a box in front of Mochi
  platStrike() {
    const h = this.hero, dir = h.flipX ? -1 : 1;
    const box = { x: dir > 0 ? h.x - 10 : h.x - PLAT.REACH + 10, y: h.y - 105, width: PLAT.REACH, height: 115 };
    this.strikeFx();
    for (const m of this.enemies) if (m.mode !== "dead" && this.overlaps(box, m.body)) this.hitEnemy(m, dir);
    if (this.boss && this.bossMode !== "dead" && this.overlaps(box, this.boss.body)) this.strikeBoss();
  },

  hitEnemy(m, dir) {
    m.hp--;
    this.impact(m, m.x - dir * 15, m.y - 25, 0xffe066, 0.004);
    Sfx.hit();
    if (m.hp > 0) { m.hurtUntil = this.time.now + 350; m.hopAt = 0; m.play(`${m.atlas}_hurt`); m.body.setVelocity(dir * 180, m.C.kind === "fly" ? 0 : -120); return; }
    m.mode = "dead"; m.body.moves = true; m.body.setAllowGravity(true).setVelocity(dir * 140, -180); m.play(`${m.atlas}_faint`);
    m.body.checkCollision.none = true; // falls through the floor as it fades
    if (!Sfx.sample(m.atlas, 0.7)) Sfx.pop();
    this.time.delayedCall(500, () => this.tweens.add({ targets: m, alpha: 0, duration: 350, onComplete: () => { m.body.enable = false; m.setVisible(false); } }));
  },

  updatePlat() {
    const k = this.keys, h = this.hero, body = h.body, JD = Phaser.Input.Keyboard.JustDown, now = this.time.now;
    const dt = Math.min(0.05, this.game.loop.delta / 1000);
    if (this.over) {
      if (this.boss) { this.updateBoss(); this.bossShadow.setVisible(this.boss.visible); } // it roars over the fainted cat and walks home
      if (JD(k.ENTER) || JD(k.SPACE)) this.continuePlat();
      else if (JD(k.R)) this.playLevel(this.levelN);
      return;
    }
    if (this.won) { body.setVelocityX(body.velocity.x * 0.85); return this.updatePlatShadow(); }
    this.mana = Math.min(MANA_MAX, this.mana + MANA_REGEN * dt);
    this.drawMana();
    this.timeLeft = Math.max(0, this.timeLeft - dt);
    this.drawTimer();
    if (this.timeLeft <= 0) return this.gameOver("Time's up!", true);
    this.updateEnemies(dt);
    if (this.boss) {
      this.updateBoss();
      this.bossShadow.setVisible(this.boss.visible);
      // the arena's left edge is a pit: the boss stops there (knock-back too)
      if (this.boss.x < this.LV.arena) this.boss.body.setVelocityX(Math.max(0, this.boss.body.velocity.x));
    }
    this.updatePickups();
    if (h.y > H + 60) return this.fallOut();
    if (this.down) { body.setVelocityX(0); return this.updatePlatShadow(); }

    // riding a platform that moves down leaves the feet a hair above it after each step: stepMovers puts them back
    const onGround = body.blocked.down || body.touching.down || now - this.rideAt < 50;
    if (onGround) this.lastGround = now;
    if (onGround && !this.wasGround && this.airVy > 250) { this.landUntil = now + 90; Sfx.land(); this.dust(h.x, h.y, 5); }
    if (!onGround) this.airVy = body.velocity.y;
    this.wasGround = onGround;
    // down on a floating platform (not on the ground or a hill): drop through it; the one-way test and the
    // mover carry ignore it for a moment, long enough for the feet to pass its top
    const onSolid = this.solids.some(z => Math.abs(z.body.top - body.bottom) < 3 && body.right > z.body.left && body.x < z.body.right);
    // a short crouch first (dropAt: when it ends), so the drop reads as hopping off, not falling out
    if ((JD(k.DOWN) || JD(k.S)) && onGround && !onSolid && !this.busy && !this.dropAt) this.dropAt = now + 120;
    if (this.dropAt && this.busy) this.dropAt = 0; // a bite mid-crouch: no drop
    if (this.dropAt && now >= this.dropAt) {
      this.dropAt = 0; this.dropUntil = now + 250; this.rideAt = 0; this.lastGround = 0;
      body.y += 4; body.setVelocityY(80);
    }
    // down held on the ground or a hill: crouch in place (a pose only, the body keeps its size)
    const crouch = (k.DOWN.isDown || k.S.isDown) && onGround && onSolid && !this.busy && !this.dropAt;

    const left = k.LEFT.isDown || k.A.isDown, right = k.RIGHT.isDown || k.D.isDown, dir = (right ? 1 : 0) - (left ? 1 : 0);
    const jumpHeld = k.SPACE.isDown || k.UP.isDown || k.W.isDown;
    if (JD(k.SPACE) || JD(k.UP) || JD(k.W)) this.jumpBuffer = now;
    // read only when free: a tap late in a punch waits for it to end, then throws the combo's next punch
    const attack = !this.busy && this.attackPressed();
    if (dir !== this.holdDir) { this.holdDir = dir; this.holdSince = now; }
    const running = k.SHIFT.isDown || (dir !== 0 && now - this.holdSince > PLAT.RUN_RAMP);

    // horizontal: speed up towards the wanted speed, brake harder than that; the air gives less of both
    let vx = body.velocity.x;
    if (this.busy === "hurt") vx *= 0.94;
    else {
      const want = (this.busy === "attack" || this.dropAt || crouch) && onGround ? 0 : dir * (running ? RUN : WALK);
      const a = (want !== 0 && Math.sign(want) === Math.sign(vx) && Math.abs(want) > Math.abs(vx) ? PLAT.ACC : PLAT.DEC) * (onGround ? 1 : PLAT.AIR);
      vx = vx < want ? Math.min(want, vx + a * dt) : Math.max(want, vx - a * dt);
      if (dir && !this.busy) h.setFlipX(dir < 0);
    }
    body.setVelocityX(vx);

    // jump: buffered press, coyote time after a ledge; let go early for a short hop
    if (this.jumpBuffer && now - this.jumpBuffer < PLAT.BUFFER && now - this.lastGround < PLAT.COYOTE && this.busy !== "hurt") {
      body.setVelocityY(-PLAT.JUMP_V); this.jumpBuffer = 0; this.lastGround = 0; this.jumping = true; this.dropAt = 0;
      if (this.busy === "attack") this.busy = null;
      Sfx.jump(); this.dust(h.x, h.y, 3);
    }
    if (this.jumping && !jumpHeld && body.velocity.y < 0) { body.setVelocityY(body.velocity.y * PLAT.JUMP_CUT); this.jumping = false; }
    if (body.velocity.y >= 0) this.jumping = false;
    body.setGravityY(body.velocity.y > 0 ? GRAVITY * PLAT.FALL_G : 0);
    if (body.velocity.y > PLAT.MAX_FALL) body.setVelocityY(PLAT.MAX_FALL);

    if (attack && !this.busy) {
      if (this.mana >= MANA_ATTACK) { this.mana -= MANA_ATTACK; this.oneShot("attack"); }
      else { this.manaFlash = now; Sfx.tone(220, 160, 0.09, "square", 0.08); }
    }

    // pressing into a wall: the wall stops Mochi each step and the key speeds it up again, so the speed flickers
    // around the walk threshold; standing still reads right and stays steady
    const pushing = (dir > 0 && body.blocked.right) || (dir < 0 && body.blocked.left), av = pushing ? 0 : Math.abs(vx);
    if (!this.busy) {
      // 80 ms grace: a platform moving down lifts the feet for a frame
      if (this.dropAt || crouch) { h.anims.stop(); h.setTexture("hero", "jump_0"); } // crouching, or about to hop off
      else if (!onGround && now - this.lastGround > 80) { h.anims.stop(); const vy = body.velocity.y; h.setTexture("hero", vy < -200 ? "jump_1" : vy < 150 ? "jump_2" : "jump_3"); }
      else if (now < this.landUntil) { h.anims.stop(); h.setTexture("hero", "jump_0"); }
      else if (av > 170) this.playIf("run");
      else if (av > 15) this.playIf("walk");
      else this.playIf("idle");
    }
    if (onGround && av > 15 && now > this.nextStep) { Sfx.step(); this.nextStep = now + (av > 170 ? 230 : 340); }

    this.updateCheckpoints();
    if (Math.abs(h.x - this.LV.gate) < 40 && onGround) {
      if (!this.boss || this.gateOpen) this.winPlat();
      else if (now > (this.gateNagAt || 0)) { this.say(`DEFEAT THE ${this.BC.name.toUpperCase()} FIRST!`, 1500); this.gateNagAt = now + 2500; }
    }
    // camera leads in the facing direction, eased so turning round doesn't jerk the view
    const lead = (h.flipX ? 1 : -1) * this.viewW() * PLAT.LOOK;
    this.lookX += (lead - this.lookX) * Math.min(1, dt * 2.2);
    // vertical: the camera aims at scrollY 0 (the level's own view) until the feet pass CAM_FEET, then rises with them
    this.cameras.main.setFollowOffset(this.lookX, Math.max(h.y - H / 2, PLAT.CAM_FEET - H / 2));
    this.updatePlatShadow();
  },

  // after each physics step (several can run in one frame): a rider moves exactly as far as its platform did, then
  // each platform gets the velocity that lands it where it should be after the next step. Both read the bodies, not
  // the pictures: those catch up only once a frame. The physics clock, so they stop while paused.
  stepMovers(d) {
    this.platT += d;
    const hb = this.hero.body;
    for (const m of this.movers) {
      const b = m.img.body, top = Math.min(b.prev.y, b.y) - 3, low = Math.max(b.prev.y, b.y) + 3;
      if (!this.down && this.time.now >= this.dropUntil && hb.velocity.y >= Math.min(0, b.velocity.y) - 1 && hb.right > b.x && hb.x < b.right && hb.bottom >= top && hb.bottom <= low) {
        hb.x += b.x - b.prev.x;
        if (hb.bottom < b.y) { hb.y += b.y - hb.bottom; hb.velocity.y = 0; } // it moved down: feet back on it
        this.rideAt = this.time.now;
      }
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
      c.taken = true; this.coinCount++; Sfx.coin();
      this.tweens.killTweensOf(c);
      this.tweens.add({ targets: c, y: c.y - 40, alpha: 0, duration: 300, ease: "Quad.easeOut", onComplete: () => c.setVisible(false) });
      this.paintCounters(true);
    }
    for (const f of this.flowers) if (!f.taken && near(f)) {
      f.taken = true; this.flowerCount++; Sfx.flower();
      this.sparkle(f.x, f.y, 0xff6a8a, 12);
      this.tweens.killTweensOf(f);
      this.tweens.add({ targets: f, scale: f.scale * 1.8, alpha: 0, duration: 400, onComplete: () => f.setVisible(false) });
      this.say(`NVETZ MIST  ${this.flowerCount} / ${this.flowers.length}`, 1500);
      this.paintCounters(false, true);
    }
  },

  updateCheckpoints() {
    const h = this.hero;
    for (const f of this.checkpoints) if (!f.on && h.x > f.cpX - 20) {
      f.on = true; f.setFrame("up");
      this.tweens.add({ targets: f, scaleY: f.scaleY * 1.15, duration: 140, yoyo: true });
      this.respawn = { x: f.cpX, y: f.y - 4 };
      this.heroHP = HERO_HP; this.drawHud(); // a checkpoint heals
      Sfx.checkpoint(); this.sparkle(f.x, f.y - 60, 0x7ff5e6, 10);
      this.say("CHECKPOINT!", 1400);
    }
  },

  // fell into a pit: one paw lost, back to the last checkpoint
  fallOut() {
    this.heroHP = Math.max(0, this.heroHP - 1);
    this.drawHud(); this.hudHit(1); Sfx.yelp();
    if (this.heroHP <= 0) return this.gameOver("Mochi fell into the paddy!", true);
    this.cameras.main.flash(250, 255, 255, 255);
    this.placeAtRespawn();
  },

  placeAtRespawn() {
    const h = this.hero;
    h.body.reset(this.respawn.x, this.respawn.y); // reset, not setPosition: a stale previous position would push the body down through the floor
    h.setFlipX(false).setAlpha(1).play("idle");
    this.busy = null; this.down = false; this.heroKO = false; this.landUntil = 0; this.dropAt = 0;
    this.invulnUntil = this.time.now + PLAT.INVULN;
    this.tweens.add({ targets: h, alpha: 0.4, duration: 120, yoyo: true, repeat: 5, onComplete: () => h.setAlpha(1) });
  },

  gameOver(why, sound) {
    if (this.over) return;
    this.over = true; this.down = true; this.heroKO = true;
    if (sound) Sfx.lose();
    this.banner.setText("");
    if (this.pad) for (const id of [...this.padTouch.keys()]) this.padRelease({ id });
    this.padBox?.setVisible(false);
    this.overShown = this.overCard(why);
  },

  continuePlat() {
    this.overShown?.destroy(); this.overShown = null; this.overBtns = null; this.over = false;
    this.heroHP = HERO_HP; this.mana = MANA_MAX; this.timeLeft = Math.max(this.timeLeft, 90);
    this.placeAtRespawn();
    if (this.boss && this.bossMode !== "dead") this.resetBoss(); // back to its spot, full health
    this.setHudVisible(true); // the card hid it
    this.drawHud();
    this.padBox?.setVisible(true);
  },

  // the boss is down: the gate lights up and lets Mochi through
  openGate() {
    if (this.gateOpen) return;
    this.gateOpen = true; this.gate.clearTint();
    this.tweens.add({ targets: this.gate, scaleY: this.gate.scaleY * 1.08, duration: 160, yoyo: true });
    for (let i = 0; i < 3; i++) this.time.delayedCall(i * 200, () => this.sparkle(this.gate.x + Phaser.Math.Between(-50, 50), this.gate.y - Phaser.Math.Between(60, 180), 0xffe066, 12));
    Sfx.checkpoint();
    this.say("THE GATE IS OPEN!", 2000);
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
    const time = this.LV.time - this.timeLeft;
    const best = progress.record(this.levelN, { coins: this.coinCount, flowers: this.flowerCount });
    this.gear.setVisible(false);
    const next = nextLevel(this.levelN);
    this.time.delayedCall(1600, () => this.clearCard({ coins: this.coinCount, coinsTotal: this.coinsTotal,
      flowers: this.flowerCount, flowersTotal: this.flowers.length, time, best, next }));
  },

  // little round puffs at Mochi's feet (take-off, landing)
  dust(x, y, n) {
    for (let i = 0; i < n; i++) {
      const p = this.add.circle(x + Phaser.Math.Between(-18, 18), y - 4, Phaser.Math.Between(5, 9), 0xfff6e6, 0.9).setDepth(2);
      this.tweens.add({ targets: p, x: p.x + Phaser.Math.Between(-30, 30), y: p.y - Phaser.Math.Between(6, 18), scale: 0.2, alpha: 0, duration: 380, onComplete: () => p.destroy() });
    }
  },

  sparkle(x, y, color, n) {
    for (let i = 0; i < n; i++) {
      const a = Math.random() * Math.PI * 2, d = 30 + Math.random() * 40;
      const p = this.add.star(x, y, 4, 2, 6, color).setDepth(20);
      this.tweens.add({ targets: p, x: x + Math.cos(a) * d, y: y + Math.sin(a) * d, angle: 180, scale: 0.2, alpha: 0, duration: 520, ease: "Quad.easeOut", onComplete: () => p.destroy() });
    }
  },

  fmtTime(s) { s = Math.ceil(s); return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`; },

  // top centre: countdown; top right: coins and hibiscus beside the ⚙. Animated hudTimer / hudPill pieces (gold rims,
  // teal glass, twinkling stars), the counters written over them
  createPlatHud() {
    const font = { font: "bold 14px Tahoma", color: "#ffffff", stroke: "#06121a", strokeThickness: 3 };
    this.timerPiece = this.hudPiece("hudTimer", 0, 0, ROW_S);
    this.coinPiece = this.hudPiece("hudPill", 0, 0, ROW_S);
    this.flowerPiece = this.hudPiece("hudPill", 0, 0, ROW_S);
    this.timerText = this.add.text(0, 0, "", font).setOrigin(0, 0.5);
    this.coinText = this.add.text(0, 0, "", font).setOrigin(0, 0.5);
    this.flowerText = this.add.text(0, 0, "", font).setOrigin(0, 0.5);
    this.coinIcon = this.add.image(0, 0, "kpCoin");
    this.flowerIcon = this.add.image(0, 0, "kpMist");
    this.platHud = this.add.container(0, 0, [this.timerPiece, this.coinPiece, this.flowerPiece, this.coinIcon, this.flowerIcon, this.timerText, this.coinText, this.flowerText]).setScrollFactor(0).setDepth(10);
    this.layoutPlatHud();
  },

  layoutPlatHud() {
    // GAP between pieces (their side sparkles included). Narrow views: the row (two 389-wide pills, the 473-wide
    // timer) shrinks to fit beside the Mochi panel
    const GAP = 8, VW = this.viewW(), y = GEAR_Y, gearL = VW - GEAR_X - 96 * GEAR_S;
    const S = Math.min(ROW_S, (gearL - (PANEL_X + 657 * PANEL_S) - 4 * GAP) / 1251);
    for (const p of [this.timerPiece, this.coinPiece, this.flowerPiece]) p.setScale(S);
    // a pill whose art ends at right: returns its icon socket's centre x (art 1..390 wide, socket at 86,113)
    const pill = (p, right) => { const x = right - 390 * S; p.setPosition(x, y - 113 * S); return x + 86 * S; };
    const fx = pill(this.flowerPiece, gearL - GAP), cx = pill(this.coinPiece, fx - 85 * S - GAP);
    // the timer plaque (art 4..477 wide, its middle at 240; clock at 138,110, text from 183) centred on the view,
    // kept clear of the coin pill on narrow views
    const tc = Math.min(VW / 2, cx - 85 * S - GAP - 237 * S), tx = tc - 240 * S;
    this.timerPiece.setPosition(tx, y - 109 * S);
    this.timerText.setPosition(tx + 183 * S, y + 1);
    const size = (img, px) => img.setDisplaySize(px, px * img.height / img.width);
    const k = S / 0.36; // icon sizes below are for the pills at 0.36
    size(this.coinIcon.setPosition(cx, y), 22 * k); this.flowerIcon.setPosition(fx, y).setDisplaySize(30 * k * this.flowerIcon.width / this.flowerIcon.height, 30 * k); // a tall bottle: sized by height
    this.coinText.setPosition(cx + 50 * S, y + 1); this.flowerText.setPosition(fx + 50 * S, y + 1);
    this.paintCounters(); this.drawTimer(true);
  },

  paintCounters(coinPop, flowerPop) {
    this.coinText.setText(String(this.coinCount).padStart(3, "0"));
    this.flowerText.setText(`${this.flowerCount}/${this.flowers.length}`);
    const pop = o => { this.tweens.killTweensOf(o); o.setScale(1); this.tweens.add({ targets: o, scale: 1.25, duration: 80, yoyo: true }); };
    if (coinPop) pop(this.coinText);
    if (flowerPop) pop(this.flowerText);
  },

  drawTimer(force) {
    const s = Math.ceil(this.timeLeft);
    if (!force && s === this.timerShown) return;
    this.timerShown = s;
    this.timerText.setText(this.fmtTime(s)).setColor(s <= 30 ? "#ff6a5a" : "#ffffff");
    if (s <= 30 && s > 0 && !force) { Sfx.tone(880, 880, 0.04, "square", 0.04); this.tweens.add({ targets: this.timerText, scale: 1.2, duration: 90, yoyo: true }); }
  },

  // ?check in the URL: every surface reachable from the start with the jump above, every pickup reachable from a
  // surface. Logs problems to the console and returns them.
  checkLevel() {
    const LV = this.LV, g = GRAVITY, v = PLAT.JUMP_V, APEX = v * v / (2 * g);
    const reach = up => up > APEX - 12 ? -1 : RUN * (v / g + Math.sqrt(2 * (APEX - up) / (g * (1 + PLAT.FALL_G)))) + 40; // +40: the body hangs over edges
    const S = [...LV.ground.map(([x0, x1]) => ({ x0, x1, top: GROUND, name: `ground ${x0}` })),
      ...LV.hills.map(([x0, x1, top]) => ({ x0, x1, top, name: `hill ${x0}` }))];
    for (const p of LV.platforms) {
      const m = p.move || { dx: 0, dy: 0 };
      S.push({ x0: p.x0, x1: p.x1, top: p.top, name: `platform ${p.x0}` });
      if (p.move) S.push({ x0: p.x0 + m.dx, x1: p.x1 + m.dx, top: p.top + m.dy, name: `platform ${p.x0} far end`, same: S.length - 1 });
    }
    const reached = new Set([0]), queue = [0];
    while (queue.length) {
      const t = S[queue.shift()];
      S.forEach((s, i) => {
        if (reached.has(i)) return;
        const gap = Math.max(0, s.x0 - t.x1, t.x0 - s.x1), r = reach(t.top - s.top);
        if (s.same === S.indexOf(t) || t.same === i || (r >= 0 && gap <= r)) { reached.add(i); queue.push(i); }
      });
    }
    const problems = S.filter((s, i) => !reached.has(i)).map(s => `unreachable: ${s.name}`);
    const pick = (x, y, what) => {
      if (!S.some((s, i) => reached.has(i) && x >= s.x0 - 100 && x <= s.x1 + 100 && s.top >= y - 10 && s.top - y <= APEX + 85)) problems.push(`out of reach: ${what} at ${Math.round(x)},${Math.round(y)}`);
    };
    this.coins.forEach(c => pick(c.x, c.y, "coin"));
    LV.flowers.forEach(([x, y]) => pick(x, y, "hibiscus"));
    console.log(problems.length ? problems.join("\n") : `level check: all ${S.length} surfaces, ${this.coins.length} coins and ${LV.flowers.length} hibiscus reachable (apex ${APEX.toFixed(0)} px, flat jump ${reach(0).toFixed(0)} px)`);
    window.levelProblems = problems;
    return problems;
  },
};
