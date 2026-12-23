"""Things for 1.3, the home island: a sea monster's bones over the path, a tavern made from a hull turned upside down, lamps on strings, trophy stakes and a board for posters.
References: whale skeleton mounts, mosasaur skulls, and the upturned-boat houses of Equihen Plage and Holy Island.
usage: gen_town.py <blend dir>   then  web_pack.py town.json town.blend ao:levi ao:tavern"""
import sys, math, numpy as np, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_wild.py')).read(); exec(src[:src.index('# ---- blades. Edge toward')])
sl.seed(1313); IR = (.50, .46, .44, 1); W1 = (1, 1, 1, 1); ss_ = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); sin, cos = math.sin, math.cos
def lamp(b, x, y, z, drop=.35, s=1.0):   # a ship's lantern on a short cord; (x, y, z) is where the cord is tied
    b.tube('rope', [(x, y, z), (x, y - drop, z)], .012, 4, [(.8, .75, .7, 1)] * 2); y -= drop; q = .085 * s; h = .24 * s
    b.tube('iron2', [(x, y + .02, z), (x, y - .03 * s, z), (x, y - .075 * s, z)], [.02 * s, .05 * s, .125 * s], 8, [IR] * 3); b.tube('pane', [(x, y - .08 * s, z), (x, y - .08 * s - h * .5, z), (x, y - .08 * s - h, z)], [q * .85, q, q * .8], 8, [(1, .95, .85, 1)] * 3)
    for i in range(4): a = i * pi / 2 + .4; c, k = cos(a) * q * 1.12, sin(a) * q * 1.12; b.tube('iron2', [(x + c, y - .07 * s, z + k), (x + c, y - .09 * s - h, z + k)], .009 * s, 4, [IR] * 2)
    b.tube('iron2', [(x, y - .08 * s - h, z), (x, y - .13 * s - h, z)], [.11 * s, .07 * s], 8, [IR] * 2)
