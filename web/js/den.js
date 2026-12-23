// The caves: where the hills stand, how the dead inside them behave, and the torches on the walls. The rock itself comes from tools/gen_den.py.
import * as T from 'three';
import { clamp, lerp, smooth } from './world.js';
import { onField } from './isles.js';
const V3 = T.Vector3, M4 = T.Matrix4;
/** Island, where the hill stands, how high its floor is, who sits in it. The last one is the king's. */
export const DENS = [
  { isle: "Widow's Crown", x: -762, z: -788, y: 12.4, boss: 'boss', name: 'Red Annick', hall: "The Widow's Cellar", guards: ['bone', 'rat'], court: ['rat', 'bone', 'rat'], help: 'rat' },
  { isle: 'Green Hell', x: -848, z: -1938, y: 5.4, boss: 'butcher', name: 'Butcher Crane', hall: 'The Larder', guards: ['bone', 'gun', 'bone'], court: ['brute', 'bone', 'bone'], help: 'bone' },
  { isle: "Parrot's Teeth", x: 1646, z: -760, y: 3.8, boss: 'gilded', name: 'Gilded Isaac', hall: 'The Counting House', guards: ['gun', 'gun'], court: ['gun', 'brute', 'gun'], help: 'gun' },
  { isle: 'Fort Dread', x: 1082, z: -1586, y: 21, boss: 'king', name: 'The Drowned King', hall: "The King's Hall", guards: ['brute', 'gun', 'rat'], court: ['brute', 'gun', 'gun', 'bone'], help: 'bone', gate: true } ];
export const REACH = 47;
const FOOT = 31, PATH = [[0, 36, 2.3], [0, 21, 2.2], [4.5, 15, 2.3], [6, 8, 2.8], [3, .5, 2.4], [1, -5, 2.6]], ROOM = [[6, 8, 6.2], [-1, -12, 12.8]], PIL = [[-8.0, -7.5, 1.25], [5.4, -6.4, 1.3], [6.8, -17.0, 1.35], [-8.6, -17.6, 1.3]];
const SCONCE = [[-1.95, 2.3, 24, 1, 0], [6.4, 2.4, 15.6, -.8, -.4], [.35, 2.5, 9.5, 1, 0], [11.6, 2.5, 6.4, -1, 0], [5.1, 2.4, .2, -1, 0], [-8.0, 2.7, -6.2, 0, 1], [5.4, 2.7, -5.1, 0, 1], [-13.2, 2.8, -12.5, 1, 0], [11.3, 2.8, -12, -1, 0], [6.8, 2.7, -15.6, 0, 1], [-8.6, 2.7, -16.2, 0, 1], [-1, 3.1, -24.0, 0, 1]];
const POST = [[[3.0, 6.4], [9.2, 9.6], [8.6, 4.6]], [[-6.5, -11.5], [5.2, -11.8], [-1.5, -7.2], [1.8, -17.5]]], SEAT = [-1, -18.6];

