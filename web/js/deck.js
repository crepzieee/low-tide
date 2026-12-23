// Fighting on ships. Where feet can go on each hull, the living and the dead who sail against you, and what happens when their captain falls.
import * as T from 'three';
import { clamp } from './world.js';
import { DK, QD, RIGS, GUNS } from './brig.js';
import { KIND } from './foes.js';
const V3 = T.Vector3, DOWN = new V3(0, -1, 0), C = .45, NX = 24, NZ = 78, GRID = {}, pick = a => a[Math.random() * a.length | 0];
/** Heights of every spot on a hull's deck that can be walked to, half a metre apart. NaN where there is a mast, a gun, a hatch or the sea. */
function survey(w, kind) {
  if (GRID[kind]) return GRID[kind]; const t = w.col.tree(kind + '_plank'), h = new Float32Array(NX * NZ).fill(NaN), raw = h.slice(), ray = new T.Ray(new V3(), DOWN); for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const x = (i + .5 - NX / 2) * C, z = (j + .5 - NZ / 2) * C; ray.origin.set(x, QD + 1.9, z); const q = t.raycastFirst(ray, T.DoubleSide); if (!q) continue; const y = QD + 1.9 - q.distance; if (y < DK - .5 || y > QD + .4 || RIGS[kind].masts.some(m => Math.hypot(x, z - m) < .75) || Math.hypot(x, z - 13) < .95 || GUNS.some(([s, m]) => Math.abs(z - m) < .75 && s * x > 2.2) || Math.hypot(x, z + 10) < .8) continue; raw[j * NX + i] = y; }
  const at = (x, z) => Math.round(z / C + NZ / 2 - .5) * NX + Math.round(x / C + NX / 2 - .5), q = [at(1.6, 3)]; for (const s of q) if (Number.isNaN(raw[s])) { const n = [at(2, 6), at(-1.6, 3), at(1.6, 1), at(-2, 6)].find(k => !Number.isNaN(raw[k])); q[0] = n ?? s; } h[q[0]] = raw[q[0]]; for (let n = 0; n < q.length; n++) { const a = q[n], x = a % NX; for (const b of [a - 1, a + 1, a - NX, a + NX]) if (b >= 0 && b < NX * NZ && Math.abs(b % NX - x) < 2 && Number.isNaN(h[b]) && Math.abs(raw[b] - raw[a]) < .62) { h[b] = raw[b]; q.push(b); } } return GRID[kind] = { h, n: q.length };
}
/** One ship's deck, in the shape foes.js expects of a place somebody guards. */
export class Deck {
  constructor(M, ship) { this.M = M; this.ship = ship; this.awake = true; this.asleep = false; this.f = null; this.ft = 0; }
  get g() { return survey(this.M.w, this.ship.kind); }
  loc(x, z, y) { const b = this.ship; return new V3(x, y ?? b.y + 4.4 * b.S, z).applyMatrix4(b.I); }
  cell(l) { const i = Math.floor(l.x / C + NX / 2), j = Math.floor(l.z / C + NZ / 2); return i < 0 || j < 0 || i >= NX || j >= NZ ? -1 : j * NX + i; }
  high(l) { const k = this.cell(l); return k < 0 ? NaN : this.g.h[k]; }
  clear(x, z) { return !Number.isNaN(this.high(this.loc(x, z))); }
  y(x, z) { const l = this.loc(x, z), h = this.high(l); l.y = Number.isNaN(h) ? DK : h; return l.applyMatrix4(this.ship.M).y; }
  has(q) { const b = this.ship; if (b.on === false || q.distanceToSquared?.(b.p) > 1600) return false; const l = this.loc(q.x, q.z, q.y); return Math.abs(l.z) < 17.4 && Math.abs(l.x) < b.half(l.z) + .3 && l.y > DK - .8 && l.y < QD + 3; }
  /** Free spot near local x, z. */
  spot(x, z) { const h = this.g.h; let b = null, bd = 1e9; for (let k = 0; k < h.length; k++) if (!Number.isNaN(h[k])) { const X = (k % NX + .5 - NX / 2) * C, Z = ((k / NX | 0) + .5 - NZ / 2) * C, D = (X - x) ** 2 + (Z - z) ** 2; if (D < bd) { bd = D; b = [X, h[k], Z]; } } return b || [0, DK, 3]; }
  /** Which way round the masts and up the stairs to `q`. */
  lead(f, q, d) {
    const h = this.g.h, w = this.M.w; if (!this.f || (this.ft < w.time - .4) || this.ft > w.time) { this.ft = w.time; const l = this.loc(q.x, q.z, q.y); let s = this.cell(l); if (s < 0 || Number.isNaN(h[s])) s = this.cell(new V3(...this.spot(l.x, l.z))); const F = this.f = new Int16Array(NX * NZ).fill(-1), Q = [s]; F[s] = 0; for (let n = 0; n < Q.length; n++) { const a = Q[n]; for (const b of [a - 1, a + 1, a - NX, a + NX]) if (F[b] === -1 && !Number.isNaN(h[b]) && Math.abs(h[b] - h[a]) < .62) { F[b] = F[a] + 1; Q.push(b); } } }
    const l = this.loc(f.x, f.z, f.y), k = this.cell(l), F = this.f; if (k < 0 || !(F[k] > 2)) return null; let b = k; for (let n = 0; n < 3; n++) { let m = b; for (const e of [b - 1, b + 1, b - NX, b + NX, b - NX - 1, b - NX + 1, b + NX - 1, b + NX + 1]) if (F[e] >= 0 && F[e] < F[m]) m = e; b = m; } const t = new V3((b % NX + .5 - NX / 2) * C, l.y, ((b / NX | 0) + .5 - NZ / 2) * C).applyMatrix4(this.ship.M); return Math.atan2(t.x - f.x, t.z - f.z);
  }
  rouse() {}
  /** The captain calls and more of them come up over the side. */
  reinforce(f) { const M = this.M; if (M.G.arms.guest || M.on(this).length > 6) return; for (let i = 0; i < 2; i++) { const s = i ? -1 : 1, z = -2 + Math.random() * 10, q = M.put(this, i ? 'rat' : 'bone', s * (this.ship.half(z) - 1.3), z, { rise: .1, seen: 3 }); M.O.fx.burst(new V3(q.x, q.y + .4, q.z), 12, 2, 4, .9, .3, 1.2, 0, 9, .8); } void f; }
  fell(f) { this.M.fell(this, f); }
}
/** Who sails with each kind of ship: hands, captain, his name. */
const CREWS = [
  { l: ['bone', 'rat', 'gun', 'bone'], cap: 'drowned', name: 'The drowned captain' }, { l: ['tar', 'tar', 'shot', 'tar'], cap: 'skipper', name: 'Red Bastian' }, { l: ['hand', 'hand', 'tarry', 'hand'], cap: 'purser', name: 'Master Poole' }, { l: ['bone', 'brute', 'gun', 'rat', 'bone'], cap: 'drowned', name: 'The Crowned Corpse' },
  { l: ['marine', 'fusil', 'marine', 'marine', 'fusil'], cap: 'officer', name: 'Lieutenant Graves' }, { l: ['marine', 'fusil', 'marine', 'fusil', 'marine'], cap: 'thorne', name: 'Commodore Thorne' } ];
