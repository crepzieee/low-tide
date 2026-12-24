"""What grows and lies about on the dinosaurs' island: ferns, tree ferns, a nest, eggs, old ribs, the gate of bones; and the three weapons its bosses leave.
usage: gen_saur.py <blend dir>   then  web_pack.py saur.json saur.blend"""
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_town.py')).read(); exec(src[:src.index('def spine(z)')])
cos, sin = math.cos, math.sin; C4 = lambda c, k=1.: (c[0] * k, c[1] * k, c[2] * k, 1); RG = np.random.default_rng(65); Q = lambda a, b: float(RG.uniform(a, b)); circ = lambda n: np.arange(n) / n * 2 * pi
G1, G2, OLD = (.055, .135, .030), (.13, .25, .055), (.26, .19, .07)
def frond(b, base, az, L, rise, droop, w, n=13, col=G2):
    """A spine that arches over, and pairs of narrow leaflets that hang a little and shorten toward the tip."""
    base = np.array(base, float); d = np.array((cos(az), 0, sin(az))); s = np.array((-sin(az), 0, cos(az))); P = [base + d * L * t * (1 - .12 * t) + np.array((0, 1, 0)) * L * (rise * t - droop * t * t) for t in np.linspace(0, 1, n + 1)]
    b.tube('leaf', [tuple(p) for p in P[::3] + [P[-1]]], [.016 * L / 1.3 * (1 - .8 * i / (len(P[::3]))) for i in range(len(P[::3]) + 1)], 4, [C4((.10, .075, .03))] * (len(P[::3]) + 1))
    for i in range(1, n + 1):
        t = i / n; l = w * L * (sin(pi * min(1, t * .92 + .13)) ** .75) * Q(.88, 1.1); fw = P[i] - P[i - 1]; fl = np.linalg.norm(fw); fw = fw / fl
        for q in (1, -1):
            o = (s * q + fw * .45); o = o / np.linalg.norm(o); a = P[i] - fw * fl * .42; c = P[i] + fw * fl * .30; m = P[i] + o * l * .55 + np.array((0, .03 * L, 0)); e = P[i] + o * l + fw * l * .12 - np.array((0, l * .22, 0)); sh = Q(.8, 1.15); k0 = [x * (.55 + .5 * t) * sh for x in col]; k1 = [x * (.95 + .5 * t) * sh for x in col]
            b.add('leaf', [tuple(v) for v in (a, m - fw * fl * .40, e, m + fw * fl * .42, c)], [[0, 1, 3, 4], [1, 2, 3]], [(0, 0), (.3, .5), (.5, 1), (.7, .5), (1, 0)], [(*k0, .55), (*k1, .95), (*k1, 1), (*k1, .95), (*k0, .55)], False)
b = M(); [frond(b, (0, .04, 0), i * 2.4 + Q(-.2, .2), Q(.95, 1.45), Q(.75, 1.25), Q(.85, 1.2), Q(.20, .25)) for i in range(11)]; b.done('fern')
b = M(); H = 3.1; b.tube('dry', [(.12 * sin(y * 1.3), y, .10 * cos(y)) for y in np.linspace(-.3, H, 11)], [.21, .19, .17, .165, .16, .155, .15, .15, .155, .17, .19], 9, [C4((.13, .085, .05), 1 + .25 * (i % 2)) for i in range(11)]); top = (.12 * sin(H * 1.3), H - .05, .10 * cos(H))
[b.tube('dry', [(top[0] + cos(a) * .15, H - .15 - k * .22, top[2] + sin(a) * .15), (top[0] + cos(a) * .30, H - .30 - k * .22, top[2] + sin(a) * .30)], [.03, .012], 4, [C4((.10, .06, .035))] * 2) for k in range(6) for a in circ(7) + k * .5]
[frond(b, top, i * 2.4 + Q(-.15, .15), Q(2.1, 2.7), Q(.42, .75), Q(.72, .98), Q(.17, .21), 17) for i in range(13)]; [frond(b, (top[0], H - .15, top[2]), i * 1.25, Q(1.5, 1.8), -.15, Q(.5, .7), .16, 9, OLD) for i in range(5)]; b.done('treefern')
# ---- the nest: a man-high heap of branches with a hollow, and what lies in it ----
b = M()
for i in range(150):
    a = Q(0, 6.283); h = Q(0, 1); R_ = 1.95 + .55 * (1 - h) + Q(-.22, .22); y = .10 + h * .80; ln = Q(.7, 1.7); t = a + pi / 2 + Q(-.45, .45); tl = Q(-.18, .22); c = np.array((cos(a) * R_, y, sin(a) * R_)); d = np.array((cos(t), tl, sin(t))) * ln / 2; r = Q(.018, .055); k = Q(.7, 1.3); b.tube('dry', [tuple(c - d), tuple(c + np.array((cos(a), .1, sin(a))) * Q(-.05, .10)), tuple(c + d)], [r, r * .95, r * .55], 6, [C4((.62, .48, .32), k)] * 3)
