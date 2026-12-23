// Home: a village above the beach, a lighthouse you can climb, and three houses with a price on the door.
import * as T from 'three';
import { rng, clamp } from './world.js';
import { PLOTS, homeFree, onBones } from './isles.js';
const V3 = T.Vector3, M4 = T.Matrix4, at = (x, y, z, yaw = 0, s = 1) => new M4().makeTranslation(x, y, z).multiply(new M4().makeRotationY(yaw)).multiply(new M4().makeScale(s, s, s));
/** price, name, words, more gold for everything you sell, bed, lamps, front door, half width of the door */
export const HOUSES = {
  cabin: [900, "The Fisher's Cabin", 'A bed, a hearth and a porch. Sleep the night away and wake here if you die.', 0, [-2.2, 0, -1.25], [[0, 2.0, 0], [0, 1.9, 3.6]], [0, 0, 2.5], 1],
  house: [3800, "The Smuggler's House", 'Two floors of stone and a balcony. Pell pays you a tenth more, because you look like money.', .10, [3.1, 2.82, -2.1], [[.6, 2.1, .2], [1, 4.8, 0]], [0, 0, 3.5], 1.1],
  manor: [11000, "The Governor's Manor", 'He will not be needing it. Pell pays you a quarter more for everything.', .25, [3.2, 3.17, -2.5], [[1.6, 2.2, .3], [2.6, 5.2, .4], [0, 2.3, 5.4]], [0, 0, 4], 1.7] };
