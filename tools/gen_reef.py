"""Reef architecture: rock you can swim through, and the coral, sponges and glowing things that grow on it.
Rock is carved as a solid (mass minus winding tubes), wrapped, thinned, then baked: how much sky each point sees, how enclosed it is, where coral takes hold, where sand settles.
usage: gen_reef.py <web/a>   writes reef.json (models + where things grow on them) and reef.webp (polyps, brain maze, fan lace)"""
import sys, json, base64, math, numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import fast_simplification as fs
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
OUT = sys.argv[1]; R = np.random.default_rng(12); pi = math.pi; D = {}; SPOT = {}
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
G3 = [nd.gaussian_filter(R.standard_normal((64, 64, 64)), 1.3, mode='wrap') for _ in range(3)]; G3 = [g / g.std() for g in G3]
def noise(p, wl, o=3, s=0):
    r, a = 0, 1
    for k in range(o): r = r + a * nd.map_coordinates(G3[(s + k) % 3], [(p[i] * 4 / wl * 2 ** k + 17.3 * (s + 1) * (i + 1) + 9 * k) % 64 for i in range(3)], order=1, mode='wrap'); a *= .5
    return r / 1.15
def tube(p, pts, rad):
    """Distance to a round passage through these points; radius may change on the way."""
    d = np.full(p[0].shape, 1e9); P = np.array(pts, float); rad = np.broadcast_to(rad, len(P)).astype(float)
    for a, b, ra, rb in zip(P, P[1:], rad, rad[1:]): v = b - a; t = np.clip(sum((p[i] - a[i]) * v[i] for i in range(3)) / (v @ v), 0, 1); d = np.minimum(d, np.sqrt(sum((p[i] - a[i] - t * v[i]) ** 2 for i in range(3))) - (ra + (rb - ra) * t))
    return d
