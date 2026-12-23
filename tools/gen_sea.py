"""Life under the sea and the weapons buried in it. Fish swim toward +z; vertex alpha is how much a point swings with the tail (or wing).
Weeds: vertex alpha is height 0..1, uv.y is height in metres. usage: gen_sea.py <blend dir>"""
import sys, math, numpy as np, bl, bpy
from mathutils import Matrix, Vector
BL = sys.argv[1]; bl.reset(); R = np.random.default_rng(21); pi = math.pi
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
mix = lambda a, b, k: [x + (y - x) * k for x, y in zip(a, b)]
class M:
    def __init__(s): s.p = {}
    def add(s, mat, v, f, uv, c, smooth=True):
        D = s.p.setdefault((mat, smooth), [[], [], [], []]); n = len(D[0]); D[0] += [list(map(float, q)) for q in v]; D[1] += [[i + n for i in q] for q in f]; D[2] += [tuple(uv[i]) for q in f for i in q]; D[3] += [list(map(float, q)) for q in c]
    def loft(s, mat, rings, cols, uvs=None, closed=True):
        n = len(rings[0]); k = len(rings); v = [p for r in rings for p in r]; c = [q for r in cols for q in r]; f = []; uv = [q for r in uvs for q in r] if uvs else [(i, j / n) for i in range(k) for j in range(n)]
        for i in range(k - 1):
            for j in range(n if closed else n - 1): q = (j + 1) % n; f.append([i * n + j, i * n + q, (i + 1) * n + q, (i + 1) * n + j])
        s.add(mat, v, f, uv, c)
    def tube(s, mat, pts, rad, n, cols, up=(.31, .2, .93)):
        P = [Vector(p) for p in pts]; x = None; rs, cs, us = [], [], []; L = 0
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); x = (d.cross(Vector(up)) if x is None else x - d * x.dot(d)).normalized(); y = d.cross(x); L += (p - P[i - 1]).length if i else 0; r = rad[i] if hasattr(rad, '__len__') else rad; rs.append([p + (x * math.cos(a) + y * math.sin(a)) * r for a in np.arange(n) / n * 2 * pi]); cs.append([cols[i]] * n); us.append([(j / n, L) for j in range(n)])
        s.loft(mat, rs, cs, us)
    def done(s, name): o = bl.join(name, [bl.mesh(f'{name}{i}', d[0], d[1], k[0], d[2], d[3], k[1]) for i, (k, d) in enumerate(s.p.items())]); o.name = o.data.name = name; print(name, len(o.data.polygons)); return o
ip = lambda t, P, k: float(np.interp(t, [q[0] for q in P], [q[k] for q in P]))
def smooth_prof(P, n):
    from scipy.interpolate import PchipInterpolator as C
    t = np.linspace(0, 1, n) ** .9; a = np.array(P); return [(u, *[float(C(a[:, 0], a[:, k])(u)) for k in range(1, a.shape[1])]) for u in t]
def fish(name, L, prof, col, fins, n=10, rings=14, eye=.12, eyer=.022, mat='scale'):
    """prof (t, top, bottom, halfwidth) in fractions of L, t 0 nose to 1 tail root. fins: list of (points (t, y, x), colour)"""
    b = M(); rs, cs, us = [], [], []; Z = lambda t: (.5 - t * .84) * L; fl = lambda t: ss(.22, 1.05, t)
    for t, a, d, w in smooth_prof(prof, rings):
        r, c, u = [], [], []
        for j in range(n):
            g = j / n * 2 * pi; y = math.sin(g); x = math.cos(g); e = .82; X = math.copysign(abs(x) ** e, x) * w; Y = y * (a if y > 0 else -d); r.append((X * L, Y * L, Z(t))); c.append(list(col(t, y)) + [fl(t)]); u.append((t * L * 9, j / n * (a - d + w) * L * 18))
        rs.append(r); cs.append(c); us.append(u)
    b.loft(mat, rs, cs, us)
    for pts, c in fins:   # thin panels, a little thickness from double sided drawing
        v = [(p[2] * L, p[1] * L, Z(p[0])) for p in pts]; k = [list(c(i / (len(pts) - 1)) if callable(c) else c) + [fl(p[0]) if p[0] < 1.6 else 1] for i, p in enumerate(pts)]; b.add('fin', v, [list(range(len(pts)))], [(p[0] * L * 9, p[1] * L * 9) for p in pts], k, False)
    P = smooth_prof(prof, 40); t, a, d, w = P[int(eye * 40)]
    for s in (-1, 1):
        q = Vector((s * w * L * .80, a * L * .38, Z(t))); o = Vector((s, .12, .25)).normalized(); m = q.copy()
        for rr, off, cc in ((eyer, .25, (.75, .68, .42)), (eyer * .62, .62, (.004, .004, .006))):
            v = [m + o * rr * L * off + (o.orthogonal().normalized() * math.cos(g) + o.cross(o.orthogonal()).normalized() * math.sin(g)) * rr * L for g in np.arange(8) / 8 * 2 * pi] + [m + o * rr * L * (off + .45)]; b.add('fin', v, [[i, (i + 1) % 8, 8] for i in range(8)], [(0, 0)] * 9, [list(cc) + [fl(t)]] * 9)
    return b
