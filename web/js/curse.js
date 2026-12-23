// Three things worth a fortune that do not want to be sold. One of them is out there at any time. Carry it home, if what follows it lets you.
import * as T from 'three';
import * as G_ from './glsl.js';
import { clamp, lerp, smooth } from './world.js';
import { DK, QD } from './brig.js';
const V3 = T.Vector3, r2 = v => Math.round(v * 100) / 100, pick = a => a[Math.random() * a.length | 0], NN = 10;
/** Loot name, what it is called, what it pays, what it does, what it says when you lift it. */
export const RELICS = {
  wcrown: { n: 'The Weeping Crown', pay: 6000, big: 'It is crying. So is something under the sand. The dead will follow it all the way home.', line: 'The dead want their crown back' },
  kidol: { n: "The Kraken's Idol", pay: 7500, big: 'It has too many arms, and it is warm. Something very large just turned over in its sleep.', line: 'Something is following your ship' },
  scup: { n: 'The Storm Cup', pay: 6500, big: 'Never empty, never still. The sky has noticed. When your hair stands up, move.', line: 'The sky is aiming at you' } }, KEYS = Object.keys(RELICS);

// ---- arms of the thing under the ship ----
export const V = G_.COMMON + /* glsl */`in vec3 nrm; in float kind; uniform vec3 uNode[10]; uniform vec3 uSide; out vec3 wp,wn; out vec2 sk; out float ty; vec3 nd(int i){ return uNode[clamp(i,0,9)]; }
void main(){ vec3 p=position; float s=clamp(p.x,0.,1.), f=s*9.; int i=int(min(f,8.999)); float t=f-float(i); vec3 a=nd(i-1),b=nd(i),c=nd(i+1),d=nd(i+2); if(i==0) a=2.*b-c; if(i==8) d=2.*c-b; float t2=t*t,t3=t2*t;
 vec3 q=(a*(1.-3.*t+3.*t2-t3)+b*(4.-6.*t2+3.*t3)+c*(1.+3.*t+3.*t2-3.*t3)+d*t3)/6., tn=normalize((a*(-1.+2.*t-t2)+b*(-4.*t+3.*t2)+c*(1.+2.*t-3.*t2)+d*t2)*.5+vec3(1e-5)); vec3 bi=normalize(uSide-tn*dot(uSide,tn)), up=cross(bi,tn); float puls=1.+.05*sin(s*24.-uT*5.); wp=q+(bi*p.y+up*p.z)*puls; wn=normalize(tn*nrm.x+bi*nrm.y+up*nrm.z); sk=vec2(atan(p.z,p.y),s*15.); ty=kind; gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.); }`;
export const F = G_.COMMON + G_.LIGHT + /* glsl */`in vec3 wp,wn; in vec2 sk; in float ty; out vec4 o; uniform float uHit;
void main(){ gX=dFdx(wp); gY=dFdy(wp); vec3 n=normalize(wn)*(gl_FrontFacing?1.:-1.); vec2 u=vec2(sk.x*.32,sk.y*.16); float a=texture(tNoise,u).r,b=texture(tNoise,u*3.3+.3).g,c=texture(tNoise,u*9.+.6).b; vec3 al=mix(vec3(.115,.022,.030),vec3(.030,.008,.016),smoothstep(.45,.70,c*.6+b*.4)); al=mix(al,vec3(.26,.12,.075),smoothstep(.62,.80,a*.7+b*.3)*.7); al=mix(al,vec3(.36,.24,.17),smoothstep(-.35,-.95,sin(sk.x))*.55); float ro=.24+.25*b; if(ty>.5){ al=vec3(.42,.27,.20)*(.6+.6*b); ro=.35; }
 n=normalize(n+(vec3(b,c,a)-.5)*.35); vec3 k=lit(al,n,ro,0.,1.,wp,n); vec3 V=normalize(uCam-wp); k+=vec3(.05,.32,.26)*pow(1.-max(dot(n,V),0.),3.)*.5; k=mix(k,vec3(1.,.75,.6),uHit*.45); o=vec4(tone(fogc(k,wp)),1.); }`;