/** The green ships, in the order of their names: hands, captain, what he says when you come aboard. */
export const GHOSTS = [
  { l: ['bone', 'ice', 'gun', 'bone', 'rat'], cap: 'gwidow', say: 'Seventy years a widow, and every one of them cold. Keep moving when the frost runs out along the deck.' },
  { l: ['bone', 'fire', 'gun', 'rat', 'bone'], cap: 'gstar', say: 'He burned her to the waterline himself. Watch the planks: where they glow, do not stand.' },
  { l: ['brute', 'bone', 'gun', 'bone', 'rat'], cap: 'gregret', say: 'Slow, and as heavy as an anchor. He calls the drowned up over the side.' },
  { l: ['bone', 'venom', 'gun', 'zombie', 'rat'], cap: 'glantern', say: 'He is never where you left him. Turn round when he goes out.' },
  { l: ['gun', 'bone', 'gun', 'bone', 'rat'], cap: 'gallow', say: 'The best sword that ever drowned. Guard first, then answer.' }], QUEEN = { l: ['bone', 'brute', 'gun', 'ice', 'fire', 'rat'], cap: 'gcrown', say: 'Three masts, one crown, and no intention of giving up either.' };
export const boss = g => g.R?.dead ? g.role === 3 ? QUEEN : GHOSTS[(g.hn | 0) % GHOSTS.length] : null;
const POSTS = [[2.0, 3.0], [-2.0, 6.0], [2.2, 9.0], [-2.2, .2], [1.8, -3.4], [-1.9, -2.6]];

