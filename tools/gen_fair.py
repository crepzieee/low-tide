"""Home, for people who are bored of it (1.7): a stone giant in the bay, an airship tied over the village, a cannon you climb into, a fighting pit, a shooting gallery and a fishing rod.
Looked at first: the Argonath and Easter Island quarries for the giant, the Moray Firth's drowned church stones for how sea wears a face, Montgolfier engravings and whaleboats for the airship, circus cannons for the gun.
usage: gen_fair.py <blend dir>   then  web_pack.py fair.json fair.blend ao:giant ao:airhull ao:pit ao:booth"""
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_magic.py')).read(); exec(src[:src.index('# ---- the tower. It leans')])
V = Vector; UPV = V((0, 1, 0)); ss2 = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
def curve(P, n):   # smooth line through points
    P = [V(p) for p in P]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; o = []
    for i in range(1, len(P) - 2):
        for k in range(n): t = k / n; a, b, c, d = P[i - 1:i + 3]; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(p) for p in o + [P[-2]]]
# ---- the Drowned King. He was here before the village and nobody remembers putting him up ----
ST = (.60, .63, .60)
def bonehand(b, C, A, F, rb, s, col, wrist):
    """A skeleton's fist round a bar: centre C, bar along A, knuckles toward F, bar radius rb."""
    C, A, F = V(C), V(A).normalized(), V(F).normalized(); F = (F - A * F.dot(A)).normalized(); S = A.cross(F); W = V(wrist)
    at_ = lambda g, off, r: C + A * off + (F * cos(g) + S * sin(g)) * r
    for i in range(4):
        off = (i - 1.5) * .92 * s; r = rb + .42 * s; J = [at_(g, off * (1 - .06 * k), r) for k, g in enumerate((-2.2, -.95, .25, 1.35, 2.2))]
        for k in range(4):
            p, q = J[k], J[k + 1]; w = [.44, .40, .35, .28][k] * s; b.tube('stone', [tuple(p.lerp(q, t)) for t in (0, .14, .5, .86, 1)], [w * 1.12, w * 1.05, w * .72, w * .95, w * .9], 8, [C4(col, U(.9, 1.1))] * 5)
        b.tube('stone', [tuple(W.lerp(J[0], t)) for t in (0, .25, .6, 1)], [.40 * s, .30 * s, .28 * s, .44 * s], 7, [C4(col)] * 4)
    J = [W, at_(-1.7, -2.3 * s, rb + .9 * s), at_(-.2, -2.35 * s, rb + .55 * s), at_(1.2, -1.9 * s, rb + .45 * s)]; [b.tube('stone', [tuple(J[k].lerp(J[k + 1], t)) for t in (0, .15, .5, .85, 1)], [.48 * s, .44 * s, .32 * s, .42 * s, .40 * s], 8, [C4(col)] * 5) for k in range(3)]
    b.tube('stone', [tuple(W + A * k) for k in (-1.1 * s, -.5 * s, .5 * s, 1.1 * s)], [.45 * s, .68 * s, .68 * s, .45 * s], 9, [C4(col)] * 4)
