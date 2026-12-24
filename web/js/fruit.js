// Dinner: coconuts, mangoes and bananas off the trees, pineapples, melons and dragonfruit off the ground. All of it closes wounds, and each kind closes a different amount.
import * as T from 'three';
import { rng } from './world.js';
import { landAt } from './isles.js';
import { taken } from './den.js';
const M4 = T.Matrix4, V3 = T.Vector3, ZERO = new M4().makeScale(0, 0, 0), smooth = T.MathUtils.smoothstep;
/** name, health back in points, price, model, half its width, size in the hand, how many bites, words */
export const FRUIT = {
  nana: ['Banana', 25, 15, 'fr_ban', .035, .85, 2, 'A small fix. Grows low, on the plants with the big leaves.'],
  coco: ['Coconut', 40, 25, 'fr_coc', .062, .62, 2, 'Drink it. Look up at a palm and shake the trunk.'],
  mango: ['Mango', 55, 35, 'fr_mango', .050, .60, 2, 'Closes a cut better than a surgeon. Off the round trees inland.'],
  dragon: ['Dragonfruit', 60, 90, 'fr_dragon', .058, .85, 2, 'Rare. For half a minute after it, everything you do hits a third harder.'],
  melon: ['Watermelon', 80, 60, 'fr_melon', .085, .46, 3, 'Heavy, wet and worth the walk. Grows on the ground.'],
  pine: ['Pineapple', 130, 110, 'fr_pine', .058, .85, 3, 'The good one. Spiky plants in the sand, where it is warm.'] };
export const FRUITS = Object.keys(FRUIT);
// off a tree: model on the ground, what it is, how many fall, how high it hangs, how far it scatters
const KIND = { palm: ['fr_coc', 'coco', 3, 6.6, 1.5], tree: ['fr_mango', 'mango', 4, 3.9, 2.8], nana: ['fr_ban', 'nana', 3, 2.2, .9] };
// off the ground: how many on an island, lowest and highest it grows, how far apart, where the fruit sits on the plant and how big
const PATCH = { pine: [7, 1.7, 15, 1.4, .30, 1.35], melon: [4, 1.5, 9, 2.2, .02, 1.25], dragon: [2, 4, 40, 1.6, .78, 1.7] };
const HOME = { pine: 8, melon: 5, dragon: 1 }, GRUDGE = 30;
export class Larder {
  constructor(B) { this.B = B; this.w = B.w; this.drops = []; this.fed = 0; this.hot = 0; this.l = []; this.bite = null; this.find(); this.plant(); }
  find() { for (const t of this.B.trees) t.fr ||= t.inst.find(([o]) => /fruit|coco/.test(o.name)) || null; }
  has(t) { return !!t?.fr && !t.bare && !t.down; }
  bare(t, v) { if (!t.fr || !!t.bare === v) return; t.bare = v; const [o, i] = t.fr; if (v) { t.keep = new M4(); o.getMatrixAt(i, t.keep); o.setMatrixAt(i, ZERO); } else o.setMatrixAt(i, t.keep); o.instanceMatrix.needsUpdate = true; }