def spline(P, n=6):
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        for t in np.arange(n) / n: a, b, c, d = Q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [P[-1]])
ell = lambda p, c, r: (np.sqrt(sum(((p[i] - c[i]) / r[i]) ** 2 for i in range(3))) - 1) * min(r)
smin = lambda a, b, k: (lambda h: b * (1 - h) + a * h - k * h * (1 - h))(np.clip(.5 + .5 * (b - a) / k, 0, 1))
def carve(solid, hole, k=.7): return -smin(-solid, hole, k)
def rough(p, s=0): return .95 * noise(p, 9, 3, s) + .30 * noise(p, 2.6, 2, s + 4) + .55 * np.abs(noise(p, 5, 2, s + 1)) - .35 * np.sin(p[1] * 2.1 + noise(p, 7, 1, s + 2) * 1.5)
def pack(name, parts):
    """parts: [(material, positions, triangles, normals, colours, uvs)]"""
    P = np.concatenate([q[1] for q in parts]); lo, hi = P.min(0), P.max(0); s = float((hi - lo).max()); U = np.concatenate([q[5] if q[5] is not None else np.zeros((len(q[1]), 2)) for q in parts]); um = float(max(np.abs(U).max(), 1e-6)); N = np.concatenate([q[3] for q in parts]); C = np.concatenate([q[4] for q in parts]); g, idx, n, st = [], [], 0, 0
    for q in parts: f = np.asarray(q[2]).reshape(-1, 3) + n; idx.append(f.ravel()); g.append([q[0], st, f.size]); st += f.size; n += len(q[1])
    I = np.concatenate(idx); big = len(P) > 65535; D[name] = dict(n=len(P), lo=[round(float(x), 4) for x in lo], sc=round(s, 5), um=round(um, 5), cs=1, g=g, p=b64(np.round((P - lo) / s * 65535).astype(np.uint16)), u=b64(np.round(U / um * 32767).astype(np.int16)), nr=b64(np.c_[np.round(N * 127).astype(np.int8), np.zeros(len(P), np.int8)]), c=b64(np.round(np.clip(C, 0, 1) * 255).astype(np.uint8)), i=b64(I.astype(np.uint32 if big else np.uint16)), big=big); print(name, len(P), 'verts', len(I) // 3, 'tris', np.round(hi - lo, 1), flush=True)
def normals(v, f):
    n = np.zeros_like(v); c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for k in range(3): np.add.at(n, f[:, k], c)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def cone(k, lo): i = np.arange(k) + .5; z = 1 - i / k * (1 - lo); r = np.sqrt(1 - z * z); a = i * 2.39996; return np.stack([r * np.cos(a), r * np.sin(a), z], 1)
HEMI, SKY = cone(26, .05), cone(16, .72)
def rock(name, lo, hi, h, f, tris, far, cut=None, want=(60, 60, 20), gap=1.1, extra=None):
    lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi - lo) / h).astype(int) + 1; p = np.stack(np.mgrid[0:n[0], 0:n[1], 0:n[2]]).astype(float) * h + lo[:, None, None, None]; d = f(p); d[0] = d[-1] = d[:, 0] = d[:, -1] = d[:, :, 0] = d[:, :, -1] = 1.; l, k = nd.label(d < 0); 
    if k > 1: big = np.argmax(np.bincount(l.ravel())[1:]) + 1; d = np.where((d < 0) & (l != big), .5, d)
    v, t, _, _ = marching_cubes(d.astype(np.float32), 0.); v = v * h + lo; t = t[:, ::-1]
    if ((v[t].mean(1) - v.mean(0)) * np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])).sum() < 0: t = t[:, ::-1]
    tree = BVHTree.FromPolygons(v[::1].tolist(), t.tolist())
    if cut is not None: t = t[~cut(v[t].mean(1))]; u, i = np.unique(t, return_inverse=True); v, t = v[u], i.reshape(-1, 3)
    for tag, q in (('', tris), ('_far', far)):
        k_ = 10 / np.ptp(v, 0).max(); a, b = fs.simplify((v * k_).astype(np.float32), t.astype(np.int32), target_reduction=max(0., 1 - q / len(t)), agg=5); a = a.astype(float) / k_; nn = normals(a, b); ao, sky = np.empty(len(a)), np.empty(len(a))
        for i, (x, m) in enumerate(zip(a, nn)):
            o = Vector(x + m * .35); z = Vector(m); tx = z.orthogonal().normalized(); ty = z.cross(tx); w = 0.
            for e in HEMI: r = tree.ray_cast(o, tx * e[0] + ty * e[1] + z * e[2], 11.); w += 1 if r[0] is None else r[3] / 11. * .8
            ao[i] = w / len(HEMI); w = 0
            for e in SKY: w += tree.ray_cast(o, Vector((e[0], e[2], e[1])), 60.)[0] is None
            sky[i] = w / len(SKY)
        P = a.T.reshape(3, -1, 1); no = noise(P, 7, 2, 3)[:, 0]; cor = ss(.25, .7, sky) * ss(-.7, .5, no + nn[:, 1] * .6); sand = ss(.62, .9, nn[:, 1]) * ss(.55, .15, sky + .15 * no); pack(name + tag, [('reefrock', a, b, nn, np.stack([sky, cor, sand, ao], 1), None)])
        if tag: continue
        tr = a[b]; c = np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0]); A = np.linalg.norm(c, axis=1); c /= A[:, None]; CA = np.cumsum(A) / A.sum(); S = []; kd = []
        for typ, cond, num, dist in (('top', lambda y, s, o: y > .55 and s > .5, want[0], gap), ('side', lambda y, s, o: -.5 < y < .55 and s > .22, want[1], gap), ('in', lambda y, s, o: s < .13 and o > .2 and (y > .7 or y < -.55), want[2], 1.7)):
            got = 0
            for _ in range(30000):
                if got >= num: break
                i = min(int(np.searchsorted(CA, R.random())), len(A) - 1); r1, r2 = R.random(2); r1 = math.sqrt(r1); q = tr[i, 0] * (1 - r1) + tr[i, 1] * r1 * (1 - r2) + tr[i, 2] * r1 * r2; s = sky[b[i]].mean(); oo = ao[b[i]].mean()
                if not cond(c[i, 1], s, oo) or (extra and not extra(q)) or any(np.sum((q - k) ** 2) < dist * dist for k in kd): continue
                kd.append(q); got += 1; S.append([typ, *[round(float(x), 2) for x in (*q, *c[i], R.random())]])
        SPOT[name] = S; print('  spots', {k: sum(s[0] == k for s in S) for k in ('top', 'side', 'in')})
