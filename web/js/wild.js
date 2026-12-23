// The strange things: beasts with bones of their own, what fire, ice and poison do on the ground, traps, and the open fields where four bosses wait.
import * as T from 'three';
import * as G from './glsl.js';
import { clamp, lerp, smooth, rng, DAY } from './world.js';
import { ARENAS, FIELD, LAND, landAt } from './isles.js';
const V3 = T.Vector3, M4 = T.Matrix4, unb = s => { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < a.length; i++) a[i] = b.charCodeAt(i); return a; }, at = (x, y, z, yaw = 0, s = 1) => new M4().makeTranslation(x, y, z).multiply(new M4().makeRotationY(yaw)).multiply(new M4().makeScale(s, s, s));
/** 1 fire, 2 ice, 3 poison: colour for glows, smoke kind and shade for the sprites */
export const EL = [null, { c: [2.6, .75, .12], fx: [3, 0], hud: 'burn' }, { c: [.45, 1.25, 2.4], fx: [3, -2], hud: 'chill' }, { c: [.45, 2.0, .25], fx: [3, -1], hud: 'sick' }];

// ---- animals with a skeleton: a fox stretched into a hound, a stag. Moves are stored as finished bone matrices ----
const V_BEAST = G.COMMON + G.VHEAD + /* glsl */`in vec2 uv2; in vec3 nrm; in vec4 col; uniform float uWalk; uniform mat4 uDq;
#ifdef BONES
in vec4 ji, jw; uniform vec4 uB[BONES*3];
vec3 bn(int j, vec4 p){ return vec3(dot(uB[j*3],p),dot(uB[j*3+1],p),dot(uB[j*3+2],p)); }
#endif
void main(){ vec3 p=position,n=nrm;
#ifdef BONES
 vec4 P=vec4(p,1.),N=vec4(n,0.); p=bn(int(ji.x),P)*jw.x+bn(int(ji.y),P)*jw.y+bn(int(ji.z),P)*jw.z+bn(int(ji.w),P)*jw.w; n=bn(int(ji.x),N)*jw.x+bn(int(ji.y),N)*jw.y+bn(int(ji.z),N)*jw.z+bn(int(ji.w),N)*jw.w;
#else
 p=(uDq*vec4(p,1.)).xyz; float s=smoothstep(.045,.15,abs(p.x)), f=sin(uWalk*9.+p.z*60.+step(0.,p.x)*3.14); p.y+=max(f,0.)*.018*s; p.z+=cos(uWalk*9.+p.z*60.+step(0.,p.x)*3.14)*.012*s;
#endif
 vec4 w=modelMatrix*vec4(p,1.); lp=position; wp=w.xyz; wn=normalize(mat3(modelMatrix)*n); vuv=uv2; vc=vec4(col.rgb,1.); gl_Position=projectionMatrix*viewMatrix*w; }`;
const F_BEAST = G.FH + /* glsl */`uniform sampler2D tFur; uniform float uLook,uFlash,uFloor,uTex; void main(){ if(wp.y<uFloor) discard; vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.), V=normalize(uCam-wp); vec3 Lp=lp; 
#ifdef BONES
 if(uTex>.5) Lp=lp*.012;
#endif
 vec3 k=texture(tNoise,Lp.xy*.7+Lp.z*.5).rgb, h=texture(tNoise,Lp.yz*vec2(3.,.9)+Lp.x*1.4).rgb; vec3 a=vc.rgb*vc.rgb; if(uTex>.5){ vec3 t=texture(tFur,vuv).rgb; a=t*t*vc.rgb; } a*=.72+.55*h.r; n=normalize(n+(h-.5)*.35); float em=0.; float l=dot(a,vec3(.35,.5,.15));
 if(uLook>.5&&uLook<1.5){ a=vec3(.030,.022,.022)*(.5+l*2.2); em=smoothstep(.055,.0,abs(k.r-.5)+abs(k.g-.5)*.5)*(.75+.35*sin(uT*5.+Lp.z*6.)); } else if(uLook>1.5&&uLook<2.5) a=mix(vec3(l)*vec3(.62,.60,.60),a,.15); else if(uLook>2.5) a=mix(a,vec3(l)*vec3(.55,.95,1.35),.8);
 vec3 c=lit(a,n,.75,0.,.55+.45*smoothstep(-.6,.6,n.y),wp,n); float f=pow(1.-max(dot(n,V),0.),3.); c+=vec3(2.4,.62,.08)*em+(uLook>.5&&uLook<1.5?vec3(1.3,.28,.04)*f*.30:vec3(0.)); c=mix(c,vec3(1.,.72,.55),uFlash*.4); o=vec4(tone(fogc(c,wp)),1.); }`;