export function limb() {
  const P = [], M = [], K = [], I = [], R = s => .50 * Math.pow(1 - s, .85) + .035, nu = 14, nv = 64; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const s = j / nv, a = i / nu * 6.28318, r = R(s); P.push(s, Math.cos(a) * r, Math.sin(a) * r); M.push(.05, Math.cos(a), Math.sin(a)); K.push(0); } for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, c = a + nu + 1; I.push(a, a + 1, c, a + 1, c + 1, c); }
  for (let i = 0; i < 40; i++) for (const e of [-1, 1]) { const s = .12 + i / 40 * .84, r = R(s), q = r * .40, a = -Math.PI / 2 + e * .5, ab = Math.cos(a), an = Math.sin(a), b0 = P.length / 3; for (const [h, w] of [[-.03, .7], [q * .5, 1], [q * .42, .66], [q * .08, .1]]) for (let j = 0; j < 9; j++) { const g = j / 9 * 6.28318, c = Math.cos(g) * w, d = Math.sin(g) * w; P.push(s + c * q / 13, ab * r * .95 + ab * h - an * d * q, an * r * .95 + an * h + ab * d * q); M.push(c * .6, ab * .7 - an * d * .6, an * .7 + ab * d * .6); K.push(1); } for (let k = 0; k < 3; k++) for (let j = 0; j < 9; j++) { const a0 = b0 + k * 9 + j, a1 = b0 + k * 9 + (j + 1) % 9; I.push(a0, a1, a0 + 9, a1, a1 + 9, a0 + 9); } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('nrm', new T.Float32BufferAttribute(M, 3)); g.setAttribute('kind', new T.Float32BufferAttribute(K, 1)); g.setIndex(I); return g;
}

