"""What 2.2 brought: hats and armour for the new outfits, eight weapons, and the fruit that grows on the ground.
Real things were the guide: a comb morion and a cuirass with tassets, a capotain, a flanged mace, a boarding pike, a macuahuitl, a pepperbox, a chu-ko-nu.
Hats sit at the middle of the skull, armour in the pose the clothes were made in (feet at 0, facing +z), weapons along +y with the edge toward -z.
usage: gen_rig.py <blend dir>   then  web_pack.py rig.json rig.blend"""
import sys, os
st_ = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_steel.py')).read(); exec(st_[:st_.index('# ---- katana')]); exec(st_[st_.index('PG = [('):st_.index('b = M(); [barrel(b')])
cos, sin = math.cos, math.sin; RG = np.random.default_rng(22); Q = lambda a, b: float(RG.uniform(a, b)); lin = np.linspace; bl.reset()
class M(M):
    def tube(s, mat, pts, rad, n, cols, **k):   # short round things get a cap
        if len(pts) == 2 and n >= 7 and mat in ('lacq', 'tide', 'pearl', 'gem', 'gilt') and hasattr(rad, '__len__'): p, q = np.array(pts[0], float), np.array(pts[1], float); pts = [*pts, tuple(q + (q - p) * .15)]; rad = [*rad, rad[1] * .02]; cols = [*cols, cols[1]]
        super().tube(mat, pts, rad, n, cols, **k)
def rev(b, mat, P, n, col, sx=1., sz=1., z=0., f=None):
    """A turned shape: P is [(y, r, shade)]; f(angle, i) can push it out of round."""
    b.loft(mat, [[(cos(a) * r * sx * (f(a, i) if f else 1), y, sin(a) * r * sz * (f(a, i) if f else 1) + z) for a in (circ(n)[::-1] if mat == 'bone' else circ(n))] for i, (y, r, k) in enumerate(P)], [[C4(col, k)] * n for y, r, k in P])
def spike(b, mat, p, d, L, r, col, n=7, bend=(0, 0, 0)): p, d, e = np.array(p, float), np.array(d, float), np.array(bend, float); d /= np.linalg.norm(d); b.tube(mat, [tuple(p + d * L * t + e * t * t) for t in (0, .35, .7, 1)], [r, r * .82, r * .48, r * .04], n, [C4(col, k) for k in (.6, .85, 1, 1.15)])
def plate(b, mat, pts, th, col, ax=0):
    """A flat outline with thickness, lying across axis `ax`."""
    n = len(pts); v = []
    for s in (-1, 1):
        for p, q in pts: v.append((s * th, p, q) if ax == 0 else (p, q, s * th))
    b.add(mat, v, [list(range(n))[::-1], list(range(n, 2 * n))] + [[j, (j + 1) % n, n + (j + 1) % n, n + j] for j in range(n)], [(q[1] * 4, q[2] * 4 + q[0]) for q in v], [C4(col, 1.)] * (2 * n), False)
STEEL, DARK = (.33, .34, .365), (.13, .13, .145)
# the chest of the pose: height, half width, front, back
CH = [(1.045, .200, .164, .146), (1.075, .188, .160, .142), (1.14, .190, .168, .148), (1.24, .200, .182, .158), (1.34, .200, .182, .160), (1.42, .176, .160, .150), (1.475, .124, .120, .116), (1.505, .092, .090, .086)]
def chest(b, mat, col, out=0., n=36, ridge=.016, sh=None, rows=CH):
    R, C = [], []
    for i, (y, x, f, k) in enumerate(rows):
        r, c = [], []
        for a in circ(n): s = sin(a); z = (f if s > 0 else k) * s; w = max(0, s) ** 14 * ridge * min(1, max(0, (1.49 - y) * 5)); r.append((cos(a) * (x + out), y, z + math.copysign(out, s) * abs(s) + w)); c.append(C4(sh(a, y) if sh else col, .8 + .35 * max(0, s) ** 3))
        R.append(r); C.append(c)
    b.loft(mat, R, C); return R
def hem(b, mat, row, r, col): b.tube(mat, list(row) + [row[0]], r, 6, [C4(col)] * (len(row) + 1))
SH = [(s, (s * .176, 1.440, -.015)) for s in (-1, 1)]
def up(b, dy, a=0):
    for k, D in b.p.items(): D[0] = [[x, y + dy, z] for x, y, z in D[0]]
def pauldron(b, mat, s, c, col, r=.098, lames=4):
    for i in range(lames):
        q = r * (1 - .02 * i); y0 = c[1] + .045 - i * .036
        b.loft(mat, [[(c[0] + s * (cos(a) * q * w + .012), y0 - .062 * t, c[2] + sin(a) * q * 1.02 * w) for a in lin(-1.9, 1.9, 15)] for t, w in ((-.25, .62) if i == 0 else (0, .93), (.35, .94), (1, 1.05))], [[C4(col, k)] * 15 for k in (.75, 1, 1.25)], None, False)

