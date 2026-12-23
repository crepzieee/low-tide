// Once in a while somebody robs you back. Raiders land on the beach at home: sometimes you sail into it, sometimes you are too late, and mostly nothing happens at all.
import * as T from 'three';
import { clamp } from './world.js';
import { PLOTS, BONES } from './isles.js';
const V3 = T.Vector3, pick = l => l[Math.random() * l.length | 0], M4 = T.Matrix4;
const BOSSES = ['Black Tom Fury', 'Marrowbone Meg', 'Salt-Eye Quint', 'Half-Penny Voss', 'Ma Culpepper', 'Dirk the Unwashed'];
/** Seconds of play. The rules that keep this from becoming a chore: a long calm after every raid, and nothing at all until you own something worth taking. */
export const RULES = { first: 900, calm: [1500, 2400], again: 420, gold: 600, kills: 6, now: .26, late: .14, skim: .10, cap: 800, lateSkim: .07, lateCap: 500 };
/** Only the feet of the ribs are in the way: anybody can walk between them. */
const ribs = (x, z, r) => { const a = x * BONES.ux + (z - 196) * BONES.uz - BONES.at, s = Math.abs(x * BONES.uz - (z - 196) * BONES.ux), k = a / BONES.S, i = Math.round((k + 14.5) / 2.618); return i >= 0 && i < 12 && Math.abs(k - (i * 2.618 - 14.5)) < .25 + r * .5 && Math.abs(s - (i < 2 || i > 9 ? 3.4 : 4.3) * BONES.S) < .5 + r * .5; };
const HUTS = [[44, 197], [-52, 192], [40, 212]], MID = [-12, 166];
export class HomeRaid {
  constructor(G) {
    Object.assign(this, { G, w: G.w, p: G.p, s: G.s, hud: G.hud }); this.den = this.mkDen(() => this.on, MID, 84); this.den2 = this.mkDen(() => this.loot, null, 40); this.load(null); this.sk = 0;
    // their boats, drawn up on the sand
    const w = this.w, O = G.sail; this.boats = [[14, .5], [22, -.35]].map(([dx, a]) => { const [x, z] = O.shore(O.bayPier[0] - dx, 150, 0, -1, .45), o = w.mesh('b_row', new M4().makeTranslation(x, w.ground(x, z) + .38, z).multiply(new M4().makeRotationY(a)).multiply(new M4().makeRotationZ(.10)), { swap: { plank: 'dry', spar: 'dry', hull: 'dry' }, cast: true }); o.visible = false; return { o, x, z }; }); this.fire = HUTS.map(([x, z]) => { const l = { p: new V3(x, -999, z), c: new V3(1, .42, .10).multiplyScalar(5), y: w.ground(x, z) + 2.6 }; w.lights.push(l); return l; });
  }
  get guest() { return this.G.arms.guest; }
  /** Trouble in the streets: the music stops and people get indoors. */
  get hot() { return !!this.on; }
  load(s) { this.cool = clamp(+s?.cool || RULES.first, 0, 4000); this.n = s?.n | 0; this.on = null; this.owe = clamp(s?.took | 0, 0, RULES.cap); const l = s?.loot; this.loot = l && Number.isFinite(l.x) && Number.isFinite(l.z) && l.g > 0 ? { x: +l.x, z: +l.z, g: Math.min(l.g | 0, 5000), n: String(l.n || 'a beach'), t: 1800, w: 0 } : null; this.smoke = 0; this.far = 0; this.idle = 0; this.away = 0; this.bell = 0; this.indoors(false); }
  dump() { const l = this.loot, r = this.on; return { cool: Math.round(this.cool), n: this.n, took: r ? r.took | 0 : 0, loot: l ? { x: l.x, z: l.z, g: l.g, n: l.n } : null }; }
  state() { const r = this.on, l = this.loot; return [r ? r.w : 0, r ? r.left | 0 : 0, r ? r.took | 0 : 0, r ? r.name : '', Math.round(this.smoke), l ? [Math.round(l.x), Math.round(l.z), l.n, l.g] : 0]; }
  hear(a) {
    if (!Array.isArray(a)) return; const was = !!this.on, wl = this.loot; this.on = a[0] ? { w: a[0] | 0, left: a[1] | 0, took: a[2] | 0, name: String(a[3] || '').slice(0, 40) } : null; this.smoke = clamp(+a[4] || 0, 0, 400); const l = a[5]; this.loot = Array.isArray(l) ? { x: +l[0] || 0, z: +l[1] || 0, n: String(l[2]).slice(0, 40), g: l[3] | 0 } : null;
    if (this.on && !was) this.alarm(); if (!this.on && was) this.indoors(false); if (this.loot && !wl) this.missed(was);
  }
  mkDen(live, mid, R) {
    const E = this; return { D: null, i: 9, awake: true, tall: 40, get asleep() { return false; }, get quiet() { return 0; }, at() { const l = E.loot; return mid || [l?.x || 0, l?.z || 0]; }, has(q) { const [x, z] = this.at(); return !!live() && Math.hypot(q.x - x, q.z - z) < R; }, rouse() {}, fell() {}, reinforce() {},
      clear(x, z, r = .5) { const [a, b] = this.at(); if (!live() || Math.hypot(x - a, z - b) > R - 2) return false; if (!mid) return true; for (const P of Object.values(PLOTS)) if (Math.hypot(x - P.x, z - P.z) < P.r * .92 + r) return false; return !ribs(x, z, r); } };
  }
  /** Would it be fair right now. */
  ready() {
    const G = this.G, O = G.sail, t = G.tale.s, X = G.more; if (G.bank < RULES.gold || t.kills < RULES.kills || t.step < 1 || this.loot || t.raid?.w || O.ghost.on || X.heist.awake || X.curse.on || G.tale.dens.in || O.events.hot) return false; return true;
  }
  big() { const C = this.G.crew; return Math.max(0, (C?.on ? C.size() : 1) - 1); }
  start(warn) {
    this.n++; this.idle = 0; this.on = { w: 1, gap: warn ? 24 : 0, up: 0, left: 0, took: 0, cap: Math.min(RULES.cap, Math.round(this.G.bank * RULES.skim)), name: BOSSES[(this.n + (Math.random() * 3 | 0)) % BOSSES.length], warn }; const O = this.G.sail; O.ghostT = Math.max(O.ghostT, 90); this.away = 0; this.alarm(warn);
  }
  alarm(warn) { const c = this.w.camp; this.hud.big('Raiders', warn ? 'Boats in the bay. They land in under half a minute.' : 'They are in the town, and they are in your purse.'); this.bell = 7; this.s.play('horn', .55, .75); void c; }
  indoors(v) { for (const q of this.G.sail.folk?.l || []) if (q.path || q.hall || q.name === 'Sabine' || q.name === 'Dockhand Pim') q.off = v; for (const b of this.boats || []) b.o.visible = v; if (!v && this.fire) for (const l of this.fire) l.p.y = -999; this.inn = v; }
  spots(n, near) {
    const F = this.G.arms.F, w = this.w, l = []; for (let i = 0; i < 160 && l.length < n; i++) { const b = near ? pick(this.boats) : null, a = Math.random() * 6.28, r = near ? 3 + Math.random() * 9 : 6 + Math.random() * 30, x = (b ? b.x : MID[0]) + Math.cos(a) * r, z = (b ? b.z + 5 : MID[1]) + Math.sin(a) * r, y = w.ground(x, z); if (y < .7 || !F.stand(x, z, y) || !this.den.clear(x, z, .8) || Math.hypot(x - this.p.p.x, z - this.p.p.z) < 9 || l.some(q => Math.hypot(q[0] - x, q[2] - z) < 2)) continue; l.push([x, y, z]); } return l;
  }
  wave(r) {
    const F = this.G.arms.F, big = this.big(), last = r.w === 2, n = (last ? 3 : 4) + big, l = this.spots(n + (last ? 1 : 0), r.warn || last); l.forEach(([x, y, z], i) => { const head = last && !i, k = head ? 'skipper' : i % 4 === 3 ? 'shot' : i % 4 === 2 && this.n > 2 ? 'tarry' : 'tar', f = F.add(k, x, y, z, Math.random() * 6.28, { den: this.den, post: [x, z], rise: 1, home: 1, ...(head ? { name: r.name } : {}) }); if (head) f.hp = f.max = Math.round(f.max * (.72 + .05 * Math.min(4, this.n)) * (1 + .35 * big)); }); r.up = r.w; r.left = l.length; if (last) this.hud.big(r.name, 'Put that one down and the rest forget what they came for.');
  }
  clean(k) { const F = this.G.arms.F; for (const f of F.l) if (f[k] && f.hp > 0) { F.drop(f); f.dead = true; } F.l = F.l.filter(f => !f.dead); }
  calm() { this.cool = RULES.calm[0] + Math.random() * (RULES.calm[1] - RULES.calm[0]); }
  /** They got away with some of it. It is never far, and never gone for good. */
  stolen(g) {
    const G = this.G, w = this.w, c = w.camp, F = G.arms.F; this.calm(); const S = Object.entries(w.sites).filter(([, s]) => !['port', 'reef', 'atoll', 'hole', 'valley'].includes(s.kind)).map(([n, s]) => [n, s, Math.hypot(s.x - c.x, s.z - c.z)]).filter(e => e[2] > 300).sort((a, b) => a[2] - b[2]).slice(0, 7);
    for (let i = 0; i < 60 && S.length; i++) { const [n, s] = pick(S), [x, z] = i < 30 && s.dig ? pick(s.dig) : [s.x + (Math.random() - .5) * s.r, s.z + (Math.random() - .5) * s.r], y = w.ground(x, z); if (y < 1.6 || G.tale.den({ x, y, z }) || !F.stand(x, z, y) || !F.stand(x + 5, z, y) || !F.stand(x, z + 5, y)) continue; this.loot = { x, z, n, g: g + 250, t: 1800, w: 0 }; break; }
    if (!this.loot) { G.bank += g; return; } G.save();
  }
  missed(live) { const l = this.loot; this.hud.big(live ? 'They got away' : 'They came while you were out', `${Math.max(0, l.g - 250)} gold gone. Their fire is burning on ${l.n}. Go and get it.`); this.s.play('groan', .5, .7); }
  lose() { const r = this.on; if (!r) return; this.clean('home'); this.on = null; this.indoors(false); this.smoke = 200; if (r.took > 0) { this.stolen(r.took | 0); if (this.loot) this.missed(true); } else this.calm(); }
  win() { const r = this.on, G = this.G, g = 450 + Math.min(5, this.n) * 90; this.on = null; this.calm(); this.indoors(false); this.smoke = 60; G.bank += r.took | 0; G.arms.F.prize(g, 'Town saved', `${r.took ? `You got your ${r.took | 0} back, and ` : ''}${g} gold they had on them.`); G.log.add('home'); }
  died() { if (this.guest || this.G.crew?.on) return; if (this.on) this.lose(); }
  marks() { const l = [], r = this.loot, p = this.p.p; if (r && Math.hypot(p.x - r.x, p.z - r.z) > 30) l.push([r.x, r.z, 'Your stolen gold', false]); if (this.on && Math.hypot(p.x - MID[0], p.z - MID[1]) > 100) l.push([MID[0], MID[1], 'Raiders at home', true]); return l; }
  line() { const r = this.on, p = this.p.p; if (r && Math.hypot(p.x - MID[0], p.z - MID[1]) < 260) return r.up && r.up !== r.w || this.guest && r.w === 2 && !r.left ? 'Raiders: more on the way' : r.up || this.guest ? `Raiders: ${r.left} left${r.took ? `, ${r.took | 0} gold taken` : ''}` : 'Boats coming in. Get to the beach'; const l = this.loot; return l && l.w && Math.hypot(p.x - l.x, p.z - l.z) < 60 ? 'Take your gold back' : ''; }
  tick(d) {
    const G = this.G; if (G.state === 'title') { if (this.inn) this.indoors(false); return; } this.show(d); if (this.guest) return; if (this.owe) { G.bank += this.owe; this.owe = 0; } const F = G.arms.F, p = this.p.p, M = F.marks(), c = this.w.camp, D = M.length ? Math.min(...M.map(m => Math.hypot(m[1].x - c.x, m[1].z - c.z))) : 1e9; this.cool = Math.max(0, this.cool - d); this.smoke = Math.max(0, this.smoke - d); void p; if (this.loot) this.hunt(d, M);
    if (this.on) return this.fight(d, M, D);
    if (D > 330) { this.far += d; this.idle = 0; return; }
    if (D < 270 && this.far > 45) { this.far = 0; if (this.cool > 0 || !this.ready()) return; const r = Math.random(); if (r < RULES.now) this.start(false); else if (r < RULES.now + RULES.late) { const g = Math.min(RULES.lateCap, Math.round(G.bank * RULES.lateSkim)); G.bank -= g; this.n++; this.smoke = 240; this.stolen(g); if (this.loot) this.missed(false); } else this.cool = RULES.again; return; }
    // stay ashore long enough and they may come anyway, but they ring the bell first
    if (D < 110 && G.state === 'play') { this.idle += d; if (this.idle > 300) { this.idle = 180; if (!this.cool && this.ready() && Math.random() < .14) this.start(true); } }
  }
  fight(d, M, D) {
    const r = this.on, G = this.G, F = G.arms.F; if (r.gap > 0) { r.gap -= d; if (r.gap <= 0 && r.up !== r.w) { this.wave(r); G.save(); } if (r.up !== r.w) return; } else if (r.up !== r.w) this.wave(r);
    const l = F.l.filter(f => f.home && f.hp > 0); r.left = l.length; if (D > 330 && r.w) { this.away += d; if (this.away > 40) this.lose(); return; } this.away = 0;
    // hands in your purse, slowly
    if (l.length && r.took < r.cap && D < 200) { r.tick = (r.tick || 0) + d; if (r.tick > 4) { r.tick = 0; const n = Math.min(r.cap - r.took, Math.ceil(r.cap * .012 * l.length), G.bank); if (n > 0) { r.took += n; G.bank -= n; } } }
    const boss = r.up === 2 && !l.some(f => f.k === 'skipper'); if (boss && l.length) { for (const f of l) f.quit = true; r.run = (r.run || 0) + d; if (r.run > 7) this.clean('home'); } if (l.length) return;
    if (r.w === 1) { r.w = 2; r.gap = 3.5; this.hud.say('Another boat. This one has somebody important in it.'); this.s.play('horn', .5, .6); return; } if (r.gap <= 0) this.win();
  }
  /** The ones who took it, round a fire, not expecting you. */
  hunt(d, M) {
    const l = this.loot, F = this.G.arms.F, D = M.length ? Math.min(...M.map(m => Math.hypot(m[1].x - l.x, m[1].z - l.z))) : 1e9; l.t -= d; if (l.t <= 0 && !l.w) { this.loot = null; return; } const y = this.w.ground(l.x, l.z);
    if (!l.w) { if (D > 75) return; const n = 3 + this.big(); let k = 0; for (let i = 0; i < 60 && k < n; i++) { const a = Math.random() * 6.28, x = l.x + Math.cos(a) * (2.4 + Math.random() * 3), z = l.z + Math.sin(a) * (2.4 + Math.random() * 3), h = this.w.ground(x, z); if (h < .8 || !F.stand(x, z, y)) continue; F.add(k === 2 ? 'shot' : 'tar', x, h, z, a + Math.PI, { den: this.den2, post: [x, z], rise: 1, thief: 1 }); k++; } if (k) l.w = 1; return; }
    if (D > 170) { this.clean('thief'); l.w = 0; return; } if (F.l.some(f => f.thief && f.hp > 0)) return; const g = l.g; this.loot = null; F.prize(g, 'Yours again', `${g} gold. That is a little more than they took.`);
  }
  show(d) {
    const O = this.G.sail, w = this.w, c = this.p.cam.position; if (!!this.on !== !!this.inn) this.indoors(!!this.on); if (this.bell > 0) { const b = this.bell; this.bell -= d; if (Math.floor(b / .9) !== Math.floor(this.bell / .9)) this.s.play('bell', .5, .9); }
    const live = this.on && (this.on.up || this.guest); if (live || this.smoke) { const D = Math.hypot(c.x, c.z - 190); if (D < 900) for (let i = 0; i < 3; i++) { const [x, z] = HUTS[i], y = w.ground(x, z) + 4.7, r = () => (Math.random() - .5) * 3.4; this.fire[i].p.y = live ? this.fire[i].y : -999; if (Math.random() < d * (live ? 7 : 4)) O.fx.add(x + r(), y + .3, z + r(), 1.1, 3.2 + Math.random(), .4, 7, 1.7, 8.5, 1, -.9, live ? 1 : .6, live ? .92 : .6); if (live && D < 160) for (let j = 0; j < 2; j++) if (Math.random() < d * 24) O.fx.add(x + r(), y - .3, z + r(), .3, 1.6 + Math.random() * 1.8, 0, .85, 1.0, .25, 3, -.5, 1, 0); } } else if (this.fire[0].p.y > -900) for (const l of this.fire) l.p.y = -999;
    const l = this.loot; if (l && Math.hypot(c.x - l.x, c.z - l.z) < 700) { const y = w.ground(l.x, l.z); if (Math.random() < d * 3) O.fx.add(l.x, y + .8, l.z, .4, 2.2, .2, 7, .4, 3.6, 1, -.3, .7, .7); if (Math.hypot(c.x - l.x, c.z - l.z) < 120 && Math.random() < d * 34) O.fx.add(l.x + (Math.random() - .5) * .5, y + .1, l.z + (Math.random() - .5) * .5, 0, 1.3 + Math.random(), 0, .6, .34, .06, 3, -.4, .95, 0); }
  }
}