MOD = {}   # things the game needs to know about each: air vents, chest places, a line to swim along
# ---- a long reef ridge with a passage winding through it, two skylights and a side window ----
T1 = spline([(-24, 1.6, 1), (-17, 2.4, .5), (-10, 2.6, -3), (-3, 2.2, -1.2), (4, 3.0, 2.6), (11, 2.8, 1.2), (17, 3.6, -2.4), (24, 3.2, -3)])
def tunnel(p):
    c = 1.6 * np.sin(p[0] * .13); b = ell([p[0], p[1], p[2] - c * .6], (0, 0, 0), (22.5, 8.6, 7.6)); b = np.minimum(b, ell(p, (-9, 5, -2), (7, 5.5, 5.5))); b = np.minimum(b, ell(p, (12, 5.5, 1), (8, 5, 5))) + rough(p, 0) * 1.05
    w = noise(p, 4.5, 2, 5) * .42; h = tube(p, T1, [2.5] + [2.05 + .55 * math.sin(i * .9) for i in range(len(T1) - 2)] + [2.6]) + w; h = np.minimum(h, tube(p, [(-9, 2.6, -3), (-8, 12, -1)], [1.3, 2.4]) + w); h = np.minimum(h, tube(p, [(10, 3, 1.6), (12.5, 13, 3)], [1.1, 2.]) + w); h = np.minimum(h, tube(p, [(4, 3, 2.6), (5, 3.4, 12)], [1.3, 2.]) + w); return carve(b, h)
rock('rk_tunnel', (-27, -3, -11), (27, 13, 11), .42, tunnel, 6200, 1300, cut=lambda c: c[:, 1] < -1.6, want=(75, 80, 26)); MOD['rk_tunnel'] = dict(vents=[[-9.2, .6, -3]], chests=[[4.2, 1.2, 2.2]], path=T1[::3].round(1).tolist())
# ---- a head of rock riddled with holes ----
def cheese(p):
    b = np.minimum(ell(p, (0, 2.5, 0), (8.6, 7.6, 8.2)), ell(p, (5, 0, 5), (6.5, 5, 6))) + rough(p, 6) * .95; w = noise(p, 4, 2, 8) * .35
    h = tube(p, spline([(-12, 3, -1), (-4, 2.8, 0), (3, 3.6, 1), (12, 4.6, 3)]), 1.65) + w
    for q, r in (([(-2, 3, -12), (-.5, 3.2, -3), (1, 3.4, 4), (3, 2.2, 13)], 1.75), ([(1, 3.5, 0), (-1.2, 7, 1), (-2, 13, 2)], 1.55), ([(-9, 7, 6), (-3, 6.6, 3), (3, 7.2, -2), (9, 7.6, -7)], 1.3)): h = np.minimum(h, tube(p, spline(q), r) + w)
    return carve(b, np.minimum(h, ell(p, (.4, 3.3, .6), (3.3, 2.5, 3.1)) + w), .6)
rock('rk_holes', (-12, -3, -12), (14, 12.5, 14), .36, cheese, 4600, 900, cut=lambda c: c[:, 1] < -1.6, want=(45, 60, 14)); MOD['rk_holes'] = dict(vents=[[.4, 1.4, .8]], chests=[[.9, 1.6, -.9]], path=spline([(-12, 3, -1), (-4, 2.8, 0), (3, 3.6, 1), (12, 4.6, 3)])[::3].round(1).tolist())
# ---- a natural bridge ----
def arch(p):
    b = tube(p, spline([(-9.5, -3, .6), (-8.4, 3, 0), (-4.6, 8.0, -.5), (.6, 9.4, 0), (5.4, 7.6, .5), (8.4, 2.6, .3), (9.6, -3, -.4)]), 1) - 1.7 - .9 * ss(4, 0, p[1]); b = np.minimum(b, ell(p, (-9.6, 0, .5), (4.6, 4.4, 4.2))); b = np.minimum(b, ell(p, (9.4, -.5, -.2), (4.2, 3.6, 4.8))); return b + rough(p, 9) * .75