export class Curse {
  constructor(G) { const w = G.w; Object.assign(this, { G, w, O: G.sail, p: G.p, s: G.s, hud: G.hud, F: G.arms.F }); const g = limb(); this.arms = [0, 1, 2].map(() => { const m = new T.Mesh(g, w.mk(V, F, { uNode: Array.from({ length: NN }, () => new V3()), uSide: new V3(0, 0, 1), uHit: 0 }, { side: T.DoubleSide })); m.frustumCulled = false; m.visible = false; m.matrixAutoUpdate = false; w.scene.add(m); return m; }); this.load(); }
  get guest() { return this.G.arms.guest; } get crew() { return this.G.crew; }
  load(s) { this.on = RELICS[s?.on] ? s.on : null; this.t = 0; this.site = null; this.wait = 45; this.n = s?.n | 0; this.next = 12; this.warns = []; this.force = 0; }
  dump() { return { on: this.on, n: this.n }; }
  // ---- getting one, getting rid of one ----
  known(k) { return !!RELICS[k]; }
  /** Puts the next one somewhere far from home. */
  place() {
    const w = this.w, near = Object.entries(w.sites).filter(([n, s]) => s.kind !== 'port' && n !== 'Fort Dread' && n !== this.G.more.heist.isle && Math.hypot(s.x, s.z - 60) < 2400 && s.kind !== 'islet'); for (let k = 0; k < 200; k++) { const [n, s] = pick(near), [x, z] = pick(s.dig), y = w.ground(x, z); if (y < 1.5 || Math.hypot(w.ground(x + 1.5, z) - y, w.ground(x, z + 1.5) - y) > .7 || this.O.maps.some(m => Math.hypot(m.x - x, m.z - z) < 12) || w.obst.some(o => Math.hypot(o[0] - x, o[1] - z) < o[2])) continue; const kind = KEYS[this.n % 3]; this.site = { k: kind, n, x, z }; const l = this.O.lay(kind, x, y + .05, z); this.site.id = l.id; return; }
  }
  /** Somebody picked it up. */
  take(k) { if (this.guest) { this.crew.act('relic', 'take', k); return; } if (this.on || !RELICS[k]) return; this.on = k; this.site = null; this.t = 0; this.next = 9; this.say('take', k); this.crew?.act('relic', 'say', 'take', k); this.G.more.sync(); this.G.save(); }
  /** What everyone sees and hears when it changes hands. */
  say(w, k) { const R = RELICS[k]; if (!R) return; if (w === 'take') { this.hud.big(R.n, R.big); this.s.play('horn', .7, .45); this.s.play('groan', .8, .5); } else if (w === 'sold') { this.G.bank += R.pay; this.s.play('deposit', 1); this.s.play('bell', .9); this.hud.big(`${R.pay} gold`, `Pell does not touch ${R.n.replace(/^The/, 'the')}. Pell has a box for it. The sea goes quiet.`); this.G.log.add('curse'); this.G.save(); } else { this.s.play('splash', .9); this.hud.say(`${R.n} is gone, and so is whatever was following it.`); } }
  end(w) { if (this.guest) { this.crew.act('relic', w); return; } if (!this.on) return; const k = this.on; this.on = null; this.wait = w === 'sold' ? 240 : 150; this.n++; this.say(w, k); this.crew?.act('relic', 'say', w, k); for (const f of this.F.l) { if (f.cursed && f.hp > 0) { if (f.k === 'arm') f.st = 5, f.t0 = 0; else f.sink = true; } } this.G.more.sync(); this.G.save(); }
  play(a) { const [w, k, r] = a; if (w === 'say') { if (this.guest) this.say(String(k), String(r)); } else if (!this.guest) { if (w === 'take') this.take(k); else if (w === 'sold' || w === 'dump') this.end(w); } }
  /** Pell's little box. */
  station(use, E) { const q = this.O.pell, p = this.p.p; if (!this.on || Math.hypot(q[0] - p.x, q[1] - p.z) > 3.4 || Math.abs(p.y - this.w.ground(q[0], q[1])) > 2) return null; const R = RELICS[this.on]; if (use) this.end('sold'); return { txt: `${E}Sell ${R.n.replace(/^The/, 'the')} for ${R.pay} gold`, act: 'Sell' }; }
  marks() { return this.site ? [[this.site.x, this.site.z, RELICS[this.site.k].n, true]] : []; }
  line() { if (!this.on) return ''; return `${RELICS[this.on].line}. ${this.G.atHome(this.p.p) ? 'Sell it to Pell, quick' : 'Get it home, or hold ' + (this.G.i.touch ? 'Drop' : 'G') + ' to throw it away'}`; }