# ---- the leviathan: 46 m of it, jaws at -z, tail going under the ground at +z ----
def spine(z): return 8.3 * ss_(24, 5, z) * (1 - .16 * ss_(-2, -17, z)) - .9 * ss_(12, 24, z)
def levi():
    b = M(); bone = lambda k, j=0: (*[min(1.1, c * k * (1 + j)) for c in (1.0, .97, .90)], 1); zs = np.linspace(-17.5, 23.5, 37)
    for i, z in enumerate(zs):   # one vertebra: a waisted drum, a blade on top and a wing to either side
        y = spine(z); s = .30 + .70 * ss_(24, 4, z); dy = (spine(z + .3) - spine(z - .3)) / .6; d = np.array((0, dy, 1.)); d /= np.linalg.norm(d); c = np.array((U(-.05, .05), y, z)); L = 1.02 * s ** .4; k = U(.84, 1.02)
        b.tube('bone', [tuple(c + d * L * t) for t in (-.44, -.36, -.12, .12, .36, .44)], [.40 * s, .46 * s, .34 * s, .34 * s, .46 * s, .40 * s], 10, [bone(k * q) for q in (.62, .95, 1, 1, .95, .62)])
        if z < 17:
            h = (1.05 + .55 * math.exp(-((z + 2) / 7) ** 2)) * s * (.45 if i in (9, 21) else 1); n = np.array((0, 1., -dy * .6 + .35)); n /= np.linalg.norm(n); b.tube('bone', [tuple(c + n * .28 * s), tuple(c + n * (.3 * s + h * .5)), tuple(c + n * (.3 * s + h))], [.20 * s, .12 * s, .085 * s], 7, [bone(k), bone(k), bone(k * 1.05)])
            for q in (-1, 1): b.tube('bone', [tuple(c + (q * .3 * s, .05, 0)), tuple(c + (q * .75 * s, .10, .06)), tuple(c + (q * (1.0 + .2 * s) * s, .02, .16))], [.15 * s, .10 * s, .05 * s], 6, [bone(k)] * 3)
    pairs = np.linspace(-14.3, 14.5, 12)
    for i, z in enumerate(pairs):
        H = spine(z) - .1; w = (4.5 - 1.5 * ss_(2, 16, z) - .9 * ss_(-9, -16, z))
        for q in (-1, 1):
            snap = {(3, 1): .52, (8, -1): .60, (10, 1): .42}.get((i, q), 1); P, R_, C = [], [], []; jz = U(-.25, .25); jw = U(.94, 1.06); k = U(.84, 1.03); cy = H * .44; ah = H - cy; n = 22; lean = U(.6, 1.3)
            for j in range(n + 1):
                t = j / n * snap; a = t * 1.32 * pi / 1.32 * .74; a = min(a, 2.33); x = w * jw * sin(a) ** .86; y = cy + ah * cos(a) if a < pi / 2 else cy + (H * .44 + 2.6) * cos(a) * 1.45; P.append((q * (x + .22), y, z + jz * t + lean * t * t)); r = .235 * (1 - .10 * t) * (1 + .25 * math.exp(-(t * 9) ** 2)); R_.append(r * (.55 if snap < 1 and j == n else 1)); C.append(bone(k * (.93 + .07 * sin(j * 2.1 + i)) * (1 - .30 * ss_(1.6, .2, y))))
            b.tube('bone', P, R_, 8, C)
    # fallen ends of the snapped ones, half in the grass
    for x, z, a in ((5.6, -5.0, .5), (-5.9, 5.6, 2.2), (4.7, 10.8, 1.1)): d = np.array((cos(a), 0, sin(a))); b.tube('bone', [tuple(np.array((x, .10 + .30 * sin(t * pi), z)) + d * (t - .5) * 2.8) for t in np.linspace(0, 1, 8)], [.10, .17, .2, .2, .2, .19, .17, .12], 7, [bone(.85)] * 8)
    # skull. Its roof is a loft with the eyes and nostrils pressed into it, the jaw below is two long bars you can walk between
    n, m = 40, 40; rows, cols = [], []; Y0 = 4.25
    for i in range(m + 1):
        t = i / m; z = -17.2 - 10.6 * t; w = ip(t, [(0, 1.0), (.06, 1.9), (.16, 2.75), (.30, 2.70), (.45, 2.05), (.70, 1.50), (.88, 1.18), (.96, .80), (1, .22)], 1); h = ip(t, [(0, .8), (.06, 1.35), (.18, 1.95), (.32, 1.95), (.50, 1.25), (.75, .95), (.92, .72), (1, .22)], 1); y = Y0 + .55 * t + .35 * sin(t * pi); r, c = [], []
        for j in range(n):
            a = 2 * pi * j / n; X, Y = cos(a), sin(a); X = math.copysign(abs(X) ** .8, X); e = 0
            if Y < 0: Y *= .32
            for ez, ea, er, ew, dep in ((.225, .62, .070, .42, .62), (.42, .52, .050, .30, .32), (.90, 1.12, .035, .30, .40)):
                for sd in (0, 1): A = ea if sd == 0 else pi - ea; g = ((t - ez) / er) ** 2 + ((a - A) / ew) ** 2; e = max(e, dep * ss_(1.25, .55, g))
            crest = 1 + .10 * math.exp(-((a - pi / 2) / .22) ** 2) * ss_(.9, .5, t); r.append((w * X * (1 - e), y + h * Y * crest * (1 - e * .8), z)); k = .96 * (1 - 1.35 * e) + U(-.03, .03); k *= .55 if Y < -.05 else 1; c.append(bone(max(.05, k)))
        rows.append(r); cols.append(c)
    b.loft('bone', rows, cols); b.loft('bone', [[tuple(np.mean(rows[0], 0))] * n, rows[0]], [[bone(.3)] * n] * 2); b.loft('bone', [rows[-1], [tuple(np.mean(rows[-1], 0))] * n], [cols[-1]] * 2)
    for q in (-1, 1):   # brow
        b.tube('bone', [(q * 1.25, 6.30, -18.2), (q * 1.85, 6.15, -19.1), (q * 2.05, 5.85, -20.3), (q * 1.80, 5.45, -21.6), (q * 1.35, 5.35, -22.8)], [.12, .24, .27, .20, .08], 8, [bone(1.0)] * 5)
        b.tube('bone', [(q * 2.45, 4.55, -18.6), (q * 2.75, 3.4, -18.4), (q * 2.85, 1.9, -18.8), (q * 2.80, .65, -19.8), (q * 2.60, .20, -21.6), (q * 2.20, .10, -24.2), (q * 1.70, .02, -26.8), (q * 1.05, -.12, -28.8), (q * .30, -.30, -29.6)], [.30, .34, .42, .50, .46, .38, .33, .30, .22], 9, [bone(k) for k in (.9, .95, 1, .95, .85, .85, .85, .8, .7)])
        def tooth(p, L, r, up, back): p = np.array(p); b.tube('bone', [tuple(p - (0, up * .12, 0)), tuple(p + (0, up * L * .5, back * L * .10)), tuple(p + (0, up * L, back * L * .30))], [r, r * .72, r * .06], 7, [(.86, .80, .66, 1), (1.05, 1.0, .88, 1), (1.1, 1.08, 1.0, 1)])
        for i in range(12):
            t = .40 + .56 * i / 11; j = int(t * m); x = rows[j][0][0] * .90; L = (.95 if i in (2, 6, 9) else .66) * U(.85, 1.1)
            if (i, q) != (7, 1): tooth((q * x, rows[j][0][1] - .10, rows[j][0][2]), L, .135, -1, 1)
        for i in range(8):
            if (i, q) in ((3, -1), (6, 1)): continue
            t = i / 7; tooth((q * (2.45 - 1.0 * t ** 1.5), .32 - .16 * t, -21.4 - 6.0 * t), U(.55, .85), .125, 1, 1)
    # lamps that somebody hung in there, and a rag of net
    for z, x in ((-11.7, .0), (-3.8, .25), (4.0, -.2), (11.8, .1)): lamp(b, x, spine(z) - .35, z, 1.5 if z < 9 else .8, 1.7)
    lamp(b, 0, 4.4, -22.6, .55, 1.7); b.done('levi')