def tailfin(h, l, fork, w0=.03, t0=1.0): return [(t0 - .02, w0, 0), (t0 + l * .55, h * .62, 0), (t0 + l, h, 0), (t0 + l * (1 - fork), 0, 0), (t0 + l, -h, 0), (t0 + l * .55, -h * .62, 0), (t0 - .02, -w0, 0)]
def pect(t, y, w, l, dr=.06, wd=.10): return [[(t, y, s * w), (t + .03, y - .01, s * (w + l * .8)), (t + wd, y - dr, s * (w + l)), (t + wd * 1.1, y - dr * .5, s * w)] for s in (-1, 1)]
stripes = lambda t, f, k=.5: ss(k - .12, k + .12, .5 + .5 * math.sin(t * f))
# ---- little ones ----
SL = [(0, .004, -.004, .004), (.06, .045, -.05, .03), (.2, .10, -.12, .058), (.42, .125, -.15, .066), (.7, .07, -.085, .036), (.9, .032, -.036, .014), (1, .034, -.034, .008)]
f = fish('dart', .16, [(t, a * .72, d * .78, w) for t, a, d, w in SL], lambda t, y: mix((.80, .86, .88), (.05, .16, .24), ss(-.05, .55, y)) if abs(y - .18) > .10 else (.10, .55, .62), [(tailfin(.12, .17, .62, .025), (.45, .55, .58)), ([(.38, .085, 0), (.46, .16, 0), (.58, .062, 0)], (.4, .5, .55)), ([(.55, -.08, 0), (.62, -.13, 0), (.78, -.05, 0)], (.55, .62, .64))], 8, 10); f.done('f_dart')
TG = [(0, .006, -.006, .006), (.07, .08, -.07, .035), (.22, .20, -.19, .060), (.48, .245, -.24, .064), (.76, .135, -.135, .036), (.92, .042, -.042, .015), (1, .04, -.04, .010)]
def tang(t, y): c = (.012, .075, .50) if not (.25 < t < .86 and .22 < y + .25 * math.sin(t * 7) < .85) else (.004, .008, .03); return mix(c, (.85, .55, .02), ss(.88, .97, t))
f = fish('tang', .24, TG, tang, [(tailfin(.17, .17, .35, .035), (.88, .56, .02)), ([(.2, .19, 0), (.35, .29, 0), (.6, .27, 0), (.86, .10, 0), (.86, .04, 0), (.5, .2, 0)], (.01, .05, .42)), ([(.42, -.23, 0), (.6, -.28, 0), (.86, -.10, 0), (.86, -.04, 0), (.6, -.18, 0)], (.01, .05, .42))] + [(p, (.85, .60, .03)) for p in pect(.27, -.03, .05, .11)], 10, 12); f.done('f_tang')
def clown(t, y): w = max(1 - abs(t - .23) / .055, 1 - abs(t - .55) / .07, 1 - abs(t - .93) / .04); return mix(mix((.90, .19, .012), (.95, .42, .05), ss(.2, -.7, y)), (.93, .92, .88), ss(.0, .25, w)) if w < -.12 or w > 0 else (.02, .012, .01)
f = fish('clown', .13, [(t, a * 1.12, d * 1.05, w * 1.25) for t, a, d, w in SL], clown, [(tailfin(.12, .15, .05, .035), (.92, .22, .02)), ([(.25, .12, 0), (.4, .2, 0), (.6, .17, 0), (.84, .15, 0), (.88, .04, 0)], (.90, .20, .015)), ([(.55, -.12, 0), (.7, -.2, 0), (.86, -.1, 0), (.86, -.04, 0)], (.90, .20, .015))] + [(p, (.95, .28, .03)) for p in pect(.28, -.03, .06, .15)], 9, 12); f.done('f_clown')
def yel(t, y): return mix((.95, .74, .05), (.93, .90, .80), ss(-.2, -.9, y)) if not (.07 < t < .14 or (stripes(t, 26, .82) > .5 and y > -.2 and t < .85)) else (.02, .03, .04)
f = fish('butter', .20, [(t, a * .95, d * .95, w * .8) for t, a, d, w in TG], yel, [(tailfin(.12, .13, .05, .035), (.93, .80, .30)), ([(.2, .18, 0), (.4, .31, 0), (.7, .29, 0), (.88, .12, 0), (.88, .04, 0), (.5, .2, 0)], (.92, .62, .02)), ([(.45, -.22, 0), (.7, -.29, 0), (.88, -.12, 0), (.88, -.04, 0)], (.92, .62, .02))], 9, 12); f.done('f_butter')
# ---- middle sized ----
def snap(t, y): return mix(mix((.80, .42, .34), (.62, .10, .065), ss(-.4, .5, y)), (.86, .60, .50), stripes(y * 1.4 + t, 24, .8) * .5)
SN = [(0, .010, -.012, .010), (.08, .07, -.06, .035), (.22, .150, -.115, .062), (.42, .175, -.14, .070), (.7, .10, -.09, .042), (.9, .042, -.042, .016), (1, .042, -.042, .009)]
f = fish('snap', .55, SN, snap, [(tailfin(.17, .18, .4, .035), (.60, .09, .06)), ([(.24, .14, 0), (.28, .24, 0), (.42, .235, 0), (.62, .19, 0), (.84, .17, 0), (.86, .05, 0), (.5, .15, 0)], (.55, .07, .05)), ([(.6, -.10, 0), (.68, -.20, 0), (.84, -.10, 0), (.84, -.05, 0)], (.6, .09, .06))] + [(p, (.75, .30, .22)) for p in pect(.27, -.04, .06, .15)], 12, 16); f.done('f_snap')
def cuda(t, y): return mix((.78, .82, .82), (.10, .16, .17), ss(-.05, .5, y) * (1 - .45 * stripes(t, 70, .6)))
f = fish('cuda', 1.35, [(0, .004, -.006, .005), (.10, .026, -.030, .017), (.25, .050, -.052, .032), (.5, .058, -.060, .037), (.78, .044, -.044, .026), (.94, .022, -.022, .011), (1, .024, -.024, .006)], cuda, [(tailfin(.10, .11, .6, .022), (.07, .10, .11)), ([(.40, .05, 0), (.43, .11, 0), (.49, .052, 0)], (.10, .14, .15)), ([(.74, .045, 0), (.77, .105, 0), (.85, .036, 0)], (.10, .14, .15)), ([(.74, -.045, 0), (.77, -.105, 0), (.85, -.036, 0)], (.35, .40, .40))] + [(p, (.3, .36, .36)) for p in pect(.27, -.02, .03, .05)], 10, 16, .10, .009); f.done('f_cuda')
# ---- big ones ----
def group(t, y): n = math.sin(t * 31 + y * 4) * math.sin(t * 17 - y * 9 + 2) ; return mix(mix((.40, .34, .22), (.105, .085, .045), ss(-.6, .5, y)), (.33, .28, .17), ss(.15, .5, n) * .8)
f = fish('grouper', 1.7, [(0, .022, -.055, .035), (.05, .062, -.09, .06), (.18, .135, -.135, .095), (.40, .17, -.16, .105), (.7, .105, -.10, .062), (.9, .055, -.055, .026), (1, .055, -.055, .014)], group, [(tailfin(.11, .13, -.12, .05), (.12, .10, .055)), ([(.24, .14, 0), (.30, .22, 0), (.5, .215, 0), (.66, .205, 0), (.84, .15, 0), (.87, .06, 0), (.5, .15, 0)], (.13, .11, .06)), ([(.64, -.10, 0), (.72, -.18, 0), (.84, -.12, 0), (.86, -.06, 0)], (.13, .11, .06))] + [(p, (.18, .15, .08)) for p in pect(.27, -.05, .09, .13, .07, .13)], 14, 20, .13, .015); f.done('f_grouper')
def shk(t, y): return mix((.72, .74, .74), (.095, .125, .145), ss(-.32, -.10, y + .06 * math.sin(t * 40)))
SH = [(0, .008, -.010, .010), (.05, .034, -.026, .036), (.14, .060, -.046, .060), (.27, .083, -.066, .073), (.40, .092, -.078, .077), (.58, .070, -.060, .055), (.78, .036, -.034, .028), (.93, .019, -.017, .014), (1, .021, -.012, .008)]
D = (.08, .105, .125); f = fish('shark', 3.6, SH, shk, [([(.95, .018, 0), (1.06, .10, 0), (1.17, .205, 0), (1.19, .20, 0), (1.085, .02, 0), (1.10, -.06, 0), (1.12, -.115, 0), (1.10, -.115, 0), (.98, -.012, 0)], D), ([(.36, .088, 0), (.43, .15, 0), (.485, .195, 0), (.50, .19, 0), (.495, .13, 0), (.52, .078, 0)], D), ([(.76, .036, 0), (.80, .062, 0), (.815, .060, 0), (.825, .030, 0)], D), ([(.76, -.034, 0), (.80, -.058, 0), (.815, -.056, 0), (.825, -.026, 0)], D)] + [([(.27, -.035, s * .062), (.33, -.055, s * .14), (.42, -.085, s * .225), (.435, -.085, s * .222), (.41, -.055, s * .12), (.41, -.045, s * .062)], D) for s in (-1, 1)] + [([(.62, -.05, s * .035), (.67, -.075, s * .08), (.685, -.074, s * .078), (.69, -.045, s * .03)], D) for s in (-1, 1)] + [([(.195 + .014 * i, .030, s * .0675), (.199 + .014 * i, .030, s * .0680), (.205 + .014 * i, -.030, s * .0690), (.200 + .014 * i, -.030, s * .0685)], (.01, .012, .014)) for s in (-1, 1) for i in range(5)], 16, 26, .10, .0075); f.done('f_shark')
def whl(t, y): g = .5 + .5 * math.sin(y * 34); return mix((.045, .062, .075), mix((.50, .53, .54), (.24, .27, .29), ss(.4, .7, g)), ss(-.28, -.5, y) * ss(.62, .45, t))
WH = [(0, .012, -.03, .02), (.04, .035, -.055, .055), (.14, .060, -.095, .090), (.30, .083, -.115, .105), (.45, .088, -.098, .100), (.65, .062, -.055, .062), (.85, .033, -.027, .026), (1, .016, -.013, .012)]
f = fish('whale', 15., WH, whl, [([(.64, .062, 0), (.69, .092, 0), (.72, .088, 0), (.74, .048, 0)], (.05, .065, .08))] + [([(.24, -.06, s * .09), (.29, -.09, s * .17), (.40, -.13, s * .29), (.45, -.14, s * .33), (.45, -.13, s * .32), (.36, -.09, s * .18), (.33, -.065, s * .095)], (.30, .33, .35)) for s in (-1, 1)] + [([(.95, 0, 0), (1.0, 0, s * .06), (1.09, 0, s * .16), (1.13, 0, s * .18), (1.09, 0, s * .09), (1.07, 0, 0)], (.05, .065, .08)) for s in (-1, 1)], 16, 26, .19, .003); f.done('f_whale')
# manta: a grid sheet thick in the middle; alpha is wing swing
b = M(); nx, nz = 18, 9; W = 2.1
for side in (1, -1):
    rs, cs, us = [], [], []
    for i in range(nx + 1):
        u = i / nx * 2 - 1; a = abs(u); lead = .95 - 1.05 * a ** 1.5 - .12 * math.exp(-(a / .10) ** 2); trail = -.85 + 1.0 * a ** .75 * (1 - .25 * a); trail = min(trail, lead - .02); r, c, uu = [], [], []
        for j in range(nz + 1): v = j / nz; z = lead + (trail - lead) * v; th = .17 * (1 - a) ** 1.6 * math.sin(pi * min(1, v * 1.0 + .02)) ** .8 + .006; r.append((u * W, side * th * (1 if side > 0 else .7), z)); top = mix((.022, .030, .040), (.55, .58, .60), ss(.10, .02, abs(a - .30 - .25 * v)) * ss(.55, .2, v) * .8); bot = mix((.80, .82, .82), (.10, .12, .14), ss(.75, 1.05, a + .3 * v)); c.append(list(top if side > 0 else bot) + [a ** 1.5]); uu.append((u * 8, v * 8))
        rs.append(r); cs.append(c); us.append(uu)
    b.loft('scale', rs if side > 0 else rs[::-1], cs if side > 0 else cs[::-1], us if side > 0 else us[::-1], False)
