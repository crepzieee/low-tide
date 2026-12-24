// Arrows, from the string to wherever they end up. They stick in what they hit and stay there until you pull them out:
// sand, trunks, walls, decks (and then they sail with the ship), the sea bed, and whoever you shot, until he falls over.
import * as T from 'three';
import { clamp } from './world.js';
import { KIND, shape } from './foes.js';
import { ARMS, AMMO } from './arms.js';
import { RIGS } from './brig.js';
const V3 = T.Vector3, M4 = T.Matrix4, UP = new V3(0, 1, 0), DEEP = .05, REACH = 3.4, KEEP = 40, LENT = 40;
/** What can fly. m: model, S: how big, tip: how far the point is from its middle, g: how hard it falls, spin: turns while it flies, boom: does not stick, goes off */
const KINDS = { arrow: { m: 'w_arrow', S: 1.25, tip: .75, g: 9 }, knife: { m: 'w_knife', S: 1.5, tip: .29, g: 9, spin: 24 }, pot: { m: 'w_pot', S: 1.2, tip: .1, g: 13, spin: 9, boom: 1 }, bomb: { m: 'w_bomb', S: 1.7, tip: .05, g: 11, spin: 6, boom: 1 }, harp: { m: 'w_harpoon', S: 1.15, tip: 1.40, g: 7 } }, KL = Object.keys(KINDS);
export const FALL = Object.fromEntries(KL.map(k => [k, KINDS[k].g]));

export class Quiver {
  constructor(A) {
    const w = A.w; Object.assign(this, { A, w, l: [], q: new T.Quaternion(), m: new M4(), look: null, tick1: 0 });
    this.o = {}; for (const k of KL) { const n = KINDS[k].m, o = this.o[k] = new T.InstancedMesh(w.geo[n].g, w.matsFor(n), k === 'arrow' ? KEEP + 32 : k === 'knife' ? 40 : k === 'harp' ? 4 : 8); o.count = 0; o.visible = false; o.frustumCulled = false; o.matrixAutoUpdate = false; w.scene.add(o); }
  }
  /** How many of yours are still out there. */
  out(k = 'arrow') { return this.l.filter(s => s.mine && s.k === k && !KINDS[k].boom).length; }
  /** Your harpoon, while it is away. */
  get harp() { return this.l.find(s => s.mine && s.k === 'harp'); }
  clear() { this.l = []; }
  fly(q, v, dmg, mine, k = 'arrow') { if (!KINDS[k]) return; const same = this.l.filter(s => s.mine === mine && s.k === k); if (same.length >= Math.min(this.o[k].instanceMatrix.count - 2, mine ? KEEP : 16)) this.l.splice(this.l.indexOf(same[0]), 1); this.l.push({ k, K: KINDS[k], q, v, u: v.clone().normalize(), dmg, mine, t: 0, stuck: false }); }