def giant():
    b = M(); N = 104; G = circ(N)[::-1]; wet = lambda y: lerp(.55, 1, ss2(-1, 5, y))
    prof = [(-16, 11.6, 10.4), (-9, 10.9, 9.6), (-3, 10.2, 8.8), (2, 9.5, 8.0), (8, 8.8, 7.0), (14, 8.0, 6.1), (19, 7.2, 5.3), (22.5, 6.7, 4.9), (25.5, 6.9, 4.9), (28.5, 7.4, 4.9), (31, 7.6, 4.7), (32.8, 6.6, 4.3), (34.2, 4.9, 3.7), (35.2, 3.4, 3.1)]
    ys = np.linspace(-16, 35.2, 58); rows, cols, us = [], [], []
    for y in ys:
        rx = np.interp(y, [p[0] for p in prof], [p[1] for p in prof]); rz = np.interp(y, [p[0] for p in prof], [p[2] for p in prof]); f = .115 * ss2(27, 8, y) + .02; row, c = [], []
        for g in G:
            fo = sin(g * 11 + sin(g * 3 + y * .05) * 1.4 + y * .03); fo = math.copysign(abs(fo) ** .7, fo); w = 1 + f * fo * .62 + .02 * sin(g * 5 - y * .3) + (.05 * ss2(1.2, .2, abs(((y + 60 - g * 1.3) % 9) - 4.5)) * -.35)
            # the belt pulls the cloth in, and the front falls open over a tabard
            belt = math.exp(-((y - 22.6) / .8) ** 2); w -= .045 * belt; row.append((cos(g) * rx * w, y + .25 * fo * ss2(-6, -16, y), sin(g) * rz * w)); c.append(C4(ST, (.72 + .34 * (fo * .5 + .5)) * wet(y) * U(.95, 1.05)))
        rows.append(row); cols.append(c); us.append([(g * 5, y) for g in G])
    b.loft('stone', rows, cols, us)
    b.tube('stone', [(cos(g) * 7.0, 22.4 + .3 * sin(g * 3), sin(g) * 5.15) for g in np.linspace(0, 2 * pi, 49)], .52, 8, [C4(ST, .8)] * 49); ell(b, (0, 22.3, 5.5), (1.35, 1.35, .7), tuple(v * .95 for v in ST), 16, 9, f=skull, mat='stone')
    for k in (-1, 1): b.tube('stone', curve([(k * .9, 22, 5.6), (k * 1.5, 18, 6.3), (k * 1.1, 14.5, 6.6), (k * 1.9, 11, 7.3)], 5), .38, 7, [C4(ST, .8)] * 16)
    # cloak over the shoulders, open at the front
    rows, cols = [], []
    for i in range(30):
        t = i / 29; y = lerp(35.4, -15.5, t ** 1.04); row, c = [], []; R1 = lerp(3.6, 10.6, ss2(0, .10, t)) + 3.4 * t; R2 = lerp(3.3, 6.3, ss2(0, .12, t)) + 5.2 * t; op = lerp(.95, .62, ss2(0, .25, t)) + .12 * sin(t * 9)
        for j in range(72):
            g = pi / 2 + op + (2 * pi - 2 * op) * j / 71; fo = sin(g * 13 + t * 2 + 1.2 * sin(g * 2)); w = 1 + .055 * fo * ss2(.05, .4, t); row.append((cos(g) * R1 * w, y + (.5 * fo + .9 * sin(j * 2.7)) * ss2(.9, 1, t), sin(g) * R2 * w)); c.append(C4(ST, (.62 + .30 * (fo * .5 + .5)) * wet(y)))
        rows.append(row[::-1]); cols.append(c[::-1])
    b.loft('stone', rows[::-1], cols[::-1], [[(j / 6, i) for j in range(72)] for i in range(30)], False)
    # hood: arches from the nape to a heavy rim, peaked, with a dark inside
    HC = V((0, 38.6, .2)); A0 = np.linspace(-.72, pi + .72, 37)
    def arch(z, r, ry, pk, dy=0): return [(cos(a) * r * (1 + .05 * sin(a * 7)), HC.y + dy + sin(a) * ry * (1 + pk * max(0, sin(a)) ** 10), HC.z + z - .9 * max(0, sin(a)) ** 3 * (z / 4 if z > 0 else 0)) for a in A0]
    H = [arch(-4.6, .5, .6, 0, -1.2), arch(-4.3, 2.3, 2.6, .05, -.7), arch(-3.2, 3.6, 4.1, .10, -.25), arch(-1.6, 4.25, 4.9, .16), arch(.4, 4.45, 5.2, .20), arch(2.4, 4.4, 5.3, .22), arch(3.9, 4.25, 5.35, .24, .1), arch(4.7, 4.2, 5.45, .25, .15), arch(5.0, 3.95, 5.2, .24, .15), arch(4.6, 3.6, 4.8, .20, .1), arch(2.8, 3.55, 4.6, .12), arch(0, 3.6, 4.5, .06), arch(-2.2, 3.0, 3.4, 0)]
    b.loft('stone', H, [[C4(ST, (.95 + .12 * sin(a * 7)) * (1 if i < 9 else .28)) for a in A0] for i in range(len(H))], [[(a * 3, i * 1.2) for a in A0] for i in range(len(H))], False)
    # what looks out of it
    BNc = (.80, .80, .72); rows, cols = [], []; n, m = 40, 30
    for i in range(m + 1):
        t = i / m; a = pi * t; row, c = [], []
        for g in circ(n)[::-1]:
            X, Z = cos(g), sin(g); y = cos(a); R_ = sin(a) ** .85; x = X * R_ * 2.55; z = Z * R_ * 2.75; e = 0; F = max(0, Z)
            if y < .1: x *= 1 - .24 * ss2(.1, -.75, y); 
            fx, fy = X * R_, y
            for ex, ey, ew, eh, dp in ((.43, -.04, .25, .23, 1.5), (-.43, -.04, .25, .23, 1.5), (0, -.36, .12, .19, .9), (.62, -.48, .22, .20, .5), (-.62, -.48, .22, .20, .5)): e += dp * F * ss2(1.25, .45, ((fx - ex) / ew) ** 2 + ((fy - ey) / eh) ** 2)
            z -= e; z += .45 * F * math.exp(-((fy - .20) / .09) ** 2) * ss2(.85, .5, abs(fx)); z += .25 * F * math.exp(-((fy + .28) / .10) ** 2) * math.exp(-((abs(fx) - .52) / .16) ** 2)
            row.append((x, 38.3 + y * 3.1, .9 + z)); c.append(C4(BNc, lerp(1, .22, min(1, e * .9))))
        rows.append(row); cols.append(c)
    b.loft('stone', rows[::-1], cols[::-1], [[(g * 2, i * .3) for g in circ(n)] for i in range(m + 1)])
    for i in range(11): g = (i - 5) * .20; [b.tube('stone', [(sin(g) * 1.35, y0, 1.0 + cos(g) * 2.15), (sin(g) * 1.33, y1, 1.0 + cos(g) * 2.2)], [.15, .12], 6, [C4(BNc, U(.8, 1.05))] * 2) for y0, y1 in ((36.35, 35.72), (35.0, 35.65))]
    b.loft('stone', [[(sin(g) * r * 1.0, y, .8 + cos(g) * r * 1.55) for g in np.linspace(-1.75, 1.75, 21)] for y, r in ((35.1, 1.35), (34.9, 1.62), (34.2, 1.58), (33.7, 1.2), (33.8, .9))], [[C4(BNc, .85)] * 21] * 5, None, False)
    for k in (-1, 1): b.tube('pane', [(k * 1.10, 38.2, 2.05), (k * 1.10, 38.2, 2.35), (k * 1.10, 38.2, 2.5)], [.42, .30, .02], 12, [(.10, 1.0, .80, 1)] * 3)
    # crown, green with sea, bent by something
    P = lambda g, r, y: (cos(g) * 4.55 * r, 42.0 + y + .55 * cos(g) - .25 * sin(g), -.1 + sin(g) * 4.15 * r); GC = (.34, .62, .50)
    b.loft('stone', [[P(g, r, y) for g in circ(60)[::-1]] for y, r in ((-.9, 1.0), (.5, 1.03), (.55, .95), (-.9, .92))], [[C4(GC, .9 + .2 * sin(g * 9))for g in circ(60)]] * 4)
    for i in range(12):
        if i in (4, 9): continue
        g = i * pi / 6; hgt = 3.1 if i % 2 == 0 else 1.9; [b.tube('stone', [P(g, 1.0, .3), P(g, 1.05, hgt * .5), P(g + .02, 1.12, hgt)], [.72, .40, .06], 6, [C4(GC, 1.05)] * 3)]; ell(b, P(g, 1.06, -.2), (.33, .33, .33), GC, 8, 6, mat='stone')
    # right arm down onto the sword, left arm up with the lamp
    def sleeve(Pts, r0, r1, n=16):
        C_ = curve(Pts, 6); m = len(C_); R_ = [lerp(r0, r1, (i / (m - 1)) ** 1.4) for i in range(m)]; b.tube('stone', C_, R_, n, [C4(ST, .78 + .28 * (sin(i * 1.7) * .5 + .5)) for i in range(m)]); e, d = V(C_[-1]), (V(C_[-1]) - V(C_[-2])).normalized(); b.tube('stone', [tuple(e), tuple(e + d * .25), tuple(e + d * .1), tuple(e - d * 2.2)], [r1, r1 * .97, r1 * .8, r1 * .5], n, [C4(ST, k) for k in (1, .9, .3, .12)]); return e, d
    # cloth hanging from the raised arm
    e, d = sleeve([(-6.0, 31.6, 0), (-9.6, 32.0, 1.4), (-12.2, 35.0, 3.0), (-13.0, 38.4, 4.0)], 2.9, 2.3)
    rows = []; TT = curve([(-7.0, 30.6, .3), (-9.8, 30.6, 1.4), (-12.2, 33.4, 3.0), (-13.1, 36.8, 4.0)], 6)
    for i, p in enumerate(TT): t = i / (len(TT) - 1); L = 9.5 * sin(pi * (.12 + .72 * t)) ** .8; rows.append([(p[0] + .5 * sin(q * 5 + i), p[1] - L * q, p[2] + .55 * sin(q * 7 + i * .9) * q + (.9 * (1 - q))) for q in np.linspace(0, 1, 12)] + [(p[0] + .5 * sin(q * 5 + i), p[1] - L * q, p[2] + .55 * sin(q * 7 + i * .9) * q - .9 * (1 - q)) for q in np.linspace(1, 0, 12)])
    b.loft('stone', rows, [[C4(ST, .6 + .35 * (sin(i * 1.3) * .5 + .5)) for _ in range(24)] for i in range(len(rows))], None, False)
    W1 = V((-13.4, 43.4, 4.6)); [b.tube('stone', [tuple(V((-13.0, 38.0, 4.0)) + V((k, 0, 0))), tuple(V((-13.2, 41, 4.4)) + V((k * 1.1, 0, .1))), tuple(W1 + V((k * .7, 0, 0)))], [.62, .42, .60], 8, [C4(BNc, .9)] * 3) for k in (-.55, .55)]
    LC = V((-13.6, 45.5, 6.4)); bonehand(b, LC, (1, 0, .1), (0, .5, 1), .42, .95, BNc, W1); b.tube('stone', [(-16.6, 45.4, 6.1), (-10.6, 45.6, 6.7)], [.42, .42], 9, [C4(GC, .8)] * 2)
    # the lamp: cage, glass, roof. It hangs off the bar on two chains
    L0 = V((-13.6, 38.2, 9.0)); L0 = V((-13.6, 38.6, 6.4 + 3.6)); 
    b.tube('stone', curve([(-13.6, 45.5, 6.4), (-13.6, 45.7, 8.4), (-13.6, 44.8, 9.8), (-13.6, 43.2, 10.0)], 5), .36, 8, [C4(GC, .8)] * 16)
    prof2 = [(43.3, .25), (42.9, .8), (42.2, 1.1), (41.6, 2.6), (41.3, 2.75), (41.25, 2.3)]; b.loft('stone', [[(L0.x + cos(g) * r, y, L0.z + sin(g) * r) for g in circ(16)] for y, r in prof2], [[C4(GC, .85)] * 16] * 6)
    b.loft('pane', [[(L0.x + cos(g) * r, y, L0.z + sin(g) * r) for g in circ(16)] for y, r in ((41.3, 1.7), (39, 1.95), (36.6, 1.6))], [[(1.0, .66, .26, 1)] * 16] * 3)
    b.loft('stone', [[(L0.x + cos(g) * r, y, L0.z + sin(g) * r) for g in circ(16)] for y, r in ((36.8, 2.2), (36.5, 2.4), (36.1, 2.3), (35.5, 1.2), (34.9, .3))], [[C4(GC, .85)] * 16] * 5)
    for g in circ(8): b.tube('stone', [(L0.x + cos(g) * 2.25, 41.4, L0.z + sin(g) * 2.25), (L0.x + cos(g) * 2.4, 39, L0.z + sin(g) * 2.4), (L0.x + cos(g) * 2.2, 36.6, L0.z + sin(g) * 2.2)], .19, 6, [C4(GC, .8)] * 3)
    e, d = sleeve([(6.0, 31.4, 0), (9.6, 27.0, 1.6), (9.8, 22.2, 4.6), (7.4, 19.0, 7.8)], 2.9, 2.3); H2 = V((3.4, 17.6, 11.2)); W2 = V((5.4, 18.0, 9.6)); [b.tube('stone', [tuple(V((7.6, 19.2, 7.6)) + V((0, k, 0))), tuple(V((6.4, 18.5, 8.8)) + V((0, k, 0))), tuple(W2 + V((0, k * .6, 0)))], [.6, .42, .58], 8, [C4(BNc, .9)] * 3) for k in (-.55, .55)]
    bonehand(b, H2, (0, 1, 0), (-.55, 0, 1), .62, .98, BNc, W2)
    # the sword, taller than a ship's mast is thick with years
    x, z = H2.x, H2.z; b.tube('stone', [(x, 13.7, z), (x, 21.4, z)], [.62, .55], 10, [C4(GC, .7)] * 2); ell(b, (x, 22.3, z), (1.0, 1.1, 1.0), GC, 14, 10, mat='stone')
    b.tube('stone', curve([(x - 5.2, 14.9, z), (x - 3, 13.7, z), (x, 13.4, z), (x + 3, 13.7, z), (x + 5.2, 14.9, z)], 4), [.3, .5, .55, .6, .65, .7, .75, .8, .85, .8, .75, .7, .65, .6, .55, .5, .3], 9, [C4(GC, .9)] * 17); ell(b, (x, 13.4, z + .3), (1.25, 1.35, 1.1), BNc, 16, 10, f=skull, mat='stone')
    rows, cols = [], []
    for i in range(27):
        y = 13 - 28 * i / 26; w = 1.65 - .35 * i / 26; nk = [.5 if i in (7, 16) else .12 * abs(sin(i * 2.3)) for _ in (0, 1)]; k = (.72 + .2 * sin(i * 1.9) ** 2) * wet(y); rows.append([(x - w + nk[0], y, z), (x - .45, y, z + .42), (x, y, z + .28), (x + .45, y, z + .42), (x + w - .1 * abs(sin(i * 3.1)), y, z), (x + .45, y, z - .42), (x, y, z - .28), (x - .45, y, z - .42)]); cols.append([C4((.52, .58, .56), k)] * 8)
    b.loft('stone', rows, cols, None)
    # something with arms has been fond of that sword for a long time
    P, R_ = [], []
    for i in range(64): t = i / 63; g = t * 13.5; r = lerp(3.0, 1.75, t); P.append((x + cos(g) * r, -9 + 20 * t, z + sin(g) * (r - .5))); R_.append(lerp(1.15, .10, t ** .85))
    b.tube('stone', P, R_, 10, [C4((.62, .46, .42), .8 + .15 * sin(i)) for i in range(64)]); [ell(b, tuple(V(P[i]) + (V((x, P[i][1], z)) - V(P[i])).normalized() * R_[i] * -.2 + V((0, -R_[i] * .85, 0))), (R_[i] * .34,) * 3, (.85, .74, .66), 7, 5, mat='stone') for i in range(4, 58, 2)]
    # weed, where weed gets a grip
    for i in range(70):
        g = U(0, 2 * pi); y = U(1.2, 3.4); rx = np.interp(y, [p[0] for p in prof], [p[1] for p in prof]); rz = np.interp(y, [p[0] for p in prof], [p[2] for p in prof]); r = 1.19 if sin(g) < .5 else 1.05; a = V((cos(g) * rx * r, y, sin(g) * rz * r)); L = U(1.8, 4.2); b.tube('velvet' if 0 else 'rope', [tuple(a), tuple(a + V((cos(g) * .5, -L * .5, sin(g) * .5))), tuple(a + V((cos(g) * .3, -L, sin(g) * .3)))], [.16, .22, .05], 4, [(.16, .42, .10, 1)] * 3)
    for i in range(16): p = TT[2 + i % 14]; L = U(1.5, 4); y = p[1] - U(3, 6); b.tube('rope', [(p[0], y, p[2] + .5), (p[0] + .2, y - L * .5, p[2] + .7), (p[0], y - L, p[2] + .5)], [.10, .15, .03], 4, [(.18, .40, .12, 1)] * 3)
    b.done('giant')
