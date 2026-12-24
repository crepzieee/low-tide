// The two arms you see: their bones, their skin and cloth, and how fingers close round a thing.
// Every hand has the same axes: x toward the fingertips, y out of the palm, z = x cross y (the thumb side on the right hand, the far side on the left).
import * as T from 'three';
import { COMMON, LIGHT } from './glsl.js';
import { clamp, lerp } from './world.js';
const V3 = T.Vector3, M4 = T.Matrix4, Q4 = T.Quaternion, un = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer;

const V_ARM = COMMON + /* glsl */`in vec2 uv2; in vec3 nrm; in vec4 col; uniform vec4 uDq; out vec3 wp,wn; out vec4 vc; out vec2 vuv;
#include <skinning_pars_vertex>
void main(){ vec3 p=position*uDq.w+uDq.xyz; mat4 S=getBoneMatrix(skinIndex.x)*skinWeight.x+getBoneMatrix(skinIndex.y)*skinWeight.y+getBoneMatrix(skinIndex.z)*skinWeight.z+getBoneMatrix(skinIndex.w)*skinWeight.w; vec4 w=modelMatrix*(S*vec4(p,1.)); wp=w.xyz; wn=normalize(mat3(modelMatrix)*(mat3(S)*nrm)); vuv=uv2; vc=col; gl_Position=projectionMatrix*viewMatrix*w; }`;
const F_ARM = COMMON + LIGHT + /* glsl */`in vec3 wp,wn; in vec4 vc; in vec2 vuv; out vec4 o; uniform sampler2D tA,tN; uniform vec4 uCoat; uniform vec2 uGrip; uniform float uIn;
vec3 bump(vec3 n,float h,float k){ vec3 a=cross(gY,n),b=cross(n,gX); float d=dot(gX,a); vec3 g=sign(d)*(dFdx(h)*a+dFdy(h)*b); return normalize(abs(d)*n-g*k); }
void main(){ gX=dFdx(wp); gY=dFdy(wp); vec3 g=normalize(wn)*(gl_FrontFacing?1.:-1.),n=g; float kind=floor(vc.r*8.5+.5), ao=mix(.30,1.,smoothstep(.15,.95,vc.g)), ro=.8, me=0., skin=0.; vec3 a; vec2 fw=fwidth(vuv);
 if(kind<.5){ vec4 t=texture(tA,vuv); a=t.rgb*t.rgb; vec3 nt=texture(tN,vuv).xyz*2.-1.; vec2 ux=dFdx(vuv),uy=dFdy(vuv); vec3 Tn=gX*uy.y-gY*ux.y,B=gY*ux.x-gX*uy.x; float il=inversesqrt(max(max(dot(Tn,Tn),dot(B,B)),1e-16)); n=normalize(n*max(nt.z,.3)+(Tn*nt.x-B*nt.y)*il*sign(ux.x*uy.y-uy.x*ux.y)*(gl_FrontFacing?1.:-1.));
  float k=smoothstep(.27,1.,t.a); ro=.56; skin=1.; if(vuv.x<.6172) ro=mix(ro,.30,k); else if(vc.a<.5) a=mix(a,a*vec3(.10,.15,.19)+vec3(.002,.005,.006),k*.90);
  ao*=mix(1.,.50,smoothstep(.45,.95,vc.b)*(vc.a>.5?uGrip.y:uGrip.x)); }
 else { vec2 m=vuv; float n0=texture(tNoise,m*vec2(7.,7.)).r, n1=texture(tNoise,m*vec2(31.,31.)).g;
  bool own=uCoat.a>.5, plain=uCoat.a>1.5&&uCoat.a<3.5; vec3 coat=own?uCoat.rgb:vec3(.135,.012,.011), cuff=own?(plain?uCoat.rgb*.62:uCoat.rgb*.75):vec3(.014,.024,.085), gold=vec3(.72,.44,.13);
  if(kind<2.5){ bool c=kind>1.5; a=(c?cuff:coat)*(.62+.75*n0)*(.86+.28*n1); float f=520., v=smoothstep(.42,.16,max(fw.x,fw.y)*f); float tw=sin((m.x+m.y*.55)*f*6.2832)*.5+.5; a*=1.-.20*v*(1.-tw); n=bump(n,tw*.00030*v+n0*.0016,1.); ro=.90; a+=coat*.10*pow(1.-max(dot(n,normalize(uCam-wp)),0.),3.);
   if(!c&&!plain){ float s=abs(m.x-.17); if(false&&s<.004) a=gold*.5; }
   if(c&&!plain){ float y=m.y, e=min(abs(y-.0300),abs(y-.1190)); float z=smoothstep(.0052,.0044,e); float br=sin((m.x*2.+abs(y-.03)*1.6)*900.)*.5+.5; a=mix(a,gold*(.42+.75*br),z); me=z*.75; ro=mix(ro,.42,z); n=bump(n,z*(.0010+.0005*br),1.); float s=smoothstep(.0014,.0008,abs(abs(y-.0745)-.0305)); a=mix(a,gold*.6,s); me=max(me,s*.6); }
   if(uCoat.a>3.5){ a=a*.6; } }
  else if(kind<3.5){ vec3 l=vec3(.60,.545,.43); if(plain&&uCoat.a>2.5) l=mix(vec3(.62,.58,.50),vec3(.035,.055,.17),smoothstep(-.10,.10,sin(m.y*6.2832*42.))); a=l*(.70+.42*n0)*(.90+.18*n1); float f=640., v=smoothstep(.40,.15,max(fw.x,fw.y)*f); vec2 q=sin(m*f*6.2832)*.5+.5; a*=1.-.16*v*q.x*q.y; n=bump(n,(q.x+q.y)*.00016*v+n0*.0009,1.); ro=.92; skin=.25; }
  else if(kind<4.5){ a=gold*(.75+.4*n0); me=.95; ro=.30+.22*n1; }
  else if(kind<5.5){ a=vec3(.105,.046,.019)*(.55+.9*n0); float cr=abs(texture(tNoise,m*vec2(19.,19.)).b-.5); n=bump(n,-smoothstep(.10,.0,cr)*.0006+n1*.0005,1.); a*=1.-.35*smoothstep(.06,.0,cr); ro=.50+.2*n0; }
  else if(kind<6.5){ a=vec3(.038,.017,.008)*(.6+.8*n0); n=bump(n,n1*.0005,1.); ro=.46; }
  else { a=vec3(.02,.22,.12); ro=.08; } }
 vec3 c=lit(a,n,ro,me,uIn*ao,wp,g); float nl=dot(n,uSun); if(skin>0.) c+=a*vec3(1.,.30,.17)*skin*uSunC*smoothstep(-.42,.12,nl)*(1.-smoothstep(.0,.5,nl))*.17*ao*shadow(wp,g); c+=a*vec3(1.05,.60,.27)*uDen*(.55+.45*n.y)*ao;
 if(uCoat.a>3.5&&kind>.5&&kind<2.5){ float f=pow(1.-max(dot(g,normalize(uCam-wp)),0.),2.); if(uCoat.a<4.5) c+=vec3(.02,.50,.26)*(.12+f*.9); else { float q=abs(texture(tNoise,vuv*vec2(5.,5.)).r-.5), r=smoothstep(.045,.0,q)*(.55+.45*sin(uT*1.7+vuv.y*30.)); c+=vec3(1.9,.36,.03)*r+vec3(.30,.03,.0)*f; } }
 o=vec4(tone(fogc(c,wp)),1.); }`;

