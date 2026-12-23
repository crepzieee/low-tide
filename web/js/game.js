// What you carry, what you own, and what happens when you die.
import * as T from 'three';
import { clamp, lerp, smooth, rng } from './world.js';
const V3 = T.Vector3, M4 = T.Matrix4; import { Open, SHIPS } from './open.js';
import { RELICS } from './curse.js';
import { Tale } from './tale.js';
import { Log } from './log.js';
const K = {   // model, gold, kg, scale, name
  coins: ['coins', 40, 1.5, 1.3, 'Spilled doubloons'], goblet: ['goblet', 65, 1, 1.2, 'Jeweled goblet'], ingots: ['ingots', 160, 8, 1, 'Gold ingots'], idol: ['idol', 220, 6, 1, 'Grinning idol'], pearl: ['pearl', 120, .8, 1.25, "Giant's pearl"], sextant: ['sextant', 85, 1.5, 1.3, "Navigator's sextant"],
  key: ['key', 0, 0, 2.2, "The king's key"], crown: ['crown', 3000, 4, 1.15, 'The Drowned Crown'], wcrown: ['crown', 6000, 0, 1.5, 'The Weeping Crown'], kidol: ['idol', 7500, 0, 1.9, "The Kraken's Idol"], scup: ['goblet', 6500, 0, 1.9, 'The Storm Cup'], chest: ['chest', 260, 9, 1, 'Sea chest'], locked2: ['chest', 480, 11, 1.1, 'Strongbox of the drowned'], buried: ['chest', 400, 9, 1, 'Buried chest'], sunken: ['chest', 320, 10, 1.05, 'Sunken chest'] };
const at = (x, y, z, yaw = 0, s = 1, tx = 0) => new M4().makeTranslation(x, y, z).multiply(new M4().makeRotationY(yaw)).multiply(new M4().makeRotationX(tx)).multiply(new M4().makeScale(s, s, s));

class Loot {
  constructor(w, kind, m, indoor) {
    const d = K[kind]; this.w = w; this.kind = kind; this.gold = d[1]; this.kg = d[2]; this.name = d[4]; this.home = m.clone(); this.isChest = d[0] === 'chest'; this.lid = 0; this.taken = false; this.hidden = false; this.sc = d[3]; const o = { indoor }; this.parts = [w.mesh(d[0], m, o)]; if (this.isChest) { this.parts.push(w.mesh('chest_lid', m, o), w.mesh('coins', m, o)); this.col = w.col.add('chest', m.clone().multiply(new M4().makeScale(this.sc, this.sc, this.sc)), 'wood'); } this.set(m);
  }
  set(m) {
    this.m = m.clone(); const s = m.clone().multiply(new M4().makeScale(this.sc, this.sc, this.sc)), g = this.w.geo, put = (o, x) => { o.matrix.multiplyMatrices(x, g[o.name].deq); o.matrixWorldNeedsUpdate = true; }; put(this.parts[0], s); const b = g[this.parts[0].name].g.boundingSphere.center.clone().applyMatrix4(this.parts[0].matrix); this.c = b;
    if (this.isChest) { put(this.parts[1], s.clone().multiply(at(0, .42, -.29, 0, 1, this.lid))); put(this.parts[2], s.clone().multiply(new M4().makeTranslation(0, .22, 0)).multiply(new M4().makeScale(1.5, 1.6, 1.1))); this.col.m.copy(s); this.col.i.copy(s).invert(); this.col.c.copy(b); this.w.col.at.x = 1e9; }
  }
  show(v) { this.parts.forEach(o => { o.visible = v; o.gone = !v; }); if (this.col) this.col.on = v; }
  grab() { this.taken = true; if (!this.isChest) this.show(false); }
  fill(v) { const f = this.parts[2]; f.visible = v; f.gone = !v; }
  restore() { this.taken = false; this.lid = 0; this.set(this.home); this.show(!this.hidden); if (this.isChest) this.fill(true); }
}