b.loft('dry', [[(cos(g) * R_, y, sin(g) * R_) for g in circ(20)] for R_, y in ((2.5, -.1), (2.2, .55), (1.9, .74), (1.55, .50), (.9, .28), (.05, .24))], [[C4((.46, .34, .20), Q(.7, 1.2)) for _ in range(20)] for _ in range(6)]); [frond(b, (cos(a) * 1.2, .35, sin(a) * 1.2), Q(0, 6.28), .9, .12, .1, .2, 7, OLD) for a in circ(9)]; b.done('nest')
def egg(b, c, r, ax, cut=9, col=(.62, .52, .38), sp=(.20, .12, .07)):
    ax = np.array(ax, float); ax /= np.linalg.norm(ax); u = np.cross(ax, (0.3, .2, 1)); u /= np.linalg.norm(u); v = np.cross(ax, u); rows, cols = [], []
    for i, t in enumerate(np.linspace(.02, pi - .02, 14)):
        if i > cut: break
        w = sin(t) * (1 - .13 * cos(t)); jag = (Q(-.03, .03) if False else 0); rows.append([tuple(np.array(c) + (u * cos(g) + v * sin(g)) * r * w - ax * r * 1.36 * cos(t) + ax * (jag if i < cut else r * .16 * ((k * 7) % 3 - 1) if cut < 13 else 0)) for k, g in enumerate(circ(16))]); cols.append([C4(sp if RG.random() < .16 else col, Q(.85, 1.1)) for _ in range(16)])
    b.loft('lacq', rows, cols)
b = M(); egg(b, (0, 0, 0), .165, (0, 1, 0), 13); b.done('egg')
b = M(); egg(b, (0, 0, 0), .165, (.2, 1, 0), 7); b.done('eggshell')
# ---- the ribs of something that lost, half in the ground ----
b = M(); BO = (.86, .80, .66)
b.tube('bone', [(.10 * sin(z), 2.35 * sin(pi * (z + 6.4) / 13.4) ** .6 - .3, z) for z in np.linspace(-6, 6.4, 19)], [.10 + .20 * sin(pi * (i + 1) / 21) for i in range(19)], 8, [C4(BO, .8 + .25 * (i % 2)) for i in range(19)])
for i, z in enumerate(np.linspace(-3.6, 3.9, 9)):
    y0 = 2.35 * sin(pi * (z + 6.4) / 13.4) ** .6 - .3; k = 1 - (z / 6.2) ** 2 * .6; b.tube('bone', [(0, y0, z), (0, y0 + .62 * k, z - .12)], [.12, .05], 6, [C4(BO)] * 2)
    for s in (-1, 1):
        if (i, s) in ((2, 1), (6, -1)): m = 5
        else: m = 9
        b.tube('bone', [(s * 1.75 * k * sin(t * 1.95), y0 - 2.75 * (1 - cos(t * 1.42)) / 1.0 * .92, z - .5 * t * t) for t in np.linspace(0, 1, 9)[:m]], [.105, .10, .095, .09, .085, .08, .07, .06, .045][:m], 7, [C4(BO, 1.05 - .05 * j) for j in range(m)])