giant()
# ---- the airship: somebody's whaleboat, everybody's sails ----
def hw(t): return 2.45 * (1 - max(0, (t - .55) / .45) ** 2.4) * (1 - .30 * max(0, (.2 - t) / .2) ** 1.6)
def airhull():
    b = M(); n = 40; L = 15.; Z = lambda t: L / 2 - L * t   # t 0 stern (+z) to 1 bow (-z)
    sheer = lambda t: .60 + .75 * abs(t - .42) ** 1.8 * 1.3; keel = lambda t: -2.1 + 1.9 * max(0, (t - .62) / .38) ** 2 + .8 * max(0, (.15 - t) / .15) ** 2
    CO = [(.10, .33, .36), (.44, .30, .19), (.50, .34, .21), (.42, .28, .17), (.36, .24, .15), (.33, .22, .14)]
    for s in (-1, 1):
        for k in range(6):   # planks, each lapped over the one below
            u0, u1 = k / 6, (k + 1.12) / 6; rows = []; cl = []
            for u, o in ((u0, .05), (u1, .0)):
                r = []
                for i in range(n + 1): t = i / n; w = max(.03, hw(t)); a = u * pi / 2; r.append((s * (w * max(0, cos(a)) ** .72 + o), lerp(sheer(t), keel(t), min(1, sin(a)) ** 1.15), Z(t)))
                rows.append(r); cl.append([C4(CO[k], (.85 if u == u0 else .62) * (.9 + .15 * sin(i * 2.1 + k * 3))) for i in range(n + 1)])
            b.loft('dry', rows if s > 0 else rows[::-1], cl if s > 0 else cl[::-1], [[(i * .4, k * .5 + q * .4) for i in range(n + 1)] for q in (0, 1)], False)
        # rail and inside wall, open amidships where the lift comes up on one side
        for a, e in (((0, .40), (.60, .97)) if s > 0 else ((0, .97),)):
            I = np.linspace(a, e, 16); b.tube('dry', [(s * (hw(t) + .02), sheer(t) + .06, Z(t)) for t in I], .085, 6, [C4((.40, .25, .15))] * 16); b.loft('dry', [[(s * (hw(t) - .10), y(t), Z(t)) for t in I] for y in ((lambda t: 0.0), sheer)], [[C4((.46, .33, .22), .7)] * 16, [C4((.46, .33, .22))] * 16], None, False)
    if 1:   # transom
        w = hw(0); b.add('dry', [(-w, sheer(0), L / 2), (w, sheer(0), L / 2), (w * .8, -.6, L / 2), (0, keel(0), L / 2), (-w * .8, -.6, L / 2)], [[0, 4, 3, 2, 1]], [(0, 0), (2, 0), (2, 1), (1, 2), (0, 1)], [C4((.42, .28, .18))] * 5, False); b.add('dry', [(-w, sheer(0), L / 2 - .1), (w, sheer(0), L / 2 - .1), (w, 0, L / 2 - .1), (-w, 0, L / 2 - .1)], [[0, 1, 2, 3]], [(0, 0), (2, 0), (2, 1), (0, 1)], [C4((.42, .28, .18), .8)] * 4, False)
    for i in range(30):   # deck
        z0, z1 = L / 2 - L * i / 30 * .985, L / 2 - L * (i + 1) / 30 * .985; w0, w1 = max(.05, hw(i / 30) - .06), max(.05, hw((i + 1) / 30) - .06); k = .5 * U(.85, 1.12); b.add('dry', [(-w0, 0, z0), (w0, 0, z0), (w1, 0, z1 + .015), (-w1, 0, z1 + .015)], [[0, 1, 2, 3]], [(0, i * .2), (4, i * .2), (4, i * .2 + .18), (0, i * .2 + .18)], [C4((1, .74, .50), k)] * 4, False)
    b.add('dry', [(x, -.08, z) for z in np.linspace(L / 2, -L / 2 * .9, 12) for x in (-hw((L / 2 - z) / L), hw((L / 2 - z) / L))], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(11)], [(0, 0)] * 24, [C4((.2, .14, .1))] * 24, False)
    b.tube('dry', curve([(0, -1.2, 5.6), (0, -2.15, 2), (0, -2.1, -2), (0, -.8, -5.6), (0, 1.6, -7.7), (0, 2.6, -8.3)], 5), .14, 6, [C4((.30, .19, .12))] * 26); ell(b, (0, 2.75, -8.55), (.30, .36, .34), BO, 14, 9, f=lambda a, g: skull(a, -g), mat='bones')
    # brazier amidships that keeps her up, with a funnel into the bag
    b.loft('iron2', [[(cos(g) * r, y, -1.2 + sin(g) * r) for g in circ(18)] for y, r in ((0, .62), (.15, .66), (.7, .70), (.95, .78), (1.0, .70), (.8, .60))], [[C4((.5, .46, .42), .9)] * 18] * 6); [b.tube('iron2', [(cos(g) * .66, .9, -1.2 + sin(g) * .66), (cos(g) * .5, 2.1, -1.2 + sin(g) * .5)], .035, 5, [C4((.4, .4, .4))] * 2) for g in circ(4) + .4]
    b.loft('gilt', [[(cos(g) * r, y, -1.2 + sin(g) * r) for g in circ(18)] for y, r in ((2.0, .85), (2.15, .8), (3.0, .42), (4.4, .34), (4.5, .40))], [[C4((.8, .55, .35))] * 18] * 5)
    for g in circ(9): b.tube('dry', [(cos(g) * .3, .82, -1.2 + sin(g) * .3), (cos(g + 2) * .25, 1.05, -1.2 + sin(g + 2) * .25)], .07, 5, [C4((.12, .08, .06))] * 2)
    # sandbags, a wheel aft, coils, a brass telescope at the bow
    for s in (-1, 1):
        for t in np.linspace(.12, .82, 9):
            if s > 0 and .37 < t < .63: continue
            b.tube('rope', [(s * (hw(t) + .1), sheer(t), Z(t)), (s * (hw(t) + .22), sheer(t) - .5, Z(t))], .02, 4, [O1] * 2); ell(b, (s * (hw(t) + .26), sheer(t) - .80, Z(t)), (.20, .32, .20), (.62, .50, .34), 9, 7, mat='linen')
    b.tube('dry', [(0, 0, 5.6), (0, 1.0, 5.6)], [.10, .07], 7, [C4((.4, .26, .16))] * 2); ring(b, 'dry', (0, 1.15, 5.5), .50, .045, 'z', 24, 6, (.45, .28, .16)); [b.tube('dry', [(cos(g) * -.68, 1.15 + sin(g) * -.68, 5.5), (cos(g) * .68, 1.15 + sin(g) * .68, 5.5)], .026, 5, [C4((.5, .32, .18))] * 2) for g in circ(4) / 2]
    b.tube('iron2', [(0, 0, -5.2), (0, 1.15, -5.2)], [.09, .05], 6, [C4((.5, .46, .4))] * 2); b.tube('gilt', [(0, 1.12, -4.75), (0, 1.22, -5.3), (0, 1.22, -5.31), (0, 1.32, -5.85), (0, 1.33, -5.86), (0, 1.38, -6.15)], [.05, .05, .07, .07, .09, .10], 12, [BR] * 6)
    # stern lanterns and the engine: two paddles of sailcloth on a crank live in their own piece
    for s in (-1, 1): b.tube('iron2', [(s * 1.5, 1.4, 7.4), (s * 1.6, 2.3, 7.7)], .03, 5, [C4((.4, .4, .4))] * 2); b.tube('pane', [(s * 1.6, 2.3, 7.7), (s * 1.6, 2.5, 7.7), (s * 1.6, 2.75, 7.7)], [.12, .15, .10], 8, [(1, .8, .45, 1)] * 3); b.tube('iron2', [(s * 1.6, 2.75, 7.7), (s * 1.6, 2.9, 7.7)], [.17, .03], 8, [C4((.4, .4, .4))] * 2)
    b.tube('iron2', [(0, .2, 7.4), (0, .2, 8.5)], .10, 8, [C4((.5, .5, .5))] * 2)
    b.done('airhull')