/** Levels the ground where a hill will stand. Runs before anything is planted. */
export function level(w) {
  for (const D of DENS) {
    let best = 0, bs = 1e9; for (let i = 0; i < 24; i++) { const a = i / 24 * 6.2832, g = r => w.ground(D.x + Math.sin(a) * r, D.z + Math.cos(a) * r), s = Math.abs(g(44) - D.y) + Math.abs(g(56) - D.y) * .7 + Math.abs(g(70) - D.y) * .25 + (g(56) < 1.5 ? 9 : 0); if (s < bs) { bs = s; best = a; } } D.yaw = best;
    for (const t of w.tiles) { const i0 = Math.max(0, Math.floor((D.x - REACH - t.x) / t.s)), i1 = Math.min(t.n - 1, Math.ceil((D.x + REACH - t.x) / t.s)), j0 = Math.max(0, Math.floor((D.z - REACH - t.z) / t.s)), j1 = Math.min(t.n - 1, Math.ceil((D.z + REACH - t.z) / t.s)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const q = Math.hypot(t.x + i * t.s - D.x, t.z + j * t.s - D.z), k = 1 - smooth(FOOT + 1, REACH, q); if (k > 0) t.h[j * t.n + i] = lerp(t.h[j * t.n + i], D.y, k); } }
    for (const s of Object.values(w.sites)) for (const p of s.dig || []) { const x = p[0] - D.x, z = p[1] - D.z, q = Math.hypot(x, z); if (q < FOOT + 5) { const k = (FOOT + 7) / (q || 1); p[0] = D.x + (q ? x : 1) * k; p[1] = D.z + z * k; } }
  }
}
/** True where a hill or the path to its mouth is, so nothing grows there. */
export const taken = (x, z, r = 0) => onField(x, z, r - 1) || DENS.some(D => { const X = x - D.x, Z = z - D.z, c = Math.cos(D.yaw), s = Math.sin(D.yaw), lx = X * c - Z * s, lz = X * s + Z * c; return Math.hypot(X, Z) < FOOT + r || (lz > 0 && lz < 50 && Math.abs(lx) < 4.5 + r); });

/** One group of the dead that wakes together: the guards, or the captain and his court. */
class Room {
  constructor(D, i) { this.D = D; this.i = i; this.awake = false; this.asleep = i === 1; this.up = false; this.idle = 0; }
  clear(x, z, r) { return this.D.clear(x, z, r); }
  has(q) { return this.D.has(q); }
  rouse() { if (this.awake) return; this.awake = true; this.idle = 0; if (this.i) this.D.stand_(); }
  fell(f) { this.D.fell(f); }
  reinforce(f) { this.D.reinforce(f); }
}

