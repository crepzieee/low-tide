// The story: a crew split a king's hoard and sat down on it to die. Who tells you, what you are after next, and what happens when a captain falls.
import * as T from 'three';
import { DAY } from './world.js';
import { Dens, DENS } from './den.js';
import { ARENAS, FIELD } from './isles.js';
import { Fields, Traps } from './wild.js';
const V3 = T.Vector3, WORDS = ['none', 'one', 'two', 'three'];
const PIECE = ['The first strip of the chart. It smells of candle wax.', 'The second strip. Something has been chewing it.', 'The last strip. The edge is dipped in gold.'];
/** Steps: 0 talk to Marrow, 1 three captains, 2 dive for the key, 3 the king, 4 yours. */
export class Tale {
  constructor(G) { this.G = G; this.w = G.w; this.reset(); this.keyAt = new V3(); }
  build() { this.dens = new Dens(this.G); this.G.fields = this.fields = new Fields(this.G); this.traps = new Traps(this.G); return this; }
  reset() { this.s = { step: 0, down: [0, 0, 0, 0], got: [0, 0, 0], key: 0, gate: 0, king: 0, kills: 0, beat: [0, 0, 0, 0], raid: null }; }
  load(s) { this.reset(); if (s && Array.isArray(s.got)) Object.assign(this.s, { step: s.step | 0, got: s.got.map(v => v ? 1 : 0), key: s.key ? 1 : 0, gate: s.gate ? 1 : 0, king: s.king | 0, kills: s.kills | 0, beat: [0, 1, 2, 3].map(i => s.beat?.[i] | 0) }); this.s.down = [0, 0, 0, 0]; this.lay(); }
  dump() { return { ...this.s, down: undefined, raid: null }; }
  hear(s) { if (!s || !Array.isArray(s.got) || !Array.isArray(s.down)) return; this.s = { step: s.step | 0, got: s.got.slice(0, 3), down: s.down.slice(0, 4), key: s.key ? 1 : 0, gate: s.gate ? 1 : 0, king: s.king | 0, kills: s.kills | 0, beat: [0, 1, 2, 3].map(i => s.beat?.[i] | 0), raid: s.raid && [s.raid.x, s.raid.y, s.raid.z].every(Number.isFinite) ? { n: String(s.raid.n || '').slice(0, 30), x: s.raid.x, y: s.raid.y, z: s.raid.z, w: s.raid.w | 0 } : null }; this.lay(); }
  get guest() { return !!this.G.crew?.guest; }
  /** Something happened that may move the story on. The captain's game decides; the others ask it. */
  tell(k, a) {
    if (this.guest) { this.G.crew.act('tale?', k, a); return; } const s = this.s, G = this.G; if (k === 'talk') { if (s.step) return; s.step = 1; } else if (k === 'fell') { s.down[a] = Math.floor(G.sail.clock) + 1; if (a < 3) { if (!s.got[a]) { s.got[a] = 1; if (s.got.every(Boolean)) s.step = 2; else s.step = Math.max(s.step, 1); } } else { s.king++; s.step = 4; } } else if (k === 'key') { s.key = 1; if (s.step < 3) s.step = Math.max(s.step, s.got.every(Boolean) ? 3 : s.step); } else if (k === 'gate') { if (!s.key) return; s.gate = 1; } else if (k === 'beat') s.beat[a]++;
    if (s.step === 2 && s.key) s.step = 3; this.lay(); this.say(k, a); G.crew?.act('tale', { ...s }, k, a); G.save();
  }
  /** What everyone reads on the screen when it moves. */
  say(k, a) {
    const G = this.G, H = G.hud, s = this.s, n = s.got.filter(Boolean).length; if (k === 'fell') G.log.add(a < 3 ? 'captain' : 'king'); else if (k === 'beat') G.log.add(a < 3 ? 'arena' : 'devil'); if (k === 'talk') { G.s.play('chest', .5); H.gain("Marrow's chart"); setTimeout(() => { if (G.state === 'play' && G.p.p.distanceTo(this.w.camp) < 9) H.chart(G.sail); }, 350); } else if (k === 'fell' && a < 3) { G.s.play('bell', .8); H.big(`${DENS[a].name} is down`, n < 3 ? `${PIECE[a]} ${3 - n === 1 ? 'One captain' : 'Two captains'} to go.` : s.step === 2 ? 'The chart is whole. It points home, to the wreck in your own bay.' : 'The hoard is yours. Again.'); } else if (k === 'fell') { G.s.play('bell', 1); H.big('The King is down', s.king > 1 ? 'He never learns.' : 'Take his crown home. The whole sea is yours now.'); } else if (k === 'beat') { this.gift = 4.5; } else if (k === 'key') { G.s.play('bell', .6); H.big("The King's key", "It fits a gate under Fort Dread."); } else if (k === 'gate') { G.s.play('chest', 1); H.big('The gate is open', 'He heard that.'); }
  }
  /** A captain fell. Runs in the captain's game only. */
  fell(D) { const l = D.i === 3 ? ['locked2', 'chest', 'crown', 'chest', 'ingots', 'ingots', 'locked2'] : ['chest', 'ingots', 'locked2', 'idol', 'chest', 'goblet']; D.spoils(this.s.king && D.i === 3 ? l.map(k => k === 'crown' ? 'idol' : k) : l); D.back = 1e9; this.tell('fell', D.i); }
  kill() { this.s.kills++; }
  den(q) { return this.dens?.l.some(D => Math.hypot(q.x - D.x, q.z - D.z) < 46) || this.fields?.near(q); }
  /** The key lies on the foredeck of the wreck at home until somebody takes it. */
  lay() {
    const G = this.G, k = G.key0; if (!k) return; const on = !this.s.key; k.hidden = !on; k.taken = !on; k.show(on); this.keyAt.copy(k.c); if (on && !k.glow) { k.glow = { p: k.c.clone().add(new V3(0, .8, 0)), c: new V3(1, .7, .25).multiplyScalar(2.2) }; this.w.lights.push(k.glow); } else if (!on && k.glow) { const i = this.w.lights.indexOf(k.glow); if (i >= 0) this.w.lights.splice(i, 1); k.glow = null; }
  }
  get story() { const s = this.s; return s.step ? null : ['Sit. You look like someone who has not heard it yet.', 'There was a king down there once, and four crews robbed him in one night. Three captains took his gold to three islands and sat on it until they were bones. They are still sitting.', 'Each one kept a strip of the chart that leads back to him. Red Annick has hers on Widow\'s Crown, straight out from the pier. Bring a sharp blade and a sack.', 'Here. My own chart, every island I ever lived through. The skulls are the ones who will try to kill you for it. Leave the Devil for last. The thing with the arms, out in the black water, I drew once and never went back to check. Click a place and it will show you the way.', 'Whatever you carry out, stack it on your ship and bring it here. Hagan sells iron. Nell sells ships. Neither of them sells courage.']; }
  /** One line for the corner of the screen. */
  line() {
    const X = this.G.more?.line(); if (X) return X; const s = this.s, G = this.G, D = this.dens?.in, F = this.fields?.at(G.p.p), R = G.sail.events.line(); if (F && G.arms.F.l.some(f => f.k === F.boss && f.hp > 0 && f.rise > .05)) return `Kill ${F.name}`; if (R) return R; if (D && !(s.down[D.i] > 0)) return D.i === 3 ? 'Put the king back down' : `Kill ${D.name}`; const c = G.carried(); if (c > 250 && G.p.ship !== G.sail.ship) return G.atHome(G.p.p) ? 'Sell your haul to Pell, by the fire' : 'Carry the sack back to your ship'; if ((G.cargo?.gold || 0) > 1500 && !G.docked()) return 'Sail your gold home'; const n = s.got.filter(Boolean).length; return ['Talk to Marrow by the fire', `Hunt the three captains. ${WORDS[n][0].toUpperCase() + WORDS[n].slice(1)} down`, 'Dive to the wreck in your bay and find the key', s.gate ? 'Face the king under Fort Dread' : 'Open the gate under Fort Dread', s.beat.every(Boolean) ? 'The sea is yours. Get rich' : !s.beat[3] && s.beat[0] && s.beat[1] && s.beat[2] ? "One left. The Devil, on Devil's Thumb" : 'Four more are marked on your chart. The Devil is the last'][s.step] || '';
  }
  /** Every captain with a lair, for the chart: [x, z, name, isle, down for good]. */
  bosses() { const s = this.s; return [...DENS.map((D, i) => [D.x, D.z, D.name, D.isle, i < 3 ? !!s.got[i] : s.king > 0]), ...ARENAS.map((D, i) => [D.x, D.z, D.name, D.isle, s.beat[i] > 0])]; }
  /** Places worth marking: [x, z, name, main]. */
  marks() { const s = this.s, l = []; if (!s.step) return l; DENS.forEach((D, i) => { if (i < 3 ? !s.got[i] || s.step === 4 : s.step >= 3) { if (!(s.down[i] > 0)) l.push([D.x, D.z, i < 3 ? D.name : 'The king', true]); } }); if (s.step === 2) l.push([this.keyAt.x, this.keyAt.z, 'The key', true]); const p = this.G.p.p; ARENAS.forEach((D, i) => { const m = Math.hypot(D.x - p.x, D.z - p.z); if (!s.beat[i] && m > 45 && (s.step >= 4 || m < 700)) l.push([D.x, D.z, D.name, true]); }); l.push(...this.G.sail.events.marks(), ...(this.G.more?.marks() || [])); return l; }
  tick(d) {
    const G = this.G, s = this.s; this.dens.tick(d); if (G.state === 'title') return; this.fields.tick(d); this.traps.tick(d); if (G.state === 'play' && (this.gift = (this.gift ?? 3) - d) < 0) { this.gift = 3; const D = ARENAS.find((D, i) => s.beat[i] && !G.arms.have.includes(D.arm)); if (D) G.arms.give(D.arm); } if (!this.guest) { const c = G.sail.clock; for (let i = 0; i < 4; i++) if (s.down[i] && c - s.down[i] > DAY * 1.5) { s.down[i] = 0; this.dens.l[i].back = 0; G.crew?.act('tale', { ...s }); } }
    const k = G.key0; if (k && !s.key && this.w.uw && k.c.distanceTo(G.p.cam.position) < 40 && Math.random() < d * 8) { const v = 1.5 + Math.random() * .4; G.sail.fx.add(k.c.x + (Math.random() - .5) * .3, k.c.y + .2, k.c.z + (Math.random() - .5) * .3, 0, v, 0, Math.min(8, -k.c.y / v), .03, .15, 4, 0, 1); }
  }
  /** The gate, if you are standing at it. */
  station(p, use, E) { const D = this.dens.l[3]; if (this.s.gate || p.p.distanceTo(D.gp) > 3.4) return null; if (!this.s.key) return { txt: 'Locked. Cold iron, thick as your wrist.', sub: 'The three captains would know where the key went.' }; if (use) this.tell('gate'); return { txt: `${E}Unlock the gate`, act: 'Unlock' }; }
}
