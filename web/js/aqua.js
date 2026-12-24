// The Sea King: what Fathom puts in your blood. Hold Shift in the water and you go through it like a shot, through whatever is in the way, and out of the top onto a deck.
import * as T from 'three';
import { COMMON } from './glsl.js';
import { clamp, lerp } from './world.js';
import { KIND } from './foes.js';
const V3 = T.Vector3, M4 = T.Matrix4, R = a => (Math.random() - .5) * 2 * a, r2 = v => Math.round(v * 100) / 100;
export const PRICE = 2500;
/** Water torn into lines: a funnel with its far end where you are going. uK: strength, how far it has run */
const V_TUN = COMMON + /* glsl */`out vec2 q; void main(){ q=uv; float r=mix(1.9,.42,pow(uv.y,.7)); gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position.x*r,position.z*r,1.-uv.y*9.,1.); }`;
const F_TUN = COMMON + /* glsl */`in vec2 q; out vec4 o; uniform vec2 uK; void main(){ float y=q.y, run=uK.y, a=q.x*46., id=floor(a), h=fract(sin(id*91.7)*437.5), h2=fract(h*57.3), x=abs(fract(a)-.5), s=fract(y*(.7+.8*h)+run*(.10+.07*h2)+h2);
 float line=smoothstep(.34*(1.-y*.5),.0,x)*smoothstep(0.,.10,s)*smoothstep(.10+.42*h,.0,s-.10)*step(.38,h);
 float n=texture(tNoise,vec2(q.x*3.,y*.35+run*.09)).r*texture(tNoise,vec2(q.x*7.+.3,y*.6+run*.16)).g*2.2, foam=smoothstep(.50,1.05,n);
 float f=smoothstep(.0,.22,y)*smoothstep(1.,.62,y), v=clamp(line*.46+foam*.24,0.,1.)*f*uK.x; o=vec4(mix(vec3(.22,.80,.86),vec3(.92,1.,1.),line)*v*(.35+.65*clamp(dot(uSunC,vec3(.33)),0.,1.)),v*.55); }`;
/** The blow: a shell of pressed water that opens and is gone. */
const V_SHK = COMMON + /* glsl */`out vec3 n, wp; void main(){ vec4 w=modelMatrix*vec4(position,1.); wp=w.xyz; n=normalize(position); gl_Position=projectionMatrix*viewMatrix*w; }`;
const F_SHK = COMMON + /* glsl */`in vec3 n, wp; out vec4 o; uniform vec2 uK; void main(){ float f=1.-abs(dot(n,normalize(uCam-wp))), t=texture(tNoise,n.xy*.9+n.z*.5+uK.y).r, e=pow(f,2.2)*(.6+.8*t)*uK.x; o=vec4(vec3(.50,.95,1.)*e,e*.45); }`;
const PRE = { transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor };

export class Aqua {
  constructor(G) {
    const w = G.w, add = (g, v, f, n) => { const o = new T.Mesh(g, w.mk(v, f, { uK: new T.Vector2() }, PRE)); o.matrixAutoUpdate = false; o.frustumCulled = false; o.visible = false; o.renderOrder = n; w.scene.add(o); return o; };
    Object.assign(this, { G, w, O: G.sail, p: G.p, F: G.arms.F, s: G.s, hud: G.hud, own: false, k: 0, run: 0, hits: new Map(), shipT: 0, shocks: [], was: false }); this.p.king = this;
    this.tun = add(new T.CylinderGeometry(1, 1, 1, 48, 12, true), V_TUN, F_TUN, 78); const S = new T.SphereGeometry(1, 32, 20); this.sh = [0, 1, 2].map(() => add(S, V_SHK, F_SHK, 77));
  }
  load(s) { this.own = !!s; this.k = 0; this.hits.clear(); this.shocks = []; }
  dump() { return this.own ? 1 : 0; }
  /** Asked by player.js: is he being fired through the water right now. */
  on() { const p = this.p, i = p.i; return this.own && p.active && !p.boat && !p.locked && this.G.state === 'play' && !!(i.down.run || i.sprint); }
  buy() { if (this.own || this.G.bank < PRICE) return false; this.own = true; this.s.play('sk_go', .8, .8); this.hud.big('Blood of the Sea King', this.G.i.touch ? 'Hold Run while you swim. You go where you look, and what you hit breaks.' : 'Hold Shift while you swim. You go where you look, and what you hit breaks. Aim up and you fly out of the water.'); return PRICE; }
  row() { return this.own ? ['none:king', 'Blood of the Sea King', this.G.i.touch ? 'Hold Run in the water.' : 'Hold Shift in the water.', 0, 'Yours'] : ['well:king', 'Blood of the Sea King', 'Swim faster than anything that lives. Hold Shift under water and go straight through sharks, monsters and the sides of ships. Aim up and you land on their deck.', PRICE, '']; }