  // ---- what comes after it ----
  tick(d) {
    const i = this.G.i, G = this.G; if (G.state === 'play' && this.on) { if (i.hits.drop) { i.hits.drop = 0; this.gk = .001; } if (this.gk) { if (i.down.drop) { this.gk += d; if (this.gk > .9) { this.gk = 0; this.end('dump'); } } else { if (this.gk < .4) i.hits.drop = 1; this.gk = 0; this.skip = 1; } } }
    this.force = clamp(this.force + (this.on === 'scup' ? d / 8 : -d / 10), 0, 1); this.sky(d); if (!this.guest) this.haunt(d); this.site && this.shine(d);
  }
  shine(d) { const q = this.site, y = this.w.ground(q.x, q.z); if (Math.hypot(q.x - this.p.p.x, q.z - this.p.p.z) < 90 && Math.random() < d * 14) { const a = Math.random() * 6.28, r = Math.random() * 1.1; this.O.fx.add(q.x + Math.cos(a) * r, y + .1, q.z + Math.sin(a) * r, 0, 1.1 + Math.random(), 0, 1.8, .22, .03, 3, -.3, .9, q.k === 'wcrown' ? -1 : q.k === 'kidol' ? -1 : -2); } }
  haunt(d) {
    const G = this.G, F = this.F, O = this.O, b = O.ship, w = this.w; if (G.state === 'title') return; if (!this.on) { if (!this.site && G.tale.s.step && G.log.n.kill > 2) { this.wait -= d; if (this.wait < 0) this.place(); } return; }
    this.t += d; this.next -= d; if (this.next > 0) return; const M = F.marks(), hot = Math.min(1, this.t / 300), sea = M.some(m => m[4] === b), away = Math.hypot(b.p.x, b.p.z) > 330; this.next = 6;
    if (this.on === 'wcrown') { const m = pick(M.filter(m => !m[2] && !m[3] && !this.G.atHome(m[1]))), n = F.l.filter(f => f.cursed && f.hp > 0).length; if (m && n < 5) { this.next = lerp(17, 11, hot); this.graves(m[1], 2 + (Math.random() * (1 + hot * 1.6) | 0)); } else if (sea && away && !b.sinking) { this.next = lerp(38, 26, hot); O.ghostT -= 40; if (n < 4) { G.more.deck.boarders(2 + (hot > .6 ? 1 : 0), ['zombie', 'bone', 'rat']); for (const f of F.l) if (f.guest_) f.cursed = 1; this.crew?.act('fx', 'climb', r2(b.p.x), 0, r2(b.p.z)); F.boom('climb', b.p.x, 0, b.p.z); } } }
    if (this.on === 'kidol' && sea && !b.sinking && w.ground(b.p.x, b.p.z) < -9 && away) { const n = F.l.filter(f => f.k === 'arm' && f.hp > 0).length; if (n < (hot > .7 ? 2 : 1)) { const m = pick(M.filter(m => m[4] === b)), l = m[1].clone().applyMatrix4(b.I); this.reach(l.x > 0 ? 1 : -1, clamp(l.z, -9, 11)); this.next = lerp(16, 8, hot); } }
    if (this.on === 'scup') { const m = pick(M.filter(m => !m[2])); if (m) { this.next = lerp(8.5, 5, hot); const v = 1.6, s = m[4]; this.call(m[1].x + (Math.random() - .5) * v, m[1].y, m[1].z + (Math.random() - .5) * v, s); if (hot > .5 && Math.random() < .5) this.call(m[1].x + (Math.random() - .5) * 9, m[1].y, m[1].z + (Math.random() - .5) * 9, s); } }
  }
  graves(q, n) { const F = this.F; let got = 0; for (let t = 0; t < 40 && got < n; t++) { const a = Math.random() * 6.28, R = 7 + Math.random() * 8, x = q.x + Math.cos(a) * R, z = q.z + Math.sin(a) * R; if (!F.stand(x, z, q.y)) continue; F.add(pick(['zombie', 'bone', 'zombie', 'rat', 'gun']), x, this.w.ground(x, z), z, a + 1.57, { cursed: 1, raid: 1 }); got++; } if (got) { this.crew?.act('wake', r2(q.x), r2(q.z)); this.s.play('groan', .9, .7); } }

