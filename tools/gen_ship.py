"""The wreck of the galleon. Local axes: +z bow, +x starboard, y up from the keel. ~58 m overall."""
import sys, numpy as np, math, bl
from mathutils import Matrix, Vector
import os
LITE = bool(os.environ.get('LITE'))   # browser build: longer hull segments, no hidden plank edges
O, BL = sys.argv[1:3]; bl.reset(); R = np.random.default_rng(21); parts = []
LEN = 46.0
def half(z, y):
    """hull half-breadth at station z (-23..23), height y"""
    t = (z + 23) / 46; full = 5.9 * (1 - np.clip((t - .62) / .40, 0, 1) ** 2.2) * (1 - .30 * np.clip((.30 - t) / .30, 0, 1) ** 1.6)
    kr = keel(z); yy = np.clip((y - kr) / 7.0, 0, 1.75); sec = np.where(yy < 1, np.sqrt(np.clip(1 - (1 - np.clip(yy, 0, 1)) ** 2.3, 0, 1)), 1 - .16 * (yy - 1) ** 1.4)
    v = .32 + .68 * (1 - np.clip((t - .72) / .28, 0, 1)); return np.maximum(full * sec ** (1 / v), .06)
def keel(z): t = (z + 23) / 46; return 4.6 * np.clip((t - .80) / .20, 0, 1) ** 2 + 1.7 * np.clip((.10 - t) / .10, 0, 1) ** 2
def sheer(z): t = (z + 23) / 46; return 9.4 + 1.5 * (2 * t - .9) ** 2 + 3.4 * ss(.27, .24, t) + 1.3 * ss(.80, .83, t)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def holes(z, y, side):
    """>0 where the planking has been torn away"""
    o = -1.
    for hz, hy, rz, ry, s in ((1.5, 3.1, 4.3, 3.4, 1), (-9, 6.2, 2.4, 1.7, -1), (12, 5.5, 3.4, 2.4, -1), (15.5, 3.4, 2.0, 1.5, 1), (-16, 4.5, 2.0, 1.5, 1), (4, 9.6, 3.2, 1.7, -1), (-4, 9.9, 2.2, 1.3, 1)):
        if s == side: o = max(o, 1 - ((z - hz) / rz) ** 2 - ((y - hy) / ry) ** 2)
    return o
class Soup:
    def __init__(s): s.v, s.f, s.u, s.c = [], [], [], []
    def quad(s, p, uv, c): n = len(s.v); s.v += [list(q) for q in p]; s.f.append([n, n + 1, n + 2, n + 3]); s.u += [list(q) for q in uv]; s.c += [c] * 4
    def box(s, m, sx, sy, sz, c=None, ua=None):
        """m 4x4; long axis z. uv follows the grain."""
        c = c or shade(); ua = R.uniform(0, 1, 2) if ua is None else ua; x, y, z = sx / 2, sy / 2, sz / 2; P = lambda a, b, d: (m @ Vector((a * x, b * y, d * z)))[:]
        off = lambda u, v: (ua[0] + u / 2, ua[1] + v / 2)
        for q, w in ((((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), sy), (((-1, -1, 1), (-1, 1, 1), (-1, 1, -1), (-1, -1, -1)), sy), (((-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1)), sx), (((-1, -1, 1), (-1, -1, -1), (1, -1, -1), (1, -1, 1)), sx)):
            s.quad([P(*a) for a in q], [off(a[2] * sz / 2, (a[1] if w == sy else a[0]) * w / 2) for a in q], c)
        for d in (1, -1): s.quad([P(-1, -1, d), P(1, -1, d), P(1, 1, d), P(-1, 1, d)][::d], [off(a * .1, b * .1) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))][::d], [q * .55 for q in c[:3]] + [1])
    def out(s, name, mat='plank'): o = bl.mesh(name, s.v, s.f, mat, s.u, s.c, smooth=False); parts.append(o); return o
