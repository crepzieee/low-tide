// What you fight with: blades you swing, a bow you draw, guns you load. hands.js moves the arms, foes.js runs whoever is on the other end.
import * as T from 'three';
import { clamp, lerp, smooth } from './world.js';
import { Hands, MOVES } from './hands.js';
import { EL } from './wild.js';
import { Foes, KIND, shape } from './foes.js';
import { Quiver } from './quiver.js';
const V3 = T.Vector3, r2 = v => Math.round(v * 100) / 100, C = (r, g, b) => new V3(r, g, b);
/** name, model, kind, damage, reach (or range), price at the smith's (0: not for sale), rarity in chests, words, extras */
export const ARMS = {
  rust: { name: 'Rusted cutlass', m: 'w_rust', kind: 'blade', dmg: 1, reach: 2.5, price: 0, odd: 0, tip: .74, text: 'Older than your ship and nearly as sharp.' },
  cutlass: { name: "Officer's cutlass", m: 'w_cutlass', kind: 'blade', dmg: 1.6, reach: 2.6, price: 350, odd: 18, tip: .82, text: 'Brass guard, clean edge. Somebody loved this.' },
  sabre: { name: 'Duelist sabre', m: 'w_sabre', kind: 'blade', dmg: 2.1, reach: 2.75, price: 1100, odd: 5, tip: .88, text: 'Light, long and quick. The fastest blade money buys.' },
  axe: { name: 'Boarding axe', m: 'w_axe', kind: 'axe', dmg: 3, reach: 2.5, price: 700, odd: 14, tip: .54, text: 'Slow. It only has to land once.' },
  bow: { name: 'Yew longbow', m: 'w_bow', kind: 'bow', dmg: 2.6, reach: 90, price: 450, odd: 10, ammo: 'arrow', text: 'Hold to draw, let go to loose. Quiet, never misfires, and you can pull your arrows back out.' },
  pistol: { name: 'Flintlock pistol', m: 'w_pistol', kind: 'pistol', dmg: 4, reach: 55, price: 600, odd: 12, ammo: 'ball', load: 1.9, spread: .012, grip: [.085, .065], barrel: .36, text: 'One lead ball, then a long wait. Powder will not burn under water.' },
  blunder: { name: 'Blunderbuss', m: 'w_blunder', kind: 'long', dmg: 1.25, reach: 17, price: 1400, odd: 4, ammo: 'ball', load: 2.5, spread: .085, pellets: 8, grip: [.11, .055], barrel: .52, text: 'A fistful of metal balls out of a brass bell. Stand close.' },
  musket: { name: 'Long musket', m: 'w_musket', kind: 'long', dmg: 7.5, reach: 160, price: 1900, odd: 2, ammo: 'ball', load: 3.1, spread: .002, grip: [.11, .055], barrel: 1.0, scope: 34, text: 'Reaches the far end of a beach. Right mouse steadies it.' },
  trident: { name: 'Drowned trident', m: 'w_trident', kind: 'thrust', dmg: 2.3, reach: 3.7, price: 0, odd: 6, tip: 1.1, text: 'Longest reach there is, and it does not slow down under water.' },
  scimitar: { name: 'Corsair scimitar', m: 'w_scimitar', kind: 'blade', dmg: 2.5, reach: 2.7, price: 1700, odd: 4, tip: .84, text: 'Wide and hungry. Cuts deeper than the sabre and nearly as fast.' },
  rapier: { name: "Admiral's rapier", m: 'w_rapier', kind: 'thrust', dmg: 2.4, reach: 3.3, price: 2200, odd: 3, tip: 1.0, text: 'All point. Reaches them before they reach you.' },
  great: { name: 'Gravedigger', m: 'w_great', kind: 'axe', dmg: 4.6, reach: 3.2, price: 0, odd: 0, tip: 1.05, text: 'A sword the size of a door. Every swing breaks a guard.' },
  frost: { name: 'Hoarfrost', m: 'w_frost', kind: 'blade', dmg: 3.1, reach: 2.85, price: 0, odd: 0, tip: .90, el: 2, glow: [.35, .85, 1.6], text: 'Whatever it cuts slows down. Burning things hate it.' },
  venom: { name: 'Widowmaker', m: 'w_venom', kind: 'blade', dmg: 2.9, reach: 2.8, price: 0, odd: 0, tip: .84, el: 3, glow: [.35, 1.5, .2], text: 'One scratch, then wait.' },
  ember: { name: "The Devil's own", m: 'w_ember', kind: 'blade', dmg: 4.2, reach: 2.9, price: 0, odd: 0, tip: .90, el: 1, glow: [1.8, .55, .08], text: 'Sets the dead on fire. You beat him for it, so you may as well enjoy it.' },
  tide: { name: 'Tidecaller', m: 'w_tide', kind: 'blade', dmg: 3.4, reach: 2.9, price: 0, odd: 0, tip: .90, glow: [.25, 1, .85], text: 'It hums when the sea is near. It is always humming.' } };