rock('rk_arch', (-16, -3, -7), (16, 13, 7), .36, arch, 2600, 520, cut=lambda c: c[:, 1] < -1.6, want=(26, 46, 0)); MOD['rk_arch'] = dict(vents=[], chests=[], path=[[0, 3, -9], [0, 3, 9]])
# ---- pillars and shelves for walls and drop-offs ----
def spire(p): r = 4.3 + .9 * np.sin(p[1] * .42 + 1) - .06 * p[1] + 1.8 * ss(4, -3, p[1]); return (np.hypot(p[0] - .8 * np.sin(p[1] * .21), p[2] - .7 * np.cos(p[1] * .17)) - r) * .8 + np.maximum(p[1] - 17.5, 0) * .9 + rough(p, 13) * .6
rock('rk_spire', (-9, -4, -9), (9, 21, 9), .42, spire, 1900, 380, cut=lambda c: c[:, 1] < -2.6, want=(14, 60, 0)); MOD['rk_spire'] = dict(vents=[], chests=[], path=[])
# ---- the deep hole: a round throat in the reef that drops into a cavern, with a second way out ----
def hole(p):
    r = np.hypot(p[0], p[2]); b = np.maximum(r - 27.5, p[1] - 1.2 * np.exp(-((r - 9) / 3.6) ** 2) * (1 + .6 * noise(p, 6, 2, 3)) + .5 - .9 * ss(20, 27, r) * 0) ; b = np.maximum(b, -36.5 - p[1]) + rough(p, 16) * .62
    w = noise(p, 6, 3, 2) * .85; y = p[1]; rad = 6.6 - 1.7 * ss(-2, -11, y) + 1.0 * np.sin(y * .55) * ss(-1, -4, y) + 2.2 * ss(-2.4, 2, y); h = np.maximum(np.hypot(p[0] - .8 * np.sin(y * .23), p[2] - .9 * np.sin(y * .17 + 1)) - rad, -22 - y) + w * .8
    h = smin(h, ell(p, (1.5, -26.0, -1), (18.5, 7.4, 15.5)) + w * 1.1, 2.2); h = smin(h, ell(p, (-11, -27.5, 9), (8.5, 5, 8)) + w, 1.5)
    h = np.minimum(h, tube(p, spline([(12, -25, -6), (18.5, -21, -9), (20.5, -14.5, -4), (18, -9, 3), (15.5, -4.5, 8), (15, 3, 11)]), [2.3] * 24 + [2.2] * 6 + [2.6]) + w * .5)
    h = np.minimum(h, tube(p, [(4, -11, 0), (15, -11.5, -1), (19.5, -12.5, -3)], [1.7, 1.45, 1.8]) + w * .4)                    # a window from the throat to the side stair
    pil = np.minimum(np.hypot(p[0] - 9, p[2] - 5) - 1.5 - .05 * (y + 26) ** 2, np.hypot(p[0] + 7, p[2] + 6) - 1.2 - .06 * (y + 26) ** 2) + w * .6; h = np.maximum(h, -np.where(y < -17, pil, 9)); return carve(b, h, .9)
rock('rk_hole', (-28.5, -37.5, -28.5), (28.5, 5, 28.5), .56, hole, 12500, 2400, cut=lambda c: ((np.hypot(c[:, 0], c[:, 2]) > 25) & (c[:, 1] < -2.6)) | (c[:, 1] < -35.2), want=(95, 90, 74), extra=lambda q: q[1] > -34.5); MOD['rk_hole'] = dict(vents=[[-9, -31.4, 7], [8.5, -31.6, -5]], chests=[[-12.5, -31, 10], [4, -32.2, -9]], path=[[0, 4, 0], [0, -8, 0], [.6, -16, 0], [1, -24, -1], [12, -25, -6], [18.5, -21, -9], [20.5, -14.5, -4], [18, -9, 3], [15.5, -4.5, 8], [15, 4, 11]])

# ==== what grows on it. Shapes follow how the real ones build: staghorn forks upward with pale growing tips, table coral spreads one flat plate, brain coral is a dome, sponges are open chimneys ====
class M:
    def __init__(s): s.p = {}
    def add(s, mat, v, f, c, uv=None, n=None): v = np.asarray(v, float); f = np.asarray(f, int).reshape(-1, 3); s.p.setdefault(mat, []).append((v, f, normals(v, f) if n is None else np.asarray(n, float), np.asarray(c, float), np.zeros((len(v), 2)) if uv is None else np.asarray(uv, float)))
    def grid(s, mat, rows, cols, uv=None, wrap=True):
        k, n = len(rows), len(rows[0]); f = []
        for i in range(k - 1):
            for j in range(n if wrap else n - 1): q = (j + 1) % n; a, b, c, d = i * n + j, i * n + q, (i + 1) * n + q, (i + 1) * n + j; f += [(a, c, b), (a, d, c)]
        s.add(mat, np.concatenate(rows), f, np.concatenate(cols), None if uv is None else np.concatenate(uv))
    def tube(s, mat, P, rad, n, cols, cap=False):
        P = np.asarray(P, float); x = None; rows, cs, uv = [], [], []; L = 0; a = np.arange(n) / n * 2 * pi
        for i, p in enumerate(P):
            d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; x = np.cross(d, (.31, .2, .93)) if x is None else x - d * (x @ d); x = x / np.linalg.norm(x); y = np.cross(d, x); L += np.linalg.norm(p - P[i - 1]) if i else 0; r = rad[i] if hasattr(rad, '__len__') else rad; rows.append(p + r * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y)); cs.append(np.tile(cols[i], (n, 1))); uv.append(np.stack([a / 6.28, np.full(n, L)], 1))
        if cap: rows.append(np.tile(P[-1] + d * (rad[-1] if hasattr(rad, '__len__') else rad) * .5, (n, 1))); cs.append(cs[-1]); uv.append(uv[-1])
        s.grid(mat, rows, cs, uv)
    def done(s, name): pack(name, [(m, np.concatenate([q[0] for q in l]), np.concatenate([q[1] + o for q, o in zip(l, np.cumsum([0] + [len(q[0]) for q in l[:-1]]))]), np.concatenate([q[2] for q in l]), np.concatenate([q[3] for q in l]), np.concatenate([q[4] for q in l])) for m, l in s.p.items()])