  // ---- lightning ----
  /** The hair on your arms stands up first. That is all the warning there is. */
  call(x, y, z, ship) { const i = ship === this.O.ship ? 1 : ship === this.O.ghost ? 2 : 0; this.crew?.act('sky', r2(x), r2(y), r2(z), i); this.aim(x, y, z, i); }
  aim(x, y, z, i) { const b = [null, this.O.ship, this.O.ghost][i], q = new V3(x, y, z); this.warns.push({ q: b ? q.applyMatrix4(b.I) : q, b, t: 0 }); if (this.warns.length > 6) this.warns.shift(); this.s.at('step_rock2', new V3(x, y, z), .8, 20); }
  sky(d) {
    const G = this.G, glow = G.more.powers.glow, fx = this.O.fx; this.warns = this.warns.filter(a => { const was = a.t; a.t += d; const q = a.b ? a.q.clone().applyMatrix4(a.b.M) : a.q, k = a.t / 1.45; for (let i = 0; i < 3; i++) if (Math.random() < d * 60 * k) { const an = Math.random() * 6.28, R = 2.3; fx.add(q.x + Math.cos(an) * R, q.y + .12, q.z + Math.sin(an) * R, 0, 1.4 + 3 * k, 0, .4, .14, .02, 3, 0, 1, -2); } if (Math.random() < d * 22 * k) { const e = () => (Math.random() - .5) * 3.4; glow.arc(new V3(q.x + e(), q.y + .1, q.z + e()), new V3(q.x + e(), q.y + .3 + Math.random(), q.z + e()), .08, .5); } if (was < 1.45 && a.t >= 1.45) { this.strike(q, a.b); return false; } return true; });
  }
  strike(q, b) {
    const G = this.G, glow = G.more.powers.glow, top = q.clone().add(new V3((Math.random() - .5) * 30, 95, (Math.random() - .5) * 30)); for (let i = 0; i < 3; i++) glow.arc(top, q, .28 + i * .14, 2.2 - i * .5); this.w.flash?.(q.clone().setY(q.y + 2), 16); this.O.fx.burst(q, 26, 7, 6, .7, .12, .02, 3, 9, 1, -2); this.O.fx.burst(q, 10, 3, 3, 1.4, .5, 2.4, 1, -.2, .6, .7); this.s.at('cannon', q, 1, 120); this.s.at('smash', q, .9, 60); const D = this.p.p.distanceTo(q); if (D < 40) this.p.trauma = Math.min(1, this.p.trauma + .7 * (1 - D / 40));
    if (this.guest) return; for (const [id, m] of this.F.marks()) if (Math.hypot(m.x - q.x, m.z - q.z) < 2.3 && Math.abs(m.y - q.y) < 3) this.F.harm(id, .34, q, 'Struck by lightning'); for (const f of [...this.F.l]) if (f.hp > 0 && Math.hypot(f.x - q.x, f.z - q.z) < 3.4) this.F.hurt(f.id, 14, f.x - q.x, f.z - q.z, 2, 0, 4); if (b === this.O.ship && Math.random() < .3 && this.O.holes.length < 4) { this.O.hole(Math.random() < .5 ? 1 : -1, clamp((Math.random() - .5) * 14, -8, 8), ++this.O.hn); this.crew?.holes(); }
  }