for s in (-1, 1): b.tube('scale', [(s * .30, 0, .80), (s * .33, -.03, 1.0), (s * .27, -.06, 1.18), (s * .20, -.05, 1.25)], [.075, .06, .045, .01], 6, [(.03, .04, .05, 0)] * 4)
b.tube('scale', [(0, .02, -.75), (0, .02, -1.4), (0, 0, -2.3)], [.05, .022, .004], 5, [(.02, .03, .04, 0)] * 3); b.done('f_manta')
# turtle
b = M(); rs, cs, us = [], [], []
for t in np.linspace(0, 1, 9):
    w = .40 * math.sin(pi * (t * .93 + .035)) ** .62; h = .20 * math.sin(pi * (t * .9 + .05)) ** .7; r, c, u = [], [], []
    for j in range(14): g = j / 14 * 2 * pi; y = math.sin(g); x = math.cos(g); r.append((x * w, y * h * (1 if y > 0 else .35), .50 - t * 1.02)); k = ss(.55, .85, .5 + .5 * math.cos(g * 5) * math.cos(t * 17)); c.append(list(mix((.095, .050, .018), (.36, .22, .075), k) if y > -.05 else (.62, .55, .33)) + [0]); u.append((t * 6, j / 14 * 8))
    rs.append(r); cs.append(c); us.append(u)
b.loft('scale', rs, cs, us); SK = (.16, .19, .085); b.tube('scale', [(0, .02, .46), (0, .05, .58), (0, .07, .70), (0, .06, .80), (0, .03, .84)], [.07, .075, .085, .06, .01], 9, [(*SK, 0)] * 5)
for s in (-1, 1): b.add('fin', [(s * .30, 0, .36), (s * .55, .02, .42), (s * .85, 0, .22), (s * 1.0, -.02, -.05), (s * .93, -.02, -.02), (s * .62, 0, .16), (s * .34, 0, .16)], [list(range(7))], [(i, i) for i in range(7)], [(*SK, q) for q in (.05, .3, .75, 1, .95, .4, .05)], False); b.add('fin', [(s * .24, 0, -.38), (s * .42, 0, -.46), (s * .45, -.01, -.68), (s * .36, -.01, -.70), (s * .22, 0, -.46)], [list(range(5))], [(i, i) for i in range(5)], [(*SK, q) for q in (0, .1, .3, .3, 0)], False)
b.done('f_turtle')
# jellyfish: bell and ribbons, alpha is pulse
b = M(); rs, cs, us = [], [], []
for t in np.linspace(0, 1, 9):
    a = t * 1.75; r0 = .26 * math.sin(min(a, 1.62)) * (1 if a < 1.62 else .96); y = .22 * math.cos(a); rs.append([(math.cos(g) * r0 * (1 + .04 * math.cos(g * 8) * t), y, math.sin(g) * r0 * (1 + .04 * math.cos(g * 8) * t)) for g in np.arange(16) / 16 * 2 * pi]); cs.append([list(mix((.85, .60, .80), (.55, .16, .45), t ** 3)) + [t * .5]] * 16); us.append([(t, j / 16) for j in range(16)])
