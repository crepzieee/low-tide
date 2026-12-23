// Dune grass on every island. Tufts are made cell by cell around you, always the same ones in the same place, and only those in view are sent to the graphics chip.
import * as T from 'three';
import * as G from './glsl.js';
import { taken } from './den.js';
import { landAt } from './isles.js';
const CELL = 8, MAX = 300, ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const hash = (x, z) => { let h = Math.imul(x, 374761393) + Math.imul(z, 668265263) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return (h ^ h >>> 16) >>> 0; };
const rng = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
// colours read off scanned blades, root to tip: living, half dry, straw
const LIVE = [[.21, .17, .080], [.20, .215, .070], [.235, .285, .080], [.33, .34, .125]], HALF = [[.24, .17, .095], [.27, .235, .090], [.35, .315, .125], [.46, .38, .19]], DEAD = [[.36, .25, .15], [.50, .345, .19], [.60, .44, .25], [.66, .50, .30]];

/** One tuft a metre high: blades fanned from a root, each a bent, tapering ribbon. */
function tuft(blades, segs, wide) {
  const r = rng(77), p = [], n = [], c = [], ix = []; for (let b = 0; b < blades; b++) {
    const a = b * 2.39996 + r() * .7, k = Math.sqrt((b + .5) / blades), rr = .20 * k + r() * .05, h = (.62 + .38 * r()) * (1 - .18 * k), lean = .08 + .40 * k * (.4 + r()), bend = .10 + .62 * r() * (.3 + k), f = a + (r() - .5) * 1.1, w = (.0052 + .0038 * r()) * wide, dx = Math.cos(f), dz = Math.sin(f), q = r(), C = q < .62 ? LIVE : q < .84 ? HALF : DEAD, sh = .82 + .36 * r(), tw = (r() - .5) * 1.6, o = p.length / 3;
    for (let s = 0; s <= segs; s++) {
      const t = s / segs, out = lean * t + bend * t * t, y = h * (t - .34 * bend * t * t * t - (q > .84 ? .22 * t * t : 0)), x = Math.cos(a) * rr + dx * out * h, z = Math.sin(a) * rr + dz * out * h, g = f + Math.PI / 2 + tw * t, W = w * (s === segs ? 0 : (1 - t * t * .85) * (t < .15 ? .8 : 1)), wx = Math.cos(g) * W, wz = Math.sin(g) * W, i = Math.min(2.999, t * 3), j = i | 0, m = i - j, ao = .30 + .70 * Math.min(1, t * 1.9), col = [0, 1, 2].map(e => Math.min(255, Math.max(0, ((C[j][e] * (1 - m) + C[j + 1][e] * m) * sh) * 255)));
      const sl = (lean + 2 * bend * t), l = Math.hypot(sl, 1), N = [-dx / l, sl / l + .25, -dz / l]; for (const e of s === segs ? [0] : [-1, 1]) { p.push(x + wx * e, y, z + wz * e); n.push((N[0] + wx / W * e * .45 || N[0]) * 90, N[1] * 90, (N[2] + wz / W * e * .45 || N[2]) * 90, ao * 127); c.push(...col, t * 255); }
      if (s < segs) { const i0 = o + s * 2; if (s === segs - 1) ix.push(i0, i0 + 1, i0 + 2); else ix.push(i0, i0 + 1, i0 + 2, i0 + 2, i0 + 1, i0 + 3); }
    }
  }
  const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('nrm', new T.BufferAttribute(Int8Array.from(n), 4, true)); g.setAttribute('col', new T.BufferAttribute(Uint8Array.from(c), 4, true)); g.setIndex(ix); return g;
}