const WALL = { plank: 'dry', spar: 'dry', stone: 'wallstone', plaster: 'wallplaster', coat: 'rugcloth' };
export class Town {
  constructor(O) {
    const w = this.w = O.w; Object.assign(this, { O, G: O.G, p: O.p, s: O.s, hud: O.hud, H: {}, lamps: [] }); const g = (x, z) => w.ground(x, z), c = w.camp, dry = { swap: { plank: 'dry', spar: 'dry' } }, put = (n, x, z, a = 0, o = {}) => w.mesh(n, at(x, (o.y ?? g(x, z)) + (o.dy || 0), z, a, o.s || 1), { solid: true, ...dry, ...o });
    for (const k in HOUSES) {
      const P = PLOTS[k], D = HOUSES[k], M = at(P.x, P.y + .12, P.z, P.a); w.mesh('hs_' + k, M, { solid: true, swap: WALL }); const q = this.H[k] = { k, D, M, door: new V3(D[6][0], 1, D[6][2] + .4).applyMatrix4(M), bed: new V3(...D[4]).applyMatrix4(M), a: P.a, lit: [] };
      const N = M.clone().multiply(at(0, 0, D[6][2] + .10)).multiply(new M4().makeScale(D[7], 1.06, 1)); q.shut = w.mesh('boarded', N, { ...dry, cast: false }); q.wall = w.col.add('boarded', N, 'wood');
      for (const l of D[5]) { const v = new V3(...l).applyMatrix4(M), o = w.mesh('lantern', at(v.x, v.y, v.z, P.a), { cast: false }); o.visible = false; q.lit.push([o, v]); }
    }
    { const P = PLOTS.beacon, M = at(P.x, P.y + .1, P.z, P.a); w.mesh('beacon', M, { solid: true, swap: WALL, surf: 'wood' }); this.top = new V3(0, 14.4, 0).applyMatrix4(M); w.light(P.x, P.y + 15.7, P.z, [1, .74, .40], 4); w.lights.at(-1).big = 4; w.light(...new V3(0, 2.6, 2.2).applyMatrix4(M).toArray(), [1, .6, .28], 1.6); }
    // things people leave lying about
    const R = rng(3107), b = O.bayPier, lamp = (x, z, e = 1.8) => { put('barrel', x, z, x); put('lantern', x, z, 0, { dy: 1.0, solid: false }); w.light(x, g(x, z) + 1.5, z, [1, .6, .28], e); };
    for (const [x, z, a] of [[17.2, 191.6, .4], [20.2, 189.4, .1], [22.6, 192.6, -.5]]) put('dummy', x, z, a + Math.PI);
    for (const [n, x, z, a, s] of [['fishrack', b[0] + 13, b[1] + 11, .3], ['fishrack', b[0] + 9, b[1] + 13.6, .5], ['anchor', b[0] - 6, b[1] + 6, .8, 1.15], ['cookpot', b[0] + 15.6, b[1] + 17, 0], ['hammock', b[0] + 36, b[1] + 17, .4], ['hammock', 3.4, 181.6, 1.2], ['flagpole', b[0] + 6.6, b[1] + 4.4, 0], ['flagpole', PLOTS.manor.x + 9.5, PLOTS.manor.z - 6, 0], ['gibbet', b[0] - 17, b[1] + 6, .5], ['cookpot', 24.5, 201.5, 0], ['coffin', b[0] - 19.4, b[1] + 8.2, 1.1]]) put(n, x, z, a, { s: s || 1 });
    for (const [x, z, a] of [[-52, 192, 1.4], [-57, 206, 1.8], [44, 197, -1.5], [40, 212, -2.0]]) put('hut', x, z, a, { dy: .1 }); put('stall', 32.5, 205, -2.4); put('sloop', b[0] + 31, b[1] + 7, 2.5, { dy: -.75, s: .8 });
    { const x = b[0] - 11, z = b[1] + 5; w.mesh('b_row', at(x, g(x, z) + .42, z, 1.0).multiply(new M4().makeRotationZ(.22)), { solid: true, mats: undefined, swap: { plank: 'dry', spar: 'dry', hull: 'dry' } }); }
    for (const [x, z] of [[b[0] + 14.6, b[1] + 13.6], [15.4, 194.4], [-46, 199], [37, 203], [5.5, 173], [-24, 160], [9, 226], [30, 180.5]]) lamp(x, z);
    for (let i = 0; i < 22; i++) { const l = [[b[0] + 15, b[1] + 13, 5], [-52, 199, 6], [41, 205, 6], [18, 196, 5], [b[0] + 4, b[1] + 9, 4]][i % 5], a = R() * 6.28, r = 2 + R() * l[2], x = l[0] + Math.cos(a) * r, z = l[1] + Math.sin(a) * r; if (homeFree(x, z, .8) && !onBones(x, z, .6)) put(R() < .5 ? 'barrel' : 'crate', x, z, a, { s: .9 + R() * .2 }); }
    // small things stop being drawn once they are a few pixels tall
    { const N = { barrel: 46, lantern: 44, crate: 52, dummy: 60, boarded: 55, cookpot: 55, hammock: 55, fishrack: 70, w_scimitar: 26, w_sabre: 26, w_musket: 26, w_rapier: 26, w_bow: 26, w_blunder: 26, w_pistol: 26, w_axe: 26, coffin: 60 }; for (const c of w.culls) if (N[c[0].name] && !c[0].isInstancedMesh) c[1] = Math.min(c[1], N[c[0].name]); }
    this.green(); { const B = O.craft; B.plant(w.homeT.tree, 'tree'); B.plant(w.homeT.nana, 'nana'); B.larder?.find(); }
  }
  /** Shade: fruit trees, bananas and low bushes round the village, never on a path or a doorstep. */
  green() {
    const w = this.w, R = rng(811), T0 = [], N = [], S = [], b = this.O.bayPier, c = w.camp, far = (x, z, r) => { const dx = b[0] - c.x, dz = b[1] - c.z, L = dx * dx + dz * dz, k = clamp(((x - c.x) * dx + (z - c.z) * dz) / L, 0, 1); return Math.hypot(x - c.x - dx * k, z - c.z - dz * k) > r + 4 && !onBones(x, z, r + 1.5) && Math.hypot(x + 16, z - 187) > 7 + r && Math.hypot(x - c.x, z - c.z) > 13 + r && homeFree(x, z, 1.5 + r) && ![[17, 192, 7], [-52, 199, 11], [41, 205, 11], [24, 201, 3], [b[0] + 18, b[1] + 13, 10]].some(q => Math.hypot(q[0] - x, q[1] - z) < q[2]); };
    const grow = (l, n, r, lo, hi, s0, s1, gap) => { for (let i = 0, k = 0; i < 1500 && k < n; i++) { const a = R() * 6.28, d = 16 + 105 * Math.sqrt(R()), x = c.x + Math.cos(a) * d * 1.25, z = c.z + 6 + Math.sin(a) * d, y = w.ground(x, z); if (y < lo || y > hi || z > 292 || Math.hypot(w.ground(x + 1.5, z) - y, w.ground(x, z + 1.5) - y) > .9 || !far(x, z, r) || l.some(e => Math.hypot(e[0] - x, e[2] - z) < gap)) continue; l.push([x, y, z, R() * 6.28, s0 + R() * (s1 - s0)]); k++; } };
    grow(T0, 46, 2.4, 4, 26, .8, 1.35, 6.5); grow(N, 26, 1.2, 4, 20, .8, 1.3, 4); grow(S, 60, .8, 2.4, 14, .8, 1.6, 3);
    for (let i = 0; i < 2; i++) { const l = T0.filter((_, k) => k % 2 === i); w.scatter('tree' + i, l, { cell: 60, far: 40, tiny: true }); } for (const e of T0) w.col.pole(e[0], e[1], e[2], .28 * e[4], 4); w.homeT = { tree: T0, nana: N }; w.scatter('nana', N, { cell: 60, far: 30 }); w.scatter('nana_fruit', N.filter((_, k) => k % 3), { cell: 40, cast: false, vis: 60 }); w.scatter('tree0_fruit', T0.filter((_, k) => k % 4 === 0), { cell: 40, cast: false, vis: 75 }); for (const e of N) w.col.pole(e[0], e[1], e[2], .2, 3); w.scatter('sgrape', S, { cell: 60, far: 26, vis: 420 });
  }
  owns(k) { return !!this.O.own.houses?.includes(k); }
  /** What Pell adds because of where you live. */
  get bonus() { let b = 0; for (const k in HOUSES) if (this.owns(k)) b = Math.max(b, HOUSES[k][3]); return b; }
  get best() { let b = null; for (const k in HOUSES) if (this.owns(k)) b = k; return b; }
  /** Doors, boards and lamps follow what is owned. */
  fit() { for (const q of Object.values(this.H)) { const on = this.owns(q.k); if (q.on === on) continue; q.on = on; q.shut.visible = !on; q.wall.on = !on; for (const l of q.lit) { l[0].visible = on; const i = this.w.lights.indexOf(l[2]); if (on && i < 0) { l[2] = { p: l[1].clone().add(new V3(0, .3, 0)), c: new V3(1, .62, .30).multiplyScalar(3.4) }; this.w.lights.push(l[2]); } else if (!on && i >= 0) this.w.lights.splice(i, 1); } } }
  station(use, E) {
    const p = this.p.p; for (const q of Object.values(this.H)) {
      if (!q.on) { if (Math.hypot(p.x - q.door.x, p.z - q.door.z) > 2.8 || Math.abs(p.y - q.door.y) > 2.4) continue; const D = q.D, ok = this.G.bank >= D[0]; if (use && ok) { this.O.buy('house:' + q.k); return { txt: '' }; } return { txt: ok ? `${E}Buy ${D[1]}, ${D[0]} gold` : `${D[1]}, ${D[0]} gold`, sub: ok ? D[2] : `${D[2]} You have ${this.G.bank}.`, act: ok ? 'Buy' : '' }; }
      if (Math.hypot(p.x - q.bed.x, p.z - q.bed.z) < 2.0 && Math.abs(p.y - q.bed.y) < 1.2) { const B = this.O.craft, id = 'hs_' + q.k, night = B.canSleep(); if (use) B.lie({ id, x: q.bed.x, y: q.bed.y, z: q.bed.z }); return { txt: E + (night ? 'Sleep until morning' : B.bed === id ? 'Your bed' : 'Make this your bed'), sub: night ? '' : B.bed === id ? 'You wake here if you die.' : 'You can sleep once the sun is low.', act: 'Bed' }; }
    } return null;
  }
  /** Beside your own bed, or false. */
  wake(id) { const q = this.H[id.slice(3)]; if (!q || !this.owns(q.k)) return false; const p = this.p, v = new V3(q.D[4][0] + (q.D[4][0] > 0 ? -1.5 : 1.5), q.D[4][1] + .1, q.D[4][2] + .4).applyMatrix4(q.M); p.p.copy(v); p.yaw = q.a + Math.PI; p.surf = 'wood'; return true; }
}