b.loft('jelly', rs, cs, us)
for i in range(14):
    g = i / 14 * 2 * pi; r0 = .22 if i % 2 else .07; L = R.uniform(.7, 1.1) if i % 2 else R.uniform(.5, .7); w = .008 if i % 2 else .045; tn = Vector((-math.sin(g), 0, math.cos(g))); P = [Vector((math.cos(g) * r0, .0, math.sin(g) * r0)) + Vector((math.sin(k * 3 + i) * .04, -L * k, math.cos(k * 4 + i) * .04)) for k in np.linspace(0, 1, 7)]
    b.loft('jelly', [[p - tn * w * (1 - .8 * k / 6), p + tn * w * (1 - .8 * k / 6)] for k, p in enumerate(P)], [[(.80, .45, .70, .5 + .5 * k / 6)] * 2 for k in range(7)], [[(0, k / 6), (1, k / 6)] for k in range(7)], False)
b.done('f_jelly')

# ---- weeds ----
def ribbon(b, base, dir_, H, w, n, c0, c1, lean=.0, ruf=0., twist=0., hm=None, tip=.15, mat='weed2'):
    hm = hm or H; L, C, U = [], [], []; d = Vector((math.cos(dir_), 0, math.sin(dir_))); s = Vector((-d.z, 0, d.x)); fr = R.uniform(8, 13); ph = R.uniform(0, 6)
    for k in range(n + 1):
        t = k / n; p = Vector(base) + Vector((0, H * t * (1 - lean * .25 * t), 0)) + d * lean * H * t * t; W = w * (math.sin(pi * min(.12 + t * .88, 1)) ** .6 if tip < 1 else 1) * (1 - (1 - tip) * t ** 3); q = (s * math.cos(twist * t) + d * math.sin(twist * t)); r = d * ruf * w; h = p.y / hm; c = mix(c0, c1, t)
        L.append([p - q * W + r * math.sin(fr * t + ph), p + r * .25, p + q * W + r * math.sin(fr * t + ph + 2.4)] if ruf else [p - q * W, p + q * W]); m = len(L[-1]); C.append([[*(np.array(c) * (1.18 if ruf and i == 1 else 1)), h] for i in range(m)]); U.append([(i / (m - 1), p.y) for i in range(m)])
    b.loft(mat, L, C, U, False)
G0, G1 = (.030, .070, .022), (.13, .24, .055); K0, K1 = (.075, .068, .014), (.27, .20, .030)
def kelp(name, H, st, step, nb, seed):
    global R; R = np.random.default_rng(seed); b = M()
    for i in range(st):
        a = i / st * 2 * pi + R.uniform(-.5, .5); r = R.uniform(.05, .35); h = H * R.uniform(.72, 1); ox, oz = math.cos(a) * r, math.sin(a) * r; pt = lambda t: (ox * (1 + 1.6 * t) + .10 * math.sin(t * 7 + i), h * t, oz * (1 + 1.6 * t) + .10 * math.cos(t * 6 + i * 2)); b.tube('weed2', [pt(t) for t in np.linspace(0, 1, 7)], np.linspace(.022, .009, 7), 4, [(*mix(K0, K1, t), h * t / H) for t in np.linspace(0, 1, 7)])
        y = .5 + R.uniform(0, .3); k = 0
        while y < h * .99:
            x, yy, z = pt(y / h); g = k * 2.4 + i; L = R.uniform(.55, .85) * (1 - .35 * y / h) + .1; t0 = Vector((x, yy, z)); d = Vector((math.cos(g), 0, math.sin(g))); q = t0 + d * .07; b.add('weed2', [q + Vector((math.cos(e) * .028, .03 * s, math.sin(e) * .028)) for s in (-1, 1) for e in (0, 2.1, 4.2)], [[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5], [3, 4, 5]], [(0, yy)] * 6, [(.34, .26, .05, yy / H)] * 6)
            S = Vector((-d.z, 0, d.x)); rows, C, U = [], [], []
            for m in range(nb + 1): t = m / nb; p = q + d * L * t * .86 + Vector((0, L * (.42 * t - .62 * t * t), 0)); w = .085 * math.sin(pi * min(.10 + .86 * t, 1)) ** .7 + .004; e = .030 * math.sin(t * 11 + g); rows.append([p - S * w + Vector((0, e, 0)), p + S * w - Vector((0, e, 0))]); c = mix(K0, K1, .35 + .65 * yy / H) if m else (.10, .08, .02); C.append([(*c, yy / H)] * 2); U.append([(0, yy), (1, yy)])
            b.loft('weed2', rows, C, U, False); y += step * R.uniform(.8, 1.2); k += 1
    return b.done(name)
kelp('kelp0', 7.5, 3, .24, 4, 3); kelp('kelp1', 5.0, 4, .24, 4, 4); kelp('kelp0_far', 7.5, 2, .52, 2, 3); kelp('kelp1_far', 5.0, 2, .52, 2, 4); R = np.random.default_rng(8)
b = M(); [ribbon(b, (R.normal(0, .26), 0, R.normal(0, .26)), R.uniform(0, 6.3), R.uniform(.40, .95), R.uniform(.011, .019), 4, G0, mix(G1, (.30, .34, .10), R.uniform(0, .5)), R.uniform(.1, .5), 0, R.uniform(-1, 1), .85) for _ in range(30)]; b.done('seagrass')
b = M(); [ribbon(b, (R.normal(0, .10), 0, R.normal(0, .10)), i / 11 * 6.3, R.uniform(.6, 1.15), R.uniform(.05, .085), 7, (.060, .030, .012), (.24, .115, .030), R.uniform(.25, .7), .45, .3, 1.15, .4) for i in range(11)]; b.done('wrack')
b = M(); [ribbon(b, (R.normal(0, .06), 0, R.normal(0, .06)), i / 16 * 6.3, R.uniform(.22, .42), R.uniform(.05, .10), 4, (.16, .012, .030), (.52, .055, .085), R.uniform(.3, 1.), .6, .4, .42, .7) for i in range(16)]; b.done('redweed')
b = M(); [ribbon(b, (R.normal(0, .05), 0, R.normal(0, .05)), i / 9 * 6.3, R.uniform(.25, .5), R.uniform(.09, .15), 5, (.045, .16, .020), (.22, .50, .060), R.uniform(.5, 1.1), .5, .2, .5, .7) for i in range(9)]; b.done('lettuce')
# ---- on land ----
F0, F1 = (.014, .036, .009), (.065, .145, .024)
def frond(b, base, a, L, w, n, H, c0, c1, mat='leaf', saw=0):
    d = Vector((math.cos(a), 0, math.sin(a))); s = Vector((-d.z, 0, d.x)); rows, C, U = [], [], []
    for k in range(n + 1): t = k / n; p = Vector(base) + d * L * (t * .75 + .25 * t * t) + Vector((0, H * math.sin(t * 2.1) / .95, 0)); W = w * math.sin(pi * min(.08 + .9 * t, 1)) ** .7 * (1 - saw * (k % 2)); q = Vector((0, .35 * W, 0)); c = mix(c0, c1, .25 + .75 * t); rows.append([p - s * W + q, p, p + s * W + q]); C.append([(*c, t * .8), (*mix(c, (.02, .05, .01), .35), t * .8), (*c, t * .8)]); U.append([(0, t), (.5, t), (1, t)])
    b.loft(mat, rows, C, U, False)
