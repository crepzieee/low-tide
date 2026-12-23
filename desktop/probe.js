// --probe: times each part of the picture on this machine. Runs inside the page, one frame at a time, waiting for the graphics chip after each.
(async () => { const FAST = window.__fast;
  const L = lowtide, r = L.r, gl = r.getContext(), w = L.world, G = L.game, p = L.player, O = G.sail, px = new Uint8Array(4), R = { gpu: L.gpu, tier: L.tier, cores: navigator.hardwareConcurrency, dpr: devicePixelRatio, win: [innerWidth, innerHeight], spots: {} };
  const nap = t => new Promise(f => setTimeout(f, t)), med = a => a.sort((x, y) => x - y)[a.length >> 1], real = async ms => { const t = []; let l = 0, e = performance.now() + ms; await new Promise(f => { const k = n => { if (l) t.push(n - l); l = n; performance.now() < e ? raf(k) : f(); }; raf(k); }); t.sort((a, b) => a - b); return { fps: +(1000 * t.length / t.reduce((a, b) => a + b, 0)).toFixed(1), med: +med(t).toFixed(1), p95: +t[t.length * .95 | 0].toFixed(1), max: +t.at(-1).toFixed(0), size: [L.scr.w, L.scr.h], eco: L.auto.eco, chip: L.auto.gpu, timer: !!L.scr.X }; };
  const raf = window.requestAnimationFrame.bind(window), size = mp => { if (FAST) mp *= .03; const k = Math.sqrt(mp * 1e6 / (innerWidth * innerHeight)); L.scr.size(innerWidth * k, innerHeight * k, smp); }; let smp = 2;
  const spots = { camp: () => {}, helm: () => { const b = O.ship; O.board(b); b.p.set(60, 0, -420); b.anchor = 0; b.sail = 1; b.speed = 9; b.yaw = 2.5; p.helm = p.locked = true; p.yaw = b.yaw + Math.PI; }, jungle: () => { O.leave(); p.ship = null; const s = w.sites['Green Hell']; p.p.set(s.x, w.ground(s.x, s.z + 40) + .3, s.z + 40); p.yaw = .4; } };
  const live = {}; for (const n in spots) { spots[n](); await nap(2500); live[n] = FAST ? 0 : await real(3500); }
  window.requestAnimationFrame = () => 0; await nap(100); L.auto.off = true; O.leave(); p.ship = null; p.helm = p.locked = false; const c = p.cam, js = L.step;
  const run = (cap = 1300) => { if (FAST) { cap = 1; } const all = [], cpu = []; const end = performance.now() + cap; let i = 0; while (i < 44 && (i < (FAST ? 4 : 5) || performance.now() < end)) { const a = performance.now(); js(1 / 60, a); const b = performance.now(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); if (i++ > 2) { all.push(performance.now() - a); cpu.push(b - a); } } return [+med(all).toFixed(1), +med(cpu).toFixed(1)]; };
  const hide = async (t, f) => { const l = []; w.scene.traverse(o => { if (o.isMesh && f(o)) { l.push([o, o.layers.mask]); o.layers.mask = 0; } }); const v = run(); for (const [o, m] of l) o.layers.mask = m; await nap(5); return [...v, l.length]; };
  const is = (...a) => o => a.some(q => q.test(o.name || ''));
  for (const n in spots) {
    spots[n](); size(1.05); for (let i = 0; i < (FAST ? 1 : 12); i++) js(1 / 60, performance.now()); const S = R.spots[n] = { live: live[n] }; S.base = run(); S.tris = r.info.render.triangles; S.calls = r.info.render.calls; const by = {}; const on = o => { for (let q = o; q; q = q.parent) if (!q.visible) return false; return true; }; w.scene.traverse(o => { if (o.isMesh && on(o)) { const k = (o.name || '?').replace(/\d.*/, ''); by[k] = (by[k] || 0) + Math.round((o.geometry.index?.count || 0) / 3 * (o.isInstancedMesh ? o.count : 1)); } }); S.by = Object.fromEntries(Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, 14));
    size(.3); S.small = run(); size(2.1); S.big = run(); size(1.05); await nap(5);
    { const q = r.render; r.render = () => {}; S.noDraw = run(500); r.render = q; }
    S.noGround = await hide('g', is(/^terrain/, /^isle/)); S.noSea = await hide('s', o => o === w.sea); S.noSky = await hide('k', o => o === w.sky); S.noPlants = await hide('p', is(/^(grass|palm|tree|bush|nana|coco|sgrape|weed)/)); S.noNamed = await hide('n', o => !!o.name && !/^(terrain|isle|grass|palm|tree|bush|nana|coco|sgrape|weed)/.test(o.name)); S.none = await hide('a', () => true);
    { const q = w.castShadows; w.castShadows = function (a, b) { this.shadowAt.set(1e9, 0, 0); q.call(this, a, b); }; S.shadowEach = run(); w.castShadows = function () { this.u.uShOn.value = 0; }; S.noShadow = run(); w.castShadows = q; w.shadowAt.set(1e9, 0, 0); }
    for (const n of [0, 2, 4]) { smp = n; size(1.05); S['msaa' + n] = run(700); } smp = 2; size(1.05);
    for (const n of [0, 1, 2]) { L.eco(n); size(.58); for (let i = 0; i < 9; i++) js(1 / 60, performance.now()); S['eco' + n] = run(700); }
    L.eco(0);
    await nap(20);
  }
  return R;
})()