/** Outfits with their sleeves rolled up; everyone else wears a coat. */
const ROLLED = new Set(['stripes', 'vest']);
/** Fingers: [sideways, first, second, last joint] from the pointing finger to the little one, in radians. Thumb: which way it leaves the hand, where its pad looks, two joints. */
export const HANDS = {
  rest: { f: [[.05, .34, .46, .26], [.01, .44, .52, .30], [-.03, .54, .58, .34], [-.08, .62, .60, .36]], t: [[.72, .30, .62], [.30, .55, -.78], .22, .26] },
  open: { f: [[.10, .06, .12, .08], [.02, .04, .10, .08], [-.06, .08, .12, .08], [-.16, .12, .16, .10]], t: [[.60, .16, .78], [.45, .70, -.55], .10, .06] },
  claw: { f: [[.13, -.06, .62, .50], [.03, -.10, .66, .52], [-.08, -.04, .64, .50], [-.20, .02, .60, .46]], t: [[.55, .34, .76], [.45, .60, -.66], .30, .44] },
  fist: { f: [[.03, 1.36, 1.62, 1.00], [.0, 1.42, 1.66, 1.02], [-.02, 1.46, 1.64, 1.02], [-.05, 1.48, 1.58, 1.0]], t: [[.70, .66, .26], [-.05, .45, -.89], .62, .72] },
  pinch: { f: [[.02, .86, .98, .42], [.0, .90, 1.00, .46], [-.03, 1.18, 1.22, .70], [-.06, 1.30, 1.28, .74]], t: [[.74, .56, .36], [.10, .55, -.83], .34, .30] },
  hook: { f: [[.02, .42, 1.42, .72], [.0, .52, 1.46, .74], [-.03, .66, 1.48, .76], [-.06, 1.10, 1.50, .90]], t: [[.80, .30, .50], [.10, .60, -.80], .40, .50] },
  point: { f: [[.02, .10, .10, .06], [.0, 1.30, 1.50, .9], [-.02, 1.38, 1.52, .9], [-.05, 1.42, 1.50, .9]], t: [[.72, .62, .30], [.0, .5, -.87], .50, .55] },
  spread: { f: [[.20, -.12, .10, .06], [.04, -.14, .08, .06], [-.12, -.10, .10, .06], [-.30, -.04, .14, .08]], t: [[.42, .10, .90], [.60, .70, -.40], .02, .02] } };

