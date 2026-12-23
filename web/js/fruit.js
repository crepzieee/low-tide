// Dinner: coconuts, mangoes and bananas. Look up at a tree that has some, shake it, pick up what lands and eat it.
import * as T from 'three';
import { rng } from './world.js';
const M4 = T.Matrix4, V3 = T.Vector3, ZERO = new M4().makeScale(0, 0, 0);
// what grows on it: model on the ground, name, how many fall, how high it hangs, how far it scatters, health back
const KIND = { palm: ['fr_coco', 'coconut', 3, 6.6, 1.5], tree: ['fr_mango', 'mango', 4, 3.9, 2.8], nana: ['fr_nana', 'banana', 3, 2.2, .9] };
export class Larder {
  constructor(B) { this.B = B; this.w = B.w; this.drops = []; this.fed = 0; this.find(); }
  find() { for (const t of this.B.trees) t.fr ||= t.inst.find(([o]) => /fruit|coco/.test(o.name)) || null; }
  has(t) { return !!t?.fr && !t.bare && !t.down; }
  bare(t, v) { if (!t.fr || !!t.bare === v) return; t.bare = v; const [o, i] = t.fr; if (v) { t.keep = new M4(); o.getMatrixAt(i, t.keep); o.setMatrixAt(i, ZERO); } else o.setMatrixAt(i, t.keep); o.instanceMatrix.needsUpdate = true; }
  /** Everyone works out the same landing places from the tree's number. */
  shake(t) {
    if (!this.has(t)) return; this.bare(t, true); const [m, , n, h, far] = KIND[t.k], r = rng(t.i * 31 + 7), e = t.e; for (let k = 0; k < n; k++) { const a = r() * 6.28, q = .8 + r() * far, x = e[0] + Math.cos(a) * q, z = e[2] + Math.sin(a) * q; this.drops.push({ id: `${t.i}:${k}`, k: t.k, x, z, y: e[1] + h * e[4] * (.9 + r() * .2), g: this.w.ground(x, z), v: 0, a: r() * 6.28, t: 0, wait: r() * .35, o: this.w.mesh(m, new M4(), { cast: false }) }); }
    this.B.s.at('step_sand1', new V3(e[0], e[1] + 4, e[2]), 1, 14); for (let k = 0; k < 7; k++) this.B.O.fx.add(e[0] + (r() - .5) * 3, e[1] + h * e[4], e[2] + (r() - .5) * 3, (r() - .5) * 1.5, -.4, (r() - .5) * 1.5, 1.6, .10, .08, 2, 1.6, 1);
  }
  gone(id) { const i = this.drops.findIndex(q => q.id === id); if (i >= 0) { this.w.drop(this.drops[i].o); this.drops.splice(i, 1); } }
  clear() { for (const q of [...this.drops]) this.gone(q.id); this.fed = 0; for (const t of this.B.trees) this.bare(t, false); }
  tick(d) {
    this.fed = Math.max(0, this.fed - d); const B = this.B, p = B.p, play = B.G.state === 'play'; p.fed = this.fed > 0; if (play && p.active && B.i.take('eat')) this.eat();
    for (const q of [...this.drops]) {
      if ((q.wait -= d) > 0) continue; q.t += d; const y0 = Math.max(q.g, this.w.low - 9); if (q.y > y0 || q.v > 0) { q.v -= 12 * d; q.y += q.v * d; q.a += q.v * d * .4; if (q.y <= y0) { q.y = y0; if (q.v < -2.2) { this.B.s.at('step_sand' + (Math.random() * 4 | 0), new V3(q.x, q.y, q.z), .8, 8); q.v *= -.32; } else q.v = 0; } }
      q.o.matrix.multiplyMatrices(new M4().makeTranslation(q.x, q.y, q.z).multiply(new M4().makeRotationY(q.a)), this.w.geo[q.o.name].deq); q.o.matrixWorldNeedsUpdate = true;
      if (q.t > 240) { this.gone(q.id); continue; } if (play && q.v === 0 && q.y <= y0 && Math.hypot(q.x - p.p.x, q.z - p.p.z) < 1.25 && Math.abs(q.y - p.p.y) < 1.6) { if (B.give('r', 1, KIND[q.k][1])) { B.crew?.act('fgot', q.id); this.gone(q.id); B.s.play('step_wood3', .4, 1.7); B.G.say('eat', B.i.touch ? 'Tap the fruit count to eat one.' : 'Press H to eat one. It heals you, and you do not tire on a full stomach.'); B.G.save(); } else B.G.say('fullfruit', 'You cannot carry more fruit. Eat something.'); }
    }
  }
  eat() { const B = this.B, A = B.G.arms; if (!B.mats.r) return B.hud.say('Nothing to eat. Look up at the palms.'); B.mats.r--; A.hp = Math.min(1, A.hp + .4); B.p.stam = 1; B.p.winded = false; this.fed = 180; B.s.play('step_rock3', .5, 1.5); B.hud.say('That helps. Better legs for three minutes.'); B.G.save(); }
}