export class Boarding {
  constructor(G) { Object.assign(this, { G, w: G.w, O: G.sail, F: G.arms.F, p: G.p, s: G.s, hud: G.hud }); this.own = new Deck(this, G.sail.ship); this.foe = new Deck(this, G.sail.ghost); this.t = 0; }
  get crew() { return this.G.crew; }
  of(b) { return b === this.O.ship ? this.own : b === this.O.ghost ? this.foe : null; }
  on(D) { return this.F.l.filter(f => f.den === D && f.hp > 0); }
  put(D, k, x, z, o = {}) { const [X, y, Z] = D.spot(x, z), q = new V3(X, y, Z).applyMatrix4(D.ship.M); return this.F.add(k, q.x, q.y, q.z, D.ship.yaw + (o.turn ?? Math.random() * 6), { den: D, rise: KIND[k].live ? 1 : 0, seen: 0, ...o }); }
  clear(D) { const F = this.F; for (const f of F.l) if (f.den === D) { F.drop(f); f.dead = true; } F.l = F.l.filter(f => f.den !== D); }
  /** Puts her people on deck once she is near enough to see them. */
  man() { if (!this.O.w.geo[this.O.ghost.kind + '_plank']) return; const g = this.O.ghost, X = boss(g), C = X ? { ...X, name: KIND[X.cap].name } : CREWS[g.role | 0] || CREWS[0]; g.manned = true; g.free = false; this.clear(this.foe); const hard = this.crew?.on ? this.crew.size() - 1 : 0, l = g.hulk ? C.l.slice(0, 2) : C.l; l.forEach((k, i) => this.put(this.foe, k, ...POSTS[i])); for (let i = 0; i < hard; i++) this.put(this.foe, pick(C.l), 0, 6 + i); const L = this.G.more.law, c = this.put(this.foe, C.cap, 0, -4.6, { name: g.role === 5 ? L.title() : C.name, cap: true, turn: 0 }); if (g.role === 5) c.hp = c.max = 46 + 16 * Math.min(L.nem.n, 4); if (hard) c.hp = c.max = Math.round(c.max * (1 + .3 * hard)); }
  /** A few of them come over your rail. */
  boarders(n, k) { const D = this.own; if (D.ship.sinking || this.on(D).length > 5) return 0; let m = 0; for (let i = 0; i < n; i++) { const s = Math.random() < .5 ? -1 : 1, z = -4 + Math.random() * 14, f = this.put(D, Array.isArray(k) ? pick(k) : k, s * (D.ship.half(z) - 1.2), z, { rise: KIND[Array.isArray(k) ? k[0] : k].live ? .4 : 0 }); f.guest_ = 1; const q = new V3(f.x, f.y + .5, f.z); this.O.fx.burst(q, 10, 2, 4, .9, .3, 1.2, 0, 9, .8); m++; } return m; }
  /** Somebody aboard died. When it is the captain, the rest have had enough. */
  fell(D, f) {
    const g = this.O.ghost; if (D !== this.foe || !f.cap) return; g.free = true; for (const q of this.on(D)) { q.sink = true; q.quit = true; } this.G.log.add('boarded'); this.crew?.act('fx', 'won', 0, 0, 0); this.struck(); if (g.role === 5) this.G.more.law.beaten('board', f); if (this.G.more.band) this.G.more.band.cheer('foe'); if (g.hp > 0 && !g.hulk) { g.hp = 0; g.hulk = this.w.time + .001; this.crew?.act('ghostdown', 1); this.O.ghostDown(true); this.O.strew(); } else g.hulk = Math.max(g.hulk, this.w.time - 30);
  }
  struck() { this.s.play('bell', .8); setTimeout(() => this.G.state === 'play' && this.hud.big('She is yours', this.G.more.fleet.full() ? 'Your yard is full, so strip her and let her go.' : 'Hold E at her wheel to keep her. Or strip her and let her sink.'), 500); }
  tick(d) {
    if (this.G.arms.guest) return; const O = this.O, g = O.ghost, b = O.ship, F = this.F; if (!g.on || g.sinking > 3) { if (g.manned) { g.manned = false; this.clear(this.foe); } } else if (!g.manned && !g.sinking && g.p.distanceTo(this.p.p) < 130) this.man(); if (b.sinking) this.clear(this.own);
    if (g.on && g.manned && !g.met && this.p.ship === g && g.hp > 0) { g.met = true; const X = boss(g); if (X) { this.hud.big(KIND[X.cap].name, X.say); this.s.play('horn', .6, .5); this.s.play('groan', .7, .6); } }
    // while anybody is over there fighting, neither ship goes anywhere
    const M = F.marks(), over = g.on && !g.sinking && M.some(m => m[4] === g); g.held = over && !g.hulk; if (over) { b.sail = 0; if (!g.hulk) { g.speed *= Math.exp(-1.4 * d); } }
    for (const D of [this.own, this.foe]) for (const f of F.l) if (f.den === D && f.hp > 0 && !f.quit) { const near = M.some(m => m[4] === D.ship); if (!near) { f.wt = (f.wt ?? Math.random() * 4) - d; if (f.wt < 0) { f.wt = 3 + Math.random() * 6; const l = D.spot((Math.random() - .5) * 5, -4 + Math.random() * 16); f.go = [l[0], l[2]]; } } else f.go = null; }
  }
  /** The ships have moved: everyone standing on one moves with her, and so does the picture of him that was just drawn. */
  ride() { for (const f of this.F.l) { const D = f.den; if (!D?.ship) continue; const b = D.ship, q = new V3(f.x, f.y, f.z).applyMatrix4(b.delta); f.x = q.x; f.z = q.z; f.y = q.y; f.yaw += b.dyaw || 0; if (f.hp > 0 && !this.G.arms.guest) { const l = D.loc(f.x, f.z, f.y), h = D.high(l); if (!Number.isNaN(h)) f.y = new V3(l.x, h, l.z).applyMatrix4(b.M).y; } if (f.b) { f.b.g.matrix.premultiply(b.delta); f.b.g.matrixWorldNeedsUpdate = true; } } }
  /** A cannonball through the side does the men behind it no good either. */
  splinters(q) { for (const f of this.on(this.foe)) if (!f.cap && Math.hypot(f.x - q.x, f.z - q.z) < 5) { this.F.hurt(f.id, 7, 0, 0, 2, 0); break; } }
  /** The door of a drowned captain's cabin, and what is behind it. */
  hoard(l, E, g) {
    if (Math.abs(l.x) > 1.3 || Math.abs(l.z + 7.6) > 1.7 || Math.abs(l.y - DK) > 1) return null; const p = this.p, y = p.yaw - g.yaw, look = -Math.cos(y) * (l.z > -7.6 ? 1 : -1); if (g.doorTo > .5) return null; if (look > -.4) return null; if (g.hp > 0 && g.R.dead) return { txt: 'Sealed by the dead', sub: `${KIND[boss(g).cap].name} has the key. There is gold in there.`, act: '' };
    if (this.G.i.hits.use) { this.G.i.hits.use = 0; this.unseal(); this.crew?.act('gdoor'); } return { txt: E + 'Break open the cabin', sub: g.R.dead ? 'This is where they kept the best of it.' : '', act: 'Open' };
  }
  unseal() { const g = this.O.ghost; g.doorTo = 1; this.s.play('smash', .8, .8); this.s.play('chest', .9, .7); for (let k = 0; k < 16; k++) { const q = new V3((Math.random() - .5) * 1.4, DK + Math.random() * 1.6, -7.5).applyMatrix4(g.M); this.O.fx.add(q.x, q.y, q.z, (Math.random() - .5), .4, (Math.random() - .5), 2.2, .5, 2, 3, 0, .22, -1); } for (const l of this.G.loot) if (l.deck && l.deep) { l.hidden = false; } }
  /** Hold E at her wheel. */
  station(E, H, down, d) { const g = this.O.ghost, p = this.p; if (p.ship !== g || !g.on || g.sinking) return null; const l = p.p.clone().applyMatrix4(g.I); { const q = this.hoard(l, E, g); if (q) return q; } if (Math.hypot(l.x, l.z + 10.3) > 2.3 || l.y < QD - .8) return null; const guest = this.G.arms.guest; if (!(g.hp <= 0)) return { txt: 'She still has a captain', sub: 'Put him down and she is yours.', act: '' }; if (guest) return { txt: 'Only your captain can take her', act: '' }; if (!g.free) return { txt: 'Her captain is still breathing', sub: 'Finish him first.', act: '' }; if (this.G.more.fleet.full()) return { txt: 'Your yard is full', sub: 'Three prizes is all Nell will look after. Let one go at home.', act: '' }; if (down) { this.k = (this.k || 0) + d / 1.6; if (Math.random() < d * 6) this.s.play('step_wood' + (Math.random() * 4 | 0), .6, .8); if (this.k >= 1) { this.k = 0; this.G.more.fleet.seize(g); return null; } } else this.k = 0; return { txt: `${H}  Take her for your fleet`, act: 'Hold', k: this.k || 0 }; }
}
