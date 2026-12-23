"""Trees with fruit, banana plants, low sea grape and beach grass, built from cards of painted leaves (gen_leaves.py).
Each tree has a near model, a far one, a few cards for the horizon and a plain solid shape that only throws the shadow.
usage: gen_trees.py <out.json>"""
import sys, json, base64, math, numpy as np
R = np.random.default_rng(9); pi = math.pi; V = lambda *a: np.array(a, float); U = lambda a, b: float(R.uniform(a, b)); un = lambda v: v / max(np.linalg.norm(v), 1e-9)
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode(); OUT = {}
TILE = lambda i, u, v: ((i % 2 + .004 + .992 * u) / 2, (i // 2 + .004 + .992 * v) / 2)
class Model:
    def __init__(s): s.m = {}
    def add(s, mat, P, N, UV, C, F): 
        q = s.m.setdefault(mat, [[], [], [], [], []]); n = sum(map(len, q[0])); q[0].append(np.array(P, float)); q[1].append(np.array(N, float)); q[2].append(np.array(UV, float)); q[3].append(np.array(C, float)); q[4].append(np.array(F, int) + n)
    def tube(s, pts, rad, n, col, mat='bark'):
        pts = [np.array(p, float) for p in pts]; P, N, T, C, F, L = [], [], [], [], [], 0
        for i, p in enumerate(pts):
            d = un(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); a = un(np.cross(d, V(.13, .02, 1))); b = np.cross(d, a); L += np.linalg.norm(p - pts[i - 1]) if i else 0
            for j in range(n + 1): t = j / n * 2 * pi; r = rad[i] * (1 + .07 * math.sin(j % n * 2.3 + i)); q = a * math.cos(t) + b * math.sin(t); P.append(p + q * r); N.append(q); T.append((L * .5, j / n * max(rad[0] * 6, .3))); C.append((*col, 1))
        for i in range(len(pts) - 1):
            for j in range(n): a = i * (n + 1) + j; F += [(a, a + 1, a + n + 1), (a + 1, a + n + 2, a + n + 1)]
        s.add(mat, P, N, T, C, F)
    def card(s, p, out, size, tile, shade, nrm, fold=.18, roll=0., mat='foliage'):
        """A spray of leaves growing from p along `out`, folded down its middle like a shallow roof."""
        out = un(out); a = un(np.cross(out, V(0, 1, 0)) + V(1e-4, 0, 0)); b = np.cross(a, out); a, b = a * math.cos(roll) + b * math.sin(roll), b * math.cos(roll) - a * math.sin(roll); w = size * .5; P, T = [], []
        for v, k in ((0, -.02), (1, 1.)):
            for u in (0, .5, 1): P.append(p + out * size * k + a * (u * 2 - 1) * w - b * abs(u * 2 - 1) * w * fold * 2 - V(0, 1, 0) * v * size * .10); T.append(TILE(tile, u, 1 - v))
        s.add(mat, P, [nrm] * 6, T, [(*shade, .15), (*shade, .15), (*shade, .15), (*shade, .8), (*shade, .8), (*shade, .8)], [(0, 1, 3), (1, 4, 3), (1, 2, 4), (2, 5, 4)])
    def quad(s, p, out, size, tile, shade, nrm, roll=0., mat='foliage'):
        out = un(out); a = un(np.cross(out, V(0, 1, 0)) + V(1e-4, 0, 0)); b = np.cross(a, out); a = a * math.cos(roll) + b * math.sin(roll); w = size * .5; s.add(mat, [p - a * w, p + a * w, p + out * size - a * w, p + out * size + a * w], [nrm] * 4, [TILE(tile, *q) for q in ((0, 1), (1, 1), (0, 0), (1, 0))], [(*shade, .15)] * 2 + [(*shade, .8)] * 2, [(0, 1, 2), (1, 3, 2)])
    def ball(s, p, r, sq, col, c2, n=7, k=5, axis=V(0, 1, 0), mat='fruit', pinch=0.):
        P, N, C, F = [], [], [], []; ax = un(axis); a = un(np.cross(ax, V(.3, .1, 1))); b = np.cross(ax, a)
        for i in range(k + 1):
            t = pi * i / k
            for j in range(n + 1): g = j / n * 2 * pi; q = a * math.cos(g) * math.sin(t) + b * math.sin(g) * math.sin(t); u = q + ax * math.cos(t); P.append(p + (q * (1 - pinch * max(0, math.cos(t))) + ax * math.cos(t) * sq) * r); N.append(un(q + ax * math.cos(t) / sq)); m = .5 + .5 * math.sin(g + p[0] * 9); C.append((*[x + (y - x) * m for x, y in zip(col, c2)], 1))
        for i in range(k):
            for j in range(n): e = i * (n + 1) + j; F += [(e, e + 1, e + n + 1), (e + 1, e + n + 2, e + n + 1)]
        s.add(mat, P, N, np.zeros((len(P), 2)), C, F)
    def out(s, name):
        P = np.concatenate([np.concatenate(q[0]) for q in s.m.values()]); N = np.concatenate([np.concatenate(q[1]) for q in s.m.values()]); T = np.concatenate([np.concatenate(q[2]) for q in s.m.values()]); C = np.concatenate([np.concatenate(q[3]) for q in s.m.values()]); I, G, o = [], [], 0
        for m, q in s.m.items(): f = np.concatenate(q[4]).ravel() + o; G.append([m, sum(len(i) for i in I), len(f)]); I.append(f); o += sum(map(len, q[0]))
        lo = P.min(0); sc = float((P.max(0) - lo).max()); um = float(max(np.abs(T).max(), 1e-3)); I = np.concatenate(I)
        OUT[name] = dict(n=len(P), p=b64(np.round((P - lo) / sc * 65535).astype(np.uint16)), u=b64(np.round(T / um * 32767).astype(np.int16)), um=um, nr=b64(np.concatenate([np.round(np.clip(N, -1, 1) * 127).astype(np.int8), np.zeros((len(P), 1), np.int8)], 1)), c=b64(np.round(np.clip(C / np.array([1.3, 1.3, 1.3, 1]), 0, 1) * 255).astype(np.uint8)), i=b64(I.astype(np.uint16)), g=G, lo=[float(x) for x in lo], sc=sc); print(name, len(P), 'verts', len(I) // 3, 'tris', [g[0] for g in G])
def crown(name, H, tile, seed, spread, flat, nc, size, bark, fruit=None):
    global R; R = np.random.default_rng(seed); top = V(U(-.4, .4), H * .52, U(-.4, .4)); near, far, tiny, cast, fr = Model(), Model(), Model(), Model(), Model(); trunk = [V(0, -.7, 0), V(.04, .25, .02), V(.10, H * .22, .12), top * .72 + V(0, 0, .12), top]; r0 = H * .036
    near.tube(trunk, [r0 * 1.9, r0 * 1.15, r0 * .92, r0 * .75, r0 * .55], 9, bark); far.tube(trunk, [r0 * 1.6, r0 * 1.1, r0 * .9, r0 * .7, r0 * .5], 5, bark); tiny.tube([trunk[0], trunk[-1]], [r0 * 1.2, r0 * .6], 3, bark); cast.tube(trunk, [r0 * 1.8, r0 * 1.1, r0 * .9, r0 * .7, r0 * .5], 5, bark); L = []; mid = V(0, H * .70, 0)
    for i in range(nc):
        a = i * 2.399 + U(-.25, .25); t = (i + .5) / nc; rr = spread * math.sqrt(t) * U(.82, 1.05); y = H * (.48 + .40 * (1 - t ** 1.4) * (1 if not flat else .8)) + U(-.25, .25); c = V(math.cos(a) * rr, y, math.sin(a) * rr); L.append((c, U(.85, 1.15) * spread * .40)); k1 = top * .85 + (c - top) * .35 + V(0, .12 * H * (.4 if flat else .15), 0); p0 = trunk[3] * .5 + top * .5 if i % 2 else top
        near.tube([p0, k1, c], [r0 * .42, r0 * .28, r0 * .10], 5, bark); (i % 2 == 0) and far.tube([p0, c], [r0 * .4, r0 * .12], 3, bark)
    cen = V(0, H * .62, 0); lum = lambda p, n: (lambda k: (k * .97, k, k * .92))(max(.30, min(1.15, .42 + .52 * max(0, n[1]) + .30 * min(1, np.linalg.norm((p - cen) * V(1, 1.4, 1)) / spread))) * U(.88, 1.10))
    for i, (c, q) in enumerate(L):
        def spot(): v = un(V(*R.normal(0, 1, 3))); v[1] = abs(v[1]) * 1.05 - .30; v = un(v); return c + v * V(1.15, .62, 1.15) * q * U(.25, .75), v
        for k in range(12):
            p, v = spot(); n = un(v * .55 + un(p - cen) * .6 + V(0, .45, 0)); near.card(p - v * size * .25, un(v + V(U(-.5, .5), U(-.35, .25), U(-.5, .5))), size * U(.85, 1.15), tile, lum(p, n), n, U(.05, .30), U(-.7, .7))
        for k in range(5): p, v = spot(); n = un(v * .5 + un(p - cen) * .6 + V(0, .5, 0)); far.quad(p - v * size * .5, un(v + V(U(-.3, .3), .1, U(-.3, .3))), size * 1.62, tile, lum(p, n), n, U(-.6, .6))
        cast.ball(c, q * .98, .62, (1, 1, 1), (1, 1, 1), 6, 4, mat='bark')
        if fruit:
            for k in range(2):
                a = U(0, 6.28); p = c + V(math.cos(a) * q * U(.5, 1.05), -q * U(.42, .62), math.sin(a) * q * U(.5, 1.05)); fr.tube([p + V(0, .42, 0), p], [.012, .010], 3, (.12, .15, .05), 'fruit')
                for j in range(1 + int(R.random() < .5)): o = p + V(U(-.09, .09) * j, -.13 - .05 * j, U(-.09, .09) * j); fr.ball(o, .115 * U(.9, 1.15), 1.28, *fruit, 6, 4, V(U(-.2, .2), 1, U(-.2, .2)))
    for k in range(12): a = k * 2.399; rr = spread * .72 * math.sqrt(k / 11); p = V(math.cos(a) * rr, H * (.50 if k > 4 else .70), math.sin(a) * rr); n = un(p - cen + V(0, .8, 0)); tiny.quad(p - V(0, spread * .45, 0), V(math.cos(a) * .3, 1, math.sin(a) * .3), spread * 1.15, tile, lum(p, n), n, a)
    near.out(name); far.out(name + '_far'); tiny.out(name + '_tiny'); cast.out(name + '_cast'); fruit and fr.out(name + '_fruit')
crown('tree0', 8.2, 0, 21, 3.5, False, 13, 1.55, (.62, .55, .46), ((.75, .20, .035), (.80, .52, .05)))
crown('tree1', 6.0, 1, 35, 3.1, True, 11, 1.40, (.72, .66, .58))
R = np.random.default_rng(5)
# ---- banana: a stem of rolled leaf bases, paddles that arch and split, one bunch hanging under a purple bud ----
def paddle(m, base, a, L, w, up, seg, shade):
    d = V(math.cos(a), 0, math.sin(a)); s = V(-d[2], 0, d[0]); e = up; p = np.array(base, float); P, N, T, C, F = [], [], [], [], []
    for i in range(seg + 1):
        t = i / seg; tg = d * math.cos(e) + V(0, 1, 0) * math.sin(e); nn = -d * math.sin(e) + V(0, 1, 0) * math.cos(e)
        for u in (0, .5, 1): k = u * 2 - 1; P.append(p + s * k * w - nn * abs(k) * w * .30 * (1 + t)); N.append(un(nn + s * k * .3 + V(0, .3, 0))); T.append(TILE(2, .5 + k * .49, 1 - t)); C.append((*[q * (.75 + .35 * t) for q in shade], .15 + .75 * t))
        p = p + tg * L / seg; e -= (.12 + .30 * t) * 6 / seg
    for i in range(seg):
        for j in range(2): q = i * 3 + j; F += [(q, q + 1, q + 3), (q + 1, q + 4, q + 3)]
    m.add('foliage', P, N, T, C, F)
near, far, cast, fr = Model(), Model(), Model(), Model(); H = 2.5
for m, n in ((near, 9), (far, 5), (cast, 5)): m.tube([V(0, -.4, 0), V(.03, .5, 0), V(.06, 1.5, .03), V(.05, H, .05)], [.19, .16, .125, .07], n, (.20, .24, .085), 'bark' if m is cast else 'fruit')
for i in range(10):
    a = i * 2.399 + U(-.2, .2); up = 1.42 - i * .115; L = U(2.0, 2.6); g = U(.85, 1.1); base = V(.05, H - .15 - i * .035, .05); st = base + V(math.cos(a) * .22, .42 * math.sin(up), math.sin(a) * .22); near.tube([base, st], [.045, .03], 4, (.16, .26, .06), 'fruit'); paddle(near, st, a, L, .40, up, 7, (g, g, g * .9)); (i % 1 == 0) and paddle(far, st, a, L, .40, up, 3, (g, g, g * .9)); cast.quad(st, V(math.cos(a), .15, math.sin(a)), L * .8, 2, (1, 1, 1), V(0, 1, 0), mat='bark')
stem = [V(.10, H - .05, .10), V(.34, H + .16, .30), V(.52, H - .12, .46), V(.55, H - .62, .49), V(.55, H - 1.18, .49)]; fr.tube(stem, [.035, .034, .032, .028, .022], 5, (.16, .22, .06), 'fruit'); fr.ball(stem[-1] + V(0, -.12, 0), .085, 1.7, (.16, .02, .07), (.30, .05, .10), 7, 5)
for h in range(5):
    y = H - .30 - h * .155
    for j in range(8): a = j / 8 * 2 * pi + h * .4; o = V(.545 + math.cos(a) * .045, y, .485 + math.sin(a) * .045); d = V(math.cos(a), 0, math.sin(a)); c = (.62, .50, .05) if h < 3 else (.36, .44, .07); fr.tube([o, o + d * .10 + V(0, .02, 0), o + d * .15 + V(0, .10, 0), o + d * .13 + V(0, .19, 0)], [.016, .026, .025, .010], 5, [q * U(.85, 1.1) for q in c], 'fruit')
near.out('nana'); far.out('nana_far'); cast.out('nana_cast'); fr.out('nana_fruit')
# ---- coconuts under the crown of the two palms ----
for k in range(2):
    m = Model(); HH = 7.5 + 2 * k; top = V(1.9 * (1 + .5 * k), HH - .4, .3 * math.sin(3))
    for i in range(9): a = i * 2.399; r = .27 + .06 * (i % 3); g = i % 3 != 0; p = top + V(math.cos(a) * r, -.34 - .15 * (i % 3), math.sin(a) * r); m.tube([top + V(0, -.05, 0), p + V(0, .1, 0)], [.018, .014], 3, (.35, .30, .14), 'fruit'); m.ball(p, .145, 1.18, (.17, .24, .05) if g else (.30, .17, .065), (.30, .33, .08) if g else (.20, .11, .045), 8, 6)
    m.out(f'coco{k}')
# ---- one of each, for the ground ----
m = Model(); m.ball(V(0, .11, 0), .12, 1.28, (.75, .20, .035), (.80, .52, .05), 10, 8, V(1, .2, 0)); m.out('fr_mango'); m = Model(); m.ball(V(0, .13, 0), .145, 1.15, (.30, .17, .065), (.20, .11, .045), 10, 8, V(1, .1, .3)); m.out('fr_coco'); m = Model()
for j in range(6): o = V(-.10 + j * .042, .05, 0); m.tube([o, o + V(.0, .03, .09), o + V(0, .02, .17), o + V(0, -.02, .23)], [.014, .026, .025, .010], 6, (.68, .52, .05), 'fruit')
m.out('fr_nana')
# ---- beach plants ----
m = Model()
for i in range(5): a = i * 1.257; m.quad(V(math.cos(a) * .10, -.05, math.sin(a) * .10), V(math.cos(a) * .35, 1, math.sin(a) * .35), U(.8, 1.15), 3, (.72, .78, .62), un(V(math.cos(a) * .3, 1, math.sin(a) * .3)), a)
m.out('dune'); m = Model(); f = Model(); c_ = Model()
for i in range(26): a = i * 2.399; r = .95 * math.sqrt(i / 26); h = .55 * (1 - (r / 1.1) ** 2); p = V(math.cos(a) * r, h * .4, math.sin(a) * r); n = un(p + V(0, .5, 0)); k = .62 + .5 * h; m.card(p, un(V(math.cos(a) * (.3 + r), .75, math.sin(a) * (.3 + r))), U(.75, 1.0), 1, (k, k, k * .95), n, U(.05, .3), U(-.6, .6))
for i in range(7): a = i * .9; r = .6 * (i > 0); n = un(V(math.cos(a) * r, .7, math.sin(a) * r)); f.quad(V(math.cos(a) * r * .8, -.1, math.sin(a) * r * .8), V(math.cos(a) * r, .8, math.sin(a) * r), 1.35, 1, (.9, .9, .85), n, a)
c_.ball(V(0, .25, 0), .95, .5, (1, 1, 1), (1, 1, 1), 7, 4, mat='bark'); m.out('sgrape'); f.out('sgrape_far'); c_.out('sgrape_cast')
json.dump(OUT, open(sys.argv[1], 'w'), separators=(',', ':'))
