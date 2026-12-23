// Liar's dice across a tavern table. Five dice each, ones are anything, and she is very hard to read.
const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
const DOT = { 1: [5], 2: [1, 9], 3: [1, 5, 9], 4: [1, 3, 7, 9], 5: [1, 3, 5, 7, 9], 6: [1, 3, 4, 6, 7, 9] }, WORD = ['', 'ones', 'twos', 'threes', 'fours', 'fives', 'sixes'], NUM = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'], STAKES = [50, 200, 600];
const die = (n, hide) => { const e = el('span', 'die' + (hide ? ' hid' : '')); if (!hide) for (let i = 1; i < 10; i++) e.append(el('i', DOT[n].includes(i) ? 'on' : '')); return e; }, roll = n => Array.from({ length: n }, () => 1 + Math.random() * 6 | 0).sort(), count = (l, f) => l.filter(d => d === f || d === 1).length;
/** Chance that at least k of n hidden dice help. */
const odds = (n, k) => { if (k <= 0) return 1; let s = 0, c = 1; for (let i = 0; i <= n; i++) { if (i >= k) s += c * (1 / 3) ** i * (2 / 3) ** (n - i); c = c * (n - i) / (i + 1); } return s; };
const higher = (a, b) => !b || a[0] > b[0] || a[0] === b[0] && a[1] > b[1];
/** What she says next: a bid, or null for "liar". */
export function think(mine, yours, bid) {
  const all = mine.length + yours, P = (n, f) => odds(yours, n - count(mine, f)); let best = null, bs = -9, bp = 0; for (let f = 2; f < 7; f++) for (let n = 1; n <= all; n++) { if (!higher([n, f], bid)) continue; const p = P(n, f), s = p + n * .03 + Math.random() * .16; if (s > bs) { bs = s; bp = p; best = [n, f]; } if (n > (bid?.[0] || 0) + 2) break; }
  return bid && (!best || 1 - P(...bid) > bp + (Math.random() - .5) * .12) ? null : best;
}
export function dice(G) {
  const H = G.hud, s = G.s, done = () => { H.onClose(); G.save(); }, name = 'Quiet Isolde'; let st = 0, me = [], her = [], a = 5, b = 5, bid = null, turn = 0, note = '', show = false, pick = [1, 2], end = '', wait = false;
  const deal = first => { me = roll(a); her = roll(b); bid = null; show = false; turn = first; pick = [1, 2]; s.play('coin2', .5, .8); if (turn) hers(); };
  const settle = (who) => { show = true; const n = count(me, bid[1]) + count(her, bid[1]), real = n >= bid[0], loser = real ? 1 - who : who; note = `There ${n === 1 ? 'is' : 'are'} ${NUM[n]} of them. ${real ? 'The bid was good.' : 'The bid was a lie.'} ${loser ? 'She loses a die.' : 'You lose a die.'}`; s.play('step_wood1', .8); if (loser) b--; else a--; wait = true; if (!a || !b) { end = a ? 'won' : 'lost'; if (a) { G.bank += st * 2; G.log.add('dice'); s.play('deposit', .8); } } else wait = loser ? 1 : 2; draw(); };
  const hers = () => { const q = think(her, a, bid); if (!q) { note = `${name}: Liar.`; settle(0); return; } bid = q; note = `${name}: ${NUM[q[0]]} ${WORD[q[1]]}.`; turn = 0; pick = q[1] < 6 ? [q[0], q[1] + 1] : [Math.min(a + b, q[0] + 1), 2]; draw(); };
  const row = (t, l, hide) => { const r = el('div', 'dice'); r.append(el('b', '', t), ...l.map(n => die(n, hide))); return r; };
  const draw = () => {
    if (!st) { H.overlay(el('h2', '', name), el('p', 'lead', "Liar's dice. Five each, under a cup. Say how many of one number there are between us. Ones count as anything. Go higher, or call me a liar."), ...STAKES.map(n => H.btn(G.bank < n ? `${n} gold, which you do not have` : `Play for ${n} gold`, () => { if (G.bank < n) return; G.bank -= n; st = n; s.play('coin0', .8); deal(0); draw(); }, true)), H.btn('Not tonight', done)); return; }
    const top = el('p', 'lead', note || 'You start. Look at your dice and say something you can live with.'), rows = [row(name, her, !show), row('You', me)]; if (end) { H.overlay(el('h2', '', end === 'won' ? `You win ${st * 2} gold` : 'She takes it'), top, ...rows, el('p', 'note', end === 'won' ? `${name}: Hm.` : `${name}: You blink before you lie.`), H.btn('Again', () => { end = ''; st = 0; a = b = 5; note = ''; draw(); }, true), H.btn('Leave the table', done)); return; }
    if (wait) { H.overlay(el('h2', '', "Liar's dice"), top, ...rows, H.btn('Next round', () => { const w = wait; wait = false; note = ''; deal(w === 1 ? 1 : 0); if (!turn) draw(); }, true)); return; }
    const all = a + b, ok = higher(pick, bid), step = (i, v) => { pick[i] = i ? (pick[1] - 2 + v + 5) % 5 + 2 : Math.min(all, Math.max(1, pick[0] + v)); draw(); }, sp = i => { const r = el('span', 'step'); r.append(H.btn('−', () => step(i, -1)), el('b', '', i ? WORD[pick[1]] : NUM[pick[0]]), H.btn('+', () => step(i, 1))); return r; }, say = el('div', 'dice say'); say.append(el('b', '', 'Your bid'), sp(0), sp(1));
    H.overlay(el('h2', '', "Liar's dice"), top, ...rows, say, H.btn(ok ? `Say "${NUM[pick[0]]} ${WORD[pick[1]]}"` : `Go higher than ${NUM[bid[0]]} ${WORD[bid[1]]}`, () => { if (!higher(pick, bid)) return; bid = [...pick]; turn = 1; hers(); }, true), ...(bid ? [H.btn('Call her a liar', () => settle(1), true)] : []), el('p', 'note', `${all} dice on the table, ${st * 2} gold in the middle.`));
  };
  draw();
}
