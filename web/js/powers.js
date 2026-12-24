// What the dead leave you: Annick's hook, Crane's horn, Isaac's storm, and the blades that throw what they are made of.
// The hook goes by what others learned the hard way: it is out in two frames, it forgives your aim, you can let go whenever you like and you keep your speed.
import * as T from 'three';
import { COMMON } from './glsl.js';
import { clamp, lerp, smooth } from './world.js';
import { KIND } from './foes.js';
import { DK } from './brig.js';
const V3 = T.Vector3, M4 = T.Matrix4, r2 = v => Math.round(v * 100) / 100, REACH = 46, SPEED = 230, PULL = 25, UP = new V3(0, 1, 0);
/** key, name, words when you first get it, seconds between uses, who had it before you */
export const POWERS = {
  hook: { key: 'V', name: "Annick's hook", big: "Annick's hook", say: 'Your V hook now bites into anything you look at. Walls, trees, masts, ships, people. Let go with Space and you keep the speed.', cd: .9, from: 0 },
  storm: { key: 'Z', name: "Isaac's storm", big: "Isaac's storm", say: 'Press Z and it leaves through your left hand. It jumps from one to the next, and it loves water.', cd: 7, from: 2 },
  horn: { key: 'N', name: "Crane's horn", big: "Crane's horn", say: 'Press N. At sea a drowned ship comes up and fights beside you. On land she shells whoever is after you.', cd: 210, from: 1 } };
/** What a full, held swing throws, by blade: which element, colour, damage, how far, how high it stands. */
const WAVES = { ember: { i: 0, el: 1, c: [2.6, .72, .10], dmg: 6.5, far: 19, h: 2.1, v: 17 }, frost: { i: 1, el: 2, c: [.42, 1.15, 2.2], dmg: 5, far: 17, h: 1.5, v: 16 }, venom: { i: 2, el: 3, c: [.42, 1.9, .20], dmg: 4.5, far: 15, h: 1.5, v: 13 }, great: { i: 3, el: 0, c: [.9, .74, .5], dmg: 7, far: 11, h: .8, v: 15 }, tide: { i: 4, el: 0, c: [.16, 1.0, .95], dmg: 6.5, far: 20, h: 2.4, v: 15 } }, WL = Object.keys(WAVES);

const V_WAVE = COMMON + /* glsl */`uniform vec4 uW; uniform vec3 uK; uniform float uYaw; out vec2 q; out vec3 wp; void main(){ q=uv; float a=(uv.x-.5)*1.9, R=uW.w; float s=sin(uYaw), c=cos(uYaw), k=cos(a)*1.5-1.5-uv.y*.35*uv.y; vec3 p=vec3(sin(a)*R,uv.y*uK.z,k*R*.8); p=vec3(p.x*c+p.z*s,p.y,-p.x*s+p.z*c); wp=p+uW.xyz; gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.); }`;
const F_WAVE = COMMON + /* glsl */`in vec2 q; in vec3 wp; out vec4 o; uniform vec3 uC, uK; void main(){ vec2 u=vec2(q.x*1.9+uK.y,q.y*.55-uT*1.5); float n=texture(tNoise,u).r*.52+texture(tNoise,u*2.7+.3).g*.33+texture(tNoise,u*6.+.7).b*.20, j=(n-.5)*.42, e=smoothstep(.02,.34,q.x+j)*smoothstep(.98,.66,q.x-j), b=1.-q.y, g=smoothstep(-.02,.13,q.y+j*.35); float top=smoothstep(1.,.55,q.y+(.5-e)*.35), f=smoothstep(.34,.70,n*.72+b*b*.50)*e*g*top; float hot=smoothstep(.72,1.05,n*.66+b*.55)*e*g; vec3 c=uC*f*.62+(uC*.42+vec3(.55,.48,.34)*dot(uC,vec3(.33)))*hot*.75; float a=clamp(f*1.1,0.,1.)*uK.x; o=vec4(c*uK.x,a*.60); }`;
const V_BOLT = `in vec4 a0; in vec3 a1; in vec2 c; out vec2 q; out float k; void main(){ vec4 a=viewMatrix*vec4(a0.xyz,1.), b=viewMatrix*vec4(a1,1.); vec2 d=normalize(b.xy/-b.z-a.xy/-a.z+vec2(1e-5)); vec4 p=mix(a,b,c.x); p.xy+=vec2(-d.y,d.x)*c.y*min(.012+.011*-p.z,.55); q=vec2(c.x,c.y); k=a0.w; gl_Position=projectionMatrix*p; }`;
const F_BOLT = `in vec2 q; in float k; out vec4 o; void main(){ float e=1.-abs(q.y)*2.; vec3 c=vec3(.32,.62,1.4)*pow(max(e,0.),2.)*1.3+vec3(1.5,1.6,1.8)*smoothstep(.72,.92,e); o=vec4(c*k,1.); }`;

