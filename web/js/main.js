// Boot, the frame loop, and the part that keeps it smooth: resolution follows what the machine can do.
import * as T from 'three';
import { World, loadAssets } from './world.js';
import { Player } from './player.js';
import { Game } from './game.js';
import { Hud } from './hud.js';
import { Input } from './input.js';
import { Sound } from './audio.js';
import { Crew } from './crew.js';
import { Sea } from './sea.js';
import { Arms, forge } from './arms.js';
import { Gear } from './gear.js';
import { More } from './more.js';
import { Cast } from './people.js';
import { Screen } from './screen.js';
const $ = s => document.querySelector(s), cv = $('#sea'), test = new URLSearchParams(location.search).get('test');
const cfg = { res: 0, sens: 100, vol: 80, fov: 72, fps: true, best: 0 }; try { Object.assign(cfg, JSON.parse(localStorage.getItem('lowtide') || '{}')); } catch { /* private mode */ } const save = () => { try { localStorage.setItem('lowtide', JSON.stringify(cfg)); } catch { /* private mode */ } };

let r; try { r = new T.WebGLRenderer({ canvas: cv, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: !!test }); } catch { $('#load').textContent = 'This browser has 3D graphics turned off, so the game cannot start here. Try Chrome, Edge or Safari with hardware acceleration on.'; throw new Error('no webgl2'); }
r.outputColorSpace = T.LinearSRGBColorSpace; r.info.autoReset = false; const gl = r.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info'), gpu = String(gl.getParameter(dbg ? dbg.UNMASKED_RENDERER_WEBGL : gl.RENDERER)), phone = matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 900;
const weak = /Radeon\(TM\) Graphics|Radeon Graphics|Vega \d|Intel|UHD|Iris|SwiftShader|llvmpipe/i.test(gpu) && !/Arc/i.test(gpu), tier = phone ? 0 : weak ? 1 : 2;
const Q = [{ hq: false, shadow: 1024, sea: 120, spray: 420, grassR: 44, grassD: .55, far: .7, lod: .6 }, { hq: true, shadow: 1536, sea: 160, spray: 650, grassR: 78, grassD: .8, far: .85, lod: .8 }, { hq: true, shadow: 2048, sea: 220, spray: 1000, grassR: 110, grassD: 1, far: 1.15, lod: 1.2 }][tier];