const BK = ['dog', 'stag', 'crab'];
export class Beasts {
  constructor(w) { this.w = w; this.pool = []; this.d = w.A.beasts; this.g = {}; w.A.beasts = null; }
  geo(k) {
    if (this.g[k]) return this.g[k]; if (k === 'crab') { const e = this.w.geo.f_redcrab; return this.g[k] = { g: e.g, deq: e.deq, um: e.d?.um }; }
    const d = this.d[k], g = new T.BufferGeometry(), F = s => new Float32Array(unb(s).buffer); g.setAttribute('position', new T.BufferAttribute(F(d.p), 3)); g.setAttribute('nrm', new T.BufferAttribute(new Int8Array(unb(d.nr).buffer), 3, true)); g.setAttribute('uv2', new T.BufferAttribute(F(d.uv), 2)); g.setAttribute('ji', new T.BufferAttribute(unb(d.ji), 4)); g.setAttribute('jw', new T.BufferAttribute(unb(d.w), 4, true)); const c = unb(d.c), C = new Uint8Array(d.n * 4).fill(255); for (let i = 0; i < d.n; i++) C.set(c.subarray(i * 3, i * 3 + 3), i * 4); g.setAttribute('col', new T.BufferAttribute(C, 4, true)); g.setIndex(new T.BufferAttribute(new Uint16Array(unb(d.i).buffer), 1)); g.boundingSphere = new T.Sphere(new V3(0, .6, 0), 2.5); const clips = {}; for (const n in d.clips) clips[n] = { n: d.clips[n].n, len: d.clips[n].len, m: F(d.clips[n].m) }; return this.g[k] = { g, j: d.j, clips };
  }
  get(k) { let e = this.pool.find(b => !b.busy && b.k === k); if (!e) { e = new Beast(this, k); this.pool.push(e); } e.busy = true; e.o.visible = true; e.dead = 0; return e; }
  put(b) { b.busy = false; b.o.visible = false; }
}
class Beast {
  constructor(S, k) {
    const w = S.w, e = this.e = S.geo(k); this.k = k; this.S = S; const un = { tFur: k === 'crab' ? w.tex('fish_redcrab', 2) : w.tex('beast_dog', 2), uLook: 0, uFlash: 0, uFloor: -999, uTex: k === 'stag' ? 0 : 1, uWalk: 0, uDq: e.deq || new M4() }; if (e.j) un.uB = this.B = Array.from({ length: e.j * 3 }, () => new T.Vector4()); this.m = w.mk(V_BEAST, F_BEAST, un, { side: T.DoubleSide, defines: e.j ? { BONES: e.j } : {} }); this.o = new T.Mesh(e.g, this.m); this.o.matrixAutoUpdate = false; this.o.frustumCulled = false; w.scene.add(this.o); this.t = Math.random() * 9; this.sp = 0; this.mix = null;
  }
  set(k, v) { this.m.uniforms[k].value = v; }
  clip(n, t, k) { const c = this.e.clips[n], f = ((t / c.len) % 1 + 1) % 1 * c.n, i = f | 0, u = f - i, N = this.e.j * 12, a = i * N, b = Math.min(i + 1, c.n) * N, m = c.m, B = this.B; for (let j = 0; j < N; j += 4) { const v = B[j >> 2], X = lerp(m[a + j], m[b + j], u), Y = lerp(m[a + j + 1], m[b + j + 1], u), Z = lerp(m[a + j + 2], m[b + j + 2], u), W = lerp(m[a + j + 3], m[b + j + 3], u); if (k >= 1) v.set(X, Y, Z, W); else { v.x += (X - v.x) * k; v.y += (Y - v.y) * k; v.z += (Z - v.z) * k; v.w += (W - v.w) * k; } } }
  /** o: speed, swing 0..1 of a bite, gone seconds since it died */
  tick(d, M, o) {
    this.t += d; this.sp = lerp(this.sp, o.speed || 0, 1 - Math.exp(-8 * d)); const sp = this.sp, m = M.clone(), S0 = o.scale || 1; let S = this.k === 'crab' ? 1.3 : S0; if (o.swing) { const k = o.swing, up = smooth(0, .42, k) * (1 - smooth(.46, .58, k)), dn = smooth(.46, .57, k) * (1 - smooth(.70, 1, k)); m.multiply(new M4().makeTranslation(0, (up * -.06 + dn * .28) * S, (dn * .45 - up * .22) * S)).multiply(new M4().makeRotationX(-.28 * dn + .16 * up)); }
    if (o.gone) { const k = smooth(0, .45, o.gone); m.multiply(new M4().makeTranslation(0, (-.5 * smooth(2.4, 4.2, o.gone) + .16 * k) * S, 0)); if (!(this.k === 'stag')) m.multiply(new M4().makeRotationZ(this.k === 'crab' ? 3.0 * k : 1.5 * k)); }
    S = S0; m.multiply(new M4().makeScale(S, S, S)); if (this.k === 'crab') { this.set('uWalk', this.wk = (this.wk || 0) + d * (.15 + sp * .55)); m.multiply(new M4().makeRotationY(1.5708 * (o.side || 0))); this.o.matrix.copy(m); } else {
      const L = { dog: [1.9, 5.2], stag: [1.8, 7.5] }[this.k]; if (o.gone && this.e.clips.die) this.clip('die', Math.min(o.gone, this.e.clips.die.len * .97), 1); else { this.clip('idle', this.t, 1); if (sp > .15 && !o.gone) { const r = smooth(L[0] * 1.3, L[1] * .75, sp); this.ph = (this.ph || 0) + d * sp; if (r < 1) this.clip('walk', this.ph / L[0], smooth(.15, .9, sp)); if (r > 0) this.clip('run', this.ph / L[1] * .8, r); } } this.o.matrix.copy(m); } this.o.matrixWorldNeedsUpdate = true;
  }
}

