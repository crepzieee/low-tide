// Builds the bay from the packed Blender models and drives the sun, sky, sea and shadows.
import * as T from 'three';
import { level, taken } from './den.js';
import { floors, landAt, landOf } from './isles.js';
import * as G from './glsl.js';
import { Grass } from './grass.js';
import { Colliders } from './physics.js';

const V3 = T.Vector3, M4 = T.Matrix4, D = Math.PI / 180;
export const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const DAY = 1200, SUNSET = 760; const key = (a, t) => { const f = clamp(t, 0, .9999) * (a.length - 1), i = f | 0; return Array.isArray(a[0]) ? a[i].map((v, k) => lerp(v, a[i + 1][k], f - i)) : lerp(a[i], a[i + 1], f - i); };
const unb64 = s => { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < a.length; i++) a[i] = b.charCodeAt(i); return a; };
const place = (x, y, z, yaw = 0, s = 1, tiltX = 0, tiltZ = 0) => new M4().compose(new V3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(0, yaw, 0)).multiply(new T.Quaternion().setFromEuler(new T.Euler(tiltX, 0, tiltZ))), new V3(s, s, s));

const TEX = ['rock_a', 'rock_n', 'timber_a', 'timber_n', 'wood_a', 'wood_n', 'emblem', 'crust_a', 'crust_n', 's_rip', 's_trod', 's_shell', 'g_moss', 'g_turf', 'noise', 'foam', 'mask', 'swell_d', 'swell_s', 'lace', 'caustic', 'reef', 'leaves', 'kelp', 'beast_dog', 'hands_a', 'hands_n'];
// how many times its own size away a thing is still drawn, where the usual 150 is a waste
const THIN = { whale: 32, ship_plank_far: 26, ship_plank: 26, ship_iron: 12, ship_spar: 30, lantern: 260, sloop: 60 };
const JSONS = ['layout', 'height', 'rocks', 'props', 'cave', 'ship', 'brig', 'isle', 'isles', 'sea', 'fish', 'reefs', 'home', 'trees', 'hold', 'weeds', 'arms', 'den', 'wild', 'beasts', 'more', 'town', 'hands', 'cabin', 'steel', 'magic', 'fair', 'saur', 'dino', 'deep', 'rig'];
export const ANIMALS = ['sardine', 'fusilier', 'neptune', 'parrot', 'knifejaw', 'lion', 'snap', 'trevally', 'cuda', 'grouper', 'tuna', 'moray', 'puffer', 'wrasse', 'anthias', 'chromis', 'clown', 'tang', 'ytang', 'butter', 'angel', 'hammer', 'blacktip', 'whaleshark', 'turtle', 'ray', 'shark', 'whale', 'redcrab', 'hermit', 'urchin', 'starfish']; TEX.push(...ANIMALS.map(n => 'fish_' + n));

/** Things that never move: their place is worked out once and never looked at again. */
const still = o => { o.updateMatrixWorld(true); o.matrixWorldAutoUpdate = false; };