def shade(): g = R.uniform(.62, 1.12); w = R.uniform(-.05, .05); return [g + w, g, g - w, 1]
def frame(p, q, up=(0, 1, 0), roll=0):
    p, q = Vector(p), Vector(q); d = (q - p); L = d.length; d.normalize(); up = Vector(up); x = up.cross(d)
    if x.length < 1e-3: x = Vector((1, 0, 0))
    x.normalize(); y = d.cross(x); m = Matrix((x, y, d)).transposed().to_4x4(); m.translation = (p + q) / 2; return m @ Matrix.Rotation(roll, 4, 'Z'), L
def beam(s, p, q, w, h, c=None, up=(0, 1, 0), roll=0): m, L = frame(p, q, up, roll); s.box(m, w, h, L, c)

# --- hull planks: strakes split into short boards, each with thickness, gaps, sag and jagged ends ---
S = Soup()
for side in (-1, 1):
    for k in range(48):
        g0, g1 = k / 48, (k + 1) / 48; z = -23 + R.uniform(-3, 0)
        while z < 23:
            L = R.uniform(2.6, 4.6); z0, z1 = max(z, -23), min(z + L, 23.); z += L
            if z1 - z0 < .4: continue
            c = shade(); off = R.uniform(-.035, .045); n = max(2, int((z1 - z0) / (1.1 if LITE else .55))); zs = np.linspace(z0 + .012, z1 - .012, n + 1); ua = R.uniform(0, 1, 2)
            loose = R.random() < .035; missing = R.random() < .012 + .06 * (g0 > .86)
            if missing: continue
            segs = []
            for a in zs:
                kl, sh = keel(a), sheer(a); ya = kl + (sh - kl) * (g0 ** .92) + .008; yb = kl + (sh - kl) * (g1 ** .92) - .008; bow = .16 * np.sin((a - z0) / (z1 - z0) * np.pi) * loose
                segs.append((a, ya, yb, float(half(a, ya)) + off + bow, float(half(a, yb)) + off + bow))
            for i in range(n):
                a, b = segs[i], segs[i + 1]; zm, ym = (a[0] + b[0]) / 2, (a[1] + a[2]) / 2
                jag = .30 * np.sin(k * 12.9898 + side) + R.uniform(-.12, .12)
                if holes(zm, ym, side) > jag: continue
                T = .11; o = [(side * a[3], a[1], a[0]), (side * b[3], b[1], b[0]), (side * b[4], b[2], b[0]), (side * a[4], a[2], a[0])]; q = [(p[0] - side * T, p[1], p[2]) for p in o]
                uv = [(ua[0] + a[0] / 2, ua[1]), (ua[0] + b[0] / 2, ua[1]), (ua[0] + b[0] / 2, ua[1] + .115), (ua[0] + a[0] / 2, ua[1] + .115)]
                w = (lambda l: l[::-1]) if side > 0 else (lambda l: l)
                S.quad(w(o), w(uv), c); S.quad(w(q)[::-1], w(uv)[::-1], c); dk = [x * .5 for x in c[:3]] + [1]
                for i0, i1 in (((2, 1),) if LITE else ((3, 2), (1, 0), (2, 1), (0, 3))): S.quad(w([o[i0], o[i1], q[i1], q[i0]])[::1], w([uv[i0], uv[i1], uv[i1], uv[i0]]), dk)
S.out('hull')
# --- ribs, keel, wales, stringers ---
S = Soup()
for z in np.arange(-22, 22.6, 1.35):
    for side in (-1, 1):
        kl, sh = float(keel(z)), float(sheer(z)); ys = np.linspace(kl + .1, sh + R.uniform(-.2, .5), 10); pts = [(side * (float(half(z, y)) - .24), y, z) for y in ys]; c = shade(); c = [q * .8 for q in c[:3]] + [1]
        cut = 10 if R.random() > .12 else R.integers(6, 9)
        for a, b in list(zip(pts[:-1], pts[1:]))[:cut]: beam(S, a, b, .26, .24, c, up=(0, 0, 1))