  /** From player.js, the moment he breaks the surface going up. */
  leap() { const p = this.p, q = new V3(p.p.x, this.w.wave(p.p.x, p.p.z), p.p.z); this.O.fx.splash(q, 1.7); this.s.play('splash', 1, .8); p.trauma = Math.min(1, p.trauma + .15);
    // flying at a ship: enough height to clear her rail and come down amidships. Only if that is where he was looking
    const v = p.v, L = Math.hypot(v.x, v.z); if (p.pitch < .3 || L < 1) return; const fx = v.x / L, fz = v.z / L; for (const b of this.w.ships) { if (b.on === false || b.sinking || b.p.distanceTo(p.p) > 34) continue; let D = 0; for (let s = 1; s < 20 && !D; s += .5) { const l = new V3(p.p.x + fx * s, b.p.y + 2, p.p.z + fz * s).applyMatrix4(b.I); if (Math.abs(l.z) < 13 && Math.abs(l.x) < b.half(l.z)) D = s; } if (!D) continue;
      const up = 17 + Math.max(0, b.p.y), T_ = (up + Math.sqrt(Math.max(4, up * up - 30 * 5.4))) / 15, go = p.i.axis()[1] < -.1 ? 7.3 : 0, h = clamp(go + (D + 3.6 - go * T_) * .55 / (1 - Math.exp(-.55 * T_)), 2, 17); v.set(fx * h, up, fz * h); return; } }
  shock(q, S = 1) { this.shocks.push({ q: q.clone(), t: 0, S, r: Math.random() }); if (this.shocks.length > 3) this.shocks.shift(); for (let i = 0; i < 26; i++) { const v = new V3(R(1), R(1), R(1)).normalize().multiplyScalar(3 + Math.random() * 6 * S); this.O.fx.add(q.x + v.x * .1, q.y + v.y * .1, q.z + v.z * .1, v.x, v.y, v.z, .6 + Math.random() * .5, .06, .16, 4, -1.5, .9); } this.s.at('sk_hit', q, 1, 40); this.p.trauma = Math.min(1, this.p.trauma + .4); this.p.nudge(-.05, 0, R(.03)); }
  /** Through the side of a ship. Counts the same as a cannonball. */
  bang(q) { const g = this.O.ghost; if (!g.on || g.sinking || g.p.distanceTo(q) > 30) return; this.O.strike(g, q); }
  smash() {
    const p = this.p, G = this.G, now = this.w.time, e = p.cam.position, u = p.v.clone().normalize(), n = e.clone().addScaledVector(u, .9), seen = f => now - (this.hits.get(f.id) ?? -9) < .7, hit = (f, q, big) => {
      this.hits.set(f.id, now); G.more.powers.hurt(f, big ? 10 : 8, u, 3, 0); this.hud.mark?.(big); f.flash = 1; this.shock(q, big ? 1.5 : 1); this.O.fx.burst(q, big ? 26 : 16, 4, 3, 1.2, .14, .5, 6, .4, .8); if (big) p.v.copy(u).multiplyScalar(-10); };
    for (const [c, r, f] of G.more.deep.parts) if (f.hp > 0 && !seen(f) && n.distanceTo(c) < r + .7) { hit(f, n, true); return; }
    for (const f of this.F.l) { const K = KIND[f.k]; if (f.hp <= 0 || K.deep || K.tame || seen(f)) continue; const b = this.F.body(f, e, u); if (!b || b.distanceTo(n) > .8 + (K.fat || .6)) continue; hit(f, b, !!K.boss || K.limb); if (K.boss || K.limb) return; }
    const g = this.O.ghost; if (g.on && !g.sinking && now - this.shipT > .8) { const q = e.clone().addScaledVector(u, 1.1), l = q.clone().applyMatrix4(g.I); if (Math.abs(l.z) < 17 && l.y > -2.6 && l.y < 6.5 && Math.abs(l.x) < g.half(l.z) + .5) { this.shipT = now; this.shock(q, 2); this.bang(q); if (this.G.arms.guest) this.G.crew?.act('pw', 'r', r2(q.x), r2(q.y), r2(q.z)); p.v.copy(u).multiplyScalar(-9); } }
  }
  tick(d) {
    const p = this.p, G = this.G, fast = this.own && p.dive && (p.speed || 0) > 9 && G.state === 'play', wet = p.under; this.k = clamp(this.k + (fast ? 3.2 : -2.6) * d, 0, 1); p.rushK = this.k;
    if (fast && !this.was && this.k < .4) { this.s.play('sk_go', .9, .95 + Math.random() * .1); p.nudge(.035, 0, 0); } this.was = fast; this.s.bed('sk_rush', this.k * .75);
    if (p.dive && G.state === 'play') G.say(this.own ? 'kinggo' : 'king', this.own ? (G.i.touch ? 'Hold Run. Hang on.' : 'Hold Shift. Hang on.') : 'Too slow for you? Old Fathom, in the crooked tower at home, sells the Blood of the Sea King.');
    if (!fast && p.glide && !p.swim && !G.more.powers.h && (p.speed || 0) > 11 && p.v.y < 4 && p.p.y < 1 && this.on()) this.smash();   // skipping over the top of a wave counts too
    if (fast) { this.smash(); p.trauma = Math.max(p.trauma, .16); const c = p.cam.position, u = p.v.clone().normalize(), top = this.w.wave(c.x, c.z); for (let i = 0; i < 3; i++) if (Math.random() < d * 40) { const q = c.clone().addScaledVector(u, 2.5 + Math.random() * 5).add(new V3(R(2.2), R(1.6), R(2.2))); if (q.y < top - .2) this.O.fx.add(q.x, q.y, q.z, R(.4), .8, R(.4), 1.1, .03 + Math.random() * .05, .12, 4, 0, .9); }
      if (c.y > top - 1.6 && Math.random() < d * 24) { const q = new V3(c.x - u.x * 1.5 + R(.5), top, c.z - u.z * 1.5 + R(.5)); this.O.fx.burst(q, 4, 3, 4.5, .9, .4, 1.3, 0, 11, .8); } }
    this.run += d * (p.speed || 0); const t = this.tun, U = t.material.uniforms.uK.value; t.visible = this.k > .02 && wet; if (t.visible) { const c = p.cam, u = p.v.lengthSq() > 9 ? p.v.clone().normalize() : new V3(0, 0, -1).applyQuaternion(c.quaternion); this.u = this.u ? this.u.lerp(u, 1 - Math.exp(-9 * d)).normalize() : u.clone(); const m = new M4().lookAt(new V3(), this.u, Math.abs(this.u.y) > .98 ? new V3(1, 0, 0) : new V3(0, 1, 0)); t.matrix.copy(m).setPosition(c.position); t.matrixWorldNeedsUpdate = true; U.set(this.k, this.run); } else this.u = null;
    this.shocks = this.shocks.filter(q => (q.t += d) < .5); this.sh.forEach((o, i) => { const q = this.shocks[i]; o.visible = !!q; if (!q) return; const k = q.t / .5, s = q.S * lerp(.5, 4.2, 1 - (1 - k) ** 3); o.matrix.makeScale(s, s, s).setPosition(q.q); o.matrixWorldNeedsUpdate = true; o.material.uniforms.uK.value.set((1 - k) ** 1.5 * 1.3, q.r); });
  }
  /** The left arm goes out in front, fist first. For hands.js. */
  pose() { const k = this.k, t = this.w.time; return k > .02 ? { w: k * k * (3 - 2 * k), p: [-.10 + Math.sin(t * 31) * .003, -.09 + Math.sin(t * 27) * .003, -.60], x: [.10, .45, -1], z: new V3(.9, .3, .1), f: 1 } : null; }
}