export class Game {
  constructor(world, player, hud, snd, input) { Object.assign(this, { w: world, p: player, hud, s: snd, i: input, state: 'title', t: 0, day: 1, bank: 0, bag: [], loot: [], said: {}, hold: 0, rush: 1, gullT: 5, anims: [], best: 0 }); player.onBubble = c => { const a = player.yaw; this.sail.fx.add(c.x - Math.sin(a) * .5 + (Math.random() - .5) * .3, c.y - .22, c.z - Math.cos(a) * .5 + (Math.random() - .5) * .3, (Math.random() - .5) * .3, .9 + Math.random() * .5, (Math.random() - .5) * .3, 2.6, .03 + Math.random() * .05, .10 + Math.random() * .08, 4, 0, .9); }; player.onDeep = () => this.say('deep', 'That is as deep as you can swim.'); this.table = world.camp.clone().add(new V3(0, .6, -4.2)); this.fire = world.camp; this.cargo = { gold: 0, n: 0 }; this.log = new Log(this); this.tale = new Tale(this); this.place(); this.sail = new Open(this); this.tale.build(); this.gulls = []; for (let i = 0; i < 9; i++) this.gulls.push(world.mesh('gull', new M4(), { cast: false })); }

  get kinds() { return K; }
  add(kind, m, indoor = 0, id = this.loot.length) { const l = new Loot(this.w, kind, m, indoor); l.id = id; this.loot.push(l); return l; }
  place() {
    const w = this.w, S = w.shipM, c = w.cavePos, g = (x, z) => w.ground(x, z), L = w.L, inS = (x, y, z, yaw, s, tx) => S.clone().multiply(at(x, y, z, yaw, s, tx)), drop = (x, y, z) => w.col.drop(new V3(x, y, z));
    for (const [k, x, y, z] of [['coins', 1.6, 1.6, -3], ['ingots', -1.6, 1.6, -13.5], ['chest', -2.4, 1.6, 13], ['goblet', -2.2, 1.6, 4.5], ['coins', 2.6, 5.05, -12], ['sextant', -2.9, 5.05, 16.5], ['chest', 2.5, 5.05, 14.6], ['goblet', 3.1, 5.05, -18.5], ['ingots', -3, 5.05, -19.5], ['coins', .6, 10.56, 18], ['idol', .2, 10.56, 20.6], ['sextant', 1.5, 9.23, -20.6], ['goblet', .3, 9.23, -20.4], ['coins', 2.4, 8.42, -14]]) this.add(k, inS(x, y, z, z), y < 8 || z < -13 ? .4 : 0);
    this.add('locked2', inS(-2.3, 8.42, -20.9, .4), .45); this.key0 = this.add('key', inS(.2, 10.72, 19.2, .4)); this.key0.story = true;
    for (const [k, x, z, up] of [['pearl', -17.5, 3.5, 0], ['idol', -20.5, -1.5, 0], ['coins', -3, -6, 0], ['chest', -20, 5, 0], ['coins', 21, 13, 0], ['goblet', -14.5, 17.5, 0]]) { const q = drop(c.x + x, c.y + (z < 9 && x < 0 ? 7 : 5.6), c.z + z); this.add(k, at(q.x, q.y + up, q.z, x), .35); }
    const W = L.whale, R = L.tower, O = L.sloop, P = L.pools[2]; for (const [k, x, z] of [['pearl', W.x + 1, W.z + 1], ['coins', W.x - 4, W.z - 9], ['chest', R.x + .4, R.z - .3], ['ingots', R.x + 7, R.z + 5], ['idol', R.x - 8, R.z - 6], ['coins', O.x + 3.4, O.z + 1], ['sextant', O.x - 4, O.z + 3], ['pearl', P[0] + 5, P[2] + 6], ['pearl', L.arch.x, L.arch.z + 4], ['coins', L.arch.x - 9, L.arch.z + 9], ['goblet', 20, 22], ['coins', -14, 58], ['coins', 58, 48], ['goblet', -98, -8]]) { const q = drop(x, g(x, z) + 1.2, z); this.add(k, at(q.x, q.y, q.z, x)); }
    // dressing
    const r = rng(11), rr = (a, b) => a + r() * (b - a); for (let i = 0; i < 15; i++) { const n = i % 3 ? 'barrel' : 'crate', m = inS((i < 9 ? rr(2.3, 3.3) : rr(3.2, 4)) * (i % 2 ? 1 : -1), i < 9 ? 1.6 : 5.05, rr(-15, 13), r() * 6, rr(.9, 1.1)); w.mesh(n, m, { indoor: .4, solid: true }); }
    w.mesh('table', inS(.9, 8.4, -20.5), { indoor: .45, solid: true }); const lm = inS(1, 9.22, -20.1, 0, 1.2), lp = new V3().setFromMatrixPosition(lm); w.mesh('lantern', lm, { indoor: .5, cast: false }); w.light(lp.x, lp.y + .3, lp.z, [.55, 1, .75], 1.0);
    w.mesh('skeleton', inS(-3.7, 8.42, -18.2, 1.4), { indoor: .5 }); w.mesh('skeleton', inS(-3.4, 1.62, 1.2, 1.5), { indoor: .4 }); const q = drop(c.x - 17, c.y + 7, c.z + 7); w.mesh('skeleton', at(q.x, q.y, q.z, 2.6), { indoor: .35 });
    for (let i = 0; i < 7; i++) { const a = r() * 6.28, x = L.ship.x + Math.cos(a) * rr(20, 34), z = L.ship.z + Math.sin(a) * rr(20, 34); w.mesh(i % 2 ? 'barrel' : 'crate', at(x, g(x, z) - .2, z, a, 1, rr(-.5, .9)), { solid: true }); }
  }

