"""Things for 1.0: more blades, the devil's horns and wings, traps, graves, ice, the houses you can buy, a lighthouse with a door, and clutter for the home beach.
usage: gen_wild.py <blend dir>   then  web_pack.py wild.json wild.blend"""
import sys, math, numpy as np, bl, bpy, os, shiplib as sl
from mathutils import Matrix, Vector
from shiplib import Soup, beam, tube, rope, line, lathe, shade, take
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_sea.py')).read(); head = src[:src.index('def fish(')]; exec(head); i = src.index('# ---- weapons, held'); exec(src[i:src.index("b = M(); blade(b, .62", i)])
bl.reset(); sl.seed(1010); O1 = (1, 1, 1, 1); T = Matrix.Translation; Rx = lambda a: Matrix.Rotation(a, 4, 'X'); Ry = lambda a: Matrix.Rotation(a, 4, 'Y'); Rz = lambda a: Matrix.Rotation(a, 4, 'Z'); U = lambda a, b: float(sl.R.uniform(a, b)); lp = lambda a, b, t: a + (b - a) * t
def part(name, build): build(); g = take(); o = bl.join(name, list(g.values())) if len(g) > 1 else list(g.values())[0]; o.name = name; o.data.name = name; print(name, len(o.data.polygons))
# Nothing held an inch from the eye may have an open end: round off both ends of every bar.
def _capped(raw):
    def tube(self, mat, pts, rads, sides, cols):
        P = [np.array(q, float) for q in pts]; r = list(rads) if hasattr(rads, '__len__') else [rads] * len(P); c = list(cols)
        if np.linalg.norm(P[0] - P[-1]) > 1e-4:
            for end in (0, -1):
                q = r[end]; d = P[end] - P[1 if end == 0 else -2]; d = d / max(np.linalg.norm(d), 1e-9)
                if q < .002: continue
                extra = [(P[end] + d * q * .62, q * .78), (P[end] + d * q * .95, q * .06)]
                if end == 0: P = [e[0] for e in extra[::-1]] + P; r = [e[1] for e in extra[::-1]] + r; c = [c[0]] * 2 + c
                else: P += [e[0] for e in extra]; r += [e[1] for e in extra]; c += [c[-1]] * 2
        return raw(self, mat, [tuple(q) for q in P], r, sides, c)
    return tube
M.tube = _capped(M.tube)
# ---- blades. Edge toward -z, point up. shape(t) gives (front width, back width, bend) ----
def steel(b, L, th, shape, c, mat='steel', y0=.10, n=20, gem=False):
    rows, cols, us = [], [], []
    for i in range(n + 1):
        t = i / n; f, k, z = shape(t); y = y0 + L * t; q = th * (1 - .4 * t) * min(1, (f + k) / .02)
        rows.append([(0, y, z - f), (q * .55, y, z - f * .62), (q, y, z - f * .12), (q * .5, y, z + k * .20), (q, y, z + k * .55), (0, y, z + k), (-q, y, z + k * .55), (-q * .5, y, z + k * .20), (-q, y, z - f * .12), (-q * .55, y, z - f * .62)]); w = c(t); cols.append([(*[x * s for x in w], 1) for s in ((1.7, 1.4, .8, .45, .7, 1.1, .7, .45, .8, 1.4) if gem else (1.75, 1.6, 1.15, .80, 1.1, 1.3, 1.1, .80, 1.15, 1.6))]); us.append([(j / 10, y * 3) for j in range(10)])
    b.loft(mat, rows, cols, us)
tipf = lambda t, a: 1 if t < a else math.sqrt(max(0, 1 - ((t - a) / (1 - a)) ** 2)) + .015
b = M(); steel(b, .70, .0050, lambda t: ((.030 + .030 * math.sin(min(1, t * 1.15) * pi) ** 2 * t) * tipf(t, .86), (.016 + .020 * ss(.45, .72, t) * (1 - ss(.74, .98, t))) * tipf(t, .8), .02 - .03 * math.sin(t * 3.0) + .155 * t * t), lambda t: ST); grip(b, -.085, .088, .0145, (.03, .10, .11)); b.tube('gilt', [(0, .098, -.075), (0, .092, -.05), (0, .096, 0), (0, .092, .05), (0, .102, .078)], [.009, .008, .013, .008, .010], 7, [O1] * 5); knob(b, -.100, .022, ONE); b.done('w_scimitar')
b = M(); steel(b, .92, .0045, lambda t: (.0115 * (1 - .55 * t) * tipf(t, .97), .0115 * (1 - .55 * t) * tipf(t, .97), 0), lambda t: (.66, .68, .72), y0=.12, n=14); grip(b, -.085, .085, .0125, (.10, .02, .05))
for r_, y in ((.062, .100), (.050, .125), (.034, .148)): b.tube('gilt', [(math.cos(a) * r_, y + .012 * math.sin(a * 2), math.sin(a) * r_) for a in np.linspace(0, 2 * pi, 19)], .0036, 6, [O1] * 19)
b.tube('gilt', [(0, .112, -.12), (0, .108, 0), (0, .112, .12)], [.008, .007, .008], 6, [O1] * 3); bow(b, .100, -.090, .066, .0050, ONE); [b.tube('gilt', [(s * .05, .10, -.02), (s * .038, .03, -.045), (0, -.04, -.058)], .0036, 5, [O1] * 3) for s in (-1, 1)]; knob(b, -.103, .022, ONE); b.done('w_rapier')
b = M(); steel(b, 1.10, .0072, lambda t: (.043 * (1 - .22 * t) * tipf(t, .90), .043 * (1 - .22 * t) * tipf(t, .90), 0), lambda t: ST, y0=.13, n=16); grip(b, -.235, .11, .0165, (.055, .03, .02)); b.tube('steel', [(0, .150, -.175), (0, .128, -.10), (0, .120, 0), (0, .128, .10), (0, .150, .175)], [.015, .011, .017, .011, .015], 8, [(.5, .5, .53, 1)] * 5); knob(b, -.252, .032, (.55, .55, .58), 'steel'); b.done('w_great')
# the three that are not quite steel: one glows like a forge, one is ice, one drips
b = M(); steel(b, .84, .0070, lambda t: ((.040 + .012 * math.sin(t * 25)) * (1 - .25 * t) * tipf(t, .88), (.030 + .010 * math.sin(t * 25 + 2)) * (1 - .25 * t) * tipf(t, .88), .05 * t * t + .008 * math.sin(t * 25)), lambda t: (1.0, .30 - .16 * t + .06 * math.sin(t * 40), .035), 'tide', n=44, gem=True); grip(b, -.095, .088, .0155, (.04, .02, .015)); b.tube('iron', [(0, .150, -.105), (0, .110, -.07), (0, .096, 0), (0, .110, .07), (0, .150, .105)], [.005, .012, .018, .012, .005], 7, [(.5, .4, .38, 1)] * 5); knob(b, -.108, .024, (1, .35, .05), 'tide'); b.done('w_ember')
b = M(); jag = [.0, .3, .1, .55, .2, .6, .25, .45, .12, .4, .05]; steel(b, .86, .0095, lambda t: ((.036 + .022 * float(np.interp(t, np.linspace(0, 1, 11), jag))) * (1 - .45 * t) * (1 if t < .985 else .05), (.030 + .016 * float(np.interp(t, np.linspace(0, 1, 11), jag[::-1]))) * (1 - .45 * t) * (1 if t < .985 else .05), 0), lambda t: (.36 + .3 * t, .72 + .2 * t, 1.05), 'tide', n=20, gem=True); grip(b, -.095, .088, .0150, (.07, .10, .16))
for s in (-1, 1): b.tube('tide', [(0, .098, 0), (s * .01, .108, s * .055), (0, .145, s * .115)], [.020, .014, .002], 5, [(.5, .85, 1.1, 1)] * 3)
knob(b, -.106, .024, (.5, .85, 1.1), 'tide'); b.done('w_frost')
b = M(); steel(b, .78, .0065, lambda t: ((.034 - .004 * t) * tipf(t, .84), (.020 + .006 * math.sin(t * 9)) * tipf(t, .84), .030 * math.sin(t * 13) * (1 - .4 * t) + .06 * t), lambda t: (.16 + .10 * math.sin(t * 30) ** 2, .80, .10), 'tide', n=36, gem=True); grip(b, -.092, .088, .0148, (.05, .09, .02)); b.tube('bones', [(0, .125, -.085), (0, .100, -.045), (0, .096, 0), (0, .100, .045), (0, .125, .085)], [.004, .010, .014, .010, .004], 6, [(.8, .74, .58, 1)] * 5) if False else b.tube('gilt', [(0, .125, -.085), (0, .100, -.045), (0, .096, 0), (0, .100, .045), (0, .125, .085)], [.004, .010, .014, .010, .004], 6, [(.75, .8, .5, 1)] * 5); knob(b, -.103, .021, (.3, 1, .15), 'tide'); b.done('w_venom')
b = M(); b.tube('iron', [(.004 * math.sin(y * 9), y, .004 * math.cos(y * 7)) for y in np.linspace(-.85, .72, 15)], [.017 + .003 * (i % 2) for i in range(15)], 8, [(.45, .33, .30, 1)] * 15); knob(b, .72, .040, (.5, .36, .32), 'iron'); knob(b, -.86, .030, (1, .3, .05), 'tide')
for s in (-1, 0, 1): b.tube('iron', [(0, .74, 0), (0, .78, s * .10), (0, .86, s * .135), (0, 1.0, s * .125)], [.020, .019, .016, .012], 7, [(.5, .36, .32, 1)] * 4); b.tube('tide', [(0, .98, s * .127), (0, 1.03, s * .125), (0, 1.07, s * .122), (0, 1.24 + .06 * (s == 0), s * .118)], [.013, .028, .020, .001], 4, [(1, .30, .04, 1)] * 4)
b.done('w_fork')
# ---- horns: worn like a hat, middle of the skull at the origin, face toward +z ----
def horns(name):
    b = M(); path = [(.055, .070, .03), (.105, .125, .045), (.165, .155, .02), (.215, .175, -.05), (.235, .215, -.13), (.225, .285, -.175), (.205, .365, -.165), (.195, .435, -.125)]; n = 34
    for s in (-1, 1):
        P, R_, C = [], [], []
        for i in range(n + 1):
            t = i / n * (len(path) - 1); k = min(int(t), len(path) - 2); f = t - k; p0, p1, p2, p3 = path[max(k - 1, 0)], path[k], path[k + 1], path[min(k + 2, len(path) - 1)]; q = [.5 * (2 * b_ + (c - a) * f + (2 * a - 5 * b_ + 4 * c - d) * f * f + (3 * b_ - a - 3 * c + d) * f ** 3) for a, b_, c, d in zip(p0, p1, p2, p3)]; t = i / n
            P.append((s * q[0], q[1], q[2])); R_.append(.046 * (1 - t) ** .7 * (1 + .09 * (i % 2)) + .002); C.append((*[lp(x, y, t) * (1 if i % 2 else .7) for x, y in zip((.085, .05, .045), (.40, .28, .20))], 1))
        b.tube('bone', P, R_, 10, C)
    b.done(name)
horns('horns')
# ---- a wing: shoulder at the origin, spreads toward +x, membrane behind the fingers ----
def wing():
    b = M(); E = (.42, .30, -.06); W_ = (.78, .72, -.10); tips = [(1.95, .62, -.20), (1.72, .02, -.24), (1.28, -.42, -.24), (.76, -.62, -.20), (.16, -.50, -.10)]; c = (.16, .030, .022, 1); col = (.115, .014, .012); bone = lambda P, r: b.tube('rag', P, r, 7, [c] * len(P)); bone([(0, 0, 0), E], [.055, .042]); bone([E, W_], [.042, .034]); bone([W_, (W_[0] + .03, W_[1] + .10, -.05), (W_[0] + .09, W_[1] + .15, 0)], [.020, .014, .002])
    for tp in tips[:4]: m = tuple((W_[k] + tp[k]) / 2 + (0, .06, 0)[k] for k in range(3)); bone([W_, m, tp], [.024, .016, .004])
    ribs = [[W_, tuple((W_[k] + tp[k]) / 2 + (0, .06, 0)[k] for k in range(3)), tp] for tp in tips[:4]] + [[E, (.26, -.10, -.08), tips[4]], [(0, 0, 0), (.03, -.22, -.05), (.05, -.42, -.05)]]
    cur = lambda r, t: tuple(r[0][k] * (1 - t) ** 2 + 2 * t * (1 - t) * (2 * r[1][k] - .5 * r[0][k] - .5 * r[2][k]) + r[2][k] * t * t for k in range(3))
    for a, d in zip(ribs, ribs[1:]):
        G, C = [], []
        for i in range(9):
            t = i / 8; row, cr = [], []
            for j in range(7): q = j / 6; e = t * (1 - .20 * math.sin(pi * q) * t); p, w = cur(a, e), cur(d, e); s = math.sin(pi * q); row.append(tuple(lp(p[k], w[k], q) + (0, 0, -.07 * s * t)[k] for k in range(3))); v = .55 + .75 * (1 - s) + .35 * math.sin(q * 19 + t * 7) * s * .5; cr.append((*[x * v for x in col], 1))
            G.append(row); C.append(cr)
        b.loft('rag', G, C, None, False)
    b.done('wing')
wing()
# ---- traps ----
def plate():
    S = Soup()
    for i in range(6): S.box(T((U(-.01, .01), .035, -.70 + i * .28)) @ Ry(pi / 2), .265, .05, 1.7, shade(.40, .62))
    S.out('p')
    for x in (-.86, .86): S = Soup(); beam(S, (x, .05, -.88), (x, .05, .88), .09, .10, [.5, .4, .38, 1]); S.out('i', 'iron')
part('trap', plate)
def spikes():
    for i in range(4):
        for j in range(4): x, z = -.56 + i * .375 + U(-.04, .04), -.56 + j * .375 + U(-.04, .04); h = U(.95, 1.35); tube('s', [(x, -.1, z), (x + U(-.02, .02), h * .6, z), (x + U(-.05, .05), h, z + U(-.05, .05))], [.045, .034, .002], 'iron', 6, 1., (.75, .55, .50, 1))
part('spikes', spikes)
# ---- graves ----
def stone(k):
    def f():
        w, h = ((.62, .95), (.52, 1.15), (.70, .75))[k]; n = 12; P = [(-w / 2, -.4), (w / 2, -.4)] + ([(w / 2 * math.cos(a), h - w / 2 + w / 2 * math.sin(a)) for a in np.linspace(0, pi, n)] if k < 2 else [(w / 2, h * .8), (w * .28, h), (0, h * 1.18), (-w * .28, h), (-w / 2, h * .8)]); V = [(x, y, z) for z in (-.08, .08) for x, y in P]; m = len(P); F = [list(range(m))[::-1], [m + i for i in range(m)]] + [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)]; sl.parts.append(bl.mesh('g', V, F, 'stone', [[0, 0]] * sum(len(q) for q in F), [[.62, .64, .66, 1]] * len(V), smooth=False))
        S = Soup()
        if k == 1: S.box(T((0, h * .62, .09)), .06, .42, .03, [.35, .36, .38, 1]); S.box(T((0, h * .70, .09)), .28, .06, .03, [.35, .36, .38, 1])
        else: [S.box(T((U(-.02, .02), h * .62 - i * .13, .085)), w * U(.45, .66), .035, .02, [.30, .31, .33, 1]) for i in range(3)]
        S.box(T((0, -.02, .55)), w * 1.15, .16, 1.5, [.40, .36, .32, 1]); S.out('b', 'stone')
    return f