export const NAMES = Object.keys(ARMS), AMMO = { ball: ['lead balls', 12, 60, 40], arrow: ['arrows', 12, 45, 40] };   // what, how many in a bundle, price, most you can carry

/** What blades, grips and bones are made of. Has to run before anything that uses them is drawn. */
export function forge(w) {
  const D = w.def, cp = (n, o) => () => { const m = D[n](); m.defines = { ...m.defines, HELD: 1 }; for (const k in o) m.uniforms[k].value = o[k]; return m; };
  Object.assign(D, { steel: cp('iron', { uTint: C(1.25, 1.29, 1.35), uRough: .26, uMetal: .62, uRust: 0, uCs: 1 }), rusty: cp('iron', { uTint: C(.95, .80, .66), uRough: .62, uMetal: .55, uRust: .85, uCs: 1 }), rust2: cp('iron', { uTint: C(1.05, 1.0, .95), uRough: .42, uMetal: .6, uRust: .42, uCs: 1 }), wrap: cp('leather', { uTint: C(1.1, 1.1, 1.1), uRough: .75, uCs: 1 }), haft: cp('leather', { uTint: C(1.1, 1.1, 1.1), uRough: .42, uCs: 1 }), tide: cp('iron', { uTint: C(1.2, 1.2, 1.2), uRough: .12, uMetal: .5, uRust: 0, uCs: 1, uGlow: .9 }), eyes: cp('pane', { uTint: C(.12, 1, .55), uGlow: 2.2 }), rag: cp('coat', { uTint: C(1, 1, 1), uCs: 1 }), bones: D.sponge });
}

export class Arms {
  constructor(game, sea) {
    const w = game.w; Object.assign(this, { G: game, w, sea, O: game.sail, p: game.p, hud: game.hud, s: game.s, i: game.i, have: [], held: '', out: false, cool: 0, k: 0, hp: 1, calm: 0, ammo: { ball: 0, arrow: 0 }, full: {}, buf: 0, combo: 0, comboT: 0, block: 0, aim: 0, pull: 0, snap: 0, rec: 0, loadT: 0, hold: 0, sackK: 0 }); game.arms = this;
    this.h = new Hands(w, this.p.cam); this.F = new Foes(this); this.ballM = []; this.quiver = new Quiver(this);
  }
  get crew() { return this.G.crew; } get guest() { return !!this.crew?.guest; } get foes() { return this.F.l; } set foes(l) { this.F.l = l; }
  get a() { return ARMS[this.tool ? 'axe' : this.held]; } get sharks() { return this.F.l.filter(f => f.k === 'shark'); }
  /** What others see your arm doing: 0 nothing, 1.. a kind of swing. */
  get sw() { return this.h.busy && this.h.mvn !== 'raise' ? this.h.u : this.rec > .5 ? .5 : 0; }
  wire() { return this.F.wire(); } hear(l) { this.F.hear(l); } hurtFoe(...a) { this.F.hurt(...a); } woke(x, z) { this.F.woke(x, z); }