/** Everything here that glows: standing waves of fire and the like, and lightning. */
class Glow {
  constructor(w) {
    this.w = w; const g = new T.PlaneGeometry(1, 1, 26, 8); this.pool = Array.from({ length: 6 }, () => { const m = new T.Mesh(g, w.mk(V_WAVE, F_WAVE, { uW: new T.Vector4(), uYaw: 0, uC: new V3(), uK: new V3() }, { transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor })); m.frustumCulled = false; m.visible = false; m.renderOrder = 73; m.matrixAutoUpdate = false; w.scene.add(m); return m; });
    const n = this.n = 340, b = new T.InstancedBufferGeometry(); b.setAttribute('position', new T.Float32BufferAttribute(new Float32Array(12), 3)); b.setAttribute('c', new T.Float32BufferAttribute([0, -.5, 1, -.5, 1, .5, 0, .5], 2)); b.setIndex([0, 1, 2, 0, 2, 3]); this.a0 = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(T.DynamicDrawUsage); this.a1 = new T.InstancedBufferAttribute(new Float32Array(n * 3), 3).setUsage(T.DynamicDrawUsage); b.setAttribute('a0', this.a0); b.setAttribute('a1', this.a1); this.bg = b;
    this.bm = new T.Mesh(b, new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: V_BOLT, fragmentShader: F_BOLT, transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending })); this.bm.frustumCulled = false; this.bm.renderOrder = 76; this.bm.visible = false; w.scene.add(this.bm); this.arcs = [];
  }
  /** Lightning from a to b. `fat` for the kind that comes out of the sky. */
  arc(a, b, life = .32, fat = 1) { this.arcs.push({ a: a.clone(), b: b.clone(), t: 0, life, fat, seed: 0 }); if (this.arcs.length > 9) this.arcs.shift(); }
  tick(d) {
    let n = 0; const put = (p, q, k) => { if (n >= this.n) return; this.a0.setXYZW(n, p.x, p.y, p.z, k); this.a1.setXYZ(n, q.x, q.y, q.z); n++; }, R = () => Math.random() - .5;
    this.arcs = this.arcs.filter(c => (c.t += d) < c.life); for (const c of this.arcs) { const k = (1 - c.t / c.life) * (c.t < .06 || Math.random() < .8 ? 1 : .25) * c.fat, L = c.a.distanceTo(c.b), m = clamp(Math.ceil(L / .55), 7, 26), j = Math.min(L * .022 + .05, .55); let p = c.a.clone(); for (let i = 1; i <= m; i++) { const q = c.a.clone().lerp(c.b, i / m); if (i < m) q.add(new V3(R() * j * 2, R() * j * 2, R() * j * 2)); put(p, q, k); if (i < m && Math.random() < .28) { const e = q.clone().add(new V3(R() * j * 3.4, R() * j * 3.4, R() * j * 3.4)); put(q, e, k * .5); } p = q; } }
    this.bg.instanceCount = n; this.bm.visible = n > 0; if (n) this.a0.needsUpdate = this.a1.needsUpdate = true;
  }
}