mix = lambda a, b, t: np.array(a) * (1 - t) + np.array(b) * t
def stag(name, col, tip, H, spread, n0, seed, lod=0):
    r = np.random.default_rng(seed); b = M(); sides = 3 if lod else 5
    def grow(p, d, L, rad, k, y0):
        m = 2 if lod else 3; P = [p]; 
        for i in range(m): d = d + r.normal(0, .10, 3) + np.array([0, .10, 0]); d /= np.linalg.norm(d); P.append(P[-1] + d * L / m)
        last = k == 0; cs = []
        for i in range(m + 1): t = i / m; h = np.clip(P[i][1] / H, 0, 1); cs.append([*mix(col, tip, (t ** 2 if last else .15 * t)), .28 + .72 * h])
        b.tube('reef', P, [rad * (1 - (.62 if last else .22) * i / m) for i in range(m + 1)], sides, cs, not lod)
        if last: return
        for _ in range(2): a = r.uniform(0, 6.28); e = d * .75 + np.array([math.cos(a) * spread, .35, math.sin(a) * spread]) * .75; grow(P[-1] - d * rad * .5, e / np.linalg.norm(e), L * r.uniform(.68, .9), rad * .74, k - 1, y0)
    for i in range(n0): a = i / n0 * 6.28 + r.uniform(-.3, .3); d = np.array([math.cos(a) * spread, .85, math.sin(a) * spread]); q = np.array([math.cos(a), 0, math.sin(a)]) * .06 * n0 * .5 * H; grow(q + [0, -.05, 0], d / np.linalg.norm(d), H * .42, H * .052, (1 if name.startswith('c_finger') else 2) if not lod else 1, 0)
    b.done(name)
stag('c_stagA', (.50, .33, .13), (.95, .86, .66), .85, .75, 8, 1); stag('c_stagA_far', (.50, .33, .13), (.95, .86, .66), .85, .75, 8, 1, 1); stag('c_stagB', (.17, .20, .52), (.72, .72, .98), .70, .95, 8, 2); stag('c_stagB_far', (.17, .20, .52), (.72, .72, .98), .70, .95, 8, 2, 1); stag('c_finger', (.62, .16, .30), (.98, .70, .74), .50, .45, 11, 3); stag('c_finger_far', (.62, .16, .30), (.98, .70, .74), .50, .45, 9, 3, 1)
def table(name, col, tip, W, lod=0):
    r = np.random.default_rng(5); b = M(); n = 12 if lod else 26; k = 3 if lod else 6; a = np.arange(n) / n * 2 * pi; edge = 1 + .16 * np.sin(a * 3 + 1) + .09 * np.sin(a * 5) + r.uniform(-.05, .05, n); top = []; ct = []; bot = []; cb = []; H = W * .42
    b.tube('reef', [(0, -.1, 0), (.02, H * .4, .02), (.0, H * .8, 0), (0, H, 0)], [W * .16, W * .09, W * .11, W * .22], 5 if lod else 9, [[*mix(col, (0, 0, 0), .4), .4]] * 4)
    for i in range(k + 1): q = i / k; y = H + W * (.10 * q ** 2); top.append(np.stack([np.cos(a) * W * q * edge, np.full(n, y) + r.uniform(-.012, .02, n) * W, np.sin(a) * W * q * edge], 1)); ct.append(np.tile([*mix(col, tip, .15 + .85 * ss(.72, 1, q)), .75 + .25 * q], (n, 1)))
    for i in range(k, -1, -1): q = i / k; bot.append(np.stack([np.cos(a) * W * q * edge * .97, np.full(n, H + W * (.10 * q ** 2) - W * (.045 + .10 * (1 - q))), np.sin(a) * W * q * edge * .97], 1)); cb.append(np.tile([*mix(col, (0, 0, 0), .45), .25 + .3 * q], (n, 1)))
    b.grid('reef', top + bot, ct + cb)
    if not lod:
        for _ in range(120): q = math.sqrt(r.random()) * .96; g = r.uniform(0, 6.28); e = np.interp(g, a, edge); y = H + W * .10 * q * q; x, z = math.cos(g) * W * q * e, math.sin(g) * W * q * e; h = W * r.uniform(.05, .11); b.tube('reef', [(x, y, z), (x * 1.02 + r.normal(0, .01), y + h, z * 1.02)], [W * .022, W * .010], 4, [[*mix(col, tip, .2), .8], [*tip, 1]])
    b.done(name)