export class ArmRig {
  constructor(w, parent) {
    const D = w.A.hands, n = this.n = D.bones.length * 2, B = D.bones.length; this.w = w; this.D = D; this.g = new T.Group(); this.g.matrixAutoUpdate = false; parent.add(this.g); this.ix = {}; this.par = []; const W = []; ['L', 'R'].forEach((s, k) => D.bones.forEach((b, i) => { this.ix[`${s} ${b}`] = k * B + i; this.par.push(D.par[i] < 0 ? -1 : k * B + D.par[i]); W.push(new M4().fromArray(D.rest[s][i])); }));
    this.inv = W.map(m => m.clone().invert()); this.off = W.map((m, i) => this.par[i] < 0 ? new V3() : new V3().setFromMatrixPosition(m).applyMatrix4(this.inv[this.par[i]])); this.q = W.map(() => new Q4()); this.p = W.map(() => new V3()); this.sh = { L: new V3(.21, 1.29, -.02), R: new V3(-.21, 1.29, -.02) }; this.arm = { u: this.off[1].length(), f: this.off[3].length() };
    const bones = W.map(() => new T.Bone()); this.sk = new T.Skeleton(bones, W.map(() => new M4())); this.sk.update = () => {}; this.sk.computeBoneTexture(); this.co = new T.Vector4(0, 0, 0, 0); this.gr = new T.Vector2(); const tA = w.tex('hands_a', 8, true, false), tN = w.tex('hands_n', 8, true, false); this.M = {};
    for (const [k, d] of Object.entries(D.geo)) { const g = new T.BufferGeometry(), A = (m, a, s, nz = true) => g.setAttribute(m, new T.BufferAttribute(a, s, nz)); A('position', new Uint16Array(un(d.p)), 4); A('nrm', new Int8Array(un(d.nr)), 4); A('uv2', new Uint16Array(un(d.uv)), 2); A('col', new Uint8Array(un(d.c)), 4); A('skinIndex', new Uint8Array(un(d.sk)), 4, false); A('skinWeight', new Uint8Array(un(d.sw)), 4); g.setIndex(new T.BufferAttribute(new Uint16Array(un(d.ix)), 1)); g.boundingSphere = new T.Sphere(new V3(0, 1.3, 0), 3);
      const m = w.mk(V_ARM, F_ARM, { tA, tN, uDq: new T.Vector4(...d.lo, d.sc), uCoat: this.co, uGrip: this.gr, uIn: 1 }, { side: k === 'skin' ? T.FrontSide : T.DoubleSide }), o = new T.SkinnedMesh(g, m); o.matrixAutoUpdate = false; o.bindMode = 'detached'; o.skeleton = this.sk; o.boundingSphere = g.boundingSphere; o.computeBoundingSphere = () => {}; o.frustumCulled = false; o.renderOrder = -2; this.M[k] = o; this.g.add(o); d.p = d.nr = d.uv = d.c = d.sk = d.sw = d.ix = null; }
    this.F = { L: this.flat(HANDS.rest), R: this.flat(HANDS.rest) }; this.wrap = new Map(); this.far = 99; this.outfit('captain', [0, 0, 0], 0);
  }
  /** Coat or rolled sleeves, and in what colour. */
  outfit(k, c, trim) { this.co.set(...(c || [0, 0, 0]), trim); const r = ROLLED.has(k); this.M.coat.visible = !r; this.M.roll.visible = r; const g = this.D.geo.skin.g; this.M.skin.geometry.setDrawRange(0, r ? g[0][1] + g[1][1] : g[0][1]); }
  flat(p) { return [...p.f.flat(), ...p.t[0], ...p.t[1], p.t[2], p.t[3]]; }
  /** Moves the fingers of one hand toward a pose. */
  fingers(s, pose, k = 1) { const a = this.F[s], b = Array.isArray(pose) ? pose : this.flat(pose); for (let i = 0; i < a.length; i++) a[i] = lerp(a[i], b[i], k); }
  mixed(a, b, k) { a = this.flat(a); b = Array.isArray(b) ? b : this.flat(b); return a.map((v, i) => lerp(v, b[i], k)); }
  /**
   * Closes the fingers round a bar of radius `r` lying across the palm: every joint folds until its own bone meets the bar.
   * `tilt` is how far the bar leans from square across the hand, the way a handle really sits.
   */
  hug(r, tilt = .30, thumb = 0) {
    const key = `${r}|${tilt}|${thumb}`; if (this.wrap.has(key)) return this.wrap.get(key); const C = this.bar(r), f = [], R = this.D.rad; for (let i = 0; i < 4; i++) {
      const b = this.ix[`R F${i + 1}0`], o = this.off[b], l = [this.off[b + 1].length(), this.off[b + 2].length(), this.D.tip[i + 1]], cx = C.x + Math.tan(tilt) * (o.z - C.z), cy = C.y; let x = o.x, y = o.y, a = 0; const out = [-o.z * 1.1 - tilt * .10];
      for (let k = 0; k < 3; k++) { const want = r + Math.min(R[i + 1][k], .0125) * (k ? .84 : .80), top = [1.62, 1.85, 1.15][k]; let t = 0; for (; t < top; t += .02) { const c = Math.cos(a + t), s = Math.sin(a + t), u = clamp((cx - x) * c + (cy - y) * s, l[k] * .12, l[k]); if (k ? Math.hypot(x + c * l[k] - cx, y + s * l[k] - cy) < want * (k > 1 ? .94 : .98) : Math.hypot(x + c * u - cx, y + s * u - cy) < want) break; }  out.push(t); a += t; x += Math.cos(a) * l[k]; y += Math.sin(a) * l[k]; } f.push(out); }
    const p = this.flat({ f, t: thumb === 1 ? [[.52, .34, .78], [.40, .56, -.72], .30, .10] : [[.30, .84, .34], [.90, -.25, -.30], .95 - r * 10, 1.05 - r * 16] }); this.wrap.set(key, p); return p;
  }
  /** Where the middle of a bar of radius r lies in the palm. */
  bar(r) { return new V3(.075, .019 + r, -.002); }
  at(name) { return this.p[this.ix[name]].clone(); }
  hand(s) { return this.q[this.ix[`${s} Hand`]]; }
  /** Bends an arm so the wrist is at (x, y, z). `pole` is where the elbow leans. `hand` is [fingers point, z axis]. */
  reach(s, x, y, z, pole, _w, _l, hand) {
    const I = this.ix[`${s} UpperArm`], A = this.sh[s], b = this.arm.f, G = new V3(x, y, z), D = G.clone().sub(A); let d = D.length(); D.divideScalar(d || 1); const far = d - (this.arm.u + b - .004); const S = A, k0 = far > 0 ? 1 + far / this.arm.u : 1, a = this.arm.u * k0; (this.long ||= {})[s] = k0; d = Math.max(d, Math.abs(a - b) + .02); const P = new V3(...pole); P.addScaledVector(D, -P.dot(D)).normalize(); const c = clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1), E = S.clone().addScaledVector(D, a * c).addScaledVector(P, a * Math.sqrt(1 - c * c)), U = E.clone().sub(S).normalize(), F = G.clone().sub(E).normalize();
    const N = new V3().crossVectors(U, F); if (N.lengthSq() < 1e-6) N.crossVectors(P, D); N.normalize(); if (s === 'R') N.negate(); const basis = (X, Y) => { const Z = new V3().crossVectors(X, Y).normalize(); return new Q4().setFromRotationMatrix(new M4().makeBasis(X, new V3().crossVectors(Z, X), Z)); }, qf = basis(F, N); this.p[I].copy(S); this.p[I + 1].copy(E); this.p[I + 2].copy(E); this.p[I + 3].copy(G); this.q[I].copy(basis(U, N));
    let qh = qf.clone(), tw = 0; if (hand) { const X = new V3(...hand[0]).normalize(), Z = new V3(...hand[1]), Y = new V3().crossVectors(Z, X).normalize(); Z.crossVectors(X, Y); qh = new Q4().setFromRotationMatrix(new M4().makeBasis(X, Y, Z)); const r = qf.clone().invert().multiply(qh); tw = 2 * Math.atan2(r.x, r.w); tw = Math.atan2(Math.sin(tw), Math.cos(tw)); const k = this.tw ||= {}; if (k[s] != null && Math.abs(tw - k[s]) > Math.PI) tw += Math.PI * 2 * Math.sign(k[s] - tw); if (Math.abs(tw) > 4) tw -= Math.PI * 2 * Math.sign(tw); k[s] = tw; }
    const rx = t => new Q4().setFromAxisAngle(new V3(1, 0, 0), t); this.q[I + 1].copy(qf).multiply(rx(tw * .30)); this.q[I + 2].copy(qf).multiply(rx(tw * .88)); this.q[I + 3].copy(qh);
  }
  /** Places every finger bone and hands the lot to the graphics card. */
  skin() {
    const e = new T.Euler(), q = new Q4(), m = new M4(), one = new V3(1, 1, 1); for (const s of ['L', 'R']) { const k = s === 'R' ? 1 : -1, H = this.ix[`${s} Hand`], a = this.F[s]; for (let f = 0; f < 5; f++) for (let j = 0; j < 3; j++) { const i = H + 1 + f * 3 + j, P = this.par[i]; if (f) { const o = (f - 1) * 4; q.setFromEuler(j ? e.set(0, 0, a[o + 1 + j]) : e.set(0, -a[o] * k, a[o + 1], 'YZX')); } else if (j) q.setFromEuler(e.set(0, 0, a[21 + j])); else { const X = new V3(a[16], a[17], a[18] * k).normalize(), Y = new V3(a[19], a[20], a[21] * k); Y.addScaledVector(X, -Y.dot(X)).normalize(); q.setFromRotationMatrix(m.makeBasis(X, Y, new V3().crossVectors(X, Y))); }
      this.p[i].copy(this.off[i]).applyQuaternion(this.q[P]).add(this.p[P]); this.q[i].multiplyQuaternions(this.q[P], q); } }
    const b = this.sk.boneMatrices; for (let i = 0; i < this.n; i++) m.compose(this.p[i], this.q[i], i % (this.n / 2) ? one : new V3(this.long?.[i ? 'R' : 'L'] || 1, 1, 1)).multiply(this.inv[i]).toArray(b, i * 16); this.sk.boneTexture.needsUpdate = true;
  }
}