b.done('dribs')
# ---- the gate: two jaws stood on end, lashed, with a plank somebody wrote on ----
b = M()
for s in (-1, 1):
    P = [(s * (2.6 + .55 * sin(t * 2.6) - 1.55 * t * t), -.6 + 6.2 * t, .25 * sin(t * 3)) for t in np.linspace(0, 1, 10)]; b.tube('bone', P, [.30, .31, .30, .28, .26, .24, .21, .18, .14, .08], 10, [C4(BO, 1 - .03 * j) for j in range(10)])
    for t in np.linspace(.22, .92, 11): c = np.array((s * (2.6 + .55 * sin(t * 2.6) - 1.55 * t * t), -.6 + 6.2 * t, .25 * sin(t * 3))); L_ = .42 * (1 - .45 * t); b.tube('bone', [tuple(c - (s * .1, 0, 0)), tuple(c - (s * (.2 + L_ * .6), .03, 0)), tuple(c - (s * (.22 + L_), .16, 0))], [.085, .065, .010], 7, [C4((.95, .88, .70))] * 3)
    b.tube('rope', [(s * (3.03 + .33 * cos(a)), 1.7 + .012 * a, .1 + .33 * sin(a)) for a in np.linspace(0, 6.28 * 6, 60)], .035, 5, [C4((.5, .4, .25))] * 60)
b.add('dry', [(x, y, z) for z in (.05, .13) for x, y in ((-2.2, 2.55), (2.15, 2.70), (2.2, 3.30), (-2.15, 3.18))], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], [(0, 0), (3, 0), (3, .5), (0, .5)] * 2, [C4((.42, .30, .19))] * 8, False)
for i in range(3): x = -.35 + i * .42; [b.tube('ink', [(x + .16, 3.18, z), (x + .06, 2.95, z), (x - .10, 2.70, z)], [.012, .045, .010], 4, [C4((1, 1, 1))] * 3) for z in (.045, .135)]
[b.tube('rope', [(s * 1.7, 2.75, .09), (s * 2.35, 3.4, .1), (s * 3.05, 2.2, .1)], .03, 5, [C4((.5, .4, .25))] * 3) for s in (-1, 1)]; b.done('dgate')
# ---- the weapons ----
IV, RT = np.array((.80, .70, .50)), np.array((.20, .10, .045)); tc = lambda t: tuple(IV * (.55 + .5 * t) * (1 if t > .16 else .7) + RT * max(0, .5 - t))
def wrapped(b, y0, y1, r, col, n=9): m = int((y1 - y0) * 210); b.tube('haft', [(0, y0, 0), (0, (y0 + y1) / 2, 0), (0, y1, 0)], [r * .9, r, r * 1.05], 10, [C4((.10, .06, .035))] * 3); b.tube('wrap', [(cos(a) * r * 1.02, y0 + (y1 - y0) * j / m, sin(a) * r * 1.02) for j in range(m + 1) for a in [j / m * n * 2 * pi]], .0042, 5, [C4(col)] * (m + 1))
def feather(b, p, d, L, col):
    p, d = np.array(p), np.array(d, float); d /= np.linalg.norm(d); s = np.cross(d, (1, .2, 0)); s /= np.linalg.norm(s); V = [tuple(p + d * L * t + s * w * q) for t, w in ((0, .004), (.3, .020), (.7, .022), (1, .002)) for q in (-1, 1)]; b.add('wrap', V, [[0, 1, 3, 2], [2, 3, 5, 4], [4, 5, 7, 6]], [(0, 0)] * 8, [C4(col, .7)] * 4 + [C4(col, 1.2)] * 4, False)
