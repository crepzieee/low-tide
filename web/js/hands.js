// Your own arms, holding whatever you hold, and every move they make with it.
// Everything here is in the camera's own space: x right, y up, -z into the picture.
import * as T from 'three';
import { clamp, lerp, smooth } from './world.js';
import { ArmRig, HANDS } from './armrig.js';
const V3 = T.Vector3, M4 = T.Matrix4, Q4 = T.Quaternion, EYE = 1.60, BACK = .05;
const out = (x, y, z) => [-x, y + EYE, BACK - z];           // camera space to the body's own space
const dir = (x, y, z) => [-x, y, -z];

/**
 * A move is a list of keys: [when 0..1, hand x y z, blade x y z]. The first key is always wherever the hand is now, so moves run into each other.
 * Wind up quick, cross the whole picture in about a tenth of a second, then carry on past the target before coming back.
 */
const REST = { blade: [.26, -.235, -.47, -.20, .88, -.42], axe: [.27, -.26, -.46, -.30, .86, -.40], thrust: [.25, -.20, -.40, -.16, .22, -.96], block: [.17, -.14, -.44, -.86, .50, -.06] }; REST.rod = REST.thrust;
export const MOVES = {
  // forehand, high right to low left
  cut1: { len: .60, hit: [.27, .47], side: 1, chain: .56, keys: [[.20, .37, .06, -.34, .62, .74, .22], [.30, .33, .04, -.46, .55, .62, -.56], [.38, .13, -.08, -.62, .02, .30, -.95], [.46, -.12, -.20, -.60, -.70, -.06, -.70], [.56, -.27, -.29, -.47, -.95, -.26, .02], [.68, -.27, -.31, -.42, -.90, -.24, .20]], kick: [-.012, .016, .020] },
  // backhand, low left to high right
  cut2: { len: .58, hit: [.24, .45], side: -1, chain: .56, keys: [[.16, -.25, -.16, -.40, -.88, .34, .28], [.27, -.18, -.15, -.52, -.82, .30, -.46], [.36, .06, -.13, -.64, -.10, .24, -.96], [.45, .30, -.10, -.56, .72, .22, -.62], [.55, .41, -.09, -.44, .95, .26, .05], [.68, .40, -.13, -.42, .84, .42, .16]], kick: [.006, -.018, -.018] },
  // both feet planted, over the top
  cut3: { len: .82, hit: [.36, .54], side: 0, chain: .78, big: true, keys: [[.20, .22, .16, -.30, .28, .72, .62], [.32, .19, .19, -.33, .16, .62, .76], [.40, .13, .09, -.52, .06, .74, -.64], [.47, .05, -.10, -.64, -.02, .10, -.99], [.56, -.01, -.31, -.58, -.10, -.60, -.78], [.72, -.01, -.34, -.54, -.12, -.56, -.80]], kick: [-.034, 0, .006] },
  // a held swing let go
  heavy: { len: .74, hit: [.12, .40], side: 1, chain: .72, big: true, keys: [[.10, .42, .06, -.36, .72, .60, -.30], [.19, .20, -.05, -.64, .16, .30, -.94], [.28, -.12, -.20, -.64, -.74, -.04, -.66], [.40, -.34, -.32, -.44, -.96, -.30, .10], [.62, -.34, -.35, -.40, -.88, -.28, .30]], kick: [-.018, .030, .036] },
  jab: { len: .56, hit: [.26, .46], side: 0, chain: .60, thrust: true, keys: [[.20, .30, -.17, -.24, -.10, .16, -.98], [.36, .10, -.13, -.86, -.03, .07, -1], [.50, .11, -.14, -.84, -.03, .06, -1]], kick: [.010, 0, .004] },
  chop: { len: .62, hit: [.40, .46], side: 0, chain: 1, big: true, keys: [[.26, .30, .02, -.36, .86, .46, .10], [.36, .24, -.04, -.50, .62, .28, -.70], [.44, .10, -.12, -.58, -.10, .02, -1], [.60, .10, -.12, -.57, -.08, .05, -1]], kick: [-.012, 0, .004] },
  // over the shoulder and away
  toss: { len: .40, hit: null, side: 0, chain: .80, keys: [[.24, .30, .10, -.27, .10, .86, .50], [.40, .11, .01, -.66, -.06, .34, -.94], [.58, .05, -.13, -.60, -.12, -.20, -.97]], kick: [-.010, .004, 0] },
  hoist: { len: .26, stay: true, keys: [[1, .31, .035, -.17, -.05, .10, -1]] },
  hurl: { len: .52, side: 0, chain: 1, keys: [[.16, .32, .045, -.12, -.05, .11, -1], [.32, .12, .02, -.72, -.03, .04, -1], [.55, .06, -.14, -.62, -.06, -.16, -1]], kick: [-.02, 0, .01] },
  raise: { len: .30, stay: true, keys: [[1, .43, .08, -.30, .78, .58, .20]] },
};
const HARD = { axe: 1.30, trident: 1.05, tide: .92, cutlass: 1, rust: 1.04, sabre: .90, katana: .80, anchor: 1.42, harpoon: .96 };

