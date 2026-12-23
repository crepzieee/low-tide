"""The wizard and what he sells: his crooked tower, the junk in front of it, his hat with the beard on it, his staff, and the pieces the spells are made of.
usage: gen_magic.py <blend dir>   then  web_pack.py magic.json magic.blend ao:wtower ao:wbench"""
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_steel.py')).read(); exec(src[:src.index('# ---- katana')])
g0 = open(os.path.join(HERE, 'gen_sea.py')).read().split('\n'); BO, BD = (.62, .54, .40), (.34, .30, .20); exec('\n'.join(l for l in g0 if l.startswith(('def ell(', 'def skull(')))); rn = np.random.default_rng(77); U = rn.uniform; sin, cos = math.sin, math.cos
lerp = lambda a, b, t: a + (b - a) * t
def box(b, mat, c, s, col, yaw=0., jit=0., tilt=0.):
    X = Vector((cos(yaw), 0, -sin(yaw))); Z = Vector((sin(yaw), 0, cos(yaw))); Y = Vector((0, cos(tilt), 0)) + Z * sin(tilt); Z = Z * cos(tilt) - Vector((0, sin(tilt), 0)); c = Vector(c); F_ = [((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((-1, 0, 0), (0, 1, 0), (0, 0, -1)), ((0, 1, 0), (0, 0, 1), (1, 0, 0)), ((0, -1, 0), (0, 0, 1), (-1, 0, 0)), ((0, 0, 1), (0, 1, 0), (-1, 0, 0)), ((0, 0, -1), (0, 1, 0), (1, 0, 0))]
    P = lambda q: c + X * q[0] * s[0] / 2 + Y * q[1] * s[1] / 2 + Z * q[2] * s[2] / 2
    for n, u, v in F_:
        q = [tuple(n[i] + a * u[i] + e * v[i] for i in range(3)) for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; L = lambda w: sum(abs(w[i]) * s[i] for i in range(3)); k = U(.9, 1.1); b.add(mat, [tuple(P(p)) for p in q], [[0, 3, 2, 1]], [(0, 0), (L(u), 0), (L(u), L(v)), (0, L(v))], [C4(col, k)] * 4, False)
# ---- the tower. It leans because he built it, and stands because he told it to ----
def lean(y): t = y / 13.; return (.55 * sin(t * 2.6) - .9 * t * t, .35 * sin(t * 4.1))
def tower():
    b = M(); N = 20; ST_ = (.62, .60, .58)
    def shell(mat, prof, col, sq=0., k=1.4, uv=1.):
        rows, cols, us = [], [], []
        for y, r in prof:
            ox, oz = lean(y); row, c = [], []
            for g in circ(N * 2)[::-1]: w = 1 + .025 * sin(g * 5 + y * 2.3) + .018 * sin(g * 9 - y * 3.1); row.append((ox + cos(g) * r * w, y, oz + sin(g) * r * w)); q = .86 + .2 * sin(g * 7 + y * 5) ** 2; c.append(C4(col, q))
            rows.append(row); cols.append(c); us.append([(g / (2 * pi) * 9 * uv, y * uv) for g in circ(N * 2)[::-1]])
        b.loft(mat, rows, cols, us)
    shell('stone', [(-1.2, 2.75), (0, 2.55), (.5, 2.42), (1.4, 2.30), (2.4, 2.26), (3.2, 2.30), (3.5, 2.42)], ST_)
    shell('dry', [(3.45, 2.42), (3.5, 2.98), (3.72, 3.02), (3.76, 2.86)], (.55, .42, .32)); shell('plaster', [(3.74, 2.84), (4.6, 2.80), (5.8, 2.70), (6.7, 2.66), (6.8, 2.60)], (.92, .84, .70))
    # timber frame on the upper floor
    TM = (.34, .22, .14)
    for g in circ(10):
        P = [(lean(y)[0] + cos(g) * r, y, lean(y)[1] + sin(g) * r) for y, r in ((3.7, 2.90), (4.7, 2.86), (5.8, 2.76), (6.8, 2.70))]; b.tube('dry', P, .105, 6, [C4(TM)] * 4)
    for i, g in enumerate(circ(10)):
        if i % 2: g2 = g + pi / 5; P = [(lean(y)[0] + cos(a) * r, y, lean(y)[1] + sin(a) * r) for y, r, a in ((3.85, 2.89, g), (5.2, 2.80, (g + g2) / 2), (6.6, 2.71, g2))]; b.tube('dry', P, .075, 5, [C4(TM)] * 3)
    for y, r in ((3.62, 3.02), (6.75, 2.74)): b.tube('dry', [(lean(y)[0] + cos(g) * r, y, lean(y)[1] + sin(g) * r) for g in np.linspace(0, 2 * pi, 33)], .13, 6, [C4(TM)] * 33)
    # brackets that hold the overhang
    for g in circ(10): b.tube('dry', [(cos(g) * 2.25 + lean(2.3)[0], 2.35, sin(g) * 2.25 + lean(2.3)[1]), (cos(g) * 2.45 + lean(3)[0], 3.0, sin(g) * 2.45 + lean(3)[1]), (cos(g) * 2.92 + lean(3.5)[0], 3.5, sin(g) * 2.92 + lean(3.5)[1])], .09, 5, [C4(TM)] * 3)
    # the roof is a hat: courses of violet shingles, a kink, and a tip that has given up
    def roofc(t): y = 6.5 + 6.9 * t; x, z = lean(6.5); return Vector((x - .10 * t - 1.9 * max(0, t - .58) ** 1.5 * 2.2, y - 2.5 * max(0, t - .72) ** 1.6 * 2, z + .25 * sin(t * 5)))
    R0 = lambda t: 3.55 * (1 - t) ** 1.25 + .03 + .25 * math.exp(-((t - .02) / .06) ** 2)
    n = 19
    for i in range(n):
        t0, t1 = i / n, min(1, (i + 1.35) / n); m = max(7, int(34 * (R0(t0) / 3.7)) ); d = (roofc(min(1, t0 + .03)) - roofc(max(0, t0 - .03))).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); off = (i % 2) * .5
        for j in range(m):
            a0, a1 = (j + off + .04) / m * 2 * pi, (j + off + .96) / m * 2 * pi; k = U(.7, 1.2); hue = U(0, 1); c = (lerp(.16, .10, hue) * k, .045 * k, lerp(.30, .36, hue) * k); q = lambda t, a, e: tuple(roofc(t) + (u * cos(a) + v * sin(a)) * (R0(t) + e)); e0 = U(.05, .09); T0 = t0 - U(0, .010)
            am = (a0 + a1) / 2; V_ = [q(T0, a0, e0), q(T0 - .010, am, e0 + .01), q(T0, a1, e0), q(t1, a1, .0), q(t1, a0, .0), q(T0, a0, e0 - .05), q(T0 - .010, am, e0 - .05), q(T0, a1, e0 - .05)]; b.add('lacq', V_, [[0, 4, 3, 2, 1], [0, 1, 6, 5], [1, 2, 7, 6]], [(0, 0)] * 8, [C4(c, 1.25)] * 3 + [C4(c, .55)] * 2 + [C4(c, .3)] * 3, False)
    tip = roofc(1); b.tube('gilt', [tuple(tip), tuple(tip + Vector((-.25, -.25, 0)))], [.04, .03], 6, [BR] * 2); s = tip + Vector((-.33, -.52, 0)); pts = [(s.x + cos(a + pi / 2) * r, s.y + sin(a + pi / 2) * r) for i_ in range(10) for a, r in [(i_ * pi / 5, .30 if i_ % 2 == 0 else .13)]]
    b.add('tide', [(x, y, s.z + .0) for x, y in pts] + [(s.x, s.y, s.z + .09), (s.x, s.y, s.z - .09)], [[i_, (i_ + 1) % 10, 10] for i_ in range(10)] + [[(i_ + 1) % 10, i_, 11] for i_ in range(10)], [(0, 0)] * 12, [(1.0, .72, .20, 1)] * 12, False)
    b.tube('dry', [(lean(6.6)[0] + cos(g) * 3.62, 6.45, lean(6.6)[1] + sin(g) * 3.62) for g in np.linspace(0, 2 * pi, 37)], .09, 6, [C4(TM)] * 37)
    # round windows with a warm light, framed in brass, and one of them violet
    for g, y, r, c in ((pi / 2, 5.25, .52, (1, .78, .42)), (.35, 5.3, .40, (1, .74, .40)), (2.75, 5.3, .40, (.75, .45, 1.)), (4.3, 5.2, .40, (1, .74, .40)), (pi / 2 + .02, 9.0, .30, (.75, .45, 1.))):
        if y > 7: ox, oz = tuple(roofc((y - 6.5) / 6.9))[0], tuple(roofc((y - 6.5) / 6.9))[2]; R_ = R0((y - 6.5) / 6.9) + .16
        else: (ox, oz), R_ = lean(y), 2.80
        d = Vector((cos(g), 0, sin(g))); x = Vector((-sin(g), 0, cos(g))); c0 = Vector((ox, y, oz)) + d * R_; b.add('pane', [tuple(c0 + (x * cos(a) + Vector((0, 1, 0)) * sin(a)) * r + d * .05) for a in circ(18)], [list(range(18))[::-1]], [(.5 + .5 * cos(a), .5 + .5 * sin(a)) for a in circ(18)], [(*c, 1)] * 18, False); b.tube('gilt' if y < 7 else 'dry', [tuple(c0 + (x * cos(a) + Vector((0, 1, 0)) * sin(a)) * r + d * .05) for a in np.linspace(0, 2 * pi, 19)], .065, 6, [BR] * 19)
        for a in (0, pi / 2): v_ = (x * cos(a) + Vector((0, 1, 0)) * sin(a)) * r; b.tube('gilt', [tuple(c0 - v_ + d * .07), tuple(c0 + v_ + d * .07)], .022, 4, [BR] * 2)
    # the door: round-topped, violet, iron-strapped, an eye in the middle. It faces +z
    ox, oz = lean(1.2); D = [(cos(a) * .62, 1.45 + sin(a) * .62) for a in np.linspace(0, pi, 11)]; D = [(.62, 0.05)] + D + [(-.62, .05)]; z = oz + 2.52
    b.add('lacq', [(ox + x, y, z) for x, y in D], [list(range(len(D)))], [(0, 0)] * len(D), [C4((.026, .008, .05))] * len(D), False); b.tube('stone', [(ox + x * 1.18, y * 1.05, z - .08) for x, y in D], .20, 7, [C4((.8, .78, .74))] * len(D)); [box(b, 'iron2', (ox, y, z + .03), (1.10, .10, .04), (.4, .4, .42)) for y in (.55, 1.45)]; ring(b, 'gilt', (ox, 1.02, z + .05), .13, .025, 'z', 16, 6)
    b.add('pane', [(ox + cos(a) * .10, 1.02 + sin(a) * .10, z + .05) for a in circ(12)], [list(range(12))[::-1]], [(.5, .5)] * 12, [(.55, 1, .6, 1)] * 12, False); [box(b, 'stone', (ox, .0 - i * .2 + .02, z + .35 + i * .36), (1.7 + i * .5, .22, .42), (.8, .78, .75)) for i in range(3)]
    # a brass telescope through the wall, a flue with a bend, and a sign with a moon
    b.tube('gilt', [(2.4, 5.6, 1.2), (3.3, 6.0, 1.7), (3.32, 6.01, 1.71), (4.1, 6.4, 2.15), (4.12, 6.41, 2.16), (4.4, 6.55, 2.32)], [.13, .13, .18, .18, .23, .23], 14, [BR] * 6); b.tube('iron2', [(-2.2, 4.6, -1.4), (-3.1, 4.7, -1.7), (-3.3, 5.0, -1.75), (-3.2, 7.2, -1.7), (-3.5, 8.0, -1.8), (-3.35, 8.8, -1.75)], .16, 9, [C4((.3, .3, .32))] * 6); b.tube('iron2', [(-3.35, 8.95, -1.75), (-3.35, 9.05, -1.75), (-3.35, 9.3, -1.75)], [.32, .32, .02], 9, [C4((.3, .3, .32))] * 3)
    b.tube('iron2', [(1.75, 3.1, 2.0), (2.5, 3.15, 2.75)], .035, 5, [C4((.3, .3, .3))] * 2); mc = Vector((2.3, 2.62, 2.55)); X = Vector((.707, 0, .707))
    out = [(cos(a) * .40, sin(a) * .40) for a in np.linspace(.75, 2 * pi - .75, 16)]; inn = [(.17 + cos(a) * .33, sin(a) * .33) for a in np.linspace(2 * pi - 1.0, 1.0, 16)]; sh = out + inn; F_ = [tuple(mc + X * p[0] + Vector((0, p[1], 0)) + Vector((-.707, 0, .707)) * k) for k in (.03, -.03) for p in sh]; b.add('gilt', F_, [[i, i + 1, 30 - i, 31 - i] for i in range(15)] + [[32 + 31 - i, 32 + 30 - i, 32 + i + 1, 32 + i] for i in range(15)] + [[i, 32 + i, 32 + (i + 1) % 32, (i + 1) % 32] for i in range(32)], [(0, 0)] * 64, [BR] * 64, False); [b.tube('iron2', [(2.12 + k * .3, 3.12, 2.37 + k * .3), (2.12 + k * .3, 2.95, 2.37 + k * .3)], .015, 4, [C4((.3, .3, .3))] * 2) for k in (0, 1)]
    b.done('wtower')
tower()
# ---- his bench: a plank on barrels, a crystal ball on a claw, bottles of things, a skull with a candle, books ----
b = M(); WD = (.62, .48, .36); [box(b, 'dry', (0, .93, z), (2.7, .07, .27), WD) for z in (-.28, 0, .28)]
for x in (-.95, .95): b.tube('dry', [(x, y, 0) for y in (0, .15, .45, .75, .89)], [.27, .31, .34, .31, .27], 16, [C4(WD, .8)] * 5); [b.tube('iron2', [(x, y - .03, 0), (x, y + .03, 0)], [r, r], 16, [C4((.45, .4, .38))] * 2) for y, r in ((.16, .322), (.74, .322))]
b.loft('coat', [[(x, .972 + .004 * sin(x * 9), z) for z in np.linspace(-.44, .44, 7)] + [(x + .02 * sin(q * 9), .97 - q * .42, .45 + .02 * sin(x * 14)) for q in np.linspace(.05, 1, 5)] for x in np.linspace(-.62, .62, 17)], [[C4((.14, .035, .26), .8 + .3 * sin(i * 1.3) ** 2)] * 12 for i in range(17)], None, False); b.tube('gilt', [(x + .02 * sin(9), .55, .455 + .02 * sin(x * 14)) for x in np.linspace(-.62, .62, 17)], .012, 5, [BR] * 17)
for a in circ(3): b.tube('gilt', [(cos(a) * .17, .975, .10 + sin(a) * .17), (cos(a) * .13, 1.03, .10 + sin(a) * .13), (cos(a) * .145, 1.12, .10 + sin(a) * .145), (cos(a) * .165, 1.19, .10 + sin(a) * .165)], [.022, .018, .015, .006], 6, [BR] * 4)
GL = [(.9, .15, .12), (.15, .9, .35), (.2, .5, 1.), (1., .7, .1), (.75, .25, 1.), (.1, .95, .9)]
def bottle(b, x, y, z, s, c, k=0): P = [[(0, .001), (0, .055), (.10, .060), (.14, .045), (.17, .018), (.23, .018), (.235, .024), (.25, .024)], [(0, .001), (0, .04), (.05, .075), (.10, .075), (.15, .03), (.24, .016), (.25, .022), (.26, .022)], [(0, .001), (0, .035), (.16, .035), (.18, .02), (.22, .018), (.225, .024), (.24, .024), (.24, .02)]][k % 3]; b.loft('tide', [[(x + cos(g) * r * s, y + h * s, z + sin(g) * r * s) for g in circ(12)] for h, r in P], [[(*[v * (1 if h < .12 else .35) for v in c], 1)] * 12 for h, r in P]); b.tube('dry', [(x, y + .24 * s, z), (x, y + .285 * s, z)], [.017 * s, .02 * s], 7, [C4((.55, .36, .2))] * 2)
for i, (x, z, s) in enumerate(((-.98, -.20, 1.2), (-.80, .05, .9), (-1.13, .14, 1.0), (-.66, -.25, 1.25), (.80, -.27, 1.1), (1.17, -.22, 1.25))): bottle(b, x, .965, z, s, GL[i], i)
ell(b, (.92, 1.06, .16), (.088, .10, .115), (.82, .76, .62), 14, 9, f=skull, mat='bones'); [b.tube('eyes', [(.92 + s * .034, 1.065, .16 + .098), (.92 + s * .034, 1.065, .16 + .104)], [.018, .004], 7, [BR] * 2) for s in (-1, 1)]; b.tube('linen', [(.92, 1.14, .14), (.92, 1.25, .14)], [.026, .021], 9, [(.95, .9, .75, 1)] * 2)
for i, (c, w, a) in enumerate((((.30, .03, .03), .30, .2), ((.03, .12, .20), .26, -.15), ((.20, .14, .03), .23, .4))): y = .985 + i * .062; box(b, 'lacq', (.50, y, -.10), (w, .055, w * .74), c, a); box(b, 'linen', (.50 + cos(a) * .012, y, -.10 - sin(a) * .012), (w * .99, .038, w * .76), (.9, .84, .68), a)
b.done('wbench')
# ---- the cauldron. The stuff in it is drawn by the game ----
b = M(); P = [(.16, .001), (.16, .20), (.22, .36), (.36, .50), (.55, .55), (.74, .49), (.84, .42), (.88, .46), (.92, .47), (.92, .41), (.84, .37), (.72, .43)]; b.loft('iron2', [[(cos(g) * r, y, sin(g) * r) for g in circ(26)] for y, r in P], [[C4((.26, .26, .28), .8 + .3 * sin(g * 3 + y * 9) ** 2) for g in circ(26)] for y, r in P]); [b.tube('iron2', [(cos(a) * .30, .28, sin(a) * .30), (cos(a) * .42, .12, sin(a) * .42), (cos(a) * .47, 0, sin(a) * .47)], [.05, .04, .05], 7, [C4((.26, .26, .28))] * 3) for a in circ(3)]; [ring(b, 'iron2', (s * .56, .70, 0), .09, .018, 'z', 14, 6, (.3, .3, .32)) for s in (-1, 1)]
for i in range(7): a = i * .9 + .3; b.tube('dry', [(cos(a) * .08, .10, sin(a) * .08), (cos(a) * .55, .05, sin(a) * .55)], .045, 6, [C4((.16, .10, .07)), C4((.4, .27, .17))])
b.tube('dry', [(.12, .70, .1), (.30, 1.05, .22), (.42, 1.38, .30)], [.022, .020, .024], 7, [C4((.5, .34, .2))] * 3); b.done('wcaul')
# ---- things that float ----
b = M(); b.tube('linen', [(0, 0, 0), (0, .02, 0), (0, .20, 0), (0, .215, 0)], [.030, .034, .030, .02], 9, [(.95, .9, .76, 1)] * 4); [b.tube('linen', [(cos(a) * .03, .19, sin(a) * .03), (cos(a) * .036, .19 - L, sin(a) * .036)], [.006, .010], 5, [(.95, .9, .76, 1)] * 2) for a, L in ((.3, .10), (2.2, .06), (4.1, .13))]; b.done('wcandle')
b = M()
for s in (-1, 1):
    X = [(s * t * .19, .045 * sin(t * 2.4) + .03 * t) for t in np.linspace(0, 1, 8)]; b.loft('linen', [[(x, y, z) for z in (-.13, .13)] for x, y in X], [[(.92, .86, .70, 1)] * 2] * 8, None, False); b.loft('lacq', [[(x * 1.05, y - .018, z) for z in (-.142, .142)] for x, y in X], [[C4((.16, .03, .22))] * 2] * 8, None, False)
    for j in range(5): b.add('iron2', [(x, y + .004, z) for x, y, z in ((s * .04, .038 + .0, -.09 + j * .04), (s * .15, .058, -.09 + j * .04), (s * .15, .058, -.08 + j * .04), (s * .04, .038, -.08 + j * .04))], [[0, 1, 2, 3][::s]], [(0, 0)] * 4, [C4((.05, .04, .04))] * 4, False)
b.done('wbook')
# ---- his hat, and the beard that came with it ----
b = M(); N = 30; HC = (.055, .014, .125); rows, cols = [], []
for t in np.linspace(0, 1, 15): r_ = .124 * (1 - t) ** .85 + .004; x = -.16 * max(0, t - .5) ** 1.6 * 2.6; y = .062 + .43 * t - .30 * max(0, t - .62) ** 1.4; z = -.008 - .10 * t - .10 * max(0, t - .5); w = 1 + .035 * sin(t * 26); rows.append([(x + cos(a) * r_ * w, y + .015 * sin(a * 3 + t * 9) * (1 - t), z + sin(a) * r_ * 1.1 * w) for a in circ(N)]); cols.append([C4(HC, .75 + .5 * sin(t * 26) ** 2)] * N)
br = [[(cos(a) * r_, .066 + d + .018 * sin(a * 3 + .5) * k, -.008 + sin(a) * r_ * 1.06) for a in circ(N)] for r_, d, k in ((.25, -.035, 1), (.262, -.030, 1), (.25, -.026, 1), (.19, -.004, .6), (.122, .0, 0))]; b.loft('rag', [[(cos(a) * .120, .058, -.008 + sin(a) * .13) for a in circ(N)]] + br + rows, [[C4(HC, .4)] * N, [C4(HC, .6)] * N] + [[C4(HC, 1.1)] * N] * 4 + cols)
b.tube('gilt', [(cos(a) * .126, .080, -.012 + sin(a) * .139) for a in np.linspace(0, 2 * pi, N + 1)], .010, 6, [BR] * (N + 1)); b.tube('gilt', [(cos(a) * .262, .033 + .018 * sin(a * 3 + .5), -.008 + sin(a) * .278) for a in np.linspace(0, 2 * pi, N + 1)], .0055, 5, [BR] * (N + 1))
for a, y, s in ((1.1, .20, .022), (2.0, .27, .016), (1.9, .15, .018), (.4, .16, .016), (2.8, .19, .020), (4.2, .2, .02)): t = (y - .045) / .43; r_ = .124 * (1 - t) ** .85 + .010; c = Vector((cos(a) * r_, y, -.008 - .10 * t + sin(a) * r_ * 1.1)); u_ = Vector((-sin(a), 0, cos(a))); v_ = Vector((0, 1, 0)); P = [tuple(c + (u_ * cos(q) + v_ * sin(q)) * (s if i % 2 == 0 else s * .42)) for i, q in enumerate(circ(10) + pi / 2)]; b.add('gilt', P + [tuple(c + Vector((cos(a), .2, sin(a))) * .004)], [[i, (i + 1) % 10, 10] for i in range(10)] + [[(i + 1) % 10, i, 10] for i in range(10)], [(0, 0)] * 11, [BR] * 11, False)
# beard and brows: locks from cheek to belly
BW = (.86, .85, .80)
for i in range(46):
    a = lerp(-1.25, 1.25, (i % 23) / 22) + U(-.05, .05); lay = i // 23; r_ = .088 - .010 * lay; x0, z0 = sin(a) * r_, .020 + cos(a) * r_ * .98; L = (.34 + .10 * cos(a * 1.3)) * U(.75, 1.08) * (1 - .55 * (abs(a) / 1.3) ** 1.5); y0 = -.098 - .012 * cos(a) + .055 * (abs(a) / 1.25) ** 2; P = [(x0 * (1 - .60 * t ** 1.2) + .010 * sin(t * 7 + i), y0 - L * t, z0 + (.035 * sin(t * 2.6) + .012 * sin(t * 9 + i * 2)) + .035 * t) for t in np.linspace(0, 1, 7)]; b.tube('linen', P, [.013, .019, .019, .017, .013, .008, .001], 5, [C4(BW, U(.78, 1.05))] * 7)
for s in (-1, 1): b.tube('linen', [(s * .008, -.080, .115), (s * .034, -.086, .118), (s * .062, -.104, .106), (s * .080, -.135, .092)], [.010, .013, .010, .001], 6, [C4(BW)] * 4); b.tube('linen', [(s * .014, .008, .106), (s * .040, .016, .104), (s * .074, .004, .086), (s * .098, -.020, .070)], [.006, .010, .008, .001], 6, [C4(BW)] * 4)
b.done('hat_wiz')
# ---- his staff: driftwood that grew round a stone ----
b = M(); P = [(.012 * sin(y * 5), y, .010 * cos(y * 7)) for y in np.linspace(-1.02, .60, 15)]; b.tube('dry', P, [.017 + .004 * sin(i * 2.2) + .004 * (i / 14) for i in range(15)], 9, [C4((.42, .30, .20), .8 + .35 * sin(i * 1.7) ** 2) for i in range(15)])
for a in circ(4): b.tube('dry', [(cos(a) * .012, .58, sin(a) * .012), (cos(a + .5) * .060, .66, sin(a + .5) * .060), (cos(a + 1.1) * .078, .76, sin(a + 1.1) * .078), (cos(a + 1.8) * .050, .86, sin(a + 1.8) * .050), (cos(a + 2.6) * .018, .91, sin(a + 2.6) * .018)], [.016, .016, .013, .010, .003], 7, [C4((.46, .33, .22))] * 5)
b.add('tide', [(0, .865, 0)] + [(cos(a) * .043, .76, sin(a) * .043) for a in circ(6)] + [(0, .665, 0)], [[0, 1 + (i + 1) % 6, 1 + i] for i in range(6)] + [[7, 1 + i, 1 + (i + 1) % 6] for i in range(6)], [(0, 0)] * 8, [(.55, .22, 1.0, 1)] * 8, False); b.done('w_staff')
# ---- pieces of spells: ice that grows round somebody, a floe to stand on, dead hands, a falling rock ----
def crystal(b, base, d, L, r, n=6): d = Vector(d).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); p = Vector(base); ph = U(0, 6); R_ = lambda t, q: [tuple(p + d * L * t + (u * cos(a + ph) + v * sin(a + ph)) * q) for a in circ(n)]; vs = R_(0, r * .8) + R_(.62, r) + [tuple(p + d * L + u * r * U(-.4, .4))]; b.add('steel', vs, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n + i, n + (i + 1) % n, 2 * n] for i in range(n)], [(0, 0)] * len(vs), [(1, 1, 1, q) for q in [0] * n + [.62] * n + [1]], False)
b = M()
for i in range(15): a = i * 2.4; k = i / 15; crystal(b, (cos(a) * (.42 - .30 * k), -.10, sin(a) * (.42 - .30 * k)), (cos(a) * (.55 - .5 * k), 1.0, sin(a) * (.55 - .5 * k)), .55 + 1.45 * k + U(-.1, .2), .10 + .12 * k)
b.done('k_ice')
b = M(); [crystal(b, (0, 0, 0), (0, 1, 0), 1.0, .055, 5)]; b.done('k_shard')
b = M(); n = 9; ph = [U(.82, 1.12) for _ in range(n)]; R_ = lambda q, y: [(cos(a) * q * ph[i], y, sin(a) * q * ph[i]) for i, a in enumerate(circ(n))]; vs = R_(.62, -.28) + R_(.98, -.06) + R_(1., .02) + R_(.86, .07) + [(0, .09, 0)]; b.add('steel', vs, [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(3) for i in range(n)] + [[3 * n + i, 3 * n + (i + 1) % n, 4 * n] for i in range(n)], [(0, 0)] * len(vs), [(1, 1, 1, q) for q in [0] * n + [.4] * n + [.8] * n + [1] * n + [1]], False); b.done('k_floe')
b = M(); BN = (.78, .74, .60)
for s in (-1, 1): b.tube('bone', [(s * .030, -.5, 0), (s * .026, .10, 0), (s * .040, .52, .01), (s * .030, .60, .01)], [.030, .022, .026, .034], 7, [C4(BN)] * 4)
for i in range(4):
    x = (i - 1.5) * .046; L = (.9, 1.05, 1., .82)[i]; b.tube('bone', [(x * .55, .62, .01), (x * 1.2, .80, .0)], [.020, .017], 6, [C4(BN)] * 2); P = [(x * 1.25, .82, .0), (x * 1.55, .82 + .13 * L, .035), (x * 1.6, .82 + .20 * L, .115), (x * 1.5, .82 + .18 * L, .200)]; b.tube('bone', P, [.018, .016, .013, .004], 6, [C4(BN)] * 4); [ell(b, q, (.022, .022, .022), BN, 7, 4, mat='bone') for q in P[:3]]
b.tube('bone', [(.05, .64, .01), (.115, .72, .06), (.13, .78, .13), (.10, .80, .19)], [.019, .017, .014, .004], 6, [C4(BN)] * 4); b.done('k_ghand')
b = M(); b.loft('rock', [[(lambda d: tuple(v * (1 + .20 * sin(d[0] * 4 + d[1] * 3) + .13 * sin(d[2] * 7 + d[0] * 5) + .08 * sin(d[1] * 13)) for v in d))((cos(g) * sin(a), cos(a), sin(g) * sin(a))) for g in circ(18)] for a in np.linspace(.01, pi - .01, 12)], [[C4((.35, .30, .28))] * 18] * 12); b.done('k_star')
bl.save(sys.argv[1] + '/magic.blend')