# ---- the conquistador ----
b = M(); N = 40
rev(b, 'steel', [(.030, .101, .7), (.070, .102, .9), (.110, .094, 1), (.145, .074, 1.1), (.170, .044, 1.1), (.180, .002, 1.1)], N, STEEL, 1, 1.14, -.004)
P = lin(-1, 1, 25); arc = lambda t: (.100 * 1.14 * sin(t * 1.45) - .004, .030 + .152 * max(0, cos(t * 1.45)) ** .8); crest = lambda t: .055 * max(0, cos(t * 1.55)) ** .7
b.loft('steel', [[(-.0065, arc(t)[1] - .01, arc(t)[0]), (-.004, arc(t)[1] + crest(t) * .6, arc(t)[0] * (1 + crest(t) * 1.6)), (0, arc(t)[1] + crest(t), arc(t)[0] * (1 + crest(t) * 2.4)), (.004, arc(t)[1] + crest(t) * .6, arc(t)[0] * (1 + crest(t) * 1.6)), (.0065, arc(t)[1] - .01, arc(t)[0])] for t in P], [[C4(STEEL, k) for k in (.7, 1, 1.4, 1, .7)]] * 25, None, False)
b.tube('gilt', [(0, arc(t)[1] + crest(t), arc(t)[0] * (1 + crest(t) * 2.4)) for t in P], .0032, 6, [O1] * 25)
rows = [[(cos(a) * (.100 + (.030 + .012 * abs(sin(a))) * t), .034 - .026 * t * abs(cos(a)) ** 1.5 + (.062 * abs(sin(a)) ** 5) * t ** 1.5, sin(a) * (.114 + (.034 + .058 * abs(sin(a)) ** 3) * t) - .004) for a in circ(N)] for t in (0, .35, .7, 1)]; b.loft('steel', rows, [[C4(STEEL, k)] * N for k in (.7, .9, 1.1, 1.3)]); hem(b, 'gilt', rows[-1], .0036, (1, 1, 1))
[b.tube('gilt', [(cos(a) * .101, .046, sin(a) * .115 - .004), (cos(a) * .107, .046, sin(a) * .122 - .004)], [.0055, .002], 7, [O1] * 2) for a in circ(14)]
[b.tube('rag', [(s * .02 - .0, .06 + .10 * t - .05 * t * t, -.115 - .10 * t - .05 * t * t) for t in lin(0, 1, 7)], [.006, .018, .024, .026, .022, .014, .002], 6, [C4((.50, .02, .015), .7 + .5 * t) for t in lin(0, 1, 7)]) for s in (-1, 1)]; b.done('hat_morion')
b = M(); RR = chest(b, 'steel', STEEL, .012); hem(b, 'gilt', RR[0], .0055, (1, 1, 1)); hem(b, 'gilt', RR[-1], .0065, (1, 1, 1))
for s in (-1, 1):
    b.tube('gilt', [(s * .045, 1.05, .188), (s * .062, 1.17, .196), (s * .085, 1.28, .200), (s * .095, 1.37, .184), (s * .075, 1.44, .150)], .0035, 6, [O1] * 5)
    pauldron(b, 'steel', s, SH[(s + 1) // 2][1], STEEL)
rev(b, 'rag', [(1.500, .085, .8), (1.514, .112, 1), (1.532, .120, 1.15), (1.548, .106, 1), (1.544, .076, .6)], 48, (.74, .70, .62), 1, .98, .0, lambda a, i: 1 + .075 * cos(a * 16) * (0 < i < 4)); b.done('rig_conq')

# ---- the shark hunter: the top half of a shark for a hood ----
SK, WH = (.050, .070, .084), (.62, .64, .62); b = M(); rows, cols = [], []
for i, t in enumerate(lin(0, 1, 13)):
    z = -.125 + .405 * t; w = (.120 * (1 - max(0, t - .52) ** 1.5 * 2.3) * (1 if i else .82) + .002) * (i < 12 or .1); h = (.150 * (1 - max(0, t - .45) ** 1.35 * 1.75) * (1 if i else .85) + .012) * (i < 12 or .1); y = .050 + .030 * t
    rows.append([(cos(a) * w, y + sin(a) * h, z) for a in lin(-.12, pi + .12, 17)]); cols.append([C4(SK if .28 < a < pi - .28 else WH, .85 + .4 * sin(a) + .12 * sin(i * 3 + a * 7)) for a in lin(-.12, pi + .12, 17)])
b.loft('lacq', rows, cols, None, False); b.loft('wrap', [[(p[0] * .93, p[1] - .006, p[2] * .97) for p in r] for r in rows], [[C4((.20, .03, .03))] * 17] * 13, None, False)
for s in (-1, 1):
    b.tube('lacq', [(s * .098, .105, .118), (s * .110, .108, .124)], [.013, .006], 9, [C4((.004, .004, .005))] * 2); [b.tube('lacq', [(s * (.117 - .001 * k), .075 + .055 * t, -.005 - .022 * k - .01 * t) for t in (0, .5, 1)], [.0016, .003, .0012], 4, [C4((.01, .012, .015))] * 3) for k in range(4)]
    for k in range(11): t = .36 + .054 * k; i = min(11, t * 12); r0 = rows[int(i)][0 if s > 0 else 16]; r1 = rows[min(12, int(i) + 1)][0 if s > 0 else 16]; f = i % 1; p = [r0[j] + (r1[j] - r0[j]) * f for j in range(3)]; spike(b, 'bone', (p[0] * .97, p[1] + .006, p[2]), (-s * .15, -1, .12), .034 - .012 * abs(k - 6) / 6, .0078, (.90, .87, .78), 5)
plate(b, 'lacq', [(.185, -.075), (.300, -.120), (.290, -.140), (.215, -.128), (.160, -.115)], .006, SK, 0)
b.loft('lacq', [[(cos(a) * (.106 + .02 * t), .05 - .20 * t, -.02 - .10 * abs(sin(a)) - .015 * t) for a in lin(-pi * .98, -.06, 13)] for t in lin(0, 1, 5)], [[C4(SK, 1.1 - .3 * t)] * 13 for t in lin(0, 1, 5)], None, False); b.done('hat_shark')
b = M(); MR = [(1.27, .250, .195, .185), (1.34, .238, .185, .178), (1.41, .192, .150, .150), (1.455, .118, .108, .108)]
b.loft('lacq', [[(cos(a) * x, y - (.05 * abs(sin(a * 4.5)) if i == 0 else 0), (f if sin(a) > 0 else k) * sin(a)) for a in circ(44)] for i, (y, x, f, k) in enumerate(MR)], [[C4(SK, .8 + .3 * (i % 2) + .15 * sin(a * 9)) for a in circ(44)] for i in range(4)])
b.tube('rope', [(.135 * cos(a), 1.445 - .165 * max(0, sin(a)) ** 1.5, (.150 + .055 * max(0, sin(a))) * sin(a)) for a in circ(40)] + [(.135, 1.445, 0)], .0045, 5, [C4((.36, .26, .14))] * 41)
for k in range(11): a = .62 + (pi - 1.24) * k / 10; L = .062 - .026 * abs(k - 5) / 5; spike(b, 'bone', (.135 * cos(a), 1.440 - .165 * sin(a) ** 1.5, (.156 + .055 * sin(a)) * sin(a)), (cos(a) * .25, -1, .10), L, .0125, (.90, .86, .75), 6)
up(b, .048); b.done('rig_shark')

# ---- the witch-finder ----
FE = (.016, .015, .018); b = M(); rev(b, 'rag', [(.050, .106, .7), (.060, .105, .9), (.150, .092, 1.1), (.235, .080, 1.2), (.250, .074, 1.3), (.254, .001, 1.2)], 32, FE, 1, 1.1, -.004); rows = [[(cos(a) * r, .052 + .010 * sin(2 * a + .6) * t - .006 * t, sin(a) * r * 1.06 - .004) for a in circ(40)] for t, r in ((0, .100), (.5, .155), (1, .205))]; b.loft('rag', rows, [[C4(FE, k)] * 40 for k in (.7, 1, 1.4)]); hem(b, 'rag', rows[-1], .004, (.03, .03, .035))
rev(b, 'wrap', [(.058, .1085, 1), (.062, .1105, 1.2), (.092, .1065, 1.2), (.096, .104, 1)], 32, (.10, .035, .018), 1, 1.1, -.004); [b.tube('gilt', [(x0, y0, .118), (x1, y1, .118)], .0042, 6, [O1] * 2) for x0, y0, x1, y1 in ((-.022, .058, .022, .058), (-.022, .098, .022, .098), (-.022, .058, -.022, .098), (.022, .058, .022, .098), (0, .078, .02, .078))]; b.done('hat_witch')
b = M(); rows = [[(cos(a) * x * (1 + .025 * sin(a * 11) * i / 4), y, (f if sin(a) > 0 else k) * sin(a) * (1 + .025 * sin(a * 11) * i / 4)) for a in circ(66)] for i, (y, x, f, k) in enumerate([(1.460, .112, .104, .104), (1.41, .200, .152, .156), (1.33, .258, .190, .192), (1.22, .276, .206, .212), (1.10, .284, .214, .226)])]; b.loft('rag', rows, [[C4(FE, 1.2 + .5 * sin(a * 11)) for a in circ(66)] for _ in rows]); hem(b, 'rag', rows[-1], .004, (.06, .012, .010))
for s in (-1, 1): plate(b, 'rag', [(s * .008, 1.462), (s * .100, 1.452), (s * .092, 1.352), (s * .012, 1.332)], .004, (.70, .68, .62), 2)
v = {k: o for k, o in b.p.items()}; D = v[('rag', False)]; D[0] = [[x, y, z + .137 + .045 * (1.46 - y) / .13 - .5 * x * x] for x, y, z in D[0]]
b.tube('gilt', [(0, 1.345, .186), (0, 1.27, .206), (0, 1.19, .214)], .0028, 5, [O1] * 3); b.tube('gilt', [(0, 1.215, .219), (0, 1.10, .222)], .0075, 6, [O1] * 2); b.tube('gilt', [(-.030, 1.18, .220), (.030, 1.18, .220)], .0075, 6, [O1] * 2); up(b, .048); b.done('rig_witch')

# ---- bone armour ----
BN = (.46, .38, .25); b = M(); rows, cols = [], []
for y, r, k in ((.022, .108, .6), (.05, .116, .85), (.09, .114, 1), (.135, .094, 1.05), (.168, .058, 1.1), (.180, .001, 1.1)): rows.append([(cos(a) * r * (1 + .02 * sin(a * 7)), y - .016 * max(0, sin(a)) ** 6 * (y < .04), sin(a) * r * 1.20 + .003 + .012 * max(0, sin(a)) ** 8) for a in circ(32)[::-1]]); cols.append([C4(BN, k * Q(.85, 1.1)) for _ in range(32)])
b.loft('wrap', rows, cols)
b.loft('wrap', [[(x * w, y, .124 + z0 - .5 * (x * w) ** 2 * 6) for x in lin(1, -1, 9)] for y, w, z0 in ((.115, .030, -.004), (.085, .048, .022), (.055, .052, .052), (.034, .040, .084), (.022, .022, .104))], [[C4(BN, k)] * 9 for k in (1, 1.05, 1, .95, .9)], None, False)
for s in (-1, 1):
    b.tube('lacq', [(s * .050, .082, .126), (s * .056, .082, .139)], [.018, .015], 10, [C4((.012, .010, .008))] * 2); b.tube('wrap', [(s * .028, .106, .141), (s * .056, .110, .136), (s * .086, .094, .114)], [.008, .012, .008], 7, [C4(BN)] * 3)
    b.tube('wrap', [(s * (.085 + .115 * sin(t * 2.2)), .105 + .215 * t, -.01 + .06 * t * t) for t in lin(0, 1, 9)], [.026, .025, .023, .021, .018, .015, .011, .007, .001], 9, [C4(BN, .65 + .05 * i + .15 * (i % 2)) for i in range(9)])
    for k in range(4): spike(b, 'wrap', (s * (.014 + .012 * k), .026 - .001 * k, .208 - .020 * k), (0, -1, .1), .030 - .004 * k, .0060, (.9, .85, .7), 5)
b.done('hat_bone')
b = M(); b.tube('wrap', [(0, y, -.165 - .012 * sin((y - .95) * 6)) for y in lin(.95, 1.46, 14)], [.018 if i % 2 else .025 for i in range(14)], 8, [C4(BN, .9 + .2 * (i % 2)) for i in range(14)]); b.tube('wrap', [(0, 1.41, .148), (0, 1.32, .190), (0, 1.20, .205), (0, 1.10, .196)], [.020, .024, .020, .010], 8, [C4(BN)] * 4)
for i in range(7):
    y = 1.40 - i * .056; x = .165 + .050 * min(1, i / 2) - .006 * max(0, i - 4); f = .165 + .040 * min(1, i / 2); e = (1.0 if i < 5 else .78 if i == 5 else .60)
    for s in (-1, 1): b.tube('wrap', [(s * x * sin(t * pi), y + .03 * cos(t * pi) * -1 - .030 * sin(t * pi), -cos(t * pi) * (f if t > .5 else .172)) for t in lin(.03, .97 * e, 13)], [.0125, .0135, .014, .014, .014, .0135, .013, .0125, .012, .0115, .011, .0105, .010], 7, [C4(BN, Q(.85, 1.1)) for _ in range(13)])
up(b, .042); chest(b, 'wrap', (.055, .030, .018), -.004, 28, 0)
for s, c in SH:
    rev(b, 'wrap', [(1.350, .100, .7), (1.395, .112, .95), (1.440, .105, 1.05), (1.478, .076, 1.1), (1.496, .001, 1.1)], 18, BN, 1, 1, 0, lambda a, i: 1 + .05 * cos(a * 5)); D = b.p[('wrap', True)]; n = 18 * 5; D[0][-n:] = [[p[0] + c[0] + s * .015, p[1], p[2] + c[2]] for p in D[0][-n:]]
    for a, L in ((-.5, .09), (.35, .12), (1.15, .10)): spike(b, 'wrap', (c[0] + s * (.03 + .07 * cos(a)), 1.43 + .055 * sin(a) + .01, c[2]), (s * cos(a), sin(a) + .35, 0), L, .020, (.88, .82, .66), 7, (0, .02, 0))
b.done('rig_bone')

# ---- Frostjaw furs ----
FU, FT = (.115, .112, .115), (.36, .36, .37)
def fur(b, p, d, L, r, k=1.): p, d = np.array(p, float), np.array(d, float); d /= np.linalg.norm(d); d = d + RG.normal(0, .22, 3); b.tube('rag', [tuple(p - d * L * .15), tuple(p + d * L * .45), tuple(p + d * L - np.array((0, L * .30, 0)))], [r, r * .72, r * .04], 4, [C4(FU, .45 * k), C4(FU, 1.0 * k), C4(FT, 1.0 * k)])
b = M(); rev(b, 'rag', [(.010, .100, .5), (.05, .112, .7), (.10, .108, .8), (.145, .080, .9), (.165, .001, .9)], 20, FU, 1, 1.12, -.004)
for _ in range(210): a, h = Q(0, 6.283), Q(.0, 1.45); fur(b, (cos(a) * .104 * cos(h), .030 + .128 * sin(h), sin(a) * .116 * cos(h) - .004), (cos(a), .25 + sin(h) * .4, sin(a) - .5), Q(.030, .050), .011, Q(.75, 1.15))
b.loft('rag', [[(x * w, y, .108 + z0) for x in lin(-1, 1, 7)] for y, w, z0 in ((.140, .040, -.035), (.120, .046, .010), (.095, .040, .046), (.078, .030, .076), (.066, .018, .088))], [[C4(FU, k)] * 7 for k in (.7, .8, .95, 1.1, .5)], None, False); b.tube('lacq', [(0, .078, .186), (0, .072, .198)], [.012, .007], 8, [C4((.02, .02, .022))] * 2)
for s in (-1, 1):
    spike(b, 'rag', (s * .066, .135, -.005), (s * .35, 1, -.05), .095, .034, FU, 6); b.tube('tide', [(s * .034, .116, .128), (s * .040, .116, .146)], [.008, .004], 8, [C4((.35, .85, 1.5))] * 2); [spike(b, 'bone', (s * (.012 + .012 * k), .068, .184 - .022 * k), (0, -1, .05), .036 - .006 * k, .0065, (.92, .92, .90), 5) for k in range(3)]
    for k in range(26): fur(b, (s * .098, .03 - .13 * Q(0, 1), Q(-.06, .02)), (s, -.9, 0), Q(.035, .055), .012, Q(.75, 1.1))
b.done('hat_frost'); b = M()
b.loft('rag', [[(cos(a) * x, y, (f if sin(a) > 0 else k) * sin(a)) for a in circ(28)] for y, x, f, k in ((1.24, .238, .172, .185), (1.34, .240, .180, .182), (1.41, .196, .152, .152), (1.46, .115, .108, .108))], [[C4(FU, .6)] * 28] * 4)
for i in range(430): h = Q(0, 1); y = 1.24 + .22 * h; x, f = .238 - .11 * max(0, h - .45) * 1.9, .178 - .075 * max(0, h - .45) * 1.8; a = Q(0, 6.283); fur(b, (cos(a) * x, y, sin(a) * f), (cos(a), -.75, sin(a)), Q(.060, .095), .017, Q(.7, 1.15))
b.tube('gilt', [(-.055, 1.385, .188), (0, 1.372, .204), (.055, 1.385, .188)], .0045, 6, [C4((.7, .75, .85))] * 3); [b.tube('gilt', [(s * .055, 1.385, .183), (s * .056, 1.385, .196)], [.020, .014], 12, [C4((.7, .75, .85))] * 2) for s in (-1, 1)]; up(b, .048); b.done('rig_frost')

# ---- the Sun King ----
b = M(); GO = (1, 1, 1); [rev(b, 'gilt', P, 36, GO, 1, 1.12, -.004) for P in ([(.040, .104, .7), (.044, .111, 1), (.080, .112, 1.1), (.084, .105, .8)],)]; rev(b, 'rag', [(.050, .102, .7), (.10, .101, .9), (.14, .080, 1), (.158, .001, 1)], 24, (.32, .015, .02), 1, 1.12, -.004)
for k, a in enumerate(lin(.0, pi, 15)):   # a fan of rays standing behind the brow
    L = .175 if k % 2 == 0 else .115; d = np.array((cos(a), sin(a) * .95 + .1, 0)); p = np.array((0, .085, -.030)) + d * .085; s = np.array((-d[1], d[0], 0)); w = .012; V = [tuple(p + s * w), tuple(p - s * w), tuple(p + d * L), tuple(p + d * L * .4 + np.array((0, 0, .008))), tuple(p + d * L * .4 - np.array((0, 0, .008)))]; b.add('gilt', V, [[0, 3, 2], [3, 1, 2], [2, 4, 0], [2, 1, 4], [0, 1, 3], [1, 0, 4]], [(0, 0)] * 5, [C4(GO, k_) for k_ in (.8, .8, 1.3, 1, 1)], False)
for a in lin(.35, pi - .35, 7): b.tube('gem' if abs(a - pi / 2) < .1 else 'pearl', [(cos(a) * .110, .062, sin(a) * .124 - .004), (cos(a) * .121, .062, sin(a) * .136 - .004)], [.0115, .004], 9, [O1] * 2)
b.done('hat_sun')
b = M(); chest(b, 'gilt', GO, .008, 40, 0, lambda a, y: (.62, .55, .5)); 
for i in range(8):   # scales, each row over the one below
    y = 1.065 + i * .040; j = max(0, min(6, int(np.searchsorted([r[0] for r in CH], y)) - 1)); t = (y - CH[j][0]) / (CH[j + 1][0] - CH[j][0]); x, f, k = [CH[j][q] + (CH[j + 1][q] - CH[j][q]) * t + .014 for q in (1, 2, 3)]
    for a in circ(24) + (i % 2) * pi / 24:
        d = np.array((-sin(a) * x, 0, cos(a) * (f if sin(a) > 0 else k))); d /= np.linalg.norm(d); c = np.array((cos(a) * x, y, sin(a) * (f if sin(a) > 0 else k))); o = np.array((cos(a), 0, sin(a))); V = [tuple(c + d * u * .027 + np.array((0, v, 0)) + o * w) for u, v, w in ((-1, .030, 0), (1, .030, 0), (1, .0, .006), (.55, -.022, .009), (0, -.031, .010), (-.55, -.022, .009), (-1, 0, .006))]; b.add('gilt', V, [[0, 1, 2, 3, 4, 5, 6]], [(0, 0)] * 7, [C4(GO, Q(.8, 1.15) * q) for q in (.6, .6, 1, 1.2, 1.25, 1.2, 1)], False)
c = np.array((0, 1.325, .214)); b.loft('gilt', [[(cos(a) * r * (1 + (.16 if (j % 2 == 0) else 0) * (r > .06)), c[1] + sin(a) * r * (1 + (.16 if (j % 2 == 0) else 0) * (r > .06)), c[2] + z) for j, a in enumerate(circ(32))] for r, z in ((.092, -.016), (.084, .000), (.056, .006), (.050, .014), (.040, .017), (.001, .022))], [[C4(GO, k)] * 32 for k in (.6, 1.2, .8, 1.2, 1, 1.2)])
[pauldron(b, 'gilt', s, q, GO, .104, 5) for s, q in SH]; b.loft('rag', [[(x * w, y, -.165 - .06 * t - .012 * cos(x * 9)) for x in lin(-1, 1, 19)] for t, y, w in ((0, 1.49, .15), (.25, 1.28, .215), (.55, 1.00, .25), (.8, .78, .27), (1, .58, .28))], [[C4((.36, .012, .02), .9 + .35 * cos(x * 9)) for x in lin(-1, 1, 19)] for _ in range(5)], None, False); b.done('rig_sun')

# ---- epaulettes and a sash, for the ivory admiral ----
b = M()
for s, c in SH:
    b.loft('gilt', [[(c[0] + s * .012 + cos(a) * r, y, c[2] + sin(a) * r * .95) for a in circ(20)] for y, r in ((1.468, .058), (1.478, .062), (1.487, .054), (1.491, .001))], [[C4(GO, k)] * 20 for k in (.7, 1.1, 1.2, 1)])
    for a in lin(-2.0, 2.0, 22): p = (c[0] + s * (.012 + cos(a) * .060), 1.472, c[2] + sin(a) * .057); b.tube('gilt', [p, (p[0] + s * cos(a) * .012, 1.445, p[2] + sin(a) * .010), (p[0] + s * cos(a) * .014, 1.408, p[2] + sin(a) * .012)], [.0050, .0056, .0044], 5, [C4(GO, .8), O1, C4(GO, 1.2)])
b.loft('rag', [[(x + q * .030, y - q * .018, z + .004 * (1 - q * q)) for q in (-1, -.5, 0, .5, 1)] for x, y, z in ((.150, 1.445, .085), (.120, 1.38, .163), (.060, 1.27, .200), (.0, 1.17, .206), (-.075, 1.07, .192), (-.150, .99, .140), (-.200, .95, .060))], [[C4((.022, .055, .26), k) for k in (.8, 1.1, 1.2, 1.1, .8)]] * 7, None, False)
for i, (x, y) in enumerate(((.088, 1.235), (.120, 1.165), (.070, 1.150))): c = (x, y, .204 - x * .20); b.tube('gilt', [(c[0], c[1], c[2] - .002), (c[0], c[1], c[2] + .006)], [.020, .012], 10 if i else 5, [O1] * 2); b.tube('gem' if i == 0 else 'pearl', [(c[0], c[1], c[2] + .004), (c[0], c[1], c[2] + .011)], [.009, .003], 7, [O1] * 2)
b.done('rig_ivory')

# ---- the Devil's plate: black iron that never cooled ----
BK = (.040, .036, .038); LV = (1.5, .16, .008); b = M(); RR = chest(b, 'steel', BK, .012, 40, .03)
[b.tube('tide', [(x + .012 * sin(i * 2.4 + x * 30), y, .5 * 0 + z) for i, (y, z) in enumerate(((1.07, .176), (1.13, .188), (1.19, .198), (1.26, .206), (1.33, .205), (1.39, .186)))][a_:e_], .0042, 5, [C4(LV)] * (e_ - a_)) for x, a_, e_ in ((.055, 0, 5), (-.070, 1, 6), (.012, 3, 6), (-.030, 0, 3))]; [b.tube('tide', [(x0, y0 + .04, .196), ((x0 + x1) / 2 + .006, (y0 + y1) / 2 + .032, .204), (x1, y1 + .04, .190)], .0034, 5, [C4(LV)] * 3) for x0, y0, x1, y1 in ((.055, 1.16, .115, 1.21), (-.07, 1.24, -.012, 1.27), (-.03, 1.10, .055, 1.12), (-.07, 1.14, -.125, 1.11))]
for s, c in SH: pauldron(b, 'steel', s, c, BK, .108, 4); [spike(b, 'steel', (c[0] + s * (.02 + .075 * cos(a)), 1.44 + .06 * sin(a), c[2] + z), (s * cos(a), sin(a) + .4, z * 2), L, .019, (.10, .09, .09), 6, (0, .03, 0)) for a, L, z in ((.1, .13, 0), (.8, .16, 0), (.45, .10, .05), (.45, .10, -.05))]; b.tube('tide', [(c[0] + s * .112, 1.400, c[2] + z) for z in lin(-.07, .07, 7)], .0040, 5, [C4(LV)] * 7)
hem(b, 'steel', RR[0], .008, (.09, .08, .08)); b.loft('rag', [[(cos(a) * r, y, sin(a) * r * .98 - .012) for a in lin(-pi - .85, .85, 25)] for y, r in ((1.47, .108), (1.54, .128), (1.605, .158))], [[C4((.20, .008, .008), k)] * 25 for k in (.6, 1, 1.4)], None, False)
b.loft('rag', [[(x * w, y - .05 * abs(sin(x * 7)) * t, -.170 - .10 * t - .012 * cos(x * 11)) for x in lin(-1, 1, 23)] for t, y, w in ((0, 1.48, .15), (.25, 1.27, .22), (.55, .98, .26), (.8, .76, .29), (1, .50, .30))], [[C4((.10, .004, .004), .8 + .5 * cos(x * 11)) for x in lin(-1, 1, 23)] for _ in range(5)], None, False); b.done('rig_devil')
b = M(); rev(b, 'steel', [(-.030, .098, .6), (.020, .105, .8), (.070, .107, 1), (.112, .098, 1.1), (.150, .070, 1.2), (.172, .001, 1.2)], 28, BK, 1, 1.15, -.004, lambda a, i: 1 - .28 * (i == 0) * (sin(a) > .35)); b.tube('steel', [(0, .02, .124), (0, .08, .130), (0, .13, .098), (0, .172, .02), (0, .15, -.08)], [.006, .010, .010, .009, .006], 6, [C4((.10, .09, .09))] * 5); b.tube('steel', [(cos(a) * .110, .024 - .022 * abs(cos(a * 2)) , sin(a) * .127 - .002) for a in lin(.25, pi - .25, 15)], .0085, 6, [C4((.11, .10, .10))] * 15)
for s in (-1, 1):
    b.tube('wrap', [(s * (.078 + .150 * sin(t * 2.0)), .100 + .06 * t + .235 * t * t, .012 - .10 * sin(t * pi)) for t in lin(0, 1, 12)], [.030, .030, .028, .026, .024, .021, .018, .015, .012, .009, .005, .001], 9, [C4((.085 + .22 * (i / 11) ** 3, .055, .045), .8 + .3 * (i % 2)) for i in range(12)]); band(b, 'steel', .100, .036, .006, (.10, .09, .09), s * .078, .012); b.tube('tide', [(s * .030, .098, .121), (s * .055, .108, .110), (s * .075, .100, .092)], .0035, 5, [C4(LV)] * 3)
b.done('hat_devil')

# ---- weapons ----
def wrapped(b, y0, y1, r, col, n=9): m = int((y1 - y0) * 210); b.tube('haft', [(0, y0, 0), (0, (y0 + y1) / 2, 0), (0, y1, 0)], [r * .9, r, r * 1.05], 10, [C4((.10, .06, .035))] * 3); b.tube('wrap', [(cos(a) * r * 1.02, y0 + (y1 - y0) * j / m, sin(a) * r * 1.02) for j in range(m + 1) for a in [j / m * n * 2 * pi]], .0042, 5, [C4(col)] * (m + 1))
b = M(); b.tube('steel', [(0, y, 0) for y in (-.13, .10, .12, .40, .47)], [.012, .0125, .0135, .013, .016], 10, [C4(DARK, 1.6)] * 5); wrapped(b, -.24, .10, .0160, (.16, .05, .025), 16); knob(b, -.262, .024, (.9, .9, .9)); [band(b, 'gilt', y, .0165, .008) for y in (.115, .30, .455)]
for a in circ(7): V = [(.012, .470), (.050, .492), (.078, .545), (.060, .572), (.050, .615), (.012, .632)]; c, s = cos(a), sin(a); t = .0042; v = [(c * r - s * t * q, y, s * r + c * t * q) for q in (-1, 1) for r, y in V]; b.add('steel', v, [[0, 1, 2, 3, 4, 5], [11, 10, 9, 8, 7, 6]] + [[j, 6 + j, 6 + (j + 1) % 6, (j + 1) % 6] for j in range(6)], [(p[0] * 4, p[1] * 4) for p in v], [C4(STEEL, k) for k in (.6, .9, 1.5, .9, 1.2, .6)] * 2, False)
b.tube('steel', [(0, .46, 0), (0, .55, 0), (0, .64, 0)], [.019, .023, .017], 12, [C4(DARK, 1.6)] * 3); spike(b, 'steel', (0, .635, 0), (0, 1, 0), .075, .017, STEEL, 8); b.done('w_mace')
b = M(); blade(b, 1.12, .034, .0062, .0, (.88, .90, .94), .12, 'steel', .13, 18); wrapped(b, -.27, .115, .0160, (.035, .045, .10), 22); knob(b, -.295, .030, (1, 1, 1)); band(b, 'gilt', -.085, .019, .008)
for s in (-1, 1):
    P = [(0, .125, 0), (0, .135, s * .06), (0, .165, s * .13), (0, .205, s * .185)]; b.tube('steel', P, [.013, .011, .009, .008], 8, [C4(STEEL, .8)] * 4); [ring(b, 'gilt', (0, .205 + dy, s * (.185 + dz)), .012, .0042, 'x', 12, 6) for dy, dz in ((.017, .0), (-.006, .018), (.022, .020), (.0, .0))]
b.done('w_clay')
b = M(); ASH = (.36, .22, .11); b.tube('haft', [(0, y, 0) for y in lin(-.95, 1.10, 10)], .0165, 10, [C4(ASH, .85 + .25 * (i % 2)) for i in range(10)]); b.tube('steel', [(0, .98, 0), (0, 1.10, 0), (0, 1.16, 0), (0, 1.19, 0)], [.0195, .0195, .013, .009], 10, [C4(DARK, 2)] * 4); [plate(b, 'steel', [(.72, z - .006), (1.0, z - .007), (1.0, z + .007), (.72, z + .006)], .0012, (.3, .3, .32), 0) for z in (-.018, .018)]
rows = [[(0, y, -w), (.0085 * q, y, 0), (0, y, w), (-.0085 * q, y, 0)] for y, w, q in ((1.17, .010, 1), (1.22, .026, 1), (1.30, .021, .9), (1.42, .011, .6), (1.50, .0008, .1))]; b.loft('steel', rows, [[C4(STEEL, k) for k in (1.5, .7, 1.5, .7)]] * 5); wrapped(b, -.14, .12, .0185, (.20, .09, .04), 14); wrapped(b, .42, .60, .0185, (.20, .09, .04), 10); b.done('w_pike')
b = M(); b.tube('haft', [(0, y, 0) for y in lin(-.80, .92, 9)], .0175, 10, [C4((.17, .075, .035), .85 + .25 * (i % 2)) for i in range(9)]); plate(b, 'steel', [(.60, -.018), (.585, -.05), (.52, -.165), (.60, -.205), (.72, -.222), (.84, -.205), (.90, -.165), (.835, -.060), (.82, -.018)], .0048, STEEL, 0); plate(b, 'steel', [(.655, .016), (.70, .10), (.66, .185), (.755, .115), (.775, .016)], .0055, (.45, .46, .49), 0); plate(b, 'steel', [(.525, -.166), (.60, -.206), (.72, -.223), (.84, -.206), (.897, -.166), (.84, -.190), (.72, -.206), (.60, -.190)], .0025, (1.0, 1.02, 1.06), 0)
b.tube('steel', [(0, .56, 0), (0, .88, 0), (0, .93, 0)], [.0215, .0215, .015], 8, [C4(DARK, 1.8)] * 3); spike(b, 'steel', (0, .91, 0), (0, 1, 0), .33, .0165, STEEL, 4); [band(b, 'gilt', y, .0225, .009) for y in (.565, .87)]; b.tube('rag', [(0, .55, 0), (.0, .50, .0), (0, .42, 0)], [.022, .036, .044], 12, [C4((.42, .02, .015), k) for k in (.8, 1, 1.2)]); wrapped(b, -.12, .12, .0195, (.32, .05, .03), 14); b.done('w_halb')
b = M(); WD = (.26, .115, .045); prof = [(.10, .017, .015), (.16, .030, .014), (.24, .040, .0135), (.50, .046, .013), (.74, .050, .0125), (.795, .040, .011), (.81, .001, .001)]; b.loft('haft', [[(cos(a) * x, y, sin(a) * z) for a in circ(16)] for y, z, x in prof], [[C4(WD, .9 + .3 * sin(y * 40 + 3 * a) ** 2) for a in circ(16)] for y, z, x in prof])
for s in (-1, 1):
    for i in range(8):
        y = .215 + i * .068; h = .031; z0, z1 = s * .036, s * Q(.082, .092); V = [(0.0055, y - h, z0), (-.0055, y - h, z0), (0, y - h * .8, z1 - s * .012), (0, y - .3 * h, z1), (0, y + .35 * h, z1 - s * .004), (0, y + h * .85, z1 - s * .014), (.0055, y + h, z0), (-.0055, y + h, z0), (.006, y, (z0 + z1) / 2), (-.006, y, (z0 + z1) / 2)]
        b.add('lacq', V, [[0, 2, 8], [2, 3, 8], [3, 4, 8], [4, 5, 8], [5, 6, 8], [6, 0, 8], [1, 9, 2], [2, 9, 3], [3, 9, 4], [4, 9, 5], [5, 9, 7], [7, 9, 1]], [(0, 0)] * 10, [C4((.020, .022, .030), k) for k in (1, 1, 3.5, 5, 4.5, 3.5, 1, 1, 1.6, 1.6)], False)
    b.tube('rope', [(.0, .175, s * .043), (0, .78, s * .053)], .0045, 5, [C4((.55, .42, .24))] * 2)
for y, c in ((.30, (.55, .05, .02)), (.42, (.02, .20, .22)), (.54, (.62, .32, .04)), (.66, (.55, .05, .02))): b.loft('wrap', [[(cos(a) * .0152, y + q, sin(a) * .040) for a in circ(16)] for q in (-.020, .020)], [[C4(c, 1.1)] * 16] * 2)
wrapped(b, -.16, .115, .0165, (.45, .34, .18), 20); b.tube('rope', [(0, -.16, 0), (.02, -.21, .01), (.035, -.25, .0), (.02, -.21, -.012), (0, -.16, 0)], .0035, 5, [C4((.50, .06, .03))] * 5); b.done('w_macua')
b = M(); [barrel(b, 'steel', (cos(a) * .0190, -.005, sin(a) * .0190), (0, 1, 0), .235, [(0, .0085), (.04, .0100), (.96, .0092), (1, .0098)], col=(.30, .30, .33), bore=.66) for a in circ(6) + pi / 6]; band(b, 'gilt', .222, .0305, .007, n=24); band(b, 'gilt', .02, .0310, .012, n=24); b.loft('gilt', [[(cos(a) * r, y, sin(a) * r * k) for a in circ(18)] for y, r, k in ((-.050, .016, 1.4), (-.030, .025, 1.2), (-.005, .029, 1), (.004, .026, 1))], [[C4((.82, .82, .82))] * 18] * 4)
pgrip(b, (.10, .045, .022), .9); ring(b, 'gilt', (0, -.03, .064), .026, .0036, 'x', 16, 6); b.tube('steel', [(0, -.016, .046), (0, -.038, .066)], [.005, .004], 6, [C4((.4, .4, .42))] * 2); b.tube('steel', [(0, -.045, -.022), (0, -.02, -.044), (0, .012, -.044), (0, .018, -.034)], [.007, .007, .007, .005], 7, [C4((.5, .5, .53))] * 4); b.done('w_pepper')
b = M(); stock(b, [(.46, .010, .012, .010, 0), (.44, .012, .019, .016, 0), (.10, .018, .021, .019, 0), (.0, .029, .024, .023, 0), (-.06, .040, .020, .024, .1), (-.10, .055, .017, .022, .3), (-.17, .076, .018, .028, .3), (-.27, .100, .021, .046, .1), (-.34, .114, .022, .054, .05), (-.350, .116, .003, .010, 0)], .8); buttplate(b, -.342, .115, .0230, .055); PB = [(math.copysign(1, t) * .27 * sin(abs(t) * 1.2) / sin(1.2), .425 - .12 * (1 - cos(abs(t) * 1.2)) / (1 - cos(1.2)), .004) for t in lin(-1, 1, 21)]; b.loft('haft', [[(x, y + cos(g) * .0085, z + sin(g) * (.017 - .008 * abs(i - 10) / 10)) for g in circ(8)] for i, (x, y, z) in enumerate(PB)], [[C4((.42, .22, .07), .8 + .3 * (i % 3 == 0))] * 8 for i in range(21)]); b.tube('rope', [PB[0], (-.12, .275, -.012), (0, .235, -.018), (.12, .275, -.012), PB[-1]], .0032, 5, [C4((.80, .72, .55))] * 5)
def box(b, mat, x, y0, y1, z0, z1, col): V = [(sx * x, y, z) for y in (y0, y1) for z in (z0, z1) for sx in (-1, 1)]; b.add(mat, V, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], [(p[0] * 4 + p[2] * 4, p[1] * 4) for p in V], [C4(col, k) for k in (.8, .9, 1.1, 1.2) * 2], False)
box(b, 'haft', .019, .085, .355, -.125, -.014, (.30, .13, .05)); [box(b, 'gilt', .0205, y - .006, y + .006, -.127, -.013, (1, 1, 1)) for y in (.10, .22, .34)]; [b.tube('haft', [(s * .024, -.03, .012), (s * .026, .05, -.065), (s * .026, .14, -.165)], [.007, .008, .007], 7, [C4((.18, .08, .035))] * 3) for s in (-1, 1)]; b.tube('haft', [(-.045, .14, -.168), (.045, .14, -.168)], .0095, 9, [C4((.18, .08, .035))] * 2); [b.tube('steel', [(-.027, y, z), (.027, y, z)], .0045, 6, [C4((.6, .6, .6))] * 2) for y, z in ((.05, -.065), (-.02, .004))]; b.tube('steel', [(0, .42, -.012), (0, .485, -.012)], [.005, .0006], 6, [C4(STEEL)] * 2); b.done('w_chuko')
b = M(); BZ = (.52, .50, .34); barrel(b, 'gilt', (0, -.05, -.012), (0, 1, 0), .64, [(0, .020), (.03, .046), (.10, .049), (.12, .055), (.15, .055), (.17, .047), (.42, .043), (.44, .050), (.47, .050), (.49, .040), (.84, .034), (.90, .037), (.95, .056), (1, .058)], n=22, col=BZ, bore=.62); knob(b, -.062, .018, BZ); b.tube('steel', [(0, .06, -.062), (0, .075, -.068)], [.006, .003], 7, [C4((.1, .1, .1))] * 2)
for s in (-1, 1): b.tube('gilt', [(s * .04, .24, -.012), (s * .072, .24, -.012)], [.013, .012], 10, [C4(BZ)] * 2); b.tube('iron', [(s * .064, .24, -.012), (s * .062, .235, .030), (s * .02, .225, .062)], [.011, .010, .010], 8, [C4(DARK, 1.5)] * 3)
stock(b, [(.26, .052, .012, .010, 0), (.24, .054, .028, .017, 0), (.0, .050, .030, .024, 0), (-.06, .054, .025, .027, .1), (-.10, .066, .020, .025, .3), (-.16, .084, .021, .030, .3), (-.26, .108, .026, .052, .1), (-.34, .121, .027, .062, .05), (-.355, .123, .003, .010, 0)], .7); buttplate(b, -.346, .122, .0280, .063); guard(b); b.done('w_swivel')

# ---- what grows on the ground ----
LF, LT = (.045, .115, .050), (.16, .26, .10)
def sword(b, p, az, el, L, w, bend, c0=LF, c1=LT, mat='leaf'):
    d = np.array((cos(az) * cos(el), sin(el), sin(az) * cos(el))); s = np.array((-sin(az), 0, cos(az))); p = np.array(p, float); R, C = [], []
    for t in lin(0, 1, 5): q = p + d * L * t - np.array((0, bend * L * t * t, 0)); wd = w * (1 - t ** 1.6) + .0008; u = np.cross(s, d) * wd * .35; R.append([tuple(q - s * wd + u), tuple(q), tuple(q + s * wd + u)]); C.append([(*[c0[i] + (c1[i] - c0[i]) * t for i in range(3)], .5 + .5 * t)] * 3)
    b.loft(mat, R, C, [[(0, t), (.5, t), (1, t)] for t in lin(0, 1, 5)], False)
def pine(b, y, S=1.):
    n = 16; rows, cols = [], []
    for i, t in enumerate(lin(0, 1, 15)): r = .068 * S * (sin(pi * (.10 + .82 * t)) ** .55); rows.append([(cos(a) * r * (1 + .10 * (((j + i) % 2) * 2 - 1)), y + .20 * S * t, sin(a) * r * (1 + .10 * (((j + i) % 2) * 2 - 1))) for j, a in enumerate(circ(n))]); cols.append([C4((.60, .30, .035) if (i + j) % 2 else (.24, .15, .035), Q(.85, 1.1) * (.8 + .3 * t)) for j in range(n)])
    b.loft('fruit', [[(0, y - .002, 0)] * n] + rows + [[(0, y + .20 * S, 0)] * n], [[C4((.2, .12, .03))] * n] + cols + [[C4((.10, .14, .04))] * n])
    for k in range(20): sword(b, (0, y + .19 * S, 0), k * 2.4, .45 + 1.0 * k / 20, (.13 + .05 * (k % 3)) * S, .011 * S, .25)
b = M(); pine(b, 0); b.done('fr_pine')
b = M(); [sword(b, (0, .01, 0), k * 2.4 + Q(-.1, .1), .30 + .85 * (k / 30), Q(.60, .85), .026, .30) for k in range(30)]; b.tube('leaf', [(0, 0, 0), (0, .34, 0)], .018, 6, [C4(LF)] * 2); b.done('pf_pine')
def melon(b, y=.145):
    n = 28; b.loft('fruit', [[(cos(a) * .165 * sin(h) * (1 + .012 * cos(a * 10)), y - cos(h) * .145, sin(a) * .200 * sin(h)) for a in circ(n)] for h in lin(.02, pi - .02, 13)], [[C4((.020, .070, .018) if sin(a * 10 + .8 * sin(h * 9)) > .1 else (.16, .30, .06), Q(.9, 1.1)) for a in circ(n)] for h in lin(0, pi, 13)])
b = M(); melon(b); b.tube('leaf', [(0, .15, -.195), (.02, .18, -.225), (.05, .17, -.25)], [.010, .007, .005], 6, [C4(LF)] * 3); b.done('fr_melon')
b = M()
for k in range(5):
    a = k * 1.256 + Q(-.2, .2); P = [(cos(a + .35 * sin(t * 4)) * t * .95, .03 + .05 * abs(sin(t * 7)), sin(a + .35 * sin(t * 4)) * t * .95) for t in lin(.05, 1, 9)]; b.tube('leaf', P, .009, 5, [C4(LF, 1.3)] * 9)
    for i in range(1, 9): p = np.array(P[i]); h = Q(.08, .17); w = Q(.10, .15); g = Q(0, 6.28); b.tube('leaf', [tuple(p), tuple(p + (0, h, 0))], .004, 4, [C4(LF, 1.4)] * 2); V = [tuple(p + np.array((cos(g + x) * r * w, h + .02 * sin(3 * x) - .02 * r, sin(g + x) * r * w))) for x, r in [(j / 10 * 2 * pi, 1 if j % 2 == 0 else .62) for j in range(10)]] + [tuple(p + (0, h + .015, 0))]; b.add('leaf', V, [[j, (j + 1) % 10, 10] for j in range(10)], [(.5, .5)] * 11, [(*LT, .9)] * 10 + [(*LF, .7)], False)
b.done('pf_melon')
def coco(b, n=22):
    H = lin(.02, 2.45, 13); col = lambda a, h: C4((.150, .078, .032), .75 + .30 * sin(a * 9 + 3 * sin(h * 5)) + Q(-.12, .12)); shell = [[(cos(a) * .078 * sin(h) * (1 + .018 * sin(a * 11 + h * 7)), .082 - cos(h) * .082, sin(a) * .078 * sin(h) * (1 + .018 * sin(a * 11 + h * 7))) for a in circ(n)] for h in H]
    y1 = shell[-1][0][1]; r1 = .078 * sin(H[-1]); ring = lambda r, y: [(cos(a) * r, y, sin(a) * r) for a in circ(n)]; W = (.80, .76, .66)
    b.loft('fruit', shell, [[col(a, h) for a in circ(n)] for h in H]); b.loft('fruit', [ring(r1, y1), ring(r1 - .004, y1 + .001), ring(r1 - .013, y1 + .0005), ring(r1 - .017, y1 - .010), ring(.001, y1 - .011)], [[C4((.10, .05, .02))] * n, [C4(W)] * n, [C4(W)] * n, [C4(W, .85)] * n, [C4((.62, .66, .62))] * n])
b = M(); coco(b); b.done('fr_coc')
b = M()
for k in range(5):
    s = (k - 2) * .30; P = []; R = []; cc = []
    for i, t in enumerate(lin(0, 1, 11)): z = .035 + .150 * t; y = .150 - .20 * t + .105 * t * t; x = sin(s) * (z + .02); P.append((x, y + .010 * (k % 2), z * cos(s) - .06)); R.append(.0065 if i < 2 else .0065 if i == 10 else .0205 * sin(pi * (.16 + .74 * (i - 1) / 9)) ** .5); cc.append(C4((.30, .32, .05) if i < 2 else (.12, .07, .03) if i > 9 else (.78, .52, .045), Q(.93, 1.05)))
    b.tube('fruit', P, R, 7, cc)
b.tube('fruit', [(0, .175, -.045), (0, .155, -.030), (0, .140, -.012)], [.012, .020, .014], 8, [C4((.16, .10, .04)), C4((.30, .28, .05)), C4((.40, .36, .05))]); b.done('fr_ban')
def drag(b, y=.0, S=1.):
    n = 14; b.loft('fruit', [[(cos(a) * .070 * S * sin(h), y + (.090 - cos(h) * .090) * S, sin(a) * .070 * S * sin(h)) for a in circ(n)] for h in lin(.02, pi - .02, 10)], [[C4((.62, .018, .115), .8 + .3 * sin(a * 3 + h * 4)) for a in circ(n)] for h in range(10)])
    for i in range(5):
        for k in range(5): h = .55 + i * .50; a = k * 1.2566 + i * .63; r = .068 * S * sin(h); sword(b, (cos(a) * r, y + (.09 - cos(h) * .09) * S, sin(a) * r), a, .5 + .16 * i, (.055 + .010 * i) * S, .017 * S, -.15, (.60, .03, .10), (.30, .42, .06), 'fruit')
b = M(); drag(b); b.done('fr_dragon')
b = M()
for k in range(9):
    a = k * .698 + Q(-.15, .15); R0 = Q(.32, .58); H = Q(.95, 1.35); P = [(cos(a) * R0 * t ** 1.5, H * sin(min(1.0, t) * 2.0) * .95, sin(a) * R0 * t ** 1.5) for t in lin(0, 1, 10)]
    for g in circ(3): b.loft('leaf', [[tuple(np.array(p) + np.array((cos(g + a) * r, .3 * r * sin(g), sin(g + a) * r))) for r in (0, .030 + .010 * (i % 2))] for i, p in enumerate(P)], [[(*LF, .7), (*LT, .9)]] * 10, [[(0, i / 9), (1, i / 9)] for i in range(10)], False)
b.done('pf_dragon')
bl.save(sys.argv[1] + '/rig.blend')
