// Boats you build yourself: a log raft, a rowing boat and a small sailing cutter. They float on the same waves as the ship and stay where you leave them.
import * as T from 'three';
import { clamp, lerp, smooth } from './world.js';
const V3 = T.Vector3, M4 = T.Matrix4, TR = (x, y, z) => new M4().makeTranslation(x, y, z), RY = a => new M4().makeRotationY(a), RZ = a => new M4().makeRotationZ(a), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
// length, beam, how deep it sits, top speed, then where people go (feet, in the boat's own metres; the first one steers)
export const BOATS = {
  raft: { n: 'Raft', m: 'b_raft', L: 4.7, B: 3, draft: .2, max: 4.6, seats: [[0, .36, -1.05], [-.85, .36, .3], [.85, .36, .3]], stand: true, does: 'Take the tiller', how: 'W and S push off, A and D steer. The sail does the rest downwind.' },
  row: { n: 'Rowing boat', m: 'b_row', L: 4.6, B: 1.62, draft: .28, max: 6.3, seats: [[0, -.52, -.42], [0, -.50, .88], [0, -.52, -1.82]], does: 'Take the oars', how: 'W and S row, A and D turn her. She goes where the ship will not.' },
  cut: { n: 'Cutter', m: 'b_cut', L: 8.2, B: 2.7, draft: .6, max: 12.5, seats: [[.60, -.20, -2.95], [-.95, -.24, -1.3], [.95, -.24, -1.0], [-.95, -.24, .1]], does: 'Take the tiller', how: 'W lets the sails out, S takes them in, A and D steer. Quicker than the ship to turn.' } };