b = M(); [frond(b, (0, .04, 0), i / 11 * 6.28 + R.uniform(-.2, .2), R.uniform(.6, .95), .085, 8, R.uniform(.22, .5), F0, F1, saw=.55) for i in range(11)]; b.done('fern')
b = M(); [frond(b, (0, .1, 0), i * 2.4, R.uniform(.8, 1.5), .125, 7, R.uniform(.6, 1.35), (.014, .036, .010), (.075, .155, .026)) for i in range(9)]; b.tube('leaf', [(0, 0, 0), (0, .5, 0), (.02, .9, 0)], [.07, .06, .03], 6, [(.10, .11, .04, 0)] * 3); b.done('banana')
b = M(); [ribbon(b, (R.normal(0, .09), 0, R.normal(0, .09)), R.uniform(0, 6.3), R.uniform(.18, .34), .008, 3, F0, F1, .3, mat='leaf') for _ in range(9)]
for i in range(7):
    c = Vector((R.normal(0, .13), R.uniform(.22, .40), R.normal(0, .13))); col = [(.80, .10, .16), (.85, .55, .06), (.75, .70, .72)][i % 3]; b.tube('leaf', [(c.x * .5, 0, c.z * .5), c], [.004, .003], 3, [(*F1, 0), (*F1, .5)])
    for k in range(5): a = k * 1.257 + i; d = Vector((math.cos(a), .35, math.sin(a))) * .042; s = Vector((-math.sin(a), 0, math.cos(a))) * .018; b.add('leaf', [c, c + d * .6 + s, c + d, c + d * .6 - s], [[0, 1, 2, 3]], [(0, 0)] * 4, [(*[x * .5 for x in col], .5)] + [(*col, .5)] * 3)
b.done('flower')
b = M(); [ribbon(b, (R.normal(0, .16), 0, R.normal(0, .16)), R.uniform(0, 6.3), R.uniform(.22, .55), R.uniform(.008, .014), 3, (.035, .06, .014), mix((.13, .20, .04), (.34, .30, .11), R.uniform(0, .7)), R.uniform(.2, .8), mat='leaf') for _ in range(22)]; b.done('tussock')
def tree(name, H, seed, far):
    global R; R = np.random.default_rng(seed); b = M(); top = Vector((R.normal(0, .5), H * .62, R.normal(0, .5))); BK = (.20, .15, .10); tr = [Vector((0, -.6, 0)), Vector((.05, H * .2, .1)), top * .7 + Vector((0, 0, .15)), top]; b.tube('bark', tr, [.30, .22, .16, .10], 4 if far else 7, [(*BK, 1)] * 4); C = []
    for i in range(6 if H > 5 else 5):
        a = i * 1.15 + R.uniform(-.3, .3); r = 0 if i == 0 else R.uniform(1.1, 1.9) * H / 6.5; c = top + Vector((math.cos(a) * r, R.uniform(-.1, .9) + (1.1 if i == 0 else 0), math.sin(a) * r)); q = R.uniform(1.0, 1.5) * H / 6.5; C.append((c, q))
        if not far and i: b.tube('bark', [top * .72, (top * .5 + c * .5) - Vector((0, .15, 0)), c], [.09, .06, .03], 4, [(*BK, 1)] * 3)
    for i, (c, q) in enumerate(C):
        n, k = (5, 4) if far else (7, 5); ph = R.uniform(0, 6); rs, cs = [], []
        for t in np.linspace(.0, 1, k): y = math.cos(pi * t); rs.append([c + Vector((math.cos(g) * math.sin(pi * t) * q * 1.18, y * q * .68, math.sin(g) * math.sin(pi * t) * q * 1.18)) * (.80 if not far else 1.02) * (1 + .13 * math.sin(g * 3 + ph + t * 5)) for g in np.arange(n) / n * 2 * pi]); cs.append([(*mix((.014, .032, .010), (.085, .17, .032), ss(-.7, .9, y) * (.8 + .3 * math.sin(g * 2 + ph))), .25 + .4 * ss(-1, 1, y)) for g in np.arange(n) / n * 2 * pi])
        b.loft('leaf', rs[::-1], cs[::-1])
        for _ in range(5 if far else 60):
            v = Vector(R.normal(0, 1, 3)).normalized(); v.y = abs(v.y) * 1.0 - .28; v.normalize(); p = c + Vector((v.x * 1.18, v.y * .68, v.z * 1.18)) * q * R.uniform(.80, 1.06); s = R.uniform(.26, .42) * (2.1 if far else 1); d = (Vector(R.normal(0, 1, 3)) + v * .5 + Vector((0, -.3, 0))).normalized(); e = v.cross(d).normalized(); col = mix((.026, .062, .014), (.13, .235, .042), min(1, max(0, .5 + .5 * v.y + R.normal(0, .16)))); b.add('leaf', [p - d * s, p + e * s * .42, p + d * s, p - e * s * .42], [[0, 1, 2, 3]], [(0, 0)] * 4, [(*col, .55 + .3 * v.y)] * 4)
    b.done(name + ('_far' if far else ''))
[tree('tree' + str(i), h, 60 + i, f) for i, h in enumerate((6.8, 5.2)) for f in (0, 1)]; R = np.random.default_rng(31)
# ---- reef ----
def fan(name, c, H=1.2):
    b = M(); seg = []
    def grow(p, a, L, w, d):
        q = (p[0] + math.sin(a) * L, p[1] + math.cos(a) * L); seg.append((p, q, w, d))
        if d < 7 and q[1] < H * 1.02 and abs(q[0]) < H * .8:
            for s in (-1, 1): grow(q, a * .92 + s * R.uniform(.20, .48), L * R.uniform(.80, .97), w * .74, d + 1)
    grow((0, 0), 0, .15, .022, 0)
    for p, q, w, d in seg: n = Vector((q[1] - p[1], -(q[0] - p[0]), 0)).normalized() * w; z = .12 * math.sin(p[0] * 3); z2 = .12 * math.sin(q[0] * 3); b.add('weed2', [Vector((*p, z)) - n, Vector((*p, z)) + n, Vector((*q, z2)) + n * .8, Vector((*q, z2)) - n * .8], [[0, 1, 2, 3]], [(0, p[1]), (1, p[1]), (1, q[1]), (0, q[1])], [(*mix(c, (.95, .75, .6), .06 * d), .12 * p[1] / H)] * 2 + [(*mix(c, (.95, .75, .6), .06 * d), .12 * q[1] / H)] * 2)
    b.done(name)