  // ---- what you own ----
  load(s) { this.have = (s?.arms || []).filter(a => ARMS[a]); if (!this.have.length) this.have = ['rust']; this.held = this.have.includes(s?.held) ? s.held : this.have[0]; this.ammo = { ball: clamp(s?.ammo?.ball | 0, 0, 40), arrow: clamp(s?.ammo?.arrow | 0, 0, 40) }; this.full = {}; for (const n of this.have) if (ARMS[n].load && this.ammo.ball) { this.full[n] = true; this.ammo.ball--; } this.out = false; this.hp = 1; this.calm = 9; this.F.clear(); this.quiver.clear(); this.draw(); }
  /** Arrows still sticking in something come home with you when you save. */
  dump() { const b = { ...this.ammo }; b.arrow = Math.min(40, b.arrow + this.quiver.out); b.ball = Math.min(40, b.ball + Object.values(this.full).filter(Boolean).length); return b; }
  roll() { const l = NAMES.filter(n => ARMS[n].odd && !this.have.includes(n)); let t = Math.random() * l.reduce((a, n) => a + ARMS[n].odd, 0); for (const n of l) if ((t -= ARMS[n].odd) <= 0) return n; return l[0]; }
  /** Called when a chest opens in your hands. */
  open(l) { const c = l.kind === 'sunken' ? .28 : l.kind === 'buried' ? .30 : l.kind === 'locked2' ? .45 : .10; if (Math.random() < c) { const n = this.roll(); if (n) { setTimeout(() => this.G.state !== 'title' && this.give(n), 500); return; } } const k = this.have.includes('bow') && Math.random() < .5 ? 'arrow' : 'ball'; if (this.have.some(n => ARMS[n].ammo === k) && Math.random() < .5) this.stock(k, 6); }
  stock(k, n) { const m = Math.min(n, AMMO[k][3] - this.ammo[k]); if (m <= 0) return false; this.ammo[k] += m; this.hud.gain(`${m} ${AMMO[k][0]}`); return true; }
  give(n, quiet) { if (this.have.includes(n)) return; this.have.push(n); this.G.gear.put(n); const A = ARMS[n]; if (A.ammo) this.ammo[A.ammo] = Math.max(this.ammo[A.ammo], 12); this.held = n; this.out = true; this.k = 0; this.draw(); if (!quiet) this.hud.big(A.name, A.text); this.s.play('clang', .7); this.G.say('arms', this.G.i.touch ? 'Tap the bar at the bottom to change weapon.' : 'Number keys or the wheel change weapon. Tab opens your bag.'); this.G.save(); }
  /** Puts the held thing into the picture. */
  draw() { const a = this.a; if (!a) return; this.h.halt(); this.h.cur = this.h.cur.map((v, i) => v + (i === 1 ? -.25 : 0)); this.pull = this.snap = this.rec = this.aim = 0; this.nocked = false; this.loadT = 0; this.combo = 0; this.h.give(a.m); }
  pick(n) { if (this.held === n && this.out) { this.out = false; this.s.play('swing', .3, .7); return; } this.held = n; this.out = true; this.k = Math.min(this.k, .25); this.draw(); this.s.play('swing', .35, .85); }
  get free() { const p = this.p; return !p.helm && !p.gun && !p.boat && !this.O.craft.pick && !this.O.cabin.pick && this.G.state === 'play'; }
  get drawn() { return this.out && !!this.held && this.free; }

