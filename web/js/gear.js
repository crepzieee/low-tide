// What is on you: the bar of eight at the bottom, the bag behind it, your clothes, and the man at home who buys what you bring back.
import * as T from 'three';
import { DAY } from './world.js';
import { ARMS, KIT, AMMO } from './arms.js';
import { MATS, CARRY } from './build.js';
import { SACKS } from './open.js';
import { Person } from './people.js';
/** Order of the little pictures in a/icons.webp, eight to a row. */
const PICS = ['rust', 'cutlass', 'sabre', 'axe', 'bow', 'pistol', 'blunder', 'musket', 'trident', 'tide', 'food', 'lamp', 'sextant', 'coins', 'goblet', 'ingots', 'idol', 'pearl', 'crown', 'chest', 'sack', 'ball', 'arrow', 's', 'hat', 'band', 'mango', 'w', 'chart', 'f', 'hand', 'none', 'scimitar', 'rapier', 'great', 'frost', 'venom', 'ember', 'none', 'none', 'katana', 'anchor', 'harpoon', 'knife', 'pot', 'cross', 'double', 'duck', 'nock', 'mortar', 'bomb', 'plate', 'strap', 'stone', 'boots', 'flask', 'rod', 'fish', 'tooth', 'horn', 'talon', 'beak', 'fang', 'finger'], ROWS = 8;
/** price, name, words, whose body, colour of the coat (or 0), 1 gold trim 2 plain 3 striped 4 haunted */
export const FITS = {
  captain: [0, "Captain's red coat", 'What you washed ashore in. Still turns heads.', 'captain', 0, 0],
  stripes: [200, "Deckhand's stripes", 'Smells of tar. Nobody shoots the deckhand first.', 'gunner', [.55, .53, .47], 3],
  vest: [250, 'Tavern vest', 'Rolled sleeves and a yellow sash, for people who win at cards.', 'cook', [.62, .57, .44], 2],
  hood: [350, 'Storm coat', 'Lined, hooded and older than the man who sold it.', 'bosun', [.17, .10, .05], 2],
  leather: [450, "Smuggler's leather", 'Quiet in the dark, warm in the rigging.', 'mate', [.17, .035, .02], 2],
  green: [600, "Merchant's green", 'You look like you own three warehouses.', 'trader', [.012, .10, .04], 2],
  navy: [1200, "Admiral's blue", 'Taken off an admiral. He was done with it.', 'captain', [.012, .035, .15], 1],
  black: [1800, 'The black coat', 'Black wool, gold thread. Skeletons cross the beach to avoid it.', 'captain', [.012, .012, .015], 1],
  ghost: [4000, "Dead man's coat", 'Cut from a drowned sail. It glows, and nobody knows how to stop it.', 'captain', [.02, .20, .11], 4] };
export const GOODS = { coins: 'coins', goblet: 'goblet', ingots: 'ingots', idol: 'idol', pearl: 'pearl', sextant: 'sextant', crown: 'crown', fish: 'fish' }; const FK = Object.keys(FITS), WANT = [['goblet', 'goblets'], ['idol', 'idols'], ['pearl', 'pearls'], ['chest', 'chests'], ['ingots', 'gold ingots'], ['sextant', 'sextants'], ['coins', 'loose doubloons']], SCRAP = { w: 2, s: 2, f: 3, r: 5 }, SPARE = { rust: 15, trident: 600, tide: 1600, great: 900, frost: 1500, venom: 1400, ember: 3500 };
const TOOLS = { food: ['Fruit', 'Heals you, and you do not tire for three minutes.'], lamp: ['Lantern', 'For caves, wrecks and the night.'], chart: ['Chart', 'Every island, every boss, and where you are.'] };
const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
export const icon = (k, c = '') => { const i = Math.max(0, PICS.indexOf(k)), e = el('i', 'ic ' + c); e.style.backgroundPosition = `${(i % 8) / 7 * 100}% ${(i / 8 | 0) / (ROWS - 1) * 100}%`; return e; };
const figure = (k, c = '') => { const i = FK.indexOf(k), e = el('i', 'fig ' + c); e.style.backgroundPosition = `${i / (FK.length - 1) * 100}% 0`; return e; };
/** Dresses one of the people: clothes are a body, a colour and a trim. */
export function dress(p, k) { const F = FITS[k] || FITS.captain; if (p.outfit) return p.outfit(k, F[4], F[5]); p.set('uCoat', new T.Vector4(...(F[4] || [0, 0, 0]), F[5])); p.set('uGhost', F[5] === 4 ? .45 : 0); }