fan('fan0', (.42, .035, .16)); R = np.random.default_rng(12); fan('fan1', (.62, .28, .03), 1.0)
def sponge(name, c):
    b = M()
    for i in range(6): a = i * 1.1; r = 0 if i == 0 else R.uniform(.14, .26); h = R.uniform(.35, .95) * (1 if i else 1.1); w = R.uniform(.055, .085); P = [(0, w * .8), (.3, w), (.8, w * 1.25), (1, w * 1.38), (1.01, w * 1.05), (.80, w * .85), (.6, w * .6)]; lx, lz = math.cos(a) * r, math.sin(a) * r; b.loft('reef', [[(lx * (1 + .7 * y) + math.cos(g) * q * (1 + .08 * math.sin(g * 5)), y * h, lz * (1 + .7 * y) + math.sin(g) * q * (1 + .08 * math.sin(g * 5))) for g in np.arange(10) / 10 * 2 * pi] for y, q in P], [[(*mix([x * .5 for x in c], c, y), 1 if j < 4 else .3)] * 10 for j, (y, q) in enumerate(P)])
    b.done(name)
sponge('sponge0', (.62, .16, .42)); sponge('sponge1', (.85, .45, .05))
def dome(name, c, c2, r=.5, n=26, k=14):
    b = M(); rs, cs = [], []
    for t in np.linspace(0, 1, k):
        a = t * 1.7; row, col = [], []
        for g in np.arange(n) / n * 2 * pi: x, y, z = math.sin(a) * math.cos(g), math.cos(a), math.sin(a) * math.sin(g); v = math.sin(x * 15 + 2.4 * math.sin(z * 8)) * math.sin(z * 13 + 2.2 * math.sin(x * 9 + y * 5)); q = r * (1 + .045 * v + .07 * math.sin(x * 3 + 1) * math.cos(z * 4)); row.append((x * q * 1.15, y * q * .82, z * q)); col.append((*mix(c2, c, ss(-.4, .4, v)), .45 + .55 * ss(-.5, .3, v)))
        rs.append(row); cs.append(col)
    b.loft('reef', rs[::-1], cs[::-1]); b.done(name)
dome('brain0', (.62, .50, .16), (.16, .20, .06)); dome('brain1', (.30, .52, .42), (.07, .15, .15), .42)
def stag(name, c, tipc, seed):
    global R; R = np.random.default_rng(seed); b = M()
    def grow(p, d, L, w, k):
        q = p + d * L; b.tube('reef', [p, p + d * L * .55, q], [w, w * .85, w * .62 if k < 3 else w * .3], 5, [(*mix(c, tipc, k / 4 + e), 1) for e in (0, .1, .25)])
        if k < 3:
            for _ in range(3 if k == 0 else 2): e = (d + Vector((R.normal(0, .5), R.uniform(.05, .5), R.normal(0, .5)))).normalized(); grow(q - d * w * .4, e, L * R.uniform(.65, .9), w * .68, k + 1)
    for i in range(5): a = i * 1.26; grow(Vector((math.cos(a) * .10, -.05, math.sin(a) * .10)), Vector((math.cos(a) * .6, 1, math.sin(a) * .6)).normalized(), .24, .040, 0)
    b.done(name)
stag('stag0', (.70, .33, .20), (.95, .82, .72), 5); stag('stag1', (.20, .24, .60), (.72, .76, .98), 6)
b = M()   # anemone
b.loft('reef', [[(math.cos(g) * r, y, math.sin(g) * r) for g in np.arange(12) / 12 * 2 * pi] for y, r in ((0, .16), (.10, .13), (.17, .17), (.19, .0))], [[(.45, .10, .16, 1)] * 12] * 4)
for i in range(46):
    r = .165 * math.sqrt(i / 46); a = i * 2.4; o = Vector((math.cos(a) * r, .18, math.sin(a) * r)); d = Vector((math.cos(a) * r * 5, 1, math.sin(a) * r * 5)).normalized(); P = [o + d * .24 * t + Vector((0, -.05 * t * t * r * 6, 0)) for t in (0, .5, 1)]; b.tube('weed2', P, [.013, .011, .012], 4, [(.40, .22, .16, .0), (.60, .42, .25, .2), (.85, .45, .70, .42)])
b.done('anem')
b = M()   # giant clam
for s in (-1, 1):
    rs, cs = [], []
    for t in np.linspace(0, 1, 7): rs.append([(x * .5 * math.sin(pi * (.12 + .5 * t)) , .10 + .24 * t, s * (.30 * math.sin(pi * t * .62) * (1 - x * x) ** .4 + .07 * t) + s * .035 * math.cos(x * 15) * t + s * .10 * t) for x in np.linspace(-1, 1, 17)]); cs.append([(*mix((.55, .50, .42), (.80, .76, .68), t), .5 + .5 * t)] * 17)
    b.loft('reef', rs, cs, None, False)
b.loft('reef', [[(x * .44, .30 + .02 * math.sin(x * 20), z * .20 * (1 - x * x) ** .4 * 1.0) for x in np.linspace(-1, 1, 17)] for z in np.linspace(-1, 1, 5)], [[(*mix((.02, .12, .42), (.05, .62, .60), ss(.2, 1, abs(z)) * (.5 + .5 * math.sin(x * 30))), 1) for x in np.linspace(-1, 1, 17)] for z in np.linspace(-1, 1, 5)], None, False); b.done('clam')

# ---- weapons, held along +y, edge toward -z ----
def blade(b, L, w, th, curve, c, tip=.18, mat='steel', y0=.10, n=12, notch=0, fuller=True):
    rows, cols, us = [], [], []
    for i in range(n + 1):
        t = i / n; z = curve * t * t; k = w * (1 - .12 * t) * (1 if t < 1 - tip else math.sqrt(max(0, 1 - ((t - 1 + tip) / tip) ** 2)) + .02); e = k; e -= notch * R.uniform(0, 1) * (i % 3 == 1) * w; y = y0 + L * t; m = .5 * (1 if fuller else .9)
        rows.append([(0, y, z - e), (th, y, z - e * .42), (th * .72, y, z + k * .18), (th, y, z + k * .5), (0, y, z + k * .62), (-th, y, z + k * .5), (-th * .72, y, z + k * .18), (-th, y, z - e * .42)]); cols.append([(*[x * q for x in c], 1) for q in (1.25, .85, .62, .8, .7, .8, .62, .85)]); us.append([(j / 8, y * 3) for j in range(8)])
    b.loft(mat, rows, cols, us)