table('c_table', (.30, .22, .09), (.60, .50, .26), .85); table('c_table_far', (.30, .22, .09), (.60, .50, .26), .85, 1)
def dome(name, col, W, lod=0, mat='brain'):
    b = M(); n = 12 if lod else 24; k = 4 if lod else 9; a = np.arange(n) / n * 2 * pi; r = np.random.default_rng(8); ph = r.uniform(0, 6.28, 4); rows, cs = [], []
    for i in range(k + 1): t = i / k * pi * .56; q = math.sin(pi * .56 - t); y = math.cos(pi * .56 - t); lump = 1 + .07 * np.sin(a * 2 + ph[0] + y * 2) + .05 * np.sin(a * 3 + ph[1] - y * 3); rows.append(np.stack([np.cos(a) * W * q * lump, np.full(n, W * .78 * (y + .12)) * (1 + .04 * np.sin(a * 2 + ph[2])), np.sin(a) * W * q * lump], 1)); cs.append(np.tile([*col, .35 + .65 * ss(-.1, .5, y)], (n, 1)))
    b.grid(mat, rows, cs); b.done(name)
dome('c_brain', (.40, .42, .13), .62); dome('c_brain_far', (.40, .42, .13), .62, 1); dome('c_star', (.52, .27, .12), .52, 0, 'reef'); dome('c_star_far', (.52, .27, .12), .52, 1, 'reef')
def plates(name, col, tip, W, lod=0):
    """Leaf coral: thin cups that overlap like roof tiles."""
    b = M(); r = np.random.default_rng(4); m = 7 if lod else 13; k = 2 if lod else 4
    for j in range(6 if lod else 11):
        a0 = j * 2.4; h = .05 + .06 * j * W; w = W * (1 - .055 * j); L = W * (.95 - .05 * j); rows, cs = [], []
        for i in range(k + 1): t = i / k; g = np.linspace(-1, 1, m); wav = .06 * W * np.sin(g * 9 + j * 2) * t * t; A = a0 + g * (.45 + .45 * t); q = L * (.12 + .88 * t) * (1 - .12 * g * g * t); rows.append(np.stack([np.cos(A) * q, h + W * .42 * t ** 1.6 + wav, np.sin(A) * q], 1)); cs.append(np.tile([*mix(col, tip, ss(.7, 1, t)), .3 + .7 * t], (m, 1)))
        b.grid('reef', rows, cs, None, False)
    b.done(name)
plates('c_plate', (.48, .20, .34), (.92, .74, .80), .62); plates('c_plate_far', (.48, .20, .34), (.92, .74, .80), .62, 1)
def sponge(name, col, tubes, lod=0, seed=1, barrel=False):
    b = M(); r = np.random.default_rng(seed); n = 7 if lod else (18 if barrel else 11)
    for i in range(tubes):
        a = i * 2.4; d = (.0 if barrel else .10 + .05 * i); H = (1.0 if barrel else r.uniform(.45, 1.0)); w = .36 if barrel else r.uniform(.085, .125); lean = r.uniform(.05, .3); x0, z0 = math.cos(a) * d, math.sin(a) * d; rows, cs = [], []; A = np.arange(n) / n * 2 * pi; prof = [(0, .62), (.25, .86), (.55, 1.05), (.85, 1.0), (.97, 1.02), (1, .90), (.96, .74), (.6, .62), (.3, .2)] if barrel else [(-.05, .7), (.3, .92), (.7, 1.0), (.94, 1.13), (1, 1.04), (.97, .80), (.7, .66), (.35, .3)]
        if lod: prof = prof[::2] if not barrel else [prof[q] for q in (0, 2, 4, 5, 7)]
        for q, (y, k) in enumerate(prof):
            ins = q > len(prof) * .62; rib = 1 + (.09 * np.cos(A * (9 if n > 17 else 4)) if barrel and not ins else .05 * np.sin(A * 3 + y * 9 + i)); rows.append(np.stack([x0 + math.cos(a) * lean * y * H + np.cos(A) * w * k * rib, np.full(n, y * H), z0 + math.sin(a) * lean * y * H + np.sin(A) * w * k * rib], 1)); cs.append(np.tile([*mix(col, (0, 0, 0), .72 if ins else 0) * (.7 + .5 * y), .12 if ins else .4 + .6 * y], (n, 1)))
        b.grid('sponge', rows, cs)
    b.done(name)