  start(land) { const O = this.sail; if (!this.i.touch && !this.fleet) { this.fleet = true; setTimeout(async () => { for (const k of ['schooner', 'sloop', 'galleon']) await this.w.hull(k); }, 5000); } this.bank = this.saved?.bank || 0; O.own = { ...(this.saved?.own || {}) }; { const F = this.more.fleet; O.own.prizes = F.clean(O.own.prizes); for (const q of O.own.prizes) if (q.st === 'raid') q.t = 420; O.own.fleet = (O.own.fleet || []).filter(k => !/^p\d/.test(k) || O.own.prizes.some(q => q.k === k)); F.enter(); if (!SHIPS[O.own.ship]) O.own.ship = 'tide'; } O.fit(); this.bag = []; this.said = {}; this.cargo = { gold: land ? 0 : clamp(this.saved?.cargo | 0, 0, 99999), n: 0 }; O.heap(); for (const l of this.loot.filter(l => l.loose)) l.show(false); this.loot = this.loot.filter(l => !l.loose); for (const l of this.loot) l.restore(); this.tale.load(this.saved?.tale); this.log.load(this.saved?.log); O.events.reset(); O.resetShip(); O.way = null; O.maps = []; O.marks(); O.clearSunk(); this.arms.load(this.saved); this.gear.load(this.saved); O.craft.load(this.saved?.build); O.cabin.load_(this.saved?.ship); this.more.load(this.saved?.sea, land); if (land) { this.wake(); this.crew.land(land); this.hud.big('Low Tide', `Welcome aboard. ${this.crew.size()} pirates on this ship.`); return; } const n = O.newMap(); this.wake(); this.hud.big('Low Tide', this.tale.s.step ? 'Your ship is at the pier.' : 'Your ship is at the pier. The old cook by the fire wants a word.'); setTimeout(() => { if (this.state === 'play') this.say('first', this.tale.s.step ? `Someone left a map in your coat. The X is on ${n}. Press M for the chart.` : 'Marrow is right there by the fire. He has a chart for you.'); }, 6500); }
  save() { this.saved = { bank: this.bank, own: { ...(this.crew?.guest ? this.saved?.own : this.sail.own) }, sea: this.more?.dump(), cargo: this.crew?.guest ? this.saved?.cargo : this.cargo.gold, tale: this.crew?.guest ? this.saved?.tale : this.tale.dump(), log: this.log.dump(), arms: [...this.arms.have], held: this.arms.held, ammo: this.arms.dump(), ...this.gear.dump(), build: this.crew?.guest ? { ...(this.saved?.build || {}), m: { ...this.sail.craft.mats } }     : this.sail.craft.dump(), ship: this.crew?.guest ? this.saved?.ship : this.sail.cabin.dump() }; this.onSave?.(this.saved); }
  /** You always come round at the camp. */
  wake() {
    const p = this.p, w = this.w; this.state = 'play'; this.sail.leave(); Object.assign(p, { kg: 0, stam: 1, winded: false, yaw: 0, pitch: -.05, active: true, lampOn: false, floor: true, bot: null, surf: 'sand', ship: null, swim: false }); p.v.set(0, 0, 0); p.p.set(w.camp.x + 1.2, w.camp.y + .2, w.camp.z + 2.6); this.i.look(); this.i.hits = {}; this.hud.play(); if (this.sail.craft.wake()) void 0; else if (this.crew?.on && !this.crew.fresh) this.crew.muster(); this.s.bed('calm', .6);
  }
  /** Near the fire at home. */
  atHome(q) { const c = this.w.camp; return Math.hypot(q.x - c.x, q.z - c.z) < 75; }
  weight() { return this.bag.reduce((a, l) => a + l.kg, 0); } carried() { return this.bag.reduce((a, l) => a + l.gold, 0); }
  say(id, s) { if (!this.said[id]) { this.said[id] = 1; this.hud.say(s); } }