class Den {
  constructor(G, spec, i) {
    const w = G.w; Object.assign(this, spec, { G, w, i, foes: G.arms?.F }); this.M = new M4().makeTranslation(this.x, this.y, this.z).multiply(new M4().makeRotationY(this.yaw)); this.I = this.M.clone().invert(); this.c = new V3(this.x, this.y + 7, this.z); this.rooms = [new Room(this, 0), new Room(this, 1)]; this.back = 0; this.near = false;
    this.out = w.mesh('den_out', this.M, { solid: true, surf: 'rock' }); this.far = w.mesh('den_far', this.M, { cast: false }); w.pairs.push([this.out, this.far, this.c, 105]); for (let k = 0; k < 2; k++) w.culls.pop(); this.inn = w.mesh('den_in', this.M, { cast: false, solid: true, surf: 'rock' }); this.fl = w.mesh('den_floor', this.M, { cast: false }); this.parts = [this.inn, this.fl]; const put = (n, m, o = {}) => { const e = w.mesh(n, this.M.clone().multiply(m), { cast: false, ...o }); this.parts.push(e); return e; }, at = (x, y, z, a = 0, s = 1) => new M4().makeTranslation(x, y, z).multiply(new M4().makeRotationY(a)).multiply(new M4().makeScale(s, s, s));
    { const e = w.geo.h_tflame, c = e.g.boundingSphere.center.clone().applyMatrix4(e.deq); this.fl0 = new M4().makeTranslation(-c.x, -c.y, -c.z); } this.lamps = []; for (const [x, y, z, a, b] of SCONCE) { const L = Math.hypot(a, b), r = Math.atan2(a, b), n = this.wall(x, y, z, a / L, b / L); const f = new V3(n.x + a / L * .2, n.y + .19, n.z + b / L * .2); put('sconce', at(f.x, n.y, f.z, r)); put('h_tflame', at(f.x, f.y, f.z, 0, 1.3).multiply(this.fl0)); const p = f.clone().add(new V3(0, .22, 0)).applyMatrix4(this.M), l = { p, c: new V3(1, .50, .17).multiplyScalar(3.4), dark: true }; w.lights.push(l); this.lamps.push(l); }
    for (const [x, z, a, k] of [[-4.2, -21.6, 2.1, 1.7], [2.3, -22.0, 4, 1.8], [-6.6, -20.2, 1, 1.0], [4.9, -20.6, .4, 1.1]]) put('hoard', at(x, .02, z, a, k)); for (const [n, x, z, a, s] of [['barrel', 10.9, 5.2, 0, 1], ['barrel', 11.2, 9.6, 1, 1], ['crate', 1.6, 10.6, .5, 1], ['crate', 9.4, -13.6, .3, 1.1], ['barrel', 9.7, -10.4, 0, 1], ['crate', -11.6, -15.2, .9, 1], ['barrel', -11.4, -9.4, 0, 1]]) { put(n, at(x, .04, z, a, s), { swap: { plank: 'dry' }, solid: true }); } for (const [x, z, a] of [[-10.6, -17.6, 1], [9.6, -7.2, 2.4], [3.2, 4.4, .3]]) put('skeleton', at(x, .05, z, a)); put('throne', at(0, 0, 0), { solid: true });
    if (this.gate) { this.gm = put('den_gate', at(0, 0, 26.2)); this.gc = [26.2, 26.75].map(z => w.col.add('den_gate', this.M.clone().multiply(at(0, 0, z)), 'wood')); this.gp = new V3(0, 1.4, 26.8).applyMatrix4(this.M); }
    this.mouth = new V3(0, 0, 31).applyMatrix4(this.M); this.show(false);
  }
  /** Sets a torch on the rock, wherever the rock really is. */
  wall(x, y, z, a, b) { const o = new V3(x + a * 1.2, y, z + b * 1.2).applyMatrix4(this.M), d = new V3(-a, 0, -b).transformDirection(this.M), h = this.w.col.cast(o, d, 5, this.w.col.items.filter(i => i.n === 'den_in' && i.c.distanceTo(this.c) < 40)); return (h ? h.p.addScaledVector(d, -.05) : new V3(x, y, z).applyMatrix4(this.M)).applyMatrix4(this.I); }
  show(v) { this.vis = v; for (const o of this.parts) { o.visible = v; } }
  loc(q) { return new V3(q.x, q.y ?? this.y, q.z).applyMatrix4(this.I); }
  world(x, z) { return new V3(x, 0, z).applyMatrix4(this.M); }
  /** Free floor at least r from any wall or pillar. */
  clear(x, z, r = 0) { const l = this.loc({ x, z }); if (l.z > 24) return false; for (const [a, b, R] of PIL) if (Math.hypot(l.x - a, l.z - b) < R + r) return false; for (const [a, b, R] of ROOM) if (Math.hypot(l.x - a, l.z - b) < R - r) return true; for (let i = 1; i < PATH.length; i++) { const [ax, az, ar] = PATH[i - 1], [bx, bz, br] = PATH[i], X = bx - ax, Z = bz - az, t = clamp(((l.x - ax) * X + (l.z - az) * Z) / (X * X + Z * Z), 0, 1); if (Math.hypot(l.x - ax - X * t, l.z - az - Z * t) < lerp(ar, br, t) - r) return true; } return false; }
  has(q) { if (Math.abs(q.x - this.x) > 40 || Math.abs(q.z - this.z) > 40 || q.y < this.y - 2 || q.y > this.y + 10) return false; return this.clear(q.x, q.z, -.6); }
  /** How far in: 0 outside, 1 past the bend. */
  depth(q) { if (!this.has(q)) return 0; return 1 - smooth(16, 26, this.loc(q).z); }