// ---- keeping it smooth ----
// Two dials: how many pixels the world is drawn with, and how much is drawn (eco). Pixels go first; detail goes when fewer pixels no longer help.
const MP = [.3, .42, .58, .8, 1.05, 1.4, 1.9, 2.6, 3.7], OUT = [1.6, 2.6, 8][tier], scr = new Screen(r), FULL = { ...Q }, ECO = [[1, 1, 1, 1], [.72, .72, .65, .8], [.52, .52, .42, .6]];
const auto = { i: Math.min(cfg.ri ?? [2, 3, 6][tier], MP.length - 1), eco: Math.min(cfg.eco ?? (tier < 2 ? 1 : 0), 2), t: 0, off: false, was: 0 }; let hist = [];
function resize() {
  const w = innerWidth, h = innerHeight, i = cfg.res ? [0, 1, 3, 5, 6, 8][cfg.res] : auto.i, dpr = devicePixelRatio || 1, out = Math.min(dpr, Math.sqrt((auto.eco > 1 ? Math.min(OUT, 1.6) : OUT) * 1e6 / (w * h))), pr = Math.min(out, Math.sqrt(MP[i] * 1e6 / (w * h)));
  if (r.getPixelRatio() !== out || cv.width !== Math.floor(w * out) || cv.height !== Math.floor(h * out)) { r.setPixelRatio(out); r.setSize(w, h, false); } scr.size(w * pr, h * pr, [4, 2, 0][auto.eco]);
  if (player) { player.cam.aspect = w / h; player.cam.updateProjectionMatrix(); } view.aspect = w / h; view.updateProjectionMatrix();
}
function eco(n) { auto.eco = n; const [far, lod, D, R] = ECO[n]; Q.far = FULL.far * far; Q.lod = FULL.lod * lod; if (world) { const g = world.grass; g.D = FULL.grassD * D; g.R = FULL.grassR * R; g.ox = undefined; } resize(); }
/** Once every 40 frames: compares the chip's own time (or, failing that, the frame time) with what 60 a second allows. Drops fast, climbs slowly. */
function adapt(ms, now) {
  hist.push(ms); if (hist.length < 40) return; const m = hist.slice().sort((a, b) => a - b)[20], g = scr.took(); hist = []; auto.ms = m; auto.gpu = g; if (auto.off || !world || now - auto.t < 700) return;
  const cap = Math.min(devicePixelRatio || 1, 2) ** 2 * innerWidth * innerHeight / 1e6, set = (i, e, up) => { auto.t = now; if (up) auto.up = now; auto.i = i; if (e !== auto.eco) eco(e); else resize(); cfg.ri = i; cfg.eco = e; save(); };
  const slow = m > 19.5, load = g || (slow ? m : 0), i = auto.i, e = auto.eco;
  if (slow || g > 15.5) {
    if (now - (auto.up || -1e9) < 9000) { auto.block = now + 90000; }   // the last step up was one too many
    const chip = !g || g > 12.5, stuck = auto.was && load > auto.was * .93; auto.was = 0;
    if (chip && !cfg.res && i > 0 && !stuck && (i > 2 || e === 2)) { auto.was = load; set(Math.max(0, i - (load > 24 ? 2 : 1)), e); } else if (e < 2) set(i, e + 1); else if (chip && !cfg.res && i > 0) set(i - 1, e);
  } else { auto.was = 0; if (now - auto.t < 6000 || now < (auto.block || 0) || m > 17.6 && !g) return; const room = g ? g * (i < MP.length - 1 ? MP[i + 1] / MP[i] : 1) < 14.5 : m < 17.2; if (!room) return; if (!cfg.res && i < 3 || e === 0) { if (!cfg.res && i < MP.length - 1 && MP[i] < Math.min(cap, OUT)) set(i + 1, e, true); } else if (!g || g < 9) set(i, e - 1, true); }
}

let sea = null, player = null, game = null, world = null, paused = false; const view = new T.PerspectiveCamera(62, 1, .1, 3600), snd = new Sound(), hud = new Hud(cfg), input = new Input(cv, { stick: $('#stick'), buttons: document.querySelectorAll('#touch button') });
function apply() { snd.setVol(cfg.vol / 100); if (player) { player.sens = cfg.sens / 100; player.fov = cfg.fov; } $('#fps').hidden = !cfg.fps; resize(); save(); } hud.onCfg = apply;
const go = () => { paused = false; input.active = true; input.lock(); }; const hold = () => { input.unlock(); };
hud.onStart = async () => { snd.start(); input.lock(); hud.touch = input.touch; document.body.classList.toggle('touch', input.touch); await hud.fade(1, .6); game.start(); input.active = true; hud.fade(0, 1.8); };
hud.onJoin = async land => { snd.start(); input.lock(); document.body.classList.toggle('touch', input.touch); await hud.fade(1, .6); game.start(land); input.active = true; hud.fade(0, 1.8); };
hud.onNext = () => { game.wake(); go(); hud.fade(0, 1.8); }; hud.onQuit = () => { game.crew.close(); paused = false; hold(); player.active = false; game.state = 'title'; game.sail.leave(); player.ship = null; world.front = -9999; world.low = 0; snd.bed('chase', 0); snd.bed('roar', 0); hud.fade(0, .8); hud.n.under.style.opacity = 0; hud.title(cfg.save?.bank); };
hud.onOverlay = () => { paused = true; player.active = false; hold(); }; hud.onClose = () => { player.active = true; hud.play(); go(); };
input.onEscape = () => { if (game?.state !== 'play' || paused) return; paused = true; player.active = false; hold(); hud.pause(() => { player.active = true; hud.play(); go(); }); }; document.addEventListener('visibilitychange', () => { if (document.hidden) { input.onEscape(); if (!game?.crew.on) snd.c?.suspend(); } else snd.c?.resume(); last = 0; });

