"""Everything that is not rock, terrain or the galleon."""
import sys, math, numpy as np, bl, bpy
from mathutils import Matrix, Vector
from skimage.measure import marching_cubes
import os
LITE = bool(os.environ.get('LITE'))   # browser build: thinner foliage, fewer coins
O, BL = sys.argv[1:3]; R = np.random.default_rng(5); bl.reset(); T = Matrix.Translation
def Rot(a, ax): return Matrix.Rotation(a, 4, ax)
WHITE = [1, 1, 1, 1]
class B:
    """mesh builder, one per material, joined at the end"""
    def __init__(s, name): s.name, s.d, s.sm = name, {}, {}
    def add(s, mat, v, f, uv=None, c=WHITE, m=None, smooth=True):
        k = (mat, smooth); D = s.d.setdefault(k, [[], [], [], []]); n = len(D[0]); D[0] += [((m @ Vector(p)) if m else Vector(p))[:] for p in v]; D[1] += [[i + n for i in q] for q in f]
        if uv is None: uv = [(v[i][0] + v[i][2] * .37, v[i][1] + v[i][2] * .63) for q in f for i in q]
        D[2] += [tuple(u) for u in uv]; D[3] += [c] * len(v) if not isinstance(c[0], (list, tuple)) else c
    def box(s, mat, m, x, y, z, c=None, sc=.5):
        c = c or tone(); o = R.uniform(0, 1, 2); x, y, z = x / 2, y / 2, z / 2; v, f, u = [], [], []; ax = int(np.argmax([x, y, z]))
        for a, sg in ((0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1)):
            i, j = [(1, 2), (2, 0), (0, 1)][a]; q = []
            for p, r in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                e = [0, 0, 0]; e[a] = sg; e[i] = p; e[j] = r; q.append([e[0] * x, e[1] * y, e[2] * z])
            if sg < 0: q = q[::-1]
            n = len(v); v += q; f.append([n, n + 1, n + 2, n + 3]); l = ax if ax != a else i; w = ({0, 1, 2} - {a, l}).pop(); u += [(o[0] + p[l] * sc, o[1] + p[w] * sc) for p in q]
        s.add(mat, v, f, u, c, m, False)
    def beam(s, mat, p, q, w, h, c=None, up=(0, 1, 0)):
        p, q = Vector(p), Vector(q); d = q - p; L = d.length; d.normalize(); x = Vector(up).cross(d)
        if x.length < 1e-3: x = Vector((1, 0, 0))
        x.normalize(); m = Matrix((x, d.cross(x), d)).transposed().to_4x4(); m.translation = (p + q) / 2; s.box(mat, m, w, h, L, c)
    def lathe(s, mat, prof, n=20, m=None, c=WHITE, us=1., vs=1., wob=0):
        v, f, u = [], [], []; L = 0; acc = []
        for i, (r, y) in enumerate(prof):
            if i: L += math.hypot(r - prof[i - 1][0], y - prof[i - 1][1])
            acc.append(L)
            for j in range(n + 1): a = 2 * math.pi * j / n; w = 1 + wob * math.sin(a * 3 + y * 4); v.append((math.cos(a) * r * w, y, math.sin(a) * r * w))
        for i in range(len(prof) - 1):
            for j in range(n): q = [i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1]; f.append(q); u += [(k % (n + 1) / n * us, acc[k // (n + 1)] * vs) for k in q]
        s.add(mat, v, f, u, c, m)
    def tube(s, mat, pts, rad, n=8, c=WHITE, vs=.5, m=None, flat=1.):
        pts = [Vector(p) for p in pts]; v, f, u = [], [], []; L = 0; ac = []; x = None
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); x = (d.cross(Vector((.31, .2, .93))) if x is None else x - d * x.dot(d)).normalized(); y = d.cross(x); L += (p - pts[i - 1]).length if i else 0; ac.append(L); r = rad[i] if hasattr(rad, '__len__') else rad
            for j in range(n): a = 2 * math.pi * j / n; v.append((p + (x * math.cos(a) + y * math.sin(a) * flat) * r)[:])
        for i in range(len(pts) - 1):
            for j in range(n): k = (j + 1) % n; f.append([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j]); u += [(ac[i] * vs, j / n), (ac[i] * vs, (j + 1) / n), (ac[i + 1] * vs, (j + 1) / n), (ac[i + 1] * vs, j / n)]
        f.append(list(range(n))[::-1]); f.append([(len(pts) - 1) * n + j for j in range(n)]); u += [(0, 0)] * 2 * n; s.add(mat, v, f, u, c, m)
    def sdf(s, mat, fn, lo, hi, vx, m=None, dec=.5, c=WHITE):
        ax = [np.arange(a, b + vx, vx, dtype=np.float32) for a, b in zip(lo, hi)]; g = np.meshgrid(*ax, indexing='ij'); d = fn(*g); v, f, _, _ = marching_cubes(d, 0, spacing=(vx,) * 3, gradient_direction='descent'); v += np.array(lo)
        o = bl.mesh('tmp', v, f, mat); bl.modifier(o, 'DECIMATE', ratio=dec); me = o.data; V = [(p.co[0], p.co[2], -p.co[1]) for p in me.vertices]; F = [list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); s.add(mat, V, F, None, c, m)
    def done(s):
        out = [bl.mesh(f'{s.name}_{i}', d[0], d[1], k[0], d[2], d[3], k[1]) for i, (k, d) in enumerate(s.d.items())]; o = bl.join(s.name, out); return o
def tone(a=.6, b=1.1): g = R.uniform(a, b); return [g * 1.02, g, g * .97, 1]
DK = [.5, .46, .42, 1]
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def cap(x, y, z, a, b, r0, r1=None):
    a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / (d @ d), 0, 1); r1 = r0 if r1 is None else r1
    return np.sqrt((x - a[0] - t * d[0]) ** 2 + (y - a[1] - t * d[1]) ** 2 + (z - a[2] - t * d[2]) ** 2) - (r0 + (r1 - r0) * t)

def chest():
    b = B('chest')   # 0.95 x 0.6 x 0.62
    for i in range(4): b.box('plank', T((0, .06 + i * .098, .28)), .9, .094, .04); b.box('plank', T((0, .06 + i * .098, -.28)), .9, .094, .04)
    for s in (-1, 1):
        for i in range(4): b.box('plank', T((s * .44, .06 + i * .098, 0)), .04, .094, .54)
    b.box('plank', T((0, .03, 0)), .9, .04, .56, DK)
    for x in (-.4, 0, .4): 
        for s in (-1, 1): b.box('iron', T((x, .21, s * .306)), .07, .42, .012)
    for s in (-1, 1): b.box('iron', T((s * .466, .39, 0)), .012, .06, .6); b.tube('iron', [(s * .47, .25, -.09), (s * .53, .22, -.06), (s * .53, .22, .06), (s * .47, .25, .09)], .012, 6)
    b.done(); l = B('chest_lid'); n = 8  # hinge at z=-.29,y=.42
    for i in range(n):
        a = math.pi * (i + .5) / n; l.box('plank', T((0, math.sin(a) * .2, .29 - math.cos(a) * .29)) @ Rot(-a + math.pi / 2, 'X'), .9, .04, .118)
    for x in (-.4, 0, .4): l.tube('iron', [(x, math.sin(a) * .222 + .0, .29 - math.cos(a) * .312) for a in np.linspace(0, math.pi, 12)], .035, 4, flat=.22)
    for s in (-1, 1): l.add('plank', [(s * .43, 0, .02)] + [(s * .43, math.sin(a) * .19, .29 - math.cos(a) * .27) for a in np.linspace(0, math.pi, 10)], [[0, i, i + 1][::1 if s < 0 else -1] for i in range(1, 10)], None, DK)
    l.box('iron', T((0, -.05, .6)), .11, .14, .02); l.done()
def barrel():
    b = B('barrel')
    for i in range(14):
        a = 2 * math.pi * i / 14; c = tone(); w = 2 * math.pi / 14 * .97; v, f, u = [], [], []; o = R.uniform(0, 1, 2)
        for j in range(9): y = j / 8 * .92; r = .27 + .075 * math.sin(math.pi * j / 8); v += [(math.cos(a + e * w / 2) * r, y, math.sin(a + e * w / 2) * r) for e in (-1, 1)]
        for j in range(8): f.append([j * 2, j * 2 + 2, j * 2 + 3, j * 2 + 1]); u += [(o[0] + k // 2 * .058, o[1] + k % 2 * .07) for k in f[-1]]
        b.add('plank', v, f, u, c)
    for y, r in ((.08, .288), (.27, .334), (.65, .334), (.84, .288)): b.lathe('iron', [(r, y - .025), (r + .012, y - .025), (r + .012, y + .025), (r, y + .025)], 28)
    b.lathe('plank', [(0, .88), (.27, .88)], 20, c=DK); b.lathe('plank', [(.27, .03), (0, .03)], 20, c=DK); b.done()
def crate():
    b = B('crate'); h = .4
    for m in (T((0, h, h)), T((0, h, -h)) @ Rot(math.pi, 'Y'), T((h, h, 0)) @ Rot(math.pi / 2, 'Y'), T((-h, h, 0)) @ Rot(-math.pi / 2, 'Y'), T((0, 2 * h, 0)) @ Rot(-math.pi / 2, 'X')):
        for i in range(5): b.box('plank', m @ T((0, -.32 + i * .16, 0)), .8, .152, .03)
        for s in (-1, 1): b.box('plank', m @ T((s * .36, 0, .03)), .09, .8, .03, DK)
        b.box('plank', m @ T((0, 0, .03)) @ Rot(.785, 'Z'), .09, .95, .025, DK)
    b.done()
def loot():
    b = B('coins')
    for i in range(45 if LITE else 130):
        a, r = R.uniform(0, 6.28), abs(R.normal(0, .13)); y = max(0, .10 - r * .42) * R.uniform(.25, 1) + .008; m = T((math.cos(a) * r, y, math.sin(a) * r)) @ Rot(R.normal(0, .35), 'X') @ Rot(R.normal(0, .35), 'Z')
        b.lathe('gold', [(0, .003), (.017, .003), (.0175, .0045), (.021, .0045), (.021, 0), (0, 0)][::-1], 8 if LITE else 14, m)
    b.done(); b = B('goblet'); b.lathe('gold', [(0, 0), (.055, 0), (.052, .012), (.02, .022), (.012, .05), (.022, .062), (.012, .075), (.014, .095), (.045, .115), (.058, .15), (.055, .20), (.050, .20), (.052, .15), (.04, .122), (0, .112)], 28)
    for i in range(6): a = i * 1.047; b.sdf('gem', lambda x, y, z: np.abs(x) + np.abs(y) + np.abs(z) - .012, (-.014,) * 3, (.014,) * 3, .004, T((math.cos(a) * .057, .155, math.sin(a) * .057)), 1.)
    b.done(); b = B('ingots')
    for m in (T((-.05, 0, 0)), T((.055, 0, .01)) @ Rot(.1, 'Y'), T((0, .05, 0)) @ Rot(1.35, 'Y')): b.add('gold', [(-.045, 0, -.12), (.045, 0, -.12), (.045, 0, .12), (-.045, 0, .12), (-.032, .048, -.105), (.032, .048, -.105), (.032, .048, .105), (-.032, .048, .105)], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], None, WHITE, m, False)
    b.done(); b = B('crown'); b.lathe('gold', [(.082, 0), (.09, 0), (.093, .01), (.088, .018), (.088, .045), (.093, .052), (.09, .06), (.084, .06), (.082, 0)], 40)
    for i in range(8):
        a = i * math.pi / 4; m = Rot(-a, 'Y'); h = .06 if i % 2 else .04; b.tube('gold', [(.088, .055, -.022), (.091, .06 + h * .6, -.008), (.093, .06 + h, 0), (.091, .06 + h * .6, .008), (.088, .055, .022)], [.007, .006, .005, .006, .007], 6, m=m)
        b.sdf('gold', lambda x, y, z: np.sqrt(x * x + y * y + z * z) - .010, (-.013,) * 3, (.013,) * 3, .003, m @ T((.093, .07 + h, 0)), .7); b.sdf('gem' if i % 2 else 'gem2', lambda x, y, z: np.sqrt((x * 1.6) ** 2 + y * y + z * z) - .0125, (-.015,) * 3, (.015,) * 3, .003, m @ T((.09, .032, 0)), .5)
    b.lathe('velvet', [(.083, .03), (.080, .07), (.06, .10), (0, .11)], 28, wob=.05); b.done()
    b = B('idol'); b.sdf('gold', lambda x, y, z: smin(smin(smin(np.maximum(np.abs(y - .02) - .02, np.hypot(x, z) - .075), cap(x, y, z, (0, .05, 0), (0, .15, 0), .055, .048), .02), np.sqrt((x / 1.05) ** 2 + ((y - .23) / 1.15) ** 2 + z ** 2) - .058, .012), np.minimum(np.minimum(cap(np.abs(x), y, z, (.06, .16, 0), (.075, .09, .035), .018), cap(np.abs(x), y, z, (.075, .09, .035), (.012, .085, .06), .015)), np.minimum(cap(np.abs(x), y, z, (.05, .28, 0), (.085, .33, 0), .014, .004), np.sqrt((np.abs(x) - .023) ** 2 + (y - .24) ** 2 + (z - .052) ** 2) - .014)), .010), (-.1, -.005, -.09), (.1, .35, .09), .0045, None, .35); b.done()
    b = B('pearl'); b.sdf('pearl', lambda x, y, z: np.sqrt(x * x + (y - .035) ** 2 + z * z) - .035, (-.04, -.005, -.04), (.04, .075, .04), .006, None, .8)
    for s, a0 in ((1, 0), (-1, .75)):
        v, f = [], []
        for i in range(9):
            for j in range(17): r = .13 * i / 8; a = math.pi * (j / 16 - .5) * 1.7; rr = r * (1 + .05 * math.cos(a * 14)); v.append((math.sin(a) * rr, s * (.045 * (1 - (i / 8) ** 2)) * -1 + .0, math.cos(a) * rr))
        for i in range(8):
            for j in range(16): q = [i * 17 + j, i * 17 + j + 1, (i + 1) * 17 + j + 1, (i + 1) * 17 + j]; f.append(q)
        b.add('shell', v, f, None, [.9, .85, .8, 1], T((0, .045, -.05)) @ Rot(-a0, 'X') @ T((0, 0, 0)))
    b.done(); b = B('sextant'); b.tube('gold', [(math.sin(a) * .13, .13 - math.cos(a) * .13, 0) for a in np.linspace(-.6, .6, 14)], .008, 6)
    for a in (-.6, .6, .15): b.tube('gold', [(0, .13, 0), (math.sin(a) * .13, .13 - math.cos(a) * .13, 0)], .005, 6)
    b.tube('gold', [(-.09, .09, .018), (.02, .10, .018)], .013, 12); b.done()
    b = B('key'); b.tube('iron', [(0, 0, 0), (0, 0, .13)], .008, 8); b.tube('gold', [(math.cos(a) * .028, 0, -.028 + math.sin(a) * .028) for a in np.linspace(0, 6.283, 17)], .007, 8); b.box('iron', T((.018, 0, .115)), .03, .008, .012); b.box('iron', T((.014, 0, .09)), .022, .008, .012); b.sdf('gem', lambda x, y, z: np.sqrt(x * x + y * y + z * z) - .011, (-.013,) * 3, (.013,) * 3, .003, T((0, 0, -.028)), .7); b.done()
def lantern():
    b = B('lantern'); b.lathe('iron', [(0, 0), (.062, 0), (.064, .015), (.05, .03), (.046, .034), (0, .034)], 20); b.lathe('iron', [(.05, .165), (.056, .17), (.05, .19), (.028, .215), (.022, .235), (.03, .24), (0, .25)], 20)
    for i in range(4): a = i * math.pi / 2 + .4; b.tube('iron', [(math.cos(a) * .052, .025, math.sin(a) * .052), (math.cos(a) * .058, .1, math.sin(a) * .058), (math.cos(a) * .05, .175, math.sin(a) * .05)], .0032, 6)
    b.tube('iron', [(math.cos(a) * .045, .235 + math.sin(a) * .055, 0) for a in np.linspace(0, math.pi, 12)], .003, 6); b.lathe('glass', [(.036, .034), (.046, .07), (.046, .12), (.036, .165)], 20); b.lathe('flame', [(0, .045), (.009, .055), (.011, .068), (.006, .09), (0, .108)], 10); b.done()
def hand():
    b = B('hand')  # left fist gripping a ring at origin, forearm toward +z (camera) and down
    def f(x, y, z):
        d = cap(x, y, z, (0, .012, .042), (0, .004, .085), .036, .034); d = smin(d, np.sqrt(((x) / 1.25) ** 2 + ((y - .008) / .85) ** 2 + ((z - .05) / 1.1) ** 2) - .036, .02)
        for i in range(4):
            fx = -.034 + i * .0225; r = .0118 - .0011 * abs(i - 1.3); j = (fx, .030, .030); k = (fx * .98, .026, -.004); l = (fx * .95, .0, -.016); t = (fx * .92, -.016, .004)
            g = smin(smin(cap(x, y, z, j, k, r * 1.08, r), cap(x, y, z, k, l, r, r * .95), .004), cap(x, y, z, l, t, r * .95, r * .82), .004); d = smin(d, g, .0055)
        th = smin(cap(x, y, z, (.036, .0, .055), (.040, -.014, .024), .0145, .0125), cap(x, y, z, (.040, -.014, .024), (.014, -.022, .004), .0125, .010), .006); return smin(d, th, .011) + .0009 * np.sin(x * 260) * np.sin(y * 210 + z * 130)
    b.sdf('leather', f, (-.075, -.06, -.04), (.075, .065, .13), .0036, None, .4)
    pr = [(.036, .0), (.041, -.004), (.044, .012), (.043, .03), (.047, .05), (.045, .08), (.052, .11), (.050, .15), (.058, .2), (.057, .26), (.066, .33), (.07, .5)]; b.lathe('cloth', pr, 24, T((0, .002, .085)) @ Rot(math.pi / 2 + .12, 'X'), [.35, .30, .26, 1], 3, 4, .05); b.done()
def shells():
    b = B('shell'); v, f = [], []  # scallop
    for i in range(9):
        for j in range(19): r = .05 * i / 8; a = math.pi * (j / 18 - .5) * 1.45; rr = r * (1 + .04 * math.cos(a * 16)); v.append((math.sin(a) * rr, .018 * math.sin(math.pi * min(1, i / 8 * .9 + .1)) + .0016 * math.cos(a * 16) * i / 8, math.cos(a) * rr))
    for i in range(8):
        for j in range(18): f.append([i * 19 + j, (i + 1) * 19 + j, (i + 1) * 19 + j + 1, i * 19 + j + 1])
    b.add('shell', v, f, None, [1, .92, .84, 1]); b.done()
    b = B('star')
    for i in range(5): a = i * 1.2566; b.tube('star', [(0, .012, 0), (math.cos(a) * .05, .014, math.sin(a) * .05), (math.cos(a + .08) * .10, .008, math.sin(a + .08) * .10), (math.cos(a + .2) * .135, .003, math.sin(a + .2) * .135)], [.036, .027, .017, .004], 8, flat=.6)
    b.done()
    for k in range(3):
        b = B(f'coral{k}'); c = [[.95, .33, .20, 1], [.92, .62, .22, 1], [.72, .28, .55, 1]][k]
        if k < 2:
            def grow(p, d, r, n):
                q = p + d * R.uniform(.07, .13); b.tube('coral', [p, (p + q) / 2 + Vector(R.normal(0, .008, 3)), q], [r, r * .92, r * .82], 7, c)
                if n: 
                    for _ in range(2 if R.random() < .75 else 3): grow(q, (d + Vector(R.normal(0, .55, 3)) + Vector((0, .15, 0))).normalized(), r * .8, n - 1)
            for i in range(4): a = i * 1.6; grow(Vector((math.cos(a) * .03, -.03, math.sin(a) * .03)), Vector((math.cos(a) * .6, 1, math.sin(a) * .6)).normalized(), .021 - .005 * k, 3 + k)
        else:
            for i in range(9): a, r = R.uniform(0, 6.28), R.uniform(.02, .2); h, w = R.uniform(.08, .28), R.uniform(.02, .045); b.lathe('coral', [(w * .7, -.05), (w, h * .5), (w * 1.35, h), (w * 1.05, h + .004), (w * .7, h * .6), (0, h * .4)], 12, T((math.cos(a) * r, 0, math.sin(a) * r)) @ Rot(R.normal(0, .2), 'X') @ Rot(R.normal(0, .2), 'Z'), c)
        b.done()
def plants():
    def blade(b, mat, base, d, L, w, bend, n, c0, c1, tw=0., curl=0.):
        side = Vector((-d[2], 0, d[0])); v, f, u, c = [], [], [], []; p = Vector(base); el = 1.35
        for i in range(n + 1):
            t = i / n; ww = w * (math.sin(math.pi * min(1, t * .82 + .18)) ** .7) * (1 - t ** 5); s = (side * math.cos(tw * t) + Vector((0, 1, 0)) * math.sin(tw * t)) * ww; v += [(p - s)[:], (p + s)[:]]; c += [[*(np.array(c0) * (1 - t) + np.array(c1) * t), t]] * 2; e = el - bend * t; p = p + Vector((d[0] * math.cos(e), math.sin(e), d[2] * math.cos(e))) * (L / n)
        for i in range(n): f.append([2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2]); u += [(0, i / n), (1, i / n), (1, (i + 1) / n), (0, (i + 1) / n)]
        b.add(mat, v, f, u, c)
    b = B('grass')
    for i in range(11 if LITE else 22): a, r = R.uniform(0, 6.28), R.uniform(0, .28); g = R.uniform(.8, 1.2); blade(b, 'leaf', (math.cos(a) * r, -.03, math.sin(a) * r), (math.cos(a * 2.3), 0, math.sin(a * 2.3)), R.uniform(.22, .55), .013 if LITE else .008, R.uniform(.5, 1.7), 2 if LITE else 4, (.05 * g, .075 * g, .018), (.34 * g, .33 * g, .10))
    b.done(); b = B('weed')
    for i in range(7 if LITE else 12): a, r = R.uniform(0, 6.28), R.uniform(0, .1); g = R.uniform(.7, 1.25); blade(b, 'kelp', (math.cos(a) * r, .0, math.sin(a) * r), (math.cos(a), 0, math.sin(a)), R.uniform(.35, .95), R.uniform(.018, .045), R.uniform(1.45, 1.75), 4 if LITE else 9, (.05 * g, .045 * g, .012), (.16 * g, .13 * g, .03), R.uniform(-1, 1))
    b.done(); b = B('bush')
    for i in range(70 if LITE else 130): a = R.uniform(0, 6.28); e = R.uniform(.1, 1.5); r = R.uniform(.1, .5); g = R.uniform(.6, 1.2); blade(b, 'leaf', (math.cos(a) * r * math.cos(e), .1 + r * math.sin(e) * 1.1, math.sin(a) * r * math.cos(e)), (math.cos(a + R.normal(0, .6)), 0, math.sin(a + R.normal(0, .6))), R.uniform(.18, .42), .05 if LITE else .035, R.uniform(.7, 2.), 2 if LITE else 4, (.025 * g, .045 * g, .014), (.09 * g, .15 * g, .04))
    b.done()
    for k in range(2):
        b = B(f'palm{k}'); H = 7.5 + 2 * k; pts = [Vector((1.9 * (t ** 1.8) * (1 + k * .5), H * t - .4, .3 * math.sin(t * 3))) for t in np.linspace(0, 1, 26)]; b.tube('bark', pts, [(.24 - .11 * i / 25) * (1 + .05 * (i % 2)) + .12 * math.exp(-i * .7) for i in range(26)], 12, [.75, .7, .62, 1], .7); top = pts[-1]
        for i in range(19):
            a = i * 2.399 + R.uniform(-.2, .2); up = 1.15 - i / 19 * 1.55; L = R.uniform(3.0, 3.9); p = Vector(top); g = R.uniform(.75, 1.2); dead = i > 15; rib = [p.copy()]; e = up
            for j in range(15): p = p + Vector((math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))) * L / 15; e -= .10 + .014 * j; rib.append(p.copy())
            c0, c1 = ((.05 * g, .10 * g, .018), (.17 * g, .24 * g, .05)) if not dead else ((.16, .11, .05), (.30, .22, .11)); b.tube('leaf', rib, [.022 * (1 - j / 17) for j in range(16)], 4, [.16, .17, .05, .3])
            W = 2 if LITE else 3
            for j in range(1, 15):
                for w in range(W):
                    t = (j + w / W) / 15; q = rib[j].lerp(rib[min(j + 1, 15)], w / W); d = (rib[min(j + 1, 15)] - rib[j]).normalized(); sd = d.cross(Vector((0, 1, 0))).normalized(); ln = .95 * math.sin(math.pi * (t * .86 + .12)) ** .7
                    for s in (-1, 1): 
                        o = (sd * s + d * .75).normalized(); drop = Vector((0, -1, 0)); m1 = q + o * ln * .5 + drop * .05 * ln; e1 = q + o * ln * .95 + drop * R.uniform(.2, .42) * ln; wd = d * (.042 if LITE else .028)
                        b.add('leaf', [(q - wd)[:], (q + wd)[:], (m1 + wd * 1.1)[:], (m1 - wd * 1.1)[:], e1[:]], [[0, 1, 2, 3], [3, 2, 4]], [(0, 0), (1, 0), (1, .5), (0, .5), (0, .5), (1, .5), (.5, 1)], [[*c0, .3], [*c0, .3], [*c1, .7], [*c1, .7], [*c1, 1]])
        for i in range(5): a = i * 1.3; b.sdf('bark', lambda x, y, z: np.sqrt(x * x + (y / 1.15) ** 2 + z * z) - .13, (-.16,) * 3, (.16,) * 3, .04, T(top + Vector((math.cos(a) * .2, -.18, math.sin(a) * .2))), 1., [.55, .42, .25, 1])
        b.done()
def whale():
    b = B('whale'); n = 40   # 24 m; head at -z
    sp = lambda t: Vector((1.2 * math.sin(t * 2.6), 1.5 + 1.5 * math.sin(t * 2.4 + .4) - 1.6 * t * t, -8 + 21 * t))
    for i in range(n):
        t = i / (n - 1); p = sp(t); s = .36 * (1 - .75 * t); d = (sp(t + .02) - sp(t - .02)).normalized(); m = T(p) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4() @ Rot(R.normal(0, .06), 'Z')
        b.tube('bone', [(0, 0, -.19), (0, 0, -.13), (0, 0, .13), (0, 0, .19)], [s, s * .84, s * .84, s], 12, m=m); b.tube('bone', [(0, s * .7, 0), (0, s * 2.7, .13)], [s * .30, s * .14], 7, m=m, flat=.4)
        for k in (-1, 1): b.tube('bone', [(k * s * .6, 0, 0), (k * s * 2.4, -.05, .1)], [s * .28, s * .12], 7, m=m, flat=.45)
        if 2 < i < 18:
            q = (i - 3) / 14; L = 2.25 * math.sin(math.pi * (q * .72 + .2)); 
            for k in (-1, 1):
                if (i, k) in ((9, 1), (14, -1)): continue
                b.tube('bone', [p + Vector((k * (.3 + L * 1.02 * math.sin(a)), L * .95 * (math.cos(a) - 1) + .1 , .5 * a / 2.4 + R.uniform(-.02, .02))) for a in np.linspace(.1, 2.35, 13)], [(.125 - .055 * j / 12) for j in range(13)], 8)
    def skull(x, y, z):
        ax = np.abs(x); d = np.sqrt((x / 1.45) ** 2 + ((y - .85) / .95) ** 2 + ((z + 9.3) / 1.25) ** 2) - 1; d = smin(d * .95, cap(ax, y, z, (.45, .75, -10.0), (.22, .22, -14.2), .42, .13), .5); d = smin(d, cap(ax, y, z, (1.1, .9, -9.5), (1.65, .5, -10.5), .33, .22), .35)
        return np.maximum(d, -(np.sqrt((ax - 1.32) ** 2 + (y - .75) ** 2 + (z + 9.85) ** 2) - .36)) + .02 * np.sin(z * 9) * np.sin(x * 7)
    b.sdf('bone', skull, (-2.3, -.5, -14.7), (2.3, 2.1, -7.7), .085, None, .35)
    for k in (-1, 1): b.tube('bone', [(k * (1.5 + .5 * math.sin(t * 3.1)), .05 + .2 * t, -9.6 - 4.9 * t) for t in np.linspace(0, 1, 12)], [.2 - .08 * t for t in np.linspace(0, 1, 12)], 9)
    b.done()
def sloop():
    b = B('sloop'); H = lambda z, y: max(.05, 1.75 * (1 - max(0, z / 5.) ** 2.4) * (1 - .25 * max(0, -z / 5.) ** 2) * math.sqrt(max(0, 1 - (1 - min(1, y / 1.7)) ** 2.2)))
    for s in (-1, 1):
        for k in range(9):
            z = -5
            while z < 4.9:
                L = R.uniform(1.4, 3); z1 = min(z + L, 4.95); c = tone(.55, 1.)
                for j in range(4):
                    a, e = z + (z1 - z) * j / 4, z + (z1 - z) * (j + 1) / 4; y0, y1 = k * .2 + .01, (k + 1) * .2
                    if s > 0 and ((a - .8) / 1.6) ** 2 + ((y0 - 1.1) / .75) ** 2 < 1 + R.uniform(-.25, .25): continue
                    P = lambda zz, y: (s * H(zz, y), y + .035 * max(0, zz) ** 2 * .6, zz); q = [P(a, y0), P(e, y0), P(e, y1), P(a, y1)]; q = q if s < 0 else q[::-1]; u = [(p[2] / 2, p[1] / 2 + k * .13) for p in q]; b.add('plank', q + [(p[0] - s * .05, p[1], p[2]) for p in q], [[0, 1, 2, 3], [7, 6, 5, 4], [3, 2, 6, 7], [1, 0, 4, 5]], u + u[::-1] + u + u, c, None, False)
                z = z1 + .01
    for z in np.arange(-4.6, 4.6, .8):
        for s in (-1, 1): b.tube('plank', [(s * (H(z, y) - .1), y + .02 * max(0, z) ** 2, z) for y in np.linspace(.05, 1.9, 7)], .055, 5, DK)
        if z < 3: b.box('plank', T((0, .35, z)), 2 * H(z, .4) - .2, .05, .3)
    for x in np.arange(-1.2, 1.3, .24): b.beam('plank', (x, .42, -4.4), (x, .42, -.4), .22, .05)
    b.tube('spar', [(0, .2, .6), (.6, 3.4, .5), (.75, 4.2, .5)], [.12, .1, .09], 10); b.tube('spar', [(1.0, 2.1, -1), (3.4, -.1, 4.0)], [.09, .05], 9); b.done()
def tower():
    b = B('tower')  # drowned bell tower, 5 m square, 15 m tall
    for lv in range(26):
        y = lv * .5; 
        for side in range(4):
            m = Rot(side * math.pi / 2, 'Y'); x = -2.5 + (.0 if lv % 2 else .35)
            while x < 2.45:
                w = min(R.uniform(.6, 1.05), 2.5 - x); cx = x + w / 2; x += w
                if side == 0 and abs(cx) < .75 and y < 2.6: continue
                if 17 <= lv <= 22 and abs(cx) < .85 + (.0 if lv < 21 else -.3): continue
                if lv > 20 + 4 * math.sin(side * 1.9 + cx * .8 + 1) + R.uniform(-1, 1): continue
                if R.random() < .02: continue
                b.box('stone', m @ T((cx, y + .25, 2.35 + R.uniform(-.03, .03))) @ Rot(R.normal(0, .012), 'Z'), w - .015, .485, .5, tone(.75, 1.1), .4)
    for a in range(-1, 2, 2): b.beam('plank', (-2.4, 10.9, a * .35), (2.4, 10.9, a * .35), .3, .3, DK)
    b.lathe('gold', [(0, 10.6), (.12, 10.62), (.3, 10.5), (.38, 10.2), (.42, 9.7), (.52, 9.35), (.62, 9.2), (.58, 9.2), (.4, 9.5), (.3, 10.2), (0, 10.4)][::-1], 28, c=[.45, .5, .38, 1])
    for i in range(34): a, r = R.uniform(0, 6.28), R.uniform(3, 8); b.box('stone', T((math.cos(a) * r, .08, math.sin(a) * r)) @ Rot(R.uniform(0, 3), 'Y') @ Rot(R.normal(0, .4), 'X'), R.uniform(.5, 1.1), .48, .5, tone(.75, 1.1), .4)
    for i in range(5): b.lathe('stone', [(.55, -.3), (.55, .25), (.42, .35), (.40, R.uniform(1, 4.5)), (0, R.uniform(4.5, 4.7) if False else 1.)][:4] + [(0, .9)], 14, T((-9 - i * 0., 0, -8 + i * 3.6)), [.9, .88, .82, 1], 3, .6)
    b.done()
def camp():
    b = B('camp')   # origin on the plateau, sea towards -z
    # shack 5 x 4, open to the sea
    cx, cz = -6.5, 4.
    for x in np.arange(-2.4, 2.5, .3): b.beam('plank', (cx + x, .0, cz + 2), (cx + x, 2.5 + R.uniform(-.05, .05), cz + 2), .28, .05, up=(0, 0, 1))
    for s in (-1, 1):
        for z in np.arange(-1.9, 2, .3): b.beam('plank', (cx + s * 2.5, 0, cz + z), (cx + s * 2.5, 2.95 - (z + 2) * .12, cz + z), .28, .05, up=(1, 0, 0))
    for x in (-2.5, 0, 2.5): b.tube('spar', [(cx + x, -.3, cz - 2), (cx + x, 3.0, cz - 2)], .09, 8)
    for x in np.arange(-2.95, 3, .27): b.beam('plank', (cx + x, 3.12, cz - 2.9), (cx + x, 2.45, cz + 2.4), .26, .05, tone(.5, .85))
    for z in np.arange(-1.9, 2, .27): b.beam('plank', (cx - 2.5, .06, cz + z), (cx + 2.5, .06, cz + z), .26, .05)
    b.box('plank', T((cx - .3, .85, cz + 1.4)), 2.6, .07, .9, DK); [b.box('plank', T((cx - .3 + sx * 1.2, .42, cz + 1.4 + sz * .36)), .09, .82, .09, DK) for sx in (-1, 1) for sz in (-1, 1)]
    # sorting table / trove spot in the open
    b.box('plank', T((0, .5, -4.2)), 2.2, .08, 1.1); [b.box('plank', T((sx * .95, .24, -4.2 + sz * .42)), .12, .5, .12, DK) for sx in (-1, 1) for sz in (-1, 1)]
    # lighthouse 13 m
    lx, lz = 9.5, 7.5; m = T((lx, -.6, lz)); b.lathe('stone', [(2.5, 0), (2.45, .6), (2.2, .7), (1.55, 10), (1.75, 10.3), (2.15, 10.5), (2.15, 10.65), (0, 10.65)], 28, m, [1.15, 1.12, 1.05, 1], 6, .4)
    for i in range(10): a = i * .628; b.tube('iron', [(lx + math.cos(a) * 2.05, 10, lz + math.sin(a) * 2.05), (lx + math.cos(a) * 2.05, 11, lz + math.sin(a) * 2.05)], .025, 6)
    b.tube('iron', [(lx + math.cos(a) * 2.05, 11, lz + math.sin(a) * 2.05) for a in np.linspace(0, 6.283, 33)], .03, 6)
    for i in range(8): a = i * .785; b.tube('iron', [(lx + math.cos(a) * 1.05, 10, lz + math.sin(a) * 1.05), (lx + math.cos(a) * 1.05, 12.2, lz + math.sin(a) * 1.05)], .04, 6)
    b.lathe('glass', [(1.0, 10.0), (1.0, 12.2)], 24, T((lx, 0, lz))); b.lathe('iron', [(1.35, 12.2), (1.3, 12.35), (.7, 13.0), (.12, 13.3), (.1, 13.7), (0, 13.75)], 24, T((lx, 0, lz))); b.lathe('flame', [(0, 10.6), (.22, 10.8), (.28, 11.1), (.15, 11.5), (0, 11.7)], 14, T((lx, 0, lz)))
    b.box('plank', T((lx - .9, .9, lz - 2.05)) @ Rot(.42, 'Y'), 1.1, 2.2, .12, DK)
    # fire ring, logs, flagpole with the wind flag
    for i in range(11): a = i * .571; b.sdf('hearth', lambda x, y, z: np.sqrt(x * x + (y * 1.3) ** 2 + z * z) - .17 + .02 * np.sin(x * 30 + i), (-.22,) * 3, (.22,) * 3, .05, T((math.cos(a) * .62, .08, math.sin(a) * .62)), 1., tone(.4, .7))
    for i in range(5): a = i * 1.257; b.tube('bark', [(math.cos(a) * .45, .08, math.sin(a) * .45), (-math.cos(a) * .05, .42, -math.sin(a) * .05)], [.07, .05], 8, [.25, .2, .17, 1])
    for i in range(6): a = i * 1.05; h = R.uniform(.35, .75); r = 0 if i == 0 else .13; b.lathe('flame', [(0, .12), (.07, .2), (.085, .3), (.05, .2 + h * .6), (0, .2 + h)], 10, T((math.cos(a) * r, 0, math.sin(a) * r)))
    b.tube('bark', [(-2.2, .2, .7), (-1.6, .22, 2.2)], [.22, .2], 10); b.tube('spar', [(4.2, -.3, -6), (4.2, 7.2, -6)], [.08, .05], 8)
    v, f, u = [], [], []
    for i in range(17):
        for j in range(9): v.append((4.25 + i * .12, 7.0 - j * .14 - .015 * i, -6)); u_ = 0
    for i in range(16):
        for j in range(8): q = [i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j]; f.append(q); u += [(k // 9 / 16, k % 9 / 8) for k in q]
    b.add('flag', v, f, u); b.done()
def misc():
    b = B('anchor'); b.tube('iron', [(0, 0, 0), (0, 2.6, 0)], [.11, .08], 10); b.tube('iron', [(math.sin(a) * 1.15, 1.05 - math.cos(a) * 1.15, 0) for a in np.linspace(-1.25, 1.25, 17)], [.05 + .06 * math.cos(a) for a in np.linspace(-1.25, 1.25, 17)], 10); b.tube('iron', [(math.cos(a) * .2, 2.8 + math.sin(a) * .2, 0) for a in np.linspace(0, 6.283, 17)], .04, 8); b.tube('plank', [(0, 2.25, -1.1), (0, 2.25, 1.1)], .11, 8, DK)
    for s in (-1, 1): b.box('iron', T((s * 1.06, .72, 0)) @ Rot(s * .45, 'Z'), .06, .5, .42)
    b.done(); b = B('skeleton')   # slumped sailor, back to a wall at -z
    J = dict(p=(0, .12, 0), c=(0, .50, -.12), n=(.01, .64, -.10)); b.tube('bone', [(0, .1, 0), (.01, .3, -.08), (0, .5, -.12), (.01, .66, -.09)], .026, 7)
    for i in range(8): y = .32 + i * .04; w = .13 - .006 * abs(i - 4) ** 1.4; b.tube('bone', [(math.sin(a) * w, y - .03 * (1 - math.cos(a)), -.11 + (1 - math.cos(a)) * .085) for a in np.linspace(-2.75, 2.75, 21)], .008, 5)
    for s in (-1, 1):
        for ch in ([(s * .02, .60, -.09), (s * .17, .60, -.10)], [(s * .17, .6, -.1), (s * .27, .33, -.02), (s * .16, .12, .18)], [(s * .09, .11, 0), (s * .2, .34 if s > 0 else .08, .36), (s * .24, .04, .72 if s > 0 else .78)], [(s * .24, .04, .74), (s * .27, .05, .9)]): b.tube('bone', ch if len(ch) < 3 else [ch[0], Vector(ch[0]).lerp(Vector(ch[1]), .5), ch[1], Vector(ch[1]).lerp(Vector(ch[2]), .5), ch[2]], .019 if len(ch) < 3 else [.026, .017, .026, .015, .02], 7)
    b.sdf('bone', lambda x, y, z: smin(np.sqrt((x / 1.75) ** 2 + ((y - .09) / 1.55) ** 2 + ((z + .015) / 1.35) ** 2) - .06, np.hypot(x / 1.6, z / 1.3) - .05 + .5 * np.abs(y), .02), (-.14, 0, -.1), (.14, .19, .09), .014, None, .6)
    def sk(x, y, z):
        ax = np.abs(x); d = np.sqrt((x / .92) ** 2 + (y / 1.0) ** 2 + ((z + .02) / 1.18) ** 2) - .078; d = smin(d, np.maximum(np.maximum(np.abs(x) - .035, np.abs(y + .075) - .04), np.abs(z - .055) - .028), .025)
        for c, r in (((.031, -.008, .078), .021), ((0, -.04, .09), .012)): d = np.maximum(d, -(np.sqrt((ax - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) - r))
        return np.maximum(d, -np.maximum(np.maximum(np.abs(np.mod(x + .005, .010) - .005) - .0012, np.abs(y + .095) - .016), .07 - z))
    b.sdf('bone', sk, (-.09, -.125, -.125), (.09, .09, .105), .0045, T((.02, .75, -.06)) @ Rot(.35, 'X') @ Rot(.25, 'Z'), .4); b.done()
    b = B('table'); b.box('plank', T((0, .76, 0)), 2.4, .08, 1.2, DK); [b.box('plank', T((sx * 1.05, .37, sz * .48)), .12, .74, .12, DK) for sx in (-1, 1) for sz in (-1, 1)]; b.done()
    b = B('fish')  # tiny pool fish
    v = []; n = 8; b.tube('fish', [(0, 0, -.06), (0, 0, -.045), (0, 0, -.01), (0, 0, .03), (0, 0, .05)], [.002, .012, .017, .009, .003], n, flat=.45); b.add('fish', [(0, 0, .045), (0, .022, .075), (0, -.022, .075)], [[0, 1, 2], [2, 1, 0]], None); b.done()
    b = B('gull'); 
    for s in (-1, 1): b.add('gull', [(0, 0, -.12), (s * .32, .0, -.10), (s * .72, 0, .06), (s * .34, 0, .08), (0, 0, .12)], [[0, 1, 3, 4], [1, 2, 3]] if s > 0 else [[4, 3, 1, 0], [3, 2, 1]], [(0, 0)] * 7, [[1, 1, 1, 0], [1, 1, 1, .45], [.3, .3, .3, 1], [1, 1, 1, .45], [1, 1, 1, 0]])
    b.tube('gull', [(0, 0, -.24), (0, 0, -.17), (0, -.01, 0), (0, 0, .2)], [.012, .045, .06, .02], 8, [1, 1, 1, 0]); b.done()
for f in (chest, barrel, crate, loot, lantern, hand, shells, plants, whale, sloop, tower, camp, misc): f()
bl.export(f'{O}/props.glb'); bl.save(f'{BL}/props.blend')