for k in range(3): part(f'grave{k}', stone(k))
def cross(): S = Soup(); beam(S, (0, -.4, 0), (.04, 1.25, 0), .11, .07, shade(.4, .6), up=(0, 0, 1)); beam(S, (-.38, .84, .05), (.40, .92, .05), .06, .10, shade(.4, .6)); S.out('w'); rope((-.05, .80, .08), (.07, .98, .08), 0, .02)
part('cross', cross)
def coffin():
    P = [(-.22, -.95), (.22, -.95), (.36, -.35), (.24, .95), (-.24, .95), (-.36, -.35)]; S = Soup(); m = len(P)
    for i in range(m): a, q = P[i], P[(i + 1) % m]; beam(S, (a[0], .22, a[1]), (q[0], .22, q[1]), .05, .44, shade(.35, .55))
    for z in np.linspace(-.8, .8, 6): S.box(T((0, .02, z)), .46, .04, .30, shade(.3, .5))
    S.out('c'); S = Soup(); [S.box(T((.55, .10 + abs(z) * .02, z * .9)) @ Rz(.5), .55 - abs(z) * .1, .045, .32, shade(.35, .55)) for z in np.linspace(-1, 1, 6)]; S.out('l')
part('coffin', coffin)
# ---- ice: a clump of blades of it ----
def spire(seed, n):
    def f():
        sl.seed(seed)
        for k in range(n):
            a, r = U(0, 6.28), (0 if k == 0 else U(.5, 1.25)); h = (3.4 if k == 0 else U(.9, 2.3)); w = h * U(.13, .19) + .1; lean = Vector((math.cos(a) * r * .28, 1, math.sin(a) * r * .28)) * h; o = Vector((math.cos(a) * r, -.5, math.sin(a) * r)); V, F = [], []; m = 6; tw = U(0, 1)
            for j, (t, q) in enumerate(((0, 1), (.45, .92), (.80, .60), (1, .02))):
                for i in range(m): g = tw + i / m * 6.2832; V.append(tuple(o + lean * t + Vector((math.cos(g) * w * q * U(.85, 1.15), U(-.08, .08) * h * (j in (1, 2)), math.sin(g) * w * q * U(.85, 1.15)))))
            for j in range(3):
                for i in range(m): F.append([j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i])
            c = U(.75, 1.05); sl.parts.append(bl.mesh('i', V, F, 'ice', [[0, 0]] * (4 * len(F)), [[c * (.7 + .1 * (i // m)), c * (.9 + .03 * (i // m)), c, 1] for i in range(len(V))], smooth=False))
    return f
part('spire0', spire(5, 5)); part('spire1', spire(9, 7)); sl.seed(77)
# ---- houses. Front toward +z, ground floor at y 0 ----
PL = [.36, .335, .29, 1]; TM = lambda: [q * .62 for q in shade(.50, .72)[:3]] + [1]
def wall(a, q, y0, h, holes=(), mat='plaster', th=.20, c=PL, wood=True, out=1):
    """From a to q (x, z). holes: (from, to, low, high, 'door' | 'win'), metres along the wall and up it."""
    a, q = Vector((a[0], 0, a[1])), Vector((q[0], 0, q[1])); L = (q - a).length; d = (q - a) / L; n = Vector((d.z, 0, -d.x)) * out; S, W = Soup(), Soup(); P = lambda u, y, o=0: a + d * u + Vector((0, y0 + y, 0)) + n * o
    def slab(u0, u1, v0, v1):
        if u1 - u0 < .02 or v1 - v0 < .02: return
        if mat == 'plank':
            k = max(1, round((v1 - v0) / .22)); s = (v1 - v0) / k
            for i in range(k): beam(S, P(u0, v0 + (i + .5) * s), P(u1, v0 + (i + .5) * s), th, s * .97, shade(.62, .92))
        else: beam(S, P(u0, (v0 + v1) / 2), P(u1, (v0 + v1) / 2), th, v1 - v0, c)
    u = 0
    for u0, u1, v0, v1, k in sorted(holes):
        slab(u, u0, 0, h); slab(u0, u1, 0, v0); slab(u0, u1, v1, h); u = u1
        for x in (u0, u1): beam(W, P(x, v0, .02), P(x, v1 + .06, .02), .13, th + .12, TM(), up=n)
        beam(W, P(u0 - .10, v1 + .05, .02), P(u1 + .10, v1 + .05, .02), th + .14, .15, TM())
        if k == 'win':
            beam(W, P(u0 - .10, v0 - .03, .06), P(u1 + .10, v0 - .03, .06), th + .24, .08, TM()); beam(W, P((u0 + u1) / 2, v0), P((u0 + u1) / 2, v1), .05, .05, TM(), up=n); beam(W, P(u0, (v0 + v1) / 2), P(u1, (v0 + v1) / 2), .05, .05, TM()); G = Soup(); G.quad([P(u0, v0)[:], P(u1, v0)[:], P(u1, v1)[:], P(u0, v1)[:]], [(0, 0)] * 4, [.55, .5, .42, 1]); G.out('g', 'pane')
            for x, s in ((u0, -1), (u1, 1)):   # shutters, folded back
                w = (u1 - u0) * .46; [beam(W, P(x + s * (.10 + w * (i + .5) / 3), v0, th / 2 + .05), P(x + s * (.10 + w * (i + .5) / 3), v1, th / 2 + .05), w / 3.1, .035, [.10 * U(.8, 1.2) * 2, .26 * U(.8, 1.2) * 2, .25 * U(.8, 1.2) * 2, 1], up=n) for i in range(3)]
    slab(u, L, 0, h); S.out('w', mat)
    if wood and mat != 'plank' and mat != 'stone':   # a frame of old oak shows through the plaster
        for y in (.09, h - .09): beam(W, P(-.06, y, .03), P(L + .06, y, .03), th + .06, .20, TM()) if y > .1 or not any(k == 'door' for *_, k in holes) else [beam(W, P(x0, y, .03), P(x1, y, .03), th + .06, .20, TM()) for x0, x1 in ((-.06, min(o[0] for o in holes if o[4] == 'door')), (max(o[1] for o in holes if o[4] == 'door'), L + .06))]
        m = max(2, round(L / 1.6))
        for i in range(m + 1):
            x = L * i / m
            if any(o[0] - .15 < x < o[1] + .15 for o in holes): continue
            beam(W, P(x, 0, .03), P(x, h, .03), .19, th + .06, TM(), up=n)
        for x0, x1, s in ((.12, L / m - .12, 1), (L - L / m + .12, L - .12, -1)):
            if not any(o[0] < x1 + .2 and o[1] > x0 - .2 for o in holes): beam(W, P(x0 if s > 0 else x1, .2, .02), P(x1 if s > 0 else x0, h - .2, .02), .15, th + .03, TM(), up=n)
    if W.v: W.out('t')
def boards(x0, x1, z0, z1, y, hole=None, c=(.55, .85), th=.07):
    S = Soup(); n = round((x1 - x0) / .27); w = (x1 - x0) / n
    for i in range(n):
        x = x0 + (i + .5) * w; spans = [(z0, z1)]
        if hole and hole[0] < x < hole[1]: spans = [(z0, hole[2]), (hole[3], z1)]
        for a, q in spans:
            if q - a > .05: S.box(T((x, y - th / 2, (a + q) / 2)), w * .98, th, q - a, shade(*c))
    S.out('f', 'deck' if False else 'plank')
def gable(x0, x1, z0, z1, y, rise, c=(.34, .12, .085), over=.45, wallc=PL, mat='plaster'):
    """Ridge along x, courses of tiles or shingles on both sides."""
    zc = (z0 + z1) / 2; hw = (z1 - z0) / 2; L = math.hypot(hw + over, rise * (hw + over) / hw); k = rise / hw
    for s in (-1, 1):
        S = Soup(); beam_ = Vector((0, y + rise, zc)); e = Vector((0, y - over * k, zc + s * (hw + over))); d = (e - beam_).normalized(); nrm = Vector((0, 1, 0)) - d * d.y; nrm.normalize(); rows = round(L / .34)
        S.box(sl.frame(Vector((0, 0, 0)) + beam_ - nrm * .06, Vector((0, 0, 0)) + e - nrm * .06, nrm)[0], x1 - x0 + over * 2 - .1, .06, L, [.30, .27, .22, 1]); S.out('b'); S = Soup()
        for r in range(rows):
            m = round((x1 - x0 + over * 2) / .42)
            for i in range(m): x = x0 - over + (i + .5 + .5 * (r % 2) - .25) * (x1 - x0 + over * 2) / m; p = beam_ + d * (r * L / rows - .03) + nrm * .02; q = beam_ + d * ((r + 1.25) * L / rows) + nrm * .075; g = U(.72, 1.25); beam(S, (x, p.y, p.z), (x + U(-.01, .01), q.y, q.z), .40, .035, [c[0] * g * 1.6, c[1] * g * 1.6, c[2] * g * 1.6, 1], up=nrm)
        S.out('r', 'plank')
    for x in (x0 + .02, x1 - .02): V = [(x, y, z0), (x, y, z1), (x, y + rise, zc)]; o = .1; V = [(p[0] + s * o, p[1], p[2]) for s in (-1, 1) for p in V]; F = [[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]]; sl.parts.append(bl.mesh('gb', V, F, mat, [[0, 0]] * 18, [wallc] * 6, smooth=False))
    S = Soup(); beam(S, (x0 - over, y + rise + .06, zc), (x1 + over, y + rise + .06, zc), .24, .12, TM())
    for x in (x0 - over, x1 + over):
        for s in (-1, 1): beam(S, (x, y + rise + .02, zc), (x, y - over * k + .02, zc + s * (hw + over)), .08, .22, TM())
    S.out('e')
def plinth(x0, x1, z0, z1, h=1.5): S = Soup(); S.box(T(((x0 + x1) / 2, -h / 2 - .07, (z0 + z1) / 2)), x1 - x0 + .35, h, z1 - z0 + .35, [.62, .60, .56, 1]); S.out('pl', 'stone')
def steps(x, z, w=1.8, n=4): S = Soup(); [S.box(T((x, -.07 - .20 * (i + 1) + .10 - .5, z + .16 + i * .32)), w, 1.0, .34, [.66, .64, .60, 1]) for i in range(n)]; S.out('st', 'stone')
def leaf(x, z, y=0, w=1.05, h=2.05, a=1.9, s=1):
    S = Soup(); M_ = T((x, y, z)) @ Ry(a); [S.box(M_ @ T((s * (w * (i + .5) / 5), h / 2 + .02, 0)) @ Rx(pi / 2), w / 5.1, .055, h, [.34 * g, .085 * g, .06 * g, 1]) for i, g in enumerate((1.7, 1.5, 1.8, 1.6, 1.75))]; S.out('d'); S = Soup(); [S.box(M_ @ T((s * w * .45, yy, .035)) @ Ry(pi / 2), .015, .07, w * .8, O1) for yy in (.4, 1.7)]; S.out('h', 'iron')
def stair(x, z0, y0, h, w=1.0, dirz=-1):
    n = round(h / .245); r = h / n; S = Soup(); run = .29
    for i in range(n): S.box(T((x, y0 + r * (i + 1) - .035, z0 + dirz * (i + .5) * run)) @ Ry(pi / 2), run + .04, .07, w, shade(.55, .8))
    for s in (-1, 1): beam(S, (x + s * w / 2, y0 - .05, z0 - dirz * .1), (x + s * w / 2, y0 + h - .1, z0 + dirz * n * run), .07, .24, TM())
    S.out('sr'); return n * run
def rail(P, h=.95):
    S = Soup()
    for a, q in zip(P, P[1:]):
        a, q = Vector(a), Vector(q); L = (q - a).length; up = Vector((0, h, 0)); beam(S, a + up, q + up, .10, .08, TM()); beam(S, a + up * .15, q + up * .15, .06, .06, TM()); m = max(1, round(L / .28)); [beam(S, a.lerp(q, i / m), a.lerp(q, i / m) + up, .05 if i % 5 else .10, .05 if i % 5 else .10, TM(), up=(0, 0, 1)) for i in range(m + 1)]
    S.out('rl')
def bed(x, z, y=0, a=0, c=(.42, .05, .04), s=1.):
    M_ = T((x, y, z)) @ Ry(a); S = Soup()
    for sx in (-1, 1):
        for sz, h in ((-1, 1.25), (1, .75)): S.box(M_ @ T((sx * .62 * s, h / 2, sz * 1.05)) @ Rx(pi / 2), .10, .10, h, TM())
        S.box(M_ @ T((sx * .62 * s, .34, 0)), .06, .24, 2.1, TM())
    S.box(M_ @ T((0, .85, -1.05)) @ Ry(pi / 2), .06, .62, 1.24 * s, TM()); S.box(M_ @ T((0, .45, 1.05)) @ Ry(pi / 2), .06, .40, 1.24 * s, TM()); S.out('bd')
    S = Soup(); S.box(M_ @ T((0, .44, 0)), 1.18 * s, .24, 2.0, [.80, .76, .66, 1]); S.box(M_ @ T((0, .60, -.78)), .9 * s, .14, .36, [.92, .90, .82, 1]); S.out('mt', 'linen'); S = Soup(); S.box(M_ @ T((0, .50, .30)), 1.26 * s, .20, 1.36, [c[0] * 2, c[1] * 2, c[2] * 2, 1]); S.out('bk', 'coat')
def table(x, z, y=0, w=1.5, d=.85, a=0, stools=2):
    M_ = T((x, y, z)) @ Ry(a); S = Soup(); [S.box(M_ @ T((0, .76, -d / 2 + d * (i + .5) / 4)) @ Ry(pi / 2), d / 4.1, .06, w, shade(.6, .85)) for i in range(4)]; [S.box(M_ @ T((sx * (w / 2 - .1), .37, sz * (d / 2 - .1))) @ Rx(pi / 2), .08, .08, .74, TM()) for sx in (-1, 1) for sz in (-1, 1)]
    for i in range(stools): m = M_ @ T((((i % 2) * 2 - 1) * w * .22 * (stools > 2) + (i % 2 - .5) * .3, 0, (-1 if i < stools / 2 else 1) * (d / 2 + .32))); S.box(m @ T((0, .44, 0)), .38, .05, .38, shade(.6, .85)); [S.box(m @ T((sx * .14, .21, sz * .14)) @ Rx(pi / 2), .05, .05, .42, TM()) for sx in (-1, 1) for sz in (-1, 1)]
    S.out('tb'); m = M_ @ T((.2, .79, 0)); lathe('cn', [(0, .05), (.01, .05), (.015, .02), (.16, .018), (.16, 0)], 'linen', m @ Rx(-pi / 2), 8); lathe('mg', [(0, .04), (.10, .045), (.10, .035), (.02, .03)], 'gilt', M_ @ T((-.25, .79, .1)) @ Rx(-pi / 2), 8)
def shelf(x, z, y=0, a=0, w=1.2, gold=False):
    M_ = T((x, y, z)) @ Ry(a); S = Soup(); [S.box(M_ @ T((sx * w / 2, .95, 0)) @ Rx(pi / 2), .30, .05, 1.9, TM()) for sx in (-1, 1)]; [S.box(M_ @ T((0, h, 0)) @ Ry(pi / 2), .30, .045, w, shade(.55, .8)) for h in (.12, .62, 1.12, 1.62)]; S.out('sh')
    for h in (.64, 1.14, 1.64):
        u = -w / 2 + .1; B = Soup()
        while u < w / 2 - .12: t = U(.035, .075); q = [(.45, .06, .05), (.07, .16, .13), (.12, .10, .30), (.50, .36, .16)][int(U(0, 3.99))]; k = U(.20, .30); (B.box(M_ @ T((u + t / 2, h + k / 2, 0)) @ Rx(pi / 2), t, .20, k, [v * 2 for v in q] + [1]) if U(0, 1) < .8 else None); u += t + .008
        B.out('bk', 'coat')
    if gold: lathe('gb', [(0, .07), (.03, .03), (.10, .02), (.16, .07), (.22, .08), (.22, .06)], 'gilt', M_ @ T((0, 1.91, 0)) @ Rx(-pi / 2), 10)
def hearth(x, z, y=0, a=0, top=6.):
    M_ = T((x, y, z)) @ Ry(a); S = Soup(); g = [.60, .57, .53, 1]; [S.box(M_ @ T((s * .72, .6, .1)), .34, 1.2, .75, g) for s in (-1, 1)]; S.box(M_ @ T((0, 1.38, .1)), 1.78, .38, .78, g); S.box(M_ @ T((0, .04, .35)), 1.9, .10, 1.2, g); S.box(M_ @ T((0, .8, -.22)), 1.2, 1.6, .12, [.2, .18, .17, 1]); S.box(M_ @ T((0, 1.57 + (top - 1.57) / 2, 0)), .95, top - 1.57, .62, g); S.box(M_ @ T((0, top + .1, 0)), 1.12, .22, .80, g); S.out('hr', 'stone'); S = Soup(); S.box(M_ @ T((0, 1.62, .18)) @ Ry(pi / 2), .60, .09, 2.0, TM()); S.out('mn')
def rug(x, z, y, w, d, c): S = Soup(); S.box(T((x, y + .008, z)), w, .016, d, [v * 2 for v in c] + [1]); S.box(T((x, y + .012, z)), w * .82, .018, d * .82, [.95, .70, .34, 1]); S.box(T((x, y + .016, z)), w * .74, .018, d * .74, [v * 1.6 for v in c] + [1]); S.out('rg', 'coat')
def cabin():
    x, z = 3.0, 2.5; W = 'plank'; plinth(-x, x, -z, z); plinth(-x, x, z + .1, z + 1.9); boards(-x, x, -z, z, 0); boards(-x - .1, x + .1, z, z + 2.0, 0); steps(.0, z + 2.05)
    wall((-x, z), (x, z), 0, 2.5, [(.7, 1.6, .95, 1.75, 'win'), (2.45, 3.55, 0, 2.1, 'door'), (4.4, 5.3, .95, 1.75, 'win')], W, out=-1); wall((-x, -z), (x, -z), 0, 2.5, [(3.7, 4.7, .95, 1.75, 'win')], W); wall((-x, -z), (-x, z), 0, 2.5, [(2.6, 3.5, .95, 1.75, 'win')], W, out=-1); wall((x, -z), (x, z), 0, 2.5, [(2.6, 3.5, .95, 1.75, 'win')], W)
    S = Soup(); [beam(S, (a, -.1, b), (a, 2.6, b), .22, .22, TM(), up=(0, 0, 1)) for a in (-x, x) for b in (-z, z)]; [beam(S, (a, -.6, z + 1.8), (a, 2.32, z + 1.8), .15, .15, TM(), up=(0, 0, 1)) for a in (-2.8, -1.1, 1.1, 2.8)]; beam(S, (-x - .2, 2.36, z + 1.8), (x + .2, 2.36, z + 1.8), .15, .15, TM())
    for i in range(17): a = -x - .25 + i * .406; beam(S, (a, 2.92, z - .1), (a, 2.36, z + 2.15), .40, .05, shade(.45, .75))
    S.out('ps'); gable(-x, x, -z, z, 2.5, 1.9, (.20, .17, .13), mat='plaster', wallc=[.24, .20, .15, 1]); rail([(-2.8, 0, z + 1.8), (-1.1, 0, z + 1.8)]); rail([(1.1, 0, z + 1.8), (2.8, 0, z + 1.8)]); leaf(-.52, z, a=-1.9)
    bed(-2.2, -1.25, 0); table(1.7, .9, a=.1); shelf(-.4, -2.25); hearth(2.45, -1.0, 0, -pi / 2, 4.6); rug(.2, .2, 0, 2.0, 1.5, (.07, .16, .15))
part('hs_cabin', cabin)
def house():
    x, z, h = 4.5, 3.5, 2.75; plinth(-x, x, -z, z); boards(-x, x, -z, z, 0); steps(0, z + .15, 2.2)
    wall((-x, z), (x, z), 0, h, [(1.0, 2.1, .95, 1.95, 'win'), (3.9, 5.1, 0, 2.15, 'door'), (6.9, 8.0, .95, 1.95, 'win')], 'stone', .26, [.72, .69, .64, 1], out=-1); wall((-x, -z), (x, -z), 0, h, [(2.4, 3.5, .95, 1.95, 'win'), (6.0, 7.1, .95, 1.95, 'win')], 'stone', .26, [.72, .69, .64, 1]); wall((-x, -z), (-x, z), 0, h, [(3.6, 4.7, .95, 1.95, 'win')], 'stone', .26, [.72, .69, .64, 1], out=-1); wall((x, -z), (x, z), 0, h, [(4.4, 5.5, .95, 1.95, 'win')], 'stone', .26, [.72, .69, .64, 1])
    boards(-x - .25, x + .25, -z - .25, z + .25, h + .07, (-4.4, -3.3, -2.9, .75)); S = Soup(); [beam(S, (a, h - .10, -z - .3), (a, h - .10, z + .45), .16, .20, TM()) for a in (-3.15, -1.6, 0, 1.6, 3.2)]; S.out('jo'); y = h + .07
    X, Z_ = x + .2, z + .2; wall((-X, Z_), (X, Z_), y, 2.5, [(1.1, 2.1, .9, 1.8, 'win'), (4.1, 5.3, 0, 2.1, 'door'), (7.3, 8.3, .9, 1.8, 'win')], out=-1); wall((-X, -Z_), (X, -Z_), y, 2.5, [(2.3, 3.3, .9, 1.8, 'win'), (6.1, 7.1, .9, 1.8, 'win')]); wall((-X, -Z_), (-X, Z_), y, 2.5, [(4.6, 5.6, .9, 1.8, 'win')], out=-1); wall((X, -Z_), (X, Z_), y, 2.5, [(2.6, 3.6, .9, 1.8, 'win')])
    boards(-2.0, 2.0, Z_, Z_ + 1.5, y); S = Soup(); [beam(S, (a, y - .15, Z_), (a, y - .15, Z_ + 1.45), .14, .16, TM()) for a in (-1.9, 0, 1.9)]; [beam(S, (a, -.6, Z_ + 1.35), (a, y - .1, Z_ + 1.35), .17, .17, TM(), up=(0, 0, 1)) for a in (-1.85, 1.85)]; S.out('bl'); rail([(-1.95, y, Z_ + .1), (-1.95, y, Z_ + 1.42), (1.95, y, Z_ + 1.42), (1.95, y, Z_ + .1)])
    gable(-X, X, -Z_, Z_, y + 2.5, 2.5, (.42, .11, .07)); leaf(-.58, z, a=-1.95, w=1.15, h=2.1); leaf(-.58, Z_, y, a=-1.95 + pi * 0, w=1.15); stair(-3.85, .72, 0, y); rail([(-3.28, y, -2.8), (-3.28, y, .72)])
    table(.6, .2, 0, 2.0, 1.0, .0, 4); hearth(4.05, -1.2, 0, -pi / 2, 9.2); shelf(1.2, -3.18, 0, 0, 1.6, True); shelf(-1.2, -3.18, 0, 0, 1.4); rug(.6, .2, 0, 3.2, 2.4, (.36, .04, .03)); bed(3.1, -2.1, y, 0, (.05, .10, .30), 1.35); shelf(-.6, -3.35, y, 0, 1.4); table(3.4, 2.2, y, 1.2, .7, 0, 1); rug(1.0, 0, y, 2.6, 2.0, (.05, .10, .28))
part('hs_house', house)
def ring(cx, cz, r, y0, y1, mat, c, n=20, skip=(), th=.35, taper=0.):
    S = Soup()
    for i in range(n):
        a0, a1 = [(i + k) / n * 2 * pi for k in (0, 1)]
        for lo, hi, ok in ((y0, y1, i not in skip),):
            if not ok: continue
            m = max(1, round((hi - lo) / 2.4))
            for j in range(m):
                ya, yb = lp(lo, hi, j / m), lp(lo, hi, (j + 1) / m); cc = c(j, m) if callable(c) else c
                def P(a, rr, y): q = rr - taper * (y - y0); return (cx + math.sin(a) * q, y, cz + math.cos(a) * q)
                S.quad([P(a0, r, ya), P(a1, r, ya), P(a1, r, yb), P(a0, r, yb)], [(0, 0)] * 4, cc); S.quad([P(a1, r - th, ya), P(a0, r - th, ya), P(a0, r - th, yb), P(a1, r - th, yb)], [(0, 0)] * 4, [q * .8 for q in cc[:3]] + [1])
                for e, aa in ((-1, a0), (1, a1)):
                    k = (i + (1 if e > 0 else -1)) % n
                    if k in skip: q = [P(aa, r - th, ya), P(aa, r, ya), P(aa, r, yb), P(aa, r - th, yb)]; S.quad(q if e < 0 else q[::-1], [(0, 0)] * 4, cc)
    S.out('rg', mat)
def spiral(cx, cz, y0, y1, r0, r1, a0, per=17, c=(.55, .8), mat='plank'):
    n = round((y1 - y0) / .245); S = Soup(); rs = (y1 - y0) / n
    for i in range(n):
        a = a0 + (i + .5) / per * 2 * pi; g = shade(*c); y = y0 + rs * (i + 1); w = pi / per * 1.12; V = [(cx + math.sin(a + s * w) * r, z_, cz + math.cos(a + s * w) * r) for z_ in (y - .09, y) for s, r in ((-1, r0), (1, r0), (1, r1), (-1, r1))]
        for q in ((4, 7, 6, 5), (0, 1, 2, 3), (0, 3, 7, 4), (1, 5, 6, 2), (2, 6, 7, 3)): S.quad([V[k] for k in q], [(0, 0), (.3, 0), (.3, .3), (0, .3)], g)
    S.out('sp', mat); return a0 + n / per * 2 * pi
def disc(cx, cz, r0, r1, y, a0, a1, n=24, th=.12, mat='plank'):
    S = Soup()
    for i in range(n):
        p, q = [lp(a0, a1, (i + k) / n) for k in (0, 1)]; V = lambda a, r, yy: (cx + math.sin(a) * r, yy, cz + math.cos(a) * r); g = shade(.55, .85); S.quad([V(p, r0, y), V(p, r1, y), V(q, r1, y), V(q, r0, y)], [(0, 0), (.6, 0), (.6, .3), (0, .3)], g); S.quad([V(q, r0, y - th), V(q, r1, y - th), V(p, r1, y - th), V(p, r0, y - th)], [(0, 0), (.6, 0), (.6, .3), (0, .3)], g); S.quad([V(p, r1, y - th), V(q, r1, y - th), V(q, r1, y), V(p, r1, y)], [(0, 0)] * 4, g)
    S.out('dc', mat)
def manor():
    x, z, h = 6.0, 4.0, 3.1; G = [.80, .76, .68, 1]; plinth(-x, x, -z, z, 2.2); boards(-x, x, -z, z, 0); steps(0, z + .15, 3.2, 5); W = lambda a, k=1.: (a, a + 1.1 * k, .95, 2.15, 'win')
    wall((-x, z), (x, z), 0, h, [W(1.0), W(2.9), (5.05, 6.95, 0, 2.5, 'door'), W(8.0), W(9.9)], c=[.42, .39, .33, 1], out=-1, wood=False); wall((-x, -z), (x, -z), 0, h, [W(1.6), W(4.2), W(6.8), W(9.4)], wood=False); wall((-x, -z), (-x, z), 0, h, [W(1.5), W(5.2)], out=-1, wood=False); wall((x, -z), (x, z), 0, h, [W(5.4)], wood=False); y = h + .07
    boards(-x - .1, x + .1, -z - .1, z + .1, y, (-5.8, -4.5, -3.4, .75)); wall((-x, z), (x, z), y, 2.8, [W(1.0), W(2.9), (5.4, 6.6, 0, 2.15, 'door'), W(8.0), W(9.9)], out=-1, wood=False); wall((-x, -z), (x, -z), y, 2.8, [W(1.6), W(4.2), W(6.8), W(9.4)], wood=False); wall((-x, -z), (-x, z), y, 2.8, [W(1.5), W(5.2)], out=-1, wood=False); wall((x, -z), (x, z), y, 2.8, [W(5.4)], wood=False)
    S = Soup()   # corner stones, a string course and columns
    for a in (-x, x):
        for b_ in (-z, z): [S.box(T((a, .22 + i * .44, b_)), .52 if i % 2 else .40, .40, .40 if i % 2 else .52, G) for i in range(14)]
    for b_ in (-z, z): S.box(T((0, h, b_)) @ Ry(pi / 2), .42, .22, 2 * x + .4, G); S.box(T((0, y + 2.85, b_)) @ Ry(pi / 2), .5, .2, 2 * x + .5, G)
    for a in (-x, x): S.box(T((a, h, 0)), .42, .22, 2 * z, G); S.box(T((a, y + 2.85, 0)), .5, .2, 2 * z, G)
    S.out('cs', 'stone'); [lathe('col', [(-1.2, .30), (.15, .30), (.2, .22), (h - .35, .18), (h - .3, .26), (h - .05, .28), (h - .05, 0)], 'plaster', T((a, 0, z + 2.0)) @ Rx(-pi / 2), 12, (.42, .40, .36, 1)) for a in (-2.7, -1.35, 1.35, 2.7)]; boards(-3.1, 3.1, z + .1, z + 2.35, y, th=.2); boards(-3.1, 3.1, z + .1, z + 2.35, 0, (-1.7, 1.7, z + .1, z + 2.35)); rail([(-3.0, y, z + .2), (-3.0, y, z + 2.25), (3.0, y, z + 2.25), (3.0, y, z + .2)])
    gable(-x, x, -z, z, y + 2.95, 2.9, (.13, .20, .23), .55); leaf(-.93, z, a=-1.9, w=.93, h=2.45); leaf(.93, z, a=1.9, w=.93, h=2.45, s=-1); leaf(-.58, z, y, a=-1.95, w=1.15); stair(-5.15, .72, 0, y, 1.15); rail([(-4.45, y, -3.3), (-4.45, y, .72)])
    table(1.6, .3, 0, 3.0, 1.2, 0, 6); hearth(5.5, -1.6, 0, -pi / 2, 11.0); [shelf(a, -3.68, 0, 0, 1.0, True) for a in (-2.9, -.3, 2.3)]; rug(1.6, .3, 0, 4.4, 3.0, (.34, .03, .05)); bed(3.2, -2.5, y, 0, (.32, .02, .06), 1.6); rug(2.6, .4, y, 4.0, 3.0, (.06, .12, .10)); table(-1.4, -2.4, y, 1.8, .9, 0, 1); shelf(-3.4, -3.68, y, 0, 1.0); shelf(.9, -3.68, y, 0, .8, True)
part('hs_manor', manor)
def beacon():   # the lighthouse: a door, a stair you can climb, and a lamp room to stand in
    R0, H, tp = 3.6, 14.4, .055; rad = lambda y: R0 - tp * y; red, wh = [.40, .055, .040, 1], [.40, .39, .36, 1]
    n = 24; S = Soup(); S.quad  # walls; the door is the segment at angle 0, two wide, 2.3 m tall
    ring(0, 0, R0, 2.4, H, 'plaster', lambda j, m: red if (j // 1) % 2 == 0 else wh, n, (), .32, tp); ring(0, 0, R0 + .0, -1.6, 2.4, 'plaster', wh, n, (0, n - 1), .32, 0); S = Soup(); [beam(S, (s * .93, -.1, R0 - .1), (s * .93, 2.42, R0 - .1), .18, .55, TM(), up=(0, 0, 1)) for s in (-1, 1)]; beam(S, (-1.1, 2.42, R0 - .1), (1.1, 2.42, R0 - .1), .62, .22, TM()); S.out('df'); leaf(-.84, R0 - .1, a=-1.9, w=1.6, h=2.3); lathe('ft', [(-1.7, R0 + .55), (-.05, R0 + .45), (-.05, 0)], 'stone', Rx(-pi / 2), 24, (.62, .60, .56, 1)); steps(0, R0 + .35, 2.2, 5)
    for k in range(4):   # small windows up the stair
        a = .9 + k * 1.75; y = 3.4 + k * 2.5; r = rad(y); M_ = T((math.sin(a) * (r - .05), y, math.cos(a) * (r - .05))) @ Ry(a); S = Soup(); S.box(M_ @ T((0, .45, .06)), .62, 1.0, .10, [.30, .24, .18, 1]); S.out('wf'); G = Soup(); G.box(M_ @ T((0, .45, .10)), .42, .78, .06, [.6, .5, .4, 1]); G.box(M_ @ T((0, .45, -.30)), .42, .78, .06, [.6, .5, .4, 1]); G.out('wg', 'pane')
    lathe('core', [(0, .34), (H, .34), (H, 0)], 'plaster', Rx(-pi / 2), 12, (.36, .34, .30, 1)); a1 = spiral(0, 0, 0, H, .3, R0 - tp * H - .30 + .1, .55, 17); r1 = rad(H); gap = 2 * pi * 8.5 / 17; disc(0, 0, 0, r1 - .02, H, a1, a1 + 2 * pi - gap, 22); disc(0, 0, r1 - .1, r1 + 1.5, H, 0, 2 * pi, 30, .22, 'plank'); q = 16; rail([(math.sin(i / q * 2 * pi) * (r1 + 1.4), H, math.cos(i / q * 2 * pi) * (r1 + 1.4)) for i in range(q + 1)], 1.0)
    S = Soup(); [beam(S, (math.sin(a) * r1, H, math.cos(a) * r1), (math.sin(a) * r1, H + 2.5, math.cos(a) * r1), .11, .11, [.12, .11, .11, 1], up=(0, 0, 1)) for a in [i / 10 * 2 * pi for i in range(10)]]; S.out('lp', 'iron'); lathe('cap', [(H + 2.45, r1 + .45), (H + 2.6, r1 + .45), (H + 3.2, r1 * .62), (H + 3.9, .25), (H + 4.1, .25), (H + 4.25, .10), (H + 5.0, .03), (H + 5.0, 0)], 'plaster', Rx(-pi / 2), 20, tuple(red)); lathe('cu', [(H + 2.45, 0), (H + 2.45, r1 + .45)], 'plank', Rx(-pi / 2), 20, (.5, .45, .4, 1)); lathe('lmp', [(H + .8, .30), (H + .9, .42), (H + 1.7, .42), (H + 1.8, .28), (H + 1.8, 0)], 'pane', Rx(-pi / 2), 12); lathe('lb', [(H, .45), (H + .8, .36), (H + .8, 0)], 'iron', Rx(-pi / 2), 12)
part('beacon', beacon)
# ---- the home beach ----
def dummy(): S = Soup(); beam(S, (0, -.5, 0), (0, 1.75, 0), .12, .12, TM(), up=(0, 0, 1)); beam(S, (-.62, 1.32, 0), (.62, 1.32, 0), .09, .09, TM()); S.out('p'); lathe('bd', [(.72, .10), (.80, .20), (1.05, .235), (1.35, .22), (1.46, .10)], 'linen', Rx(-pi / 2), 12, (.62, .50, .28, 1)); lathe('hd', [(1.50, .05), (1.56, .13), (1.68, .155), (1.80, .12), (1.86, 0)], 'linen', Rx(-pi / 2), 12, (.66, .55, .32, 1)); [tube('r', [(math.cos(a) * .24, y, math.sin(a) * .24) for a in np.linspace(0, 6.28, 13)], .018, 'rope', 5, .4) for y in (.95, 1.18)]; S = Soup(); S.box(T((0, 1.03, .225)), .24, .24, .02, [.9, .12, .08, 1]); S.out('t', 'coat')
part('dummy', dummy)
def rackf():
    S = Soup(); [beam(S, (s * 1.1, -.4, d), (s * 1.05, 1.75, -d * .3), .08, .08, TM(), up=(0, 0, 1)) for s in (-1, 1) for d in (-.45, .45)]; [beam(S, (-1.25, y, 0), (1.25, y, 0), .06, .06, TM()) for y in (1.0, 1.6)]; S.out('w')
    for y in (1.0, 1.6):
        for i in range(8): x = -.95 + i * .27 + U(-.03, .03); L = U(.30, .42); tube('f', [(x, y - .02, 0), (x + .01, y - .06, 0), (x, y - .06 - L * .4, .01), (x, y - .06 - L * .8, 0), (x, y - .06 - L * .86, 0), (x, y - .06 - L, 0)], [.008, .02, .05, .015, .012, .035], 'fish', 7, 1., (.72, .70, .62, 1))
part('fishrack', rackf)
def hammock():
    for s in (-1, 1): tube('po', [(s * 1.7, -.6, 0), (s * 1.62, 1.9, 0)], [.085, .07], 'spar', 8, 1., (.6, .52, .42, 1)); [rope((s * 1.63, 1.5, 0), (s * 1.05, 1.05, k * .32), .03, .012, 4) for k in (-1, -.5, 0, .5, 1)]
    V, F = [], []
    for i in range(13):
        for j in range(7): u, v = i / 6 - 1, j / 3 - 1; V.append((u * 1.05, .62 + .43 * u * u + .16 * v * v, v * (.36 + .12 * (1 - u * u))))
    for i in range(12):
        for j in range(6): k = i * 7 + j; F.append([k, k + 1, k + 8, k + 7])
    sl.parts.append(bl.mesh('h', V, F, 'awning', [[0, 0]] * (4 * len(F)), [[1, 1, 1, 1] if (i // 7) % 2 else [1.6, 3.6, 4.6, 1] for i in range(len(V))]))
part('hammock', hammock)
def pole():
    tube('m', [(0, -1, 0), (0, 5, 0), (0, 11, 0)], [.13, .10, .06], 'spar', 9, 1.2, (.72, .66, .58, 1)); lathe('k', [(11, .06), (11.05, .13), (11.2, .13), (11.25, 0)], 'gilt', Rx(-pi / 2), 10); V, F = [], []
    for i in range(15):
        for j in range(8): u, v = i / 14, j / 7; V.append((.08 + u * 3.0, 10.7 - v * 1.9 - .15 * u, math.sin(u * 7) * .16 * u))
    for i in range(14):
        for j in range(7): k = i * 8 + j; F.append([k, k + 8, k + 9, k + 1])
    sl.parts.append(bl.mesh('f', V, F, 'flag', [q for i in range(14) for j in range(7) for q in ((i / 14, 1 - j / 7), ((i + 1) / 14, 1 - j / 7), ((i + 1) / 14, 1 - (j + 1) / 7), (i / 14, 1 - (j + 1) / 7))], [[1, 1, 1, 1]] * len(V)))
part('flagpole', pole)
def anchor():
    c = (.62, .50, .44, 1); tube('s', [(0, 0, 0), (0, 2.5, 0)], [.13, .10], 'iron', 8, 1, c); tube('a', [(math.sin(a) * 1.05, .95 - math.cos(a) * 1.0, 0) for a in np.linspace(-1.35, 1.35, 15)], [.03 + .10 * math.cos((i / 7 - 1) * 1.3) for i in range(15)], 'iron', 8, 1, c); tube('r', [(math.cos(a) * .22, 2.72 + math.sin(a) * .22, 0) for a in np.linspace(0, 6.28, 15)], .04, 'iron', 6, 1, c); S = Soup(); beam(S, (0, 2.25, -.95), (0, 2.25, .95), .15, .15, TM()); S.out('st')
    for s in (-1, 1): S = Soup(); S.box(T((s * .98, .78, 0)) @ Rz(-s * .55), .06, .42, .40, list(c)); S.out('fl', 'iron')
    rope((0, 2.7, .1), (.9, .1, 1.2), .3, .035, 8)
part('anchor', anchor)
def pot(): lathe('p', [(.42, 0), (.44, .18), (.55, .30), (.72, .33), (.85, .28), (.88, .31), (.86, .24), (.60, .22)], 'iron', Rx(-pi / 2), 14, (.35, .33, .32, 1)); [tube('l', [(math.cos(a) * .85, -.1, math.sin(a) * .85), (0, 1.95, 0)], .035, 'spar', 6, 1, (.5, .42, .34, 1)) for a in (.3, 2.4, 4.5)]; rope((0, 1.9, 0), (0, .95, 0), 0, .012); lathe('s', [(.80, 0), (.80, .27)], 'leather', Rx(-pi / 2), 14, (1.6, .8, .3, 1))
part('cookpot', pot)
def cage():
    S = Soup(); beam(S, (0, -.6, 0), (0, 4.0, 0), .18, .18, TM(), up=(0, 0, 1)); beam(S, (0, 3.9, 0), (1.3, 3.9, 0), .14, .16, TM()); beam(S, (0, 3.1, 0), (.75, 3.85, 0), .10, .10, TM()); S.out('g'); rope((1.15, 3.85, 0), (1.15, 3.35, 0), 0, .02); c = (.6, .45, .38, 1)
    for i in range(8): a = i / 8 * 6.283; tube('b', [(1.15 + math.cos(a) * r, y, math.sin(a) * r) for y, r in ((1.35, .20), (1.45, .34), (2.7, .36), (3.1, .22), (3.35, .02))], .014, 'iron', 5, 1, c)
    for y, r in ((1.45, .34), (2.1, .355), (2.7, .36)): tube('h', [(1.15 + math.cos(a) * r, y, math.sin(a) * r) for a in np.linspace(0, 6.283, 17)], .018, 'iron', 5, 1, c)
part('gibbet', cage)
def boarded():   # a doorway nobody has paid for yet
    S = Soup(); [S.box(T((U(-.02, .02), .28 + k * .44, U(-.01, .05))) @ Rz(U(-.10, .10)) @ Ry(pi / 2), .05, .26, 1.75, shade(.55, 1.05)) for k in range(5)]; [S.box(T((s * .66, 1.05, -.05)) @ Rx(pi / 2), .12, .06, 2.1, TM()) for s in (-1, 1)]; S.out('p'); S = Soup(); S.box(T((0, 1.42, .11)) @ Rz(.06) @ Ry(pi / 2), .035, .44, .98, [.95, .88, .70, 1]); S.out('b', 'coat'); S = Soup(); [S.box(T((s * .60, .28 + k * .44, .08)), .035, .035, .03, O1) for k in range(5) for s in (-1, 1)]; S.out('n', 'iron')
part('boarded', boarded)
def grid(name, P, n, belly, col, mat='sail'):
    A, B, C, D = [Vector(p) for p in P]; V, F, UV, K = [], [], [], []
    for j in range(n + 1):
        for i in range(n + 1): u, v = i / n, j / n; p = A.lerp(B, u).lerp(D.lerp(C, u), v); p.x += belly * math.sin(pi * u) * math.sin(pi * min(1, .12 + v * .8)); V.append(p[:]); g = .92 if (i * 5 // n) % 2 else 1.; K.append([g * q for q in col] + [1])
    for j in range(n):
        for i in range(n): f = [j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i]; F.append(f); UV += [(k % (n + 1) / n, k // (n + 1) / n) for k in f]
    sl.parts.append(bl.mesh(name, V, F, mat, UV, K))
def mizzen():   # the third mast of the galleon, stepped behind the wheel
    tube('m', [(0, 6.2, -14.5), (0, 14, -14.7), (0, 22.5, -15.0)], [.23, .19, .09], 'spar', 12); tube('b', [(0, 8.95, -14.7), (0, 9.25, -20.6)], [.12, .07], 'spar', 8); tube('g', [(0, 16.2, -14.8), (0, 19.0, -19.6)], [.10, .06], 'spar', 8); grid('s', [(0, 9.15, -14.95), (0, 9.42, -20.3), (0, 18.75, -19.4), (0, 16.05, -15.05)], 10, .85, (1.25, 1.18, 1.0))
    S = Soup(); [S.box(T((0, y, -14.6)), .52, .10, .52, [.7, .55, .3, 1]) for y in (8.6, 15.7, 19.4)]; S.out('c', 'gold'); [tube('r%d' % (s + 1), [(0, 20.5, -14.9), (s * 3.4, 6.9, -15.8)], .028, 'rope', 5) for s in (-1, 1)]
part('mizzen', mizzen)
def dolphin():   # bottlenose: 2.6 m, girth 40 % back, grey cape over paler flanks and a white belly, flukes lying flat
    L = 2.6; pr = [(0, .014, .010, -.030), (.012, .026, .020, -.030), (.04, .032, .026, -.028), (.075, .040, .034, -.022), (.090, .066, .066, .004), (.115, .100, .108, .014), (.16, .140, .152, .012), (.22, .172, .184, .006), (.30, .202, .214, 0), (.40, .218, .232, -.002), (.50, .208, .222, 0), (.60, .174, .194, .006), (.70, .124, .152, .014), (.79, .074, .106, .020), (.87, .040, .070, .022), (.94, .024, .040, .020), (.985, .014, .018, .018)]; n = 22; V, F, UV, K = [], [], [], []
    ts = [p[0] for p in pr]; fine = np.interp(np.linspace(0, len(ts) - 1, 46), range(len(ts)), ts)
    for t in fine:
        w, h, c = [float(np.interp(t, ts, [p[k] for p in pr])) for k in (1, 2, 3)]
        for i in range(n):
            a = i / n * 2 * pi; s_, c_ = math.sin(a), math.cos(a); V.append((s_ * w, c + c_ * h, L * (.45 - t))); e = c_ + .22 * math.sin(t * 9) * (t < .75); k = min(1, max(0, (e + .55) / .35)); m = min(1, max(0, (e - .18) / .30)); side = [.165, .185, .205]; q = [lp(lp(b, s2, k), d, m) for b, s2, d in zip((.60, .56, .53), side, (.050, .062, .080))]; K.append([v ** .5 for v in q] + [1])
    N = len(fine)
    for j in range(N - 1):
        for i in range(n): f = [j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i]; F.append(f); UV += [(0, 0)] * 4
    F.append(list(range(n))[::-1]); UV += [(0, 0)] * n; F.append([(N - 1) * n + i for i in range(n)]); UV += [(0, 0)] * n; sl.parts.append(bl.mesh('body', V, F, 'skin', UV, K)); dk = [.24, .27, .30, 1]
    def fin(nm, base, ax, side, up, th, st):   # swept blade: stations of (along the fin, leading edge, trailing edge)
        V, F, UV = [], [], []; ax, side, up = Vector(ax).normalized(), Vector(side).normalized(), Vector(up).normalized(); b = Vector(base); m = 10
        for (u, le, te) in st:
            for i in range(m): a = i / m * 2 * pi; c = (le + te) / 2 + (le - te) / 2 * math.cos(a); tk = th * abs(le - te) * math.sin(a) * (.65 + .35 * math.cos(a)); V.append((b + ax * u + side * c + up * tk)[:])
        for j in range(len(st) - 1):
            for i in range(m): F.append([j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i]); UV += [(0, 0)] * 4
        F.append([(len(st) - 1) * m + i for i in range(m)]); UV += [(0, 0)] * m; o = bl.mesh(nm, V, F, 'skin', UV, [dk] * len(V)); sl.parts.append(o)
    fin('dors', (0, .19, L * (.45 - .47)), (0, 1, 0), (0, 0, 1), (1, 0, 0), .09, [(-.04, .22, -.17), (.06, .13, -.155), (.14, .03, -.165), (.20, -.07, -.185), (.25, -.17, -.215)])
    for s in (-1, 1): fin('pec%d' % s, (s * .145, -.105, L * (.45 - .235)), (s * .80, -.55, -.10), (0, 0, 1), (0, 1, 0), .11, [(-.05, .09, -.10), (.10, .065, -.11), (.22, 0, -.13), (.32, -.08, -.17), (.38, -.165, -.20)]); fin('flk%d' % s, (0, .018, L * (.45 - .955)), (s, 0, 0), (0, 0, 1), (0, 1, 0), .10, [(-.01, .11, -.08), (.09, .08, -.12), (.20, .01, -.135), (.30, -.08, -.165), (.37, -.17, -.205)])
    for s in (-1, 1): lathe('ey%d' % s, [(0, .016), (.007, .012), (.011, 0)], 'skin', T((s * .098, .004, L * (.45 - .120))) @ Ry(s * pi / 2), 8, (.02, .02, .02, 1))
part('dolphin', dolphin)
bl.save(f'{BL}/wild.blend')
