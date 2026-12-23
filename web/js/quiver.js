// Arrows, from the string to wherever they end up. They stick in what they hit and stay there until you pull them out:
// sand, trunks, walls, decks (and then they sail with the ship), the sea bed, and whoever you shot, until he falls over.
import * as T from 'three';
import { clamp } from './world.js';
import { KIND, shape } from './foes.js';
import { RIGS } from './brig.js';
const V3 = T.Vector3, M4 = T.Matrix4, UP = new V3(0, 1, 0), DEEP = .05, TAIL = .60, SIZE = 1.25, REACH = 3.4, KEEP = 40, LENT = 40;

export class Quiver {
  constructor(A) {
    const w = A.w, e = w.geo.w_arrow; Object.assign(this, { A, w, l: [], q: new T.Quaternion(), m: new M4(), look: null, tick1: 0 });
    this.o = new T.InstancedMesh(e.g, w.matsFor('w_arrow'), KEEP + 16); this.o.count = 0; this.o.frustumCulled = false; this.o.matrixAutoUpdate = false; w.scene.add(this.o);
  }
  /** How many of yours are still out there. */
  get out() { return this.l.filter(s => s.mine).length; }
  clear() { this.l = []; }
  fly(q, v, dmg, mine) { const same = this.l.filter(s => s.mine === mine); if (same.length >= (mine ? KEEP : 16)) this.l.splice(this.l.indexOf(same[0]), 1); this.l.push({ q, v, u: v.clone().normalize(), dmg, mine, t: 0, stuck: false }); }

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
    s.q.addScaledVector(s.u, d - DEEP); s.stuck = true; s.t = 0; Object.assign(s, { it: null, pole: null, foe: null }, on); if (s.it?.dyn) { s.ql = s.q.clone().applyMatrix4(s.it.i); s.ul = s.u.clone().transformDirection(s.it.i); } if (!on.foe) this.A.s.at('step_wood1', s.q, .8, 14);
  }
  /** Whatever held it is gone, so it drops. */
  release(s) { s.stuck = false; s.t = 0; s.dmg = 0; s.at = null; s.foe = s.it = s.pole = null; s.v.set(s.u.x * .8, -.5, s.u.z * .8); s.q.addScaledVector(s.u, -.25); }
  /** One step of flight. False when it is lost. */
  step(s, d) {
    const { w, A } = this; if (s.t > (s.sub ? 60 : 9)) return false; const n = Math.max(1, Math.ceil(d / (s.sub ? .034 : .010))), k = d / n;
    for (let i = 0; i < n; i++) {
      s.v.y -= 9 * k; const L = s.v.length() * k; s.u.copy(s.v).normalize();
      if (s.mine && s.dmg) for (const f of A.foes) {
        if (f.hp <= 0 || f.rise < .5) continue; const b = A.F.body(f), wet = KIND[f.k].wet, [, HH, R] = wet ? [0, 1, .9] : shape(f.k), t = clamp(b.clone().sub(s.q).dot(s.u), 0, L), at = s.q.clone().addScaledVector(s.u, t), head = !wet && at.y > b.y + .44 * HH; if (Math.hypot(at.x - b.x, at.z - b.z) >= R || Math.abs(at.y - b.y) >= HH) continue;
        A.s.at('hit', b, 1, 12); A.F.freeze(f, .05); A.chips(f, at, s.u, 0, head); A.hud.mark?.(head); A.wound(f, s.dmg * (head ? 1.7 : 1), s.u, s.dmg > 2 ? 2 : 1, 0); s.q.copy(at); this.stick(s, DEEP, { foe: f, off: [at.x - f.x, at.y - f.y, at.z - f.z, f.yaw], u0: s.u.clone() }); return true;
      }
      const near = this.around(s), m = this.mast(s, L + .05); let h = w.col.cast(s.q, s.u, L + .05, near); if (m && !(h && h.d < m.d)) h = m; const p = this.trunk(s, L + .05); if (h && !(p && p.d < h.d)) { this.stick(s, h.d, { it: h.it }); return true; } if (p) { this.stick(s, p.d, { pole: p.p }); return true; }
      const e = s.q.clone().addScaledVector(s.v, k); if (e.y < w.ground(e.x, e.z)) { let a = 0, b = L; for (let j = 0; j < 7; j++) { const c = (a + b) / 2, x = s.q.x + s.u.x * c, z = s.q.z + s.u.z * c; if (s.q.y + s.u.y * c < w.ground(x, z)) b = c; else a = c; } this.stick(s, a); return true; }
      if (e.y < 0 && e.y < w.wave(e.x, e.z)) { if (!s.sub) { s.sub = 1; if (!w.uw) A.O.fx.burst(e, 5, .8, 2.4, .5, .15, .4, 0, 8, .8); } s.v.multiplyScalar(1 - 2.2 * k); } else s.sub = 0; s.q.copy(e);
    }
    return true;
  }

  // ---- stuck ----
  hold(s, check) {
    const c = this.w.col; if (s.foe) { const f = s.foe; if (f.dead || f.hp <= 0 || check && !this.A.foes.includes(f)) this.release(s); else { const a = f.yaw - s.off[3], C = Math.cos(a), S = Math.sin(a); s.q.set(f.x + s.off[0] * C + s.off[2] * S, f.y + s.off[1], f.z - s.off[0] * S + s.off[2] * C); s.u.copy(s.u0).applyAxisAngle(UP, a); } }
    else if (s.it) { if (!s.it.on || check && !c.items.includes(s.it)) this.release(s); else if (s.it.dyn) { s.q.copy(s.ql).applyMatrix4(s.it.m); s.u.copy(s.ul).transformDirection(s.it.m); } }
    else if (s.pole && check && !c.poles.includes(s.pole)) this.release(s);
    return s.mine || s.t < LENT;
  }
  grip(s) { return s.q.clone().addScaledVector(s.u, -.35); }
  take(s) { const A = this.A; this.l.splice(this.l.indexOf(s), 1); if (this.look === s) this.look = null; A.ammo.arrow++; A.s.play('step_wood3', .45, 1.7); A.s.play('swing', .2, 2); A.hud.gain('Arrow'); }
  /** The arrow you are looking at, near enough to pull. */
  aim() {
    const A = this.A, p = A.p; if (!this.l.length || A.ammo.arrow >= KEEP || p.locked || A.pull > 0) return null; const e = p.cam.position, f = new V3(0, 0, -1).applyQuaternion(p.cam.quaternion); let best = null, bs = .93;
    for (const s of this.l) { if (!s.mine || !s.stuck || s.foe) continue; const v = this.grip(s).sub(e), D = v.length(); if (D > REACH) continue; const a = v.dot(f) / D; if (a > bs) { bs = a; best = s; } } return this.look = best;
  }
  prompt() { const s = this.aim(); return s && { txt: (this.A.i.touch ? '' : '[E]  ') + 'Pull out the arrow', act: 'Pull', go: () => this.l.includes(s) && this.take(s) }; }
  tick(d) {
    const p = this.A.p, check = (this.tick1 -= d) < 0; if (check) this.tick1 = .5; this.l = this.l.filter(s => { s.t += d; return s.stuck ? this.hold(s, check) : this.step(s, d); });
    if (this.A.G.state === 'play') for (const s of [...this.l]) {
      if (!s.mine || !s.stuck || s.foe) continue; const g = this.grip(s), y = clamp(g.y, p.p.y, p.p.y + 1.6), D = Math.hypot(g.x - p.p.x, g.y - y, g.z - p.p.z);
      if (D > 1.7) s.left = true; if (D < .95 && s.left && this.A.ammo.arrow < KEEP) this.take(s); else if (D > 3 && D < 32 && Math.random() < d * .8) this.A.O.fx.add(g.x, g.y, g.z, 0, .12, 0, .7, .05, .16, 3, 0, .5);
    }
  }
  /** Drawn after the ships have moved, so an arrow in a deck stays exactly where it went in. */
  draw() {
    for (const s of this.l) if (s.stuck && s.it?.dyn) { s.q.copy(s.ql).applyMatrix4(s.it.m); s.u.copy(s.ul).transformDirection(s.it.m); }
    let n = 0; const S = new V3(SIZE, SIZE, SIZE), u = new V3(), x = new V3(); for (const s of this.l) { u.copy(s.u); if (s.stuck && s.t < .7) { x.crossVectors(u, UP).normalize(); u.addScaledVector(x, Math.sin(s.t * 62) * .09 * Math.exp(-7 * s.t)).normalize(); } x.copy(s.q).addScaledVector(u, -TAIL * SIZE); this.o.setMatrixAt(n++, this.m.compose(x, this.q.setFromUnitVectors(UP, u), S).multiply(this.w.geo.w_arrow.deq)); }
    this.o.count = n; this.o.visible = n > 0; if (n) this.o.instanceMatrix.needsUpdate = true;
  }
}