airhull()
def bag():
    b = M(); CY, RX, RY, RZ = 11.6, 4.9, 4.7, 11.2; g_n, m = 24, 34; TINT = [(.95, .88, .72), (.62, .13, .08), (.95, .88, .72), (.90, .82, .64), (.12, .13, .17), (.95, .88, .72), (.88, .78, .58), (.62, .13, .08)]
    prof = lambda t: (sin(pi * t ** .86)) ** .62 if 0 < t < 1 else 0.
    for k in range(g_n):   # one gore at a time: puffed between seams, some patched
        c = TINT[k % 8]; rows, cols = [], []
        for i in range(m + 1):
            t = i / m; r = prof(t); row, cl = [], []
            for q in range(5): a = (k + q / 4) / g_n * 2 * pi; pf = 1 + .035 * sin(pi * q / 4); pt = U(.96, 1.03); row.append((cos(a) * RX * r * pf, CY + sin(a) * RY * r * pf, RZ - 2 * RZ * t)); cl.append(C4(c, (.70 if q in (0, 4) else 1) * pt * (.93 + .07 * sin(i * 1.3 + k))))
            rows.append(row); cols.append(cl)
        b.loft('linen', rows, cols, None, False)
    for _ in range(26):   # patches, with stitches
        t, a = U(.12, .88), U(0, 2 * pi); w = U(.35, .8); at_ = lambda dt, da, e=.07: (cos(a + da) * (RX * prof(t + dt) * 1.035 + e), CY + sin(a + da) * (RY * prof(t + dt) * 1.035 + e), RZ - 2 * RZ * (t + dt)); c = TINT[int(U(0, 8))]; dt, da = w / 22, w / 4.8; Q = [at_(-dt, -da), at_(-dt, da), at_(dt, da * .9), at_(dt, -da * 1.1)]; b.add('linen', [at_(0, 0, .09)] + Q, [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1]], [(0, 0)] * 5, [C4(c, .9)] * 5, False)
    for t in np.linspace(.14, .86, 8): r = prof(t) * 1.05; b.tube('rope', [(cos(a) * RX * r, CY + sin(a) * RY * r, RZ - 2 * RZ * t) for a in np.linspace(0, 2 * pi, 37)], .045, 4, [O1] * 37)
    for a in np.linspace(pi + .25, 2 * pi - .25, 8): b.tube('rope', [(cos(a) * RX * prof(t) * 1.05, CY + sin(a) * RY * prof(t) * 1.05, RZ - 2 * RZ * t) for t in np.linspace(.1, .9, 16)], .04, 4, [O1] * 16)
    for s in (-1, 1):   # shrouds down to the rail
        for t in np.linspace(.14, .86, 8): h = .10 + .82 * (t - .14) / .72; h = .39 if s > 0 and .39 < h < .61 and h < .5 else .61 if s > 0 and .39 < h < .61 else h; r = prof(t) * 1.05; a = -pi / 2 + s * .95; b.tube('rope', [(cos(a) * RX * r, CY + sin(a) * RY * r, RZ - 2 * RZ * t), (s * (hw(h) + .05), 1.0 + .75 * abs(h - .42) ** 1.8 * 2.2, 7.5 - 15 * h)], .035, 5, [O1] * 2)
    # fins like a fish, and a flag
    for a, L in ((pi / 2, 3.4), (pi * 1.18, 2.6), (-pi * .18, 2.6)):
        d = V((cos(a), sin(a), 0)); base = V((0, CY, 0)); P0, P1, P2, P3 = [base + d * r + V((0, 0, z)) for r, z in ((2.9, 6.6), (3.4 + L, 9.8), (2.2 + L, 11.8), (.9, 10.9))]; b.loft('linen', [[tuple(P0.lerp(P1, t)) for t in np.linspace(0, 1, 7)], [tuple(P0.lerp(P1, t).lerp(P3.lerp(P2, t), .5) + d.cross(V((0, 0, 1))) * .25 * sin(pi * t)) for t in np.linspace(0, 1, 7)], [tuple(P3.lerp(P2, t)) for t in np.linspace(0, 1, 7)]], [[C4((.62, .13, .08), .8 + .2 * (i % 2)) for i in range(7)]] * 3, None, False); [b.tube('dry', [tuple(P0.lerp(P3, t)), tuple(P1.lerp(P2, t))], .05, 5, [C4((.4, .27, .17))] * 2) for t in (0, .5, 1)]
    b.done('airbag')