// ---- what is burning, freezing or bubbling on the ground. Every game checks its own feet ----
const V_MARK = G.COMMON + `out vec2 q; out vec3 wp; void main(){ q=position.xz; vec4 w=modelMatrix*vec4(position,1.); wp=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
const F_MARK = G.COMMON + /* glsl */`in vec2 q; in vec3 wp; out vec4 o; uniform vec4 uK; uniform vec3 uC; void main(){ float r=length(q); if(r>1.) discard; float a=atan(q.y,q.x), n=texture(tNoise,wp.xz*.35+uT*.13).r, n2=texture(tNoise,wp.zx*.9-uT*.21).g, f=0.;
 if(uK.x<.5){ float e=smoothstep(.90,.97,r)*smoothstep(1.,.98,r); float fill=smoothstep(uK.y+.02,uK.y-.05,r); f=e*1.3+fill*(.22+.5*uK.y*uK.y)+.10; f*=.8+.2*sin(uT*18.)*uK.y; }
 else if(uK.x<1.5) f=smoothstep(.72,.95,r+(n-.5)*.10)*smoothstep(1.,.95,r)*(1.2+n2)*uK.y;
 else if(uK.x<2.5){ float st=abs(fract(a*.7958+.5)-.5); f=smoothstep(.055,.02,abs(r-.93))+smoothstep(.04,.012,abs(r-.80))*.7; for(int i=0;i<5;i++){ float A=float(i)*2.5133+1.5708, B=A+2.5133; vec2 p=vec2(cos(A),sin(A))*.80,s=vec2(cos(B),sin(B))*.80,d=s-p; float t=clamp(dot(q-p,d)/dot(d,d),0.,1.); f=max(f,smoothstep(.030,.010,length(q-p-d*t))); } f*=uK.y*(.65+.7*n2); }
 else f=smoothstep(1.,.45,r+(n-.5)*.7)*uK.y*(.35+.35*n2);
 o=vec4(uC*f,f); }`;
export class Hazards {
  constructor(F) {
    const w = this.w = F.w; this.F = F; this.l = []; const g = new T.CircleGeometry(1, 40).rotateX(-Math.PI / 2); this.pool = Array.from({ length: 16 }, () => { const o = new T.Mesh(g, w.mk(V_MARK, F_MARK, { uK: new T.Vector4(), uC: new V3() }, { transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6 })); o.matrixAutoUpdate = false; o.frustumCulled = false; o.visible = false; o.renderOrder = 71; w.scene.add(o); return o; }); this.lamps = [0, 1].map(() => { const l = { p: new V3(0, -999, 0), c: new V3() }; w.lights.push(l); return l; });
  }
  get p() { return this.F.p; }
  clear() { this.l = []; }
  /** A thing that lands on `R` metres after `T` seconds. */
  mark(x, y, z, R, T, el, dmg = .2) { this.l.push({ k: 0, x, y: this.w.ground(x, z), z, R, T, t: 0, el, dmg }); }
  ring(x, y, z, el, dmg = .22, R = 10) { this.l.push({ k: 1, x, y: this.w.ground(x, z), z, R, T: 1.35, t: 0, el, dmg }); }
  cloud(x, y, z, R, T = 5) { this.l.push({ k: 3, x, y: this.w.ground(x, z), z, R, T, t: 0, el: 3, dmg: 0 }); }
  bolt(x, y, z, yaw, up, el, dmg = .16, v = 13) { const c = Math.cos(up); this.l.push({ k: 9, x, y, z, vx: Math.sin(yaw) * c * v, vy: Math.sin(up) * v, vz: Math.cos(yaw) * c * v, T: 3, t: 0, el, dmg, big: dmg > .2 }); }
  hit(h, n, why) { if (h.nice) return; this.F.A.bite(n, h.x, h.z, why, h.el); }
  tick(d) {
    const p = this.p, q = p.p, fx = this.F.O.fx, w = this.w, on = this.F.G.state === 'play' && !p.ship; let i = 0; const lit = [];
    for (const h of this.l) {
      h.t += d; const E = EL[h.el], D = Math.hypot(q.x - h.x, q.z - h.z);
      if (h.k === 9) {
        const L = Math.hypot(h.vx, h.vy, h.vz) * d, u = new V3(h.vx, h.vy, h.vz).normalize(), from = new V3(h.x, h.y, h.z); h.vy -= (h.el === 3 ? 7 : 1.2) * d; const wall = w.col.cast(from, u, L + .1); h.x += h.vx * d; h.y += h.vy * d; h.z += h.vz * d; for (let k = 0; k < 2; k++) fx.add(h.x + (Math.random() - .5) * .2, h.y + (Math.random() - .5) * .2, h.z + (Math.random() - .5) * .2, 0, .5, 0, .30, h.big ? .55 : .34, .05, 3, 0, .9, E.fx[1]); lit.push([h, 1.6]);
        const near = on && Math.hypot(q.x - h.x, q.y + 1.1 - h.y, q.z - h.z) < (h.big ? 1.15 : .85); if (near) { this.hit(h, h.dmg, h.el === 1 ? 'Burned to a crisp' : h.el === 2 ? 'Frozen solid' : 'Poisoned'); h.t = 99; } if (near || wall || h.y < w.ground(h.x, h.z) + .1) { h.t = 99; this.pop(h, .8); if (h.el === 3) h.next = [h.x, h.y, h.z]; }
      } else if (h.k === 0) { if (h.t >= h.T) { if (!h.nice) this.pop(h, h.R * .55); if (on && D < h.R && Math.abs(q.y - h.y) < 2.2) this.hit(h, h.dmg, h.el === 1 ? 'Blown to bits' : h.el === 2 ? 'Frozen solid' : 'Poisoned'); } else lit.push([h, .5 + h.t / h.T]); }
      else if (h.k === 1) { const r = h.R * smooth(0, 1, h.t / h.T) ** .8 || 0; h.r = Math.max(.3, h.R * (h.t / h.T)); void r; const a = Math.random() * 6.28; for (let k = 0; k < 3; k++) { const b = a + k * 2.1, X = h.x + Math.cos(b) * h.r, Z = h.z + Math.sin(b) * h.r; fx.add(X, w.ground(X, Z) + .15, Z, 0, 2.2, 0, .5, .8, .15, 3, 0, .8, E.fx[1]); } if (on && !h.done && Math.abs(D - h.r) < .55) { if (q.y - w.ground(q.x, q.z) < .42) { h.done = true; this.hit(h, h.dmg, h.el === 1 ? 'You did not jump the fire' : 'You did not jump the ice'); } } lit.push([h, 1.2]); }
      else if (h.k === 2) { if (h.nice) lit.push([h, 1.1 * (h.a ?? 1)]); } else if (h.k === 3) { if (Math.random() < d * 14) { const a = Math.random() * 6.28, r = Math.sqrt(Math.random()) * h.R; fx.add(h.x + Math.cos(a) * r, h.y + .3, h.z + Math.sin(a) * r, 0, .35, 0, 1.8, .7, 1.9, 7, 0, .5, 0); } if (on && D < h.R && Math.abs(q.y - h.y) < 2 && h.t < h.T - .5) this.F.A.afflict?.(3); }
    }
    for (const h of this.l) if (h.next) { this.cloud(...h.next, 1.7, 3.5); h.next = null; }
    this.l = this.l.filter(h => h.t < h.T); for (const h of this.l) { if (h.k === 9 || i > 15) continue; const o = this.pool[i++], R = h.k === 1 ? h.r : h.R, e = 1.2, gx = (w.ground(h.x + e, h.z) - w.ground(h.x - e, h.z)) / 2 / e, gz = (w.ground(h.x, h.z + e) - w.ground(h.x, h.z - e)) / 2 / e; o.visible = true; o.material.uniforms.uK.value.set(h.k, h.k === 0 ? h.t / h.T : h.k === 1 ? 1 - .6 * h.t / h.T : h.k === 2 ? h.a ?? 1 : smooth(0, .4, h.t) * (1 - smooth(h.T - 1, h.T, h.t)), 0, 0); const c = h.c || EL[h.el].c; if (h.own?.b) { const P = h.own.to; h.x = P.x; h.y = P.y; h.z = P.z; } if (h.k === 2 && h.nice) h.a = smooth(0, .25, h.t) * (1 - smooth(h.T - .5, h.T, h.t)); o.material.uniforms.uC.value.set(c[0], c[1], c[2]).multiplyScalar(.55); const fl = h.flat ? 0 : 1; o.matrix.set(R, 0, 0, h.x, R * gx * fl, 1, R * gz * fl, h.y + .10, 0, 0, R, h.z, 0, 0, 0, 1); o.matrixWorldNeedsUpdate = true; } for (; i < 16; i++) this.pool[i].visible = false;
    const c = p.cam.position; lit.sort((a, b) => Math.hypot(a[0].x - c.x, a[0].z - c.z) - Math.hypot(b[0].x - c.x, b[0].z - c.z)); this.lamps.forEach((l, k) => { const e = lit[k]; if (!e) { l.p.set(0, -999, 0); return; } const E = e[0].c || EL[e[0].el].c; l.p.set(e[0].x, e[0].y + .5, e[0].z); l.c.set(...E).multiplyScalar(e[1]); });
  }
  pop(h, k) { const fx = this.F.O.fx, q = new V3(h.x, h.y + .2, h.z), t = EL[h.el].fx[1], D = this.p.p.distanceTo(q); fx.burst(q, 10 + 8 * k | 0, 2.6 * k + 1.5, 3.4, .6, .6 * k + .3, .1, 3, 1, .95, t); if (h.el === 2) fx.burst(q, 16, 4, 5, .8, .10, .05, 8, 11, 1); else if (h.el === 3) fx.burst(q, 8, 2, 1.4, 1.4, .5, 1.7, 7, 0, .6); else fx.burst(q, 7, 2.2, 1.8, 1.2, .4, 1.9, 1, -.5, .6, .6); this.F.s.at(h.el === 2 ? 'smash' : 'cannon', q, .30 + .25 * k, 10); if (D < 12) this.p.trauma = Math.min(1, this.p.trauma + .35 * k * (1 - D / 12)); if (h.el !== 3) this.w.flash?.(q, 3 * k); }
}

// ---- spikes under a loose board, and kegs that should not be standing there ----
export class Traps {
  constructor(G0) {
    const w = this.w = G0.w; this.G = G0; this.l = []; this.kegs = []; const r = rng(64); for (const [n, k] of [['Table Rock', 16], ['High Table', 16], ["Parrot's Teeth", 7], ['Jade Maze', 8], ['Fort Dread', 5]]) {
      const s = w.sites[n], put = (x, z) => { const y = w.ground(x, z); if (y < 1.6 || Math.hypot(w.ground(x + 1, z) - y, w.ground(x, z + 1) - y) > .38 || w.obst.some(o => Math.hypot(o[0] - x, o[1] - z) < o[2]) || this.l.some(t => Math.hypot(t.x - x, t.z - z) < 4)) return false; const a = r() * 6.28, m = at(x, y, z, a), q = { x, y, z, a, t: 0, p: w.mesh('trap', m, { cast: false, swap: { plank: 'dry' } }), s: w.mesh('spikes', m, { cast: false }) }; q.s.visible = false; q.id = this.l.length; this.l.push(q); return true; };
      for (const d of s.dig) for (let i = 0; i < 6; i++) { const a = r() * 6.28; if (put(d[0] + Math.cos(a) * 2.6, d[1] + Math.sin(a) * 2.6)) break; } for (let i = 0, got = 0; i < 500 && got < k; i++) { const a = r() * 6.28, q = s.r * .8 * Math.sqrt(r()); if (put(s.x + Math.cos(a) * q, s.z + Math.sin(a) * q)) got++; }
    }
  }
  tick(d) {
    const G0 = this.G, p = G0.p, q = p.p, F = G0.arms.F, s = G0.s; for (const t of this.l) {
      const D = Math.abs(t.x - q.x) + Math.abs(t.z - q.z); if (D > 90) { if (t.t) { t.t = 0; t.s.visible = false; } continue; } if (t.t > 0) { const w0 = t.t; t.t += d; const up = smooth(.42, .50, t.t) * (1 - smooth(2.0, 2.8, t.t)); t.s.visible = up > 0; t.s.matrix.multiplyMatrices(at(t.x, t.y - 1.35 * (1 - up), t.z, t.a), this.w.geo.spikes.deq); t.s.matrixWorldNeedsUpdate = true; if (w0 < .45 && t.t >= .45) { s.at('clang', new V3(t.x, t.y, t.z), .9, 9); if (Math.hypot(t.x - q.x, t.z - q.z) < 1.05 && q.y - t.y < 1.1 && G0.state === 'play') G0.arms.bite(.28, t.x + .01, t.z, 'You found the spikes'); if (!G0.crew?.guest) for (const f of F.l) if (f.hp > 0 && Math.hypot(f.x - t.x, f.z - t.z) < 1.1) F.hurt(f.id, 5, 0, 0, 2, 0); } if (t.t > 3.4) t.t = 0; continue; }
      const on = Math.hypot(t.x - q.x, t.z - q.z) < .95 && q.y - t.y < .5, foe = !on && D < 40 && F.l.some(f => f.hp > 0 && !f.wetk && Math.hypot(f.x - t.x, f.z - t.z) < .8); if (on || foe) { t.t = .001; s.at('step_wood1', new V3(t.x, t.y, t.z), 1, 8); if (on) G0.say('trap', 'Click. Move.'); }
    }
  }
}

// ---- open ground with somebody buried under it ----
class Field {
  constructor(G0, spec, i) {
    const w = this.w = G0.w; Object.assign(this, spec, { G: G0, i: 4 + i, n: i, full: false, back: 0, awake: false, asleep: true, idle: 0, c: new V3(spec.x, spec.y, spec.z) }); this.D = this; const r = rng(200 + i * 7), g = (x, z) => w.ground(x, z), put = (n, x, z, a, s = 1, o = {}) => { const e = w.mesh(n, at(x, g(x, z) + (o.dy || 0), z, a, s), { solid: true, ...o }); return e; }; this.lamps = [];
    const round = (n, R, f) => { for (let k = 0; k < n; k++) { const a = (k + .5) / n * 6.2832; f(this.x + Math.cos(a) * R, this.z + Math.sin(a) * R, a, k); } }, fire = (x, z, y, c) => { const l = { p: new V3(x, y, z), c: new V3(...c) }; w.lights.push(l); this.lamps.push(l); };
    if (i === 0) { for (let k = 0; k < 46; k++) { const a = r() * 6.28, R = 6 + r() * 17, x = this.x + Math.cos(a) * R, z = this.z + Math.sin(a) * R; if (g(x, z) < 3 || (Math.abs(x - this.x) < 2)) continue; put(r() < .28 ? 'cross' : 'grave' + (r() * 3 | 0), x, z, (r() - .5) * .5, .85 + r() * .35, { swap: { plank: 'dry' }, surf: 'rock' }); } put('coffin', this.x, this.z - 3, .4, 1.2, { swap: { plank: 'dry' } }); put('gibbet', this.x - 13, this.z + 8, .6, 1, { swap: { plank: 'dry' } }); put('gibbet', this.x + 14, this.z - 6, 3.4, 1, { swap: { plank: 'dry' } }); round(4, 12, (x, z, a) => { put('h_torch', x, z, a, 1, { solid: false }); w.mesh('h_tflame', at(x, g(x, z), z), { cast: false }); fire(x, z, g(x, z) + 1.9, [.5, 1.9, .7]); }); }
    else if (i === 1) { round(15, 20, (x, z, a, k) => { if (k % 5 !== 2) put('spire' + (k % 2), x, z, a, 1.1 + r() * .9, { surf: 'rock' }); }); round(6, 27, (x, z, a, k) => { if (g(x, z) > 1) put('spire' + (k % 2), x, z, a * 2, 1.8 + r(), { surf: 'rock' }); }); round(3, 13, (x, z) => fire(x, z, g(x, z) + 1.4, [.35, 1.1, 2.2])); }
    else if (i === 2) { round(5, 14, (x, z, a) => { put('cookpot', x, z, a, 1.7, { swap: { leather: 'gem2', spar: 'dry' } }); fire(x, z, g(x, z) + 1.7, [.35, 1.8, .25]); }); round(4, 18, (x, z, a) => put('gibbet', x, z, a, 1.1, { swap: { plank: 'dry' } })); }
    else { round(7, 19.5, (x, z, a, k) => { put('stack' + (k % 3), x, z, a, .34 + r() * .16, { dy: -1.5, surf: 'rock' }); }); round(5, 15, (x, z, a) => { put('h_torch', x, z, a, 1.5, { solid: false }); w.mesh('h_tflame', at(x, g(x, z), z, 0, 1.5), { cast: false }); fire(x, z, g(x, z) + 2.8, [2.6, .7, .12]); }); }
  }
  has(q) { return Math.hypot(q.x - this.x, q.z - this.z) < FIELD + 9 && Math.abs(q.y - this.y) < 9; }
  clear(x, z) { return Math.hypot(x - this.x, z - this.z) < FIELD + 3; }
  rouse() { if (this.awake) return; this.awake = true; this.G.hud.big(this.name, this.wake); this.G.s.play('horn', .8, .5); this.G.crew?.act('fx', 'wakeup', this.n, 0, 0); }
  fill() { const h = this.G.crew?.on ? 1 + .35 * (this.G.crew.size() - 1) : 1, F = this.G.arms.F, f = F.add(this.boss, this.x, this.y, this.z, 0, { den: this, post: [this.x, this.z], rise: 0, name: this.name }); f.hp = f.max = Math.round(f.max * h); this.full = true; this.f = f; }
  empty() { const F = this.G.arms.F; for (const f of F.l) if (f.den === this) { F.drop(f); f.dead = true; } F.l = F.l.filter(f => f.den !== this); this.full = this.awake = false; F.hz.clear(); }
  reinforce(b) { for (let i = 0; i < 2 + (b.called > 1 ? 1 : 0); i++) { const a = Math.random() * 6.28, R = 6 + Math.random() * 6, x = this.x + Math.cos(a) * R, z = this.z + Math.sin(a) * R; this.G.arms.F.add(this.help, x, this.w.ground(x, z), z, a, { den: this, post: [x, z], rise: .02 }); } }
  fell(f) { if (f.k !== this.boss) return; const F = this.G.arms.F; for (const o of F.l) if (o.den === this && o !== f && o.hp > 0) F.hurt(o.id, 60, 0, 0, 2, 0); this.back = this.G.sail.clock + DAY * 1.5; const l = this.n === 3 ? ['locked2', 'idol', 'chest', 'locked2', 'ingots', 'idol', 'chest'] : ['chest', 'ingots', 'idol', 'chest', 'goblet']; l.forEach((k, i) => { const a = i / l.length * 6.28, x = this.x + Math.cos(a) * 3.4, z = this.z + Math.sin(a) * 3.4; this.G.sail.lay(k, x, this.w.ground(x, z) + .06, z); }); F.prize(this.prize, `${this.name} is down`, `${this.prize} gold, and a blade worth more than all of it.`); this.G.tale.tell('beat', this.n); }
  tick(d, M, host) {
    const q = this.G.p.p, D = Math.hypot(q.x - this.x, q.z - this.z); if (D < 60) { if (!this.said) { this.said = true; } for (const l of this.lamps) if (Math.random() < d * 5) this.G.sail.fx.add(l.p.x + (Math.random() - .5) * .3, l.p.y, l.p.z + (Math.random() - .5) * .3, 0, 1, 0, .9, .16, .03, 3, -.4, .9, this.land === 2 ? 0 : this.land === 1 ? -2 : -1); }
    if (!host) return; const any = M.some(m => Math.hypot(m[1].x - this.x, m[1].z - this.z) < 75); if (!any) { if (this.full) this.empty(); return; } if (!this.full) { if (this.G.sail.clock > this.back) this.fill(); return; } const In = M.some(m => !m[3] && this.has(m[1]) && Math.hypot(m[1].x - this.x, m[1].z - this.z) < FIELD - 1); if (In && !this.awake) this.rouse(); this.quiet = M.some(m => this.has(m[1])) ? 0 : (this.quiet || 0) + d; if (this.quiet > 9 && this.awake) this.empty();
  }
}
export class Fields {
  constructor(G0) { this.G = G0; this.l = ARENAS.map((s, i) => new Field(G0, s, i)); }
  at(q) { return this.l.find(D => D.has(q)) || null; }
  near(q) { return this.l.some(D => Math.hypot(q.x - D.x, q.z - D.z) < 34); }
  tick(d) { const G0 = this.G; if (G0.state === 'title') return; const host = !G0.crew?.guest, M = host ? G0.arms.F.marks() : []; for (const D of this.l) D.tick(d, M, host); }
}
