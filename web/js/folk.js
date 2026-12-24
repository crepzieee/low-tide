// The people who live here: the trader, the hands at Port Mercy and the old cook at your fire. They only move when someone is near enough to see it.
import * as T from 'three';
import { clamp } from './world.js';
import { Person } from './people.js';
const M4 = T.Matrix4, V3 = T.Vector3, at = (x, y, z, a) => new M4().makeTranslation(x, y, z).multiply(new M4().makeRotationY(a));
// name, who, where, what they do, what they say
const PORT = [
  ['Silas', 'trader', { stall: [-5, 8, .5, -.42] }, 'idle', []],
  ['Mother Quill', 'cook', { stall: [9, 5, -.6, -.42] }, 'work', ['A mango closes a cut better than any surgeon. I would not lie to a customer.', 'The palms on the beaches carry coconuts. Look up, give the trunk a good shake.', 'You look hungry. Everyone looks hungry when they come back from those wrecks.']],
  ['Tamsin', 'mate', { p: [-1.6, 13.2], to: [0, 14.1] }, 'talk', ['Green light under the water means turn around. Or load every gun you have.', 'Three good hits put a drowned ship back where she came from. Then swing over and take what she carries.', 'Your ship has a magazine, does she not? Then keep it full.']],
  ['Bram', 'gunner', { p: [0, 14.1], to: [-1.6, 13.2] }, 'laugh', ['Shot goes in the gun, powder goes behind the shot. You would be amazed who gets that wrong.', 'I sell nothing. Silas sells the shot. I only tell you that you need it.', 'Carry the balls up from below before the fight, not during it.']],
  ['Ezra', 'bosun', { walk: [[6, 1], [-3, 4], [-13, 14], [-3, 17], [5, 12]] }, 'idle', ['Cannot stop. If I stop someone gives me a barrel.', 'There are holes in the reef a man can swim through. I did not go back to see what else can.', 'Saw a wreck rise once. Masts first. Then the lanterns came on.']],
  ['Captain Harrow', 'captain', { pier: 26 }, 'look', ['Four ships I have lost out there. All four still sail.', 'A captain sleeps aboard. Put a proper bed in that cabin of yours.', 'They come up beside old wrecks. If you want to dive one, leave somebody at the guns.']] ];
const CAMP = [['Marrow', 'cook', { sit: [-1.92, 1.4] }, 'sit', ['Fire is warm, water is not. Eat something before you dive.', 'Look up when you stand under a palm. Dinner is up there.', 'Those skeletons do not like firelight. I do not like skeletons. It works out.', 'Three captains, three caves. Look for a dark hole in a hill and a torch inside it.', 'Your cabin is bare as a coffin. Press B in there and make it yours.']]];

// the two who sell: name, who, tint, what the prompt says
const HOME = [['Hagan', 'gunner', [1.12, .92, .80], 'Look at the weapons', 'smith'], ['Nell', 'mate', [.85, 1.0, 1.12], 'Talk ships with Nell', 'yard'], ['Pell', 'trader', [1, .96, .88], 'Trade with Pell', 'pell']];

// the rest of the village, where they stand or the round they walk
const VILLAGE = [
  ['Old Tobias', 'bosun', [.95, .95, .9], [[-31, 134], [-15.6, 131.5], [-10, 156], [-4, 180], [-10, 156], [-15.6, 131.5]], 'idle', ['A skull in the clouds means a hoard under it. Also three waves of the dead. Mostly the dead.', 'If the mountain starts to shake, get off it. Rocks come down where the red rings are.', 'Dolphins at the bow are good luck. A whale is just showing off.']],
  ['Sabine', 'mate', [1.1, .95, .85], [16.6, 188.4, 18.4, 190.6], 'talk', ['Hit them twice and they stagger. Hit them again and they stop caring. That is when you raise your guard.', 'Hold the right button and catch it on the steel. Then cut.', 'Red ones burn, blue ones slow you, green ones rot you. Kill the green ones first.']],
  ['Dockhand Pim', 'gunner', [.9, 1, 1.1], [-27.4, 129.6, -24, 131], 'work', ['Nell sells a little sloop that turns on a coin. And a galleon. The galleon has opinions about shallow water.', 'A bigger sack means fewer trips. Pell sells those.', 'Press L for your log. Every line in it pays.']],
  ['Widow Crane', 'trader', [1.05, .9, 1], [[-14, 199], [2, 214], [10, 226], [24, 214], [14, 201], [2, 206]], 'idle', ['Those three houses are for sale. Pull the boards off one and it is yours.', 'Pell pays better if you own a good address. People are like that.', "The Devil lives on Devil's Thumb. Bring food. Bring a better sword than that."]] ];

/** Who sells fruit, and what the prompt says. */
const GROCER = { 'Mother Quill': 'Buy fruit from Mother Quill', Sabine: 'Buy fruit from Sabine' };