def grip(b, y0, y1, r, c, mat='wrap'): n = 9; b.tube(mat, [(0, y0 + (y1 - y0) * i / n, .006 * math.sin(i / n * pi)) for i in range(n + 1)], [r * (1 + .10 * (i % 2)) for i in range(n + 1)], 8, [(*[x * (1 if i % 2 else .7) for x in c], 1) for i in range(n + 1)])
def knob(b, y, r, c, mat='gilt'): b.loft(mat, [[(math.cos(g) * q * r, y + h * r, math.sin(g) * q * r) for g in np.arange(8) / 8 * 2 * pi] for h, q in ((-1, .05), (-.7, .72), (0, 1), (.7, .72), (1, .2))], [[(*c, 1)] * 8] * 5)
def shell_guard(b, y, r, c, mat='gilt'): b.loft(mat, [[(math.cos(g) * q * r * .75, y - (1 - q) * .03 + .035 * math.sin(g) * -1 * q, math.sin(g) * q * r - r * .25) for g in np.arange(14) / 14 * 2 * pi] for q in (.15, .6, .92, 1, .95)], [[(*[x * m for x in c], 1)] * 14 for m in (.8, 1, 1.1, 1.3, .7)])
def bow(b, y0, y1, d, r, c, mat='gilt'): b.tube(mat, [(0, y0 + (y1 - y0) * t, -d * math.sin(pi * t) ** .7) for t in np.linspace(0, 1, 9)], [r * (1.3 - .5 * abs(t * 2 - 1)) for t in np.linspace(0, 1, 9)], 6, [(*c, 1)] * 9)
ONE = (1, 1, 1); ST = (.55, .57, .60); RU = (.30, .19, .12)
b = M(); blade(b, .62, .034, .006, .07, RU, .16, 'rusty', notch=.35); grip(b, -.075, .085, .015, (.16, .10, .06)); shell_guard(b, .095, .062, (.20, .13, .09), 'rusty'); bow(b, .09, -.085, .058, .006, (.20, .13, .09), 'rusty'); knob(b, -.09, .019, (.22, .15, .10), 'rusty'); b.done('w_rust')
b = M(); blade(b, .70, .036, .006, .10, ST, .20); grip(b, -.075, .085, .015, (.05, .035, .030)); shell_guard(b, .095, .070, ONE); bow(b, .09, -.085, .060, .007, ONE); knob(b, -.092, .021, ONE); b.done('w_cutlass')
b = M(); b.tube('haft', [(0, y, .012 * math.sin(y * 4)) for y in np.linspace(-.22, .52, 8)], [.017, .018, .017, .016, .016, .016, .017, .018], 8, [(.30, .16, .075, 1)] * 8); grip(b, -.20, -.02, .019, (.20, .035, .025)); ax_ = [(.40, -.02), (.385, -.07), (.33, -.135), (.36, -.165), (.44, -.172), (.52, -.160), (.545, -.13), (.50, -.07), (.485, -.02), (.485, .03), (.50, .09), (.455, .055), (.40, .03)]; b.loft('steel', [[(x * (1 if q > -.12 else .25), y, q) for y, q in ax_] for x in (-.013, .013)], [[(*[v * (1.5 if q < -.13 else .75) for v in ST], 1) for y, q in ax_]] * 2)
for s in (-1, 1): b.add('steel', [(s * .013 * (1 if q > -.12 else .25), y, q) for y, q in ax_] + [(s * .013, .445, -.03)], [[i, (i + 1) % 13, 13][::s] for i in range(13)], [(q * 3, y * 3) for y, q in ax_] + [(0, 0)], [(*[v * (1.5 if q < -.13 else .75) for v in ST], 1) for y, q in ax_] + [(*[v * .7 for v in ST], 1)], False)
b.done('w_axe')
b = M(); b.tube('haft', [(0, y, 0) for y in np.linspace(-.75, .72, 8)], .016, 8, [(.05, .16, .17, 1)] * 8); grip(b, -.10, .12, .019, (.35, .24, .12)); [knob(b, y, .026, ONE) for y in (-.76, .30, .70)]
for s in (-1, 0, 1):
    P = [(s * .105 * min(1, t * 2.6) ** .5, .72 + .36 * t * (1 if s else 1.12), 0) for t in np.linspace(0, 1, 7)]; b.tube('gilt', P, [.013, .013, .012, .011, .011, .010, .002], 6, [(1, 1, 1, 1)] * 7); tx, ty = P[-1][0], P[-1][1]; b.add('gilt', [(tx, ty + .03, 0), (tx - .026, ty - .07, 0), (tx, ty - .04, .008), (tx + .026, ty - .07, 0), (tx, ty - .04, -.008)], [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1]], [(0, 0)] * 5, [(1.2, 1.2, 1.2, 1)] * 5, False)
b.done('w_trident')
b = M(); blade(b, .78, .040, .007, .13, (.10, .75, .70), .24, 'tide'); grip(b, -.078, .088, .015, (.03, .10, .11)); shell_guard(b, .098, .078, ONE); bow(b, .09, -.09, .066, .008, ONE); knob(b, -.10, .025, (.2, 1, .9), 'tide')
b.tube('gilt', [(math.cos(t * 9) * .019, .11 + t * .20, math.sin(t * 9) * .030 + .002) for t in np.linspace(0, 1, 16)], np.linspace(.009, .003, 16), 5, [(1, 1, 1, 1)] * 16); b.done('w_tide')
b = M()   # flintlock: barrel runs along +y, grip bends to +z... held with the barrel forward
b.tube('steel', [(0, y, 0) for y in (-.02, .0, .10, .24, .34, .345, .35)], [.012, .019, .017, .014, .0135, .018, .017], 10, [(.32, .31, .30, 1)] * 7); b.tube('steel', [(0, .3505, 0), (0, .30, 0)], [.0165, .010], 10, [(.02, .02, .02, 1)] * 2)
b.loft('haft', [[(math.cos(g) * w, y + math.sin(g) * h * .55, z + math.sin(g) * h * .9) for g in np.arange(10) / 10 * 2 * pi] for y, z, w, h in ((.27, .018, .011, .010), (.15, .022, .015, .015), (.02, .024, .018, .020), (-.04, .036, .018, .024), (-.09, .068, .017, .022), (-.125, .105, .018, .022), (-.14, .13, .024, .026), (-.15, .145, .006, .006))], [[(.26, .125, .050, 1)] * 10] * 8); knob(b, -.142, .0265, ONE); b.p[('gilt', True)][0][-40:] = [[x, y, z + .128] for x, y, z in b.p[('gilt', True)][0][-40:]]
b.tube('gilt', [(0, .015, .045), (0, .0, .072), (0, -.035, .078), (0, -.055, .060)], .0035, 5, [(1, 1, 1, 1)] * 4); b.tube('steel', [(.021, -.01, -.004), (.024, -.025, -.030), (.022, -.008, -.044)], [.007, .006, .008], 5, [(.4, .4, .42, 1)] * 3); b.tube('gilt', [(0, .10, 0), (0, .115, 0)], [.0195, .0195], 10, [(1, 1, 1, 1)] * 2); b.tube('gilt', [(0, .22, 0), (0, .235, 0)], [.0172, .0172], 10, [(1, 1, 1, 1)] * 2); b.done('w_pistol')
# ---- the drowned crew: bones, posed by the game like the living one. Faces +z, feet at 0, arm and leg hang from their joints ----
BO, BD = (.62, .54, .40), (.34, .30, .20); RAG = (.10, .13, .12)
def bone(b, pts, rad, c=BO, n=6): b.tube('bones', pts, rad, n, [(*mix(BD, c, .5 + .5 * math.sin(3 * i + 1)), 1) for i in range(len(pts))])
def ell(b, c, r, col, n=12, k=8, a0=0., a1=pi, f=None, mat='bones'): b.loft(mat, [[(c[0] + math.cos(g) * math.sin(a) * r[0] * (f(a, g) if f else 1), c[1] - math.cos(a) * r[1], c[2] + math.sin(g) * math.sin(a) * r[2] * (f(a, g) if f else 1)) for g in np.arange(n) / n * 2 * pi] for a in np.linspace(a0, a1, k)], [[(*col, 1)] * n] * k)
b = M(); bone(b, [(0, .90, -.02), (0, 1.0, -.045), (0, 1.12, -.05), (0, 1.26, -.055), (0, 1.40, -.04), (0, 1.50, -.01), (0, 1.55, .0)], [.030, .034, .028, .032, .027, .024, .022], n=7)
for i, (y, w, d) in enumerate(((1.40, .105, .085), (1.345, .135, .105), (1.29, .150, .115), (1.235, .152, .115), (1.18, .142, .100), (1.13, .120, .070))):
    for s in (-1, 1): bone(b, [(s * w * math.sin(t * 2.75) * (1 if t < .9 else .95), y - .055 * t + .012 * math.sin(t * 3), -.055 + (d + .055) * (1 - math.cos(t * 2.75)) * .52) for t in np.linspace(0, 1, 8)], [.011, .013, .013, .013, .012, .011, .010, .009], n=5)