bag()
b = M()
for g in circ(4): d = V((cos(g), sin(g), 0)); s = V((-sin(g), cos(g), 0)); b.tube('dry', [(0, 0, 0), tuple(d * 1.7)], .05, 5, [C4((.4, .27, .17))] * 2); b.loft('linen', [[tuple(d * r + s * w * (r / 1.7) ** .5 + V((0, 0, -.35 * w))) for r in np.linspace(.35, 1.7, 5)] for w in (0, .35, .7)], [[C4((.92, .84, .66))] * 5] * 3, None, False)
ell(b, (0, 0, 0), (.16, .16, .16), (1, .8, .5), 10, 7, mat='gilt'); b.done('airprop')
# the lift: a platform on four ropes. Origin where your feet go
b = M(); [box(b, 'dry', ((i - 2) * .36, -.05, 0), (.345, .08, 1.8), (.52, .37, .24), jit=.02) for i in range(5)]; [box(b, 'dry', (0, -.13, z), (1.8, .09, .14), (.36, .24, .15)) for z in (-.7, .7)]
for x in (-.85, .85):
    for z in (-.85, .85): b.tube('rope', [(x, -.1, z), (x * .96, 1.0, z * .96), (0, 3.0, 0)], .022, 5, [O1] * 3)
for z in (-.85, .85): b.tube('rope', [(-.83, .95, z), (0, .88, z), (.83, .95, z)], .02, 4, [O1] * 3)
b.tube('iron2', [(0, 2.95, 0), (0, 3.15, 0)], [.08, .05], 8, [C4((.5, .5, .5))] * 2); b.done('airlift')
# ---- Big Lad: barrel along -z from the pivot, a mouth full of teeth ----
RD, GD = (.50, .055, .035), BR
b = M(); N = 28; pf = [(1.45, .05), (1.5, .30), (1.3, .75), (.9, .98), (.3, 1.02), (-.6, .98), (-1.8, .90), (-3.0, .84), (-3.7, .86), (-4.05, 1.00), (-4.35, 1.10), (-4.5, 1.06)]; b.loft('lacq', [[(cos(g) * r, sin(g) * r, z) for g in circ(N)] for z, r in pf], [[C4(RD, .9 + .1 * sin(i * 2))] * N for i in range(len(pf))], None)
b.loft('iron2', [[(cos(g) * r, sin(g) * r, z) for g in circ(N)] for z, r in ((-4.5, 1.06), (-4.52, .78), (-4.3, .72), (-1.2, .72), (-1.1, .02))], [[C4((.16, .15, .15), k)] * N for k in (1.6, 1.2, .6, .25, .2)], None)
for z, r in ((.95, .98), (.3, 1.05), (-.9, .99), (-2.4, .90), (-3.6, .89)): b.tube('gilt', [(cos(g) * r, sin(g) * r, z) for g in np.linspace(0, 2 * pi, 29)], .055, 7, [BR] * 29)
for g in circ(18): b.tube('bones', [(cos(g) * .98, sin(g) * .98, -4.40), (cos(g) * .90, sin(g) * .90, -4.70), (cos(g) * .76, sin(g) * .76, -4.86)], [.11, .08, .005], 6, [C4(BO)] * 3)
for s in (-1, 1): ell(b, (s * .72, .80, -3.45), (.25, .25, .25), (1, 1, .9), 12, 8, mat='bones'); b.tube('eyes' if 0 else 'ink', [(s * .80, .92, -3.62), (s * .82, .95, -3.68)], [.13, .02], 9, [O1] * 2); b.tube('lacq', curve([(s * .40, 1.12, -3.35), (s * .72, 1.16, -3.55), (s * 1.02, .92, -3.55)], 4), .075, 6, [C4(RD, .7)] * 9); b.tube('iron2', [(s * .9, 0, 0), (s * 1.28, 0, 0)], .20, 12, [C4((.4, .4, .4))] * 2)
b.tube('linen', curve([(0, .98, 1.0), (.05, 1.25, 1.25), (.25, 1.35, 1.6), (.2, 1.2, 1.9)], 4), .035, 5, [C4((.8, .7, .5))] * 13); ring(b, 'gilt', (0, 0, 1.68), .22, .05, 'x', 18, 6); b.done('bigcan')
b = M()
for s in (-1, 1):
    S_ = [(-1.7, .35), (-1.75, .95), (-.6, 1.5), (-.35, 1.95), (.35, 1.95), (.7, 1.35), (1.9, .85), (2.0, .35)]; b.add('lacq', [(s * 1.12 + k, y, z) for k in (-.09, .09) for z, y in S_], [list(range(8)), list(range(8, 16))[::-1]] + [[i, i + 8, (i + 1) % 8 + 8, (i + 1) % 8] for i in range(8)], [(0, 0)] * 16, [C4((.10, .16, .22), .9)] * 16, False)
    for z in (-1.1, 1.3):
        c = V((s * 1.42, .62, z)); ring(b, 'dry', tuple(c), .56, .10, 'x', 24, 8, (.45, .29, .17)); ring(b, 'iron2', tuple(c), .655, .035, 'x', 24, 5, (.5, .46, .42)); [b.tube('dry', [tuple(c), tuple(c + V((0, cos(g), sin(g))) * .55)], .045, 5, [C4((.5, .33, .2))] * 2) for g in circ(10)]; b.tube('gilt', [tuple(c + V((-.12, 0, 0))), tuple(c + V((.14 * s, 0, 0)))], [.13, .10], 10, [BR] * 2)