export class Powers {
  constructor(G) {
    const w = G.w; Object.assign(this, { G, w, A: G.arms, F: G.arms.F, O: G.sail, p: G.p, i: G.i, s: G.s, hud: G.hud, cd: { hook: 0, storm: 0, horn: 0, wave: 0 }, h: null, cast: null, waves: [], told: {}, ropes: [], air: false }); this.glow = new Glow(w); this.p.zip = d => this.reel(d);
    this.hm = w.mesh('w_hook', new M4(), { cast: false }); this.hm.frustumCulled = false; this.hm.visible = false; const N = 14, S = 5, g = this.rg = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array((N + 1) * S * 3), 3).setUsage(T.DynamicDrawUsage)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array((N + 1) * S * 2).map((_, i) => i % 2 ? (i >> 1) % S / S : 0), 2)); const ix = []; for (let i = 0; i < N; i++) for (let k = 0; k < S; k++) { const a = i * S + k, b = i * S + (k + 1) % S; ix.push(a, b, a + S, b, b + S, a + S); } g.setIndex(ix); this.N = N; this.S = S;
    const mk = () => { const m = new T.Mesh(g.clone(), new T.ShaderMaterial({ glslVersion: T.GLSL3, uniforms: { uL: { value: new V3(1, 1, 1) } }, vertexShader: 'out vec3 n; out vec3 p; void main(){ p=position; vec4 v=viewMatrix*vec4(position,1.); n=v.xyz; gl_Position=projectionMatrix*v; }', fragmentShader: 'in vec3 n; in vec3 p; out vec4 o; uniform vec3 uL; void main(){ vec3 g=normalize(cross(dFdx(n),dFdy(n))); float s=fract(dot(p,vec3(9.,13.,11.))*1.6); vec3 c=vec3(.52,.40,.24)*(.55+.55*max(g.y*.6+g.z*.5,0.))*(.72+.5*smoothstep(.1,.5,s)*smoothstep(1.,.6,s)); o=vec4(c*uL,1.); }' })); m.frustumCulled = false; m.visible = false; w.scene.add(m); return m; }; this.rope = mk(); this.rope2 = mk(); this.rope3 = mk();
  }
  get crew() { return this.G.crew; }
  has(k) { return !!this.G.tale.s.got?.[POWERS[k].from] || !!this.free; }
  load(s) { this.told = { ...(s?.told || {}) }; this.h = this.cast = null; this.waves = []; this.cd = { hook: 0, storm: 0, horn: clamp(+s?.horn || 0, 0, 210), wave: 0 }; }
  dump() { return { told: { ...this.told }, horn: Math.round(this.cd.horn) }; }

  // ---- the hook ----
  /** What the hook would bite into: dead ahead first, then a little to every side. */
  aim(plain) {
    const [e, f] = this.A.look(), col = this.w.col; if (plain) return this.ship_(e, f); let foe = null, fs = .985; for (const q of this.F.l) { if (q.hp <= 0 || q.rise < .5) continue; const v = this.F.body(q).sub(e), L = v.length(); if (L > REACH || L < 1.5) continue; const s = v.dot(f) / L + clamp(1.4 / L, 0, .06); if (s > fs && !this.block(e, v.divideScalar(L), L - .6)) { fs = s; foe = q; } } if (foe) return { foe, q: this.F.body(foe) };
    for (const l of this.G.loot) { if (l.taken || l.hidden || l.isChest || l.kind === 'key' || l.c.distanceToSquared(e) > REACH * REACH) continue; const v = l.c.clone().sub(e), L = v.length(); if (L > 3 && v.dot(f) / L > .9985 - .02 / L && !this.block(e, v.divideScalar(L), L - .5)) return { loot: l, q: l.c.clone() }; }
    const r = new V3().crossVectors(f, UP).normalize(), u = new V3().crossVectors(r, f), all = col.items.filter(i => i.on && (i.dyn || i.c.distanceTo(e) < i.r + REACH)), try_ = (a, b, near = all) => { const v = f.clone().addScaledVector(r, a).addScaledVector(u, b).normalize(); return this.ray(e, v, near); }; let best;
    // from a deck, the ship over there wins over the rigging right in front of your nose
    if (this.p.ship) { const far = all.filter(i => i.ship && i.ship !== this.p.ship); if (far.length) for (const R of [0, .04, .09, .14]) { for (let i = 0; i < (R ? 8 : 1); i++) { const a = i / 8 * 6.283, h = try_(Math.cos(a) * R, Math.sin(a) * R, far); if (h?.it?.ship && (!best || h.d < best.d)) best = h; } if (best) return best; } }
    best = try_(0, 0); if (best) return best; for (const R of [.028, .06, .095]) { let bd = 1e9; for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283, h = try_(Math.cos(a) * R, Math.sin(a) * R); if (h && h.d < bd) { bd = h.d; best = h; } } if (best) return best; } return null;
  }
  /** The plain boarding line everybody starts with: it bites into another ship and nothing else. */
  ship_(e, f) { const r = new V3().crossVectors(f, UP).normalize(), u = new V3().crossVectors(r, f), l = this.w.col.items.filter(i => i.on && i.ship && i.ship !== this.p.ship); let best = null; if (l.length) for (const R of [0, .04, .09, .14]) { for (let i = 0; i < (R ? 8 : 1); i++) { const a = i / 8 * 6.283, h = this.ray(e, f.clone().addScaledVector(r, Math.cos(a) * R).addScaledVector(u, Math.sin(a) * R).normalize(), l); if (h?.it?.ship && h.it.ship !== this.p.ship && (!best || h.d < best.d)) best = h; } if (best) return best; } return null; }
  block(e, v, L) { return !!this.w.col.cast(e, v, L); }
  ray(e, v, near) {
    const w = this.w, c = w.col.cast(e, v, REACH, near), Q = this.A.quiver, s = { q: e, u: v, near: near.filter(i => i.ship), poles: w.col.poles }, L = c ? c.d : REACH, t = Q.trunk(s, L), m = Q.mast(s, L); let D = c ? c.d : REACH, r = c && { d: c.d, it: c.it, n: c.n }; if (t && t.d < D && t.d > 1) { D = t.d; r = { d: t.d, tall: true }; } if (m && m.d < D) { D = m.d; r = { d: m.d, it: m.it, tall: true }; }
    for (let k = 1.5; k < D; k += k < 14 ? .7 : 1.4) { const x = e.x + v.x * k, y = e.y + v.y * k, z = e.z + v.z * k, g = w.ground(x, z); if (y < g) { r = g > -1.5 ? { d: k, sand: true } : null; break; } if (y < -.5 && g < -1.5 && !this.p.under) { r = r && r.d < k ? r : null; break; } } if (!r || r.d < 1.6) return null; r.q = e.clone().addScaledVector(v, r.d); return r;
  }
  throw() {
    if (this.h) return this.drop(true); if (this.cd.hook > 0) return; const p = this.p, a = this.aim(!this.has('hook')), [e, f] = this.A.look(), q = a ? a.q : e.clone().addScaledVector(f, REACH * .8), h = this.h = { q, t: 0, fly: Math.max(.05, q.distanceTo(e) / SPEED), a, on: false, still: 0, age: 0 }; if (p.gun || p.helm) this.O.leave();
    if (a?.it?.ship) { h.b = a.it.ship; h.l = q.clone().applyMatrix4(h.b.I); const l = h.l; if (!a.tall && l.y < DK + 1.4) { l.y = DK + 1.7; const m = h.b.half(l.z) - .2; l.x = clamp(l.x, -m, m); if (Math.abs(l.x) > m - .6) h.rail = Math.sign(l.x); }
      // onto a deck you always come down on your feet: the nearest clear planks behind whatever the claw bit
      const D = this.G.more.deck.of(h.b); if (D && h.b !== p.ship && this.w.geo[h.b.kind + '_plank']) h.to = new V3(...D.spot(clamp(l.x * .55, -2.4, 2.4), clamp(l.z, -9, 8.5))); }
    this.s.play('swing', .7, 1.5); p.nudge(-.010, .004, 0); this.crew?.act('pw', 'h', ...q.toArray().map(r2)); this.cd.hook = POWERS.hook.cd;
  }
  /** The boarding line every ship carries: thrown at a rail, it puts you on that deck. Needs no magic hook. */
  fling(b) {
    const p = this.p, D = this.G.more.deck.of(b); if (this.h || !D || !this.w.geo[b.kind + '_plank']) return false; this.O.leave(); const l = p.p.clone().applyMatrix4(b.I), s = Math.sign(l.x) || 1; l.z = clamp(l.z, -4.5, 8.5); l.y = DK + 1.5; l.x = s * (b.half(l.z) - .15); const e = this.A.look()[0], q = l.clone().applyMatrix4(b.M);
    this.h = { q, t: 0, fly: Math.max(.28, q.distanceTo(e) / 95), a: { q, it: { ship: b } }, on: false, still: 0, age: -2, b, l, rail: s, to: new V3(...D.spot(s * 1.7, l.z)) }; { const v = q.clone().sub(e); p.yaw = Math.atan2(-v.x, -v.z); p.pitch = clamp(Math.atan2(v.y, Math.hypot(v.x, v.z)), -.5, .5); } this.s.play('swing', .8, 1.2); p.nudge(-.014, .006, 0); this.crew?.act('pw', 'h', ...q.toArray().map(r2)); return true;
  }
  /** Lets go. By hand you get a kick upward with it. */
  drop(kick) { const h = this.h, p = this.p; if (!h) return; this.h = null; if (h.on && !h.a.foe && !h.a.loot) { p.floor = false; p.glide = true; if (kick) p.v.y = Math.max(p.v.y, 3) + 1.6; this.s.play('swing', .35, .8); } else p.glide = p.glide || false; }
  /** While the line is tight. Runs inside the walking code, so it is as smooth as walking. True while it has you. */
  reel(d) {
    const h = this.h, p = this.p; if (!h || !h.on || h.a.foe && !h.drag || h.a.loot) return false; const v = p.v, c = this.w.col, to = h.to?.clone().applyMatrix4(h.b.M), q = to ? to.clone().setY(to.y + 1.15 + 2.4 * clamp((Math.hypot(to.x - p.p.x, to.z - p.p.z) - 2) / 4, 0, 1)) : this.end(h), e = new V3(p.p.x, p.p.y + 1.15, p.p.z), n = q.clone().sub(e), L = n.length(); n.divideScalar(L || 1); h.age += d; if (p.ship) p.ship = null; p.swim = p.dive = false; p.floor = false; p.fall = 0;
    if (this.i.hits.jump) { this.i.hits.jump = 0; this.drop(true); return false; } if (h.age > 4) { this.drop(false); return false; }
    // most of what you have sideways you keep: that is what makes it a swing and not a lift
    let r = v.dot(n); const side = v.clone().addScaledVector(n, -r).multiplyScalar(Math.exp(-1.5 * d)); r = lerp(r, PULL, 1 - Math.exp(-(r < 0 ? 16 : 8) * d)); v.copy(side).addScaledVector(n, r); v.y -= (h.a.tall || q.y > e.y + 3 ? 3 : 7) * d; const [ax, ay] = this.i.axis(), s = Math.sin(p.yaw), k = Math.cos(p.yaw); v.x += (ax * k + ay * s) * 13 * d; v.z += (-ax * s + ay * k) * 13 * d;
    if (to && Math.hypot(to.x - p.p.x, to.z - p.p.z) < 1.1 && p.p.y - to.y < 2.6) { p.p.x = to.x; p.p.z = to.z; p.p.y = Math.max(p.p.y, to.y + .1); v.multiplyScalar(.12); this.p.nudge(.022, 0, 0); this.s.play('step_wood2', .9, .8); this.drop(false); return false; }
    const o = p.p.clone(); if (to) { p.p.addScaledVector(v, d); p.p.y = Math.max(p.p.y, this.w.wave(p.p.x, p.p.z) + .4); p.speed = 9; return true; } c.refresh(p.p); const m = Math.ceil(v.length() * d / .25); for (let i = 0; i < m; i++) { p.p.addScaledVector(v, d / m); c.push(p.p); } const f = c.floor(p.p, .5, .1); if (p.p.y < f.y) { p.p.y = f.y; if (v.y < 0) v.y = 0; } const go = o.distanceTo(p.p) / d; p.speed = Math.min(go, 9); h.still = go < 5 ? h.still + d : 0;
    const near = L < (h.drag ? 2.1 : h.a.sand ? 2.2 : 1.7); if (near || h.still > .16) { const up = h.a.tall ? 6.2 : h.a.sand || h.drag ? 1.5 : 5.6; v.multiplyScalar(h.a.sand || h.rail ? .45 : .25); if (h.rail) { const w = new V3(-h.rail, 0, 0).transformDirection(h.b.M); v.addScaledVector(w, 4.6); } else if (!h.a.sand && !h.drag) { v.x += n.x * 3.2; v.z += n.z * 3.2; } v.y = Math.max(v.y, up); this.p.nudge(.018, 0, 0); this.s.play('step_wood2', .7, .8); this.drop(false); return false; }
    return true;
  }
  /** Where the claw is now, on whatever it is stuck in. */
  end(h) { if (h.a?.foe) return this.F.body(h.a.foe); if (h.b) return h.l.clone().applyMatrix4(h.b.M); return h.q; }
  hookTick(d) {
    const h = this.h, p = this.p; if (!h) return; h.t += d; if (this.G.state !== 'play' || p.boat) { this.h = null; return; }
    if (!h.on) { if (h.t < h.fly) return; if (!h.a) { if (h.t > h.fly + .22) { this.h = null; this.cd.hook = .35; } return; } h.on = true; const q = this.end(h), f = h.a.foe; this.s.at(h.a.sand ? 'step_sand2' : 'clang', q, .9, 22); this.O.fx.burst(q, 7, 2, 2, .4, .06, .03, h.a.sand ? 1 : 3, 7, 1); p.nudge(.014, 0, .006); p.trauma = Math.min(1, p.trauma + .10);
      if (f) { const K = KIND[f.k]; h.drag = K.tough || K.boss || K.wet; if (!h.drag) { if (this.A.guest) this.crew.act('yank', f.id); else this.yank(f.id, 0); this.s.at('hurt', q, .6, 12); } this.F.flinch(f, new V3(q.x - p.p.x, 0, q.z - p.p.z).normalize().negate(), 2, 0); } if (h.a.loot) h.from = h.a.loot.c.clone(); if (!f && !h.a.loot || h.drag) { p.v.y = Math.max(p.v.y, 2.6); p.floor = false; } return; }
    if (h.a.loot) { const l = h.a.loot, k = clamp((h.t - h.fly) / .32, 0, 1); if (l.taken) { this.h = null; return; } h.q.copy(h.from).lerp(p.p.clone().add(new V3(0, 1, 0)), k * k); if (k >= 1) { this.h = null; if (this.G.weight() + l.kg <= p.cap) this.G.take(l); else this.hud.say(`${l.name}. Too heavy.`); } return; }
    if (h.a.foe && !h.drag && (h.t > h.fly + .42 || h.a.foe.hp <= 0)) this.h = null; if (h.drag && (h.a.foe.hp <= 0 || h.t > 3)) this.drop(false);
  }
  /** The captain's game pulls him off his feet. */
  yank(id, by) { const f = this.F.l.find(q => q.id === id); if (!f || f.hp <= 0 || KIND[f.k].tough || KIND[f.k].boss || KIND[f.k].wet) return; f.yk = { by, t: .55 }; f.st = 3; f.sg = 1.25; f.sw = 0; f.seen = 6; f.den?.rouse(f); }

  // ---- the storm ----
  strike() {
    const [e, f] = this.A.look(), F = this.F, p = this.p, from = this.palm(), hit = [], l = F.l.filter(q => q.hp > 0 && q.rise > .45); let b = null, bs = .80; for (const q of l) { const v = F.body(q).sub(e), L = v.length(); if (L > 27) continue; const s = v.dot(f) / L - L * .004; if (s > bs && !this.block(e, v.divideScalar(L), L - .7)) { bs = s; b = q; } }
    const pts = [from]; if (b) { hit.push(b); while (hit.length < 5) { const o = F.body(hit.at(-1)); let n = null, nd = 11; for (const q of l) if (!hit.includes(q)) { const D = F.body(q).distanceTo(o); if (D < nd) { nd = D; n = q; } } if (!n) break; hit.push(n); } pts.push(...hit.map(q => F.body(q))); } else { const c = this.w.col.cast(e, f, 24); let D = c ? c.d : 24; for (let t = 1; t < D; t += .7) if (e.y + f.y * t < Math.max(this.w.ground(e.x + f.x * t, e.z + f.z * t), p.ship ? -9 : -.1)) { D = t; break; } pts.push(e.clone().addScaledVector(f, D)); }
    this.show(pts); this.crew?.act('pw', 's', ...pts.flatMap(q => q.toArray()).map(r2)); p.trauma = Math.min(1, p.trauma + .4); p.nudge(.035, (Math.random() - .5) * .02, .01); this.hud.mark?.(false);
    hit.forEach((q, i) => setTimeout(() => { if (q.hp > 0) this.hurt(q, (KIND[q.k].wet || q.y < .5 ? 8 : 5.2) * [1, .85, .7, .6, .5][i], f, 2, 4); }, i * 70)); if (hit.length > 2) this.G.log.add('chain');
  }
  show(pts) { const [a, b] = pts; if (!b) return; for (let i = 1; i < pts.length; i++) { const k = i; setTimeout(() => { this.glow.arc(pts[k - 1], pts[k], .36); this.glow.arc(pts[k - 1], pts[k], .22, .6); this.O.fx.burst(pts[k], 14, 5, 4, .5, .10, .02, 3, 6, 1, -2); this.w.flash?.(pts[k], 8); this.s.at('smash', pts[k], .6, 18); }, (i - 1) * 70); } this.s.at('cannon', a, .7, 30); this.s.at('clang', a, .5, 14); }
  hurt(q, dmg, f, weight, el) { this.F.flinch(q, f, weight, 0); if (this.A.guest) this.crew.act('hit', q.id, r2(dmg), r2(f.x), r2(f.z), weight, 0, el); else this.F.hurt(q.id, dmg, f.x, f.z, weight, 0, el); }

  // ---- what a full swing throws ----
  /** Called as the heavy blow comes through. */
  loose(n) { const K = WAVES[n], p = this.p; if (!K || this.cd.wave > 0 || p.swim) return false; this.cd.wave = 2.4; const [, f] = this.A.look(), yaw = Math.atan2(f.x, f.z), x = p.p.x + Math.sin(yaw) * 1.2, z = p.p.z + Math.cos(yaw) * 1.2; this.send(WL.indexOf(n), x, p.p.y, z, yaw, true, clamp(f.y, -.5, .5), p.ship); this.crew?.act('pw', 'w', K.i, r2(x), r2(p.p.y), r2(z), r2(yaw)); p.trauma = Math.min(1, p.trauma + .3); p.nudge(-.03, 0, 0); return true; }
  send(i, x, y, z, yaw, mine, up = 0, ship = null) { const K = WAVES[WL[i]]; if (!K) return; this.waves.push({ K, x, y, z, yaw, mine, d: 0, hit: new Set(), up, ship, seed: Math.random() }); if (this.waves.length > 6) this.waves.shift(); this.s.at(K.i === 0 ? 'cannon' : K.i === 1 ? 'smash' : K.i === 4 ? 'splash' : K.i === 3 ? 'cannon' : 'splash', new V3(x, y, z), .8, 22); this.w.flash?.(new V3(x, y + 1, z), K.el === 1 ? 6 : 2); }
  waveTick(d) {
    const w = this.w, fx = this.O.fx; let i = 0; this.waves = this.waves.filter(a => {
      const K = a.K, s = Math.sin(a.yaw), c = Math.cos(a.yaw), k = a.d / K.far, R = lerp(1.0, 2.6, Math.min(1, k * 2.4)); a.d += K.v * (1 - .45 * k) * d; a.x += s * K.v * (1 - .45 * k) * d; a.z += c * K.v * (1 - .45 * k) * d; if (a.ship) { if (a.x == null) return false; a.y += a.up * K.v * d; } else { const g = Math.max(w.ground(a.x, a.z), 0); if (g > a.y + 1.6) return false; a.y = lerp(a.y, g, 1 - Math.exp(-14 * d)); }
      const o = this.glow.pool[i++], u = o.material.uniforms, al = smooth(0, .06, k) * (1 - smooth(.72, 1, k)); o.visible = true; u.uW.value.set(a.x, a.y - .05, a.z, R); u.uYaw.value = a.yaw; u.uC.value.set(...K.c); u.uK.value.set(al, a.seed, K.h);
      for (let n = 0; n < 4; n++) if (Math.random() < d * 40) { const t = (Math.random() - .5) * 1.8, X = a.x + (Math.sin(t) * R) * c, Z = a.z - (Math.sin(t) * R) * s, tone = K.el === 1 ? 0 : K.el === 2 ? -2 : K.el === 3 ? -1 : 0; if (K.i === 3) { fx.add(X, a.y + .2, Z, s * 2 + (Math.random() - .5) * 3, 3.5 + Math.random() * 3, c * 2 + (Math.random() - .5) * 3, .9, .12, .10, 5, 12, 1, .6); fx.add(X, a.y + .2, Z, 0, 1.2, 0, 1.0, .5, 1.7, 1, 0, .55, .45); } else if (K.i === 4) { fx.add(X, a.y + .6, Z, s * 6, 3 + Math.random() * 3, c * 6, .7, .4, 1.6, 0, 9, .8); } else { fx.add(X, a.y + .3 + Math.random() * K.h * .5, Z, s * 3, 1.6 + Math.random() * 1.6, c * 3, .55, .42, .06, 3, 0, 1, tone); if (K.i === 1) fx.add(X, a.y + .3, Z, s * 4 + (Math.random() - .5) * 3, 2.5 + Math.random() * 2, c * 4, .7, .10, .06, 8, 10, 1); if (K.i === 0 && Math.random() < .4) fx.add(X - s, a.y + .2, Z - c, 0, 1.4, 0, 1.2, .3, 1.5, 1, -.4, .4, .8); if (K.i === 2) fx.add(X - s * .6, a.y + .3, Z - c * .6, 0, .3, 0, 1.6, .5, 1.6, 7, 0, .5); } }
      if (a.mine) for (const q of this.F.l) { if (q.hp <= 0 || q.rise < .45 || a.hit.has(q.id)) continue; const X = q.x - a.x, Z = q.z - a.z, f = X * s + Z * c, l = X * c - Z * s, fat = KIND[q.k].fat || 0; if (Math.abs(l) < R + .5 + fat && f < 1 + fat && f > -2.2 && Math.abs(q.y - a.y) < K.h + 1.2) { a.hit.add(q.id); this.hud.mark?.(false); this.hurt(q, K.dmg * (1 - .35 * k), new V3(s, 0, c), 2, K.el); } }
      return a.d < K.far;
    }); for (; i < 6; i++) this.glow.pool[i].visible = false;
  }

  // ---- every frame ----
  go(k, len) { this.cast = { k, t: 0, len, done: false }; }
  /** Left hand while something is being cast: where, which way the fingers and thumb point, how closed. For hands.js. */
  pose() {
    const c = this.cast, h = this.h, t = this.w.time, S = (a, b, k) => a.map((v, i) => lerp(v, b[i], k)); if (h) { const q = this.end(h).clone(), m = this.p.cam.matrixWorldInverse; q.applyMatrix4(m).normalize(); const w = smooth(0, .05, h.t), j = h.on ? .0045 : 0; return { w, p: [-.17 + q.x * .16 + Math.sin(t * 83) * j, -.13 + q.y * .16 + Math.sin(t * 71) * j, -.52 - .10 * w + Math.sin(t * 5) * .01], x: [q.x + .1, q.y + .05, -1], z: new V3(.45, 1, .2), f: 1 }; }
    if (!c) return this.O.craft.larder.pose() || this.G.more.aqua.pose(); if (c.k === 'm') return this.G.more.magic.pose(c, t); const u = c.t / c.len; if (c.k === 'storm') { const w = smooth(0, .14, u) * (1 - smooth(.80, 1, u)), a = smooth(.30, .40, u), j = (1 - a) * .006 * smooth(.05, .3, u) + a * .012 * (1 - smooth(.4, .7, u)); return { w, p: S([-.23, -.085, -.44], [-.10, -.055, -.70], a).map((v, i) => v + Math.sin(t * (90 + i * 17)) * j), x: S([.25, 1, .15], [.08, .95, -.55], a), z: new V3(lerp(-.4, .95, a), lerp(.1, .1, a), lerp(1, .25, a)), f: lerp(.38, .04, a) }; }
    const w = smooth(0, .20, u) * (1 - smooth(.84, 1, u)), b = smooth(.2, .3, u) * (1 - smooth(.78, .86, u)); return { w, p: [-.055, -.115 + .012 * b + Math.sin(t * 60) * .0016 * b, -.33 - .015 * b], x: [.55, .75, -.55], z: new V3(.2, .35, 1), f: .82, horn: w > .05 };
  }
  /** Where the left palm is, in the world. */
  palm() { const h = this.A.h; if (!h.g.visible) return this.p.cam.position.clone().add(new V3(-.2, -.25, -.5).applyQuaternion(this.p.cam.quaternion)); this.p.cam.updateMatrixWorld(); h.g.updateWorldMatrix(true, false); return h.palmOf('L').applyMatrix4(h.g.matrixWorld); }
  tick(d) {
    const G = this.G, p = this.p, i = this.i; for (const k in this.cd) this.cd[k] = Math.max(0, this.cd[k] - d); if (G.state !== 'play') { this.h = this.cast = null; this.waveTick(d); this.glow.tick(d); return; }
    const on = p.active && !p.boat && !this.O.craft.pick && !this.O.cabin.pick && !this.O.craft.asleep, k1 = i.take('hook'), k2 = i.take('storm'), k3 = i.take('horn'); if (on) {
      if (k1 && !this.cast) this.throw(); { const g = this.O.ghost, b = this.O.ship; if (g.on && !g.sinking && !i.touch && p.ship === b && b.p.distanceTo(g.p) < 60) G.say('line', 'V throws a hook where you look. Swing over to her, or stay here and use the cannons. Your call.'); } if (k2 && this.has('storm') && !this.cast && !this.h && !p.gun && !p.helm) { if (this.cd.storm <= 0) { this.go('storm', .95); this.s.play('swing', .3, 2); } else this.s.play('step_rock1', .25, 1.8); }
      if (k3 && this.has('horn') && !this.cast && !this.h) { if (this.cd.horn <= 0) this.go('horn', 2.3); else this.hud.say(`The horn is cold. ${Math.ceil(this.cd.horn)} more seconds.`); } }
    const c = this.cast; if (c) { c.t += d; const u = c.t / c.len; if (c.k === 'm') this.G.more.magic.casting(c, d, this); else if (c.k === 'storm') { if (u < .36 && Math.random() < d * 60) { const q = this.palm(), r = () => (Math.random() - .5) * .5; this.glow.arc(q.clone().add(new V3(r(), r(), r())), q, .07, .55); } if (!c.done && u > .36) { c.done = true; this.cd.storm = POWERS.storm.cd; this.strike(); } } else { if (!c.blew && u > .24) { c.blew = true; this.s.play('horn', 1, .62); this.s.play('groan', .4, .5); } if (u > .24 && u < .80) p.trauma = Math.max(p.trauma, .20); if (!c.done && u > .46) { c.done = true; this.cd.horn = POWERS.horn.cd; if (this.A.guest) this.crew.act('horn'); else G.more.fleet.call(p.p, !!p.ship || !!p.swim); } } if (u >= 1) this.cast = null; }
    // the blade warms up while you hold it back
    const a = this.A, W = a.drawn && WAVES[a.held], full = W && a.h.mvn === 'raise' && a.h.mv && this.cd.wave <= 0; if (full && a.power > .35 && a.h.hold && Math.random() < d * 60 * a.power) { const t = new V3(0, .2 + Math.random() * .75, 0).applyMatrix4(a.h.hold.matrixWorld.clone().multiply(this.w.geo[a.h.hold.name].deq.clone().invert())), q = W.el === 2 ? -2 : W.el === 3 ? -1 : 0; if (W.i === 4) this.O.fx.add(t.x, t.y, t.z, 0, .5, 0, .4, .05, .16, 0, 2, .8); else if (W.i !== 3) this.O.fx.add(t.x, t.y, t.z, 0, .8, 0, .32, .09, .01, 3, 0, 1, q); } if (full && a.power >= 1 && !this.ready) { this.ready = true; this.s.play('chest', .35, 1.9); } if (!full) this.ready = false;
    this.hookTick(d); this.waveTick(d); this.glow.tick(d); this.ropes = this.ropes.filter(r => (r.t -= d) > 0);
    for (const k in POWERS) if (this.has(k) && !this.told[k] && p.active && !G.tale.dens.in) { this.told[k] = 1; const P = POWERS[k]; this.hud.big(P.big, G.i.touch ? P.say.replace(/Press \w/, 'Tap the button') : P.say); this.s.play('bell', .7, .8); G.save(); break; }
  }
  /** The line, drawn last, when everything that moves has moved. */
  draw() {
    const L = this.w.u.uSunC?.value, l = L ? clamp((L.x + L.y + L.z) / 3 * .32 + .22, .16, 1) : 1; for (const m of [this.rope, this.rope2]) m.material.uniforms.uL.value.set(l, l, l * .96);
    const h = this.h, m = this.hm; this.rope.visible = m.visible = !!h; if (h) { const a = this.palm(), z = this.end(h), k = clamp(h.t / h.fly, 0, 1), miss = !h.a && h.t > h.fly ? 1 - (h.t - h.fly) / .22 : 1, q = a.clone().lerp(z, k * miss), n = q.clone().sub(a).normalize(); this.line(this.rope, a, q, h.on ? .01 : .10 * (1 - k * .5), h.on ? 0 : 1); const e = new M4().makeRotationFromQuaternion(new T.Quaternion().setFromUnitVectors(UP, n)).setPosition(q.clone().addScaledVector(n, h.on ? -.12 : 0)).multiply(new M4().makeRotationY(h.on ? .4 : h.t * 30)).multiply(new M4().makeScale(...[0, 1, 2].map(() => 1.5 + q.distanceTo(this.p.cam.position) * .075))); m.matrix.multiplyMatrices(e, this.w.geo.w_hook.deq); m.matrixWorldNeedsUpdate = true; }
    const H = this.A.quiver.harp; this.rope3.visible = !!H; if (H) { const c = this.p.cam, a = new V3(.20, -.34, -.45).applyQuaternion(c.quaternion).add(c.position); this.line(this.rope3, a, H.q.clone().addScaledVector(H.u, -.95), H.back ? .10 : .05, H.stuck ? 0 : .5); }
    const r = this.ropes[0]; this.rope2.visible = !!r; if (r) { const M = this.crew.mates.get(r.id); if (M?.s) { const q = M.q.clone(); if (M.on) q.applyMatrix4(M.deck?.M || this.O.ship.M); q.y += 1.25; this.line(this.rope2, q, r.q, .02, 0); } }
  }
  line(m, a, b, sag, wave) { const P = m.geometry.attributes.position, N = this.N, S = this.S, L = a.distanceTo(b), n = b.clone().sub(a).normalize(), x = new V3().crossVectors(n, UP); if (x.lengthSq() < 1e-4) x.set(1, 0, 0); x.normalize(); const y = new V3().crossVectors(x, n), t = this.w.time, q = new V3(); for (let i = 0; i <= N; i++) { const k = i / N, e = Math.sin(k * Math.PI); q.copy(a).lerp(b, k); q.y -= sag * L * e; q.addScaledVector(x, wave * Math.sin(k * 15 - t * 60) * .10 * e).addScaledVector(y, wave * Math.cos(k * 13 - t * 52) * .10 * e); for (let j = 0; j < S; j++) { const g = j / S * 6.283, r = Math.max(.0105, q.distanceTo(this.p.cam.position) * .0024); P.setXYZ(i * S + j, q.x + (x.x * Math.cos(g) + y.x * Math.sin(g)) * r, q.y + (x.y * Math.cos(g) + y.y * Math.sin(g)) * r, q.z + (x.z * Math.cos(g) + y.z * Math.sin(g)) * r); } } P.needsUpdate = true; }
  /** Somebody else on your ship did it. */
  play(k, a, id) { const n = a.map(Number); if (n.some(v => !Number.isFinite(v))) return; if (k === 'm' || k === 'g' || k === 'b') return this.G.more.magic.play(k, n, id); if (k === 'r') { if (!this.A.guest) this.G.more.aqua.bang(new V3(n[0], n[1], n[2])); return; } if (k === 'h') this.ropes = [{ id, q: new V3(n[0], n[1], n[2]), t: .7 }]; else if (k === 'w') this.send(clamp(n[0] | 0, 0, 4), n[1], n[2], n[3], n[4], false); else if (k === 's') { const pts = []; for (let i = 0; i + 2 < n.length && pts.length < 7; i += 3) pts.push(new V3(n[i], n[i + 1], n[i + 2])); this.show(pts); } }
}