b = M(); n = 34; rows, cols, us = [], [], []
for i in range(n + 1):
    t = i / n; y = .13 + 1.02 * t; z = .20 * t * t - .03; w = .070 * (1 - t ** 2.1) ** .72 + .001; q = .030 * (1 - t ** 1.6) ** .8 + .0008; j = .0045 * (1 if i % 2 else -1) * (.1 < t < .96); rows.append([(0, y, z - w - j), (q * .30, y, z - w * .86), (q * .80, y, z - w * .4), (q, y, z + w * .15), (q * .75, y, z + w * .7), (0, y, z + w + j * .8), (-q * .75, y, z + w * .7), (-q, y, z + w * .15), (-q * .80, y, z - w * .4), (-q * .30, y, z - w * .86)]); c = tc(t); cols.append([C4(c, k * Q(.92, 1.06)) for k in (1.35, 1.2, 1, .9, 1, 1.2, 1, .9, 1, 1.2)]); us.append([(k / 10, y * 3) for k in range(10)])
b.loft('wrap', rows, cols, us); wrapped(b, -.26, .12, .0185, (.36, .10, .04), 26); b.loft('haft', [[(cos(g) * a, y, sin(g) * a * 1.9 - .02) for g in circ(14)] for y, a in ((.07, .020), (.10, .034), (.15, .040), (.20, .036), (.215, .028))], [[C4((.13, .075, .04))] * 14] * 5); [b.tube('wrap', [(cos(a) * .040, y, sin(a) * .076 - .02) for a in np.linspace(0, 2 * pi, 19)], .0055, 5, [C4((.55, .42, .25))] * 19) for y in (.115, .135, .155, .175)]
b.tube('lacq', [(0, -.255, 0), (0, -.29, 0), (0, -.325, .0)], [.020, .028, .012], 9, [C4((.75, .65, .45))] * 3); [feather(b, (0.01 * k, -.27, .02), (.25 * k, -1, .25 + .12 * k), Q(.15, .20), c) for k, c in ((-1, (.55, .05, .02)), (0, (.10, .08, .07)), (1, (.60, .25, .05)))]; b.done('w_tooth')
b = M(); P = [(0, y, .07 * ((y - .5) / .9) ** 2 if y > .5 else 0) for y in np.linspace(.42, 1.42, 13)]; b.tube('wrap', P, [.040, .041, .040, .038, .036, .033, .030, .027, .023, .019, .014, .009, .0015], 12, [C4(tuple(np.array((.70, .60, .42)) * (.55 + .05 * i) + np.array((.03, .02, .01)) * (i % 2)), 1) for i in range(13)]); b.tube('haft', [(0, y, 0) for y in (-.80, -.4, 0, .3, .46)], [.017, .019, .0195, .020, .024], 9, [C4((.24, .13, .06))] * 5)
for y0, y1, r in ((-.12, .10, .021), (.36, .50, .043)): m = 40; b.tube('wrap', [(cos(a) * r, y0 + (y1 - y0) * j / m, sin(a) * r) for j in range(m + 1) for a in [j / m * 11 * 2 * pi]], .0058, 5, [C4((.42, .14, .05))] * (m + 1))
[feather(b, (cos(a) * .04, .40, sin(a) * .04), (cos(a) * .5, -1, sin(a) * .5), Q(.14, .2), c) for a, c in ((.3, (.6, .06, .02)), (1.5, (.08, .07, .07)), (3.0, (.62, .28, .05)), (4.4, (.5, .05, .02)))]; b.done('w_spike')
b = M(); n = 26; rows, cols, us = [], [], []
for i in range(n + 1):
    t = i / n; a = t * 1.55; y = .12 + .62 * sin(a) / 1.0; z = -.30 * (1 - cos(a)) * 1.15 + .035; tx = np.array((0, cos(a), -.55 * sin(a))); tx /= np.linalg.norm(tx); nm = np.array((0, tx[2], -tx[1])); w = .050 * (1 - t ** 1.7) ** .75 + .001; q = .017 * (1 - t ** 1.5) ** .8 + .0008; o = np.array((0, y, z)); c = np.array((.055, .085, .085)) * (1 - t) + np.array((.42, .44, .36)) * t; r_ = []; cc = []
    for u, k, s in ((1, 0, 2.6), (.6, .5, 1.6), (0, 1, 1), (-.6, .8, .8), (-1, 0, .7), (-.6, -.8, .8), (0, -1, 1), (.6, -.5, 1.6)): r_.append(tuple(o + nm * w * u + np.array((1, 0, 0)) * q * k)); cc.append(C4(tuple(c), s * Q(.93, 1.05)))
    rows.append(r_); cols.append(cc); us.append([(k / 8, t * 2) for k in range(8)])