  // ---- what grows on the ground ----
  /** The same places for everybody, worked out from the islands. */
  plant() {
    const w = this.w, r = rng(9107), P = {}, F = {}, c = w.camp; this.beds = []; for (const k in PATCH) { P[k] = []; F[k] = []; } if (!w.sites || !w.geo.pf_pine) return;
    const at = new V3(), clear = (x, y, z) => { at.set(x, y + 1.6, z); w.col.refresh(at); const f = w.col.floor(at, .1, 3); return Math.abs(f.y - y) < .25; };
    const put = (x0, z0, R0, R1, k, n) => { const [, lo, hi, gap, up, S] = PATCH[k]; for (let i = 0, got = 0, q = null; i < 260 && got < n; i++) { const a = r() * 6.28, far = q && r() < .6, D = far ? 1.6 + r() * 3.5 : R0 + (R1 - R0) * Math.sqrt(r()), x = (far ? q[0] : x0) + Math.cos(a) * D, z = (far ? q[1] : z0) + Math.sin(a) * D, y = w.ground(x, z); if (y < lo || y > hi || Math.hypot(w.ground(x + 1, z) - y, w.ground(x, z + 1) - y) > .5 || taken(x, z, 2) || this.beds.some(b => Math.hypot(b.x - x, b.z - z) < gap) || !clear(x, y, z)) continue; const s = .85 + r() * .35, yaw = r() * 6.28, e = [x, y + up * s, z, yaw, s * S]; P[k].push([x, y, z, yaw, s]); F[k].push(e); this.beds.push({ id: 'p' + this.beds.length, k, x, z, y, e }); q = [x, z]; got++; } };
    if (c) for (const k in HOME) put(c.x, c.z, 9, 75, k, HOME[k]); for (const s of Object.values(w.sites)) { if (!s.r || Math.hypot(s.x - (c?.x || 0), s.z - (c?.z || 0)) < 60) continue; const b = landAt(w, s.x, s.z); if (b === 1 || b === 2) continue; for (const k in PATCH) put(s.x, s.z, s.r * .2, s.r * .95, k, Math.max(1, Math.round(PATCH[k][0] * Math.min(1, s.r / 80)))); }
    for (const k in PATCH) { w.scatter('pf_' + k, P[k], { cell: 90, vis: 170, cast: false }); w.scatter('fr_' + k, F[k], { cell: 90, vis: 95, cast: false }); } for (const b of this.beds) b.fr = w.inst.get(b.e)?.[0];
  }
  /** Everyone works out the same landing places from the tree's number. */
  shake(t) {
    if (!this.has(t)) return; this.bare(t, true); const [m, , n, h, far] = KIND[t.k], r = rng(t.i * 31 + 7), e = t.e; for (let k = 0; k < n; k++) { const a = r() * 6.28, q = .8 + r() * far, x = e[0] + Math.cos(a) * q, z = e[2] + Math.sin(a) * q; this.drops.push({ id: `${t.i}:${k}`, k: t.k, x, z, y: e[1] + h * e[4] * (.9 + r() * .2), g: this.w.ground(x, z), v: 0, a: r() * 6.28, t: 0, wait: r() * .35, o: this.w.mesh(m, new M4(), { cast: false }) }); }
    this.B.s.at('step_sand1', new V3(e[0], e[1] + 4, e[2]), 1, 14); for (let k = 0; k < 7; k++) this.B.O.fx.add(e[0] + (r() - .5) * 3, e[1] + h * e[4], e[2] + (r() - .5) * 3, (r() - .5) * 1.5, -.4, (r() - .5) * 1.5, 1.6, .10, .08, 2, 1.6, 1);
  }
  gone(id) { if (id?.[0] === 'p') { const b = this.beds[+id.slice(1)]; if (b) this.bare(b, true); return; } const i = this.drops.findIndex(q => q.id === id); if (i >= 0) { this.w.drop(this.drops[i].o); this.drops.splice(i, 1); } }
  regrow() { for (const b of this.beds || []) this.bare(b, false); }
  clear() { for (const q of [...this.drops]) this.gone(q.id); this.fed = this.hot = 0; this.stop(); for (const t of this.B.trees) this.bare(t, false); this.regrow(); }

  // ---- what you carry ----
  /** The count lives with the wood and the stone; which kinds they are lives here. */
  fix() { const n = this.B.mats.r | 0; while (this.l.length > n) this.l.shift(); while (this.l.length < n) this.l.push('mango'); return this.l; }
  load(l) { this.l = Array.isArray(l) ? l.filter(k => FRUIT[k]).slice(0, 40) : []; this.fix(); }
  got(k) { this.fix(); if (!this.B.give('r', 1, FRUIT[k][0].toLowerCase())) return false; this.l.push(k); return true; }
  kinds() { const l = this.fix(); return FRUITS.map(k => [k, l.filter(q => q === k).length]).filter(q => q[1]); }
  /** One fruit off the ground: into the bag, off the beach, and tell the others. */
  take(id, k) { const B = this.B; if (!this.got(k)) { B.G.say('fullfruit', 'You cannot carry more fruit. Eat something.'); return; } B.crew?.act('fgot', id); this.gone(id); B.s.play('step_wood3', .4, 1.7); B.G.say('eat', B.i.touch ? 'Tap the fruit on the bar to eat. Every kind heals a different amount.' : 'Press H to eat. Every kind heals a different amount, and you do not tire on a full stomach.'); B.G.save(); }
  tick(d) {
    this.fed = Math.max(0, this.fed - d); this.hot = Math.max(0, this.hot - d); const B = this.B, p = B.p, play = B.G.state === 'play'; p.fed = this.fed > 0; if (play && p.active && B.i.take('eat')) this.eat(); this.chew(d, play);
    for (const q of [...this.drops]) {
      if ((q.wait -= d) > 0) continue; q.t += d; const y0 = Math.max(q.g, this.w.low - 9); if (q.y > y0 || q.v > 0) { q.v -= 12 * d; q.y += q.v * d; q.a += q.v * d * .4; if (q.y <= y0) { q.y = y0; if (q.v < -2.2) { this.B.s.at('step_sand' + (Math.random() * 4 | 0), new V3(q.x, q.y, q.z), .8, 8); q.v *= -.32; } else q.v = 0; } }
      q.o.matrix.multiplyMatrices(new M4().makeTranslation(q.x, q.y, q.z).multiply(new M4().makeRotationY(q.a)), this.w.geo[q.o.name].deq); q.o.matrixWorldNeedsUpdate = true;
      if (q.t > 240) { this.gone(q.id); continue; } if (play && q.v === 0 && q.y <= y0 && Math.hypot(q.x - p.p.x, q.z - p.p.z) < 1.25 && Math.abs(q.y - p.p.y) < 1.6) this.take(q.id, KIND[q.k][1]);
    }
    if (play && p.active && !p.ship) for (const b of this.beds) if (!b.bare && b.fr && Math.abs(b.x - p.p.x) < 1.3 && Math.abs(b.z - p.p.z) < 1.3 && Math.abs(b.y - p.p.y) < 1.8) this.take(b.id, b.k);
  }