  // ---- the arms ----
  reach(s, z) { const b = this.O.ship, f = this.F.add('arm', b.p.x, b.y, b.p.z, 0, { rise: 0, arm: [s, z], cursed: 1, t0: 0, slams: 0 }); this.crew?.act('fx', 'reach', r2(b.p.x), 0, r2(b.p.z)); this.F.boom('reach', b.p.x, 0, b.p.z); return f; }
  /** The captain's game thinks for it. 0 coming up, 1 looming, 2 coming down, 3 lying across your deck, 4 lifting, 5 going home. */
  arm(f, d, M) {
    const b = this.O.ship; f.t0 = (f.t0 || 0) + d; if (f.hp <= 0) { f.st = 9; f.t += d; f.rise = Math.max(0, f.rise - d * .5); if (f.t > 3) f.dead = true; return; } if (b.sinking) { f.dead = true; return; } const near = M.filter(m => m[4] === b), go = s => { f.st = s; f.t0 = 0; }; if (f.st !== 5 && !near.length && f.st !== 3) { f.lost = (f.lost || 0) + d; if (f.lost > 6) go(5); } else f.lost = 0;
    if (f.st === 0) { f.rise = Math.min(1, f.rise + d / 1.7); if (f.rise >= 1) go(1); } else if (f.st === 1) { const m = near[0]; if (m) { const l = m[1].clone().applyMatrix4(b.I); f.arm[1] += clamp(clamp(l.z, -10, 12) - f.arm[1], -2.6 * d, 2.6 * d); } if (f.t0 > 1.5 + (f.bob % 1)) { go(2); f.sw = 0; } }
    else if (f.st === 2) { const was = f.sw; f.sw = Math.min(1, f.sw + d / .55); if (was < .8 && f.sw >= .8) this.slam(f, M); if (f.sw >= 1) { go(3); f.slams++; } } else if (f.st === 3) { f.sw = 1; if (f.t0 > 1.9) go(4); } else if (f.st === 4) { f.sw = Math.max(0, f.sw - d / .9); if (f.sw <= 0) go(f.slams > 3 ? 5 : 1); } else if (f.st === 5) { f.sw = Math.max(0, f.sw - d); f.rise -= d / 1.6; if (f.rise <= 0) f.dead = true; }
  }
  slam(f, M) { const b = this.O.ship, [s, z] = f.arm, q = new V3(0, z < -6.4 ? QD : DK, z).applyMatrix4(b.M); this.F.cast('slam', q.x, q.y, q.z); for (const x of [-2.4, 2.4]) { const u = new V3(x, z < -6.4 ? QD : DK, z).applyMatrix4(b.M); this.F.cast('slam', u.x, u.y, u.z); } for (const [id, p, , , on] of M) { if (on !== b) continue; const l = p.clone().applyMatrix4(b.I); if (l.y > DK - .8 && Math.abs(l.z - z) < 1.25) this.F.harm(id, .30, new V3(p.x - Math.sin(b.yaw) * Math.sign(l.z - z || 1), p.y, p.z - Math.cos(b.yaw) * Math.sign(l.z - z || 1)), 'Flattened by the thing under the ship'); } if (this.O.holes.length < 4 && Math.random() < .5) { this.O.hole(s, clamp(z, -8, 8), ++this.O.hn); this.crew?.holes(); } this.G.more.band?.shaken(z); }
  /** Everybody's picture of it, and where a blade can find it. */
  draw(d) {
    const b = this.O.ship, t = this.w.time; let n = 0; for (const f of this.F.l) { if (f.k !== 'arm' || !f.arm || n > 2) continue; const m = this.arms[n++], N = m.material.uniforms.uNode.value, [s, z] = f.arm, H = b.half(z), y0 = z < -6.4 ? QD : DK, k = f.st === 2 ? f.sw ** 2.4 : f.st === 3 ? 1 : f.st === 4 ? smooth(0, 1, f.sw) : f.st === 5 || f.st === 9 ? f.sw * .5 : 0, back = f.st === 2 ? Math.sin(Math.min(1, f.sw * 2.2) * Math.PI) * .5 : 0, up = smooth(0, 1, f.rise), wild = f.st === 9 ? .5 : 1; m.visible = true;
      for (let i = 0; i < NN; i++) { const u = i / (NN - 1), sw = Math.sin(t * 1.5 + u * 3.6 + f.bob) * u * wild, sz = Math.cos(t * 1.15 + u * 3 + f.bob) * u * wild, c = Math.max(0, u - .42) / .58, A = [s * (H + 1.9 - .9 * u - c * c * 2.6 + back * u * 3) + sw * .8, -3.4 + u * 15.2 - c * c * 3.4 + back * u, z + sz * 1.3], e = clamp((u - .36) / .64, 0, 1), B = [s * lerp(H + 1.6 - u * 1.2, -H + .9, e ** .9), u < .4 ? -3.4 + u / .4 * (y0 + 1.75 + 3.4) : y0 + .34 + 1.35 * (1 - e) ** 5 + .04 * sw, z + Math.sin(u * 9 + f.bob) * .22 * e]; const q = N[i].set(...A.map((v, j) => lerp(v, B[j], k))); q.y -= (1 - up) * 14; q.applyMatrix4(b.M); }
      m.material.uniforms.uSide.value.set(0, 0, 1).transformDirection(b.M); m.material.uniforms.uHit.value = f.flash || 0; const e = this.p.cam.position; let bd = 1e9; for (let i = 3; i < NN - 1; i++) for (const j of [0, .5]) { const q = N[i].clone().lerp(N[i + 1], j), D = q.distanceToSquared(e); if (D < bd) { bd = D; f.x = q.x; f.y = q.y; f.z = q.z; } } f.yaw = 0; if ((f.st === 0 || f.st === 5 || f.st === 9) && Math.random() < d * 30) { const q = N[2].clone(); q.y = this.w.wave(q.x, q.z); this.O.fx.burst(q, 3, 2.5, 4, 1.1, .5, 2, 0, 9, .8); } if (f.st === 1 && Math.random() < d * 16) { const q = N[4 + Math.random() * 5 | 0]; this.O.fx.add(q.x, q.y, q.z, 0, -1, 0, .9, .10, .16, 0, 7, .8); } }
    for (; n < 3; n++) this.arms[n].visible = false;
  }
}