b.loft('steel', rows, cols, us); wrapped(b, -.12, .105, .0165, (.06, .20, .20), 15); b.loft('gilt', [[(cos(g) * a_, y, sin(g) * a_ * 1.7 + .015) for g in circ(12)] for y, a_ in ((.09, .016), (.105, .029), (.14, .033), (.16, .026))], [[O1] * 12] * 4)
V = [(s * .004, .15 + .30 * t, .075 + .085 * sin(pi * min(1, t * 1.15)) * v) for t in np.linspace(0, 1, 9) for v in (0, 1) for s in (1,)]; b.add('wrap', V, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(8)], [(0, 0)] * 18, [C4((.55, .10, .02) if i % 2 == 0 else (.80, .42, .06)) for i in range(18)], False); b.tube('gilt', [(0, -.12, 0), (0, -.14, 0), (0, -.155, 0)], [.018, .024, .010], 9, [O1] * 3); b.done('w_talon')
# ---- and three from the open sea: a beak, a tooth like glass, a finger ----
BK = np.array((.030, .024, .022)); PA = np.array((.74, .73, .70))
def beak(b, y0, s, k, L, w0, n=22):
    """One half of a squid's beak: thick at the root, hooked at the point, hollow side in."""
    rows, cols, us = [], [], []
    for i in range(n + 1):
        t = i / n; z = s * (.02 + L * (t - .10 * t * t)); y = y0 + .10 * sin(t * 2.2) * k - .27 * t ** 2.6 * k; w = w0 * (1 - t ** 1.9) ** .8 + .001; q = .040 * (1 - t ** 1.7) ** .85 + .0008; j = 1 + .05 * (i % 3 == 0); c = BK * (1.5 - t) + np.array((.16, .075, .030)) * max(0, .55 - t)
        rows.append([(q * x * j, y + w * v * j, z) for x, v in ((0, 1), (.7, .72), (1, .1), (.62, -.55), (.12, -.95), (-.12, -.95), (-.62, -.55), (-1, .1), (-.7, .72))]); cols.append([C4(tuple(c), Q(.8, 1.25)) for _ in range(9)]); us.append([(v / 9, t * 3) for v in range(9)])
    b.loft('lacq', rows, cols, us)
b = M(); beak(b, .74, 1, 1, .40, .105); beak(b, .70, -1, .55, .20, .070, 14)
b.loft('wrap', [[(cos(g) * a, y, sin(g) * a * 1.5) for g in circ(16)] for y, a in ((.56, .024), (.60, .044), (.68, .056), (.76, .056), (.83, .042), (.86, .020))], [[C4((.16, .035, .040), Q(.7, 1.3)) for _ in range(16)] for _ in range(6)])
P = [(cos(a) * (.026 + .010 * sin(a * .5)), .10 + .44 * a / 22, sin(a) * (.026 + .010 * sin(a * .5))) for a in np.linspace(0, 22, 90)]; b.tube('wrap', P, [.013 * (.35 + .65 * i / 89) for i in range(90)], 8, [C4((.15, .030, .038), .8 + .4 * (i % 4 == 0)) for i in range(90)])
for i in range(6, 90, 3): p = np.array(P[i]); d = np.array((p[0], 0, p[2])); d /= np.linalg.norm(d); r = .013 * (.35 + .65 * i / 89); b.tube('bone', [tuple(p + d * r * .7), tuple(p + d * r * 1.35)], [r * .62, r * .50], 7, [C4((.60, .42, .36))] * 2)
wrapped(b, -.52, .14, .0185, (.10, .09, .085), 24); b.tube('haft', [(0, .12, 0), (0, .40, 0), (0, .84, 0)], [.019, .021, .023], 10, [C4((.10, .06, .035))] * 3); b.done('w_beak')
b = M(); n = 30; rows, cols, us = [], [], []
for i in range(n + 1):
    t = i / n; y = .12 + .92 * t; z = .11 * t * t; w = .030 * (1 - t ** 1.8) ** .8 + .0007; q = .015 * (1 - t ** 1.6) ** .85 + .0005; c = np.array((.30, .13, .035)) * max(0, 1 - t * 2.4) + np.array((.62, .72, .66)) * (.55 + .45 * t); rows.append([(q * cos(g), y, z + w * sin(g)) for g in circ(10)]); cols.append([C4(tuple(c), 1 + .18 * (k % 2)) for k in range(10)]); us.append([(k / 10, t * 2) for k in range(10)])