for a in np.arange(-23, 22, 1.5): beam(S, (0, float(keel(a)) - .15, a), (0, float(keel(a + 1.5)) - .15, a + 1.5), .5, .6, [.6, .6, .6, 1])
for a in np.arange(17, 24, .8): pass
prev = None
for i in range(9):  # stem post
    t = i / 8; p = (0, 4.4 + t * 9, 23 + 2.4 * np.sin(t * 1.4)); 
    if prev: beam(S, prev, p, .5, .6, [.6, .6, .6, 1], up=(1, 0, 0))
    prev = p
for f in (.60, .74, .90):
    for side in (-1, 1):
        for a in np.arange(-23, 22.6, 1.0):
            g = lambda z: (side * (float(half(z, keel(z) + (sheer(z) - keel(z)) * f)) + .10), float(keel(z) + (sheer(z) - keel(z)) * f), z); m = g(a + .5)
            if holes(m[2], m[1], side) > .15: continue
            beam(S, g(a), g(min(a + 1.02, 23)), .20, .30, [.55, .5, .46, 1])
S.out('frame')
# --- decks: lower hold floor, gun deck, main deck, quarterdeck, forecastle ---
def deck(name, y, z0, z1, gaps, camber=.12, drop=None, inset=.36):
    S = Soup(); w = .29
    for i in range(-22, 23):
        x = i * w + .0; z = z0 + R.uniform(-2, 0)
        while z < z1:
            L = R.uniform(2.4, 4.8); a, b = max(z, z0), min(z + L, z1); z += L
            n = max(1, int((b - a) / (1.0 if LITE else .6))); c = shade(); ua = R.uniform(0, 1, 2); dy = R.uniform(-.012, .018)
            if R.random() < .025: continue
            for j in range(n):
                p, q = a + (b - a) * j / n, a + (b - a) * (j + 1) / n; m = (p + q) / 2; yy = y(m)
                if abs(x) + w / 2 > float(half(m, yy)) - inset + .15 or gaps(x, m, .25 * np.sin(i * 7.1) + R.uniform(-.08, .08)): continue
                cy = lambda zz: y(zz) - camber * (x / 5.5) ** 2 + dy
                mt, L2 = frame((x, cy(p), p + .004), (x, cy(q), q - .004)); S.box(mt, w - .012, .085, L2 + .004, c, (ua[0] + m / 2, ua[1]))
    for m in np.arange(z0 + .5, z1, 1.35):
        h = float(half(m, y(m))) - .25; 
        xs = np.linspace(-h, h, max(2, int(2 * h / .5)) + 1); run = None
        for a, b in list(zip(xs[:-1], xs[1:])) + [(None, None)]:   # deck beams stop short of hatches and holes
            ok = a is not None and not any(gaps((a + b) / 2 + e, m, -.25) for e in (-.3, 0, .3))
            if ok: run = (run[0], b) if run else (a, b)
            elif run:
                if run[1] - run[0] > .6: beam(S, (run[0], y(m) - .2, m), (run[1], y(m) - .2, m), .22, .24, [.6, .56, .52, 1], up=(0, 1, 0))
                run = None
    return S.out(name)