levi()
# ---- the tavern: 13 m of old hull, keel to the sky, open at the stern (+z) with a porch in front ----
Zb, Zs, BASE, KEEL = -7.2, 5.4, 1.15, 5.35
def hw(z): t = (Zs - z) / (Zs - Zb); return 3.75 * (1 - .10 * (1 - t) ** 2) * (1 - ss_(.42, 1.03, t) ** 1.35) + .06
def sec(z, s):   # s 0 at the wall, 1 at the keel
    a = s * pi / 2; w = hw(z); t = (Zs - z) / (Zs - Zb); return (w * cos(a) ** .72 if s < .999 else 0., BASE - .30 * ss_(.55, 1, t) + (KEEL - BASE + .30 * t) * sin(a) ** 1.10)
def tavern():
    S = Soup(); N = 14; Zn = np.linspace(Zs, Zb, 15); st = np.linspace(0, .985, N + 1); PAINT = {1: (.20, .50, .46), 2: (.20, .50, .46), 4: (.72, .22, .13)}
    for q in (-1, 1):
        for i in range(N):
            for a, zb in ((0, 5), (5, 10), (10, 14)):
                g = shade(.62, 1.0); g = [x * y for x, y in zip(g[:3], PAINT.get(i, (1, 1, 1)))] + [1] if i in PAINT else g; ua = U(0, 1)
                if (i, a, q) in ((6, 5, 1), (9, 0, -1)): g = [1.35, 1.2, .95, 1]   # new boards over old holes
                for k in range(a, zb):
                    z0, z1 = Zn[k] - (.012 if k == a else 0), Zn[k + 1]; P = []
                    for z, s, o in ((z0, st[i], .055), (z1, st[i], .055), (z1, st[i + 1], .0), (z0, st[i + 1], .0)): x, y = sec(z, s); m = math.hypot(x, max(0, y - BASE) * .8) + .01; P.append((q * (x + o * x / m), y + o * .5, z))
                    S.quad(P, [(ua + (Zs - z0) / 4, i * .13), (ua + (Zs - z1) / 4, i * .13), (ua + (Zs - z1) / 4, i * .13 + .11), (ua + (Zs - z0) / 4, i * .13 + .11)], g)
                    S.quad([P[0], P[1], (P[1][0] * .985, P[1][1] - .01, P[1][2]), (P[0][0] * .985, P[0][1] - .01, P[0][2])], [(0, 0), (.2, 0), (.2, .02), (0, .02)], [.3, .28, .26, 1])
    beam(S, (0, KEEL + .22, Zs + .25), (0, KEEL + .50, Zb + .6), .20, .42); beam(S, (0, KEEL + .5, Zb + .75), (0, 3.3, Zb - .25), .20, .42); beam(S, (0, 3.5, Zb - .2), (0, -.3, Zb - .05), .20, .40)
    # low wall under the gunwale, posts, wale
    for q in (-1, 1):
        for k in range(14):
            z0, z1 = Zn[k], Zn[k + 1]; a, c = sec(z0, 0), sec(z1, 0); beam(S, (q * a[0], a[1], z0), (q * c[0], c[1], z1), .17, .22, shade(.5, .7))
            for y in (.10, .38, .66, .94): beam(S, (q * a[0] * .985, y, z0), (q * c[0] * .985, y, z1), .06, .27)
        for k in range(0, 14, 2): z = Zn[k]; x = sec(z, 0)[0]; beam(S, (q * x, -1.3, z), (q * x, 1.2, z), .22, .22, shade(.5, .75))
    for k in range(1, 13, 2):   # the ribs of the ship, seen from inside
        z = Zn[k]; 
        for q in (-1, 1):
            Q = [(q * sec(z, s)[0] * .955, sec(z, s)[1] - .06, z) for s in np.linspace(0, .97, 7)]
            for a, c in zip(Q, Q[1:]): beam(S, a, c, .15, .13, shade(.45, .62), (0, 0, 1))
        if k in (3, 7): x = sec(z, .42)[0]; y = sec(z, .42)[1]; beam(S, (-x, y, z), (x, y, z), .16, .18, shade(.5, .7))
    # floor and porch
    for i in range(33): x = -3.9 + i * .244; e = [z for z in Zn if hw(z) > abs(x) - .05]; z1 = min(e) if e else Zs; S.box(T((x, .06 + U(-.006, .006), (Zs + z1) / 2)), .236, .08, Zs - z1) if e else None
    for i in range(33): x = -3.9 + i * .244; L = 3.6 + U(-.08, .08); S.box(T((x, .04 + U(-.008, .008), Zs + L / 2)), .236, .08, L)
    for x in (-3.7, 0, 3.7): beam(S, (x, -.12, Zs), (x, -.12, Zs + 3.5), .2, .24)
    for x in (-3.6, -1.2, 1.2, 3.6): beam(S, (x, -1.6, Zs + 3.35), (x, .0, Zs + 3.35), .2, .2)
    # stern boards: closed above the lintel, with a round window
    for i in range(29):
        x = -3.5 + i * .25; top = BASE
        for s in np.linspace(0, .985, 60):
            if sec(Zs, s)[0] >= abs(x) + .06: top = sec(Zs, s)[1]
        if top < 2.55: 
            if abs(x) > 2.55: beam(S, (x, 0, Zs - .05), (x, top, Zs - .05), .24, .06, None, (0, 0, 1))
            continue
        lo = 2.45 if abs(x) < 2.55 else 0.
        if abs(x) < .56: h = math.sqrt(max(0, .56 ** 2 - x * x)) ; beam(S, (x, lo, Zs - .05), (x, 3.62 - h, Zs - .05), .24, .06, None, (0, 0, 1)); beam(S, (x, 3.62 + h, Zs - .05), (x, top, Zs - .05), .24, .06, None, (0, 0, 1))
        else: beam(S, (x, lo, Zs - .05), (x, top, Zs - .05), .24, .06, None, (0, 0, 1))
    beam(S, (-2.8, 2.42, Zs + .02), (2.8, 2.42, Zs + .02), .24, .2, shade(.45, .6))
    for q in (-1, 1): beam(S, (q * 2.6, -.2, Zs + .02), (q * 2.6, 2.4, Zs + .02), .22, .22, shade(.45, .6)); beam(S, (q * 2.6, 1.7, Zs + .02), (q * 1.95, 2.36, Zs + .02), .14, .14, shade(.45, .6))
    for i in range(12): a, c = i / 12 * 2 * pi, (i + 1) / 12 * 2 * pi; beam(S, (cos(a) * .58, 3.62 + sin(a) * .58, Zs), (cos(c) * .58, 3.62 + sin(c) * .58, Zs), .10, .12, shade(.42, .55), (0, 0, 1))
    # the bar
    for i in range(10): S.box(T((-2.0 + i * .445, .56, -1.95)), .43, 1.0, .06)
    beam(S, (-2.45, 1.10, -2.12), (2.45, 1.10, -2.12), .62, .09, [1.15, .92, .70, 1]); beam(S, (-2.35, .14, -1.86), (2.35, .14, -1.86), .10, .10, shade(.5, .6))
    for y in (1.35, 1.95, 2.55): beam(S, (-1.75, y, -4.62), (1.75, y, -4.62), .30, .05)
    for x in (-1.75, 1.75): beam(S, (x, .1, -4.62), (x, 2.9, -4.62), .10, .30, None, (0, 0, 1))
    beam(S, (0, .1, -4.8), (0, 2.9, -4.8), .08, 3.5, shade(.4, .5), (0, 0, 1))
    # tables made from cable drums and barrels, with stools
    TB = [(-1.9, 1.0), (1.95, 2.2), (-2.2, 7.4), (2.1, 7.2)]; SEAT = []
    for x, z in TB:
        for i in range(6): d = -.46 + i * .184; S.box(T((x, .80, z + d)) @ Ry(pi / 2), .178, .05, 2 * math.sqrt(.58 ** 2 - d * d))
        for i in range(8): a = i * pi / 4; beam(S, (x + cos(a) * .19, .08, z + sin(a) * .19), (x + cos(a) * .19, .78, z + sin(a) * .19), .15, .05, None, (cos(a), 0, sin(a)))
        for i in range(3): a = i * 2.09 + x; X, Z = x + cos(a) * 1.02, z + sin(a) * 1.02; SEAT.append((round(X, 2), round(Z, 2))); S.box(T((X, .47, Z)) @ Ry(a), .36, .06, .36); [beam(S, (X + u * .13, .08, Z + v * .13), (X + u * .10, .45, Z + v * .10), .05, .05) for u in (-1, 1) for v in (-1, 1)]
    print('seats', SEAT); S.out('t', 'dry')
    b = M()   # everything turned
    def cask(x, y, z, r, L, ax): d = np.array(ax, float); c = np.array((x, y, z)); b.tube('dry', [tuple(c + d * L * t) for t in (-.5, -.3, 0, .3, .5)], [r * .84, r * .96, r, r * .96, r * .84], 14, [(.62, .46, .34, 1)] * 5); [b.tube('iron2', [tuple(c + d * L * (t + e)) for e in (-.035, .035)], [r * k, r * k], 14, [IR] * 2) for t, k in ((-.36, .97), (.36, .97), (-.14, 1.015), (.14, 1.015))]
    for i, (x, y) in enumerate(((-2.55, .48), (-2.55, 1.28), (2.5, .48), (2.5, 1.28))): cask(x, y, -3.35, .38, .92, (0, 0, 1)); b.tube('gilt', [(x, y - .16, -2.90), (x, y - .16, -2.76), (x, y - .24, -2.74)], .022, 6, [W1] * 3)
    cask(3.35, .47, Zs + .7, .34, .84, (0, 1, 0)); cask(-3.4, .47, Zs + 2.7, .34, .84, (0, 1, 0))
    G_ = [(.05, .30, .12, 1), (.45, .20, .05, 1), (.10, .16, .30, 1), (.40, .05, .05, 1), (.5, .45, .30, 1)]
    for y in (1.375, 1.975, 2.575):
        x = -1.55
        while x < 1.6: h = U(.24, .38); r = U(.045, .065); c = G_[int(U(0, 4.99))]; b.tube('lacq', [(x, y, -4.55), (x, y + h * .55, -4.55), (x, y + h * .70, -4.55), (x, y + h, -4.55)], [r, r, r * .38, r * .34], 8, [c] * 4); x += U(.14, .30)
    for x, y, z in [(tx + dx, .825, tz + dz) for tx, tz in TB for dx, dz in ((.22, .18), (-.25, -.05), (.02, -.30))] + [(-1.2, 1.145, -2.0), (.4, 1.145, -2.1), (1.5, 1.145, -1.98)]:   # tankards
        b.tube('iron2', [(x, y, z), (x, y + .15, z)], [.055, .048], 10, [(1.1, 1.05, 1.0, 1)] * 2); b.tube('iron2', [(x + .05, y + .13, z), (x + .105, y + .115, z), (x + .105, y + .05, z), (x + .05, y + .035, z)], .009, 5, [(1.1, 1.05, 1.0, 1)] * 4)
    for z, d in ((3.3, .55), (.2, .55), (-3.0, .5)): lamp(b, 0, 4.7, z, 1.6, 1.5)
    for q in (-1, 1): lamp(b, q * 2.15, 2.36, Zs + .25, .12, 1.25)
    b.tube('iron2', [(1.75, 3.0, -4.9), (1.75, 5.7, -4.9), (1.75, 6.1, -4.9)], .13, 10, [IR] * 3); b.tube('iron2', [(1.75, 6.15, -4.9), (1.75, 6.35, -4.9)], [.26, .03], 10, [IR] * 2)
    # porch: masts with lamps strung between them and back to the keel
    for q in (-1, 1): b.tube('dry', [(q * 3.75, -1.5, Zs + 3.4), (q * 3.7, 1.5, Zs + 3.42), (q * 3.72, 3.9, Zs + 3.4)], [.10, .09, .07], 8, [(.7, .62, .55, 1)] * 3)
    A, B_, K = np.array((-3.72, 3.8, Zs + 3.4)), np.array((3.72, 3.8, Zs + 3.4)), np.array((0, KEEL + .3, Zs + .2))
    for p, q, sag, k in ((A, B_, .55, 4), (A, K, .45, 2), (B_, K, .45, 2)):
        F = lambda t: tuple(p + (q - p) * t - np.array((0, sag * sin(pi * t), 0))); b.tube('rope', [F(t) for t in np.linspace(0, 1, 9)], .016, 5, [(.75, .7, .65, 1)] * 9)
        for i in range(k): lamp(b, *F((i + 1) / (k + 1)), .05, .95)
    b.done('t2'); sl.parts.append(bpy.data.objects['t2'])