b.loft('lacq', rows, cols, us); b.loft('wrap', [[(cos(g) * a * (1 + .18 * sin(g * 5)), y, sin(g) * a * 1.6) for g in circ(20)] for y, a in ((.08, .018), (.105, .034), (.145, .037), (.185, .027), (.20, .016))], [[C4((.055, .028, .035), Q(.7, 1.4)) for _ in range(20)] for _ in range(5)])
for s in (-1, 1): b.tube('lacq', [(0, .13, s * .045), (0, .19, s * .080), (0, .28, s * .088)], [.010, .008, .0008], 7, [C4((.55, .62, .55))] * 3)
wrapped(b, -.13, .10, .0165, (.085, .045, .05), 16); b.tube('tide', [(0, -.128, 0), (0, -.140, 0), (0, -.160, 0), (0, -.182, 0), (0, -.196, 0)], [.006, .021, .027, .021, .004], 12, [C4((1.6, .72, .16))] * 5); b.done('w_fang')
b = M(); J = [(0, .30, 0), (0, .62, .012), (0, .92, .0), (0, 1.16, -.035)]
for i in range(3):
    a, c = np.array(J[i]), np.array(J[i + 1]); r = (.036, .031, .026)[i]; b.tube('bone', [tuple(a + (c - a) * t) for t in np.linspace(-.04, 1.02, 9)], [r * k for k in (1.05, 1.22, .98, .80, .76, .80, .98, 1.18, .95)], 12, [C4(tuple(PA * (1 if k in (3, 4, 5) else .82) - np.array((0, .05, .03)) * (k in (1, 7))), Q(.92, 1.05)) for k in range(9)])
b.tube('bone', [(0, 1.15, -.034), (0, 1.22, -.040), (0, 1.27, -.040)], [.027, .023, .008], 12, [C4(tuple(PA))] * 3); rows = [[(x * w, y, -.040 + z0 + .012 * (1 - x * x) * (1 - t) + .008) for x in (-1, -.5, 0, .5, 1)] for t, y, w, z0 in ((0, 1.17, .019, .012), (.3, 1.24, .020, .014), (.6, 1.34, .016, .008), (.85, 1.42, .009, -.006), (1, 1.47, .001, -.018))]
b.loft('lacq', [r + [(x, y, z - .004) for x, y, z in r[::-1]] for r in rows], [[C4((.22, .17, .12), 1.4 - .25 * i)] * 10 for i in range(5)]); b.tube('haft', [(0, y, 0) for y in (-.80, -.4, 0, .22, .34)], [.017, .019, .0195, .021, .027], 10, [C4((.12, .11, .105))] * 5)
for y0, y1, r in ((-.12, .10, .021), (.22, .36, .034)): m = 150; b.tube('wrap', [(cos(a) * r, y0 + (y1 - y0) * j / m, sin(a) * r) for j in range(m + 1) for a in [j / m * 11 * 2 * pi]], .0056, 5, [C4((.33, .32, .30))] * (m + 1))
b.done('w_finger')
bl.save(sys.argv[1] + '/saur.blend')