  // ---- in the air ----
  /** What stands near the arrow, not near you: a long shot has to hit things too. */
  around(s) { if (s.at && s.at.distanceToSquared(s.q) < 36) return s.near; s.at = s.q.clone(); const c = this.w.col, far = (x, z) => Math.hypot(x - s.q.x, z - s.q.z); s.poles = c.poles.filter(p => far(p.x, p.z) < p.r + 9); return s.near = c.items.filter(i => i.dyn || i.c.distanceTo(s.q) < i.r + 9); }
  trunk(s, L) {
    let best = null; const { q, u } = s, a = u.x * u.x + u.z * u.z; if (a < 1e-6) return null;
    for (const p of s.poles) { const x = q.x - p.x, z = q.z - p.z, b = x * u.x + z * u.z, c = x * x + z * z - p.r * p.r, D = b * b - a * c; if (c < 0 || D < 0) continue; const t = (-b - Math.sqrt(D)) / a, y = q.y + u.y * t; if (t < 0 || t > L || y < p.y - .5 || y > p.y + p.h || best && best.d < t) continue; best = { d: t, p }; }
    return best;
  }
  /** The masts of a ship, which nobody walks into and so nothing else knows about. */
  mast(s, L) {
    let best = null; for (const it of s.near) { const b = it.ship; if (!b || !it.on || it.n === 'hold') continue; const Q = s.q.clone().applyMatrix4(b.I), U = s.u.clone().transformDirection(b.I), h = this.trunk({ q: Q, u: U, poles: RIGS[b.kind].masts.map(z => ({ x: 0, y: 4, z, r: .38, h: 15 })) }, L / b.S); if (h && !(best && best.d < h.d * b.S)) best = { d: h.d * b.S, it }; }
    return best;
  }
  stick(s, d, on = {}) {
    if (s.K.boom) { s.q.addScaledVector(s.u, Math.max(0, d - .1)); this.pop(s); return; } s.q.addScaledVector(s.u, d - DEEP); s.stuck = true; s.t = 0; Object.assign(s, { it: null, pole: null, foe: null }, on); if (s.it?.dyn) { s.ql = s.q.clone().applyMatrix4(s.it.i); s.ul = s.u.clone().transformDirection(s.it.i); } if (!on.foe) this.A.s.at('step_wood1', s.q, .8, 14);
  }
  /** Clay breaks, iron bursts. Only the one who threw it decides what that does. */
  pop(s) { s.done = true; if (!s.mine) return; const a = Object.values(ARMS).find(a => a.ammo === s.k); this.A.burst(s.q.clone().addScaledVector(s.u, -.15), a.boom, s.dmg); }
  /** Whatever held it is gone, so it drops. */
  release(s) { s.stuck = false; s.t = 0; s.dmg = 0; s.at = null; s.foe = s.it = s.pole = null; s.v.set(s.u.x * .8, -.5, s.u.z * .8); s.q.addScaledVector(s.u, -.25); }
  /** One step of flight. False when it is lost. */
  step(s, d) {
    if (s.done) return false; if (s.back) return this.haul(s, d); if (s.k === 'harp' && (s.t > 1.1 || s.sub && s.t > .9)) s.back = .01;
    const { w, A } = this; if (s.t > (s.sub ? 60 : 9)) return false; const n = Math.max(1, Math.ceil(d / (s.sub ? .034 : .010))), k = d / n;
    for (let i = 0; i < n; i++) {
      s.v.y -= s.K.g * (s.sub && s.k === 'harp' ? .2 : 1) * k; const L = s.v.length() * k; s.u.copy(s.v).normalize();
      if (s.mine && s.dmg) for (const f of A.foes) {
        if (f.hp <= 0 || f.rise < .5) continue; const b = A.F.body(f, s.q, s.u), wet = KIND[f.k].wet, [, HH, R] = wet ? [0, 1 + (KIND[f.k].fat || 0) * .5, .9 + (KIND[f.k].deep ? KIND[f.k].fat : 0)] : shape(f.k), t = clamp(b.clone().sub(s.q).dot(s.u), 0, L), at = s.q.clone().addScaledVector(s.u, t), head = !wet && at.y > b.y + .44 * HH; if (Math.hypot(at.x - b.x, at.z - b.z) >= R || Math.abs(at.y - b.y) >= HH) continue;
        A.s.at('hit', b, 1, 12); A.F.freeze(f, .05); A.chips(f, at, s.u, 0, head); A.hud.mark?.(head); A.wound(f, s.dmg * (head ? 1.7 : 1), s.u, s.dmg > 2 ? 2 : 1, 0); s.q.copy(at); if (s.K.boom) { this.pop(s); return false; } if (s.k === 'harp' && !wet) A.yank(f); this.stick(s, DEEP, { foe: f, off: [at.x - f.x, at.y - f.y, at.z - f.z, f.yaw], u0: s.u.clone() }); return true;
      }
      const near = this.around(s), m = this.mast(s, L + .05); let h = w.col.cast(s.q, s.u, L + .05, near); if (m && !(h && h.d < m.d)) h = m; const p = this.trunk(s, L + .05); if (h && !(p && p.d < h.d)) { this.stick(s, h.d, { it: h.it }); return true; } if (p) { this.stick(s, p.d, { pole: p.p }); return true; }
      const e = s.q.clone().addScaledVector(s.v, k); if (e.y < w.ground(e.x, e.z)) { let a = 0, b = L; for (let j = 0; j < 7; j++) { const c = (a + b) / 2, x = s.q.x + s.u.x * c, z = s.q.z + s.u.z * c; if (s.q.y + s.u.y * c < w.ground(x, z)) b = c; else a = c; } this.stick(s, a); return true; }
      if (e.y < 0 && e.y < w.wave(e.x, e.z)) { if (s.k === 'pot') { A.O.fx.burst(e, 9, 1.6, 3, .7, .2, .6, 0, 8, .8); return false; } if (!s.sub) { s.sub = 1; if (!w.uw) A.O.fx.burst(e, 5, .8, 2.4, .5, .15, .4, 0, 8, .8); } s.v.multiplyScalar(1 - (s.k === 'harp' ? .8 : 2.2) * k); } else s.sub = 0; s.q.copy(e);
    }
    return true;
  }

  /** The line comes in, and the harpoon with it. */
  haul(s, d) { const e = this.A.p.cam.position, h = new V3(.22, -.30, -.45).applyQuaternion(this.A.p.cam.quaternion).add(e); s.from ||= s.q.clone(); s.back += d / clamp(s.from.distanceTo(h) / 60, .16, .55); const k = Math.min(1, s.back); s.q.lerpVectors(s.from, h, k * k * (3 - 2 * k)); s.q.y += Math.sin(k * Math.PI) * .5; return k < 1; }

