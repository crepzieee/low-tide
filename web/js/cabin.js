// Your own ship below the rail: the magazine and the shot you carry up from it, the bed, and the cabin you furnish yourself.
// Everything is kept in the ship's own space, so it sails with her. The captain's game keeps the count of the shot.
import * as T from 'three';
import { clamp } from './world.js';
import { DK, GUNS } from './brig.js';
const V3 = T.Vector3, M4 = T.Matrix4, at = (x, y, z, a = 0) => new M4().makeTranslation(x, y, z).multiply(new M4().makeRotationY(a)), r2 = v => Math.round(v * 100) / 100, num = v => Number.isFinite(v) ? v : 0;
export const FULL = 6, ARM = 8, HOLD = 75, BUNK = [2.35, -15], MATSH = { plank: 'shipw', paint: 'shipp', gold: 'gilt' };
const HD = 1.5, F0 = -16.1, F1 = -8.35, RACKS = [];
{ for (const s of [-1, 1]) for (let k = 0; k < 3; k++) for (let i = 0; i < 10; i++) RACKS.push([s * (2.55 + .1 * k), 1.93 + k * .5, -12.35 + i * .455]); for (let i = 0; i < 3; i++) for (let j = 0; j < 5; j++) RACKS.push([-.25 + i * .25, 1.85, -10.8 + j * .25]); }
// name, model, cost, room it takes on the floor (0 lies flat, -1 hangs on a wall), what it is
export const DECOR = { rug: ['Red rug', 'd_rug', { f: 8 }, 0, ''], rug2: ['Blue rug', 'd_rug2', { f: 8 }, 0, ''], chair: ['Armchair', 'd_chair', { w: 6, f: 3 }, .42, ''], desk: ['Writing desk', 'd_desk', { w: 10 }, .62, ''], shelf: ['Bookshelf', 'd_shelf', { w: 12 }, .45, ''], globe: ['Globe', 'd_globe', { w: 4, s: 3 }, .32, ''], candle: ['Candle stand', 'd_candle', { s: 3, f: 2 }, .24, 'Gives light.'], rack: ['Rack of blades', 'd_rack', { w: 8, s: 2 }, .48, ''], cask: ['Rum cask', 'd_cask', { w: 8 }, .42, ''], plant: ['Potted palm', 'd_plant', { f: 5, s: 2 }, .28, ''], store: ['Sea chest', 'chest', { w: 6, s: 2 }, .48, 'Keeps wood, stone, fibre and fruit aboard.'], jaw: ['Shark jaw', 'd_jaw', { w: 4 }, -1, 'For the wall.'], map: ['Framed chart', 'd_map', { w: 3, f: 4 }, -1, 'For the wall.'], banner: ['Skull banner', 'd_banner', { f: 7 }, -1, 'For the wall.'] };

