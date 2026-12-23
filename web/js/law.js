// What robbing ships does to your good name. A price on your head, hunters who come to collect it, and one commodore who takes it personally.
import { clamp } from './world.js';
import { ROLES } from './open.js';
const RANK = ['Nobody', 'A nuisance', 'Wanted', 'Wanted badly', 'Hunted', 'The worst pirate alive'], NAVY = 4, HIM = 5;
const HELLO = { first: 'So you are the one robbing my sea. I expected taller.', ram: 'You put your bow through my cabin last time. I was in the bath.', cannon: 'It took forty men to bail her out. I remember every bucket.', board: 'Last time you came aboard uninvited. This time I have laid a table.', won: 'Again? I had your hat mounted on my wall already.', ran: 'You ran from me. I told everybody that you ran.', dead: 'Did you think drowning would be the end of it? You, of all people?' };
export class Law {
  constructor(G) { Object.assign(this, { G, w: G.w, O: G.sail, hud: G.hud, s: G.s, p: G.p }); this.load(); }
  load(s) { this.h = clamp(+s?.h || 0, 0, 5); this.cool = 0; const n = s?.nem || {}; this.nem = { n: n.n | 0, met: n.met | 0, how: HELLO[n.how] ? n.how : 'first', dead: n.dead | 0 }; this.next = 240; this.shown = -1; this.tune(); }
  dump() { return { h: Math.round(this.h * 100) / 100, nem: { ...this.nem } }; }
  get level() { return Math.floor(this.h + 1e-6); } get guest() { return this.G.arms.guest; }
  title() { return this.nem.dead ? 'The Drowned Commodore' : ['Commodore Thorne', 'Commodore Thorne', 'Admiral Thorne', 'Lord Admiral Thorne'][Math.min(3, this.nem.n)]; }
  /** Every time you beat him he comes back with a better ship. */
  tune() { const R = ROLES[HIM], n = Math.min(this.nem.n, 4), X = this.nem.dead === 1; R.dead = X; R.hull = n < 1 ? 'brig' : 'galleon'; R.S = [1.12, 1.12, 1.2, 1.28, 1.3][n]; R.hit = X ? .10 : [.2, .15, .125, .105, .10][n]; R.top = 12 + n * .8; R.gun = .05 + n * .018; }
  /** You did something. `why` is said out loud when it takes you up a step. */
  raise(n, why) {
    if (this.guest) return; const was = this.level; this.h = clamp(this.h + n, 0, 5); this.cool = 0; const L = this.level; if (L <= was) return; this.O.ghostT = Math.min(this.O.ghostT, 70); setTimeout(() => { if (this.G.state === 'title') return; this.hud.big(RANK[L], why || (L === 1 ? 'There is a poster with your face on it now. It is not a good likeness.' : L < 4 ? 'They put the price up. More of them will come.' : 'Every flag out here is looking for you.')); this.s.play('bell', .7, .7); }, 3200); this.G.more.sync(); if (L >= 3) this.G.log.add('wanted'); this.G.save();
  }
  price() { return this.h < .2 ? 0 : 150 + Math.round(this.h * this.h * 90 / 10) * 10; }
  bribe() { const c = this.price(); if (!c || this.guest || this.G.bank < c) return false; this.G.bank -= c; this.h = Math.max(0, this.level - 1); if (this.h < 1) this.h = 0; this.s.play('deposit', .8); this.hud.say('Silas knows a clerk. The clerk has lost some paper.'); this.G.more.sync(); this.G.save(); return true; }
  /** Who comes next, if it is the law's turn. -1 when it is not. */
  pick() {
    const L = this.level, N = this.nem; if (N.dead === 1 && Math.random() < .3) return HIM; if (N.dead < 2 && (L >= 3 || L >= 2 && N.met < 1) && Math.random() < .5) return HIM; if (L >= 1 && Math.random() < .30 + .14 * L) return NAVY; return -1;
  }
  /** He is alongside. What he says depends on how you left it. */
  words() { const N = this.nem, k = N.dead ? 'dead' : N.met ? N.how : 'first'; N.met++; return HELLO[k]; }
  /** You got the better of him. */
  beaten(how) {
    const N = this.nem, G = this.G; if (this.guest || this.done) return; this.done = true; N.how = how; N.n++; if (N.dead === 1) { N.dead = 2; setTimeout(() => this.hud.big('Thorne is gone', 'Drowned, twice. Even he has limits.'), 2600); G.arms.F.prize(4000, '', 'His medals alone are worth 4000 gold.'); G.log.add('thorne2'); } else if (N.n >= 4) { N.dead = 1; setTimeout(() => this.hud.big('The Commodore is dead', 'He went down saluting himself. The sea is quiet. For now.'), 2600); G.arms.F.prize(5000, '', 'The price on his head was 5000 gold. Nobody expected to pay it.'); G.log.add('thorne'); this.h = 0; } else { setTimeout(() => this.hud.say(`${this.title()}: ${['This is not over. I am writing this down.', 'Enjoy it. I have a bigger ship.', 'You will hang. I have picked the rope.'][N.n - 1] || ''}`), 2600); G.log.add('nemesis'); } this.tune(); G.more.sync(); G.save();
  }
  /** You got away from him. He counts that against you. */
  slipped() { this.nem.how = 'ran'; this.h = clamp(this.h + .25, 0, 5); this.G.save(); }
  /** He got the better of you. */
  lost() { if (this.guest || !(this.O.ghost.on && this.O.ghost.role === HIM)) return; this.nem.how = 'won'; }
  tick(d) {
    const O = this.O, g = O.ghost, b = O.ship; if (this.guest) return; if (g.on && g.role === HIM) { if (this.was !== g.born) { this.was = g.born; this.done = false; this.run = 0; }
        // beaten but afloat, he breaks off. If you are quick you can still catch him
        if (!g.hulk && !g.sinking && g.hp < .30 && !this.nem.dead && this.nem.n < 3 && !this.run && !g.held) { this.run = 1; this.runT = 0; this.hud.say(`${this.title()}: Another day! Turn her about!`); this.s.play('horn', .5, 1.4); } if (this.run === 1) { this.runT += d; if (g.p.distanceTo(b.p) > 300 || this.runT > 60) { this.run = 2; this.beaten('cannon'); g.sinking = 0; g.on = false; O.ghostT = 240; this.hud.say('He got away. He will be back, and he will be worse.'); } } } else this.run = 0;
    const seen = g.on && (g.role === NAVY || g.role === HIM); if (!seen && this.h > 0 && this.G.state === 'play') { this.cool += d; if (this.cool > 60) this.h = Math.max(0, this.h - d / 420); }
  }
}