el = lambda x, z, cx, cz, rx, rz, j: 1 - ((x - cx) / rx) ** 2 - ((z - cz) / rz) ** 2 > j
hatch = lambda x, z, cx, cz, hx, hz: abs(x - cx) < hx and abs(z - cz) < hz
Y1, Y2 = 1.55, 5.0; YM = lambda z: 8.35 + .0 * z
deck('deck_hold', lambda z: Y1, -17, 15, lambda x, z, j: False, 0)
deck('deck_gun', lambda z: Y2, -21.5, 19, lambda x, z, j: el(x, z, 4.2, 2, 3.4, 3.8, j) or hatch(x, z, -1.2, -7, 1.05, 2.9) or el(x, z, -3, 12, 2.0, 2.2, j), .05)
deck('deck_main', YM, -22.5, 14.4, lambda x, z, j: hatch(x, z, 1.4, 7.6, 1.05, 2.9) or el(x, z, -2.6, -1, 2.4, 3.6, j) or hatch(x, z, 0, 4.0, .45, .45))
deck('deck_quarter', lambda z: 11.45, -22.6, -11.6, lambda x, z, j: el(x, z, -3, -13, 1.6, 1.9, j) or hatch(x, z, 0, -16.5, .3, .3))
deck('deck_fore', lambda z: 10.5, 14.2, 21.8, lambda x, z, j: el(x, z, 2.2, 16, 1.4, 1.6, j))
# --- bulkheads, stairs, rails, cabin ---
S = Soup()
def wall(z, y0, y1, door=None, pane=None):
    x = -5.6
    while x < 5.6:
        w = R.uniform(.24, .34); xm = x + w / 2; h = min(float(half(z, y0 + .3)), float(half(z, y1))) - .2
        if abs(xm) < h:
            spans = [(y0, y1)]
            if door and abs(xm - door[0]) < door[1]: spans = [(door[2], y1)]
            if pane and any(abs(xm - p) < .55 for p in pane[0]): spans = [(y0, pane[1]), (pane[2], y1)]
            for a, b in spans:
                if b - a > .05 and R.random() > .03: beam(S, (xm, a, z), (xm, b, z), w - .012, .09, up=(0, 0, 1))
        x += w
    if door:
        for s0 in (-1, 1): beam(S, (door[0] + s0 * (door[1] + .08), y0, z), (door[0] + s0 * (door[1] + .08), door[2] + .1, z), .2, .2, [.5, .45, .4, 1], up=(0, 0, 1))
        beam(S, (door[0] - door[1] - .2, door[2] + .08, z), (door[0] + door[1] + .2, door[2] + .08, z), .2, .22, [.5, .45, .4, 1])
wall(-12.0, 8.35, 11.4, (0, .62, 10.5)); wall(14.3, 8.35, 10.45, (1.2, .6, 10.2)); wall(-14.5, 5.0, 8.2, (1.5, .65, 7.2)); wall(9.5, 1.55, 4.8, (-1.5, .7, 3.8))
# stern gallery with window openings
for y0, y1, pn in ((3.6, 5.3, None), (5.3, 8.3, ([-3.0, -1.0, 1.0, 3.0], 6.2, 7.5)), (8.3, 11.4, ([-3.0, -1.0, 1.0, 3.0], 9.2, 10.7)), (11.4, 14.0, None)): wall(-22.95, y0, y1, None, pn)
for yy in (8.35, 11.45, 13.9):
    h = float(half(-22.9, yy)); beam(S, (-h - .2, yy, -23.15), (h + .2, yy, -23.15), .34, .3, [.72, .55, .32, 1])
