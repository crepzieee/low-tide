// Everything 1.2 brought: powers, the law, deck fights, taken ships, cursed things, the navy's fort and a crew with opinions. Kept in one place so the rest of the game talks to one name.
import { Powers, POWERS } from './powers.js';
import { Law } from './law.js';
import { Boarding } from './deck.js';
import { Fleet } from './fleet.js';
import { Curse } from './curse.js';
import { Heist } from './heist.js';
import { Band } from './band.js';
import { HomeRaid } from './homeraid.js';
import { Magic } from './magic.js';
import { Fair } from './fair.js';
import { Angler } from './angler.js';
import { Saurs } from './saurs.js';
import { Deep } from './deep.js';
import { Aqua } from './aqua.js';
const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
export class More {
  constructor(G) {
    this.G = G; G.more = this; this.powers = new Powers(G); this.magic = new Magic(G); this.law = new Law(G); this.deck = new Boarding(G); this.fleet = new Fleet(G); this.band = new Band(G); this.curse = new Curse(G); this.heist = new Heist(G); this.home = new HomeRaid(G); this.fair = new Fair(G); this.rod = new Angler(G); this.saurs = new Saurs(G); this.deep = new Deep(G); this.aqua = new Aqua(G);
    const n = G.hud.n, W = this.we = el('div'), P = this.pe = el('div'); W.id = 'want'; P.id = 'pows'; n.play.append(W, P); this.rows = Object.entries(POWERS).map(([k, D]) => { const r = el('button', 'pw ' + k), c = el('i'); r.type = 'button'; r.append(c, el('b', '', D.key), el('span', '', D.name)); r.addEventListener('pointerdown', e => { e.preventDefault(); G.i.hits[k] = 1; }); P.append(r); r.hidden = true; return { k, r, c, D }; });
  }
  get guest() { return this.G.arms.guest; }
  load(s, at) { this.law.load(s?.law); this.powers.load(s?.pow); this.magic.load(s?.mg); this.aqua.load(s?.king); this.fleet.park(); this.band.load(s?.band); this.curse.load(s?.curse); this.heist.load(s?.heist); this.home.load(s?.home); this.fair.load(s?.fair); this.rod.load(s?.fish); this.saurs.load(s?.saur); this.deep.load(s?.deep); this.deck.clear(this.deck.own); this.deck.clear(this.deck.foe); void at; }
  dump() { const o = this.G.saved?.sea; return this.guest ? { ...(o || {}), king: this.aqua.dump(), pow: this.powers.dump(), mg: this.magic.dump(), fair: this.fair.dump(), fish: this.rod.dump(), saur: { ...this.saurs.dump(), b: o?.saur?.b || [0, 0, 0] } } : { king: this.aqua.dump(), saur: this.saurs.dump(), deep: this.deep.dump(), fair: this.fair.dump(), fish: this.rod.dump(), mg: this.magic.dump(), law: this.law.dump(), pow: this.powers.dump(), band: this.band.dump(), curse: this.curse.dump(), heist: this.heist.dump(), home: this.home.dump() }; }
  // ---- for the others on the ship ----
  state() { const L = this.law, C = this.curse; return { l: [Math.round(L.h * 100) / 100, L.nem.n, L.nem.dead], c: C.on || 0, q: C.site ? [C.site.k, Math.round(C.site.x), Math.round(C.site.z)] : 0, h: this.heist.state(), b: this.band.state(), a: this.fleet.state(), r: this.home.state(), p: this.fair.state(), d: this.saurs.state(), m: this.deep.state() }; }
  hear(x) { if (!x) return; const L = this.law, C = this.curse; if (Array.isArray(x.l)) { L.h = Math.max(0, Math.min(5, +x.l[0] || 0)); L.nem.n = x.l[1] | 0; if (L.nem.dead !== (x.l[2] | 0) || L.tn !== L.nem.n) { L.nem.dead = x.l[2] | 0; L.tn = L.nem.n; L.tune(); } } C.on = typeof x.c === 'string' && C.known(x.c) ? x.c : null; C.site = Array.isArray(x.q) && C.known(x.q[0]) ? { k: x.q[0], x: +x.q[1] || 0, z: +x.q[2] || 0 } : null; this.heist.hear(x.h); this.band.hear(x.b); this.fleet.hear(x.a); this.home.hear(x.r); this.fair.hear(x.p); this.saurs.hear(x.d); this.deep.hear(x.m); }
  sync() { /* the state goes out twenty times a second, so there is nothing to send */ }
  play(k, a, M) { if (k === 'pw') { this.powers.play(String(a[0]), a.slice(1), M?.id ?? 0); return true; } if (k === 'yank') { if (!this.guest) this.powers.yank(a[0], M?.id ?? 0); return false; } if (k === 'horn') { const m = !this.guest && this.G.arms.F.marks().find(m => m[0] === M?.id); if (m) this.fleet.call(m[1], m[2] || m[3]); return false; } if (k === 'relic') this.curse.play(a); else if (k === 'heist') this.heist.play(a, M); else if (k === 'band') this.band.play(a); else if (k === 'saur') this.saurs.play(a); else if (k === 'deep') this.deep.play(a); else if (k === 'fair') return this.fair.play(a[0], a.slice(1)); return false; }
  // ---- what the rest of the game asks ----
  station(use, E, H, down, d) { return this.saurs.station(use, E) || this.fair.station(use, E) || this.curse.station(use, E) || this.heist.station(use, E, H, down, d); }
  marks() { return [...this.band.marks(), ...this.curse.marks(), ...this.heist.marks(), ...this.home.marks(), ...this.saurs.marks(), ...this.deep.marks()]; }
  line() { return this.deep.line() || this.saurs.line() || this.fair.line() || this.home.line() || this.heist.line() || this.curse.line(); }
  noise(q, r) { if (this.guest) return; this.heist.noise(q, r); }
  died(why) { const G = this.G; this.saurs.died(); if (this.guest) return; this.home.died(); this.law.lost(); if (this.curse.on && !(G.crew?.on)) this.curse.end('lost'); const g = G.sail.ghost, navy = g.on && g.role > 3 && g.p.distanceTo(G.p.p) < 160, fort = this.heist.awake && G.p.p.distanceTo(this.heist.c) < 90; if (navy || fort) this.band.capture(navy ? 'You went down and the navy helped itself.' : 'They came looking for you when you did not come back.'); void why; }
  sunk() { if (this.guest) return; const g = this.G.sail.ghost; if (g.on && g.role > 3) { this.law.lost(); this.band.capture('The navy pulled one of yours out of the water.'); } }
  tick(d) { this.powers.tick(d); this.magic.tick(d); this.aqua.tick(d); this.law.tick(d); this.deck.tick(d); this.curse.tick(d); this.heist.tick(d); this.home.tick(d); this.fair.tick(d); this.rod.tick(d); this.saurs.tick(d); this.deep.tick(d); this.show(); }
  after(d) { this.band.tick(d); this.curse.draw(d); this.deep.draw(d); }
  draw() { this.powers.draw(); this.rod.draw(); }
  /** Skulls top right, powers down the side. The page is only touched when something changed. */
  show() {
    const L = this.law.level, g = this.G.i.touch; if (L !== this.sl) { this.sl = L; this.we.replaceChildren(...(L ? [el('span', '', 'Wanted'), ...Array.from({ length: 5 }, (_, i) => el('i', i < L ? 'on' : ''))] : [])); this.we.hidden = !L; }
    let any = false; for (const o of this.rows) { const has = this.powers.has(o.k); any ||= has; if (o.r.hidden === has) o.r.hidden = !has; if (!has) continue; const cd = this.powers.cd[o.k], k = Math.round(100 * (1 - cd / o.D.cd)); if (o.v !== k) { o.v = k; o.c.style.setProperty('--k', k + '%'); o.r.classList.toggle('ready', cd <= 0); } } if (this.pe.hidden === any) this.pe.hidden = !any; void g;
  }
}
