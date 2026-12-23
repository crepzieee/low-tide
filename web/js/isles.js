// What makes one island unlike the next: ice, ash, swamp, graves, giants. Also the open ground where four of the bosses stand.
import { lerp, smooth } from './world.js';
/** 1 ice, 2 ash, 3 swamp, 4 graves, 5 giant trees, 6 traps */
export const LAND = { Frostjaw: 1, 'Cold Supper': 1, "Devil's Thumb": 2, 'Ember Crown': 2, 'Cinder Rock': 2, 'Lonely Fire': 2, Rotwater: 3, 'Lost Boot': 3, 'Jade Maze': 3, 'Dead Man': 4, 'Hangman Bay': 4, 'Two Trees': 5, 'Sleeping Giant': 5, 'Quiet Cay': 5, 'Table Rock': 6, 'High Table': 6, Thunderfoot: 7 };
/** What the place is like, said once when you step ashore. */
export const HELLO = ['', 'Cold enough to crack teeth. The dead here hit slow, and you go slow after.', 'The ground is warm. Watch the glowing cracks and jump the rings.', 'Do not breathe deep. The green ones burst.', 'Fresh graves, all of them open from the inside.', 'Nobody planted trees this big. Nobody cut one down either.', 'Somebody hid something here and did not want it found. Watch your feet.', 'The birds went quiet. Something heavy is walking about in there.'];
/** isle, middle, floor, who, name, words when it wakes, weapon it leaves, gold, who helps it */
export const ARENAS = [
  { isle: 'Dead Man', x: -252, z: -738, y: 10.2, boss: 'digger', name: 'The Gravedigger', hall: 'Potter\'s Field', wake: 'He buried a whole crew here. He wants the numbers even.', arm: 'great', prize: 900, help: 'zombie', land: 4 },
  { isle: 'Frostjaw', x: -1864, z: -658, y: 9.6, boss: 'hoar', name: 'Captain Hoarfrost', hall: 'The Frozen Court', wake: 'He sailed north for gold and never thawed.', arm: 'frost', prize: 1600, help: 'ice', land: 1 },
  { isle: 'Rotwater', x: 644, z: -2112, y: 10.1, boss: 'rot', name: 'Mother Rot', hall: 'The Boiling Garden', wake: 'Everything green here grew out of somebody.', arm: 'venom', prize: 1900, help: 'venom', land: 3 },
  { isle: "Devil's Thumb", x: 2020, z: -1378, y: 4.0, boss: 'devil', name: 'The Devil', hall: "The Devil's Table", wake: 'You sat down at his table. He deals.', arm: 'ember', prize: 5000, help: 'hound', land: 2 } ];