/** How far the handle leans from square across the hand, and how thick it is, by kind of weapon. */
const BAR = { blade: [.0165, .30], axe: [.0175, .22], thrust: [.0165, .24], bow: [.020, .16], pistol: [.019, .12], long: [.021, .10], haft: [.0175, .22], fore: [.026, .10], spoke: [.021, .20], sack: [.013, .05] };
/** How wide the arms see the world, in degrees. The land can be as wide as you like, the hands keep their shape. */
const LENS = 56;

/** Both arms, hung from the camera. */
export class Hands extends ArmRig {
  constructor(w, cam) {
    super(w, cam); this.cam = cam; this.held = {}; this.hold = null; this.home(); this.mv = null; this.u = 0; this.cur = [...REST.blade]; this.from = [...REST.blade]; this.stop = 0; this.lag = [0, 0]; this.k = 0; this.kick = new V3(); this.kv = new V3(); this.pull = 0; this.lk = 0; this.sack = null; this.trail();
  }
  /** The pale streak the edge leaves behind it. */
  trail() {
    const N = this.N = 22, g = new T.BufferGeometry(); this.tp = new Float32Array(N * 2 * 3); this.ta = new Float32Array(N * 2 * 2); for (let i = 0; i < N; i++) for (let j = 0; j < 2; j++) this.ta[(i * 2 + j) * 2 + 1] = j; g.setAttribute('position', new T.BufferAttribute(this.tp, 3)); g.setAttribute('q', new T.BufferAttribute(this.ta, 2)); const ix = []; for (let i = 0; i < N - 1; i++) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } g.setIndex(ix); this.hist = [];
    this.tm = new T.Mesh(g, new T.ShaderMaterial({ glslVersion: T.GLSL3, uniforms: { uC: { value: new V3(.86, .93, 1) }, uK: { value: 1 } }, vertexShader: 'in vec2 q; out vec2 v; void main(){ v=q; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'in vec2 v; out vec4 o; uniform vec3 uC; uniform float uK; void main(){ float a=pow(v.x,1.4)*(.10+.90*pow(v.y,1.8))*smoothstep(1.02,.93,v.y); o=vec4(uC,a*uK); }', transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.NormalBlending })); this.tm.frustumCulled = false; this.tm.renderOrder = 75; this.tm.visible = false; this.g.add(this.tm);
  }
  play(n, w) { this.mv = MOVES[n]; this.mvn = n; this.u = 0; this.from = [...this.cur]; this.len = this.mv.len * (HARD[w] || 1); this.hist = []; return this.mv; }
  halt() { this.mv = null; this.u = 0; }
  get busy() { return !!this.mv && this.u < 1; }
  shove(x, y, z) { this.kv.x += x; this.kv.y += y; this.kv.z += z; }
  /** Position and blade direction at u, through the keys with rounded corners. */
  sampleMove(u, rest) {
    const K = this.mv.keys, L = [[0, ...this.from], ...K, ...(this.mv.stay ? [] : [[1, ...rest]])]; let i = 1; while (i < L.length - 1 && L[i][0] < u) i++; const a = L[i - 1], b = L[i], p = L[i - 2] || a, q = L[i + 1] || b, h = b[0] - a[0] || 1, t = clamp((u - a[0]) / h, 0, 1), t2 = t * t, t3 = t2 * t, r = []; const last = i === L.length - 1;
    for (let k = 1; k < 7; k++) { const m0 = i < 2 ? 0 : (b[k] - p[k]) / (b[0] - p[0]) * h, m1 = last ? 0 : (q[k] - a[k]) / (q[0] - a[0]) * h; r.push((2 * t3 - 3 * t2 + 1) * a[k] + (t3 - 2 * t2 + t) * m0 + (-2 * t3 + 3 * t2) * b[k] + (t3 - t2) * m1); } return r;
  }
  /** Where a gun's lock sits, forward of the hand that holds it. */
  stock(b) { const f = this.gripAt || [.085, .065], y = new V3(-this.gun.x, this.gun.y, -this.gun.z), z = new V3(this.up.x, -this.up.y, this.up.z); return this.palmOf('R', b[0]).addScaledVector(y, f[0]).addScaledVector(z, -f[1]); }
  palmOf(s, r = .0165) { return this.bar(r).applyQuaternion(this.hand(s)).add(this.at(`${s} Hand`)); }
  /** Which way the head of an axe has to be turned on its haft so the edge, not the back, arrives first. */
  turned(K, d) {
    if (K !== 'axe') return 0; let a = 0; if (this.mv?.hit) { const m = (this.mv.hit[0] + this.mv.hit[1]) / 2, R = REST.axe, t = u => { const q = this.sampleMove(u, R), l = Math.hypot(q[3], q[4], q[5]) || 1; return new V3(q[0] + q[3] / l * .5, q[1] + q[4] / l * .5, q[2] + q[5] / l * .5); }, w = Math.max(.02, m - .06), v = t(m).sub(t(w)), q = this.hand('R').clone(), l = new V3(...dir(v.x, v.y, v.z)).applyQuaternion(q.invert()); a = Math.atan2(-l.y, -l.x); }
    if (this.mv?.hit) this.edge = a; this.turnK = lerp(this.turnK || 0, this.mv?.hit ? 1 : 0, 1 - Math.exp(-14 * d)); return (this.edge || 0) * this.turnK;
  }
  /**
   * One frame. o: item (what is held), kind (blade, axe, thrust, bow, pistol, long), k (0 away .. 1 up), block, walk, bob, sway [x,y], aim 0..1, pull 0..1, load 0..1, sack, wet
   */
  frame(d, o) {
    const g = this.g, c = this.cam, e = r => 1 - Math.exp(-r * d), K = o.kind === 'rod' ? 'thrust' : o.kind; if (!this.ga) this.home(this.zoom = Math.tan(c.fov * Math.PI / 360) / Math.tan(LENS * Math.PI / 360)); g.visible = o.k > .01; if (!g.visible) { this.hist = []; this.tm.visible = false; return; } this.time = (this.time || 0) + d;
    // hit-stop: the blade bites, shivers, then carries on
    let step = d; if (this.stop > 0) { this.stop -= d; step = d * .04; } if (this.mv) { this.u = Math.min(this.u + step / this.len, 1); if (this.u >= 1 && !this.mv.stay) { this.mv = null; } }
    this.kv.multiplyScalar(Math.exp(-11 * d)); this.kv.addScaledVector(this.kick, -130 * d); this.kick.addScaledVector(this.kv, d); const kick = this.kick, L = this.lag; L[0] = lerp(L[0], clamp(o.sway[0] * 2.4, -.12, .12), e(12)); L[1] = lerp(L[1], clamp(o.sway[1] * 2.0, -.10, .10), e(12)); const t = this.time, w = o.walk, bx = Math.cos(o.bob) * .011 * w, by = -Math.abs(Math.sin(o.bob)) * .016 * w + Math.sin(t * 1.5) * .0035, sh = this.stop > 0 ? Math.sin(t * 160) * .006 : 0, sq = clamp(c.aspect / 1.5, .62, 1), dn = (1 - smooth(0, 1, o.k)) * -.55;
    let grip = 0, P, B, X = null, LP = null, LX = null, LZ = null, lf = .2, rf = 1; const drop = (p, a = 1) => [p[0] * sq * .84 + bx * a - L[0] * .35 + kick.x + sh, p[1] * .74 + by * a + L[1] * .4 + dn + kick.y, p[2] * 1.06 + kick.z];
    if (K === 'blade' || K === 'axe' || K === 'thrust') {
      const run = o.run || 0, R = [...(o.rest || REST[K])]; if (o.block > 0) for (let i = 0; i < 6; i++) R[i] = lerp(R[i], REST.block[i], smooth(0, 1, o.block)); R[1] -= .05 * run; R[2] += .06 * run; R[3] -= .35 * run; R[5] += .30 * run; let q = this.mv ? this.sampleMove(this.u, R) : this.cur.map((v, i) => lerp(v, R[i], e(14))); if (!this.mv) { const N = Math.hypot(q[3], q[4], q[5]) || 1; q[3] /= N; q[4] /= N; q[5] /= N; } this.cur = q; P = drop(q, this.mv ? .3 : 1); B = new V3(q[3] - L[0] * 1.5, q[4], q[5] + L[1] * .8).normalize();
      if (K === 'axe' || (this.mv?.big && K !== 'thrust')) { /* the free hand helps */ const j = K === 'axe' ? -.17 : -.10, h = new V3(...P).addScaledVector(B, j); LP = [h.x, h.y, h.z]; LZ = B; lf = 1; grip = 1; if (K !== 'axe') { const m = smooth(.30, .42, this.u) * (1 - smooth(.62, .92, this.u)); const s = [-.30 * sq + bx, -.42, -.36]; LP = LP.map((v, i) => lerp(s[i], v, m)); grip = m; } } else if (K === 'thrust') { const h = new V3(...P).addScaledVector(B, o.rest ? -.22 : .42); LP = [h.x, h.y - .01, h.z]; LZ = B; lf = 1; }
      else { const s = this.mv ? Math.sin(Math.min(1, this.u * 1.25) * Math.PI) * (this.mv.side || .4) : 0; LP = drop([-.27 - .06 * s, -.30 + .05 * Math.abs(s), -.40 + .10 * s], 1.4); LX = [.25, .25, -1]; LZ = new V3(.35, 1, .1); lf = .45; }
    } else if (K === 'bow') {
      const a = smooth(0, 1, o.aim), pl = o.pull, tr = o.snap > 0 ? Math.sin(o.snap * 60) * .012 * o.snap : 0; P = null; const bow = drop([lerp(-.20, -.075, a) + tr, lerp(-.27, -.105, a), lerp(-.52, -.66, a)], 1 - a * .7); this.bowP = bow; B = new V3(lerp(.62, .20, a), lerp(.76, .98, a), lerp(-.20, .0, a)).normalize(); LP = bow; LZ = B; lf = 1; const s = new V3(...bow), bk = new V3(0, 0, 1), ax = new V3().crossVectors(B, new V3(0, 0, -1)).normalize(); this.fw = new V3().crossVectors(ax, B).normalize().multiplyScalar(-1); if (this.fw.z > 0) this.fw.negate(); void bk; if (this.bo) s.add(this.bo); const nock = s.clone().addScaledVector(this.fw, -(.155 + .20 * pl)); this.nock = nock; const h = a > .02 && o.nocked ? nock : new V3(...drop([.26, -.36 - .12 * (o.load || 0), -.36], 1)); this.hp = this.hp ? this.hp.lerp(h, e(o.nocked && pl > .02 ? 60 : 13)) : h.clone(); X = [.16, .10, -1]; P = [this.hp.x + .036, this.hp.y - .026, this.hp.z + .100]; rf = .72; this.rz = new V3(.35, 1, .05);
    } else if (K === 'pistol') {
      const a = o.aim, ld = o.load, rec = o.rec || 0; P = drop([lerp(.21, .085, a), lerp(-.20, -.128, a) - ld * .07 + rec * .055, lerp(-.50, -.47, a) + rec * .10], 1 - a * .7); B = new V3(lerp(-.10, -.012, a) - ld * .45 - L[0], lerp(.06, .012, a) + rec * .75 + ld * .75 + L[1] * .6, -1).normalize(); this.gun = B; if (ld > .02) { const m = Math.sin(t * 13) * .03, h = new V3(...P).addScaledVector(B, .30 + m); LP = [h.x - .03, h.y + .05 + m, h.z]; LX = [.7, -.35, -.4]; LZ = new V3(-.3, .3, -1); lf = .9; } else { LP = drop([-.30, -.40, -.36], 1.4); LX = [.25, .3, -1]; LZ = new V3(.35, 1, .1); lf = .5; }
    } else if (K === 'long') {
      const a = o.aim, ld = o.load, rec = o.rec || 0; P = drop([lerp(.16, .055, a), lerp(-.205, -.135, a) - ld * .05 + rec * .05, lerp(-.30, -.24, a) + rec * .13], 1 - a * .7); B = new V3(lerp(-.16, -.02, a) - ld * .40 - L[0], lerp(.07, .012, a) + rec * .42 + ld * .52 + L[1] * .6, -1).normalize(); this.gun = B; this.gripAt = o.grip; const m = ld > .02 ? Math.sin(t * 9) * .07 : 0, h = new V3(...P).addScaledVector(B, .33 + ld * .16 + m); LP = [h.x - .010, h.y - .022 + ld * .07, h.z]; LX = [.55, .35, -.75]; LZ = new V3(-.15, .1, -1); lf = .82;
    } else { P = drop([.32, -.62, -.30]); B = new V3(0, 1, 0); LP = drop([-.32, -.62, -.30]); LX = [.25, .3, -1]; LZ = new V3(.35, 1, .1); }
    // a sack of gold swings from the left hand
    if (o.sack > .01 && !(K === 'axe' || K === 'thrust' || K === 'bow' || K === 'long') && !(this.mv?.big) && o.load < .02) { const s = smooth(0, 1, o.sack), q = drop([-.31 + Math.sin(o.bob * .5) * .012 * w, -.255 - .3 * (1 - s) + Math.sin(o.bob) * .010 * w, -.50], 1.2); LP = LP.map((v, i) => lerp(v, q[i], s)); LX = [.30, -.28, -1]; LZ = new V3(-.20, .30, .1).lerp(new V3(1, .10, .25), s); lf = 1; this.sackAt = [...LP]; } else this.sackAt = null;
    // something is leaving through the left hand
    { const q = o.cast; if (q && q.w > .01) { const s = [-.32, -.62, -.30], F0 = LX || [.25, .3, -1]; LP = (LP || s).map((v, i) => lerp(v, q.p[i], q.w)); LX = F0.map((v, i) => lerp(v, q.x[i], q.w)); LZ = (LZ || new V3(.35, 1, .1)).clone().normalize().lerp(q.z.clone().normalize(), q.w); lf = lerp(lf, q.f, q.w); grip = 0; if (q.w > .3) this.sackAt = null; } }
    // the arms, then the fingers
    const cam = v => new V3(-v.x, v.y, -v.z), RB = BAR[K] || BAR.blade, two = K === 'axe' || K === 'thrust' || grip > .5, LB = K === 'bow' ? BAR.bow : K === 'long' ? BAR.fore : two ? BAR.haft : this.sackAt ? BAR.sack : BAR.blade, neg = v => new V3(-v.x, -v.y, -v.z), FAR = { R: [-1, -1.5, -.35], L: [1, -1.5, -.35] };
    // the handle crosses the palm at a slant: the hand is turned that much away from the thing it holds
    const lean = (s, p, X0, Z0, tilt) => { const q = out(...p), pole = FAR[s]; let x; if (X0) x = new V3(...dir(...X0)); else { const E = this.sh[s].clone().add(new V3(s === 'R' ? -.10 : .10, -.30, .10)), z = new V3(...dir(Z0.x, Z0.y, Z0.z)).normalize(), f = new V3(...q).sub(E).normalize(); f.addScaledVector(z, -f.dot(z)); if (f.length() < .25) f.add(new V3(0, 0, .4)).addScaledVector(z, -f.dot(z)); x = f.normalize(); } const z = new V3(...dir(Z0.x, Z0.y, Z0.z)).normalize(), y = new V3().crossVectors(z, x).normalize(); x.crossVectors(y, z); const t = tilt * (s === 'R' ? -1 : 1), c0 = Math.cos(t), s0 = Math.sin(t), X = x.clone().multiplyScalar(c0).addScaledVector(z, -s0), Z = z.clone().multiplyScalar(c0).addScaledVector(x, s0); this.reach(s, ...q, pole, 1, false, [X.toArray(), Z.toArray()]); };
    if (K === 'pistol' || K === 'long') { const up = new V3(0, 1, 0).addScaledVector(this.gun, -this.gun.y).normalize(); lean('R', P, this.gun.toArray(), up, RB[1]); this.up = up; } else if (K === 'bow') lean('R', P, X, this.rz, 0); else lean('R', P, null, B, RB[1]);
    { const bar = LP && (two || K === 'bow' || K === 'long' || this.sackAt), T_ = bar ? LB[1] : 0; lean('L', LP, LX, neg(LZ), T_);
      // the left palm goes to its own place on the thing, not just near it
      const at = K === 'long' ? this.stock(RB).addScaledVector(cam(this.gun), .30 + (LP.slide || 0)).addScaledVector(cam(this.up), -.012) : grip || K === 'thrust' ? this.palmOf('R', RB[0]).addScaledVector(cam(B), K === 'thrust' ? (o.rest ? -.24 : .40) : K === 'axe' ? -.15 : -.095) : null, gk = K === 'long' ? 1 - .75 * smooth(0, 1, o.load) : K === 'thrust' ? 1 : grip;
      if (K === 'bow') { const v = this.palmOf('L', LB[0]).sub(this.at('L Hand')); this.bo = new V3(-v.x, v.y, -v.z); }
      if (at) for (let i = 0; i < 2; i++) { const v = at.clone().sub(this.palmOf('L', LB[0])).multiplyScalar(i ? 1 : gk); if (i && gk < .99) break; LP = [LP[0] - v.x, LP[1] + v.y, LP[2] - v.z]; lean('L', LP, LX, neg(LZ), T_); }
      const cast = o.cast && o.cast.w > .3, e1 = e(16), hang = this.mixed(HANDS.rest, HANDS.fist, .12 + .10 * Math.sin(t * .7) ** 2 + .5 * (o.run || 0));
      this.fingers('L', cast ? (o.cast.fruit ? this.hug(Math.min(.036, o.cast.fruit[1] * .6), .1) : o.cast.horn ? this.hug(.021, .1) : o.cast.pose ? HANDS[o.cast.pose] : o.cast.f > .7 ? HANDS.fist : this.mixed(HANDS.spread, HANDS.claw, clamp(o.cast.f * 2.6, 0, 1))) : bar ? this.hug(LB[0], LB[1], K === 'bow' ? 1 : 0) : K === 'pistol' && o.load > .02 ? HANDS.pinch : hang, e1);
      let r; if (K === 'bow') r = o.nocked && o.aim > .02 ? HANDS.hook : this.mixed(HANDS.rest, HANDS.pinch, o.load ? 1 : .3); else if (K === 'pistol' || K === 'long') { r = [...this.hug(RB[0], RB[1])]; const sq_ = clamp((o.rec || 0) * 3, 0, 1); r[0] = .04; r[1] = .52 + .10 * sq_; r[2] = .62 + .34 * sq_; r[3] = .40; } else if (K && K !== 'none') r = this.hug(RB[0], RB[1]); else r = hang; this.fingers('R', r, e1); this.gr.set(cast ? 0 : bar ? 1 : .2, K && K !== 'none' ? 1 : .2); }
    this.skin();
    // what is held
    const put = (m) => { if (!this.hold) return; this.hold.matrix.multiplyMatrices(m, this.w.geo[this.hold.name].deq); this.hold.matrixWorldNeedsUpdate = true; }, palm = (s, b = s === 'R' ? RB : LB) => new M4().compose(this.palmOf(s, b[0]), this.hand(s), new V3(1, 1, 1)).multiply(new M4().makeRotationY(b[1] * (s === 'R' ? 1 : -1))), basis = (x, y, z, p) => new M4().makeBasis(x, y, z).setPosition(p);
    if (this.hold) {
      if (K === 'bow') { const p = palm('L'), o_ = new V3().setFromMatrixPosition(p), y = cam(B), z = cam(this.fw), x = new V3().crossVectors(y, z).normalize(); put(basis(x, y, z, o_)); this.strings(o_, y, z, x, o); }
      else if (K === 'pistol' || K === 'long') { const p = palm('R'), y = cam(this.gun), z = cam(this.up).negate(), x = new V3().crossVectors(y, z).normalize(), f = o.grip || [.085, .065], q = new V3().setFromMatrixPosition(p).addScaledVector(y, f[0]).addScaledVector(z, -f[1]); put(basis(x, y, z, q)); this.muzzle = q.clone().addScaledVector(y, o.barrel || .35); }
      else put(palm('R').multiply(new M4().makeBasis(new V3(0, 1, 0), new V3(0, 0, 1), new V3(1, 0, 0))).multiply(new M4().makeRotationY(K === 'axe' ? this.turned(K, d) : Math.PI)));
    }
    { const on = !!o.cast?.horn; if (on && !this.hornM) { this.hornM = this.w.mesh('w_horn', new M4(), { parent: this.g, cast: false }); this.hornM.frustumCulled = false; } if (this.hornM) { this.hornM.visible = on; if (on) { const p = new V3().setFromMatrixPosition(palm('L')); this.hornM.matrix.multiplyMatrices(basis(cam(new V3(1, 0, 0)), cam(new V3(0, 1, 0)), cam(new V3(0, 0, 1)), p).multiply(new M4().makeRotationX(-.42)).multiply(new M4().makeRotationY(-.20)), this.w.geo.w_horn.deq); this.hornM.matrixWorldNeedsUpdate = true; } } }
    { const q = o.cast?.w > .05 && o.cast.fruit; if (this.eatM && this.eatM.name !== q?.[0]) { this.w.drop(this.eatM); this.eatM = null; } if (q) { if (!this.eatM) { this.eatM = this.w.mesh(q[0], new M4(), { parent: this.g, cast: false }); this.eatM.frustumCulled = false; } const g = this.w.geo[q[0]], c = g.g.boundingSphere.center.clone().applyMatrix4(g.deq), s = q[2]; if (q[0] === 'fr_pine') c.y = .09; this.eatM.matrix.multiplyMatrices(new M4().makeTranslation(this.palmOf('L', q[1]).add(new V3(0, .022, 0))).multiply(new M4().makeRotationZ(.25)).multiply(new M4().makeScale(s, s, s)).multiply(new M4().makeTranslation(-c.x, -c.y, -c.z)), g.deq); this.eatM.matrixWorldNeedsUpdate = true; } }
    if (this.sackM) { this.sackM.visible = !!this.sackAt; if (this.sackAt) { const p = new V3().setFromMatrixPosition(palm('L')), s = o.fill, a = Math.sin(o.bob * .5) * .10 * w; const m = new M4().makeTranslation(p.x, p.y + .035, p.z).multiply(new M4().makeRotationZ(a + L[0] * 2)).multiply(new M4().makeRotationX(L[1] * 1.5)).multiply(new M4().makeRotationY(.5)).multiply(new M4().makeScale(s, .75 + s * .25, s)); this.sackM.matrix.multiplyMatrices(m, this.w.geo.sack.deq); this.sackM.matrixWorldNeedsUpdate = true; } }
    this.streak(d, o);
  }
  /** Both hands on the spokes. The arms hang in the ship, not from the camera, so you can look round while you steer. */
  steer(d, b) {
    const g = this.g, S = 1.50, y0 = 5.72, z0 = -11.08, A = this.ga ||= { L: Math.PI / 4, R: -Math.PI / 4 }, F = Math.PI / 4; g.visible = true; this.tm.visible = false; if (this.hold) this.hold.visible = false; if (this.sackM) this.sackM.visible = false; if (this.str) this.str.visible = this.arrow.visible = false;
    g.matrix.copy(this.cam.matrixWorld).invert().multiply(b.M).multiply(new M4().makeTranslation(0, y0, z0)).multiply(new M4().makeScale(S, S, S)); this.time = (this.time || 0) + d; for (const q of ['L', 'R']) this.fingers(q, this.hug(BAR.spoke[0] / S * 1.2, .1), .3); this.gr.set(1, 1);
    for (const [s, k] of [['L', 1], ['R', -1]]) { const f = k * F; let a = f - b.wheel; a -= Math.round((a - f) / F) * F; const off = a - A[s]; A[s] += off * (1 - Math.exp(-(Math.abs(off) > .3 ? 13 : 30) * d)); const go = clamp(Math.abs(off) * 1.4, 0, 1), r = .88, x = Math.sin(A[s]), y = Math.cos(A[s]), u = s === 'L' ? -1 : 1; this.reach(s, (x * r - k * .02) / S, (7.56 + y * r - y0) / S - .035, (-9.98 - z0) / S - .055 - go * .10, [k * .8, -1, -.1], 1, false, [[-k * .15, .30, 1], [x * u, y * u, 0]]); }
    this.skin(); g.matrixWorldNeedsUpdate = true;
  }
  /** Back to hanging from the camera. */
  home(z = 1) { this.g.matrix.makeScale(z, z, 1).multiply(new M4().makeTranslation(0, -EYE, BACK)).multiply(new M4().makeRotationY(Math.PI)); this.g.matrixWorldNeedsUpdate = true; }
  give(n) { if (this.arrow) this.arrow.visible = false; if (this.str) this.str.visible = false; if (this.hold && this.hold.name !== n) this.hold.visible = false; this.hold = n ? this.held[n] ||= this.w.mesh(n, new M4(), { parent: this.g, cast: false }) : null; if (this.hold) { this.hold.visible = true; this.hold.frustumCulled = false; } if (!this.sackM && this.w.geo.sack) { this.sackM = this.w.mesh('sack', new M4(), { parent: this.g, cast: false }); this.sackM.frustumCulled = false; this.sackM.visible = false; } }
  /** The bowstring, and the arrow on it. */
  strings(p, y, z, x, o) {
    if (!this.str) { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(18), 3)); g.setIndex([0, 1, 2, 1, 3, 2, 2, 3, 4, 3, 5, 4]); this.str = new T.Mesh(g, new T.MeshBasicMaterial({ color: 0x9a8a6c, side: T.DoubleSide })); this.str.frustumCulled = false; this.g.add(this.str); this.arrow = this.w.mesh('w_arrow', new M4(), { parent: this.g, cast: false }); this.arrow.frustumCulled = false; } const S = this.str.geometry.attributes.position, pt = (h, b) => p.clone().addScaledVector(y, h).addScaledVector(z, b), k = o.nocked ? o.pull : 0, hum = o.snap > 0 ? Math.sin(o.snap * 90) * .02 * o.snap : 0, V = [pt(.62, -.155), pt(0, -.155 - .20 * k + hum), pt(-.62, -.155)]; V.forEach((v, i) => { S.setXYZ(i * 2, v.x + x.x * .0016, v.y + x.y * .0016, v.z + x.z * .0016); S.setXYZ(i * 2 + 1, v.x - x.x * .0016, v.y - x.y * .0016, v.z - x.z * .0016); }); S.needsUpdate = true; this.str.visible = true; this.arrow.visible = !!o.nocked; if (o.nocked) { const q = V[1].clone().addScaledVector(x, -.018).addScaledVector(y, .02); this.arrow.matrix.multiplyMatrices(new M4().makeBasis(x, z, new V3().crossVectors(x, z)).setPosition(q), this.w.geo.w_arrow.deq); this.arrow.matrixWorldNeedsUpdate = true; }
  }
  streak(d, o) {
    const m = this.mv, on = m?.hit && this.u > m.hit[0] - .05 && this.u < m.hit[1] + .10 && this.hold && !m.thrust, H = this.hist; if (on) { const M = this.hold.matrix.clone().multiply(this.w.geo[this.hold.name].deq.clone().invert()), tip = o.tip || .80, a = new V3(0, tip * .45, 0).applyMatrix4(M), b = new V3(0, tip, 0).applyMatrix4(M), l = H[H.length - 1]; if (l && l.b.distanceTo(b) > .10) { const n = Math.min(5, Math.ceil(l.b.distanceTo(b) / .10)), ha = new V3(0, EYE, BACK); for (let i = 1; i < n; i++) { const r = (x, y) => { const p = x.clone().lerp(y, i / n), L = lerp(x.distanceTo(ha), y.distanceTo(ha), i / n); return p.sub(ha).setLength(L).add(ha); }; H.push({ a: r(l.a, a), b: r(l.b, b), t: lerp(l.t, this.time, i / n) }); } } H.push({ a, b, t: this.time }); }
    while (H.length && (this.time - H[0].t > .13 || H.length > this.N)) H.shift(); const T_ = this.tm; T_.visible = H.length > 2; if (!T_.visible) return; const p = this.tp, q = this.ta, n = H.length; for (let i = 0; i < this.N; i++) { const h = H[Math.min(i, n - 1)], k = i * 6; p[k] = h.a.x; p[k + 1] = h.a.y; p[k + 2] = h.a.z; p[k + 3] = h.b.x; p[k + 4] = h.b.y; p[k + 5] = h.b.z; q[i * 4] = q[i * 4 + 2] = Math.min(i, n - 1) / (n - 1) * (1 - clamp((this.time - h.t) / .13, 0, 1)) ** .6; } T_.geometry.attributes.position.needsUpdate = T_.geometry.attributes.q.needsUpdate = true; T_.material.uniforms.uK.value = o.glow ? .9 : m?.big ? .85 : .66; T_.material.uniforms.uC.value.set(...(o.glow || [.86, .93, 1]));
  }
}