sponge('c_tubes', (.62, .40, .05), 6); sponge('c_tubes_far', (.62, .40, .05), 5, 1); sponge('c_tubesB', (.38, .12, .46), 5, 0, 7); sponge('c_tubesB_far', (.38, .12, .46), 4, 1, 7); sponge('c_barrel', (.50, .19, .12), 1, 0, 3, True); sponge('c_barrel_far', (.50, .19, .12), 1, 1, 3, True)
def fan(name, col, W, lod=0):
    """A sea fan is a net on ribs, standing across the current. The net is in the texture."""
    b = M(); m = 5 if lod else 9; r = np.random.default_rng(3); rows, cs, uv = [], [], []
    for i in range(m): v = i / (m - 1); u = np.linspace(-1, 1, m); w = W * .80 * np.sin(np.clip(v * .86 + .10, 0, 1) * pi) ** .62; x = u * w; y = W * 1.25 * v * (1 - .06 * u * u); z = .10 * W * (u * u - .3) + .05 * W * np.sin(u * 3 + v * 4); rows.append(np.stack([x, y, z], 1)); cs.append(np.tile([*mix(col, (1, 1, 1), .10 * v), .5 + .5 * v], (m, 1))); uv.append(np.stack([u * .5 + .5, np.full(m, v)], 1))
    b.grid('fan', rows, cs, uv, False)
    if not lod:
        for s in (-1, -.5, 0, .5, 1): b.tube('fanrib', [(0, -.05, 0), (s * W * .18, W * .3, 0), (s * W * .42, W * .72, .02), (s * W * .55, W * 1.02, .04)], [W * .030, W * .020, W * .012, W * .004], 4, [[*mix(col, (0, 0, 0), .3), .6]] * 4)
    b.done(name)
fan('c_fan', (.56, .10, .30), .85); fan('c_fan_far', (.56, .10, .30), .85, 1); fan('c_fanB', (.78, .40, .06), .70); fan('c_fanB_far', (.78, .40, .06), .70, 1)
def anem(name, col, tip, lod=0):
    b = M(); r = np.random.default_rng(6); b.tube('reef', [(0, -.05, 0), (0, .10, 0), (0, .16, 0)], [.17, .15, .22], 6 if lod else 10, [[*mix(col, (0, 0, 0), .4), .5]] * 3)
    for i in range(16 if lod else 54): q = math.sqrt((i + .5) / (16 if lod else 54)); a = i * 2.4; x, z = math.cos(a) * q * .22, math.sin(a) * q * .22; L = r.uniform(.17, .27); o = .25 + q * .85; P = [(x, .15, z), (x + math.cos(a) * L * o * .4, .15 + L * .55, z + math.sin(a) * L * o * .4), (x + math.cos(a + .4) * L * o, .15 + L * (1 - .3 * q), z + math.sin(a + .4) * L * o)]; b.tube('tent', P, [.014 * (1.7 if lod else 1), .012 * (1.7 if lod else 1), .016 * (1.4 if lod else 1)], 3 if lod else 4, [[*col, .45], [*col, .8], [*tip, 1]], not lod)
    b.done(name)