export const FIELD = 17;
/** The navy's fort: level ground on top of High Table, gate toward +z. */
export const FORT = { isle: 'High Table', x: 2646, z: -630, y: 34.6 };
const wide = (x, z) => Math.hypot(Math.max(0, Math.abs(x - FORT.x) - 18), Math.max(0, Math.abs(z - FORT.z - 3) - 31));
/** The dinosaurs' island: middle, size, where the gate of bones stands, the water she sleeps in, and the ground each of them keeps [x, y, z, r]. From tools/gen_valley.py */
export const VALE = { x: -780, z: 1150, r: 270, gate: [-707, 1078, .75], inlet: [-758, 1014], zones: { rex: [-775, 7.9, 1249.5, 30], trike: [-681.4, 7.4, 1156.6, 31], spino: [-773.6, -.6, 1041.4, 34], nest: [-884.4, 28.2, 1151.5, 19], mid: [-768.4, 7.7, 1133.7, 26] } };
const vale = (x, z, r) => Math.abs(x - VALE.x) < 270 && Math.abs(z - VALE.z) < 270 && Object.values(VALE.zones).some(q => Math.hypot(x - q[0], z - q[2]) < q[3] * .92 + r);
export const landOf = n => LAND[n] || 0;
/** Which kind of island a point is on, 0 for plain ones. */
export function landAt(w, x, z) { for (const n in LAND) { const s = w.sites[n]; if (s && Math.hypot(x - s.x, z - s.z) < s.r * 1.25) return LAND[n]; } return 0; }
/** Levels the bosses' ground before anything is planted, and moves buried chests off it. */
export function floors(w) {
  plots(w); for (const t of w.tiles) { const i0 = Math.max(0, Math.floor((FORT.x - 46 - t.x) / t.s)), i1 = Math.min(t.n - 1, Math.ceil((FORT.x + 46 - t.x) / t.s)), j0 = Math.max(0, Math.floor((FORT.z - 58 - t.z) / t.s)), j1 = Math.min(t.n - 1, Math.ceil((FORT.z + 64 - t.z) / t.s)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const k = 1 - smooth(1, 24, wide(t.x + i * t.s, t.z + j * t.s)); if (k > 0) t.h[j * t.n + i] = lerp(t.h[j * t.n + i], FORT.y, k); } }
  for (const q of w.sites[FORT.isle].dig || []) if (wide(q[0], q[1]) < 4) { q[0] = FORT.x + (q[0] < FORT.x ? -26 : 26); }
  for (const D of ARENAS) {
    const R = D.boss === 'devil' ? 23 : 30; for (const t of w.tiles) { const i0 = Math.max(0, Math.floor((D.x - R - t.x) / t.s)), i1 = Math.min(t.n - 1, Math.ceil((D.x + R - t.x) / t.s)), j0 = Math.max(0, Math.floor((D.z - R - t.z) / t.s)), j1 = Math.min(t.n - 1, Math.ceil((D.z + R - t.z) / t.s)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const q = Math.hypot(t.x + i * t.s - D.x, t.z + j * t.s - D.z), k = 1 - smooth(FIELD + 1, R, q); if (k > 0) t.h[j * t.n + i] = lerp(t.h[j * t.n + i], D.y, k); } }
    const s = w.sites[D.isle]; for (const p of s.dig || []) { const x = p[0] - D.x, z = p[1] - D.z, q = Math.hypot(x, z); if (q < FIELD + 1) { const k = (FIELD + 3) / (q || 1); p[0] = D.x + (q ? x : 1) * k; p[1] = D.z + z * k; } }
  }
}
/** Level ground at home: three houses for sale and the lighthouse. y is filled in when the ground is levelled. */
export const PLOTS = { cabin: { x: 27, z: 181, a: 3.35, r: 4.6 }, house: { x: -30, z: 206, a: 1.75, r: 6.2 }, manor: { x: 4, z: 247, a: Math.PI, r: 8.6 }, beacon: { x: 15, z: 210, a: -2.28, r: 5.4 }, tavern: { x: -25, z: 188, a: 1.72, r: 7.6 }, wizard: { x: -13, z: 230.5, a: 2.777, r: 6 }, pit: { x: 82, z: 184, a: -1.9, r: 14 }, range: { x: 61, z: 143, a: 0, r: 13 } };
function plots(w) {
  const h = w.hf, S = 641; for (const P of Object.values(PLOTS)) { P.y = w.ground(P.x, P.z); const R = P.r + 9; for (let j = Math.floor(P.z + 340 - R); j <= P.z + 340 + R; j++) for (let i = Math.floor(P.x + 320 - R); i <= P.x + 320 + R; i++) { if (i < 0 || j < 0 || i >= S || j >= S) continue; const k = 1 - smooth(P.r, R, Math.hypot(i - 320 - P.x, j - 340 - P.z)); if (k > 0) h[j * S + i] = lerp(h[j * S + i], P.y, k); } }
}
/** The sea monster's bones run from the fire down to the beach: how big, how far down the middle lies, and which way. */
export const BONES = { S: 1.05, at: 36, ux: -.24, uz: -.9708 };
/** Metres to the side of the bones and along them, from the fire at (0, 196). */
export const onBones = (x, z, r = 0) => { const a = x * BONES.ux + (z - 196) * BONES.uz, s = Math.abs(x * BONES.uz - (z - 196) * BONES.ux); return a > 8 && a < 70 && s < 5.4 + r; };
export const homeFree = (x, z, r = 0) => !Object.values(PLOTS).some(P => Math.hypot(x - P.x, z - P.z) < P.r + r);
export const onField = (x, z, r = 0) => ARENAS.some(D => Math.hypot(x - D.x, z - D.z) < FIELD + r) || wide(x, z) < 1.5 + r || vale(x, z, r) || !homeFree(x, z, r);