def joined(name, build): build(); o = bl.join(name, list(sl.parts)); sl.parts.clear(); o.name = o.data.name = name; print(name, len(o.data.polygons), [m.name for m in o.data.materials])
joined('tavern', tavern)
# ---- lamps and rags on strings round the fire. Posts in metres from the fire ----
POST = [(-5.2, -8.2), (5.4, -7.6), (11.2, 3.4), (4.2, 10.4), (-7.4, 9.0), (-12.6, 1.4)]
def strings():
    b = M(); top = [np.array((x, 4.3 + U(-.2, .3), z)) for x, z in POST]; F = [(.55, .06, .04), (.72, .60, .42), (.05, .22, .24), (.70, .36, .06), (.10, .10, .13)]
    for (x, z), t in zip(POST, top): b.tube('dry', [(x + U(-.1, .1), -2.2, z), (x, 2, z), tuple(t + (0, .12, 0))], [.11, .095, .07], 8, [(.72, .64, .56, 1)] * 3)
    E = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (0, 3), (5, 2)]
    for n, (i, j) in enumerate(E):
        p, q = top[i], top[j]; L = np.linalg.norm(q - p); sag = .055 * L; G = lambda t: p + (q - p) * t - np.array((0, sag * 4 * t * (1 - t), 0)); b.tube('rope', [tuple(G(t)) for t in np.linspace(0, 1, 12)], .014, 5, [(.75, .7, .65, 1)] * 12); k = int(L / .42); d = (q - p) / L
        for m in range(1, k):
            t = m / k; c = G(t)
            if m % 7 == 4: lamp(b, *c, .04, .95); continue
            f = F[(m * 3 + n) % 5]; w = .13; h = U(.26, .34); sw = U(-.05, .05); sd = np.array((-d[2], 0, d[0])) * sw; V = [tuple(c - d * w), tuple(c + d * w), tuple(c + sd - np.array((0, h, 0)))]; b.add('rugcloth', V, [[0, 1, 2]], [(0, 0), (1, 0), (.5, 1)], [(*f, 1), (*f, 1), (f[0] * .8, f[1] * .8, f[2] * .8, 1)], False)
    b.done('strings')