  // ---- every frame, yours ----
  me(d) {
    const i = this.i, p = this.p, h = this.h, tool = this.O.craft.chop > 0; if (tool !== !!this.tool) { this.tool = tool; this.k = tool ? .4 : 0; this.draw(); } this.cool = Math.max(0, this.cool - d); this.snap = Math.max(0, this.snap - d * 3); this.rec = Math.max(0, this.rec - d * 3.4); this.comboT -= d; this.buf = Math.max(0, this.buf - d); if (this.comboT < 0) this.combo = 0;
    if (tool) { this.k = clamp(this.k + d * 6, 0, 1); if (!h.busy) { h.play('chop'); this.done = false; this.s.play('swing', .3, .8); } if (!this.done && h.u > .42) { this.done = true; h.stop = .05; this.O.craft.thunk(); } this.show(d); return; }
    if (p.active) this.G.gear.keys(i); if (p.active && this.have.length && this.free) { if (i.take('away')) { this.out = !this.out; if (this.out) this.draw(); this.s.play('swing', .3, .7); } const sw = i.take('swap') ? 1 : i.take('swapb') ? -1 : 0; if (sw) { const l = this.G.gear.blades; this.pick(this.out ? l[(l.indexOf(this.held) + sw + l.length) % l.length] : this.held); if (!this.out) this.out = true; } }
    // a click with empty hands draws, if there is somebody to draw on
    if (!this.out && this.free && p.active && i.hits.fire && !i.zoom && this.held && !this.O.cabin.carry) { i.hits.fire = 0; this.out = true; this.draw(); this.s.play('swing', .4, .9); }
    const on = this.drawn, a = this.a; this.k = clamp(this.k + (on ? d : -d) * 4.5, 0, 1); p.quiet = on; const live = on && p.active && this.k > .5, fire = live && i.hits.fire, held = live && i.down.fire, right = live && i.zoom; if (fire) i.hits.fire = 0; p.scope = 0;
    if (a && live) (a.kind === 'bow' ? this.archer : a.load ? this.gunner : this.sword).call(this, d, a, fire, held, right); else { this.block = Math.max(0, this.block - d * 6); this.aim = Math.max(0, this.aim - d * 6); this.pull = 0; this.hold = 0; } this.show(d);
  }
  /** Three cuts that run into each other, the last one with both feet behind it. Hold the button for one big swing. Right mouse guards. */
  sword(d, a, fire, held, right) {
    const h = this.h, p = this.p, m = h.mv, wet = p.under && this.held !== 'trident' ? .62 : 1; h.len && m && (h.lenK = wet); if (fire) this.buf = .28; this.hold = held && !m ? this.hold + d : 0; this.block = clamp(this.block + (right && (!m || h.u > m.chain) ? 7 : -7) * d, 0, 1); if (right && m && h.u > (m.chain || 1)) h.halt(); if (this.buf > 0 && right) this.buf = 0;
    const can = !m || h.mvn === 'raise' || h.u >= m.chain; if (h.mvn === 'raise' && m) { this.power = Math.min(1, this.power + d / .55); if (!held) { this.swing('heavy', a, 1 + this.power); this.power = 0; } else if (this.power >= 1) h.cur[0] += Math.sin(p.t * 70) * .0016; return; }
    if (this.buf > 0 && can && this.block < .3) { this.buf = 0; const k = this.combo; this.swing(a.kind === 'thrust' ? 'jab' : a.kind === 'axe' ? (k % 2 ? 'cut3' : 'heavy') : ['cut1', 'cut2', 'cut3'][k % 3], a, 1); this.combo = k + 1; }
    else if (held && !m && this.hold > .20 && a.kind !== 'thrust' && this.block < .1) { h.play('raise'); this.power = 0; }
    if (m?.hit && !this.over) this.sweep(d, a);
  }
  swing(n, a, pow) {
    const h = this.h, m = h.play(n, this.held), p = this.p; if (p.under && this.held !== 'trident') h.len *= 1.6; this.pow = pow * (n === 'cut3' ? 1.6 : n === 'heavy' && a.kind !== 'axe' ? 1.15 : 1); this.big = !!m.big; this.over = false; this.struck = new Set(); this.wall = false; this.comboT = h.len + .55; this.whoosh = false; this.crew?.act('swing', Object.keys(MOVES).indexOf(n));
    // step into it when someone is just out of reach
    if (!p.locked && !p.swim) { const t = this.target(a.reach + 1.7, .72); if (t) { const v = this.F.body(t).sub(p.cam.position), L = Math.hypot(v.x, v.z), k = clamp((L - a.reach * .72) * 3.1, 0, 4.2); p.v.x += v.x / L * k; p.v.z += v.z / L * k; } else if (p.floor && (p.speed || 0) < 5) { p.v.x -= Math.sin(p.yaw) * 1.1; p.v.z -= Math.cos(p.yaw) * 1.1; } }
  }
  /** The one you mean to hit. */
  target(R, cone) { const [e, f] = this.look(); let b = null, bs = cone; for (const q of this.foes) { if (q.hp <= 0 || q.rise < .5) continue; const v = this.F.body(q).sub(e), L = v.length(); if (L > R + (KIND[q.k].fat || 0)) continue; const s = v.dot(f) / L - L * .01; if (s > bs) { bs = s; b = q; } } return b; }
  look() { const c = this.p.cam; return [c.position.clone(), new V3(0, 0, -1).applyQuaternion(c.quaternion)]; }
  /** Everyone the edge passes gets it at the moment it passes them, not before. */
  sweep(d, a) {
    const h = this.h, m = h.mv, u = h.u, [u0, u1] = m.hit, p = this.p; if (!this.whoosh && u > u0 - .06) { this.whoosh = true; this.s.play('swing', this.big ? .75 : .55, (a.kind === 'axe' ? .72 : this.big ? .82 : 1.06) + Math.random() * .1); p.nudge(m.kick[0], m.kick[1], m.kick[2]); if (h.mvn === 'heavy' && this.pow > 1.9) this.G.more.powers.loose(this.held); }
    // the arm helps you a little: the view leans toward the one you are swinging at
    if (u < u1) { const t = this.target(a.reach + .9, .80); if (t) { const v = this.F.body(t).sub(p.cam.position), e = Math.atan2(-v.x, -v.z) - p.yaw, w = Math.atan2(Math.sin(e), Math.cos(e)); p.yaw += clamp(w, -1, 1) * (1 - Math.exp(-4.2 * d)); } }
    if (u < u0) return; const [e, f] = this.look(), k = clamp((u - u0) / (u1 - u0), 0, 1), half = m.side ? .95 : .38, at = m.side ? m.side * half * (1 - 2 * k) : 0, yw = Math.atan2(-f.x, -f.z); let n = 0;
    for (const q of this.foes) { if (q.hp <= 0 || q.rise < .45 || this.struck.has(q.id)) continue; const v = this.F.body(q).sub(e), L = v.length(), fat = KIND[q.k].fat || 0; if (L > a.reach + .15 + fat) continue; const b = Math.atan2(-v.x, -v.z) - yw, side = -Math.atan2(Math.sin(b), Math.cos(b)); if (Math.abs(side) > half + fat * .3 && L > 1.1) continue; if (Math.abs(v.y) > 1.5 + fat && v.dot(f) / L < .55) continue; if (m.side && (m.side > 0 ? side < at - .06 : side > at + .06)) continue; if (this.w.col.cast(e, v.clone().divideScalar(L), L - .4)) continue; this.struck.add(q.id); this.land(q, a.dmg * this.pow, f, m); n++; if (a.kind === 'thrust' || this.struck.size > 3) break; }
    if (!n && !this.wall && !this.struck.size && k > .35) { const c = this.w.col.cast(e, f, Math.min(a.reach - .5, 1.75)); if (c) { this.wall = true; const q = e.clone().addScaledVector(f, c.d - .06); h.stop = .07; this.s.play('clang', .45, 1 + Math.random() * .2); this.sparks(q, f, 12); p.nudge(.012, 0, -.01); } }
    if (u >= u1) this.over = true;
  }
  sparks(q, f, n) { for (let i = 0; i < n; i++) this.O.fx.add(q.x, q.y, q.z, -f.x * 1.5 + (Math.random() - .5) * 5, 1 + Math.random() * 3, -f.z * 1.5 + (Math.random() - .5) * 5, .22 + Math.random() * .25, .055, .01, 3, 9, 1); }
  land(q, dmg, f, m) {
    const h = this.h, p = this.p, big = this.big, tough = KIND[q.k].tough; h.stop = big ? .125 : .072; this.F.freeze(q, big ? .13 : .08); p.nudge(m.kick[0] * -.5, m.kick[1] * -.6, 0); p.trauma = Math.min(1, p.trauma + (big ? .24 : .13)); const c = this.F.body(q), e = p.cam.position, hit = c.clone().lerp(e, clamp(.38 / c.distanceTo(e), 0, .5)); hit.y = lerp(hit.y, e.y - .15, .5);
    this.s.at('hit', c, 1, 9); this.s.at('smash', c, big ? .55 : .25, 7); if (tough) this.s.at('clang', c, .4, 7); this.chips(q, hit, f, m.side || 0, big); this.wound(q, dmg, f, big ? 2 : 1, m.side || 0);
  }
  /** Bone chips fly the way the blade was going. */
  chips(q, c, f, side, big) { const fx = this.O.fx; if (KIND[q.k].wet) { for (let i = 0; i < 12; i++) fx.add(c.x, c.y, c.z, (Math.random() - .5) * 2, (Math.random() - .3), (Math.random() - .5) * 2, 2.4, .25, 1.6, 6, 0, .75, 0); return; } const rx = -f.z, rz = f.x, s = -side * 3.6; for (let i = 0; i < (big ? 22 : 13); i++) { const v = .5 + Math.random(); fx.add(c.x, c.y + (Math.random() - .5) * .3, c.z, (rx * s + f.x * 1.6) * v + (Math.random() - .5) * 2.2, .6 + Math.random() * 3, (rz * s + f.z * 1.6) * v + (Math.random() - .5) * 2.2, .75 + Math.random() * .5, .05 + Math.random() * .08, .05, 5, 11, 1, KIND[q.k].dark || 0); } for (let i = 0; i < 4; i++) fx.add(c.x, c.y, c.z, rx * s * .3 + (Math.random() - .5), Math.random() * .6, rz * s * .3 + (Math.random() - .5), .55, .18, .75, 1, 0, .45, .25); fx.add(c.x, c.y, c.z, 0, 0, 0, .10, big ? .85 : .55, .15, 3, 0, .9); if (KIND[q.k].tough) this.sparks(c, f, 9); }