export class Cabin {
  constructor(O) {
    Object.assign(this, { O, w: O.w, b: O.ship, B: O.craft, p: O.p, G: O.G, hud: O.hud, s: O.s, i: O.i, hold: 45, g: GUNS.map(() => FULL), carry: 0, room: [], pick: '', rot: 0, c: { w: 0, s: 0, f: 0, r: 0 }, id: 'ship' }); const w = this.w, b = this.b;
    this.bone = this.inst(RACKS.length); this.deck = this.inst(GUNS.length * FULL); GUNS.forEach(([s, z], i) => { const x = s * (b.half(z) - .55), Z = z + 1.0; (this.garl ||= []).push(this.part('d_garland', at(x, DK, Z))); for (let k = 0; k < FULL; k++) this.deck.at.push([x + (k % 2 ? .065 : -.065), DK + .13, Z - .28 + (k >> 1) * .28]); }); this.bone.at = RACKS;
    this.fp = w.mesh('ball', new M4(), { parent: O.p.cam, cast: false }); this.fp.visible = false; this.fp.frustumCulled = false; this.prev = null; this.draw();
  }
  get crew() { return this.G.crew; } get guest() { return !!this.crew?.guest; }
  part(n, m) { const e = this.w.geo[n], mats = e.names.map(k => this.w.shipMat(n.startsWith('chest') ? k === 'plank' ? 'dry' : k : MATSH[k] || k, this.b)); return this.w.mesh(n, m, { parent: this.b.g, cast: false, mats: mats.length > 1 ? mats : mats[0] }); }
  inst(n) { const e = this.w.geo.ball, o = new T.InstancedMesh(e.g, this.w.shipMat(e.names[0], this.b), n); o.matrixAutoUpdate = false; o.frustumCulled = false; this.b.g.add(o); return { o, at: [] }; }
  /** Every ball you see is a ball you have. */
  /** Fewer cannons, fewer racks of shot beside them. */
  spare(b) { this.garl.forEach((o, i) => { const [s, z] = GUNS[i], x = s * (b.half(z) - .55); o.visible = !b.guns[i].off; o.matrix.multiplyMatrices(at(x, DK, z + 1), this.w.geo.d_garland.deq); o.matrixWorldNeedsUpdate = true; for (let k = 0; k < FULL; k++) this.deck.at[i * FULL + k][0] = x + (k % 2 ? .065 : -.065); }); this.draw(); }
  draw() { const e = this.w.geo.ball.deq, M = new M4(), S = .78, put = (I, k, [x, y, z]) => I.o.setMatrixAt(k, M.makeTranslation(x, y, z).multiply(new M4().makeScale(S, S, S)).multiply(e)); let n = 0; for (; n < Math.min(this.hold, RACKS.length); n++) put(this.bone, n, RACKS[n]); this.bone.o.count = n; n = 0; this.g.forEach((c, i) => { if (this.b.guns[i].off) return; for (let k = 0; k < Math.min(c, FULL); k++) put(this.deck, n++, this.deck.at[i * FULL + k]); }); this.deck.o.count = n; this.bone.o.instanceMatrix.needsUpdate = this.deck.o.instanceMatrix.needsUpdate = true; }
  // ---- shot ----
  say() { this.draw(); if (!this.guest) this.crew?.act('mag', this.hold, this.g); }
  left(i) { return this.g[i]; }
  spend(i) { if (this.g[i] <= 0) return false; this.g[i]--; this.say(); return true; }
  take(n) { const k = clamp(n | 0, -30, Math.min(ARM, this.hold)); this.hold = clamp(this.hold - k, 0, 999); this.say(); return k; }
  load(i, n) { const k = clamp(Math.min(n | 0, FULL - this.g[i]), 0, FULL); this.g[i] += k; this.say(); return k; }
  gain(n) { this.hold = Math.min(200, this.hold + n); this.say(); }
  /** A new ship comes with something in the racks, so nobody is ever stuck without a shot. */
  refit() { this.carry = 0; this.g = GUNS.map(() => FULL); this.hold = Math.max(this.hold, 30); this.say(); }
  // ---- the room ----
  inRoom(l = this.local()) { return this.p.ship === this.b && l.z < F1 + .7 && l.z > -16.9 && l.y > DK - .3 && l.y < DK + 1.6; }
  local() { return this.p.p.clone().applyMatrix4(this.b.I); }
  can(k) { for (const m in DECOR[k][2]) if (this.B.mats[m] + this.c[m] < DECOR[k][2][m]) return false; return true; }
  open() { if (this.pick) return this.stop(); if (!this.inRoom()) return this.hud.say('Go into your cabin to furnish it, or ashore to build.'); this.hud.furnish(this); }
  choose(k) { this.stop(); this.pick = k; this.rot = 0; const e = this.w.geo[DECOR[k][1]]; this.prev = new T.Mesh(e.g, this.B.go); this.prev.matrixAutoUpdate = false; this.prev.renderOrder = 61; this.prev.frustumCulled = false; this.b.g.add(this.prev); this.G.say('furnish', this.i.touch ? 'Tap Use to set it down.' : 'Left click sets it down. R turns it, B puts it away.'); }
  stop() { this.pick = ''; this.prev?.removeFromParent(); this.prev = null; }
  /** Where it would go: on the floor under the crosshair, or flat against the nearest wall you look at. */
  spot(k) {
    const I = this.b.I, c = this.p.cam, e = c.position.clone().applyMatrix4(I), f = new V3(0, 0, -1).applyQuaternion(c.quaternion).transformDirection(I), R = DECOR[k][3], a0 = this.rot * Math.PI / 8;
    if (R < 0) { let t = 9, a = 0; for (const s of [-1, 1]) { const x = s * (this.b.half(e.z + f.z * 2) - .34), q = (x - e.x) / f.x; if (q > .2 && q < t) { t = q; a = -s * Math.PI / 2; } } { const q = (-7.76 - e.z) / f.z; if (q > .2 && q < t) { t = q; a = Math.PI; } } const x = e.x + f.x * t, z = e.z + f.z * t, y = clamp(e.y + f.y * t, DK + 1.2, DK + 1.75); let why = t > 5 ? 'Look at a wall' : z < -16.2 ? 'Not over the windows' : a === Math.PI && Math.abs(x) < 1.5 ? 'That is the door' : ''; if (this.room.some(q => DECOR[q.k][3] < 0 && Math.hypot(q.x - x, q.z - z) < 1.05)) why = 'Something already hangs there'; return { k, x, y, z, a, why }; }
    let t = f.y < -.05 ? (DK - e.y) / f.y : 3.2; t = clamp(t, .5, 4.2); const z = clamp(e.z + f.z * t, F0 + Math.max(R, .5), F1 - Math.max(R, .3)), W = this.b.half(z) - .45 - (R || .55), x = clamp(e.x + f.x * t, -W, W), near = (X, Z, w, h) => Math.abs(x - X) < w + R && Math.abs(z - Z) < h + R; let why = ''; if (R && near(BUNK[0], BUNK[1], .55, 1.05)) why = 'The bed is there'; else if (R && near(-1.4, -12.6, .62, .95)) why = 'The chart table is there'; else if (R && z > -9.4 && Math.abs(x) < .6 + R) why = 'That would block the door'; else if (R && this.room.some(q => DECOR[q.k][3] > 0 && Math.hypot(q.x - x, q.z - z) < R + DECOR[q.k][3] - .06)) why = 'Something is already standing there';
    return { k, x, y: DK + (R ? .012 : this.room.filter(q => DECOR[q.k][3] === 0).length * .004 + .012), z, a: a0, why };
  }
  put(r, quiet) { if (!r || !DECOR[r.k] || this.room.length >= 40 || ![r.x, r.y, r.z, r.a].every(Number.isFinite) || this.room.some(q => q.id === r.id)) return; const D = DECOR[r.k], m = at(r.x, r.y, r.z, r.a), q = { id: r.id, k: r.k, x: r.x, y: r.y, z: r.z, a: r.a, o: [this.part(D[1], m)] }; if (r.k === 'store') q.o.push(this.part('chest_lid', m.clone().multiply(at(0, .42, -.29)))); if (r.k === 'candle') { q.l = { p: new V3(), c: new V3(1, .62, .28).multiplyScalar(1.5) }; this.w.lights.push(q.l); } this.room.push(q); if (!quiet) this.s.play('step_wood2', .7, .8); }
  drop(id) { const i = this.room.findIndex(q => q.id === id); if (i < 0) return null; const [q] = this.room.splice(i, 1); for (const o of q.o) o.removeFromParent(); if (q.l) this.w.lights.splice(this.w.lights.indexOf(q.l), 1); return q; }
  /** The thing under the crosshair. */
  look() { const I = this.b.I, c = this.p.cam, e = c.position.clone().applyMatrix4(I), f = new V3(0, 0, -1).applyQuaternion(c.quaternion).transformDirection(I); let b = null, bs = .90; for (const q of this.room) { const R = DECOR[q.k][3], v = new V3(q.x, q.y + (R > 0 ? .5 : 0), q.z).sub(e), D = v.length(); if (D > 3.2) continue; const a = v.dot(f) / D - (R === 0 ? .03 : 0); if (a > bs) { bs = a; b = q; } } return b; }
  sync() { this.crew?.act('stock', 'ship', this.c); }
  /** What E does aboard, apart from the wheel and the guns. */
  station(near, l) {
    const i = this.i, hit = i.hits.use, E = i.touch ? '' : '[E]  ', B = this.B, eat = () => { i.hits.use = 0; };
    if (this.pick) { const k = this.pick, D = DECOR[k]; if (!this.inRoom(l)) { this.stop(); return null; } const r = this.spot(k); this.prev.material = r.why ? B.gb : B.go; this.prev.matrix.multiplyMatrices(at(r.x, r.y, r.z, r.a), this.w.geo[D[1]].deq); this.prev.matrixWorldNeedsUpdate = true; if (this.click || (i.touch && hit)) { eat(); if (r.why) this.hud.say(r.why + '.'); else if (!this.can(k)) this.hud.say('You are short of ' + Object.entries(D[2]).filter(([m, n]) => B.mats[m] + this.c[m] < n).map(([m]) => ({ w: 'wood', s: 'stone', f: 'fibre' })[m]).join(' and ') + '.'); else { for (const m in D[2]) { const t = Math.min(B.mats[m], D[2][m]); B.mats[m] -= t; this.c[m] -= D[2][m] - t; } const q = { id: Math.random().toString(36).slice(2, 9), k, x: r2(r.x), y: r2(r.y * 10) / 10, z: r2(r.z), a: r2(r.a) }; this.put(q); this.crew?.act('dput', q); this.sync(); this.G.save(); if (!this.can(k)) this.stop(); } } return { txt: r.why || D[0], sub: r.why ? '' : 'Click to place, R turns, B stops.', act: 'Place' }; }
    if (near(0, HD, -10.2, 2.1)) { if (this.carry) { if (hit) { eat(); const n = this.carry; this.carry = 0; if (this.guest) this.crew.act('mtake', -n); else this.take(-n); this.s.play('step_rock1', .7, .7); } return { txt: E + 'Put the shot back', sub: `${this.hold} in the magazine`, act: 'Put back' }; } if (hit) { eat(); if (this.hold > 0) { const n = Math.min(ARM, this.hold); this.carry = n; if (this.guest) this.crew.act('mtake', n); else this.take(n); this.s.play('clang', .35, .5); this.G.say('shot', 'Carry it up and load the guns that are empty.'); } } return this.hold > 0 ? { txt: E + `Pick up ${Math.min(ARM, this.hold)} cannonballs`, sub: `${this.hold} in the magazine`, act: 'Take' } : { txt: 'The racks are empty', sub: 'Silas sells shot at Port Mercy. Haunted ships carry it too.', act: '' }; }
    if (near(BUNK[0] - .7, DK, BUNK[1], 1.5) && l.x > .2) { const night = B.canSleep(); if (hit) { eat(); const q = new V3(1.3, DK, BUNK[1]).applyMatrix4(this.b.M); B.lie({ id: 'ship', x: q.x, y: q.y, z: q.z }); } return { txt: E + (night ? 'Sleep until morning' : B.bed === 'ship' ? 'Your bed' : 'Make this your bed'), sub: night ? '' : B.bed === 'ship' ? 'You wake here if you die.' : 'You can sleep once the sun is low.', act: night ? 'Sleep' : 'Bed' }; }
    if (this.inRoom(l)) { const q = this.look(); if (q && i.hits.drop) { i.hits.drop = 0; if (q.k === 'store' && Object.values(this.c).some(v => v) && this.room.filter(o => o.k === 'store').length < 2) { this.hud.say('Empty it first.'); return null; } this.drop(q.id); this.crew?.act('ddel', q.id); for (const m in DECOR[q.k][2]) B.mats[m] = Math.min({ w: 60, s: 40, f: 40 }[m], B.mats[m] + DECOR[q.k][2][m]); this.s.play('smash', .4, 1.3); this.G.save(); return null; } if (q?.k === 'store') { if (hit) { eat(); this.hud.store({ mats: B.mats, sync: () => this.sync() }, this); } return { txt: E + 'Open the sea chest', sub: i.touch ? '' : 'G takes it away.', act: 'Open' }; } if (q) return { txt: DECOR[q.k][0], sub: i.touch ? '' : 'G takes it away. B for more.', act: '' }; this.G.say('room', i.touch ? 'This cabin is yours. Open Build to furnish it.' : 'This cabin is yours. Press B to furnish it.'); }
    return null;
  }
  /** At a gun with shot in your arms. */
  gun(k) { if (!this.carry || this.g[k] >= FULL) return null; const i = this.i; if (i.hits.use) { i.hits.use = 0; const n = Math.min(this.carry, FULL - this.g[k]); this.carry -= n; if (this.guest) { this.g[k] += n; this.draw(); this.crew.act('mload', k, n); } else this.load(k, n); this.s.play('clang', .4, .55); this.G.save(); } return { txt: (i.touch ? '' : '[E]  ') + 'Load this gun', sub: `${this.g[k]} of ${FULL} in the garland, ${this.carry} in your arms`, act: 'Load' }; }
  /** Before weapons, so a click sets a chair down instead of swinging a sword. */
  early() { const i = this.i; this.click = !!this.pick && !!i.hits.fire; if (this.pick) { i.hits.fire = 0; if (i.hits.turn) { i.hits.turn = 0; this.rot = (this.rot + 1) % 16; this.s.play('step_wood1', .3, 1.5); } if (this.p.ship !== this.b || this.G.state !== 'play') this.stop(); } }
  tick() {
    const p = this.p, b = this.b, D = p.cam.position.distanceTo(b.p), near = D < 24; if (near !== this.nr) { this.nr = near; for (const q of this.room) for (const o of q.o) o.visible = near; } this.deck.o.visible = D < 60; { const c = near && p.cam.position.clone().applyMatrix4(b.I), below = near && (c.y < DK || (c.y < DK + 3 && Math.hypot(c.x + 1.5, c.z - 5.1) < 5)); b.holdM.visible = this.bone.o.visible = !!below; }
    if (this.carry && (p.swim || p.boat || this.G.state !== 'play')) { if (this.G.state === 'play') this.hud.say('The shot goes straight to the bottom.'); this.carry = 0; } this.fp.visible = this.carry > 0 && !p.gun && !p.helm; if (this.fp.visible) { this.fp.matrix.multiplyMatrices(new M4().makeTranslation(.25 - p.swx * .5, -.31 + p.swy * .4 - Math.abs(Math.sin(p.bob)) * .012, -.62).multiply(new M4().makeScale(.62, .62, .62)), this.w.geo.ball.deq); this.fp.matrixWorldNeedsUpdate = true; }
    for (const q of this.room) if (q.l) q.l.p.set(q.x, q.y + 1.5, q.z).applyMatrix4(b.M);
    if (p.ship === b && !p.locked && near) { const l = this.local(); if (l.y > DK - .3 && l.y < DK + 1 && l.z < F1 + 1) { let m = false; for (const q of this.room) { const R = DECOR[q.k][3]; if (R <= 0) continue; const x = l.x - q.x, z = l.z - q.z, d = Math.hypot(x, z), r = R * .86 + .24; if (d < r && d > .001) { l.x = q.x + x / d * r; l.z = q.z + z / d * r; m = true; } } if (m) { l.x = clamp(l.x, -b.half(l.z) + .5, b.half(l.z) - .5); p.p.copy(l.applyMatrix4(b.M)); } } }
  }
  dump() { return { hold: this.hold, g: [...this.g], c: { ...this.c }, room: this.room.map(({ id, k, x, y, z, a }) => ({ id, k, x, y, z, a })) }; }
  load_(s) { this.stop(); this.carry = 0; for (const q of [...this.room]) this.drop(q.id); this.hold = clamp(num(s?.hold ?? 45) | 0, 0, 200); this.g = GUNS.map((_, i) => clamp(num(s?.g?.[i] ?? FULL) | 0, 0, FULL)); for (const m in this.c) this.c[m] = clamp(num(s?.c?.[m]) | 0, 0, 400); for (const r of (Array.isArray(s?.room) ? s.room : []).slice(0, 40)) this.put(r, true); this.nr = null; this.draw(); }
  /** What the others did. Returns null when it is not about this. */
  play(k, a) {
    switch (k) {
      case 'mag': if (this.guest) { this.hold = clamp(num(a[0]) | 0, 0, 200); this.g = GUNS.map((_, i) => clamp(num(a[1]?.[i]) | 0, 0, FULL)); this.draw(); } return false; case 'mtake': if (!this.guest) this.take(num(a[0])); return false; case 'mload': if (!this.guest && GUNS[a[0]]) this.load(a[0], num(a[1])); return false;
      case 'dput': this.put(a[0]); this.nr = null; return true; case 'ddel': this.drop(a[0]); return true; case 'stock': if (a[0] !== 'ship') return null; for (const m in this.c) this.c[m] = clamp(num(a[1]?.[m]) | 0, 0, 400); return true;
    } return null;
  }
}
