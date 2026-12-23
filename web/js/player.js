// First-person body: walking, running, jumping, weight, head movement, and the lantern hand.
import * as T from 'three';
import { clamp, lerp, smooth } from './world.js';
const V3 = T.Vector3, WALK = 4.3, RUN = 7.3, JUMP = 5.4, STEP = .45; export const DEEP = -61;
export class Player {
  constructor(world, input, snd) {
    this.w = world; this.i = input; this.s = snd; this.p = new V3(); this.v = new V3(); this.yaw = 0; this.pitch = 0; this.stam = 1; this.winded = false; this.kg = 0; this.cap = 30; this.ship = null; this.boat = null; this.seat = 0; this.helm = false; this.gun = null; this.locked = false; this.swim = false; this.fence = false; this.active = false; this.lampOn = false; this.lampK = 0; this.panic = false; this.bob = 0; this.stroke = 0; this.trauma = 0; this.swx = this.swy = 0; this.stepD = 0; this.floor = true; this.fall = 0; this.up = 0; this.fov = 72; this.sens = 1; this.surf = 'sand'; this.t = 0; this.bot = null; this.indoor = 0; this.dive = false; this.under = false;
    const c = this.cam = new T.PerspectiveCamera(72, 1, .07, 3600); world.scene.add(c); this.hand = new T.Group(); c.add(this.hand); const g = new T.Group(); g.rotation.set(18 * Math.PI / 180, 8 * Math.PI / 180, 0); this.hand.add(g); this.lan = new T.Group(); this.lan.position.set(0, -.292, -.004); this.hand.add(this.lan);
    const I = new T.Matrix4(); world.mesh('hand', I, { parent: g, cast: false }); world.mesh('lantern', I, { parent: this.lan, cast: false }); this.hand.traverse(o => { o.frustumCulled = false; }); this.lampP = new V3(); this.lampC = new V3(); this.hand.visible = false;
  }
  tick(dt) {
    const i = this.i; this.t += dt; if (this.active) { let [x, y] = i.look(); if (this.grab) { this.grab(x, y); x = y = 0; } const k = .0021 * this.sens * this.cam.fov / 78; this.yaw -= x * k; this.pitch = clamp(this.pitch - y * k, -1.5, 1.5); this.swx += x * .0006; this.swy += y * .0006; if (i.take('lamp')) this.lampOn = !this.lampOn, this.s.play('step_rock1', .25, 1.8); }
    if (this.helm) this.pitch = Math.max(this.pitch, -.32); this.carry(); let n = Math.ceil(dt / .017); for (let k = 0; k < n; k++) this.move(dt / n); i.take('jump'); this.w.dry = !!this.ship || !!this.boat; this.view(dt); this.breathe(dt);
  }
  /** Standing on a ship means moving with it: its motion since last frame is applied to the body first. */
  carry() { if (this.boat) { const b = this.boat; this.p.copy(b.at(this.seat)); this.yaw += b.dyaw; this.v.set(0, 0, 0); this.floor = true; this.speed = 0; return; } const b = this.ship; if (!b) return; if (this.helm) { this.p.set(0, 6.47, -10.98).applyMatrix4(b.M); this.yaw += b.dyaw; } else if (this.gun) { const g = this.gun; this.p.set(g.x - g.s * 1.75, 4.02, g.z).applyMatrix4(b.M); this.yaw += b.dyaw; } else { this.p.applyMatrix4(b.delta); this.yaw += b.dyaw; } if (this.locked) { this.v.set(0, 0, 0); this.floor = true; this.speed = 0; } }
  /** Going under and coming up. Nobody runs out of air in this game: you can stay down as long as you like. */
  breathe(dt) {
    const w = this.w, c = this.cam.position, was = this.under; this.under = this.swim && w.uw; if (this.under && !was) this.s.play('splash', .5, .7); if (!this.under && was && this.swim) this.s.play('splash', .35, 1.2);
    if (this.under && Math.random() < dt * 1.3) this.onBubble?.(c); this.s.muffle(this.under);
  }
  /** Free swimming: you go where you look, Space rises, C sinks. */
  diveTick(d, ax, ay, W) {
    const i = this.i, p = this.p, v = this.v, w = this.w, s = Math.sin(this.yaw), c = Math.cos(this.yaw), run = i.down.run || i.sprint, sp = (run && this.stam > .02 && !this.winded ? 4.6 : 2.9) * (1 - .3 * clamp(this.kg / this.cap, 0, 1)), cp = Math.cos(this.pitch), k = 1 - Math.exp(-2.6 * d), up = (i.down.jump ? 1 : 0) - (i.down.dive ? 1 : 0); this.stam = clamp(this.stam + d * (run && (ax || ay) ? -.08 : .08), 0, 1);
    v.x = lerp(v.x, (ax * c + ay * s * cp) * sp, k); v.z = lerp(v.z, (-ax * s + ay * c * cp) * sp, k); v.y = lerp(v.y, -ay * Math.sin(this.pitch) * sp + up * 2.7 + .06, k); w.col.refresh(p); { const x = p.x, y = p.y, z = p.z; p.x += v.x * d; p.y += v.y * d; p.z += v.z * d; if (w.col.ball(p, 1.38, .46)) { v.x = lerp(v.x, (p.x - x) / d, .5); v.y = lerp(v.y, (p.y - y) / d, .5); v.z = lerp(v.z, (p.z - z) / d, .5); } }
    const G = w.ground(p.x, p.z), lo = G - clamp(W - G - 2.0, 0, 1.0); if (p.y < lo) { p.y = lo; if (v.y < 0) v.y = 0; } if (p.y < DEEP) { p.y = lerp(p.y, DEEP, k); v.y = Math.max(v.y, 0); this.onDeep?.(); }
    this.speed = Math.hypot(v.x, v.y, v.z); this.floor = false; this.fall = 0; this.stroke += d * (.35 + this.speed * .42); if (p.y > W - 1.5 && up >= 0 && !(ay < -.2 && this.pitch < -.25)) this.dive = false;
  }
  swimTick(d, ax, ay, W) {
    const G = this.w.ground(this.p.x, this.p.z), i = this.i; if (!this.dive && W - G > 1.9 && (i.down.dive || (ay < -.3 && this.pitch < -.42))) { this.dive = true; this.v.y = Math.min(this.v.y, -1.6); } if (this.dive) return this.diveTick(d, ax, ay, W);
    const p = this.p, v = this.v, w = this.w, s = Math.sin(this.yaw), c = Math.cos(this.yaw), sp = this.i.down.run || this.i.sprint ? 4.4 : 3, k = 1 - Math.exp(-3 * d); v.x = lerp(v.x, (ax * c + ay * s) * sp, k); v.z = lerp(v.z, (-ax * s + ay * c) * sp, k); v.y += ((W - 1.38 - p.y) * 9 - v.y * 4.5) * d; w.col.refresh(p); p.x += v.x * d; p.z += v.z * d; p.y += v.y * d; w.col.push(p); const g = w.ground(p.x, p.z); if (p.y < g) p.y = g; this.floor = false; this.fall = 0; this.speed = Math.hypot(v.x, v.z); this.stepD += this.speed * d; if (this.stepD > 2.6) { this.stepD = 0; this.s.play('splash', .16, 1.5); } this.bob += d * 1.5;
  }
  move(d) {
    if (this.zip?.(d)) return;
    const i = this.i, w = this.w, col = w.col, p = this.p, v = this.v; let [ax, ay] = this.active ? i.axis() : [0, 0], run = this.active && (i.down.run || i.sprint) && ay < .2;
    if (this.bot) { const x = this.bot.x - p.x, z = this.bot.z - p.z; this.yaw = Math.atan2(-x, -z); ax = 0; ay = -1; run = this.bot.run; }
    if (this.locked) { i.hits.jump = 0; return; } const W = this.ship || this.iced?.() ? -99 : w.wave(p.x, p.z), deep = W - p.y; if (!this.ship && (deep > 1.25 || (this.swim && deep > 1.05))) { if (!this.swim) { this.swim = true; this.glide = false; if (this.v.y < -3) this.s.play('splash', .9); } return this.swimTick(d, ax, ay, W); } this.swim = this.dive = false; const a = Math.hypot(ax, ay); if (this.winded && this.stam > .35) this.winded = false; run = run && !this.winded && a > .1; this.stam = clamp(this.stam + d * (run ? -1 / (this.panic || this.fed || this.quick ? 26 : 13) : a < .1 ? .16 : .11), 0, 1); if (this.stam <= 0) this.winded = true;
    const sp = (run ? RUN * (this.quick ? 1.16 : 1) : WALK) * (this.slow || 1) * (1 - .38 * clamp(this.kg / this.cap, 0, 1)), s = Math.sin(this.yaw), c = Math.cos(this.yaw), dx = (ax * c + ay * s) * sp, dz = (-ax * s + ay * c) * sp, k = 1 - Math.exp(-(this.floor ? 11 : this.glide ? .55 : 2.5) * d); v.x = lerp(v.x, dx, k); v.z = lerp(v.z, dz, k);
    if (this.floor && this.active && i.hits.jump) { i.hits.jump = 0; v.y = JUMP; this.floor = false; this.stam = Math.max(this.stam - .06, 0); } if (!this.floor) { v.y -= 15 * d; this.fall = Math.min(this.fall, v.y); }
    col.refresh(p); let mx = v.x * d, mz = v.z * d;
    if (this.surf === 'sand' || this.surf === 'wet') { const e = .4, gx = (w.ground(p.x + e, p.z) - w.ground(p.x - e, p.z)) / (2 * e), gz = (w.ground(p.x, p.z + e) - w.ground(p.x, p.z - e)) / (2 * e), g = Math.hypot(gx, gz); if (g > 1.25) { const u = (mx * gx + mz * gz) / g; if (u > 0) { mx -= u * gx / g; mz -= u * gz / g; } mx -= gx / g * 3 * d; mz -= gz / g * 3 * d; } }
    const ox = p.x, oz = p.z; p.x += mx; p.z += mz; if (this.fence) { p.x = clamp(p.x, -246, 246); p.z = clamp(p.z, -296, 285); } p.vyCap = false; col.push(p); if (p.vyCap && v.y > 0) v.y = 0; if (v.y > 0) { const h = col.headroom(p, .9 + v.y * d); if (h) v.y = 0; }
    const down = this.floor ? STEP : Math.max(.05, -v.y * d + .02), f = col.floor(p, STEP, down); if (this.floor || v.y <= 0) {
      if (f.y >= p.y - down && f.y <= p.y + STEP + (f.surf === 'sand' ? 3 : .05)) { const dy = f.y - p.y; if (Math.abs(dy) > .12 && this.floor) this.up += dy; if (!this.floor && this.fall < -4) { this.trauma = Math.min(1, this.trauma + .06 * -this.fall); this.step(1); } p.y = f.y; v.y = 0; this.floor = true; this.glide = false; this.fall = 0; this.surf = f.surf === 'sand' && p.y < 1 ? 'wet' : f.surf; const b = f.it?.ship; if (b) this.ship = b; else if (this.ship) this.ship = null; }
      else { this.floor = false; const b = this.ship; if (b) { const l = p.clone().applyMatrix4(b.I); if (Math.abs(l.x) > b.half(l.z) + .3 || Math.abs(l.z) > 17.4 || l.y < .5) this.ship = null; } p.y += v.y * d; }
    } else p.y += v.y * d;
    const g = w.ground(p.x, p.z); if (p.y < g - .5) { p.y = g; v.y = 0; this.floor = true; }
    const m = Math.hypot(p.x - ox, p.z - oz) / d; this.speed = m; if (this.floor && m > .6) { this.stepD += m * d; this.bob += m * d * (run ? 1.75 : 2.05); if (this.stepD > (run ? 2.45 : 1.65)) { this.stepD = 0; this.step(run ? .85 : .5); } }
  }
  step(v) { this.s.play(`step_${this.surf}${Math.random() * 4 | 0}`, v * .55, .9 + Math.random() * .2); }
  /** A shove to the head that springs back. */
  nudge(x, y, z) { const K = this.kick ||= [0, 0, 0, 0, 0, 0]; K[3] += x * 26; K[4] += y * 26; K[5] += z * 26; }
  view(d) {
    const c = this.cam, e = r => 1 - Math.exp(-r * d), t = this.t, b = this.bob; this.up = lerp(this.up, 0, e(13)); this.trauma = Math.max(this.trauma - d * .9, 0); const tr = this.trauma ** 2, amp = clamp((this.speed || 0) / RUN, 0, 1), s = Math.sin(this.yaw), k = Math.cos(this.yaw), bx = Math.cos(b) * .03 * amp, dv = this.dive ? 1 : 0; this.dk = lerp(this.dk || 0, dv, e(4));
    c.position.set(this.p.x + bx * k, this.p.y + 1.62 - this.up + Math.abs(Math.sin(b)) * .055 * amp - .02 * amp, this.p.z - bx * s); this.back = clamp((this.back || 0) + (this.helm ? 1 : -1.6) * d / .9, 0, 1); { const h = smooth(0, 1, this.back); const q = this.ship, r = q ? q.yaw : 0; const g = ((q?.S || 1) - 1) * h; c.position.x -= Math.sin(r) * (.55 * h + g); c.position.z -= Math.cos(r) * (.55 * h + g); c.position.y += .60 * h + g * 1.9; } c.rotation.order = 'YXZ'; c.rotation.set(this.pitch + Math.sin(t * 23) * .022 * tr, this.yaw + Math.sin(t * 19 + 2) * .022 * tr, Math.sin(t * 21 + 4) * .03 * tr - Math.cos(b) * .004 * amp + this.dk * (Math.sin(this.stroke * 2.4) * .022 + Math.sin(t * .6) * .012)); c.position.y += this.dk * Math.sin(this.stroke * 4.8) * .03; if (this.ship || this.boat) { const q = this.ship || this.boat, r = this.yaw - q.yaw, cr = Math.cos(r), sr = Math.sin(r); c.rotation.x += (q.pitch * cr + q.roll * sr) * -.55 * -1 * (cr < 0 ? 1 : 1); c.rotation.z += (q.roll * cr - q.pitch * sr) * .55; }
    const zoom = this.active && this.i.zoom && !this.quiet, tall = c.aspect < 1 ? 12 : 0, f = lerp(c.fov, zoom ? 22 : this.scope ? this.scope.fov : this.fov + tall + (this.helm ? 11 : 0) + 5 * clamp(((this.speed || 0) - WALK) / 3, 0, 1), e(9)); if (Math.abs(f - c.fov) > .01) { c.fov = f; c.updateProjectionMatrix(); }
    this.swx = clamp(lerp(this.swx, 0, e(7)), -.08, .08); this.swy = clamp(lerp(this.swy, 0, e(7)), -.08, .08); this.lampK = clamp(this.lampK + (this.lampOn && !zoom ? 1 : -1) * d * 3.2, 0, 1); const l = smooth(0, 1, this.lampK), h = this.hand; h.visible = l > .01;
    const sq = clamp(c.aspect / 1.6, .42, 1); h.position.set(-.34 * sq - this.swx * .6 + Math.cos(b) * .012 * amp, -.075 - .55 * (1 - l) + this.swy * .5 - Math.abs(Math.sin(b)) * .018 * amp, -.6); h.rotation.set(-this.pitch * .35 + .05, this.swx * 1.4, 0); this.lan.rotation.set(Math.sin(b * .5) * .13 * amp + Math.sin(t * 1.3) * .02 - this.pitch * .5, 0, Math.cos(b * .5) * .16 * amp + this.swx * 2);
    { const K = this.kick ||= [0, 0, 0, 0, 0, 0], q = d; for (let i = 0; i < 3; i++) { K[i + 3] += (-170 * K[i] - 19 * K[i + 3]) * q; K[i] += K[i + 3] * q; } c.rotation.x += K[0]; c.rotation.y += K[1]; c.rotation.z += K[2]; }
    c.updateMatrixWorld(true); this.lampP.set(.02, -.2, -.12); h.localToWorld(this.lampP); this.lampC.set(1, .66, .36).multiplyScalar(l * (6.5 + .5 * Math.sin(t * 11) + .16 * Math.sin(t * 17.3))); this.w.lamp = h.visible ? { p: this.lampP, c: this.lampC } : null;
  }
}