  /** Draw while held, loose on release. A half draw flies like a half draw. */
  archer(d, a, fire, held, right) {
    const p = this.p, n = this.ammo.arrow; if (fire && !n) { this.hud.say(this.quiver.out ? 'No arrows left. Go and pull out the ones you shot.' : 'No arrows left. The weapon seller at home has more.'); this.s.play('step_wood1', .4, 1.6); } if (!this.nocked && n && this.cool <= 0) this.nocked = true; const drawing = held && this.nocked && !p.under; if (held && p.under && this.nocked && fire) this.hud.say('Not under water.'); this.aim = clamp(this.aim + (drawing || right || this.snap > .3 ? 5 : -4) * d, 0, 1);
    if (drawing && this.aim > .5) { if (!this.pull) this.s.play('step_wood2', .35, .6); this.pull = Math.min(1, this.pull + d / .62); } else if (this.pull > 0 && !held) { if (this.pull > .18) this.loose(a, this.pull); this.pull = 0; } p.scope = this.aim * (right ? 40 : 60) > 20 ? { fov: lerp(p.fov, right ? 44 : p.fov - 9, this.aim), k: this.aim } : 0; p.slow = this.pull > .2 ? .55 : 1;
  }
  loose(a, k) { const [e, f] = this.look(), v = f.clone().multiplyScalar(18 + 42 * k), r = new V3(f.z, 0, -f.x).normalize(), q = e.clone().addScaledVector(f, .55).addScaledVector(r, .03); q.y -= .05; this.ammo.arrow--; this.nocked = false; this.cool = .42; this.snap = 1; this.s.play('swing', .5, 1.6); this.s.play('step_wood0', .5, 1.9); this.p.nudge(.006, 0, 0); this.fly(q, v, a.dmg * (.35 + .65 * k * k) * (k >= 1 ? 1.15 : 1), true); this.crew?.act('arrow', q.toArray().map(r2), v.toArray().map(r2)); }
  fly(q, v, dmg, mine) { this.quiver.fly(q, v, dmg, mine); }