strings()
# ---- a stake for a trophy, and the board where faces go up ----
def stake():
    b = M(); b.tube('dry', [(0, -.9, 0), (.02, .8, 0), (0, 1.62, 0)], [.075, .07, .055], 8, [(.62, .54, .47, 1)] * 3); b.tube('rope', [(0, y, 0) for y in np.linspace(1.18, 1.36, 5)], [.072, .082, .078, .083, .07], 8, [(.8, .74, .66, 1)] * 5)
    for i in range(6): a = i * 1.047 + U(-.2, .2); r = .30 + U(0, .05); s = U(.11, .17); b.tube('stone', [(cos(a) * r, -.10, sin(a) * r), (cos(a) * r, s * .35, sin(a) * r), (cos(a) * r, s * .9, sin(a) * r)], [s, s * 1.05, s * .5], 6, [W1] * 3)
    b.done('stake')
stake()
def board():
    S = Soup()
    for q in (-1, 1): beam(S, (q * 1.15, -1.0, 0), (q * 1.15, 2.55, 0), .15, .15, shade(.5, .7)); beam(S, (q * 1.42, 2.45, .30), (0, 2.95, .12), .66, .06, None, (0, 1, 0))
    for i in range(6): S.box(T((0, .98 + i * .245, -.02 + U(-.006, .006))) @ Ry(pi / 2), .05, .236, 2.45)
    S.out('board', 'dry')
part('board', board)
for o in list(bpy.context.scene.objects): print(o.name, len(o.data.polygons), [m.name for m in o.data.materials])
bl.save(os.path.join(sys.argv[1], 'town.blend'))