  // ---- who is inside ----
  add(k, x, z, r, o = {}) { const p = this.world(x, z), to = this.world(r ? 1 : 4, r ? -2 : 16); return this.G.arms.F.add(k, p.x, this.y, p.z, Math.atan2(to.x - p.x, to.z - p.z), { den: this.rooms[r], post: [p.x, p.z], rise: r ? 0 : 1, seen: 0, ...o }); }
  fill() { this.full = true; const hard = this.G.crew?.on ? 1 + .35 * (this.G.crew.size() - 1) : 1; this.guards.forEach((k, i) => this.add(k, ...POST[0][i], 0)); this.court.forEach((k, i) => this.add(k, ...POST[1][i], 1)); const b = this.add(this.boss, ...SEAT, 1, { name: this.name, crown: this.boss === 'king' }); b.hp = b.max = Math.round(b.max * hard); }
  empty() { const F = this.G.arms.F; for (const f of F.l) if (f.den?.D === this) { F.drop(f); f.dead = true; } F.l = F.l.filter(f => f.den?.D !== this); this.full = false; for (const r of this.rooms) r.awake = false; }
  stand_() { this.G.s.play('horn', .55, .55); }
  reinforce(b) { for (let i = 0; i < 2 + (b.called > 1 ? 1 : 0); i++) { const a = Math.random() * 6.28, l = [SEAT[0] + Math.cos(a) * 6.5, -12.5 + Math.sin(a) * 6.5], p = this.world(...l); if (this.clear(p.x, p.z, .6)) this.add(this.help, ...l, 1, { rise: .02 }); } }
  fell(f) { if (f.boss !== true && f.k !== this.boss) return; for (const o of this.G.arms.F.l) if (o.den?.D === this && o !== f && o.hp > 0) this.G.arms.F.hurt(o.id, 14, 0, 0, 2, 0); this.G.tale.fell(this); }
  /** What he was sitting on. */
  spoils(l) { l.forEach((k, i) => { const a = -.9 + i / Math.max(l.length - 1, 1) * 1.8, p = this.world(SEAT[0] + Math.sin(a) * 5.2, SEAT[1] + 1.2 + Math.cos(a) * 3.6); this.G.sail.lay(k, p.x, this.y + .06, p.z); }); }

  tick(d, marks, host) {
    const q = this.G.p.p, D = Math.hypot(q.x - this.x, q.z - this.z), near = D < 62; if (near !== this.vis) this.show(near); if (this.gate) { const shut = !this.G.tale.s.gate; this.gm.visible = shut && near; for (const c of this.gc) c.on = shut; }
    if (!host) return; const any = marks.some(m => Math.hypot(m[1].x - this.x, m[1].z - this.z) < 80); this.back -= d; if (!any) { if (this.full) this.empty(); return; } if (!this.full && this.back <= 0) this.fill(); if (!this.full) return;
    const In = marks.filter(m => this.has(m[1])), z = In.map(m => this.loc(m[1]).z); if (!this.rooms[0].awake && z.some(z => z < 15)) this.rooms[0].rouse(); if (!this.rooms[1].awake && z.some(z => z < -3.5)) this.rooms[1].rouse();
    this.quiet = In.length ? 0 : (this.quiet || 0) + d; if (this.quiet > 7 && this.rooms.some(r => r.awake)) { this.quiet = 0; this.empty(); }
  }
}

export class Dens {
  constructor(G) { this.G = G; this.l = DENS.map((s, i) => new Den(G, s, i)); this.k = 0; }
  at(q) { return this.l.find(D => D.has(q)) || null; }
  tick(d) {
    const G = this.G, w = G.w, F = G.arms.F, host = !G.crew?.guest && G.state !== 'title', M = host ? F.marks() : []; if (G.state !== 'title') for (const D of this.l) D.tick(d, M, host); const D = G.state === 'title' ? null : this.at(G.p.cam.position), k = D ? D.depth(G.p.cam.position) : 0; this.k = lerp(this.k, k, 1 - Math.exp(-3 * d)); w.u.uDen.value = this.k < .004 ? 0 : this.k; if (D && this.k > .3 && this.in !== D) { this.in = D; G.hud.big(D.hall, D.isle); G.s.play('groan', .5, .7); } else if (!D && this.k < .05) this.in = null; return this.k;
  }
}