  /** One pull, a lot of smoke, then the long business of loading it again. */
  gunner(d, a, fire, held, right) {
    const p = this.p, n = this.held; this.aim = clamp(this.aim + (right && this.loadT <= 0 ? 6 : -5) * d, 0, 1); p.scope = this.aim > .02 ? { fov: lerp(p.fov, a.scope || (a.kind === 'pistol' ? 52 : 56), smooth(0, 1, this.aim)), k: this.aim } : 0; p.slow = right ? .6 : 1;
    if (this.loadT > 0) { if (p.under) return; this.loadT -= d; const k = 1 - this.loadT / a.load; for (const [t, s, r] of [[.22, 'step_sand1', 1.8], [.45, 'step_wood2', 1.5], [.62, 'step_wood1', 1.4], [.92, 'step_rock1', 1.7]]) if (this.lk < t && k >= t) this.s.play(s, .5, r); this.lk = k; if (this.loadT <= 0) { this.full[n] = true; this.ammo.ball--; } return; }
    if (!this.full[n] && this.rec < .1) { if (this.ammo.ball > 0) { this.loadT = a.load; this.lk = 0; } else if (fire) { this.hud.say('Nothing to load. The weapon seller at home has lead balls.'); this.s.play('step_rock1', .5, 1.8); } return; }
    if (fire && this.full[n]) { if (p.under) { this.hud.say('Wet powder. Not down here.'); return; } this.full[n] = false; this.rec = 1; this.shoot(a); }
  }
  shoot(a) {
    const [e, f] = this.look(), fx = this.O.fx, p = this.p, r = new V3(-f.z, 0, f.x).normalize(), q = e.clone().addScaledVector(f, .75).addScaledVector(r, .12 * (1 - this.aim)); q.y -= .10; const big = !!a.pellets, sp = a.spread * (1 + 1.6 * (1 - this.aim) + clamp((p.speed || 0) / 7, 0, 1)); this.s.play('cannon', big ? .8 : .6, big ? 1.35 : a.scope ? 1.6 : 1.9); p.trauma = Math.min(1, p.trauma + (big ? .5 : .32)); p.nudge(big ? .055 : .034, (Math.random() - .5) * .012, .008); if (!p.locked) { p.v.x -= f.x * (big ? 3.2 : 1.2); p.v.z -= f.z * (big ? 3.2 : 1.2); }
    for (let i = 0; i < (big ? 18 : 11); i++) fx.add(q.x, q.y, q.z, f.x * (1.5 + i * .55) + (Math.random() - .5) * (big ? 2 : 1), f.y * (1.5 + i * .55) + Math.random() * .7, f.z * (1.5 + i * .55) + (Math.random() - .5) * (big ? 2 : 1), 1.5, .15, big ? 1.8 : 1.3, 1, -.2, .6, .1); for (let i = 0; i < 3; i++) fx.add(q.x + f.x * i * .14, q.y + f.y * i * .14, q.z + f.z * i * .14, f.x * 3, f.y * 3, f.z * 3, .08, (big ? .75 : .5) - i * .12, .2, 3, 0, 1); this.sparks(q, f.clone().negate(), 8); this.w.flash?.(q, big ? 9 : 6); this.G.more.noise(e, 60); this.crew?.act('bang', q.toArray().map(r2), f.toArray().map(r2), big ? 1 : 0);
    const sum = new Map(); for (let k = 0; k < (a.pellets || 1); k++) { const u = f.clone().add(new V3((Math.random() - .5) * 2 * sp, (Math.random() - .5) * 2 * sp, (Math.random() - .5) * 2 * sp)).normalize(), wall = this.w.col.cast(e, u, a.reach); let bd = wall ? wall.d : a.reach, best = null, head = false; for (const o of this.foes) { if (o.hp <= 0 || o.rise < .5) continue; const [, HH, WW] = KIND[o.k].wet ? [0, 1, .9] : shape(o.k), b = this.F.body(o), v = b.clone().sub(e), t = v.dot(u); if (t < 0 || t > bd + .3) continue; const at = e.clone().addScaledVector(u, t); if (Math.hypot(at.x - b.x, at.z - b.z) > WW + .02 + t * .002 || Math.abs(at.y - b.y) > HH + .03) continue; bd = t; best = o; head = !KIND[o.k].wet && at.y > b.y + .47 * HH; } if (best) { const s = sum.get(best) || { d: 0, h: false }; s.d += a.dmg * (head ? 1.6 : 1) * (big ? clamp(1.25 - bd / 20, .35, 1) : 1); s.h ||= head; sum.set(best, s); } else { let D = wall ? wall.d : 0; if (!D) for (let t = 2; t < Math.min(a.reach, 70); t += 1.2) { const at = e.clone().addScaledVector(u, t); if (at.y < this.w.ground(at.x, at.z)) { D = t; break; } if (at.y < 0 && this.w.ground(at.x, at.z) < -.3) { fx.burst(at, 6, .7, 4, .7, .2, .6, 0, 9, .9); break; } } if (D && k < 5) { const at = e.clone().addScaledVector(u, D - .05); fx.burst(at, 5, 1.6, 2.2, .7, .10, .6, 1, 3, .7, .4); fx.burst(at, 3, 2, 2, .5, .06, .02, 2, 9, 1); } } }
    for (const [o, s] of sum) { const c = this.F.body(o); this.F.freeze(o, .07); this.chips(o, c, f, 0, true); this.s.at('hit', c, 1, 14); this.hud.mark?.(s.h); this.wound(o, s.d, f, s.d > 3 ? 2 : 1, 0); }
  }
  wound(q, dmg, f, weight, side) { const el = this.a?.el || 0; if (el) { const c = this.F.body(q); this.O.fx.burst(c, 9, 2, 2.4, .6, .35, .05, 3, 1, .9, EL[el].fx[1]); } this.hud.mark?.(false); this.F.flinch(q, f, weight, side); if (this.guest) this.crew.act('hit', q.id, r2(dmg), r2(f.x), r2(f.z), weight, side, el); else this.F.hurt(q.id, dmg, f.x, f.z, weight, side, el); }