  tick(d) {
    for (let i = 0; i < this.gulls.length; i++) { const a = this.w.time * (.1 + .013 * i) + i * 2.1, r = 26 + 7 * i, o = this.gulls[i], x = 20 + 30 * Math.sin(i * 1.7) + Math.cos(a) * r, y = 24 + 3 * i + 2.5 * Math.sin(a * 2.3), z = 20 - (24 * i % 90) + Math.sin(a) * r; o.matrix.copy(at(x, y, z, -a + Math.PI, 1.1)).multiply(new M4().makeRotationZ(.32)).multiply(this.w.geo.gull.deq); o.matrixWorldNeedsUpdate = true; }
    this.tale.tick(d); this.anims = this.anims.filter(f => f(d)); if (this.state === 'play') { this.use(d); if (this.state === 'play') this.mix(d); } else if (this.state === 'drown') { this.dt += d; const c = this.p.cam; if (this.dry) { const k = smooth(0, 1.1, this.dt); c.position.y -= 1.3 * k; c.rotation.z += 1.2 * k; c.rotation.x += .3 * k; c.updateMatrixWorld(true); if (this.dt > 4.6) this.afterDeath(); return; } this.off.x += Math.sin(this.dt * 3) * .6 * d; this.off.y += .25 * d; this.off.z += 3.2 * Math.exp(-this.dt) * d; const k = Math.exp(-this.dt * .7) * d; this.rot.x += .9 * k; this.rot.y += .5 * k; this.rot.z += 1.7 * k; c.position.add(this.off); c.rotation.x += this.rot.x; c.rotation.y += this.rot.y; c.rotation.z += this.rot.z; c.updateMatrixWorld(true); if (this.dt > 4.6) this.afterDeath(); }
  }
  /** What you hear depends on where you are standing. */
  mix(d) {
    const s = this.s, w = this.w, q = this.p.p, B = this.sail.ship, on = this.p.ship === B, l = q.clone().applyMatrix4(w.shipI), den = this.tale.dens.k, cave = den > .4 || (q.distanceTo(w.cavePos.clone().add(new V3(-6, 5, 2))) < 24 && w.ground(q.x, q.z) < -9), ship = Math.abs(l.x) < 5.8 && Math.abs(l.z) < 23 && l.y > .5 && l.y < 8; this.ind = clamp((this.ind || 0) + (cave || ship ? 1 : -1) * d, 0, 1);
    s.ear = { x: q.x, y: q.y, z: q.z, yaw: this.p.yaw }; s.bed('cave', cave ? .55 : 0); s.bed('creak', on ? .32 : Math.abs(l.x) < 9 && Math.abs(l.z) < 26 ? .6 : 0); s.bed('wash', on ? clamp(B.speed / 10, 0, .8) : 0); s.bed('wind', lerp(.34, .08, this.ind) * (1 - .9 * den) + (this.sail.storm || 0) * .4 * (1 - den) + (on ? B.speed * .012 : 0)); s.bed('sea', on ? .5 : q.z < -340 ? clamp(1 - q.y / 30, .1, .7) : clamp(1 - Math.abs(q.y - w.low) / 26, .12, .8) * lerp(1, .35, this.ind) * (1 - .9 * den)); s.bed('calm', .6 * (1 - den)); { const g = this.sail.ghost, hunt = g.on && g.hp > 0 && !g.sinking && g.p.distanceTo(q) < 260 || this.arms.F.l.some(f => f.hp > 0 && (f.k === 'squid' && f.st > 1 || f.k === 'shark' && f.st === 2)); s.bed('chase', this.tale.dens.l.some(D => D.rooms[1].awake && D === this.tale.dens.in) ? .7 : hunt ? .5 : 0); }
    if (cave && den < .1) this.say('dark', this.i.touch ? 'Too dark in here. Tap Lantern.' : 'Too dark in here. Press F for the lantern.'); this.gullT -= d; if (this.gullT < 0 && den < .2) { this.gullT = 6 + Math.random() * 11; s.at('gull' + (Math.random() * 3 | 0), new V3().setFromMatrixPosition(this.gulls[Math.random() * 9 | 0].matrix), .5, 30); }
  }