export class Folk {
  constructor(O) {
    const w = this.w = O.w; this.O = O; this.l = []; const P = w.sites['Port Mercy'], X = P.x, Z = P.z + 62, g = (x, z) => w.ground(x, z);
    for (const [name, who, s, act, say] of PORT) { let x, z, yaw = 0, y = null, q = { name, act, say, n: 0 }; if (s.stall) { const [a, b, r, k] = s.stall; x = X + a + Math.sin(r) * k; z = Z + b + Math.cos(r) * k; yaw = r; } else if (s.p) { x = X + s.p[0]; z = Z + s.p[1]; yaw = Math.atan2(s.to[0] - s.p[0], s.to[1] - s.p[1]); } else if (s.walk) { q.path = s.walk.map(([a, b]) => [X + a, Z + b]); [x, z] = q.path[0]; q.leg = 1; q.rest = 0; } else { const [a, b] = O.portPier; x = a - .7; z = b + s.pier; y = 1.55; yaw = -.9; } Object.assign(q, { x, z, y: y ?? g(x, z) + .02, yaw, home: yaw, p: new Person(w.cast, who, {}) }); if (!s.walk) w.col.pole(x, q.y, z, .28, 1.8); this.l.push(q); }
    for (const [name, who, tint, s, act, say] of VILLAGE) { const path = Array.isArray(s[0]) ? s : null, [x, z] = path ? path[0] : s, yaw = path ? 0 : Math.atan2(s[2] - x, s[3] - z), q = { name, act, say, n: 0, x, z, y: g(x, z) + .02, yaw, home: yaw, p: new Person(w.cast, who, { tint }) }; if (path) Object.assign(q, { path, leg: 1, rest: 0 }); else w.col.pole(x, q.y, z, .28, 1.8); this.l.push(q); }
    const c = w.camp; for (const [name, who, s, act, say] of CAMP) { const x = c.x + s.sit[0], z = c.z + s.sit[1]; this.l.push({ name, act, say, n: 0, x, z, y: c.y, yaw: Math.atan2(c.x - x, c.z - z), home: Math.atan2(c.x - x, c.z - z), sit: .50, p: new Person(w.cast, who, { tint: [.86, .92, 1.05] }) }); const q = this.l.at(-1); q.on = () => { const t = O.G.tale; if (!t.story) return this.talk(q); q.busy = 9; O.hud.story(name, t.story, () => t.tell('talk')); }; }
    for (const [name, who, tint, ask, k] of HOME) { const [x, z, yaw] = O[k], y = g(x, z) + .02; w.col.pole(x, y, z, .28, 1.8); this.l.push({ name, ask, act: k === 'smith' ? 'work' : k === 'pell' ? 'talk' : 'look', say: ['.'], n: 0, x, z, y, yaw, home: yaw, p: new Person(w.cast, who, { tint }), on: () => k === 'pell' ? O.G.gear.trade() : O.hud[k](O) }); }
    for (const q of this.l) if (GROCER[q.name]) { q.ask = GROCER[q.name]; q.on = () => O.hud.fruit(O, q.name, q.say[q.n++ % q.say.length]); }
  }
  /** Who is in front of the player, close enough to talk. */
  near(p) { let b = null, bd = 9; const fx = -Math.sin(p.yaw), fz = -Math.cos(p.yaw); for (const q of this.l) { if (q.off || !q.say.length) continue; const x = q.x - p.p.x, z = q.z - p.p.z, D = Math.hypot(x, z); if (D < bd && D < (q.ask ? 3.6 : 2.5) && Math.abs(q.y - p.p.y) < 2 && (x * fx + z * fz) / (D || 1) > .75) { b = q; bd = D; } } return b; }
  talk(q) { q.busy = 5; this.O.hud.say(`${q.name}: ${q.say[q.n++ % q.say.length]}`); }
  tick(d) {
    const w = this.w, p = this.O.p, c = p.cam.position; let near = this.l.filter(q => !q.off).map(q => [Math.hypot(q.x - c.x, q.z - c.z), q]).sort((a, b) => a[0] - b[0]); near.forEach(([D, q], i) => {
      if (D > 150) { q.p.g.visible = false; return; } q.busy = Math.max(0, (q.busy || 0) - d); const to = Math.atan2(p.p.x - q.x, p.p.z - q.z), see = D < 6; let sp = 0;
      if (q.path && !q.busy) { if (q.rest > 0) q.rest -= d; else { const [X, Z] = q.path[q.leg], a = Math.atan2(X - q.x, Z - q.z), e = Math.atan2(Math.sin(a - q.yaw), Math.cos(a - q.yaw)); q.yaw += clamp(e, -2.4 * d, 2.4 * d); sp = D < 1.1 ? 0 : 1.25; q.x += Math.sin(q.yaw) * sp * d; q.z += Math.cos(q.yaw) * sp * d; q.y = w.ground(q.x, q.z) + .02; if (Math.hypot(X - q.x, Z - q.z) < .6) { q.leg = (q.leg + 1) % q.path.length; q.rest = 2 + Math.random() * 5; } } }
      else if (!q.sit) { const want = q.busy ? to : q.path ? q.yaw : q.home; q.yaw += Math.atan2(Math.sin(want - q.yaw), Math.cos(want - q.yaw)) * (1 - Math.exp(-3 * d)); }
      const a = Math.atan2(Math.sin(to - q.yaw), Math.cos(to - q.yaw)), L = see && Math.abs(a) < 1.5 ? [a, clamp(Math.atan2(c.y - q.y - (q.sit ? 1.2 : 1.6), Math.max(D, .6)), -.4, .4)] : [0, 0]; q.la = [0, 1].map(k => (q.la?.[k] || 0) + (L[k] - (q.la?.[k] || 0)) * (1 - Math.exp(-4 * d))); q.p.far = i < 2 ? 14 : i < 4 ? 5 : 0; q.p.tick(d, at(q.x, q.y, q.z, q.yaw), { act: sp || q.sit ? undefined : q.busy ? 'talk' : q.act, speed: sp, sit: q.sit, look: q.la });
    });
  }
}