bone(b, [(0, 1.40, .070), (0, 1.30, .078), (0, 1.20, .070)], [.026, .022, .012]); [bone(b, [(s * .02, 1.415, .065), (s * .12, 1.435, .035), (s * .235, 1.41, -.01)], [.013, .012, .016]) for s in (-1, 1)]; [ell(b, (s * .15, 1.31, -.075), (.055, .085, .014), BD, 8, 5) for s in (-1, 1)]
[ell(b, (s * .075, .935, -.015), (.075, .085, .055), BO, 10, 6) for s in (-1, 1)]
def skull(a, g): z = math.sin(g); return 1 + .10 * max(0, -z) - .16 * max(0, z) * ss(1.9, 1.2, a) - .22 * ss(.55, .85, z) * math.exp(-((a - 1.42) / .20) ** 2) * (1 if abs(math.cos(g)) > .22 else .25)
ell(b, (0, 1.685, -.005), (.082, .108, .100), BO, 18, 13, .55, pi, skull); b.loft('bones', [[(x * w, y, z0 + .062 * math.cos(x * 1.5)) for x in np.linspace(-1, 1, 9)] for y, w, z0 in ((1.632, .052, .030), (1.602, .050, .034), (1.596, .050, .034))], [[(*mix((.05, .045, .03), BO, .5 + .5 * math.cos(x * 28)), 1) for x in np.linspace(-1, 1, 9)]] * 3, None, False)
b.loft('bones', [[(x * w, y, z0 + .066 * math.cos(x * 1.5)) for x in np.linspace(-1, 1, 11)] for y, w, z0 in ((1.588, .054, .026), (1.560, .056, .028), (1.540, .046, .024), (1.535, .040, .010))], [[(*mix((.05, .045, .03), BO, .5 + .5 * math.cos(x * 28) if k == 0 else 1), 1) for x in np.linspace(-1, 1, 11)] for k in range(4)], None, False)
for s in (-1, 1): ell(b, (s * .034, 1.690, .066), (.022, .020, .016), (.02, .018, .014), 8, 5); ell(b, (s * .034, 1.690, .080), (.0085, .0085, .006), (1, 1, 1), 6, 5, mat='eyes')
ell(b, (0, 1.650, .078), (.011, .018, .008), (.02, .018, .014), 6, 4)
for k in range(10):   # what is left of the coat
    a = k / 10 * 2 * pi; L = R.uniform(.22, .48); w = .085; q = lambda t, s: (math.cos(a + s * .33) * (.165 + .05 * t), .99 - L * t, math.sin(a + s * .33) * (.105 + .05 * t)); b.loft('rag', [[q(t, -1 + .7 * t * t), q(t, 0), q(t, 1 - .7 * t * t)] for t in (0, .4, .75, 1)], [[(*mix(RAG, (.045, .06, .055), t), 1)] * 3 for t in (0, .4, .75, 1)], None, False)
for s in (-1, 1): b.loft('rag', [[(s * x, y - .03 * abs(x), z) for x, z in ((.04, .085), (.13, .080), (.19, .02), (.17, -.06), (.05, -.085))] for y in (1.46, 1.36, 1.27 + .05 * s, 1.19)], [[(*mix(RAG, (.05, .07, .065), t), 1)] * 5 for t in (0, .3, .7, 1)], None, False)
ell(b, (0, 1.735, -.008), (.093, .078, .106), (.16, .035, .03), 14, 6, pi * .46, pi, mat='rag'); b.done('sk_body')
b = M(); bone(b, [(0, .03, 0), (0, -.10, .006), (0, -.36, .012), (0, -.43, .008)], [.034, .020, .018, .034]); bone(b, [(.012, -.45, .006), (.012, -.60, -.004), (.010, -.82, 0)], [.030, .017, .021]); bone(b, [(-.022, -.47, 0), (-.026, -.65, -.008), (-.018, -.82, 0)], [.012, .009, .013]); bone(b, [(0, -.845, -.05), (0, -.85, .04), (0, -.865, .16)], [.024, .028, .016]); [bone(b, [(x, -.862, .10), (x * 1.6, -.872, .20)], [.011, .007], n=4) for x in (-.025, 0, .025)]; b.done('sk_leg')
b = M(); bone(b, [(0, .02, 0), (0, -.08, .004), (0, -.25, 0), (0, -.30, 0)], [.027, .015, .014, .024]); bone(b, [(.012, -.31, 0), (.014, -.42, .004), (.008, -.54, 0)], [.016, .010, .014]); bone(b, [(-.014, -.31, 0), (-.016, -.42, -.004), (-.008, -.54, 0)], [.012, .009, .012]); ell(b, (0, -.575, 0), (.026, .036, .018), BO, 8, 5)
for i, x in enumerate((-.020, -.007, .007, .020)): bone(b, [(x, -.60, .0), (x * 1.15, -.645, .014), (x * 1.1, -.665, .038)], [.009, .008, .006], n=4)
b.done('sk_arm')
bl.save(f'{BL}/sea.blend')