  // ---- your skin ----
  /** Something tries to hurt you. A raised blade in the right direction eats most of it. */
  /** Fire keeps burning, cold slows you, poison takes its time. Water puts a fire out. */
  afflict(el) { const A = this.ail ||= [0, 0, 0, 0]; A[el] = Math.max(A[el], [0, 2.6, 2.8, 4][el]); if (el === 1) A[2] = 0; if (el === 2) A[1] = 0; }
  ails(d) { const A = this.ail ||= [0, 0, 0, 0], p = this.p; if (p.swim) A[1] = 0; let k = 0; for (let e = 1; e < 4; e++) if (A[e] > 0) { A[e] -= d; k = e; } if (this.G.state !== 'play') { A.fill(0); k = 0; } if (A[1] > 0 || A[3] > 0) { this.hp -= d * (A[1] > 0 ? .030 : .024); this.calm = 0; if (A[1] > 0 && Math.random() < d * 14) { const c = p.cam.position, [e, f] = this.look(); this.O.fx.add(c.x + f.x * .8 + (Math.random() - .5), c.y - .6, c.z + f.z * .8 + (Math.random() - .5), 0, 1.2, 0, .4, .10, .02, 3, 0, .8, 0); void e; } if (this.hp <= 0) { this.hp = 1; this.G.drown(A[1] > 0 ? 'Burned to a crisp' : 'Poisoned'); A.fill(0); } } if (A[2] > 0) p.slow *= .58; this.hud.aura?.(k); }
  bite(n, x, z, why, el = 0) {
    if (this.G.state !== 'play' || this.G.warp) return; const p = this.p, dx = p.p.x - x, dz = p.p.z - z, L = Math.hypot(dx, dz) || 1, face = (Math.sin(p.yaw) * dx + Math.cos(p.yaw) * dz) / L; if (this.block > .5 && face > .35 && !/shot|cannon/i.test(why || '') && p.stam > .05) { p.stam = Math.max(0, p.stam - n * .9); if (p.stam <= 0) p.winded = true; this.s.play('clang', .9, .9 + Math.random() * .2); const [e, f] = this.look(); this.sparks(e.addScaledVector(f, .55), f, 16); p.nudge(.02, 0, .015); this.h.shove(0, -.5, 1.2); if (!p.locked) { p.v.x += dx / L * 3.4; p.v.z += dz / L * 3.4; } p.trauma = Math.min(1, p.trauma + .25); if (n > .33) this.hp -= n * .25; else return; } else this.hp -= n;
    if (el > 0 && el < 4) this.afflict(el); this.why = why; this.calm = 0; this.s.play('hurt', 1); if (!p.locked) { p.v.x += dx / L * 5; p.v.z += dz / L * 5; } p.trauma = Math.min(1, p.trauma + .5); { const s = (Math.cos(p.yaw) * dx - Math.sin(p.yaw) * dz) / L; p.nudge(-.02, 0, s * .05); this.hud.sting?.(Math.atan2(-dx, -dz) - p.yaw); } if (this.hp <= 0) { if (this.G.more.band.mercy()) { this.hp = .5; return; } this.hp = 1; this.G.drown(why); }
  }
  show(d) {
    const p = this.p, a = this.a, B = this.O.cabin.carry, G = this.G, S = this.sackK = clamp(this.sackK + (G.bag.length && this.free && !p.swim && !p.lampOn && !B ? 3 : -4) * d, 0, 1), cast = G.more.powers.pose(), k = Math.max(this.k, S, cast?.w || 0), empty = this.k < .02 && !this.tool; if (empty && this.h.hold) this.h.hold.visible = false; else if (this.h.hold) this.h.hold.visible = true;
    this.h.frame(d, { k: a ? k : 0, kind: empty ? 'none' : a?.kind, away: this.k, block: this.block, aim: this.aim, pull: this.pull, snap: this.snap, nocked: this.nocked, rec: this.rec * this.rec, load: this.loadT > 0 ? smooth(0, .12, 1 - this.loadT / a.load) * (1 - smooth(.90, 1, 1 - this.loadT / a.load)) : 0, walk: p.dive ? .3 : clamp((p.speed || 0) / 7, 0, 1), run: smooth(5.2, 7, p.speed || 0) * (this.h.busy ? 0 : 1), bob: p.bob, sway: [p.swx, p.swy], sack: S, fill: .62 + .38 * clamp(G.weight() / 30, 0, 1), tip: a?.tip, glow: a?.glow, grip: a?.grip, barrel: a?.barrel, cast, free: true });
  }
  /** Your own hands on the wheel. Drawn after the ship and the camera have moved, so they never slide off it. */
  helm(d) { const p = this.p, b = this.O.ship, on = p.helm && p.ship === b && !b.sinking && this.G.state === 'play'; if (on) this.h.steer(d, b); else this.h.ga = null; }
  tick(d) {
    if (this.G.state === 'title') { this.h.g.visible = false; this.F.hide(); return; } this.p.slow = 1; this.me(d); this.ails(d); if (this.G.state !== 'play') this.h.g.visible = false; this.calm += d; if (this.calm > 5) this.hp = Math.min(1, this.hp + d * .07); this.quiver.tick(d); this.F.tick(d);
  }
}