for xx in (-4, -2, 0, 2, 4): beam(S, (xx, 5.4, -23.12), (xx, 13.9, -23.12), .24, .22, [.72, .55, .32, 1], up=(0, 0, 1))
def stairs(x, y0, y1, z0, z1, w):
    n = int(round((y1 - y0) / .27))
    for i in range(n): t = (i + .5) / n; S.box(Matrix.Translation((x, y0 + (y1 - y0) * (i + 1) / n - .05, z0 + (z1 - z0) * t)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'), abs(z1 - z0) / n + .06, .07, w)
    for s0 in (-1, 1): beam(S, (x + s0 * w / 2, y0 - .1, z0), (x + s0 * w / 2, y1 - .1, z1), .09, .3, [.6, .56, .5, 1])
stairs(-1.2, Y1, Y2, -9.8, -4.6, 1.5); stairs(1.4, Y2, 8.35, 10.4, 5.2, 1.5); stairs(3.7, 8.35, 11.45, -7.6, -12.0, 1.3); stairs(-3.1, 8.35, 10.5, 11.2, 14.3, 1.2)
def rail(pts, h=.95):
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = Vector(a), Vector(b)
        if R.random() < .82: beam(S, a + Vector((0, h, 0)), b + Vector((0, h + R.uniform(-.05, .02), 0)), .16, .1, [.6, .55, .5, 1])
        for t in np.linspace(0, 1, max(2, int((b - a).length / .45)), endpoint=False):
            if R.random() < .8: p = a.lerp(b, t); beam(S, p, p + Vector((R.uniform(-.03, .03), h, 0)), .07, .07, [.7, .65, .58, 1], up=(0, 0, 1))
rail([(x, 11.5, -11.7) for x in np.linspace(-4.7, 2.7, 5)]); rail([(x, 10.55, 14.4) for x in np.linspace(-2.2, 4.2, 4)])
for side in (-1, 1): rail([(side * (float(half(z, 13)) - .15), float(sheer(z)) - .55, z) for z in np.linspace(-22.5, -12.5, 6)], .9)
S.out('joinery')
# --- masts, yards, bowsprit ---
def tube(name, pts, rad, mat, seg=12, v=2.0):
    V, F, U = [], [], []; pts = [Vector(p) for p in pts]; L = 0; rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); x = d.cross(Vector((.123, .21, .97))).normalized(); y = d.cross(x); L += (p - pts[i - 1]).length if i else 0
        rings.append(L); r = rad[i] if hasattr(rad, '__len__') else rad
        for j in range(seg): a = 2 * math.pi * j / seg; V.append((p + (x * math.cos(a) + y * math.sin(a)) * r)[:])
    for i in range(len(pts) - 1):
        for j in range(seg):
            k = (j + 1) % seg; F.append([i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j]); r = rad[0] if hasattr(rad, '__len__') else rad; c = 2 * math.pi * r / v
            U += [(rings[i] / v, j / seg * c), (rings[i] / v, (j + 1) / seg * c), (rings[i + 1] / v, (j + 1) / seg * c), (rings[i + 1] / v, j / seg * c)]
    F.append(list(range(seg))[::-1]); U += [(0, 0)] * seg; F.append([(len(pts) - 1) * seg + j for j in range(seg)]); U += [(0, 0)] * seg
    o = bl.mesh(name, V, F, mat, U, [[.75, .72, .68, 1]] * len(V)); parts.append(o); return o
line = lambda a, b, n: [Vector(a).lerp(Vector(b), i / n) for i in range(n + 1)]
tube('mast_main', line((0, 1.6, 4), (.2, 30.5, 3.0), 8), np.linspace(.46, .24, 9), 'spar'); tube('mast_mizzen', line((0, 5, -16.5), (0, 23.5, -17.3), 6), np.linspace(.33, .17, 7), 'spar')
tube('mast_fore_stump', line((0, 5, 12.4), (.1, 13.2, 12.3), 4), np.linspace(.42, .38, 5), 'spar'); tube('mast_fore_fallen', line((.6, 12.6, 12.0), (17.5, 1.0, 3), 6), np.linspace(.38, .2, 7), 'spar')
tube('bowsprit', line((0, 10.6, 19.5), (0, 17, 34), 5), np.linspace(.34, .15, 6), 'spar')
tube('yard1', line((-9, 19.4, 3.1), (9.5, 21.8, 4.4), 6), [.11, .17, .2, .22, .2, .17, .1], 'spar', 10); tube('yard2', line((-6.2, 27.2, 3), (6, 25.6, 4), 4), [.08, .13, .15, .13, .08], 'spar', 10); tube('yard3', line((-5.5, 18.6, -17.6), (5.4, 19.6, -16), 4), [.08, .13, .15, .13, .08], 'spar', 10)
# crow's nest
S = Soup()
for a in np.linspace(0, 2 * np.pi, 14, endpoint=False):
    c, s_ = math.cos(a), math.sin(a); beam(S, (.1 + c * 1.0, 22.6, 3.4 + s_ * 1.0), (.1 + c * 1.25, 23.6, 3.4 + s_ * 1.25), .42, .06, up=(c, 0, s_)); beam(S, (.1, 22.6, 3.4), (.1 + c * 1.1, 22.6, 3.4 + s_ * 1.1), .3, .07)
S.out('crowsnest')
# --- rigging: sagging ropes and shrouds ---
def rope(a, b, sag, r=.03, n=9):
    a, b = Vector(a), Vector(b); return tube('rope', [a.lerp(b, i / n) - Vector((0, sag * math.sin(math.pi * i / n), 0)) for i in range(n + 1)], r, 'rope', 5, .4)
for side in (-1, 1):
    for i in range(6):
        z = 1.2 + i * 1.05; tb = (side * (float(half(z, 9)) + .12), 9.6, z); tt = (.12 + side * .28, 22.6, 3.4 + (i - 2.5) * .08)
        if (side, i) in ((1, 4), (-1, 1)): continue
        rope(tb, tt, .12, .03, 6)
    for k in range(17):
        t = (k + 1) / 20; w = lambda z: Vector((side * (float(half(z, 9)) + .12), 9.6, z)).lerp(Vector((.12 + side * .28, 22.6, 3.4 + ((z - 1.2) / 1.05 - 2.5) * .08)), t)
        if R.random() < .8: rope(w(1.2), w(6.45), .07, .017, 5)
    for i in range(4): z = -18.6 + i * .95; rope((side * float(half(z, 12)), 12.6, z), (0, 20.2, -17.2), .1, .026, 6)
rope((0, 30, 3), (0, 16.8, 33.6), 1.6, .035, 14); rope((0, 29.6, 3), (0, 22.8, -17.2), 1.3, .035, 12); rope((0, 22.5, 3.4), (0, 13.4, 26.5), 1.0, .035, 12); rope((0, 23, -17.2), (0, 14, -23), .4, .03, 8)
for i in range(7): x = R.uniform(-8, 9); h = 19.4 + (x + 9) / 18.5 * 2.4; tube('rope', [(x + .15 * math.sin(k), h - k * .75, 3.6 + .1 * math.cos(k * 1.7)) for k in range(int(R.integers(4, 9)))], .022, 'rope', 5, .4)
# --- torn sails: grids with ragged holes ---
def sail(name, a, b, drop, seed, belly):
    r = np.random.default_rng(seed); a, b = Vector(a), Vector(b); nx, ny = 44, 40; V, U, F, UV = [], [], [], []; ph = r.uniform(0, 6, 6)
    lim = [.35 + .65 * abs(math.sin(i * .19 + ph[0]) * math.sin(i * .43 + ph[1])) + r.uniform(-.05, .05) for i in range(nx + 1)]
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny; p = a.lerp(b, u) - Vector((0, drop * v, 0)); f = belly * math.sin(math.pi * v * .8) * (.6 + .4 * math.sin(u * 6 + ph[2])) + .18 * math.sin(u * 17 + v * 5 + ph[3]) * v; V.append((p + Vector((.25 * math.sin(v * 7 + u * 9) * v, 0, f)))[:]); U.append((u * 3, v * 3))
    hs = [(r.uniform(.1, .9), r.uniform(.15, .7), r.uniform(.03, .10)) for _ in range(9)]
    for j in range(ny):
        for i in range(nx):
            u, v = (i + .5) / nx, (j + .5) / ny
            if v > lim[i] or any(((u - h[0]) / h[2]) ** 2 + ((v - h[1]) / h[2] / 1.9) ** 2 < 1 + .3 * math.sin(i * 3 + j * 5) for h in hs): continue
            q = [j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i]; F.append(q); UV += [U[k] for k in q]
    parts.append(bl.mesh(name, V, F, 'sail', UV, [[1, 1, 1, 1]] * len(V)))
sail('sail1', (-8.4, 19.3, 3.15), (9, 21.6, 4.35), 9.5, 4, 1.5); sail('sail2', (-5.6, 27.0, 3.05), (5.4, 25.6, 3.95), 5.5, 5, .9); sail('sail3', (-5, 18.5, -17.5), (5, 19.5, -16.1), 6.5, 6, .9)
# --- cannons on carriages, some rolled loose ---
def cannon(m, i):
    pr = [(-1.32, .04), (-1.3, .09), (-1.22, .10), (-1.18, .05), (-1.1, .22), (-1.0, .26), (-.9, .25), (-.85, .235), (0, .20), (.05, .225), (.12, .20), (1.05, .15), (1.12, .19), (1.25, .20), (1.3, .17), (1.3, .09), (.8, .085)]
    V, F, U = [], [], []; n = 18
    for a, (z, r) in enumerate(pr):
        for j in range(n): t = 2 * math.pi * j / n; V.append((m @ Vector((math.cos(t) * r, .72 + math.sin(t) * r, z)))[:])
    for a in range(len(pr) - 1):
        for j in range(n): k = (j + 1) % n; F.append([a * n + j, a * n + k, (a + 1) * n + k, (a + 1) * n + j]); U += [(j / n, pr[a][0]), (j / n + 1 / n, pr[a][0]), (j / n + 1 / n, pr[a + 1][0]), (j / n, pr[a + 1][0])]
    parts.append(bl.mesh(f'cannon{i}', V, F, 'iron', U, [[1, 1, 1, 1]] * len(V))); S = Soup(); T = lambda x, y, z: m @ Matrix.Translation((x, y, z))
    for s0 in (-1, 1):
        S.box(T(s0 * .27, .42, -.35), .1, .42, 1.3)
        for z in (-.8, .15): S.box(T(s0 * .40, .19, z), .1, .34, .34, [.5, .45, .4, 1]); S.box(T(s0 * .40, .19, z) @ Matrix.Rotation(.785, 4, 'X'), .1, .34, .34, [.5, .45, .4, 1])
    S.box(T(0, .3, -.35), .5, .1, 1.2); S.out(f'carriage{i}')
i = 0
for z in (-8.5, -3.2, 7.0, 12.6):
    for side in (-1, 1):
        if side == 1 and z in (-3.2, 7.0): continue
        x = side * (float(half(z, 6)) - 1.75); cannon(Matrix.Translation((x, Y2 + .05, z)) @ Matrix.Rotation(side * math.pi / 2 + R.uniform(-.2, .2), 4, 'Y'), i); i += 1
cannon(Matrix.Translation((3.6, Y1 + .05, 6.6)) @ Matrix.Rotation(2.2, 4, 'Y') @ Matrix.Rotation(1.3, 4, 'Z') @ Matrix.Translation((0, -.3, 0)), 20)
# broken beams spilling out of the breach, forming a ramp in
S = Soup()
for k in range(13): z = 2 + (k - 6) * .30; beam(S, (5.0, 1.52, z), (9.6 + R.uniform(-.5, .6), -.75, z + R.uniform(-.12, .12)), .28, .1)
for k in range(26): p = Vector((R.uniform(6.5, 15), R.uniform(-.9, -.1), R.uniform(-9, 12))); d = Vector((R.uniform(-1, 1), R.uniform(-.1, .35), R.uniform(-1, 1))).normalized() * R.uniform(.7, 2.2); beam(S, p - d, p + d, R.uniform(.15, .3), R.uniform(.08, .2), roll=R.uniform(0, 3))
for k in range(9): z = R.uniform(-3, 6); beam(S, (R.uniform(3.8, 5.6), Y2 - .1, z), (R.uniform(4, 6), R.uniform(3.9, 4.5), z + R.uniform(-.8, .8)), .24, .09, up=(1, 0, 0))
S.out('debris')
groups = {}
for o in parts: groups.setdefault(o.data.materials[0].name, []).append(o)
solid = {}
out = [bl.join('ship_' + k, v) for k, v in groups.items()]
bl.export(f'{O}/ship.glb', out); bl.save(f'{BL}/ship.blend')