  find() {
    const e = this.p.cam.position, f = new V3(0, 0, -1).applyQuaternion(this.p.cam.quaternion), wide = this.i.touch ? .80 : .90; let best = null, bs = 0; for (const l of this.loot) {
      if (l.taken || l.hidden) continue; const v = l.c.clone().sub(e), d = v.length(); if (d > (this.i.touch ? 3 : this.p.dive ? 3.3 : 2.7)) continue; v.divideScalar(d); const a = v.dot(f); if (a < wide - clamp(.5 - d * .3, 0, .4) || a - d * .03 < bs) continue; if (l.col) l.col.on = false; const h = d > .5 && this.w.col.cast(e, v, d - .3); if (l.col) l.col.on = true; if (h) continue; best = l; bs = a - d * .03;
    } return best;
  }
  use(d) {
    const i = this.i, p = this.p.p, E = i.touch ? '' : '[E]  '; const B = this.sail.craft, l = this.look = B.pick ? null : this.find(); let txt = '', sub = '', act = '', st = B.pick ? B.use(d) : this.sail.station(d); if (!st && !l && !B.pick && !this.stow()) st = B.use(d); const hit = i.take('use'); if (st) { this.hold = 0; if (i.take('drop') && this.bag.length && !this.p.locked) this.drop(); this.hud.prompt(st.txt, st.sub || '', st.k || 0, st.act); return; } const table = false; if (this.bag.length && !this.p.ship && this.atHome(p)) this.say('pell', 'Pell, on the far side of the fire, buys anything you find.');
    if (l) {
      const full = this.weight() + l.kg > this.p.cap; if (l.gold) sub = `${l.gold} gold, ${l.kg} kg`; if (full) { txt = `${l.name}. Too heavy.`; sub = i.touch ? 'Stow it on your ship or drop something.' : 'Stow it on your ship, or drop something with G.'; }
      else if (!l.isChest) { txt = E + l.name; act = 'Take'; if (hit) this.take(l); } else { txt = `${i.touch ? 'Hold' : 'Hold [E]'}  Open ${l.name.toLowerCase()}`; act = 'Hold'; if (i.down.use) { this.hold += d; if (this.hold >= 1.3) { this.hold = 0; this.crack(l); } } else this.hold = 0; }
    } else { this.hold = 0; if (table) { txt = `${E}Bank ${this.carried()} gold`; act = 'Bank'; if (hit) this.deposit(); } else { const q = this.stow(); if (q) { txt = q.txt; sub = q.sub; act = q.act; if (q.hold ? i.down.use : hit) { if (q.hold && (this.hk = (this.hk || 0) + d / .9) < 1) this.hold = this.hk * 1.3; else { this.hk = 0; i.down.use = 0; q.go(); } } else this.hk = 0; } else { const h = this.arms.quiver.prompt() || this.sail.wheel(); if (h) { txt = h.txt; act = h.act; if (hit) h.go(); } } } }
    if (i.take('drop') && this.bag.length) this.drop(); this.hud.prompt(txt, sub, this.hold / 1.3, act);
  }
  take(l) {
    this.crew?.act('take', l.id); l.grab(); this.s.play('coin' + (Math.random() * 3 | 0), .7, .92 + Math.random() * .16); this.look = null; if (RELICS[l.kind]) { this.more.curse.take(l.kind); return; } if (l.kind === 'key') { this.tale.tell('key'); return; }
    this.bag.push(l); this.p.kg = this.weight(); this.hud.gain(l.name); if (l.kind === 'crown') { this.hud.big('The Drowned Crown', 'Three thousand gold, and it is cold. Get it home.'); this.s.play('bell', .7); } if (this.weight() > 18) this.say('heavy', 'Gold is heavy. Every kilo slows you down.');
  }
  crack(l, other) {
    if (!other) this.crew?.act('crack', l.id);
    this.log.add('chest'); l.taken = true; this.look = null; this.s.at('chest', l.c, 1, 5); let k = 0, done = false; this.anims.push(d => { if (!l.taken) return false; k = Math.min(1, k + d / .9); const u = k - 1, e = 1 + 2.7 * u * u * u + 1.7 * u * u; l.lid = -1.9 * e; l.set(l.m); if (k > .85 && !done) { done = true; if (this.state === 'play') { l.fill(false); if (!other) { this.bag.push(l); this.p.kg = this.weight(); this.hud.gain(l.name); this.s.play('deposit', .5, 1.3); this.arms.open(l); } } else l.taken = false; } return k < 1; });
  }
  drop(item) {
    const l = item || this.bag.at(-1); this.bag = this.bag.filter(o => o !== l); l.dropped = true; if (l.fish) { this.p.kg = this.weight(); this.s.play('splash', .4); this.hud.say(`${l.name} goes back where it came from.`); return; } if (this.p.ship || this.p.swim) { l.show(false); this.p.kg = this.weight(); this.s.play('splash', .5); const q = this.p.cam.position, g = this.w.ground(q.x, q.z); if (g < -32) { this.hud.say(`${l.name} goes over the side. It is a long way down.`); return; } l.taken = false; l.lid = 0; l.set(at(q.x, g, q.z, this.p.yaw)); l.show(true); if (l.isChest) l.fill(true); this.crew?.act('put', l.id, l.m.elements.slice()); this.hud.say(`${l.name} sinks to the bottom.`); return; } const p = this.p.p, f = new V3(-Math.sin(this.p.yaw), 0, -Math.cos(this.p.yaw)), o = p.clone(); o.y += .9; const h = this.w.col.cast(o, f, 1.2), r = h ? Math.max(h.d - .3, 0) : .9, q = this.w.col.drop(o.addScaledVector(f, r)); l.taken = false; l.lid = 0; l.set(at(q.x, q.y, q.z, this.p.yaw)); l.show(true); if (l.isChest) l.fill(true); this.crew?.act('put', l.id, l.m.elements.slice()); this.p.kg = this.weight(); this.s.play('coin0', .4, .8);
  }
  deposit() { this.log.add('sold', this.carried()); this.crew?.act('gold', this.carried()); this.bank += this.carried(); this.bag = []; this.p.kg = 0; this.s.play('deposit', .8); this.hud.say(`${this.bank} gold in your purse.`); this.say('paid', 'At home, Hagan sells weapons, Nell sells ships, and Pell sells clothes.'); this.save(); }
  // ---- gold on the ship ----
  /** The ship is lying at your pier or at the port. */
  docked() { const O = this.sail, b = O.ship; return !b.sinking && b.speed < 2 && [O.bayPier, O.portPier].some(q => Math.hypot(q[0] - b.p.x, q[1] - b.p.z) < 78); }
  room() { return this.sail.stats.hold; }
  /** Standing at the pile amidships: put your sack down, or carry the lot ashore. */
  stow() {
    const p = this.p, O = this.sail, b = O.ship; if (p.ship !== b || p.locked) return null; const l = p.p.clone().applyMatrix4(b.I); if (Math.hypot(l.x, l.z + .5) > 2.35 || Math.abs(l.y - 4) > 1.2) return null; const C = this.cargo, i = this.i, E = i.touch ? '' : '[E]  ', H = i.touch ? 'Hold' : 'Hold [E]';
    if (this.bag.length) { const n = this.carried(), full = C.gold + n > this.room(); return { txt: full ? 'No room left on the pile' : `${E}Stack ${n} gold on the pile`, sub: `${C.gold} of ${this.room()} gold aboard${full ? '. Sail it home first.' : ''}`, act: full ? '' : 'Stack', go: () => { if (!full) { this.pile(n); this.save(); } } }; }
    if (!C.gold) return { txt: '', sub: 'Your gold goes here. Bring a full sack.', act: '', go: () => {} }; if (this.docked()) return { txt: `${H}  Carry ${C.gold} gold ashore`, sub: 'Everyone aboard gets a full share.', act: 'Hold', hold: true, go: () => this.unload() }; return { txt: '', sub: `${C.gold} of ${this.room()} gold aboard. It counts when it gets home.`, act: '', go: () => {} };
  }
  pile(n) { this.crew?.act('pile', n); this.bag = []; this.p.kg = 0; this.addCargo(n); this.s.play('deposit', .8); this.hud.gain(`${n} gold on the pile`); this.say('pile', 'It is not yours until you sail it home. If the ship goes down, the pile goes with it.'); }
  addCargo(n) { this.cargo.gold = Math.max(0, this.cargo.gold + n); this.cargo.n++; this.sail.heap?.(); }
  unload(from) { const n = Math.round(this.cargo.gold * this.more.band.cut); if (!n) return; if (!from) this.crew?.act('unload'); this.cargo = { gold: 0, n: 0 }; this.sail.heap?.(); this.bank += n; this.log.add('sold', n); this.s.play('deposit', 1); this.s.play('bell', .4); this.hud.big(`${n} gold`, `Home and dry. ${this.bank} in the purse.`); this.save(); }
  loseCargo() { const had = this.cargo.gold, kept = Math.floor(had / 2); if (had) this.hud.say(`Your crew saved ${kept} of the ${had} gold aboard.`); this.cargo = { gold: kept, n: 0 }; this.sail.heap?.(); if (had) this.save(); }
  /** Your ship went down under you. Nobody dies of it: the crew rows you home, sack and all. */
  async rescued() { const kg = this.p.kg; await this.hud.fade(1, 1.2); if (this.state === 'play') { this.wake(); this.p.kg = kg; this.hud.big('Fished out', 'Your crew rowed you home. A new ship is at the pier.'); } this.hud.fade(0, 1.6); }
  /** Something killed you. */
  drown(why) { if (this.more?.fair.ko()) return; this.more?.died(why); this.why = why; this.dry = !this.p.under && !this.p.swim; this.sail.leave(); this.p.ship = null; this.state = 'drown'; this.dt = 0; this.off = new V3(); this.rot = new V3(); this.p.active = false; this.s.play(this.dry ? 'groan' : 'drown', 1); this.s.bed('chase', 0); if (!this.dry) this.s.bed('roar', .5); this.hud.drown(this.dry); }
  afterDeath() { const lost = this.carried(), back = this.bag.filter(l => !l.loose).map(l => l.id); if (back.length) this.crew?.act('back', back); for (const l of this.bag) if (l.loose) l.show(false); else l.restore(); this.bag = []; this.s.bed('roar', 0); this.state = 'dead'; this.hud.dead(lost, this.why); }
}