for z in (-1.1, 1.3): b.tube('iron2', [(-1.4, .62, z), (1.4, .62, z)], .07, 8, [C4((.4, .4, .4))] * 2)
[box(b, 'dry', (0, .45, z), (2.1, .16, .5), (.38, .25, .16)) for z in (-1.0, 0, 1.0)]
for i in range(5): box(b, 'dry', (0, .22 + i * .40, 3.5 - i * .42), (1.5, .08, .42), (.55, .39, .25)); 
for s in (-1, 1): b.tube('dry', [(s * .72, -.2, 3.75), (s * .72, 1.95, 1.65)], .06, 5, [C4((.4, .27, .17))] * 2); b.tube('dry', [(s * .72, .3, 3.3), (s * .72, 1.2, 3.35)], .04, 5, [C4((.4, .27, .17))] * 2); b.tube('dry', [(s * .72, 1.7, 1.9), (s * .72, 2.8, 1.75)], .04, 5, [C4((.4, .27, .17))] * 2); b.tube('rope', [(s * .72, 1.2, 3.35), (s * .72, 1.75, 2.5), (s * .72, 2.75, 1.75)], .02, 4, [O1] * 3)
for x, z, y in ((-2.3, .6, .18), (-2.62, .62, .18), (-2.46, .35, .18), (-2.46, .53, .46)): ell(b, (x, y, z), (.18, .18, .18), (.3, .3, .32), 12, 8, mat='iron2')
b.done('bigbase')
# a ring of barrels to land in: rope, floats, flags
b = M(); [b.tube('dry', [tuple(V((cos(g) * 5, .10, sin(g) * 5)) + V((-sin(g), 0, cos(g))) * k) for k in (-.55, -.3, 0, .3, .55)], [.30, .37, .40, .37, .30], 10, [C4((.62, .12, .07) if i % 2 else (.85, .80, .70))] * 5) for i, g in enumerate(circ(12))]; b.tube('rope', [(cos(g) * 5, .15, sin(g) * 5) for g in np.linspace(0, 2 * pi, 49)], .06, 5, [O1] * 49)
for i, g in enumerate(circ(4) + .3): x, z = cos(g) * 5, sin(g) * 5; b.tube('dry', [(x, 0, z), (x, 2.6, z)], .05, 6, [C4((.5, .35, .2))] * 2); b.loft('linen', [[(x + cos(g) * 0 + k * .9, 2.55 - q * .55 + .05 * sin(k * 5), z + .10 * sin(k * 6)) for k in (0, .33, .66, 1)] for q in (0, 1)], [[C4((.62, .13, .08))] * 4] * 2, None, False)
b.done('target')
# ---- the Pit: stakes in a ring, benches, banners. Gate toward +z ----
def pit():
    b = M(); R_ = 11.2
    for i in range(86):
        g = i / 86 * 2 * pi; off = abs(math.atan2(sin(g - pi / 2), cos(g - pi / 2)))
        if off < .165: continue
        h = 1.85 + .35 * sin(i * 1.7) + U(-.12, .12); r = U(.15, .20); r0 = R_ + U(-.05, .05); lean_ = U(-.05, .05); c = (.42, .30, .20); k = U(.75, 1.1); x, z = cos(g) * r0, sin(g) * r0; b.tube('dry', [(x, -.6, z), (x * (1 + lean_ * .1), h - .3, z * (1 + lean_ * .1)), (x * (1 + lean_ * .1), h, z * (1 + lean_ * .1))], [r, r * .92, .02], 7, [C4(c, k)] * 3)
    for y in (.55, 1.35): b.tube('rope', [(cos(g) * (R_ - .22), y + .04 * sin(g * 21), sin(g) * (R_ - .22)) for g in np.linspace(pi / 2 + .17, 2.5 * pi - .17, 90)], .05, 5, [O1] * 90)
    for s in (-1, 1):
        x = s * 1.95; b.tube('dry', [(x, -.6, R_), (x, 3.9, R_)], [.24, .19], 9, [C4((.36, .24, .15))] * 2); ell(b, (x, 4.12, R_), (.26, .29, .30), BO, 14, 9, f=skull, mat='bones'); [b.tube('eyes', [(x + k * .09, 4.13, R_ + .25), (x + k * .09, 4.13, R_ + .29)], [.05, .01], 7, [BR] * 2) for k in (-1, 1)]
        b.tube('bones', curve([(x + s * .2, 3.3, R_), (x + s * .9, 3.9, R_ + .1), (x + s * .8, 4.9, R_ + .1), (x + s * .1, 5.3, R_)], 4), [.17, .17, .16, .15, .14, .13, .12, .11, .1, .08, .06, .04, .01], 8, [C4(BO)] * 13)
    box(b, 'dry', (0, 3.35, R_), (4.3, .52, .16), (.40, .26, .16)); b.tube('dry', [(-2.3, 3.75, R_), (2.3, 3.75, R_)], .12, 7, [C4((.36, .24, .15))] * 2)
    # banners on tall poles, leaning in
    for i, g in enumerate((.35, 1.0, 2.14, 2.79, 3.9, 4.71, 5.5)):
        d = V((cos(g), 0, sin(g))); t = V((-sin(g), 0, cos(g))); a = d * (R_ + .5); b.tube('dry', [tuple(a + V((0, -.5, 0))), tuple(a + V((0, 5.6, 0)))], [.10, .06], 7, [C4((.42, .28, .18))] * 2); b.tube('dry', [tuple(a + V((0, 5.3, 0)) - t * .1), tuple(a + V((0, 5.3, 0)) + t * 1.15)], .045, 5, [C4((.42, .28, .18))] * 2)
        col = [(.55, .05, .04), (.05, .05, .06), (.60, .42, .10)][i % 3]; b.loft('coat', [[tuple(a + t * (.12 + .95 * u) + d * .10 * sin(v * 5 + u * 3) + V((0, 5.25 - 2.4 * v - (.35 * (1 - abs(2 * u - 1)) if v == 1 else 0), 0))) for u in (0, .25, .5, .75, 1)] for v in np.linspace(0, 1, 7)], [[C4(tuple(c * 2 for c in col), 1 - .3 * v)] * 5 for v in np.linspace(0, 1, 7)], None, False); p = a + t * .6 + V((0, 4.4, 0)) - d * .12; b.tube('linen', [tuple(p), tuple(p - d * .01)], [.26, .24], 12, [C4((.9, .85, .7))] * 2)
    # benches in two steps round the back half, and torches
    for k, (rr, y) in enumerate(((13.0, .55), (14.3, 1.15))):
        for i in range(7):
            g0, g1 = pi + .10 + i * .42, pi + .10 + (i + 1) * .42 - .03; P = [(cos(g) * (rr + q), y + e, sin(g) * (rr + q)) for g in (g0, g1) for q, e in ((-.3, 0), (.3, 0), (.3, -.10), (-.3, -.10))]; b.add('dry', P, [[0, 1, 5, 4], [3, 7, 6, 2], [0, 4, 7, 3], [1, 2, 6, 5], [0, 3, 2, 1], [4, 5, 6, 7]], [(0, 0), (.5, 0), (.5, .2), (0, .2), (0, 3), (.5, 3), (.5, 3.2), (0, 3.2)], [C4((.50, .35, .22), U(.8, 1.1))] * 8, False); [b.tube('dry', [(cos(g) * rr, -.5, sin(g) * rr), (cos(g) * rr, y - .06, sin(g) * rr)], .10, 6, [C4((.36, .24, .15))] * 2) for g in (g0 + .04, g1 - .04)]
    for g in (pi / 2 - .42, pi / 2 + .42, .0, pi, 4.3, 5.1): x, z = cos(g) * (R_ - .35), sin(g) * (R_ - .35); b.tube('dry', [(x, 1.2, z), (x * .97, 2.35, z * .97)], [.05, .07], 6, [C4((.35, .23, .14))] * 2); b.tube('iron2', [(x * .97, 2.3, z * .97), (x * .97, 2.5, z * .97)], [.09, .14], 8, [C4((.35, .35, .35))] * 2)
    b.done('pit')