  // ---- and eating it ----
  /** How many points you are short of whole. */
  get miss() { return (1 - this.B.G.arms.hp) * 100 * this.B.G.gear.tough; }
  /** With no kind named: the smallest one that makes you whole, or else the biggest there is. */
  eat(k) {
    const B = this.B, m = this.miss, l = this.kinds().map(q => q[0]).sort((a, b) => FRUIT[a][1] - FRUIT[b][1]); if (this.bite) return; if (!l.length) return B.hud.say('Nothing to eat. Shake a palm, or look for pineapples in the sand.');
    if (!k && m < 1 && this.fed > 20) return B.hud.say('You are in one piece and your stomach is full. Save it.'); if (!l.includes(k)) k = l.find(q => FRUIT[q][1] >= m) || l.at(-1); this.l.splice(this.l.indexOf(k), 1); B.mats.r--; this.bite = { k, t: 0, n: 0, len: .30 + FRUIT[k][6] * .30 }; B.G.save();
  }
  stop() { this.bite = null; }
  chew(d, play) {
    const q = this.bite, B = this.B, A = B.G.arms; if (!q) return; if (!play) { this.done(q); return; } q.t += d; const N = FRUIT[q.k][6], n = Math.floor((q.t - .22) / .30) + 1; if (q.t > .22 && n > q.n && q.n < N) { q.n++; B.s.play('step_rock3', .55, 1.4 + Math.random() * .3); B.s.play('step_sand2', .35, 1.7); const [e, f] = A.look(), c = { nana: 6, coco: 1 }[q.k] ?? 3; for (let i = 0; i < 5; i++) B.O.fx.add(e.x + f.x * .32 + (Math.random() - .5) * .1, e.y - .14, e.z + f.z * .32 + (Math.random() - .5) * .1, (Math.random() - .5) * .7, .3, (Math.random() - .5) * .7, .5, .018, .01, c > 3 ? 1 : 1, 5, .9); if (q.n === N) this.done(q); } if (q.t > q.len + .22) this.bite = null;
  }
  done(q) { if (q.fin) return; q.fin = true; q.n = 99; const B = this.B, A = B.G.arms, F = FRUIT[q.k], was = A.hp; A.hp = Math.min(1, A.hp + F[1] / 100 / B.G.gear.tough); B.p.stam = 1; B.p.winded = false; this.fed = 180; const h = Math.round((A.hp - was) * 100 * B.G.gear.tough); if (h > 0) B.hud.gain(`${h} health`); if (q.k === 'dragon') { this.hot = GRUDGE; B.hud.say('It burns all the way down. Hit something.'); } else B.G.say('fed', 'Better legs for three minutes, too.'); B.G.save(); if (B.G.state !== 'play') this.bite = null; }
  /** The left hand, on its way to your mouth. */
  pose() { const q = this.bite; if (!q) return null; const F = FRUIT[q.k], w = smooth(q.t, 0, .16) * (1 - smooth(q.t, q.len - .02, q.len + .22)), c = ((q.t - .22) / .30 % 1 + 1) % 1, u = q.t > .1 && q.t < q.len ? Math.exp(-((Math.min(c, 1 - c) / .22) ** 2)) : 0; return { w, p: [-.125 + .030 * u, -.150 + .040 * u, -.42 + .070 * u], x: [.45, .55, -.55], z: new V3(.15, .5, 1), f: .3, fruit: q.fin && q.t > q.len ? null : [F[3], F[4], F[5] * (1 - .22 * Math.min(q.n, F[6]) / F[6] * 2)] }; }
}
