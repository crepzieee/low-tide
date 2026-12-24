// Online crew. One player's game is the captain's: it runs the ship, the sea, the enemy and the loot list, and tells the others 20 times a second.
// Everyone moves their own body and asks the captain for the rest. Players connect straight to each other; a public matchmaker only swaps addresses.
import * as T from 'three';
import { clamp, lerp, smooth } from './world.js';
import { DK } from './brig.js';
import { ARMS } from './arms.js';
import { SHIPS, SKIFFS } from './open.js';
import { HOUSES } from './town.js';
import { Person } from './people.js';
import { Gear } from './gear.js';
const ARMED = Object.keys(ARMS), V3 = T.Vector3, M4 = T.Matrix4, VER = 20, ABC = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789', MAX = 4, LOOKS = ['captain', 'gunner', 'mate', 'cook'], turn = (a, b, k) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * k, num = v => Number.isFinite(v) ? v : 0, r3 = v => Math.round(v * 1000) / 1000;
const broker = new URLSearchParams(location.search).get('broker');

/** Another pirate, as you see them. */
class Mate {
  constructor(w, id, name) {
    this.w = w; this.id = id; this.name = String(name || 'Pirate').replace(/[^\p{L}\p{N} _.'-]/gu, '').slice(0, 16) || 'Pirate'; this.s = null; this.q = new V3(); this.yaw = 0; this.bob = 0; this.sp = 0; this.first = true; this.fit = 0; this.body = new Person(w.cast, LOOKS[id % 4], { far: 14 }); this.g = this.body.g; this.lan = w.mesh('lantern', new M4(), { parent: this.g, cast: false });
    const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = 256; c.height = 64; x.font = '40px FellSC, serif'; x.textAlign = 'center'; x.shadowColor = '#000'; x.shadowBlur = 8; x.fillStyle = '#f2e8d1'; x.fillText(this.name, 128, 44); this.tag = new T.Sprite(new T.SpriteMaterial({ map: new T.CanvasTexture(c), transparent: true, depthWrite: false })); this.tag.scale.set(1.3, .325, 1); this.tag.renderOrder = 95; w.scene.add(this.tag); this.lamp = { p: new V3(0, -999, 0), c: new V3(1, .6, .3).multiplyScalar(2.6) }; w.lights.push(this.lamp);
  }
  tick(d, O, cam) {
    const s = this.s; if (!s) { this.g.visible = this.tag.visible = false; return; } if (this.fit !== (s[15] | 0)) { this.fit = s[15] | 0; const o = this.body; this.body = Gear.mate(this.w.cast, this.fit, LOOKS[this.id % 4]); this.g = this.body.g; this.g.add(this.lan); o.gone(); } const n = s[1] | 0, ship = this.deck = [O.ship, O.ship, O.ghost, O.ally][n] || O.ship, on = n, t = new V3(s[2], s[3], s[4]), was = this.q.clone(); if (this.first || on !== this.on || this.q.distanceTo(t) > 8) { this.q.copy(t); this.yaw = s[5]; this.first = false; } else { const k = 1 - Math.exp(-12 * d); this.q.lerp(t, k); this.yaw = turn(this.yaw, s[5], k); } this.on = on;
    const v = Math.hypot(this.q.x - was.x, this.q.z - was.z) / Math.max(d, .001); this.sp = lerp(this.sp, Math.min(v, 9), 1 - Math.exp(-8 * d)); const swim = s[11] === 1, sit = s[11] === 2, st = s[7], gun = typeof st === 'number', m = new M4().makeTranslation(this.q.x, this.q.y, this.q.z).multiply(new M4().makeRotationY(this.yaw + Math.PI)); if (swim) m.multiply(new M4().makeTranslation(0, 1.0, -.9)).multiply(new M4().makeRotationX(1.25)); if (on) m.premultiply(ship.M); const arm = s[13] > 0 && !swim && !sit && !gun && st !== 'h' ? ARMED[s[13] - 1] : ''; if (s[14] && !this.sw) this.sw = 1e-4; if (this.sw > 0) { this.sw += d / .5; if (this.sw >= 1) this.sw = 0; }
    this.body.give(arm ? ARMS[arm].m : ''); this.body.tick(d, m, { hide: !(s[12] > 0), speed: this.sp, swim, sit: sit ? .46 : 0, wheel: st === 'h' ? ship.wheel : null, gun, oars: sit && this.row ? this.row : null, tiller: s[11] === 3, armed: !!arm, pistol: arm === 'pistol' || arm === 'double' || arm === 'duck', swing: this.sw || 0, lamp: !!s[10] && !gun && st !== 'h' && !swim, look: [0, clamp(s[6], -.9, .9)] });
    this.lan.visible = !!s[10]; if (s[10]) { this.lan.matrix.multiplyMatrices(new M4().makeTranslation(.31, .84, .36), this.w.geo.lantern.deq); this.lan.matrixWorldNeedsUpdate = true; } const hd = new V3(0, 2.12, 0).applyMatrix4(m), D = hd.distanceTo(cam); this.head = hd; this.tag.visible = this.g.visible && D < 70 && D > 1.2; this.tag.position.copy(hd); const k = clamp(D / 9, .8, 3.5); this.tag.scale.set(1.3 * k, .325 * k, 1); if (s[10] && this.g.visible) this.lamp.p.set(.3, .9, .6).applyMatrix4(m); else this.lamp.p.set(0, -999, 0); this.g.updateMatrixWorld(true);
  }
  gone() { this.body.gone(); this.tag.removeFromParent(); this.tag.material.map.dispose(); this.tag.material.dispose(); const l = this.w.lights, i = l.indexOf(this.lamp); if (i >= 0) l.splice(i, 1); }
}

export class Crew {
  constructor(game) { Object.assign(this, { G: game, O: game.sail, w: game.w, p: game.p, hud: game.hud, on: false, host: true, id: 0, code: '', mates: new Map(), links: new Map(), acc: 0, seq: 1 }); game.crew = game.sail.crew = this; }
  get guest() { return this.on && !this.host; }
  size() { return this.mates.size + 1; }

  // ---- finding each other ----
  peer(id) { const o = broker ? { host: broker.split(':')[0], port: +broker.split(':')[1], path: '/', secure: false, config: { iceServers: [] } } : {}; return new window.Peer(id, o); }
  why(e) { return ({ 'peer-unavailable': 'No ship is using that code. Check it with your captain.', network: 'Could not reach the matchmaker. Check your internet.', 'server-error': 'The matchmaker is down right now. Try again in a minute.', 'socket-error': 'Could not reach the matchmaker. Check your internet.', 'browser-incompatible': 'Online play is blocked on this computer.' })[e?.type] || e?.message || 'The connection failed.'; }
  /** Become captain. Resolves with the code friends type in. */
  open(name, tries = 0) {
    if (this.on && this.host) return Promise.resolve(this.code); this.name = name; const code = Array.from(crypto.getRandomValues(new Uint8Array(6)), b => ABC[b % ABC.length]).join(''); return new Promise((ok, no) => {
      const P = this.net = this.peer('lowtide-' + code), t = setTimeout(() => { P.destroy(); no(new Error('Could not reach the matchmaker. Check your internet.')); }, 15000); P.on('open', () => { clearTimeout(t); this.on = true; this.host = true; this.id = 0; this.code = code; ok(code); }); P.on('disconnected', () => { if (this.on && !P.destroyed) setTimeout(() => { if (this.on && !P.destroyed && P.disconnected) P.reconnect(); }, 3000); });
      P.on('error', e => { if (this.on) return; clearTimeout(t); P.destroy(); if (e.type === 'unavailable-id' && tries < 3) this.open(name, tries + 1).then(ok, no); else no(new Error(this.why(e))); }); P.on('connection', c => this.greet(c));
    });
  }
  greet(c) {
    let id = 0; c.on('data', m => { try { if (!id) { if (m?.t !== 'hi') return; if (m.v !== VER) return c.send({ t: 'no', why: 'You have different versions of the game. Both get the newest one.' }), setTimeout(() => c.close(), 500); if (this.size() >= MAX) return c.send({ t: 'no', why: 'That ship already has four pirates.' }), setTimeout(() => c.close(), 500); for (id = 1; this.mates.has(id);) id++; const M = new Mate(this.w, id, m.name); M.heard = performance.now(); this.mates.set(id, M); this.links.set(id, c); c.send(this.snapshot(id)); this.tell({ t: 'mate', id, name: M.name }, id); this.hud.say(`${M.name} is aboard.`); } else this.fromMate(id, m); } catch (e) { console.warn('bad message', e); } });
    const bye = () => { if (!id || !this.links.has(id)) return; const n = this.lose(id); this.links.delete(id); this.tell({ t: 'left', id }); this.hud.say(`${n} is gone.`); }; c.on('close', bye); c.on('error', bye); c.on('iceStateChanged', s => { if (s === 'failed' || s === 'closed') bye(); });
  }
  /** Join a friend's ship. */
  join(code, name) {
    this.name = name; code = code.toUpperCase().replace(/[^A-Z0-9]/g, ''); if (code.length !== 6) return Promise.reject(new Error('The code is six letters and numbers.')); return new Promise((ok, no) => {
      const P = this.net = this.peer(undefined); let done = false; const fail = e => { if (done) return; done = true; clearTimeout(t); P.destroy(); no(e instanceof Error && !e.type ? e : new Error(this.why(e))); }, t = setTimeout(() => fail(new Error('No answer from that ship. Their internet or yours may be blocking direct connections.')), 20000);
      P.on('error', fail); P.on('open', () => { const c = P.connect('lowtide-' + code, { reliable: true, serialization: 'json' }); c.on('open', () => c.send({ t: 'hi', v: VER, name })); c.on('close', () => { fail(new Error('The ship turned you away.')); this.lost('The captain left. You are back on your own.'); }); c.on('iceStateChanged', s => { if (s === 'failed') this.lost('Connection to the captain is gone.'); }); c.on('data', m => { try { if (m.t === 'no') return fail(new Error(m.why)); if (m.t === 'hello') { done = true; clearTimeout(t); this.links.set(0, c); this.on = true; this.host = false; this.id = m.id; this.heard = performance.now(); this.code = code; for (const [id, n] of m.mates) this.mates.set(id, new Mate(this.w, id, n)); ok(m); } else if (this.on) this.fromCaptain(m); } catch (e) { console.warn('bad message', e); } }); });
    });
  }
  lost(why) { if (!this.guest) return; this.close(); this.onLost?.(why); }
  lose(id) { this.O.craft.left(id); const m = this.mates.get(id); m?.gone(); this.mates.delete(id); return m?.name || 'Someone'; }
  close() { this.on = false; this.host = true; this.id = 0; this.code = ''; for (const id of [...this.mates.keys()]) this.lose(id); this.links.clear(); const n = this.net; this.net = null; this.O.ship.net = this.O.ghost.net = null; try { n?.destroy(); } catch { /* already gone */ } }
  tell(m, but = -1) { for (const [id, c] of this.links) if (id !== but && c.open) c.send(m); }

  // ---- state ----
  shipState(b) { return [b.p.x, b.p.z, b.yaw, b.speed, b.turn, b.wheel, b.sail, b.anchor, b.water, b.sinking || 0, b.hp, b.role || 0].map(r3); }
  mine() { const p = this.p, O = this.O, b = O.ship, on = p.ship ? 1 + [b, O.ghost, O.ally].indexOf(p.ship) : 0, S = p.ship, q = on ? p.p.clone().applyMatrix4(S.I) : p.p; return [this.id, on, r3(q.x), r3(q.y), r3(q.z), r3(on ? p.yaw - S.yaw : p.yaw), r3(p.pitch), p.helm ? 'h' : p.gun ? b.guns.indexOf(p.gun) : '', p.gun ? r3(p.gun.aim) : 0, p.gun ? r3(p.gun.el) : 0, p.lampOn ? 1 : 0, p.boat ? (p.boat.D.stand ? 3 : 2) : p.swim ? 1 : 0, this.G.state === 'play' ? 1 : 0, this.G.arms.have.length ? (this.G.arms.drawn ? ARMED.indexOf(this.G.arms.held) + 1 : -1) : 0, this.G.arms.sw > 0 ? 1 : 0, this.G.gear.wire]; }
  snapshot(id) { const G = this.G, O = this.O; return { t: 'hello', id, mates: [[0, this.name], ...[...this.mates].filter(([i]) => i !== id).map(([i, m]) => [i, m.name])], own: O.own, home: O.craft.dump(), ship: O.cabin.dump(), maps: O.maps.map(m => ({ ...m, k: 0 })), holes: this.holeList(), taken: G.loot.filter(l => l.taken && !l.loose).map(l => l.id), loose: G.loot.filter(l => l.loose && !l.taken).map(l => [l.id, l.kind, l.m.elements.map(r3), l.gold]), tale: { ...G.tale.s }, cargo: { ...G.cargo }, s: this.state() }; }
  holeList() { return this.O.holes.map(h => [h.id, h.s, r3(h.z)]); }
  state() { const O = this.O, G = this.G; return { t: 's', w: r3(this.w.time), c: r3(O.clock), b: this.shipState(O.ship), g: O.ghost.on ? this.shipState(O.ghost) : 0, f: G.arms.wire(), x: G.more.state(), pl: [this.mine(), ...[...this.mates.values()].map(m => m.s).filter(Boolean)] }; }
  tick(d) {
    if (!this.on) return; const O = this.O, w = this.w; this.acc += d; if (this.acc > .05) { this.acc = 0; if (this.host) this.tell(this.state()); else { const i = this.p.helm && this.p.active ? this.G.i.axis() : [0, 0]; this.tell({ t: 'p', s: this.mine(), c: [i[0], -i[1]] }); } }
    const now = performance.now(); if (this.guest) { if (now - this.heard > 9000) return this.lost('Lost contact with the captain. You are back on your own.'); } else for (const [id, M] of this.mates) if (now - M.heard > 12000) { this.links.get(id)?.close(); this.links.delete(id); this.hud.say(`${this.lose(id)} dropped out.`); this.tell({ t: 'left', id }); }
    if (this.guest) { this.hT += d; this.hC += d; const e = this.hT - w.time; w.time += Math.abs(e) > 1 ? e : e * (1 - Math.exp(-2 * d)); O.clock = this.hC; }
    for (const m of this.mates.values()) { const bt = m.s && O.craft.seatOf(m.id); if (bt) { const q = bt[0].at(bt[1]); m.s[2] = q.x; m.s[3] = q.y; m.s[4] = q.z; m.q.copy(q); m.row = bt[1] ? 0 : bt[0].ph; } m.tick(d, O, this.p.cam.position); const g = m.s && typeof m.s[7] === 'number' ? O.ship.guns[m.s[7]] : null; if (g) { g.aim = clamp(num(m.s[8]), -.55, .55); g.el = clamp(num(m.s[9]), -.1, .45); } }
  }
  /** Who holds a station: 'h' for the wheel, or a cannon number. */
  at(k) { for (const m of this.mates.values()) if (m.s && m.s[1] === 1 && m.s[7] === k) return m.name; return ''; }
  aboard() { for (const m of this.mates.values()) if (m.s?.[1] === 1) return true; return false; }
  steer() { for (const m of this.mates.values()) if (m.s?.[1] === 1 && m.s[7] === 'h' && m.c) return m.c; return [0, 0]; }
  clean(s, id) { if (!Array.isArray(s)) return null; const q = s.slice(0, 16).map((v, i) => i === 7 ? (v === 'h' ? 'h' : Number.isInteger(v) && v >= 0 && v < 8 ? v : '') : num(v)); q[0] = id; q[1] = clamp(q[1] | 0, 0, 3); return q; }
  fromMate(id, m) {
    const M = this.mates.get(id); if (!M) return; M.heard = performance.now(); if (m.t === 'p') { M.s = this.clean(m.s, id); M.c = [clamp(num(m.c?.[0]), -1, 1), clamp(num(m.c?.[1]), -1, 1)]; } else if (m.t === 'do' && Array.isArray(m.a)) { const [k, ...a] = m.a; if (this.play(k, a, M)) this.tell({ t: 'do', a: m.a, by: id }, id); }
  }
  fromCaptain(m) {
    const O = this.O, G = this.G; this.heard = performance.now(); if (m.t === 's') {
      this.hT = num(m.w); this.hC = num(m.c); O.ship.net = m.b; O.ghost.net = m.g || null; G.more.hear(m.x); G.arms.hear(m.f); if (m.g && !O.ghost.on) O.rise(m.g, m.g[11] | 0); else if (!m.g && O.ghost.on) O.ghost.on = false;
      for (const s of m.pl) if (s[0] !== this.id) { const M = this.mates.get(s[0]); if (M) M.s = this.clean(s, s[0]); }
    } else if (m.t === 'do') this.play(m.a[0], m.a.slice(1), this.mates.get(m.by ?? 0)); else if (m.t === 'mate') { this.mates.set(m.id, new Mate(this.w, m.id, m.name)); this.hud.say(`${this.mates.get(m.id).name} is aboard.`); } else if (m.t === 'left') this.hud.say(`${this.lose(m.id)} is gone.`);
  }

  // ---- things people do ----
  /** Tell everyone about something that already happened here (or, for a guest, ask the captain). */
  act(...a) { if (this.on) this.tell({ t: 'do', a, by: this.id }); }
  /** Something another pirate did. The captain passes it on to the rest when this returns true. */
  play(k, a, M) {
    const G = this.G, O = this.O, ours = O.cabin.play(k, a); if (ours !== null) return ours; const mine = O.craft.play(k, a, M); if (mine !== null) return mine; if (['pw', 'horn', 'yank', 'relic', 'heist', 'band', 'fair', 'saur', 'deep'].includes(k)) return G.more.play(k, a, M); const who = M?.name || 'Someone', l = G.loot.find(l => l.id === a[0]); switch (k) {
      case 'hit': if (this.host) G.arms.hurtFoe(a[0], num(a[1]), num(a[2]), num(a[3]), a[4] > 1 ? 2 : 1, Math.sign(num(a[5])), clamp(num(a[6]) | 0, 0, 4)); return false; case 'own2': if (this.guest && a[0]) { O.own.prizes = G.more.fleet.clean(a[0].prizes); O.own.fleet = (Array.isArray(a[0].fleet) ? a[0].fleet : []).map(String); G.more.fleet.enter(); } return false; case 'sky': if (this.guest) G.more.curse.aim(num(a[0]), num(a[1]), num(a[2]), clamp(a[3] | 0, 0, 2)); return false; case 'bite': if (!M || M.id === 0) if (a[0] === this.id) G.arms.bite(clamp(num(a[1]), 0, .5), num(a[2]), num(a[3]), String(a[4]).slice(0, 40), clamp(num(a[5]) | 0, 0, 3)); return false; case 'wake': G.arms.woke(num(a[0]), num(a[1])); return false; case 'lay': if (this.guest) O.lay(a[0], num(a[1]), num(a[2]), num(a[3]), a[4]); return false;
      case 'take': if (l && !l.taken) { l.grab(); if (l.gold > 199) this.hud.say(`${who} has the ${l.name.toLowerCase()}.`); } return true;
      case 'crack': if (l && !l.taken) G.crack(l, true); return true;
      case 'put': if (l && Array.isArray(a[1]) && a[1].length === 16) { l.dropped = true; l.taken = false; l.lid = 0; l.set(new M4().fromArray(a[1].map(num))); l.show(true); if (l.isChest) l.fill(true); } return true;
      case 'back': if (Array.isArray(a[0])) for (const i of a[0]) G.loot.find(q => q.id === i)?.restore(); return true;
      case 'gold': { const n = clamp(num(a[0]) | 0, 0, 5000); G.bank += n; G.save(); this.hud.say(`${who} sold ${n} gold of loot. Everyone gets a full share.`); return true; }
      case 'dig': { const m = O.maps.find(m => m.id === a[0]); if (m) { O.dug(m); this.hud.say(`${who} dug up the treasure.`); } return true; }
      case 'patch': O.unhole(a[0]); if (this.host) this.holes(); return false; case 'anchor': O.ship.anchor = a[0] ? 1 : 0; this.hud.say(a[0] ? 'Anchor is down.' : 'Anchor is up.'); return true;
      case 'own': if (typeof a[0] === 'string' && a[0].startsWith('ship:') && SHIPS[a[0].slice(5)]) { const s = a[0].slice(5); O.own.fleet = [...new Set([...(O.own.fleet || []), s])]; O.own.ship = s; } else if (typeof a[0] === 'string' && a[0].startsWith('house:') && HOUSES[a[0].slice(6)]) { O.own.houses = [...new Set([...(O.own.houses || []), a[0].slice(6)])]; O.town.fit(); this.hud.say(`${who} bought ${HOUSES[a[0].slice(6)][1]}. There is room for everyone.`); return true; } else if (typeof a[0] === 'string' && a[0].startsWith('sack:')) { O.own.sack = clamp(a[0].slice(5) | 0, 0, 3); } else if (['sails', 'hull', 'guns'].includes(a[0])) O.own[a[0]] = true; else if (O.paints(a[0])) O.own.paint = a[0]; O.fit(); this.hud.say(`${who} spent some gold on the ship.`); return true;
      case 'map': if (this.host) { const n = O.newMap(); if (n) this.hud.say(`${who} bought a map to ${n}.`); } return false; case 'pile': { const n = clamp(num(a[0]) | 0, 0, 9000); G.addCargo(n); this.hud.say(`${who} stacked ${n} gold on the ship.`); return true; }
      case 'prize': if (!this.host) G.arms.F.won(clamp(num(a[0]) | 0, 0, 5000), String(a[1] || '').slice(0, 40), String(a[2] || '').slice(0, 120)); return false;
      case 'unload': G.unload(true); return true; case 'skiff': if (SKIFFS[a[0]] && O.craft.boats.length < 9 && !O.craft.boats.some(b => b.id === a[1])) O.craft.launch(a[0], String(a[1]).slice(0, 12), num(a[2]), num(a[3]), Math.PI); return true;
      case 'tale?': if (this.host && ['talk', 'key', 'gate'].includes(a[0])) G.tale.tell(a[0]); return false; case 'tale': if (this.guest) { G.tale.hear(a[0]); if (a[1]) G.tale.say(a[1], num(a[2])); } return false;
      case 'arrow': case 'bang': { const q = a[0], v = a[1]; if (![q, v].every(l => Array.isArray(l) && l.length === 3)) return false; const Q = new V3(...q.map(num)), W = new V3(...v.map(num)); if (k === 'arrow') G.arms.fly(Q, W, 0, false, typeof a[2] === 'string' ? a[2] : 'arrow'); else G.arms.F.boom('shot', ...q.map(num), Math.atan2(W.x, W.z)); return true; }
      case 'fx': if (this.guest && ['shot', 'slam', 'call', 'fin', 'ink', 'bolt', 'mark', 'ring', 'cloud', 'poof', 'parry', 'wakeup', 'erupt', 'raided', 'shell', 'climb', 'reach', 'huh', 'note', 'over', 'won', 'blast', 'shatter', 'deep'].includes(a[0])) G.arms.F.boom(a[0], num(a[1]), num(a[2]), num(a[3]), num(a[4]), num(a[5]), num(a[6]), clamp(num(a[7]), 0, .4)); else if (this.host && ['blast', 'slam', 'poof'].includes(a[0])) { G.arms.F.boom(a[0], num(a[1]), num(a[2]), num(a[3]), num(a[4])); return true; } return false;
      case 'fire': if (this.host) { const g = O.ship.guns[a[0]]; if (g) { g.aim = clamp(num(a[1]), -.55, .55); g.el = clamp(num(a[2]), -.1, .45); O.fire(O.ship, g); } } return false;
      case 'ball': O.shot(a); return false; case 'ram': O.ram(a[0] ? O.ghost : O.ship, a[0] ? O.ship : O.ghost, new V3(...a[1])); return false; case 'holes': O.setHoles(a[0]); return false; case 'maps': O.maps = a[0]; O.marks(); return false; case 'spill': O.spill(new V3(...a[0]), a[1]); return false; case 'sunk': O.wentDown(); return false; case 'down': O.shipDown(); return false; case 'strew': if (this.guest) O.strew(String(a[0]).slice(0, 12), !!a[1], a[2] == null ? undefined : clamp(a[2] | 0, 0, 5)); return false; case 'gdoor': G.more.deck.unseal(); return true; case 'ghostdown': O.ghostDown(!!a[0]); return false;
    } return false;
  }
  holes() { if (this.on && this.host) this.act('holes', this.holeList()); } maps() { if (this.on && this.host) this.act('maps', this.O.maps.map(m => ({ ...m, k: 0 }))); }
  /** Put a guest into the captain's world. */
  land(m) {
    const G = this.G, O = this.O; O.own = { ...m.own }; O.own.prizes = G.more.fleet.clean(O.own.prizes); G.more.fleet.enter(); O.fit(); O.craft.load(m.home, false); O.cabin.load_(m.ship); this.hT = m.s.w; this.hC = m.s.c; this.w.time = m.s.w; for (const i of m.taken) { const l = G.loot.find(q => q.id === i); if (l) { l.taken = true; if (l.isChest) { l.lid = -1.9; l.set(l.m); l.fill(false); } else l.show(false); } } for (const [id, k, e, g] of m.loose) { const l = G.add(k, new M4().fromArray(e), 0, id); l.isle = l.loose = l.dropped = true; l.gold = g; if (k === 'sunken') O.sink(l); } O.maps = m.maps; O.marks(); O.setHoles(m.holes); G.tale.hear(m.tale); G.cargo = { gold: num(m.cargo?.gold), n: 0 }; O.heap(); O.ship.snap(m.s.b); this.muster();
  }
  /** Come round on the deck instead of the camp. */
  muster() { const p = this.p, b = this.O.ship; if (b.sinking) return; b.place(); b.prev.copy(b.M); p.p.set(((this.id % 2) ? 1 : -1) * .9, DK + .15, -6.2 + this.id * .6).applyMatrix4(b.M); p.ship = b; p.yaw = b.yaw + Math.PI; p.floor = true; p.surf = 'wood'; }
}