export class Gear {
  constructor(game) { Object.assign(this, { G: game, A: game.arms, O: game.sail, hud: game.hud, bar: Array(8).fill(''), own: ['captain'], kit: new Set(), on: 'captain', worn: false }); game.gear = this; this.slots = [...Array(8)].map((_, i) => { const b = el('button', 'slot'), n = el('span', 'n', i + 1), c = el('span', 'c'); b.type = 'button'; b.append(n, el('i'), c); b.addEventListener('pointerdown', e => { e.preventDefault(); this.G.i.hits['n' + (i + 1)] = 1; }); this.hud.n.bar8.append(b); return { b, c, k: null }; }); }
  // ---- the bar ----
  load(s) { this.kit = new Set((s?.kit || []).filter(k => KIT[k])); const h = this.A.have, ok = k => k && (h.includes(k) || TOOLS[k]); this.bar = Array(8).fill(''); if (Array.isArray(s?.bar)) s.bar.slice(0, 8).forEach((k, i) => { if (ok(k) && !this.bar.includes(k)) this.bar[i] = k; }); else { h.slice(0, 5).forEach((k, i) => { this.bar[i] = k; }); this.bar[5] = 'food'; this.bar[6] = 'lamp'; this.bar[7] = 'chart'; } if (!this.bar.some(k => ARMS[k])) this.put(this.A.held); this.own = ['captain', ...(s?.fits || []).filter(k => FITS[k] && k !== 'captain')]; this.worn = !!s?.fit; this.wear(this.own.includes(s?.fit) ? s.fit : 'captain', true); }
  dump() { return { kit: [...this.kit], bar: [...this.bar], fits: [...this.own], fit: this.worn ? this.on : '' }; }
  /** A new weapon takes the first free place, if there is one. */
  put(k) { if (this.bar.includes(k)) return; const i = this.bar.indexOf(''); if (i >= 0) this.bar[i] = k; }
  /** Puts `k` at place `i`. Whatever was there goes where `k` came from. */
  set(i, k) { const j = this.bar.indexOf(k); if (j >= 0) this.bar[j] = this.bar[i]; this.bar[i] = k; }
  get blades() { const l = this.bar.filter(k => ARMS[k]); return l.length ? l : this.A.have; }
  keys(i) {
    for (let n = 0; n < 8; n++) if (i.take('n' + (n + 1))) { const k = this.bar[n]; if (!k) this.G.say('empty', this.G.i.touch ? 'Nothing there yet. Open your bag to fill the bar.' : 'Nothing there yet. Tab opens your bag, drag things onto the bar.'); else if (ARMS[k]) { if (this.A.free) this.A.pick(k); } else if (k === 'food') this.O.craft.larder.eat(); else i.hits[k] = 1; }
  }
  count(k) { const A = this.A, a = ARMS[k]; return k === 'food' ? this.O.craft.mats.r : a?.ammo ? A.ammo[a.ammo] + (A.full[k] ? A.left[k] || 1 : 0) : ''; }
  /** Every frame, but the page only changes when something did. */
  show() { const A = this.A, L = this.G.p.lampOn; this.slots.forEach((s, i) => { const k = this.bar[i], n = String(k ? this.count(k) : ''), on = !!k && (k === A.held && A.out || k === 'lamp' && L); if (s.k !== k) { s.k = k; s.b.replaceChild(k ? icon(k) : el('i'), s.b.children[1]); s.b.classList.toggle('void', !k); } if (s.t !== n) { s.t = n; s.c.textContent = n; s.b.classList.toggle('out', n === '0'); } if (s.on !== on) { s.on = on; s.b.classList.toggle('on', on); } }); }
  // ---- clothes ----
  wear(k, quiet) { this.on = k; if (!quiet) { this.worn = true; this.G.s.play('swing', .3, .6); this.G.save(); } dress(this.A.h, k); if (this.O.me) { this.O.me.gone(); this.O.me = null; } }
  /** You, as seen from behind the wheel. */
  body() { const p = new Person(this.G.w.cast, FITS[this.on][3], { far: 14 }); dress(p, this.on); return p; }
  get wire() { return this.worn ? FK.indexOf(this.on) + 1 : 0; }
  static mate(cast, n, base) { const k = FK[n - 1], p = new Person(cast, k ? FITS[k][3] : base, { far: 14 }); if (k) dress(p, k); return p; }
  // ---- selling ----
  get want() { return WANT[Math.floor(this.O.clock / DAY) % WANT.length]; }
  worth(l) { const k = l.isChest ? 'chest' : l.kind; return Math.round(l.gold * this.G.more.band.cut * (this.want[0] === k ? 1.5 : 1) * (1 + (this.O.town?.bonus || 0))); }
  spare(k) { return SPARE[k] ?? Math.round(ARMS[k].price * .4); }
  paid(n) { this.G.bank += n; this.G.s.play('deposit', .7); this.G.save(); }
  sellLoot(l) { const G = this.G, n = l.reduce((a, q) => a + this.worth(q), 0); G.bag = G.bag.filter(q => !l.includes(q)); G.p.kg = G.weight(); G.crew?.act('gold', n); G.log.add('sold', n); this.paid(n); }
  sellArm(k) { const A = this.A; A.have = A.have.filter(n => n !== k); this.bar = this.bar.map(n => n === k ? '' : n); if (A.full[k]) { A.full[k] = false; const m = ARMS[k].ammo; A.ammo[m] = Math.min(A.top(m), A.ammo[m] + 1); } if (A.held === k) { A.held = this.blades[0]; A.draw(); } if (!this.bar.some(n => ARMS[n])) this.put(A.held); this.paid(this.spare(k)); }
  groups() { const m = new Map(); for (const l of this.G.bag) { const k = `${l.name}|${this.worth(l)}`; if (!m.has(k)) m.set(k, []); m.get(k).push(l); } return [...m.values()]; }
  /** Pell's counter. */
  trade(page = 'sell') {
    const G = this.G, H = this.hud, A = this.A, M = this.O.craft.mats, C = G.cargo, B = (t, f, off) => { const b = H.btn(t, f); if (off) b.disabled = true; return b; }, row = (pic, n, t, b) => { const r = el('div', 'ware pic'), d = el('div'); d.append(el('b', '', n), el('span', '', t)); r.append(pic, d, b); return r; }, again = () => this.trade(page), top = H.n.menu.hidden ? 0 : H.n.menu.scrollTop;
    const tabs = el('div', 'tabs'); for (const [k, n] of [['sell', 'Sell'], ['fits', 'Clothes'], ['sacks', 'Sacks']]) { const b = H.btn(n, () => { page = k; this.trade(k); }); b.classList.toggle('here', k === page); tabs.append(b); } const l = [];
    if (page === 'sell') {
      const ship = C.gold && G.docked(), sum = G.bag.reduce((a, q) => a + this.worth(q), 0) + (ship ? C.gold : 0); if (sum) l.push(H.btn(`Sell all the treasure for ${sum} gold`, () => { if (G.bag.length) this.sellLoot([...G.bag]); if (ship) this.hold(); again(); }, true)); else l.push(el('p', 'note', C.gold ? `There is ${C.gold} gold on your ship. Bring her to the pier and I will take that too.` : 'No treasure on you. Chests, goblets, idols, pearls: bring me anything that shines.'));
      for (const g of this.groups()) { const v = this.worth(g[0]), hot = v > g[0].gold; l.push(row(icon(g[0].isChest ? 'chest' : GOODS[g[0].kind] || 'sack'), g.length > 1 ? `${g.length} × ${g[0].name}` : g[0].name, `${hot ? 'Wanted today. ' : ''}${g[0].kg} kg${g.length > 1 ? ' each' : ''}.`, B(`Sell for ${v}`, () => { this.sellLoot([g[0]]); again(); }))); }
      { const K = this.O.cabin, n = K.trunk.reduce((a, q) => a + this.worth(q), 0); if (n && G.docked()) l.push(row(icon('chest'), 'Your cabin chest', `${K.trunk.length} treasures, sold together.`, B(`Sell for ${n}`, () => { K.trunk = []; G.crew?.act('trunk', 'sold'); K.hinge(0); G.crew?.act('gold', n); G.log.add('sold', n); this.paid(n); again(); }))); }
      if (ship) l.push(row(icon('sack'), "Your ship's pile", 'Everything stacked at the mast. My lads carry it up.', B(`Sell for ${C.gold}`, () => { this.hold(); again(); })));
      const x = []; for (const [k, v] of Object.entries(SCRAP)) if (M[k]) { const n = k === 'r' ? 1 : Math.min(10, M[k]); x.push(row(icon(k === 'r' ? 'food' : k), `${n} ${MATS[k]}`, `You have ${M[k]}.`, B(`Sell for ${n * v}`, () => { M[k] -= n; this.paid(n * v); again(); }))); } for (const k of A.have) if (A.have.length > 1) x.push(row(icon(k), ARMS[k].name, k === A.held ? 'The one in your hand.' : 'Second-hand price.', B(`Sell for ${this.spare(k)}`, () => { this.sellArm(k); again(); }))); if (x.length) l.push(el('h3', '', 'Supplies and old weapons'), ...x);
    } else if (page === 'sacks') { const have = this.O.own.sack | 0; l.push(...SACKS.map(([c, n, t, kg], i) => row(icon('sack'), `${n}, ${kg} kg`, t, B(i === have ? 'On your back' : i < have ? 'Outgrown' : `${c} gold`, () => { this.O.buy('sack:' + i); again(); }, i <= have || G.bank < c)))); } else l.push(...FK.map(k => { const [c, n, t] = FITS[k], mine = this.own.includes(k); return row(figure(k, 'sm'), n, t, B(this.on === k ? 'Wearing it' : mine ? 'Put it on' : `${c} gold`, () => { if (!mine) { if (G.bank < c) return; G.bank -= c; this.own.push(k); G.s.play('deposit', .7); } this.wear(k); again(); }, this.on === k || !mine && G.bank < c)); }));
    H.overlay(el('h2', '', 'Pell'), el('p', 'lead', page === 'sacks' ? 'More room, more gold, fewer trips. A sack pays for itself.' : page === 'sell' ? `I buy anything. Today I pay half again for ${this.want[1]}.` : 'Dead men leave good coats. You will see yours when you take the wheel.'), el('p', 'gold', `${G.bank} gold in your purse`), tabs, ...l, H.btn('Back to it', () => H.onClose(), true)); H.n.menu.scrollTop = top;
  }
  hold() { const G = this.G, n = Math.round(G.cargo.gold * G.more.band.cut); if (!n) return; G.crew?.act('unload'); G.cargo = { gold: 0, n: 0 }; this.O.heap(); G.log.add('sold', n); this.paid(n); }
  // ---- the bag ----
  info(k) { const a = ARMS[k]; if (a) return [a.name, `${a.text} ${a.dmg >= 4 ? 'Hits like a cannon' : a.dmg >= 2.5 ? 'Hits hard' : a.dmg >= 1.5 ? 'Hits well' : 'Hits lightly'}${a.pellets ? ', up close' : ''}.`]; return TOOLS[k]; }
  inv() {
    const G = this.G, H = this.hud, A = this.A, M = this.O.craft.mats, touch = G.i.touch; let sel = null, drag = null; const done = () => { removeEventListener('keydown', key); removeEventListener('pointermove', move); removeEventListener('pointerup', up); removeEventListener('pointercancel', up); drag?.g?.remove(); H.onClose(); G.save(); };
    const key = e => { if (H.n.menu.hidden || !H.n.menu.querySelector('.inv')) { removeEventListener('keydown', key); return; } if (['Tab', 'KeyI', 'Escape'].includes(e.code)) { e.preventDefault(); if (!e.repeat) done(); return; } const m = /^Digit([1-8])$/.exec(e.code); if (m && sel?.t === 'bar') { this.set(m[1] - 1, sel.k); G.s.play('step_wood3', .3, 1.7); draw(); } };
    const slotAt = e => document.elementsFromPoint(e.clientX, e.clientY).find(q => q.dataset?.slot)?.dataset.slot, move = e => { if (!drag) return; if (!drag.g) { if (Math.hypot(e.clientX - drag.x, e.clientY - drag.y) < 7) return; drag.g = icon(drag.k, 'ghost'); document.body.append(drag.g); } drag.g.style.transform = `translate(${e.clientX}px,${e.clientY}px) translate(-50%,-50%)`; }, up = e => { if (!drag) return; const q = drag; drag = null; if (!q.g) return; q.g.remove(); if (e.type === 'pointercancel') return; const s = slotAt(e); if (s != null) this.set(+s, q.k); else if (q.from != null) this.bar[q.from] = ''; else return; G.s.play('step_wood3', .3, 1.7); draw(); };
    addEventListener('keydown', key); addEventListener('pointermove', move); addEventListener('pointerup', up); addEventListener('pointercancel', up);
    const tile = (k, pic, n, s, from) => { const b = el('button', 'tile'); b.type = 'button'; b.append(pic); if (n !== '' && n != null) b.append(el('span', 'c', n)); b.setAttribute('aria-label', s.n); if (sel && sel.id === s.id) b.classList.add('sel'); const go = () => { sel = s; draw(); }; b.addEventListener('pointerdown', e => { e.preventDefault(); if (s.t === 'bar') { if (b.hasPointerCapture?.(e.pointerId)) b.releasePointerCapture(e.pointerId); drag = { k, x: e.clientX, y: e.clientY, from }; } sel = s; paint(b); }); b.addEventListener('keydown', e => { if (e.code === 'Enter' || e.code === 'Space') { e.preventDefault(); go(); } }); return b; };
    const box = el('div', 'inv'), side = el('div', 'side'), grid = el('div', 'goods'), bar = el('div', 'bar8'); box.append(side, grid); const A2 = (t, f) => { const b = H.btn(t, f); return b; };
    const paint = b => { for (const q of box.querySelectorAll('.sel')) q.classList.remove('sel'); for (const q of bar.querySelectorAll('.sel')) q.classList.remove('sel'); b?.classList.add('sel'); tell(); };
    const tell = () => {
      side.replaceChildren(figure(this.on)); const d = el('div', 'tell'); side.append(d); if (!sel) { d.append(el('b', '', 'Your bag'), el('p', '', touch ? 'Drag things onto the bar below, or tap one to see what it is.' : 'Drag things onto the bar below, or pick one and press 1 to 8. Drag off the bar to clear a place.')); return; }
      d.append(el('b', '', sel.n), el('p', '', sel.p)); if (sel.t === 'bar') { const i = this.bar.indexOf(sel.k); if (i < 0) d.append(A2('Put on the bar', () => { const e = this.bar.indexOf(''); this.set(e < 0 ? 0 : e, sel.k); draw(); })); if (ARMS[sel.k]) d.append(A2('Hold it', () => { const k = sel.k; done(); A.out = false; A.pick(k); })); else if (sel.k === 'food' && M.r) d.append(A2('Eat one', () => { this.O.craft.larder.eat(); draw(); })); } else if (sel.t === 'loot') d.append(A2('Drop it', () => { G.drop(sel.l); sel = null; draw(); })); else if (sel.t === 'fit' && this.on !== sel.k) d.append(A2('Put it on', () => { this.wear(sel.k); draw(); }));
    };
    const draw = () => {
      const sec = (t, l, note) => { if (!l.length) return []; const g = el('div', 'tiles'); g.append(...l); const h = el('h3', '', t); if (note) h.append(el('span', '', note)); return [h, g]; }, thing = (k, from) => { const [n, p] = this.info(k); return tile(k, icon(k), this.count(k), { t: 'bar', id: k, k, n, p }, from); };
      grid.replaceChildren(...sec('Weapons and tools', [...A.have, ...Object.keys(TOOLS)].map(k => thing(k))), ...sec('Treasure', G.bag.map(l => tile('', icon(l.isChest ? 'chest' : GOODS[l.kind] || 'sack'), l.gold, { t: 'loot', id: 'l' + l.id, l, n: l.name, p: `${l.gold} gold, ${l.kg} kg. Stack it on your ship, or sell it to Pell at home.` })), `${Math.round(G.weight())} of ${G.p.cap} kg`), ...sec('Supplies', [...['w', 's', 'f'].filter(k => M[k]).map(k => tile('', icon(k), M[k], { t: 'mat', id: k, n: MATS[k][0].toUpperCase() + MATS[k].slice(1), p: `${M[k]} of ${CARRY[k]}. For building: press B, or sell it to Pell.` })), ...Object.entries(AMMO).filter(([k]) => A.ammo[k]).map(([k, [n, , , top]]) => tile('', icon(k), A.ammo[k], { t: 'mat', id: k, n: n[0].toUpperCase() + n.slice(1), p: `${A.ammo[k]} of ${top}. Hagan sells more.` }))]), ...sec('Clothes', this.own.map(k => { const b = tile('', figure(k, 'sm'), '', { t: 'fit', id: 'f' + k, k, n: FITS[k][1], p: FITS[k][2] }); b.classList.toggle('worn', this.on === k); return b; })));
      if (sel?.t === 'loot' && !G.bag.includes(sel.l)) sel = null; bar.replaceChildren(...this.bar.map((k, i) => { const b = k ? thing(k, i) : el('button', 'tile'); b.classList.add('slot'); b.type = 'button'; if (!k) { b.append(el('i')); b.classList.add('void'); b.addEventListener('pointerdown', () => { if (sel?.t === 'bar') { this.set(i, sel.k); draw(); } }); } b.dataset.slot = i; b.append(el('span', 'n', i + 1)); return b; })); tell();
    };
    draw(); const foot = el('div', 'foot'); foot.append(bar, H.btn('Back to it', done, true)); H.overlay(box, foot); H.n.menu.firstChild.classList.add('wide', 'invcol');
  }
}