/** Downloads everything, reporting real bytes as they arrive. */
export async function loadAssets(progress) {
  const total = 30e6; let got = 0; const out = {};
  const get = async (url) => {
    const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}`);
    const parts = [], rd = r.body.getReader();
    for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got += value.length; progress(Math.min(got / total, 1)); }
    return new Blob(parts);
  };
  await Promise.all([...TEX.map(async n => { out[n] = await createImageBitmap((await get(`a/${n}.webp`)).slice(0, undefined, 'image/webp'), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); }),
    ...JSONS.map(async n => { out[n] = JSON.parse(await (await get(`a/${n}.json`)).text()); }), (async () => { out.people = JSON.parse(await (await get('a/people.json')).text()); })(), (async () => { out.peopleB = await (await get('a/people.bin')).arrayBuffer(); })()]);
  return out;
}

export class World {
  constructor(renderer, A, q) {
    this.r = renderer; this.q = q; this.A = A; this.L = A.layout; this.scene = new T.Scene(); this.scene.matrixWorldAutoUpdate = true;
    this.col = new Colliders(this); this.geo = {}; this.mats = {}; this.vis = []; this.lods = []; this.culls = []; this.cullN = 0; this.pairs = []; this.inst = new Map(); this.lights = []; this.ships = []; this.obst = []; this.casters = []; this.day = -1; this.time = 0; this.shadowAt = new V3(1e9, 0, 0); this.shadowT = 0; this.envT = 0;
    this.low = 0; this.flood = -6; this.front = -9999; this.top = 5;
    this.heights(); level(this); floors(this); this.uniforms(); this.materials(); this.unpack();
    this.oceanData(); this.skyAndEnv(); this.shadows(); this.terrain(); this.water(); this.rocks(); this.life(); this.sets(); this.islands(); this.reefs(); this.halos(); this.setDay(.08);
  }

  // ---- data ----
  heights() {
    const h = this.A.height, b = unb64(h.d), n = h.n * h.n, f = this.hf = new Float32Array(n);
    for (let z = 0, i = 0; z < h.n; z++) for (let x = 0, a = 0; x < h.n; x++, i++) { a = (a + (b[i] | b[i + n] << 8)) & 65535; f[i] = h.lo + a / 65535 * h.span; }
    const full = this.r.extensions.has('OES_texture_float_linear');
    const t = this.tH = new T.DataTexture(full ? f : Uint16Array.from(f, T.DataUtils.toHalfFloat), h.n, h.n, T.RedFormat, full ? T.FloatType : T.HalfFloatType);
    t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true;
    const I = this.A.isles, un = (d, n) => { const b = unb64(d), f = new Float32Array(n * n), N = n * n; for (let z = 0, i = 0; z < n; z++) for (let x = 0, a = 0; x < n; x++, i++) { a = (a + (b[i] | b[i + N] << 8)) & 65535; f[i] = a / 65535 * 200 - 70; } return f; };
    this.isleL = I.L; this.tiles = I.tiles.map(t => ({ ...t, h: un(t.d, t.n), x1: t.x + (t.n - 1) * t.s, z1: t.z + (t.n - 1) * t.s })); this.sites = I.sites; this.modL = I.mods; const wf = un(I.w.d, I.w.n), W = this.tW = new T.DataTexture(Uint16Array.from(wf, T.DataUtils.toHalfFloat), I.w.n, I.w.n, T.RedFormat, T.HalfFloatType); W.minFilter = W.magFilter = T.LinearFilter; W.needsUpdate = true; this.wmap = { ...I.w, h: wf };
  }
  ground(x, z) {
    if (x < -319.9 || x > 319.9 || z < -339.9 || z > 299.9) { let g = -99; for (const t of this.tiles) { if (x <= t.x || x >= t.x1 || z <= t.z || z >= t.z1) continue; const u = (x - t.x) / t.s, v = (z - t.z) / t.s, i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * t.n + i, h = t.h; g = Math.max(g, lerp(lerp(h[k], h[k + 1], a), lerp(h[k + t.n], h[k + t.n + 1], a), b)); } return g > -90 ? g : this.open(x, z); }
    const fx = clamp(x + 320, 0, 639.99), fz = clamp(z + 340, 0, 639.99), ix = fx | 0, iz = fz | 0, a = fx - ix, b = fz - iz, i = iz * 641 + ix, h = this.hf;
    return lerp(lerp(h[i], h[i + 1], a), lerp(h[i + 641], h[i + 642], a), b);
  }
  /** Open sea floor between the islands, from the coarse map. */
  open(x, z) { const m = this.wmap, u = clamp((x - m.x) / m.s, 0, m.n - 1.001), v = clamp((z - m.z) / m.s, 0, m.n - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * m.n + i, h = m.h; return lerp(lerp(h[k], h[k + 1], a), lerp(h[k + m.n], h[k + m.n + 1], a), b); }
  frontAt(x) { const t = this.time; return this.front + 9 * Math.sin(x * .019 + 1) + 4 * Math.sin(x * .047 + t * .25) + 1.6 * Math.sin(x * .13 - t * .6); }
  /** Same looping waves the graphics chip draws, read on the processor so ships and swimmers ride them. */
  oceanData() {
    const d = this.film('swell_d', 128, false).image.data, o = this.od = new Float32Array(64 * 16384 * 3); for (let i = 0, n = 64 * 16384; i < n; i++) for (let k = 0; k < 3; k++) o[i * 3 + k] = (d[i * 4 + k] / 255 * 2 - 1) * 5;
  }
  /** 64 pictures of the sea from one sheet, stacked so the graphics chip can blend, repeat and shrink them properly. */
  film(n, N, mip) {
    if ((this.films ||= {})[n]) return this.films[n]; const c = document.createElement('canvas'); c.width = c.height = N * 8; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(this.A[n], 0, 0); const s = new Uint32Array(x.getImageData(0, 0, N * 8, N * 8).data.buffer), o = new Uint32Array(N * N * 64); for (let f = 0; f < 64; f++) for (let j = 0; j < N; j++) { const at = ((f >> 3) * N + j) * N * 8 + (f & 7) * N; o.set(s.subarray(at, at + N), (f * N + j) * N); }
    const t = this.films[n] = new T.DataArrayTexture(new Uint8Array(o.buffer), N, N, 64); t.format = T.RGBAFormat; t.wrapS = t.wrapT = T.RepeatWrapping; t.generateMipmaps = mip; t.minFilter = mip ? T.LinearMipmapLinearFilter : T.LinearFilter; t.magFilter = T.LinearFilter; if (mip) t.anisotropy = Math.min(this.q.hq ? 2 : 1, this.r.capabilities.getMaxAnisotropy()); t.needsUpdate = true; return t;
  }
  disp(px, pz, t, out) {
    const f = (t / 16 % 1) * 64, f0 = f | 0, fk = f - f0, u = (px - Math.floor(px)) * 128, v = (pz - Math.floor(pz)) * 128, i = u | 0, j = v | 0, a = u - i, b = v - j, o = this.od, I0 = i & 127, I1 = i + 1 & 127, J0 = (j & 127) * 128, J1 = (j + 1 & 127) * 128, F0 = f0 % 64 * 16384, F1 = (f0 + 1) % 64 * 16384, g = 1 - fk, w0 = (1 - a) * (1 - b), w1 = a * (1 - b), w2 = (1 - a) * b, w3 = a * b, q0 = (J0 + I0) * 3, q1 = (J0 + I1) * 3, q2 = (J1 + I0) * 3, q3 = (J1 + I1) * 3, A = F0 * 3, B = F1 * 3;
    for (let k = 0; k < 3; k++) out[k] = (o[A + q0 + k] * w0 + o[A + q1 + k] * w1 + o[A + q2 + k] * w2 + o[A + q3 + k] * w3) * g + (o[B + q0 + k] * w0 + o[B + q1 + k] * w1 + o[B + q2 + k] * w2 + o[B + q3 + k] * w3) * fk; return out;
  }
  wave(x, z) {
    const g = this.ground(x, z), lv = this.front > -9000 && z < this.frontAt(x) ? this.flood : this.low; if (g > lv + 1) return lv; const k = (smooth(-.4, 9, lv - g) * .94 + .06) * this.u.uSea.value, t = this.time, A = [0, 0, 0], B = [0, 0, 0]; let X = x, Z = z, y = 0;
    for (let i = 0; i < 2; i++) { this.disp(X / 128, Z / 128, t, A); this.disp((.848 * X - .530 * Z) / 41, (.530 * X + .848 * Z) / 41, t * 1.77, B); const s = .25, bx = B[0] * s, bz = B[2] * s, dx = (A[0] + bx * .848 + bz * .530) * k, dz = (A[2] - bx * .530 + bz * .848) * k; y = (A[1] + B[1] * s) * k; X = x - dx; Z = z - dz; } return lv + y;
  }
  surface(p) { return this.front > -9000 && p.z < this.frontAt(p.x) ? this.flood : this.low; }
  tex(n, aniso = 1, mip = true, wrap = true) {
    const t = new T.Texture(this.A[n]); t.wrapS = t.wrapT = wrap ? T.RepeatWrapping : T.ClampToEdgeWrapping; t.generateMipmaps = mip; t.minFilter = mip ? T.LinearMipmapLinearFilter : T.LinearFilter; t.magFilter = T.LinearFilter;
    t.anisotropy = Math.min(aniso, this.r.capabilities.getMaxAnisotropy()); t.flipY = false; t.premultiplyAlpha = false; t.needsUpdate = true; return t;
  }

  /** The caustic frames stacked as a volume, so the graphics chip blends between them in time as well as in space. */
  caustics() {
    const N = 256, c = document.createElement('canvas'); c.width = N * 8; c.height = N * 4; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(this.A.caustic, 0, 0); const d = x.getImageData(0, 0, N * 8, N * 4).data, o = new Uint8Array(N * N * 32);
    for (let f = 0, k = 0; f < 32; f++) for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) o[k++] = d[(((f >> 3) * N + j) * N * 8 + (f & 7) * N + i) * 4];
    const t = new T.Data3DTexture(o, N, N, 32); t.format = T.RedFormat; t.type = T.UnsignedByteType; t.wrapS = t.wrapT = t.wrapR = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.unpackAlignment = 1; t.needsUpdate = true; return t;
  }
  uniforms() {
    const v = x => ({ value: x }), c = () => v(new V3()); this.env = new T.WebGLCubeRenderTarget(64, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter });
    this.u = { uT: v(0), uLow: v(0), uFlood: v(-6), uFront: v(-9999), uTop: v(5), uFogD: v(.001), uExp: v(1), uStorm: v(0), uShOn: v(0), uSun: c(), uSunC: c(), uSky: c(), uGnd: c(), uHz: c(), uCam: c(), uLampP: c(), uLampC: c(), uFireP: c(), uFireC: c(), uShM: v(new M4()), tSh: v(null),
      tNoise: v(this.tex('noise')), tFoam: v(this.tex('foam', 2)), tH: v(this.tH), tLace: v(this.tex('lace', 2)), tOceanD: v(this.film('swell_d', 128, false)), tOceanS: v(this.film('swell_s', 256, true)), uSeaA: c(), uSeaB: c(), uSeaF: c(), uClear: v(0), uInk: v(new T.Vector4(0, 0, 1, 0)), uGlow: v(new T.Vector4(0, 0, 1, 0)), uGlowB: v(new T.Vector4(0, 0, 0, 1)), uGlowK: c(), tEnv: v(this.env.texture), tW: v(this.tW), uWm: v(new V3(this.wmap.x - this.wmap.s / 2, this.wmap.z - this.wmap.s / 2, this.wmap.n * this.wmap.s)), uObjI: v(new M4()), uShips: v([new M4(), new M4(), new M4()]), uShipS: v([new T.Vector4(), new T.Vector4(), new T.Vector4()]), uWind: v(new V3(0, 0, -1)), uSea: v(1), uUw: v(0), uSurf: v(0), uCave: v(0), uDen: v(0), uNight: v(0), uMoon: v(0), tCau: v(this.caustics()) };
  }
  mk(vs, fs, un = {}, opt = {}) {
    const uniforms = { ...this.u }; for (const k in un) uniforms[k] = { value: un[k] };
    return new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: vs, fragmentShader: fs, uniforms, ...opt, defines: { ...(this.q.hq ? { HQ: 1 } : {}), ...opt.defines } });
  }
  materials() {
    const an = this.q.hq ? 4 : 2, X = this.X = {}; for (const n of ['rock_a', 'rock_n', 'timber_a', 'timber_n', 'wood_a', 'wood_n', 'emblem', 'crust_a', 'crust_n', 's_rip', 's_trod', 's_shell', 'g_moss', 'g_turf']) X[n] = this.tex(n, an);
    const C = (r, g, b) => new V3(r, g, b), base = { uUm: 1, uCs: 1.3, uTint: C(1, 1, 1), uScale: .2, uCrust: 1, uMoss: 1, uAO: 0, uRough: .7, uMetal: 0, uGlow: 0, uRust: 0, uIn: 1 }, DS = { side: T.DoubleSide };
    const rock = o => () => this.mk(G.V_SOLID, G.F_ROCK, { ...base, tA: X.rock_a, tN: X.rock_n, tA2: X.crust_a, tN2: X.crust_n, ...o });
    const wood = o => () => this.mk(G.V_SOLID, G.F_WOOD, { ...base, tA: X.timber_a, tN: X.timber_n, tA2: X.crust_a, tN2: X.crust_n, ...o }, DS);
    const plain = (r, g, b, uMetal, uRough, o) => () => this.mk(G.V_SOLID, G.F_PLAIN, { ...base, uTint: C(r, g, b), uMetal, uRough, ...o }, DS);
    const leaf = o => () => this.mk(G.V_LEAF, G.F_LEAF, { ...base, uSway: .35, uUnder: 0, uRough: .5, ...o }, DS), cloth = o => () => this.mk(G.V_CLOTH, G.F_CLOTH, { ...base, uTint: C(.62, .57, .46), uWave: 0, uEmb: 0, tEmb: X.emblem, ...o }, DS), glow = { blending: T.AdditiveBlending, transparent: true, depthWrite: false };
    const ship = (paint, uChip = 0) => () => this.mk(G.V_SOLID, G.F_SHIP, { ...base, uUm: 1, uCs: 1, tA: X.wood_a, tN: X.wood_n, uAO: 1, uGhost: 0, uChip, uLiv: new T.Vector4(0, 0, 0, 0) }, { ...DS, defines: paint ? { PAINT: 1 } : {} }), flag = (r, g, b, uLen, uAsp, uEmb) => () => this.mk(G.V_FLAG, G.F_FLAG, { ...base, uTint: C(r, g, b), uLen, uAsp, uEmb, tEmb: X.emblem }, DS);
    this.def = {
      shipw: ship(false), shipp: ship(true), lacq: ship(true, .22), gilt: plain(1, .50, .11, .55, .34, { uAO: 1, uCs: 1, uGlow: .10 }), ensign: flag(.018, .017, .021, 4.4, 1.52, 1), pennant: flag(.30, .035, .025, 6.5, 1, 0), pane: plain(1, .56, .20, 0, .3, { uGlow: .85 }),
      rock: rock({}), stone: rock({ uScale: .45, uTint: C(1.25, 1.2, 1.1) }), old: rock({ uScale: .13, uTint: C(1.12, 1.17, 1.16), uMoss: .5 }), plaster: rock({ uScale: .3, uTint: C(2.6, 2.55, 2.4), uCrust: 0, uMoss: .12 }), wallstone: rock({ uScale: .6, uTint: C(1.2, 1.12, 1.0), uCrust: 0, uMoss: 0 }), wallplaster: rock({ uScale: .22, uTint: C(2.7, 2.6, 2.4), uCrust: 0, uMoss: 0 }), caverock: rock({ uCrust: .35, uScale: .26, uTint: C(1.2, 1.2, 1.2), uAO: 1 }), hearth: rock({ uScale: .8, uCrust: 0, uMoss: 0, uTint: C(.8, .78, .75) }), bone: rock({ uScale: .35, uTint: C(2.9, 2.65, 2.15), uCrust: .55 }),
      plank: wood({}), hull: wood({ uAO: 1 }), spar: wood({}), dry: wood({ uCrust: 0 }), bark: wood({ uCrust: 0 }),
      cavewall: () => this.mk(G.V_SOLID, G.F_DEN, { ...base, tA: X.rock_a, tN: X.rock_n, uScale: .24 }, DS), cavefloor: () => this.mk(G.V_SOLID, G.F_DEN, { ...base, tA: X.rock_a, tN: X.rock_n, uScale: .17, uTint: C(.86, .80, .74) }, DS), iron: plain(.16, .155, .15, .85, .5, { uRust: 1 }), iron2: plain(.17, .165, .165, .45, .52, { uRust: .3 }), gold: plain(1, .58, .15, .55, .30, { uGlow: .12 }), rope: plain(.30, .24, .16, 0, .95), leather: plain(.20, .11, .06, 0, .6), velvet: plain(.30, .01, .03, 0, .95), gem: plain(.65, .01, .03, 0, .06, { uGlow: .35 }), gem2: plain(0, .42, .22, 0, .06, { uGlow: .35 }), pearl: plain(.95, .90, .86, .25, .14, { uGlow: .05 }),
      shell: plain(.85, .70, .58, 0, .45), star: plain(.80, .22, .07, 0, .6), coat: plain(.3, .035, .03, 0, .85), rugcloth: plain(.62, .60, .56, 0, .95), skin: plain(.52, .30, .20, 0, .6), linen: plain(.62, .57, .46, 0, .95), hair: plain(.07, .04, .025, 0, .8), felt: plain(.028, .026, .03, 0, .95), ink: plain(.008, .008, .01, 0, .3), coral: plain(.85, .80, .78, 0, .6), fish: plain(.55, .62, .66, .7, .25),
      leaf: leaf({}), kelp: leaf({ uSway: .03, uUnder: 1, uRough: .3 }), palmleaf: leaf({ uSway: .55 }), sail: cloth({}), cloth: cloth({ uTint: C(.20, .17, .16) }), flag: cloth({ uTint: C(.025, .025, .03), uWave: 1, uEmb: 1, tEmb: X.emblem }),
      deck: wood({ uCrust: 0, uAO: 1 }), sailp: () => this.mk(G.V_SAIL, G.F_SAIL, { ...base, uTint: C(.80, .74, .62), uSet: 0, uFill: 1, uEmb: 1, uTorn: 0, tEmb: X.emblem }, DS), sailw: () => this.mk(G.V_SAIL, G.F_SAIL, { ...base, uTint: C(.80, .74, .62), uSet: 0, uFill: 1, uEmb: 0, uTorn: 0, tEmb: X.emblem }, DS), jib: () => this.mk(G.V_CLOTH, G.F_SAIL, { ...base, uCs: 1, uWave: 0, uTint: C(.80, .74, .62), uSet: 0, uEmb: 0, uTorn: 0, tEmb: X.emblem }, { ...DS, defines: { JIB: 1 } }), awning: cloth({ uTint: C(.55, .13, .08) }),
      ice: () => this.mk(G.V_SOLID, G.F_ICE, { ...base, tA: X.rock_a, tN: X.rock_n }, DS), ...Object.fromEntries(['', 1, 2, 3, 4].map(k => ['foliage' + (k && '_' + k), () => this.mk(G.V_LEAF, G.F_FOLI, { ...base, uSway: k === 1 || k === 2 ? .08 : .30, uUnder: 0, uRough: .5, tLeaf: this.leafT ||= this.tex('leaves', 4, true, false) }, { ...DS, defines: k ? { LAND: k } : {} })])), fruit: plain(.62, .56, .5, 0, .7),
      gull: () => this.mk(G.V_GULL, G.F_PLAIN, { ...base, uTint: C(.8, .82, .85) }, DS), flame: () => this.mk(G.V_SOLID, G.F_FLAME, base, { ...glow }), glass: () => this.mk(G.V_SOLID, G.F_GLASS, base, { transparent: true, depthWrite: false }), beam: () => this.mk(G.V_SOLID, G.F_BEAM, { ...base, uPow: 1 }, { ...glow, side: T.DoubleSide }) };
  }
  /** Things inside the wreck or cave get darker copies of their materials. */
  /** Materials that travel with a ship: weathering and self-shadow stay glued to it. */
  shipMat(n, S, indoor = 0) {
    const k = `${n}@${S.id}${indoor || ''}`; if (this.mats[k]) return this.mats[k]; const m = (this.def[n] || this.def.plank)(); m.name = k; m.defines = { ...m.defines, SHIP: 1 }; m.uniforms.uObjI = S.uI; m.uniforms.uShM = S.uShM; if (indoor && m.uniforms.uIn) m.uniforms.uIn.value = indoor; if (m.uniforms.uSet) { m.uniforms.uSet = S.uSet; m.uniforms.uFill = S.uFill; } return this.mats[k] = m;
  }
  mat(n, indoor = 0) {
    const k = n + (indoor || ''); if (!this.mats[k]) { const m = this.mats[k] = (this.def[n] || this.def.plank)(); m.name = k; if (indoor && m.uniforms.uIn) m.uniforms.uIn.value = indoor; } return this.mats[k];
  }

  unpack() {
    for (const f of ['rocks', 'props', 'cave', 'ship', 'brig', 'isle', 'sea', 'fish', 'home', 'trees', 'hold', 'weeds', 'arms', 'den', 'wild', 'more', 'town', 'cabin', 'steel', 'magic', 'fair', 'saur', 'rig', 'reefs']) for (const [n, d] of Object.entries(f === 'reefs' ? this.A.reefs.geo : this.A[f])) this.geom(n, d);
    for (const [n, c] of [['palm0', .55], ['palm1', .6]]) this.tiny(n, c); for (const f of ['rocks', 'props', 'cave', 'ship', 'brig', 'isle', 'sea', 'fish', 'home', 'trees', 'hold', 'weeds', 'arms', 'isles', 'height']) this.A[f] = null; this.reefD = { spots: this.A.reefs.spots, mod: this.A.reefs.mod }; this.A.reefs = null;
  }
  /** The other hulls come in quietly after the game has started, a piece at a time, so nobody waits for a ship they do not own. */
  hull(kind) {
    if (kind === 'brig') return Promise.resolve(true); return (this.hulls ||= {})[kind] ||= (async () => {
      const rest = () => new Promise(r => setTimeout(r, 30)), r = await fetch(`a/${kind}.json`); if (!r.ok) throw new Error(`${kind}: ${r.status}`); const A = await r.json(); for (const [n, d] of Object.entries(A)) { await rest(); this.geom(n, d); } await rest(); this.col.tree(kind + '_plank'); return this.hulls[kind].ok = true;
    })().catch(e => { console.warn('hull', e.message); this.hulls[kind] = null; return false; });
  }
  geom(n, d) {
      const q = new Uint16Array(unb64(d.p).buffer), p = new Uint16Array(d.n * 4), us = new Int16Array(unb64(d.u).buffer), uv = new Float32Array(d.n * 2); for (let i = 0; i < d.n; i++) { p[i * 4] = q[i * 3]; p[i * 4 + 1] = q[i * 3 + 1]; p[i * 4 + 2] = q[i * 3 + 2]; p[i * 4 + 3] = 65535; uv[i * 2] = us[i * 2] / 32767 * d.um; uv[i * 2 + 1] = us[i * 2 + 1] / 32767 * d.um; }
      const g = new T.BufferGeometry(), ib = unb64(d.i).buffer; g.setAttribute('position', new T.BufferAttribute(p, 4, true)); g.setAttribute('uv2', new T.BufferAttribute(uv, 2)); g.setAttribute('nrm', new T.BufferAttribute(new Int8Array(unb64(d.nr).buffer), 4, true)); g.setAttribute('col', new T.BufferAttribute(unb64(d.c), 4, true));
      g.setIndex(new T.BufferAttribute(d.big ? new Uint32Array(ib) : new Uint16Array(ib), 1)); d.g.forEach(([, s, c], i) => g.addGroup(s, c, i)); g.computeBoundingSphere(); g.computeBoundingBox();
      this.geo[n] = { g, names: d.g.map(x => x[0]), deq: new M4().makeScale(d.sc, d.sc, d.sc).setPosition(...d.lo), lo: d.lo, sc: d.sc, d };
  }
  /** A silhouette for the horizon: corners of the far model that fall in the same cell become one. */
  tiny(n, cell) {
    const e = this.geo[n + '_far'], P = e.g.attributes.position.array, I = e.g.index.array, q = cell / e.sc * 65535, m = new Map(), id = i => { const k = `${Math.round(P[i * 4] / q)},${Math.round(P[i * 4 + 1] / q)},${Math.round(P[i * 4 + 2] / q)}`; if (!m.has(k)) m.set(k, i); return m.get(k); }, out = [], g = new T.BufferGeometry(), seen = new Set(); for (const k in e.g.attributes) g.setAttribute(k, e.g.attributes[k]);
    e.g.groups.forEach((G, j) => { const s = out.length, bark = e.names[j] === 'bark'; for (let i = G.start; i < G.start + G.count; i += 3) { const a = bark ? [I[i], I[i + 1], I[i + 2]] : [id(I[i]), id(I[i + 1]), id(I[i + 2])], k = a.slice().sort().join(); if (a[0] === a[1] || a[1] === a[2] || a[0] === a[2] || seen.has(k)) continue; seen.add(k); out.push(...a); } g.addGroup(s, out.length - s, j); }); g.setIndex(new T.BufferAttribute(new Uint16Array(out), 1)); g.boundingSphere = e.g.boundingSphere; g.boundingBox = e.g.boundingBox; this.geo[n + '_tiny'] = { ...e, g };
  }
  matsFor(n, swap = {}, indoor = 0) { const a = this.geo[n].names.map(m => this.mat(swap[m] || m, indoor)); return a.length > 1 ? a : a[0]; }
  /** One placed model. `m` is its matrix in metres; quantisation is folded in. */
  mesh(n, m, { swap, indoor, mats, cast = true, solid = false, surf = 'wood', parent = this.scene } = {}) {
    const e = this.geo[n], o = new T.Mesh(e.g, mats || this.matsFor(n, swap, indoor)); o.name = n; o.matrixAutoUpdate = false; o.matrix.multiplyMatrices(m, e.deq); parent.add(o); if (cast) this.casters.push(o); if (solid) this.col.add(n, m, surf); if (parent === this.scene) this.culls.push([o, Math.max(70, e.g.boundingSphere.radius * e.sc * m.getMaxScaleOnAxis() * (THIN[n] || 150))]); return o;
  }
  scatter(n, list, { swap, cell = 60, cast = true, vis = 0, sink = 0, tilt = 0, far = 0, tiny = false } = {}) {
    const cells = new Map(), M = new M4(), leafy = this.geo[n].names.includes('foliage'); let land = 0;
    for (const p of list) { const k = `${Math.floor(p[0] / cell)},${Math.floor(p[2] / cell)}` + (leafy ? `,${((b => b < 5 ? b : 0)(landAt(this, p[0], p[2])))}` : ''); if (!cells.has(k)) cells.set(k, []); cells.get(k).push(p); }
    const make = (name, l) => { const e = this.geo[name], o = new T.InstancedMesh(e.g, this.matsFor(n, land ? { ...swap, foliage: 'foliage_' + land } : swap), l.length); o.name = name; l.forEach((p, i) => { o.setMatrixAt(i, M.multiplyMatrices(this.xf(p, sink, tilt), e.deq)); if (/^(tree|palm|bush|grass|nana|coco|sgrape|fr_)/.test(name)) { if (!this.inst.has(p)) this.inst.set(p, []); this.inst.get(p).push([o, i]); } }); o.computeBoundingSphere(); o.matrixAutoUpdate = false; still(o); this.scene.add(o); return o; };
    for (const [id, l] of cells) { land = +(id.split(',')[2] || 0); const o = make(n, l); if (cast) { if (this.geo[n + '_cast']) { const c = make(n + '_cast', l); c.removeFromParent(); this.casters.push(c); } else this.casters.push(o); } if (far) this.lods.push([o, make(n + '_far', l), far * this.q.far, tiny ? make(n + '_tiny', l) : null]); const top = Math.max(...l.map(p => p[4])), e = this.geo[n], R = Math.max(70, e.g.boundingSphere.radius * e.sc * top * 150) + o.boundingSphere.radius; this.culls.push([o, R]); if (far) { this.culls.push([this.lods.at(-1)[1], R]); if (tiny) this.culls.push([this.lods.at(-1)[3], 1050 * this.q.far + o.boundingSphere.radius]); } if (vis) this.vis.push([o, vis * this.q.far]); }
  }
  /** Takes a placed model out of the world again. */
  drop(o) { o.removeFromParent(); const a = this.casters.indexOf(o); if (a >= 0) this.casters.splice(a, 1); const b = this.culls.findIndex(c => c[0] === o); if (b >= 0) this.culls.splice(b, 1); if (o.isInstancedMesh) o.dispose(); }
  xf(e, sink, tilt) { return place(e[0], e[1] - sink * e[4], e[2], e[3], e[4], Math.sin(e[3] * 7) * tilt); }

  // ---- sky, light ----
  skyAndEnv() {
    const un = { uZen: new V3(), uHs: new V3(), uSc: new V3(), uShade: new V3(), uCover: .5, uCube: 0 }, g = new T.IcosahedronGeometry(1, 2), o = { side: T.BackSide, depthWrite: false, depthFunc: T.LessEqualDepth };
    this.skyM = this.mk(G.V_SKY, G.F_SKY, un, o); const s = this.sky = new T.Mesh(g, this.skyM); s.frustumCulled = false; s.renderOrder = 50; this.scene.add(s);
    this.cubeM = this.mk(G.V_SKY, G.F_SKY, un, o); for (const k in un) if (k !== 'uCube') this.cubeM.uniforms[k] = this.skyM.uniforms[k]; this.cubeM.uniforms.uCube = { value: 1 }; delete this.cubeM.uniforms.tEnv; delete this.cubeM.uniforms.tSh;
    this.cubeS = new T.Scene(); const c = new T.Mesh(g, this.cubeM); c.frustumCulled = false; this.cubeS.add(c); this.cubeC = new T.CubeCamera(.1, 200, this.env);
  }
  halos() {
    const quad = () => { const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; }, o = { transparent: true, depthWrite: false, blending: T.AdditiveBlending }, add = (g, v, f, n) => { const m = new T.Mesh(g, this.mk(v, f, {}, o)); m.frustumCulled = false; m.renderOrder = n; m.visible = false; this.scene.add(m); return m; };
    const a = quad(), N = 80; this.hp = new T.InstancedBufferAttribute(new Float32Array(N * 4), 4).setUsage(T.DynamicDrawUsage); this.hc = new T.InstancedBufferAttribute(new Float32Array(N * 3), 3).setUsage(T.DynamicDrawUsage); a.setAttribute('pr', this.hp); a.setAttribute('lc', this.hc); a.instanceCount = 0; this.halo = add(a, G.V_HALO, G.F_HALO, 74);
    const b = quad(), M = 90, sd = new Float32Array(M * 4), r = rng(31); for (let i = 0; i < M * 4; i++) sd[i] = r(); b.setAttribute('sd', new T.InstancedBufferAttribute(sd, 4)); b.instanceCount = M; this.fly = add(b, G.V_FLY, G.F_FLY, 73);
  }
  /** The lamp on Lantern Rock: two slow arms of light that find you a long way out. */
  lighthouse(x, y, z) {
    const g = new T.CylinderGeometry(9, .5, 150, 14, 1, true).rotateX(Math.PI / 2).translate(0, 0, 75);
    const m = this.mk(G.V_LBEAM, G.F_LBEAM, {}, { transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending }); this.lbeam = new T.Group(); this.lbeam.position.set(x, y, z); for (const r of [0, Math.PI]) { const o = new T.Mesh(g, m); o.rotation.y = r; o.frustumCulled = false; o.renderOrder = 72; this.lbeam.add(o); } this.lbeam.visible = false; this.scene.add(this.lbeam); this.light(x, y, z, [1, .74, .40], 5); this.lights.at(-1).big = 7;
  }
  /** The nearest flames above water get a halo. Nothing to do by day. */
  halosTick(p) {
    const on = (this.night || 0) > .02 && !this.uw; this.halo.visible = on; this.fly.visible = on && this.ground(p.x, p.z) > 1.2 && this.low > -.8; if (this.lbeam) { this.lbeam.visible = (this.night || 0) > .02 && !this.uw; this.lbeam.rotation.y = this.time * .32; this.lbeam.updateMatrix(); this.lbeam.matrixWorldNeedsUpdate = true; } if (!on) return; let n = 0; const P = this.hp.array, C = this.hc.array; for (const l of this.lights) { if (l.p.y < .3 || n >= 80 || l.dark) continue; if (Math.abs(l.p.x - p.x) > 1100 || Math.abs(l.p.z - p.z) > 1100) continue; const m = Math.max(l.c.x, l.c.y, l.c.z) || 1, i = n * 3; P.set([l.p.x, l.p.y, l.p.z, l.big || 1], n * 4); C[i] = l.c.x / m; C[i + 1] = l.c.y / m * .92; C[i + 2] = l.c.z / m * .8; n++; }
    this.halo.geometry.instanceCount = n; this.hp.needsUpdate = this.hc.needsUpdate = true;
  }
  /** The open sea's sky. `h` is seconds into a day of DAY: sun up, a long gold evening, then the moon. Returns how much night it is. */
  hour(h, st) {
    const u = this.u, s = this.skyM.uniforms, up = h < SUNSET ? smooth(-60, 210, h) * (1 - smooth(SUNSET - 260, SUNSET + 10, h)) : 0, f = clamp(h / SUNSET, 0, 1), n = smooth(SUNSET + 6, SUNSET + 75, h) * (1 - smooth(DAY - 75, DAY - 12, h)), dusk = h < SUNSET + 90 ? smooth(SUNSET - 190, SUNSET - 40, h) : 1 - smooth(0, 1, 1), dawn = Math.max(smooth(DAY - 60, DAY, h), 1 - smooth(0, 120, h)), low = Math.max(h < 200 ? dawn : 0, h > DAY - 80 ? dawn : 0, dusk * (1 - smooth(SUNSET + 45, SUNSET + 90, h)));
    this.day = -1; this.setDay(lerp(.10 + .5 * f, 1, st)); const moon = h > SUNSET + 30 && h < DAY - 34, k = (h - SUNSET) / (DAY - SUNSET); let el, az, sun; if (moon) { el = (17 + 25 * Math.sin(k * Math.PI)) * D; az = lerp(52, -48, k) * D; sun = smooth(SUNSET + 32, SUNSET + 80, h) * (1 - smooth(DAY - 78, DAY - 36, h)); } else { const e = h >= DAY - 34 ? h - DAY : h; el = Math.max(1.2, h > SUNSET ? 1.2 : 2 + 23 * up) * D; az = lerp(62, -58, clamp(e / SUNSET, 0, 1)) * D; sun = h >= DAY - 34 ? smooth(DAY - 34, DAY, h) * .55 : (.55 + .45 * smooth(0, 60, h)) * (1 - smooth(SUNSET - 30, SUNSET + 28, h)); }
    u.uSun.value.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)); const S = u.uSunC.value, mix = (v, a, k) => { v.x = lerp(v.x, a[0], k); v.y = lerp(v.y, a[1], k); v.z = lerp(v.z, a[2], k); }, dim = 1 - st * .6;
    mix(S, [2.35, .92, .30], low * (1 - n) * .85 * dim); mix(s.uSc.value, [1.55, .56, .17], low * (1 - n) * .9 * dim); if (moon) { S.set(.20, .27, .40).multiplyScalar(1 - st * .55); s.uSc.value.set(.085, .115, .17); } S.multiplyScalar(sun); s.uSc.value.multiplyScalar(moon ? 1 : Math.max(sun, .02));
    const lit = low * dim; mix(s.uHs.value, [1.02, .47, .20], lit * .82); mix(s.uZen.value, [.085, .13, .34], lit * .8); mix(s.uShade.value, [.30, .22, .30], lit * .75); mix(s.uHs.value, [.004, .125, .47], n); mix(s.uZen.value, [.0022, .0085, .036], n); mix(s.uShade.value, [.011, .017, .030], n); s.uCover.value = lerp(s.uCover.value, .40 + st * .3, n);
    mix(u.uHz.value, [.62, .36, .25], lit * .7); mix(u.uSky.value, [.20, .19, .32], lit * .6); u.uGnd.value.multiplyScalar(lerp(1, .55, lit)); mix(u.uHz.value, [.004, .085, .31], n); mix(u.uSky.value, [.026, .044, .080], n); mix(u.uGnd.value, [.007, .010, .015], n); u.uExp.value = lerp(1, 1.55, n); u.uNight.value = n; u.uMoon.value = moon ? 1 : 0; { const c = s.uHs.value; this.r.setClearColor((this.cc ||= new T.Color()).setRGB(Math.min(c.x, 1), Math.min(c.y, 1), Math.min(c.z, 1)), 1); } this.night = n; this.seaTint(low * dim * (1 - n), n, st); return n;
  }
  /** The colour of the sea through the day: turquoise, then wine and gold when the sun is low, cobalt under the moon, slate in a storm. Deep colour, colour of light through a wave, foam. */
  seaTint(low, night, st) {
    const u = this.u, S = (n, day, gold, dark, grey) => { const v = u[n].value.set(...day), m = (a, k) => { v.x = lerp(v.x, a[0], k); v.y = lerp(v.y, a[1], k); v.z = lerp(v.z, a[2], k); }; m(grey, st * .97); m(gold, low * .8); m(dark, night); };
    S('uSeaA', [.0, .40, .355], [.030, .085, .125], [.0006, .013, .060], [.014, .062, .070]); S('uSeaB', [.0, 1.75, 1.32], [.42, .30, .20], [.001, .042, .165], [.050, .175, .165]); S('uSeaF', [1.9, 2.15, 2.15], [1.15, .72, .52], [.014, .070, .22], [.52, .60, .61]);
  }
  setDay(t) {
    if (Math.abs(t - this.day) < 1e-4) return; this.day = t; const u = this.u; if (this.night) { this.night = 0; u.uNight.value = u.uMoon.value = 0; u.uExp.value = 1; } const s = this.skyM.uniforms, el = key([24, 26, 20, 9], t) * D, az = key([-30, -12, 12, 24], t) * D, storm = smooth(.72, 1, t);
    u.uSun.value.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)); const sc = key([[1, .78, .55], [1, .84, .64], [1, .76, .50], [1, .62, .37]], t), e = key([2.9, 3.4, 3, 2.3], t); u.uSunC.value.set(...sc).multiplyScalar(e * .82 * (1 - storm * .35));
    const hz = key([[.95, 1.15, 1.22], [1.15, 2.15, 2.85], [1.0, 1.45, 1.70], [.30, .31, .31]], t), ze = key([[.045, .24, .48], [.055, .36, .70], [.05, .26, .54], [.022, .055, .085]], t), zs = key([[.045, .20, .42], [.035, .20, .46], [.045, .17, .38], [.022, .055, .085]], t);
    s.uZen.value.set(...ze); s.uHs.value.set(...hz); s.uSc.value.set(...sc).multiplyScalar(1.35); const sh = key([[.25, .32, .40], [.34, .43, .52], [.25, .29, .36], [.075, .10, .125]], t); s.uShade.value.set(...sh).multiplyScalar(key([1.5, 2.3, 1.8, 1], t)); s.uCover.value = key([.50, .46, .54, .74], t); u.uStorm.value = storm * .8;
    u.uHz.value.set(...hz).lerp(new V3(.40, .50, .58), .45).multiplyScalar(.8); u.uSky.value.set(...zs).multiplyScalar(.85).addScaledVector((this.sh0 ||= new V3()).set(...sh), .58); u.uGnd.value.set(.16, .145, .12).multiplyScalar(e * .32 * (1 - storm * .5)); u.uFogD.value = key([.0008, .0009, .0009, .0011], t); this.seaTint(0, 0, storm);
  }

  shadows() {
    const n = this.q.shadow, d = new T.DepthTexture(n, n, T.UnsignedIntType); d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter;
    this.shRT = new T.WebGLRenderTarget(n, n, { depthTexture: d, generateMipmaps: false, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); this.shC = new T.OrthographicCamera(-72, 72, 72, -72, 1, 460); this.shS = new T.Scene(); this.shS.matrixWorldAutoUpdate = false;
    this.shM = new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: G.V_DEPTH, fragmentShader: G.F_DEPTH, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1.5, polygonOffsetUnits: 2 }); this.shS.overrideMaterial = this.shM; this.u.tSh.value = d; this.shSun = new V3();
  }
  /** Shadows are redrawn only when the player has moved or the sun has: the world itself never moves. */
  castShadows(cam, now) {
    const p = cam.position, sun = this.u.uSun.value; if (this.u.uShOn.value && p.distanceTo(this.shadowAt) < 14 && (sun.distanceTo(this.shSun) < .006 || now - this.shadowT < 2) && !this.ships.some(b => b.p.distanceTo(p) < 80 && (Math.abs(b.yaw - b.shYaw) > .02 || b.p.distanceTo(b.shP) > 25 || now - this.shadowT > 4))) return; for (const b of this.ships) { b.shYaw = b.yaw; b.shP = b.p.clone(); }
    this.shadowAt.copy(p); this.shSun.copy(sun); this.shadowT = now; const c = this.shC; c.position.copy(p).addScaledVector(sun, 230); c.up.set(0, 1, 0); c.lookAt(p); c.updateMatrixWorld(); c.matrixWorldInverse.copy(c.matrixWorld).invert();
    // lock to whole texels so edges do not crawl
    const k = 144 / this.q.shadow, w = new V3(0, 0, 0).applyMatrix4(c.matrixWorldInverse), dx = w.x - Math.round(w.x / k) * k, dy = w.y - Math.round(w.y / k) * k;
    c.position.add(new V3(dx, dy, 0).applyQuaternion(c.quaternion)); c.updateMatrixWorld(); c.matrixWorldInverse.copy(c.matrixWorld).invert(); c.updateProjectionMatrix(); this.u.uShM.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse);
    const r = this.r; const near = this.casters.filter(o => { const b = o.isInstancedMesh ? o.boundingSphere : o.geometry?.boundingSphere, q = this.shV ||= new V3(); if (!b) return true; q.copy(b.center); let R = b.radius; if (!o.isInstancedMesh) { q.applyMatrix4(o.matrixWorld); R *= o.matrixWorld.getMaxScaleOnAxis(); } return Math.hypot(q.x - p.x, q.z - p.z) < 104 + R; }), seen = near.map(o => o.visible); for (const o of near) o.visible = !o.gone; this.shS.children = near; this.u.uShOn.value = 1; for (const b of this.ships) b.shAt.copy(b.M); const a = r.autoClear; r.autoClear = true; r.setRenderTarget(this.shRT); r.render(this.shS, c); r.setRenderTarget(null); r.autoClear = a; this.shS.children = []; near.forEach((o, i) => { o.visible = seen[i]; });
  }

  // ---- ground and sea ----
  soil() { const X = this.X; return { tS1: X.s_rip, tS2: X.s_trod, tS3: X.s_shell, tG1: X.g_moss, tG2: X.g_turf, tRA: X.rock_a, tRN: X.rock_n }; }
  terrain() {
    const m = this.mk(G.V_TERR, G.F_TERR, { ...this.soil(), tMask: this.tex('mask', 1, true, false), uHome: new T.Vector2(this.L.camp.x, this.L.camp.z) }, { defines: { HOME: 1 } }), h = this.hf, C = 64, n = C + 1, S = 641; this.chunks = [];
    const idx = [1, 2, 4, 8].map(s => {   // four levels of detail share the same vertices; a skirt hides the joins
      const a = [], at = (x, z) => z * n + x; for (let z = 0; z < C; z += s) for (let x = 0; x < C; x += s) { const i = at(x, z), j = at(x + s, z), k = at(x, z + s), l = at(x + s, z + s); a.push(i, k, j, j, k, l); }
      const ring = []; for (let x = 0; x <= C; x++) ring.push(at(x, 0)); for (let z = 1; z <= C; z++) ring.push(at(C, z)); for (let x = C - 1; x >= 0; x--) ring.push(at(x, C)); for (let z = C - 1; z >= 0; z--) ring.push(at(0, z));
      for (let i = 0; i < 4 * C; i += s) { const p = ring[i], q = ring[i + s], P = n * n + i, Q = n * n + i + s; a.push(p, q, P, q, Q, P); } return new T.BufferAttribute(new Uint16Array(a), 1);
    });
    for (let cz = 0; cz < 10; cz++) for (let cx = 0; cx < 10; cx++) {
      const N = n * n + 4 * C + 1, p = new Float32Array(N * 3), nn = new Int8Array(N * 4); let k = 0;
      const put = (x, z, drop) => { const X = cx * C + x, Z = cz * C + z, i = Z * S + X, a = h[i - (X > 0 ? 1 : 0)], b = h[i + (X < 640 ? 1 : 0)], c = h[i - (Z > 0 ? S : 0)], d = h[i + (Z < 640 ? S : 0)], gx = (b - a) / 2, gz = (d - c) / 2, l = 127 / Math.hypot(gx, 1, gz); p.set([X - 320, h[i] - drop, Z - 340], k * 3); nn.set([-gx * l, l, -gz * l, 0], k * 4); k++; };
      for (let z = 0; z <= C; z++) for (let x = 0; x <= C; x++) put(x, z, 0);
      for (let x = 0; x <= C; x++) put(x, 0, 2.5); for (let z = 1; z <= C; z++) put(C, z, 2.5); for (let x = C - 1; x >= 0; x--) put(x, C, 2.5); for (let z = C - 1; z >= 0; z--) put(0, z, 2.5);
      const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('nrm', new T.BufferAttribute(nn, 4, true)); g.setIndex(idx[0]); g.computeBoundingSphere(); const o = new T.Mesh(g, m); o.matrixAutoUpdate = false; still(o); o.name = 'terrain'; o.renderOrder = 5; this.scene.add(o); this.casters.push(o); this.chunks.push({ o, g, x: (cx + .5) * C - 320, z: (cz + .5) * C - 340, l: 0 });
    }
    this.idx = idx;
  }
  islands() {
    this.isleM = {}; this.isleC = []; const X = this.X; for (const t of this.tiles) {
      const ld = landOf(t.name), key = t.tint.join() + ld; const m = this.isleM[key] ||= this.mk(G.V_TERR, G.F_TERR, { ...this.soil(), tMask: null, uIsle: new V3(...t.tint) }, { defines: ld && ld < 5 ? { ISLE: 1, LAND: ld } : { ISLE: 1 } }); const C = 48, n = t.n, h = t.h, N1 = Math.ceil((n - 1) / C);
      for (let cz = 0; cz < N1; cz++) for (let cx = 0; cx < N1; cx++) {
        const w = Math.min(C, n - 1 - cx * C), d = Math.min(C, n - 1 - cz * C), p = [], q = [], ix = []; let top = -99; for (let z = 0; z <= d; z++) for (let x = 0; x <= w; x++) { const X = cx * C + x, Z = cz * C + z, i = Z * n + X, a = h[i - (X > 0)], b = h[i + (X < n - 1)], c = h[i - (Z > 0 ? n : 0)], e = h[i + (Z < n - 1 ? n : 0)], gx = (b - a) / 2 / t.s, gz = (e - c) / 2 / t.s, l = 127 / Math.hypot(gx, 1, gz); p.push(t.x + X * t.s, h[i], t.z + Z * t.s); q.push(-gx * l, l, -gz * l, 0); top = Math.max(top, h[i]); }
        for (let z = 0; z < d; z++) for (let x = 0; x < w; x++) { const i = z * (w + 1) + x, a = i, b = i + w + 1, c = i + 1, e = b + 1; ix.push(a, b, c, c, b, e); } if (!ix.length) continue;
        const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('nrm', new T.BufferAttribute(new Int8Array(q), 4, true)); g.setIndex(ix); g.computeBoundingSphere(); const cx4 = []; for (let z = 0; z < d; z += 4) for (let x = 0; x < w; x += 4) { const x1 = Math.min(x + 4, w), z1 = Math.min(z + 4, d), W = w + 1, a = z * W + x, b = z1 * W + x, c = z * W + x1, e = z1 * W + x1; if (Math.max(p[a * 3 + 1], p[b * 3 + 1], p[c * 3 + 1], p[e * 3 + 1]) > -12) cx4.push(a, b, c, c, b, e); } const o = new T.Mesh(g, m); this.isleC.push({ o, g, c: g.boundingSphere.center, r: g.boundingSphere.radius, top, l: 0, i: [g.index, new T.BufferAttribute(new Uint16Array(cx4), 1)] }); o.matrixAutoUpdate = false; still(o); o.name = 'isle'; o.renderOrder = 5; this.scene.add(o); this.casters.push(o);
      }
    }
    const L = this.A.isles?.L || this.isleL; this.grove(L); this.giants(L); for (const k of ['palm', 'nana', 'sgrape', 'shell', 'weed', 'bush']) L[k] = L[k].filter(e => { const b = landAt(this, e[0], e[2]); return !(b === 1 || b === 2 || (b === 4 && k !== 'shell') || (b === 3 && k === 'sgrape')); }); for (const k in L) L[k] = L[k].filter(e => !taken(e[0], e[2], k === 'boulder' || k === 'stack' ? 4 : 1)); const half = (l, i) => l.filter((_, k) => k % 2 === i); for (let i = 0; i < 5; i++) { const l = L.boulder.filter((_, k) => k % 5 === i); this.scatter('boulder' + i, l, { cell: 60, sink: .2, tilt: .5, far: 60 }); for (const e of l) if (e[4] > .45) this.col.add('boulder' + i, this.xf(e, .2, .5), 'rock'); }
    for (let i = 0; i < 3; i++) { const l = L.stack.filter((_, k) => k % 3 === i); this.scatter('stack' + i, l, { cell: 40, sink: 1, far: 110 }); for (const e of l) this.col.add('stack' + i, this.xf(e, 1, 0), 'rock'); }
    for (let i = 0; i < 2; i++) this.scatter('palm' + i, half(L.palm, i), { swap: { leaf: 'palmleaf' }, cell: 64, far: 46, tiny: true }); for (const e of L.palm) this.col.pole(e[0], e[1], e[2], .3, 4);
    for (let i = 0; i < 2; i++) this.scatter('tree' + i, half(L.tree, i), { cell: 72, far: 34, tiny: true }); for (const e of L.tree) this.col.pole(e[0], e[1], e[2], .28 * e[4], 4);
    this.scatter('tree0_fruit', half(L.tree, 0).filter((_, k) => k % 3 === 0), { cell: 40, cast: false, vis: 75 }); for (let i = 0; i < 2; i++) this.scatter('coco' + i, half(L.palm, i).filter((_, k) => k % 3 < 2), { cell: 40, cast: false, vis: 70 }); this.scatter('nana', L.nana, { cell: 60, far: 30 }); this.scatter('nana_fruit', L.nana.filter((_, k) => k % 4 < 3), { cell: 40, cast: false, vis: 60 }); for (const e of L.nana) this.col.pole(e[0], e[1], e[2], .2, 3); this.scatter('sgrape', L.sgrape, { cell: 60, far: 26, vis: 420 });
    this.scatter('bush', L.bush, { cell: 60, vis: 380 }); this.scatter('weed', L.weed, { cell: 50, cast: false, vis: 60 }); this.scatter('shell', L.shell, { cell: 50, cast: false, vis: 30 }); for (let i = 0; i < 3; i++) this.scatter('coral' + i, L.coral.filter((_, k) => k % 3 === i), { vis: 80, cast: false });
  }
  /** Trees the size of cathedrals. The two on Two Trees are the only ones there. */
  giants(L) {
    const r = rng(505), big = [], put = (x, z, s) => big.push([x, this.ground(x, z) - .25 * s, z, r() * 6.28, s]); const c = this.sites['Two Trees']; put(c.x - 17, c.z - 4, 5.6); put(c.x + 14, c.z + 9, 4.9);
    for (const [n, k] of [['Sleeping Giant', 26], ['Quiet Cay', 5], ['Green Hell', 9], ['Thunderfoot', 11]]) { const s = this.sites[n]; for (let i = 0, got = 0; i < 900 && got < k; i++) { const a = r() * 6.28, q = s.r * .8 * Math.sqrt(r()), x = s.x + Math.cos(a) * q, z = s.z + Math.sin(a) * q, y = this.ground(x, z); if (y < 4 || Math.hypot(this.ground(x + 3, z) - y, this.ground(x, z + 3) - y) > 2 || taken(x, z, 6) || big.some(b => Math.hypot(b[0] - x, b[2] - z) < 24) || s.dig.some(d => Math.hypot(d[0] - x, d[1] - z) < 7)) continue; put(x, z, 2.7 + r() * 1.9); got++; } }
    const near = (e, k) => big.some(b => Math.hypot(b[0] - e[0], b[2] - e[2]) < b[4] * k); for (const k in L) L[k] = L[k].filter(e => !near(e, k === 'tree' || k === 'palm' ? 2.6 : 1.1) && !(k === 'tree' && Math.hypot(e[0] - c.x, e[2] - c.z) < c.r)); this.big = big;
    for (let i = 0; i < 2; i++) this.scatter('tree' + i, big.filter((_, k) => k % 2 === i), { cell: 90, far: 150 }); for (const e of big) this.col.pole(e[0], e[1], e[2], .30 * e[4], 5 * e[4]);
  }
  /** More palms along the sand, and what grows under them: sea grape on the dunes, bananas where it is damp. The same on every machine. */
  grove(L) {
    L.nana = []; L.sgrape = []; const r = rng(913), slope = (x, z, y) => Math.hypot(this.ground(x + 1.2, z) - y, this.ground(x, z + 1.2) - y) / 1.2, G = new Map(), key = (x, z) => `${x >> 3},${z >> 3}`, mark = (x, z) => G.set(key(x, z), 1), free = (x, z) => { for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) if (G.has(key(x + a * 8, z + b * 8))) return false; return true; }; for (const k of ['boulder', 'stack']) for (const e of L[k]) mark(e[0], e[2]);
    for (const [n, s] of Object.entries(this.sites)) {
      const small = s.r < 110, many = { reef: 0, islet: .5, fort: .6, volcano: .8 }[s.kind] ?? 1, want = { palm: s.r * .34 * many, nana: s.r * .10 * many, sgrape: s.r * .30 * many }; if (n === 'Two Trees') want.palm = 0; for (const [k, lo, hi, sl] of [['palm', 1.7, small ? 6 : 5, .42], ['sgrape', 2.0, 5.5, .5], ['nana', 3.6, 16, .5]]) for (let i = 0, got = 0; i < want[k] * 14 && got < want[k]; i++) {
        const a = r() * 6.2832, q = s.r * (.25 + .85 * Math.sqrt(r())), x = s.x + Math.cos(a) * q, z = s.z + Math.sin(a) * q, y = this.ground(x, z); if (y < lo || y > hi || slope(x, z, y) > sl) continue; if (s.kind === 'port' && Math.hypot(x - s.x, z - s.z - 62) < 26 && Math.abs(x - s.x) < 17) continue; if (s.kind === 'fort' && Math.hypot(x - s.x, z - s.z) < 34) continue; if (k !== 'sgrape' && !free(x, z)) continue; if ((s.dig || []).some(d => Math.hypot(d[0] - x, d[1] - z) < 5)) continue;
        const e = [x, y, z, r() * 6.28, k === 'palm' ? .72 + r() * .5 : k === 'nana' ? .8 + r() * .5 : .8 + r() * .9]; if (k === 'nana') { L.nana.push(e); got++; mark(x, z); for (let j = 0; j < 2; j++) { const X = x + (r() - .5) * 5, Z = z + (r() - .5) * 5, Y = this.ground(X, Z); if (Y > lo - .5 && Math.hypot(X - x, Z - z) > 1.3) L.nana.push([X, Y, Z, r() * 6.28, .6 + r() * .5]); } } else { L[k].push(e); got++; if (k === 'palm') mark(x, z); }
      }
    }
  }
  /** Rock you can swim through, set around the islands. Near and far model each, solid, and only there when a diver could see them. */
  reefs() {
    const X = this.X, D = { side: T.DoubleSide }, tReef = this.tex('reef', 4), one = new V3(1, 1, 1), reef = (uPat, o = {}) => () => this.mk(G.V_SOLID, G.F_REEF, { uUm: 1, uCs: 1, tReef, uPat }, { ...D, ...o }); Object.assign(this.def, { reefrock: () => this.mk(G.V_SOLID, G.F_RROCK, { uUm: 1, uCs: 1, tA: X.rock_a, tN: X.rock_n, tReef }), reef: reef(0), brain: reef(1), sponge: reef(2), fanrib: reef(2), tent: reef(2), fan: reef(0, { defines: { FAN: 1 } }), glow: () => this.mk(G.V_SOLID, G.F_GLOW, { uUm: 1, uCs: 1 }, D) });
    this.mods = this.modL.map(([n, x, y, z, a, s]) => { const m = place(x, y, z, a, s), o = { cast: false, surf: 'rock' }, A = this.mesh(n, m, { ...o, solid: true }), B = this.mesh(n + '_far', m, o), e = this.geo[n], c = e.g.boundingSphere.center.clone().applyMatrix4(e.deq).applyMatrix4(m), r = e.g.boundingSphere.radius * e.sc * s; for (const q of [A, B]) { q.visible = false; q.frustumCulled = true; this.culls.pop(); } return { n, m, a: A, b: B, c, r, x, y, z, s, vents: this.reefD.mod[n].vents.map(v => new V3(...v).applyMatrix4(m)), chests: this.reefD.mod[n].chests.map(v => new V3(...v).applyMatrix4(m)), path: this.reefD.mod[n].path.map(v => new V3(...v).applyMatrix4(m)), spots: this.reefD.spots[n] }; }); this.vents = this.mods.flatMap(m => m.vents);
    // light from the glowing plants inside
    for (const m of this.mods) m.spots.filter(q => q[0] === 'in').forEach((q, i) => { if (i % 4) return; const p = new V3(q[1] + q[4] * .7, q[2] + q[5] * .7, q[3] + q[6] * .7).applyMatrix4(m.m); this.light(p.x, p.y, p.z, q[5] > 0 ? [.10, .75, .95] : [.62, .22, 1], 6.5); });
    // the floor of the open sea: one patch that follows a diver
    const N = 45, g = this.flG = new T.BufferGeometry(), ix = []; g.setAttribute('position', new T.BufferAttribute(new Float32Array(N * N * 3), 3)); g.setAttribute('nrm', new T.BufferAttribute(new Int8Array(N * N * 4), 4, true)); for (let z = 0; z < N - 1; z++) for (let x = 0; x < N - 1; x++) { const a = z * N + x; ix.push(a, a + N, a + 1, a + 1, a + N, a + N + 1); } g.setIndex(ix); this.flN = N; this.fl = new T.Mesh(g, Object.values(this.isleM)[0]); this.fl.frustumCulled = false; this.fl.matrixAutoUpdate = false; this.fl.visible = false; this.fl.renderOrder = 5; this.scene.add(this.fl); this.flAt = new V3(1e9, 0, 0);
  }
  floorAt(p) {
    const N = this.flN, S = 5, m = this.wmap, X0 = m.x + (Math.round((p.x - m.x) / S) - (N >> 1)) * S, Z0 = m.z + (Math.round((p.z - m.z) / S) - (N >> 1)) * S, P = this.flG.attributes.position, Q = this.flG.attributes.nrm; this.flAt.copy(p); let any = false; const T4 = this.tiles.filter(t => t.x < X0 + N * S && t.x1 > X0 && t.z < Z0 + N * S && t.z1 > Z0), bay = (x, z) => x > -315 && x < 315 && z > -335 && z < 295;
    for (let j = 0, k = 0; j < N; j++) for (let i = 0; i < N; i++, k++) { const x = X0 + i * S, z = Z0 + j * S, inn = bay(x, z) || T4.some(t => x > t.x + 5 && x < t.x1 - 5 && z > t.z + 5 && z < t.z1 - 5), y = inn ? -140 : this.open(x, z) - .05; if (!inn) any = true; const gx = (this.open(x + 5, z) - this.open(x - 5, z)) / 10, gz = (this.open(x, z + 5) - this.open(x, z - 5)) / 10, l = 127 / Math.hypot(gx, 1, gz); P.array[k * 3] = x; P.array[k * 3 + 1] = y; P.array[k * 3 + 2] = z; Q.array[k * 4] = -gx * l; Q.array[k * 4 + 1] = l; Q.array[k * 4 + 2] = -gz * l; }
    P.needsUpdate = Q.needsUpdate = true; this.flAny = any;
  }
  /** How closed in the diver is, felt out with a few rays. */
  caveAt(p) { let k = 0; const o = this.o1 ||= new V3(), d = this.d1 ||= new V3(); for (const [x, y, z] of [[0, 1, 0], [.5, .8, 0], [-.5, .8, 0], [0, .8, .5], [0, .8, -.5], [.8, .5, .3], [-.8, .5, -.3]]) { d.set(x, y, z).normalize(); if (this.col.cast(o.copy(p), d, 40)) k++; } return clamp((k - 2) / 5, 0, 1); }
  grid(n, ext) {
    const c = [], p = [], a = []; for (let i = 0; i <= n; i++) { const u = 2 * i / n - 1, v = Math.abs(u); c.push(Math.sign(u) * (55 * v + 260 * v ** 3 + (ext - 315) * v ** 9)); }
    for (const z of c) for (const x of c) p.push(x, 0, z); for (let z = 0; z < n; z++) for (let x = 0; x < n; x++) { const i = z * (n + 1) + x; a.push(i, i + n + 1, i + 1, i + 1, i + n + 1, i + n + 2); }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setIndex(a); return g;
  }
  water() {
    const g = this.grid(this.q.sea, 2800), o = { transparent: true, side: T.DoubleSide }, add = (g, m, r) => { const x = new T.Mesh(g, m); x.frustumCulled = false; x.renderOrder = r; this.scene.add(x); return x; };
    this.sea = add(g, this.mk(G.V_SEA, G.F_SEA, { uIsF: 0 }, o), 60); this.floodM = add(g, this.mk(G.V_SEA, G.F_SEA, { uIsF: 1 }, o), 61);
    const nx = this.q.hq ? 300 : 200, ns = this.q.hq ? 48 : 34, v = [], a = []; for (let i = 0; i <= nx; i++) { const u = 2 * i / nx - 1, x = 200 * u + 460 * Math.sign(u) * Math.abs(u) ** 5; for (let s = 0; s <= ns; s++) v.push(x, s / ns); } for (let i = 0; i < nx; i++) for (let s = 0; s < ns; s++) { const k = i * (ns + 1) + s; a.push(k, k + ns + 1, k + 1, k + 1, k + ns + 1, k + ns + 2); }
    const w = new T.BufferGeometry(); w.setAttribute('xs', new T.Float32BufferAttribute(v, 2)); w.setAttribute('position', new T.Float32BufferAttribute(new Float32Array(v.length / 2 * 3), 3)); w.setIndex(a); this.wall = add(w, this.mk(G.V_WALL, G.F_WALL, {}, { side: T.DoubleSide }), 55);
    const N = this.q.spray, sd = new Float32Array(N * 4), r = rng(5); for (let i = 0; i < N * 4; i++) sd[i] = i % 4 === 3 ? (r() > .45 ? 1 : 0) : r(); const s = new T.InstancedBufferGeometry(); s.setAttribute('position', new T.Float32BufferAttribute([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0], 3)); s.setIndex([0, 1, 2, 0, 2, 3]); s.setAttribute('sd', new T.InstancedBufferAttribute(sd, 4)); s.instanceCount = N;
    this.spray = add(s, this.mk(G.V_SPRAY, G.F_SPRAY, { uSz: this.q.hq ? 1 : 1.35 }, { transparent: true, depthWrite: false }), 70); this.wall.visible = this.floodM.visible = this.spray.visible = false;
  }

  // ---- things ----
  rocks() {
    const L = this.L; for (const k of ['palm', 'bush', 'boulder', 'star', 'shell']) L[k] = L[k].filter(e => !taken(e[0], e[2], k === 'boulder' ? 2 : .6)); const O = (e, s, t) => this.xf(e, s, t); for (let i = 0; i < 5; i++) { const l = L.boulder.filter((_, k) => k % 5 === i); this.scatter('boulder' + i, l, { cell: 35, sink: .15, tilt: .5, far: 48 }); for (const e of l) if (e[4] > .45) this.col.add('boulder' + i, O(e, .15, .5), 'rock'); }
    for (const [n, c, s] of [['stack', 3, 1], ['cliff', 2, 0]]) for (let i = 0; i < c; i++) { const l = L[n].filter((_, k) => k % c === i); this.scatter(n + i, l, { cell: 30, sink: s, far: 95 }); for (const e of l) this.col.add(n + i, O(e, s, 0), 'rock'); }
    this.mesh('arch', place(L.arch.x, this.ground(L.arch.x, L.arch.z) - 1, L.arch.z, .5), { solid: true, surf: 'rock' }); this.cavePos = new V3(L.cave.x, -12.85, L.cave.z); const cm = place(L.cave.x, -12.85, L.cave.z), sw = { rock: 'caverock' }; this.pairs.push([this.mesh('cave', cm, { swap: sw, solid: true, surf: 'rock' }), this.mesh('cave_far', cm, { swap: sw, cast: false }), this.cavePos, 110]);
  }
  life() {
    const L = this.L, pick = (l, n, i) => l.filter(e => (Math.abs(e[0]) * 7 | 0) % n === i); for (let i = 0; i < 3; i++) this.scatter('coral' + i, pick(L.coral, 3, i), { vis: 90 });
    this.scatter('shell', L.shell, { cell: 50, cast: false, vis: 30 }); this.scatter('star', L.star, { cell: 50, cast: false, vis: 45 }); this.scatter('weed', L.weed, { cell: 50, cast: false, vis: 75 }); this.scatter('bush', L.bush, { cell: 70 });
    for (let i = 0; i < 2; i++) this.scatter('palm' + i, pick(L.palm, 2, i), { swap: { leaf: 'palmleaf' }, cell: 20, far: 60, tiny: true }); for (const e of L.palm) this.col.pole(e[0], e[1], e[2], .3, 4);
    this.grass = new Grass(this, this.q);
    const pg = new T.PlaneGeometry(2, 2).rotateX(-Math.PI / 2); this.poolM = this.mk(G.V_POOL, G.F_POOL, { uGlowC: new V3(), uCav: 0 }, { transparent: true, depthWrite: false }); for (const q of L.pools) { const o = new T.Mesh(pg, this.poolM); o.scale.set(q[3], 1, q[3]); o.position.set(q[0], q[1], q[2]); o.updateMatrix(); o.matrixAutoUpdate = false; o.renderOrder = 58; this.scene.add(o); this.vis.push([o, 170]); } this.pg = pg;
  }
  /** A gun going off lights up what is round it for a moment. */
  flash(q, e) { this.fl_ = { p: q.clone(), e, t: .11 }; }
  light(x, y, z, c, e) { this.lights.push({ p: new V3(x, y, z), c: new V3(...c).multiplyScalar(e) }); }
  sets() {
    const L = this.L, s = L.ship, S = this.shipM = new M4().makeRotationY(s.yaw * D).multiply(new M4().makeRotationZ(-s.roll * D)).multiply(new M4().makeRotationX(s.pitch * D)); S.setPosition(s.x, -15.75, s.z); this.shipI = S.clone().invert();
    this.pairs.push([this.mesh('ship_plank', S, { swap: { plank: 'hull' }, solid: true }), this.mesh('ship_plank_far', S, { swap: { plank: 'hull' }, cast: false }), new V3(s.x, -10, s.z), 120]); this.mesh('ship_spar', S, { solid: true }); this.mesh('ship_iron', S, { solid: true }); this.mesh('ship_rope', S); this.mesh('ship_sail', S);
    this.mesh('whale', place(L.whale.x, -10.35, L.whale.z, L.whale.yaw * D), { solid: true, surf: 'rock' }); this.mesh('sloop', place(L.sloop.x, -8.75, L.sloop.z, L.sloop.yaw * D, 1, 0, .42), { solid: true }); this.mesh('tower', place(L.tower.x, -19.1, L.tower.z, 2.9, 1.25, .09), { solid: true, surf: 'rock' });
    const cy = this.ground(L.camp.x, L.camp.z) + .02; this.camp = new V3(L.camp.x, cy, L.camp.z); { const e = this.geo.camp, P = e.g.attributes.position, I = e.g.index, v = new V3(), old = i => { v.fromBufferAttribute(P, i).applyMatrix4(e.deq); return Math.hypot(v.x - 9.5, v.z - 7.5) < 3.4; }; for (let i = 0; i < I.count; i += 3) if (old(I.getX(i)) && old(I.getX(i + 1)) && old(I.getX(i + 2))) for (let k = 0; k < 3; k++) I.setX(i + k, I.getX(0)); I.needsUpdate = true; } this.mesh('camp', place(L.camp.x, cy, L.camp.z), { swap: { plank: 'dry', spar: 'dry', stone: 'plaster' }, solid: true }); this.mesh('anchor', place(s.x - 6, -15.9, s.z + 21, 1.1, 1.3, 0, 1.1), { solid: true });
    this.light(0, cy + .8, L.camp.z, [1, .50, .18], 3.4); this.mesh('lantern', place(-6.8, cy + .9, L.camp.z + 5.4, 0, 1.3), { cast: false }); this.light(-6.8, cy + 1.3, L.camp.z + 5.4, [1, .6, .28], 1.7);
    const c = this.cavePos, gp = new T.Mesh(this.pg, this.mk(G.V_POOL, G.F_POOL, { uGlowC: new V3(.02, .75, .85), uCav: 1 }, { transparent: true, depthWrite: false })); gp.scale.set(8.5, 1, 6.5); gp.position.set(c.x - 11, c.y + .02, c.z - 3); gp.renderOrder = 58; this.scene.add(gp); this.vis.push([gp, 70]);
    this.light(c.x - 12, c.y + .8, c.z - 2, [.12, .8, 1], 2.6); this.light(c.x - 9, c.y + 3.5, c.z - 5.6, [.75, .88, 1], 3.2); this.shaft = this.lights[this.lights.length - 1]; this.shaftC = this.shaft.c.clone();
    const b = new T.CylinderGeometry(1.6, 3.4, 26, 24, 1, true), bn = b.attributes.position.count; b.setAttribute('nrm', b.attributes.normal); b.setAttribute('uv2', b.attributes.uv); b.setAttribute('col', new T.Float32BufferAttribute(new Float32Array(bn * 4).fill(1), 4)); const o = this.beam = new T.Mesh(b, this.mat('beam')); o.position.set(c.x - 9, c.y + 13, c.z - 5.6); o.renderOrder = 65; this.scene.add(o); this.vis.push([o, 60]);
  }

  /** Per-frame: uniforms, what is visible, which lamps matter, reflections and shadows. */
  update(dt, cam) {
    const u = this.u, p = cam.position, now = this.time += dt; this.clear = lerp(this.clear || 0, this.dip ? 1 : 0, 1 - Math.exp(-3 * dt)); u.uClear.value = this.clear; u.uT.value = now; u.uLow.value = this.low; u.uFlood.value = this.flood; u.uFront.value = this.front; u.uTop.value = this.top; u.uCam.value.copy(p); { const g = this.ground(p.x, p.z), s = this.wave(p.x, p.z); this.uw = !this.dry && g < this.low + 1 && p.y < s - .04; u.uUw.value = this.uw ? 1 : 0; u.uSurf.value = this.surface(p); } const on = this.front > -9000;
    this.floodM.visible = this.wall.visible = this.spray.visible = on; const sx = Math.round(p.x / 2) * 2, sz = Math.round(p.z / 2) * 2; this.sea.position.set(sx, 0, sz); this.floodM.position.set(sx, 0, sz);
    const slow = !(this.cullN % 4); if (slow) for (const [o, d] of this.vis) { const c = o.isInstancedMesh ? o.boundingSphere.center : o.position, r = o.isInstancedMesh ? o.boundingSphere.radius : 0; o.visible = Math.hypot(c.x - p.x, c.z - p.z) < d + r * .6; }
    if (slow) for (const [a, b, d, t] of this.lods) { const c = a.boundingSphere, D = Math.hypot(c.center.x - p.x, c.center.z - p.z), n = D < d + c.radius * .5, f = t && D > (t ? 120 : 150) * this.q.far; a.visible = n; b.visible = !n && !f; if (t) t.visible = !!f; }
    if (!(this.cullN % 8)) for (const c of this.isleC) { const d = Math.hypot(c.c.x - p.x, c.c.z - p.z) - c.r, l = d > 260 * this.q.lod ? 1 : 0; c.o.layers.mask = (c.top < -1.5 && d > (this.uw ? 85 : c.top < -9 ? 0 : 200)) || (l && !c.i[1].count) || (d > 1100 && c.top < 2.5) || (d > 1700 && c.top < 8) ? 0 : 1; if (l !== c.l) { c.l = l; c.g.setIndex(c.i[l]); } }
    if (!(this.cullN++ % 8)) for (const [o, R] of this.culls) { const c = o.isInstancedMesh ? o.boundingSphere.center : null, e = o.matrix.elements; o.layers.mask = Math.hypot((c ? c.x : e[12]) - p.x, (c ? c.z : e[14]) - p.z) < R ? 1 : 0; }
    for (const [a, b, c, d] of this.pairs) { const n = p.distanceTo(c) < d * this.q.far; a.visible = n; b.visible = !n; }
    for (const m of this.mods) { const d = p.distanceTo(m.c) - m.r, n = this.uw && d < 26 * this.q.far; m.a.visible = n; m.b.visible = !n && d < (this.uw ? 78 : this.clear > .03 ? 26 : 0); }
    if (this.uw) { if (now > (this.cvT || 0)) { this.cvT = now + .22; this.cv = this.caveAt(p); } } else this.cv = 0; u.uCave.value = lerp(u.uCave.value, Math.max(this.cv || 0, this.uw ? this.gloom || 0 : 0), 1 - Math.exp(-2.2 * dt)); if (this.uw && Math.hypot(this.flAt.x - p.x, this.flAt.z - p.z) > 15) this.floorAt(p); this.fl.visible = this.uw && this.flAny;
    const k = this.q.lod; for (const c of this.chunks) { const d = Math.max(Math.abs(c.x - p.x), Math.abs(c.z - p.z)) - 32, l = d < 24 * k ? 0 : d < 90 * k ? 1 : d < 230 * k ? 2 : 3; if (l !== c.l) { c.l = l; c.g.setIndex(this.idx[l]); } }
    this.grass.tick(cam, !this.uw); this.halosTick(p); let a = null, b = null, da = 1e9, db = 1e9; for (const l of this.lights) { const d = l.p.distanceToSquared(p); if (d < da) { b = a; db = da; a = l; da = d; } else if (d < db) { b = l; db = d; } } const fl = .92 + .08 * Math.sin(now * 11) + .05 * Math.sin(now * 17.3); u.uFireP.value.copy(a.p); u.uFireC.value.copy(a.c).multiplyScalar(fl);
    if (this.fl_) { const f = this.fl_; f.t -= dt; if (f.t <= 0) this.fl_ = null; else { u.uFireP.value.copy(f.p); u.uFireC.value.set(1, .62, .26).multiplyScalar(f.e * f.t / .11); } }
    if (this.lamp) { u.uLampP.value.copy(this.lamp.p); u.uLampC.value.copy(this.lamp.c); } else { u.uLampP.value.copy(b.p); u.uLampC.value.copy(b.c).multiplyScalar(fl); }
    this.ships.forEach((b, i) => b.uniforms(i)); if (now - this.envT > (on ? 1.2 : 3) || !this.envT) { this.envT = now; this.cubeC.update(this.r, this.cubeS); } this.castShadows(cam, now); this.ships.forEach((b, i) => b.uniforms(i));
  }
}