pit()
b = M(); [b.tube('dry', [(x, -.1, 0), (x, 2.7, 0), (x, 2.95, 0)], [.09, .085, .01], 6, [C4((.40, .27, .17), U(.8, 1.1))] * 3) for x in np.linspace(-1.65, 1.65, 11)]; [box(b, 'iron2', (0, y, .10), (3.5, .14, .05), (.5, .45, .4)) for y in (.6, 1.9)]; b.done('pitgate')
# ---- the gallery: a counter with a striped roof (you stand at +z), then three rails in front of a painted sea ----
def booth():
    b = M(); box(b, 'dry', (0, 1.02, 0), (5.6, .10, .62), (.55, .38, .24)); [box(b, 'lacq', (x, .5, .20), (.92, .98, .06), (.42, .05, .04) if i % 2 else (.70, .62, .46)) for i, x in enumerate(np.linspace(-2.32, 2.32, 6))]
    for x in (-2.75, 2.75):
        b.tube('dry', [(x, -.5, .25), (x, 3.0, .25)], .09, 7, [C4((.40, .27, .17))] * 2); b.tube('dry', [(x, -.5, -1.6), (x, 3.5, -1.6)], .09, 7, [C4((.40, .27, .17))] * 2)
    for i in range(12): x0, x1 = -3 + i * .5, -3 + (i + 1) * .5; c = (.62, .10, .07) if i % 2 else (.92, .86, .72); b.loft('linen', [[(x, y, z) for x in (x0, x1)] for y, z in ((3.55, -1.8), (3.38, -.8), (3.02, .35), (2.68, .52))] , [[C4(c, k)] * 2 for k in (.9, 1, 1, .8)], None, False)
    for d, h in ((-8, .9), (-13, 1.2), (-19, 1.6)):   # rails with a painted board of waves in front
        W = 4.2 + abs(d) * .12; n = 28; b.tube('iron2', [(-W, h, d), (W, h, d)], .035, 6, [C4((.5, .46, .42))] * 2); [b.tube('dry', [(x, -.6, d), (x, h + .1, d)], .08, 6, [C4((.36, .24, .15))] * 2) for x in (-W, 0, W)]
        for k, (zz, col, ph) in enumerate(((d + .30, (.05, .26, .32), 0), (d + .42, (.10, .42, .46), 1.6))): P = [(x, (h - .12 - k * .22) + .15 * abs(sin(x * 1.9 + ph)), zz) for x in np.linspace(-W, W, n * 2)]; b.loft('lacq', [P, [(x, -.3, z) for x, y, z in P]], [[C4(col, 1.1)] * len(P), [C4(col, .6)] * len(P)], None, False)
    W = 7.6; [box(b, 'dry', (x, 1.9, -21.2), (.76, 4.4, .10), (.20, .34, .40) if i % 2 else (.23, .38, .44)) for i, x in enumerate(np.linspace(-W + .38, W - .38, 20))]
    b.tube('linen', [(4.2, 3.1, -21.13), (4.2, 3.1, -21.12)], [.8, .78], 24, [C4((1., .82, .35))] * 2)
    for i in range(3): x = -5 + i * 3.4; P = [(x + cos(g) * 1.1, 2.9 + .4 * (i % 2) + sin(g) * .32 + .14 * abs(sin(g * 3)), -21.13) for g in circ(18)]; b.add('linen', P, [list(range(18))[::-1]], [(0, 0)] * 18, [C4((.9, .9, .88))] * 18, False)
    b.done('booth')