export class Boat {
  constructor(w, k, id, x, z, yaw) {
    const D = this.D = BOATS[k]; Object.assign(this, { w, k, id, x, z, yaw, y: w.wave(x, z), pitch: 0, roll: 0, vy: 0, vp: 0, vr: 0, speed: 0, turn: 0, sail: 0, set: 0, st: 0, ph: 0, dyaw: 0, seat: D.seats.map(() => null), M: new M4(), I: new M4() });
    this.g = new T.Group(); this.g.matrixAutoUpdate = false; w.scene.add(this.g); this.uI = { value: this.I }; const S = { id: 'boat' + id, uI: this.uI, uShM: w.u.uShM, uSet: { value: 1 }, uFill: { value: 1 } }; this.keys = new Set();
    const o = (n, m = new M4()) => w.mesh(n, m, { parent: this.g, cast: false, mats: (l => l.length > 1 ? l : l[0])(w.geo[n].names.map(q => { const N = { spar: 'dry', plank: 'dry', sail: 'jib' }[q] || q; this.keys.add(`${N}@${S.id}`); const m = w.shipMat(N, S); if (m.uniforms.uMoss) m.uniforms.uMoss.value = 0; if (N === 'hull') m.uniforms.uCrust.value = 0; if (N === 'jib') m.uniforms.uTint.value.set(...(k === 'raft' ? [.62, .52, .36] : [.84, .77, .62])); return m; })) }); o(D.m); this.sails = []; this.oars = [];
    if (k === 'raft') this.sails.push([o('b_rsail'), 3.2, 1]); if (k === 'cut') this.sails.push([o('b_main'), 1.8, 0], [o('b_jib'), 1.6, 0]); if (k === 'row') this.oars = [o('b_oar'), o('b_oar')];
    // the sea is one sheet and does not know about small hulls: this unseen lid keeps it out of the boat
    if (k !== 'raft') { Boat.lidM ||= new T.MeshBasicMaterial({ colorWrite: false, side: T.DoubleSide }); const e = w.geo[D.m + '_lid'], l = this.lid = new T.Mesh(e.g, Boat.lidM); l.matrixAutoUpdate = false; l.matrix.copy(e.deq); l.renderOrder = 40; this.g.add(l); }
    this.place(); this.trim(0);
  }
  place() { this.M.compose(new V3(this.x, this.y, this.z), new T.Quaternion().setFromEuler(new T.Euler(this.pitch, this.yaw, this.roll, 'YXZ')), new V3(1, 1, 1)); this.I.copy(this.M).invert(); this.g.matrix.copy(this.M); this.g.matrixWorldNeedsUpdate = true; }
  gone() { this.g.removeFromParent(); for (const k of this.keys) { this.w.mats[k]?.dispose(); delete this.w.mats[k]; } }
  at(i) { return new V3(...this.D.seats[i]).applyMatrix4(this.M); }
  /** How far this point is from the hull's outline, seen from above. */
  off(p) { const l = p.clone().applyMatrix4(this.I); return Math.abs(l.y) > 3.2 ? 99 : Math.hypot(Math.max(0, Math.abs(l.x) - this.D.B / 2), Math.max(0, Math.abs(l.z) - this.D.L / 2)); }
  /** cmd is [steer, push] from whoever steers, or null when nobody does. */
  tick(d, cmd, wind) {
    const D = this.D, oy = this.yaw, w = this.w, fx = Math.sin(this.yaw), fz = Math.cos(this.yaw), along = fx * Math.sin(wind.a) + fz * Math.cos(wind.a), eff = .5 + .5 * smooth(-.75, .5, along); let [sx, push] = cmd || [0, 0], to = 0;
    if (this.net) { const n = this.net, k = 1 - Math.exp(-6 * d); n[0] += Math.sin(n[2]) * n[3] * d; n[1] += Math.cos(n[2]) * n[3] * d; if (Math.hypot(n[0] - this.x, n[1] - this.z) > 20) k > 0 && ([this.x, this.z, this.yaw] = n); this.x = lerp(this.x, n[0], k); this.z = lerp(this.z, n[1], k); this.yaw += wrap(n[2] - this.yaw) * k; this.speed = n[3]; this.turn = n[4]; this.sail = n[5]; sx = n[6]; push = n[7]; }
    else { if (this.k === 'cut') { this.sail = clamp(this.sail + push * d * .6, 0, 1); if (!cmd) this.sail = 0; to = this.sail * eff * D.max * wind.k; } else if (this.k === 'raft') { this.sail = push > 0 ? 1 : cmd ? this.sail * Math.exp(-.4 * d) : 0; to = push > 0 ? 1.7 + (D.max - 1.7) * eff : push * 1.4; } else to = push * (push > 0 ? D.max : 2.6);
      this.speed += (to - this.speed) * (1 - Math.exp(-(this.k === 'cut' ? .45 : .8) * d)); const v = clamp(Math.abs(this.speed) / 5, 0, 1), t = -sx * (this.k === 'cut' ? .10 + .62 * v : this.k === 'row' ? .85 : .30 + .25 * v) * (this.speed < -.2 ? -1 : 1); this.turn += (t - this.turn) * (1 - Math.exp(-2.2 * d)); this.yaw = wrap(this.yaw + this.turn * d); this.x += fx * this.speed * d; this.z += fz * this.speed * d; if (cmd || Math.abs(this.speed) > .05) this.hit(d); }
    this.st = lerp(this.st, sx, 1 - Math.exp(-5 * d)); this.set = lerp(this.set, this.sail, 1 - Math.exp(-3 * d)); if (this.k === 'row') this.ph += d * (Math.abs(push) > .1 || Math.abs(sx) > .1 ? 3.1 * (push < -.1 ? -1 : 1) : 0); this.float(d); this.dyaw = wrap(this.yaw - oy); this.place(); this.trim(push);
  }
  trim(push) {
    for (const [o, y, sq] of this.sails) { const k = Math.max(.05, this.set); o.matrix.multiplyMatrices(TR(0, y, 0).multiply(new M4().makeScale(1, k, sq ? .3 + .7 * k : 1)).multiply(TR(0, -y, 0)), this.w.geo[o.name].deq); o.matrixWorldNeedsUpdate = true; } void push;
    this.oars.forEach((o, i) => { const s = i ? -1 : 1, a = Math.sin(this.ph) * .55, dip = -.20 + Math.max(0, Math.cos(this.ph)) * .26; o.matrix.multiplyMatrices(TR(s * .74, .50, -.05).multiply(RY(s > 0 ? a : Math.PI - a)).multiply(RZ(dip - .04)), this.w.geo.b_oar.deq); o.matrixWorldNeedsUpdate = true; }); if (this.lid) this.lid.visible = !this.w.uw;
  }
  float(d) {
    const w = this.w, D = this.D, s = Math.sin(this.yaw), c = Math.cos(this.yaw), h = (x, z) => { const X = this.x + x * c + z * s, Z = this.z - x * s + z * c; return Math.max(w.wave(X, Z), w.ground(X, Z) + D.draft); }, l = D.L * .4, b = D.B * .45, F = h(0, l), A = h(0, -l), R = h(b, 0), P = h(-b, 0), a = (F + A + R + P) / 4, pit = Math.atan2(A - F, l * 2) * .9, rol = Math.atan2(R - P, b * 2) * .7 + (this.k === 'raft' ? 0 : -this.turn * this.speed * .03 + (this.k === 'cut' ? this.set * .07 : 0)), n = Math.ceil(d / .02), k = d / n;
    for (let i = 0; i < n; i++) { this.vy += ((a - this.y) * 16 - this.vy * 6) * k; this.y += this.vy * k; this.vp += ((pit - Math.max(0, this.speed) * .006 - this.pitch) * 12 - this.vp * 5) * k; this.pitch += this.vp * k; this.vr += ((rol - this.roll) * 10 - this.vr * 4) * k; this.roll += this.vr * k; }
  }
  hit(d) {
    const w = this.w, D = this.D, s = Math.sin(this.yaw), c = Math.cos(this.yaw); let bx = 0, bz = 0, n = 0; for (const [x, z] of [[0, .5], [0, -.5], [.5, .1], [-.5, .1]]) { const X = this.x + x * D.B * c + z * D.L * s, Z = this.z - x * D.B * s + z * D.L * c; if (w.low - w.ground(X, Z) < D.draft + .12) { bx -= X - this.x; bz -= Z - this.z; n++; } for (const o of w.obst) if (Math.hypot(X - o[0], Z - o[1]) < o[2] * .9) { bx += X - o[0]; bz += Z - o[1]; n++; } for (const b of w.ships) { if (b.on === false || Math.abs(X - b.p.x) > 22 || Math.abs(Z - b.p.z) > 22) continue; const l = new V3(X, b.y + 2, Z).applyMatrix4(b.I), hw = b.half(l.z); if (Math.abs(l.z) < 17.5 && Math.abs(l.x) < hw + .1) { const q = Math.sign(l.x) || 1; bx += q * Math.cos(b.yaw) * 2; bz -= q * Math.sin(b.yaw) * 2; n++; } } }
    this.bump = Math.max(0, (this.bump || 0) - d); if (!n) return; const L = Math.hypot(bx, bz) || 1, v = Math.abs(this.speed); this.x += bx / L * (.8 + v) * d; this.z += bz / L * (.8 + v) * d; this.speed *= Math.exp(-5 * d); if (v > 2 && !this.bump) { this.bump = 1.2; this.onBump?.(v); }
  }
  wire() { return [this.x, this.z, this.yaw, this.speed, this.turn, this.sail, this.st, 0].map(v => Math.round(v * 1000) / 1000); }
}