export class Grass {
  constructor(w, q) {
    this.w = w; this.R = q.grassR; this.D = q.grassD; this.cells = new Map(); this.holes = []; this.key = '';
    const read = (img) => { const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0); return x.getImageData(0, 0, c.width, c.height).data; }; this.nz = read(w.A.noise); this.mk = read(w.A.mask);
    this.L = [tuft(28, 3, 1.1), tuft(12, 2, 2.1), tuft(5, 2, 4.6)].map((g, i) => { const N = [1200, 3000, 4500][i], a = new T.InstancedBufferAttribute(new Float32Array(N * 4), 4).setUsage(T.DynamicDrawUsage), b = new T.InstancedBufferAttribute(new Float32Array(N * 4), 4).setUsage(T.DynamicDrawUsage); g.setAttribute('ia', a); g.setAttribute('ib', b); g.instanceCount = 0; const o = new T.Mesh(g, this.m ||= w.mk(G.V_GRASS, G.F_GRASS, { uGr: new T.Vector2(this.R, this.D) }, { side: T.DoubleSide })); o.name = 'grass'; o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = 2; w.scene.add(o); return { o, g, a, b, N, n: 0 }; });
    this.fr = new T.Frustum(); this.pm = new T.Matrix4(); this.sp = new T.Sphere(new T.Vector3(), CELL * .72 + 1.2);
  }
  /** The same soft noise the ground is painted with. */
  n(x, z, k) { const u = x * 512 - .5, v = z * 512 - .5, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, d = this.nz, P = (i, j) => d[((j & 511) * 512 + (i & 511)) * 4 + k]; return ((P(i, j) * (1 - a) + P(i + 1, j) * a) * (1 - b) + (P(i, j + 1) * (1 - a) + P(i + 1, j + 1) * a) * b) / 255; }
  /** How much grass the ground wants here, 0 to 1. Mirrors the ground shader. */
  want(x, z, y) {
    if (y < 1.5) return 0; let m; if (x > -319 && x < 319 && z > -339 && z < 299) m = this.mk[((z + 340 | 0) * 641 + (x + 320 | 0)) * 4 + 2] / 255; else { const mr = this.n(x * .03, z * .03, 0), mb = this.n(x * .03, z * .03, 2), gy = y + (mr - .5) * 8 + (this.n(x * .21, z * .21, 1) - .5) * 1.8; m = ss(4.6, 7.8, gy) * ss(.36, .52, this.n(x * .0085 + .37, z * .0085 + .37, 1) * .62 + mb * .38 + y * .0045); }
    const g = ss(.35, .65, m + (this.n(x * .062, z * .062, 0) - .5) * .6), pio = ss(1.7, 2.6, y) * ss(.60, .74, this.n(x * .047 + .13, z * .047 + .57, 1) * .7 + this.n(x * .17, z * .17, 0) * .3); return Math.max(g, pio * .55);
  }
  make(cx, cz) {
    const w = this.w, r = rng(hash(cx, cz)), a = [], b = []; let lo = 1e9, hi = -1e9; const mid = w.ground((cx + .5) * CELL, (cz + .5) * CELL); if (mid < -6) return { n: 0 }; const land = landAt(w, (cx + .5) * CELL, (cz + .5) * CELL); if (land === 1 || land === 2) return { n: 0 };
    for (let i = 0; i < MAX; i++) {
      const x = (cx + r()) * CELL, z = (cz + r()) * CELL, yaw = r() * 6.2832, s = r(), q = r(), y = w.ground(x, z); const k = this.want(x, z, y); if (q > k) continue; const gx = w.ground(x + .7, z) - y, gz = w.ground(x, z + .7) - y; if (Math.abs(gx) + Math.abs(gz) > .62) continue; if (taken(x, z, 0) || this.holes.some(h => Math.hypot(h[0] - x, h[1] - z) < h[2])) continue; if (w.camp && Math.hypot(x - w.camp.x, z - w.camp.z) < 5.5) continue; if (this.bare(x, z)) continue;
      const big = this.n(x * .011, z * .011, 0), dry = ss(.42, .66, big * .65 + this.n(x * .06, z * .06, 1) * .35 + (y < 5 ? .10 : 0)), clump = this.n(x * .13 + .2, z * .13, 0); a.push(x, y - .03, z, yaw); b.push((.34 + .52 * s * s + .38 * ss(.45, .7, clump)) * (y < 5 ? 1.12 : 1) * (.55 + .45 * k), land === 4 ? 1 : Math.min(1, dry + (r() - .5) * .3), gx / .7, gz / .7); lo = Math.min(lo, y); hi = Math.max(hi, y);
    } return { n: a.length / 4, a: Float32Array.from(a), b: Float32Array.from(b), y: (lo + hi) / 2 || 0, h: (hi - lo) / 2 || 0 };
  }
  /** Not through floors, piers or stalls. */
  bare(x, z) { for (const e of this.w.keep || []) if (Math.hypot(e[0] - x, e[1] - z) < e[2]) return true; return false; }
  mow() { this.cells.clear(); this.key = ''; }
  tick(cam, on) {
    for (const l of this.L) l.o.visible = on; if (!on) return; const p = cam.position, R = this.R, c0 = Math.floor(p.x / CELL), d0 = Math.floor(p.z / CELL), S = Math.ceil(R / CELL);
    if (this.ox !== c0 || this.oz !== d0) { this.ox = c0; this.oz = d0; const l = this.ring = []; for (let i = -S; i <= S; i++) for (let j = -S; j <= S; j++) { const d = Math.hypot(i, j); if (d <= S + .5) l.push([d, c0 + i, d0 + j]); } l.sort((a, b) => a[0] - b[0]); for (const k of this.cells.keys()) { const [x, z] = k.split(','); if (Math.hypot(x - c0, z - d0) > S + 4) this.cells.delete(k); } }
    let left = this.cells.size < 40 ? 400 : 5; const t0 = performance.now(); cam.updateMatrixWorld(); this.fr.setFromProjectionMatrix(this.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); for (const l of this.L) l.n = 0;
    for (const e of this.ring) {
      const k = e[3] ||= `${e[1]},${e[2]}`; let c = this.cells.get(k); if (!c) { if (left-- <= 0 || performance.now() - t0 > (left > 10 ? 250 : 4)) continue; this.cells.set(k, c = this.make(e[1], e[2])); } if (!c.n) continue;
      const X = (e[1] + .5) * CELL, Z = (e[2] + .5) * CELL, s = this.sp; s.center.set(X, c.y + .4, Z); s.radius = CELL * .72 + 1 + c.h; if (!this.fr.intersectsSphere(s)) continue; const d = Math.max(0, Math.hypot(X - p.x, Z - p.z) - CELL * .7), f = this.D * Math.min(1, Math.max(0, Math.pow(9 / Math.max(9, d), 1.05) + .02)), l = this.L[d < 4.5 ? 0 : d < 22 ? 1 : 2], n = Math.min(Math.ceil(c.n * f), l.N - l.n); if (n <= 0) continue; l.a.array.set(n === c.n ? c.a : c.a.subarray(0, n * 4), l.n * 4); l.b.array.set(n === c.n ? c.b : c.b.subarray(0, n * 4), l.n * 4); l.n += n;
    }
    for (const l of this.L) { l.g.instanceCount = l.n; l.o.visible = l.n > 0; if (l.n) for (const a of [l.a, l.b]) { a.clearUpdateRanges(); a.addUpdateRange(0, l.n * 4); a.needsUpdate = true; } }
  }
}
