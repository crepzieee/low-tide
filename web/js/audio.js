// Looping beds that crossfade by name, plus one-shots with distance and direction. Starts on the first tap or click.
const BEDS = ['wash', 'sea', 'wind', 'roar', 'cave', 'creak', 'calm', 'chase', 'jig', 'dread', 'sk_rush'], SHOTS = ['cannon', 'splash', 'smash', 'bell', 'horn', 'drown', 'chest', 'deposit', 'swing', 'hit', 'clang', 'groan', 'hurt', 'bubble', 'coin0', 'coin1', 'coin2', 'gull0', 'gull1', 'gull2', 'd_rex', 'd_horn', 'd_rap', 'd_click', 'd_long', 'd_spin', 'd_pter', 'd_step', 'k_call', 'k_slap', 'm_knock', 'm_scrape', 'm_squeeze', 'm_drone', 'm_heart', 'm_click', 'l_hum', 'l_roar', 'p_breath', 'p_sting', 'p_scream', 'sk_go', 'sk_hit', ...['rock', 'sand', 'wet', 'wood'].flatMap(k => [0, 1, 2, 3].map(i => `step_${k}${i}`))];
export class Sound {
  constructor() { this.goal = {}; this.g = {}; this.buf = {}; this.vol = .8; this.ear = { x: 0, y: 0, z: 0, yaw: 0 }; }
  async start() {
    if (this.c) { this.c.resume().catch(() => {}); return; } const C = window.AudioContext || window.webkitAudioContext; if (!C) return; this.c = new C(); this.out = this.c.createGain(); const lp = this.lp = this.c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 20000; lp.Q.value = .4; this.out.gain.value = this.vol; const k = this.c.createDynamicsCompressor(); this.out.connect(lp); lp.connect(k); k.connect(this.c.destination);
    let pack; try { pack = await (await fetch('a/sounds.json')).json(); } catch { return; } const unb64 = s => { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < a.length; i++) a[i] = b.charCodeAt(i); return a.buffer; };
    const get = async n => { try { this.buf[n] = await this.c.decodeAudioData(unb64(pack[n])); } catch (e) { console.warn('sound', n, e.message); } };
    await Promise.all(SHOTS.map(get)); for (const n of BEDS) { await get(n); if (!this.buf[n]) continue; const s = this.c.createBufferSource(), g = this.c.createGain(); s.buffer = this.buf[n]; s.loop = true; s.loopStart = .03; s.loopEnd = s.buffer.duration - .03; g.gain.value = 0; s.connect(g); g.connect(this.out); s.start(); this.g[n] = g; }
  }
  setVol(v) { this.vol = v; if (this.out) this.out.gain.value = v; }
  /** Under water everything loses its top end. */
  muffle(v) { if (!this.lp || this.mf === v) return; this.mf = v; this.lp.frequency.setTargetAtTime(v ? 420 : 20000, this.c.currentTime, v ? .05 : .12); }
  bed(n, v) { this.goal[n] = v; }
  tick() { for (const n in this.g) { const v = (this.goal[n] || 0) * (n === 'dread' ? 1 : this.hush ?? 1), g = this.g[n].gain; g.setTargetAtTime(v, this.c.currentTime, v > g.value ? .5 : .9); } }
  play(n, vol = 1, rate = 1, pan = 0) { const b = this.buf[n]; if (!b || this.c.state !== 'running') return; const s = this.c.createBufferSource(), g = this.c.createGain(); s.buffer = b; s.playbackRate.value = rate; g.gain.value = vol; s.connect(g); if (pan && this.c.createStereoPanner) { const p = this.c.createStereoPanner(); p.pan.value = pan; g.connect(p); p.connect(this.out); } else g.connect(this.out); s.start(); }
  at(n, p, vol = 1, unit = 12, r = 1) { const e = this.ear, dx = p.x - e.x, dz = p.z - e.z, d = Math.hypot(dx, p.y - e.y, dz); this.play(n, vol * Math.min(1, unit / Math.max(d, 1)), r, Math.max(-.8, Math.min(.8, (dx * Math.cos(e.yaw) - dz * Math.sin(e.yaw)) / Math.max(d, 1)))); }
}