// a captain who tabs out must not freeze everyone else's sea
setInterval(() => { if (document.hidden && game?.crew.on && game.state !== 'title') { world.time += .05; step(.05, performance.now(), true); } }, 50);
let last = 0, ft = 0, fn = 0; function step(dt, now, blind) {
  if (game.state === 'title') { const a = now * .00006, x = 16 + Math.sin(a) * 9; view.position.set(x - 26, world.ground(-10, 118) + 5.5, 116); view.lookAt(-30, 3, 40); view.updateMatrixWorld(true); world.low = 0; game.sail.tick(dt); world.setDay(.12); world.lamp = null; player.hand.visible = false; game.tick(dt); snd.bed('sea', .5); snd.bed('wind', .3); snd.bed('calm', .55); }
  else if (!paused || game.crew.on) { game.sail.tick(dt); player.tick(dt); game.arms.helm(dt); game.tick(dt); game.arms.quiver.draw(); game.more.draw(); if (game.state === 'dead') hold(); } hud.tick(game, dt); snd.tick();
  const c = game.state === 'title' ? view : player.cam; if (blind) return; const wd = paused && !game.crew.on ? 0 : dt; world.dip = game.state === 'play' && player.swim; world.update(wd, c); sea.tick(wd, c); r.info.reset(); scr.draw(world.scene, c, (1 - .65 * (world.night || 0)) * (world.uw ? .45 : 1) * (world.dry ? .6 : 1));
}
function frame(now) { requestAnimationFrame(frame); const ms = last ? now - last : 16.7; last = now; if (ms < 400) { adapt(ms, now); ft += ms; if (++fn === 30) { if (cfg.fps) $('#fps').textContent = `${Math.round(30000 / ft)} fps, ${scr.w}×${scr.h}`; ft = fn = 0; } } scr.begin(); step(Math.min(ms / 1000, .06) * (game?.more?.magic.slow ?? 1), now); scr.end(); }

addEventListener('resize', resize); addEventListener('orientationchange', () => setTimeout(resize, 200)); cv.addEventListener('webglcontextlost', e => { e.preventDefault(); $('#load').textContent = 'The graphics chip reset. Reload the page to carry on.'; $('#boot').hidden = false; });
(async () => {
  resize(); const bar = $('#loadbar'); const A = await loadAssets(k => { bar.style.transform = `scaleX(${k * .85})`; }); $('#load').textContent = 'Building the bay'; await new Promise(f => setTimeout(f, 30));
  world = new World(r, A, Q); forge(world); world.cast = new Cast(world, A.people, A.peopleB); sea = new Sea(world); player = new Player(world, input, snd); game = new Game(world, player, hud, snd, input); hud.g = game; new Crew(game); new Arms(game, sea); new Gear(game); new More(game); game.tale.lay(); sea.hunters = () => game.arms.sharks; game.crew.onLost = why => { hud.onQuit(); hud.lost(why); }; game.saved = cfg.save; game.onSave = s => { cfg.save = s; save(); }; player.cam.position.set(0, 16, 190); apply(); bar.style.transform = 'scaleX(.93)'; await new Promise(f => setTimeout(f, 30)); await r.compileAsync(world.scene, view); bar.style.transform = 'scaleX(1)';
  window.lowtide = { sea, world, player, game, hud, input, r, cfg, auto, gpu, tier, step, view, scr, eco }; eco(auto.eco); hud.title(cfg.save?.bank); $('#boot').classList.add('gone'); setTimeout(() => { $('#boot').hidden = true; }, 900); if (test) document.title = 'ready'; else requestAnimationFrame(frame);
})().catch(e => { console.error(e); $('#load').textContent = `The game could not load (${e.message}). Reload to try again.`; });