anem('c_anem', (.46, .30, .18), (.86, .50, .78)); anem('c_anem_far', (.46, .30, .18), (.86, .50, .78), 1)
# lights of the deep: our own species. Alpha is how brightly each part glows.
def caps(name, lod=0):
    b = M(); r = np.random.default_rng(9); n = 8 if lod else 12
    for i in range(3 if lod else 5):
        a = i * 2.1; d = .0 if i == 0 else r.uniform(.16, .34); H = r.uniform(.22, .62); w = H * r.uniform(.42, .6); x, z = math.cos(a) * d, math.sin(a) * d; b.tube('glow', [(x, -.04, z), (x + .02, H * .5, z), (x, H, z)], [.028, .020, .024], 3 if lod else 5, [[.05, .16, .22, .15], [.06, .30, .40, .35], [.1, .5, .6, .7]]); A = np.arange(n) / n * 2 * pi; rows, cs = [], []
        for q, y, g, c in ((.02, .16, .55, (.10, .60, .72)), (.45, .12, .40, (.08, .42, .62)), (.85, .02, .55, (.10, .62, .74)), (1.0, -.10, 1., (.35, 1., .95)), (.86, -.08, .95, (.25, .95, .95)), (.2, -.02, .75, (.12, .7, .8))): rows.append(np.stack([x + np.cos(A) * w * q, np.full(n, H + y * w * 1.6), z + np.sin(A) * w * q], 1)); cs.append(np.tile([*c, g], (n, 1)))
        b.grid('glow', rows, cs)
    b.done(name)
caps('g_caps'); caps('g_caps_far', 1)
def vine(name, lod=0):
    """Hangs down from a roof (grows along +y of its root, which points out of the rock)."""
    b = M(); r = np.random.default_rng(10)
    for i in range(3 if lod else 5):
        a = i * 1.9; L = r.uniform(.8, 2.3); d = .05 + .10 * i; P = [(math.cos(a) * d + .05 * math.sin(t * 5 + i), L * t, math.sin(a) * d + .05 * math.cos(t * 4 + i)) for t in np.linspace(0, 1, 4 if lod else 7)]; b.tube('glow', P, .010 if not lod else .016, 3, [[.10, .06, .18, .12]] * len(P))
        for t in ((.6, 1) if lod else (.35, .55, .72, .86, 1.)):
            c = np.array([np.interp(t, np.linspace(0, 1, len(P)), [q[k] for q in P]) for k in range(3)]); w = .035 + .035 * t; n = 4 if lod else 6; A = np.arange(n) / n * 2 * pi; b.grid('glow', [np.stack([c[0] + np.cos(A) * w * q, np.full(n, c[1] + y * w * 1.5), c[2] + np.sin(A) * w * q], 1) for q, y in ((.05, -1), (.8, -.5), (1, .1), (.6, .8), (.05, 1.2))], [np.tile([*k, g], (n, 1)) for k, g in (((.4, .1, .6), .4), ((.75, .2, .95), .8), ((1, .45, .95), 1), ((.9, .35, 1), .9), ((.6, .2, .8), .6))])
    b.done(name)
vine('g_vine'); vine('g_vine_far', 1)

# ==== texture: red = polyps, green = brain maze, blue = fan net ====
N = 512; q = R.random((620, 2)); pts = np.concatenate([q + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]) * N; kd = cKDTree(pts); Y, X = np.mgrid[0:N, 0:N]; d, _ = kd.query(np.stack([X, Y], -1), k=2); f1, f2 = d[..., 0], d[..., 1]; e = f2 - f1; pol = ss(0, 6, e) * (.55 + .45 * ss(2.5, 6.5, f1) + .0) * 1.; pol = np.clip(pol - .30 * np.exp(-(f1 / 3.2) ** 2), 0, 1)
w = np.fft.fft2(R.standard_normal((N, N))); fx = np.fft.fftfreq(N)[:, None] * N; fy = np.fft.fftfreq(N)[None] * N; fr = np.hypot(fx, fy); m = np.fft.ifft2(w * np.exp(-((fr - 22) / 2.6) ** 2)).real; m /= m.std(); maze = ss(-.55, .55, m) * (.8 + .2 * ss(.2, 1.4, np.abs(m)))
q2 = R.random((900, 2)); pts = np.concatenate([q2 + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]) * N * [1, 1]; d, _ = cKDTree(pts * [1, .6]).query(np.stack([X, Y * .6], -1), k=2); net = 1 - ss(1.2, 3.0, d[..., 1] - d[..., 0])
Image.fromarray((np.clip(np.stack([pol, maze, net], -1), 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/reef.webp', quality=88, method=6)
json.dump(dict(geo=D, spots=SPOT, mod=MOD), open(f'{OUT}/reefs.json', 'w'), separators=(',', ':')); import os; print(os.path.getsize(f'{OUT}/reefs.json'))