  // ---- stuck ----
  hold(s, check) {
    const c = this.w.col; if (s.k === 'harp' && s.t > .42) { s.stuck = false; s.back = .01; s.foe = s.it = s.pole = null; return s.mine; } if (s.foe) { const f = s.foe; if (f.dead || f.hp <= 0 || check && !this.A.foes.includes(f)) this.release(s); else { const a = f.yaw - s.off[3], C = Math.cos(a), S = Math.sin(a); s.q.set(f.x + s.off[0] * C + s.off[2] * S, f.y + s.off[1], f.z - s.off[0] * S + s.off[2] * C); s.u.copy(s.u0).applyAxisAngle(UP, a); } }
    else if (s.it) { if (!s.it.on || check && !c.items.includes(s.it)) this.release(s); else if (s.it.dyn) { s.q.copy(s.ql).applyMatrix4(s.it.m); s.u.copy(s.ul).transformDirection(s.it.m); } }
    else if (s.pole && check && !c.poles.includes(s.pole)) this.release(s);
    return s.mine || s.t < LENT;
  }
  grip(s) { return s.q.clone().addScaledVector(s.u, -.35); }
  take(s) { const A = this.A; this.l.splice(this.l.indexOf(s), 1); if (this.look === s) this.look = null; A.ammo[s.k]++; A.s.play(s.k === 'knife' ? 'clang' : 'step_wood3', s.k === 'knife' ? .2 : .45, 1.7); A.s.play('swing', .2, 2); A.hud.gain(AMMO[s.k][4]); }
  room(s) { return s.mine && s.stuck && !s.foe && AMMO[s.k] && this.A.ammo[s.k] < this.A.top(s.k); }
  /** The arrow you are looking at, near enough to pull. */
  aim() {
    const A = this.A, p = A.p; if (!this.l.length || p.locked || A.pull > 0) return null; const e = p.cam.position, f = new V3(0, 0, -1).applyQuaternion(p.cam.quaternion); let best = null, bs = .93;
    for (const s of this.l) { if (!this.room(s)) continue; const v = this.grip(s).sub(e), D = v.length(); if (D > REACH) continue; const a = v.dot(f) / D; if (a > bs) { bs = a; best = s; } } return this.look = best;
  }
  prompt() { const s = this.aim(); return s && { txt: (this.A.i.touch ? '' : '[E]  ') + (s.k === 'knife' ? 'Pull out the knife' : 'Pull out the arrow'), act: 'Pull', go: () => this.l.includes(s) && this.take(s) }; }
  tick(d) {
    const p = this.A.p, check = (this.tick1 -= d) < 0; if (check) this.tick1 = .5; this.l = this.l.filter(s => { s.t += d; return s.stuck ? this.hold(s, check) : this.step(s, d); });
    if (this.A.G.state === 'play') for (const s of [...this.l]) {
      if (!this.room(s)) continue; const g = this.grip(s), y = clamp(g.y, p.p.y, p.p.y + 1.6), D = Math.hypot(g.x - p.p.x, g.y - y, g.z - p.p.z);
      if (D > 1.7) s.left = true; if (D < .95 && s.left) this.take(s); else if (D > 3 && D < 32 && Math.random() < d * .8) this.A.O.fx.add(g.x, g.y, g.z, 0, .12, 0, .7, .05, .16, 3, 0, .5);
    }
  }
  /** Drawn after the ships have moved, so an arrow in a deck stays exactly where it went in. */
  draw() {
    for (const s of this.l) if (s.stuck && s.it?.dyn) { s.q.copy(s.ql).applyMatrix4(s.it.m); s.u.copy(s.ul).transformDirection(s.it.m); }
    const N = {}, S = new V3(), u = new V3(), x = new V3(); for (const k of KL) N[k] = 0; for (const s of this.l) { const K = s.K, o = this.o[s.k]; if (N[s.k] >= o.instanceMatrix.count) continue; u.copy(s.u); if (K.boom && s.mine !== null && Math.random() < .7) this.A.O.fx.add(s.q.x, s.q.y, s.q.z, 0, .4, 0, .5, .10, .35, s.k === 'pot' ? 3 : 1, 0, .8, s.k === 'pot' ? 0 : .3); if (s.stuck && s.t < .7) { x.crossVectors(u, UP).normalize(); u.addScaledVector(x, Math.sin(s.t * 62) * .09 * Math.exp(-7 * s.t)).normalize(); } const tip = K.tip * K.S; x.copy(s.q).addScaledVector(u, -tip * (s.stuck || !K.spin ? 1 : .4)); this.q.setFromUnitVectors(UP, u); if (K.spin && !s.stuck) this.q.multiply(this.r ||= new T.Quaternion()).multiply(new T.Quaternion().setFromAxisAngle(new V3(1, 0, 0), -s.t * K.spin)); o.setMatrixAt(N[s.k]++, this.m.compose(x, this.q, S.setScalar(K.S)).multiply(this.w.geo[K.m].deq)); }
    for (const k of KL) { const o = this.o[k], n = N[k]; o.count = n; o.visible = n > 0; if (n) o.instanceMatrix.needsUpdate = true; }
  }
}