booth()
def disc(b, r, z, col, mat='lacq', y=0): b.add(mat, [(cos(g) * r, y + sin(g) * r, z) for g in circ(24)], [list(range(24))[::-1]], [(0, 0)] * 24, [C4(col)] * 24, False)
b = M(); b.tube('dry', [(0, 0, -.05), (0, 0, .03)], [.50, .50], 24, [C4((.5, .35, .22))] * 2); [disc(b, r, .034 + i * .004, c) for i, (r, c) in enumerate(((.49, (.85, .80, .68)), (.37, (.55, .05, .04)), (.25, (.85, .80, .68)), (.13, (.55, .05, .04))))]; b.tube('dry', [(0, -.45, -.02), (0, -1.0, -.02)], .035, 5, [C4((.4, .27, .17))] * 2); b.done('tgt')
SHIPO = [(-.62, -.12), (.62, -.12), (.80, .16), (.12, .10), (.12, .22), (.55, .30), (.42, .85), (.10, .80), (.06, 1.0), (-.02, 1.0), (-.06, .80), (-.42, .78), (-.55, .28), (-.10, .22), (-.10, .10), (-.72, .12)]
b = M(); [b.add('lacq', [(x * .8, y * .8 - .1, z) for x, y in SHIPO], [f if z > 0 else f[::-1] for f in ([0, 1, 2, 3, 14, 15], [13, 4, 5, 6, 7, 8, 9, 10, 11, 12], [14, 3, 4, 13])], [(0, 0)] * 16, [C4((.12, .55, .35) if y > .2 else (.10, .25, .20)) for x, y in SHIPO], False) for z in (.03, -.03)]; b.tube('dry', [(0, -.15, -.0), (0, -1.0, -.0)], .035, 5, [C4((.4, .27, .17))] * 2); disc(b, .11, .045, (1, .9, .5), 'lacq', .36); b.done('tgt2')
# ---- a rod: grip at the origin, tip along +y, reel toward +z ----
b = M(); P = [(0, -.42, 0), (0, -.36, 0), (0, .16, 0), (0, .17, 0), (0, .6, 0), (0, 1.1, 0), (0, 1.62, 0)]; b.tube('dry', P, [.019, .021, .019, .014, .011, .008, .004], 9, [C4((.55, .34, .16))] * 7); [b.tube('gilt', [(0, y - .012, 0), (0, y + .012, 0)], r, 10, [BR] * 2) for y, r in ((-.40, .024), (.165, .022), (.6, .014), (1.1, .011))]; b.tube('rope', [(0, -.10, 0), (0, .10, 0)], .0225, 9, [C4((.8, .7, .5))] * 2)
for y in (.45, .80, 1.15, 1.45, 1.615): ring(b, 'iron2', (0, y, .022), .012, .0025, 'y', 10, 4)
b.tube('gilt', [(-.030, .22, .055), (-.027, .22, .055), (.027, .22, .055), (.030, .22, .055)], [.045, .045, .045, .045], 18, [BR] * 4); b.tube('linen', [(-.024, .22, .055), (.024, .22, .055)], .037, 14, [C4((.9, .85, .7))] * 2); b.tube('iron2', [(.03, .22, .055), (.045, .22, .055), (.046, .255, .07)], .005, 5, [C4((.5, .5, .5))] * 3); b.tube('dry', [(.046, .255, .07), (.075, .255, .07)], .009, 7, [C4((.4, .25, .15))] * 2); b.done('w_rod')
b = M(); b.tube('lacq', [(0, -.10, 0), (0, -.07, 0), (0, 0, 0)], [.01, .055, .07], 12, [C4((.92, .88, .8))] * 3); b.tube('lacq', [(0, 0, 0), (0, .05, 0), (0, .08, 0)], [.07, .05, .01], 12, [C4((.75, .05, .03))] * 3); b.tube('dry', [(0, .07, 0), (0, .19, 0)], .008, 5, [C4((.9, .6, .2))] * 2); b.done('bobber')
bl.save(sys.argv[1] + '/fair.blend')
