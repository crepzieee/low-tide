"""The player's brig, version 2: 34 m hull, chunky bevelled planks, painted bands, gilt carving. Axes: +z bow, y up from the keel, decks at 4.0 and 6.45, floats at about 2.2.
Colours are real surface colours; the wood shader only adds grain. usage: gen_brig.py <blend dir> [font.ttf]"""
import sys, math, numpy as np, bl, shiplib as sl, bpy, os
from mathutils import Matrix, Vector
from shiplib import Soup, tube, line, take, frame
BL = sys.argv[1]; FONT = sys.argv[2] if len(sys.argv) > 2 else None; bl.reset(); sl.seed(7); R = sl.R; pi = math.pi; H = 17.; DK, QD, HD = 4.0, 6.45, 1.5; ZQ = -7.6
KIND = os.environ.get('HULL', 'brig'); FA = KIND in ('sloop', 'schooner'); GA = KIND == 'galleon'   # fore-and-aft rigged and plain, or a galleon with a poop, stern galleries and three masts
B = 5.05 if GA else 4.55; PU = 2.3 if GA else 0.; PD = QD + PU; ZP = -13.35
T = Matrix.Translation; X = lambda a: Matrix.Rotation(a, 4, 'X'); Y = lambda a: Matrix.Rotation(a, 4, 'Y'); Z = lambda a: Matrix.Rotation(a, 4, 'Z'); SC = lambda *s: Matrix.Diagonal((*s, 1)); UP = X(-pi / 2)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
TZ = lambda z: (z + H) / (2 * H)
def keel(z): t = TZ(z); return 2.9 * np.clip((t - .78) / .22, 0, 1) ** 2 + .9 * np.clip((.12 - t) / .12, 0, 1) ** 2
def lift(z): return 1.05 * (2 * TZ(z) - .9) ** 2
def base(z): return 4.18 + lift(z)
def sheer(z): t = TZ(z); return base(z) + 1.26 + 1.5 * ss(.300, .262, t) + (.05 if FA else 1.25 if GA else .55) * ss(.80, .85, t) + PU * ss(.125, .100, t)
def half(z, y):
    t = TZ(z); full = B * (1 - np.clip((t - .60) / .42, 0, 1) ** 2.3) * (1 - (.17 if GA else .24) * np.clip((.30 - t) / .30, 0, 1) ** 1.6); yy = np.clip((y - keel(z)) / 4.2, 0, 1.9)
    sec = np.where(yy < 1, np.sqrt(np.clip(1 - (1 - np.clip(yy, 0, 1)) ** 2.3, 0, 1)), 1 - (.17 if GA else .10) * (yy - 1) ** 1.4); v = .34 + .66 * (1 - np.clip((t - .70) / .30, 0, 1)); return np.maximum(full * sec ** (1 / v), .05)
hw = lambda z, y: float(half(z, y))
# ---- palette (linear) ----
TAR, WALE, OAK, HONEY, RAIL = (.105, .070, .050), (.050, .036, .030), (.255, .135, .066), (.52, .285, .120), (.20, .088, .042); CREAM, TEAL, RED, IVORY = (.62, .43, .19), (.018, .155, .165), (.30, .038, .026), (.66, .58, .43)
def tint(c, k=.12, h=.05): g = 1 + R.uniform(-k, k); w = R.uniform(-h, h); return [c[0] * g * (1 + w), c[1] * g, c[2] * g * (1 - w), 1]
edge = lambda c, k=1.42: [min(x * k + .012, 1.) for x in c[:3]] + [1]
class Wood(Soup):
    """Boxes with worn, lighter corners. uv: 2 m along the grain, 1 m across."""
    def box(s, m, sx, sy, sz, c=None, ends=True, b=None):
        c = list(c or tint(OAK)); c = c if len(c) == 4 else c + [1]; b = min(sx, sy) * .16 if b is None else b; b = min(b, .035); x, y, z = sx / 2, sy / 2, sz / 2; u0, v0 = R.uniform(0, 1, 2); P = lambda a, d, e: (m @ Vector((a, d, e)))[:]; e = edge(c)
        ring = [(x, -y + b), (x, y - b), (x - b, y), (-x + b, y), (-x, y - b), (-x, -y + b), (-x + b, -y), (x - b, -y)]; per = 0; zb = z - (b if ends else 0)
        for i in range(8):
            p, q = ring[i], ring[(i + 1) % 8]; w = math.hypot(q[0] - p[0], q[1] - p[1]); s.quad([P(*p, -zb), P(*q, -zb), P(*q, zb), P(*p, zb)], [(u0 - z / 2, v0 + per), (u0 - z / 2, v0 + per + w), (u0 + z / 2, v0 + per + w), (u0 + z / 2, v0 + per)], e if i % 2 else c); per += w
        if ends:
            k = lambda p: (p[0] * (1 - b / x), p[1] * (1 - b / y))
            for d in (1, -1):
                for i in range(8): p, q = ring[i], ring[(i + 1) % 8]; f = [P(*p, d * zb), P(*q, d * zb), P(*k(q), d * z), P(*k(p), d * z)]; s.quad(f[::d], [(u0, v0), (u0, v0 + .05), (u0 + .02, v0 + .05), (u0 + .02, v0)], e)
                r = [P(*k(p), d * z) for p in ring]; dk = [q * .62 for q in c[:3]] + [1]
                for a, b_, c_, d_ in ((0, 1, 2, 3), (0, 3, 4, 7), (4, 5, 6, 7)): f = [r[a], r[b_], r[c_], r[d_]]; s.quad(f[::d], [(u0, v0), (u0 + .03, v0), (u0 + .03, v0 + .1), (u0, v0 + .1)], dk)
def beam(s, p, q, w, h, c=None, up=(0, 1, 0), roll=0, ends=True, b=None): m, L = frame(p, q, up, roll); s.box(m, w, h, L, c, ends, b)
def lathe(prof, mat, m=Matrix(), n=14, c=IVORY, name='l'): return sl.lathe(name, prof, mat, m, n, (*c[:3], 1))
Wd, Pt, Gd = Wood(), Wood(), Wood()   # bare wood, painted wood, gilt
class Mix:   # pick the soup from the colour
    def __getitem__(s, c): return Gd if c is GOLD else Pt if any(c is k for k in (CREAM, TEAL, RED, IVORY)) else Wd
GOLD = (1., 1., 1.); M = Mix(); put = lambda c, *a, **k: beam(M[c], a[0], a[1], a[2], a[3], tint(c, .0 if c is GOLD else .10), **k); block = lambda c, m, x, y, z, **k: M[c].box(m, x, y, z, tint(c, 0 if c is GOLD else .10), **k)
def flush():
    for S_, n, mat in ((Wd, 'wood', 'plank'), (Pt, 'paint', 'paint'), (Gd, 'gilt', 'gold')):
        if S_.v: S_.out(n, mat); S_.__init__()
ports = (.5, 4.2) if KIND == 'sloop' else (-2.9, .5, 4.2, 7.9); GATE = 2.35
# ---- hull skin ----
NL = 13; rows = [(lambda z, k=k: keel(z) + (base(z) - keel(z)) * (k / NL) ** .94) for k in range(NL + 1)] + [(lambda z, k=k: np.minimum(base(z) + .27 * k, sheer(z))) for k in (1, 2, 3)] + [(lambda z, k=k: np.minimum(base(z) + .81 + .25 * k, sheer(z))) for k in range(1, 22 if GA else 12)]
CUT = sorted([p + s * .56 for p in ports for s in (-1, 1)] + [GATE - .60, GATE + .60])
def skin(S, side, r0, r1, z0, z1, c, off):
    zz = [z0 + .004] + [q for q in CUT if z0 + .05 < q < z1 - .05] + [z1 - .004]; zz = [a + (b - a) * i / m for a, b in zip(zz[:-1], zz[1:]) for m in (max(1, math.ceil((b - a) / 1.25)),) for i in range(m)] + [zz[-1]]; n = len(zz) - 1; u0, v0 = R.uniform(0, 1, 2); e = edge(c, 1.5); TH = .13
    for i in range(n):
        a, b = zz[i], zz[i + 1]; ya0, ya1, yb0, yb1 = (float(f(z)) for z, f in ((a, r0), (a, r1), (b, r0), (b, r1))); ym = (ya0 + yb1) / 2; zm = (a + b) / 2
        if any(abs(zm - p) < .57 for p in ports):
            if ym < 4.63: ya1, yb1 = min(ya1, 4.24), min(yb1, 4.24)
            else: ya0, yb0 = max(ya0, 5.02), max(yb0, 5.02)
        if abs(zm - GATE) < .61: ya1, yb1 = min(ya1, 4.05), min(yb1, 4.05)
        if min(ya1 - ya0, yb1 - yb0) < .035: continue
        g = .018; q = lambda z, y, o: (side * (hw(z, y) + o), y, z); uv = lambda z, v: (u0 + z / 2, v0 + v); f = lambda P, U, col, flip=False: S.quad(P[::-1] if (side > 0) ^ flip else P, U[::-1] if (side > 0) ^ flip else U, col); h = ya1 - ya0
        f([q(a, ya0 + g, off), q(b, yb0 + g, off), q(b, yb1 - g, off), q(a, ya1 - g, off)], [uv(a, 0), uv(b, 0), uv(b, h), uv(a, h)], c)
        f([q(a, ya1 - g, off), q(b, yb1 - g, off), q(b, yb1, off - .035), q(a, ya1, off - .035)], [uv(a, h), uv(b, h), uv(b, h + .03), uv(a, h + .03)], e); f([q(a, ya0, off - .035), q(b, yb0, off - .035), q(b, yb0 + g, off), q(a, ya0 + g, off)], [uv(a, -.03), uv(b, -.03), uv(b, 0), uv(a, 0)], [x * .6 for x in c[:3]] + [1])
        ins = Pt if ym > DK else Wd; ci = tint(RED if ym > DK else OAK, .10); ci = ci if ym > DK else [x * .75 for x in ci[:3]] + [1]; o = off - TH; P = [q(a - .02, ya0 - .02, o), q(b + .02, yb0 - .02, o), q(b + .02, yb1 + .02, o), q(a - .02, ya1 + .02, o)]; ins.quad(P if side > 0 else P[::-1], [uv(a, 0), uv(b, 0), uv(b, h), uv(a, h)] if side > 0 else [uv(a, 0), uv(b, 0), uv(b, h), uv(a, h)][::-1], ci)
for side in (-1, 1):
    for k in range(len(rows) - 1):
        z = -H - R.uniform(0, 3)
        while z < H:
            L = R.uniform(3.4, 6.2); z0, z1 = max(z, -H), min(z + L, H); z += L
            if z1 - z0 < .3: continue
            if k < 5: S_, c, off = Wd, tint(TAR, .16), R.uniform(-.01, .012)
            elif k in (9, 12): S_, c, off = Wd, tint(WALE, .08), .055
            elif k < NL: S_, c, off = Wd, tint(OAK, .22, .10), R.uniform(-.012, .016)
            elif k < NL + 3: S_, c, off = Pt, tint(CREAM, .06, .02), R.uniform(-.004, .006)
            elif FA and k < NL + 5: S_, c, off = Wd, tint(HONEY, .16, .07), R.uniform(-.004, .008)
            else: S_, c, off = Pt, tint(TEAL, .13, .05), R.uniform(-.004, .008)
            skin(S_, side, rows[k], rows[k + 1], z0, z1, c, off)
    # mouldings, wales and the rail follow the curve of the hull
    def along(c, f, w, h, o, z0=-H, z1=H - .02, step=1.1, gate=False):
        zs = np.arange(z0, z1 - .01, step)
        for a in zs:
            b = min(a + step + .01, z1)
            if gate and a < GATE + .62 and b > GATE - .62: 
                for p, q in ((a, GATE - .62), (GATE + .62, b)):
                    if q - p > .06: put(c, (side * (hw(p, float(f(p))) + o), float(f(p)), p), (side * (hw(q, float(f(q))) + o), float(f(q)), q), w, h, ends=False)
                continue
            put(c, (side * (hw(a, float(f(a))) + o), float(f(a)), a), (side * (hw(b, float(f(b))) + o), float(f(b)), b), w, h, ends=False)
    FA or along(GOLD, lambda z: base(z) - .005, .085, .075, .035); along(GOLD, lambda z: base(z) + .81, .085, .075, .035, gate=True); along(WALE, lambda z: rows[9](z), .10, .10, .06); along(WALE, lambda z: rows[13](z) - .11, .10, .10, .06)
    along(RAIL, lambda z: sheer(z) + .05, .36, .13, -.07, gate=True); FA or along(GOLD, lambda z: sheer(z) - .07, .06, .05, .03, gate=True); along(OAK, lambda z: 0 * z + DK + .09, .16, .18, -.24, -7.6, 14.5, gate=True)
    for z in np.arange(-15.4, 15.4, 1.55):   # frames inside
        if abs(z - GATE) < .7: continue
        ys = np.linspace(float(keel(z)) + .3, DK - .1, 6); P = [(side * (hw(z, y) - .20), y, z) for y in ys]
        for a, b in zip(P[:-1], P[1:]): put(OAK, a, b, .20, .20, up=(0, 0, 1), ends=False)
        if z > ZQ and all(abs(z - p) > .75 for p in ports): put(RED, (side * (hw(z, DK) - .20), DK, z), (side * (hw(z, float(sheer(z))) - .18), float(sheer(z)), z), .15, .17, up=(0, 0, 1), ends=False)
    for p in ports:   # port frames, a red lid hauled up
        x = hw(p, 4.6); a = [(side * (x + .03), 4.24, p - .62), (side * (x + .03), 4.24, p + .62), (side * (hw(p, 5.02) + .03), 5.02, p + .62), (side * (hw(p, 5.02) + .03), 5.02, p - .62)]
        for q, r in zip(a, a[1:] + a[:1]): put(RED, q, r, .16, .10, up=(1, 0, 0))
        m = T((side * (hw(p, 5.02) + .34), 5.27, p)) @ Z(side * .62); block(TEAL, m, .74, .07, 1.12); block(RED, m @ T((0, -.05, 0)), .60, .05, .98)
        for s in (-1, 1): block(WALE, m @ T((-.05 * side, .045, s * .36)), .56, .025, .07)
        lathe([(0, .11), (.02, .11), (.05, .07), (.06, 0)], 'gold', m @ T((side * .10, .04, 0)) @ UP, 12, GOLD)
    for s in (-1, 1): z = GATE + s * .66; x = hw(z, 4.6) - .06; put(RAIL, (side * x, DK, z), (side * (hw(z, 5.4) - .06), float(sheer(z)) + .22, z), .24, .16, up=(0, 0, 1)); lathe([(0, .10), (.05, .13), (.13, .13), (.20, .08), (.24, .0)], 'gold', T((side * (hw(z, 5.4) - .06), float(sheer(z)) + .22, z)) @ UP, 12, GOLD)
    for i in range(8): y = 1.5 + i * .34; put(RAIL, (side * (hw(GATE, y) + .06), y, GATE - .34), (side * (hw(GATE, y) + .06), y, GATE + .34), .12, .07)
    # shroud boards and iron chains
    for z0, z1 in ((-3.0, 1.0), (7.0, 10.4)):
        f = lambda z: float(base(z)) + .84; put(WALE, (side * (hw(z0, f(z0)) + .18), f(z0), z0), (side * (hw(z1, f(z1)) + .18), f(z1), z1), .42, .11)
    # anchor beam and anchor at the bow
    z = 13.2; put(OAK, (side * (hw(z, 6.3) - .4), 6.55, z), (side * (hw(z, 6.3) + 1.25), 6.85, z + .55), .28, .28); lathe([(0, .19), (.04, .19), (.07, .1), (.08, 0)], 'gold', T((side * (hw(z, 6.3) + 1.25), 6.85, z + .55)) @ Y(side * pi / 2), 12, GOLD)
    ax = side * (hw(z, 5) + 1.0); az = z + .45; tube('anc', line((ax, 6.6, az), (ax, 4.35, az), 3), [.07, .075, .08, .095], 'iron', 7); tube('fl', [(ax, 4.35 + .55 * (abs(t) ** 1.6), az + t * .85) for t in np.linspace(-1, 1, 9)], [.03, .06, .08, .09, .10, .09, .08, .06, .03], 'iron', 7); put(RAIL, (ax - .75, 6.32, az), (ax + .75, 6.32, az), .15, .15)
    for t in (-1, 1): m = T((ax, 4.80, az + t * .80)) @ X(-t * .75); S = Soup(); S.box(m, .26, .05, .34, [1, 1, 1, 1]); S.out('fluke', 'iron')
    tube('ring', [(ax + math.cos(a) * .15, 6.72 + math.sin(a) * .15, az) for a in np.linspace(0, 2 * pi, 13)], .028, 'iron', 5)
for a in np.arange(-H, 16.4, 1.5): put(TAR, (0, float(keel(a)) - .14, a), (0, float(keel(a + 1.5)) - .14, a + 1.52), .40, .56, ends=False)
stem = [(0, 2.35 + t * 5.3, H - .15 + 1.9 * math.sin(t * 1.5) + .55 * t * t) for t in np.linspace(0, 1, 11)]
for i, (p, q) in enumerate(zip(stem[:-1], stem[1:])): put(TAR if i < 2 else WALE, p, q, .44 - .012 * i, .62 - .02 * i, up=(1, 0, 0), ends=False)
for y in np.arange(2.2, float(sheer(16.9)), .27):   # beakhead: solid timber between the bow planking and the stem
    w = hw(16.95, y) * 2; c = TAR if y < 3 else WALE if y < 4.6 else OAK if y < 5.2 else TEAL
    if w > .12: put(c, (-w / 2 - .02, y, 17.0), (w / 2 + .02, y, 17.0), .16, .265)
    t = min(max((y - 2.35) / 5.3, 0), 1); z = H - .15 + 1.9 * math.sin(t * 1.5) + .55 * t * t
    if y < 6.4: put(WALE if y < 4.6 else RAIL, (0, y, 16.9), (0, y, z), .26, .265)
# ---- decks ----
def deck(y, z0, z1, hole=lambda x, z: False, inset=.13, c2=1., w=.31, tone=HONEY):
    for i in range(-15, 16):
        x = i * w; z = z0 - R.uniform(0, 3)
        while z < z1:
            L = R.uniform(3.0, 5.6); a, b = max(z, z0), min(z + L, z1); z += L
            if b - a < .1: continue
            n = max(1, round((b - a) / .8)); run = None; c = tint(tone, .15, .07); c = [q * c2 for q in c[:3]] + [1]; dy = R.uniform(-.006, .006)
            for j in range(n + 1):
                p, q = a + (b - a) * j / n, a + (b - a) * (j + 1) / n; ok = j < n and abs(x) + w / 2 < min(hw(p, y), hw(q, y)) - inset + .2 and not hole(x, (p + q) / 2)
                if ok: run = (run[0], q) if run else (p, q)
                elif run: Wd.box(T((x, y - .04 + dy, (run[0] + run[1]) / 2)), w - .008, .08, run[1] - run[0] - .008, c, ends=False, b=.012); run = None
    for m in np.arange(z0 + .5, z1, 1.6):
        h = hw(m, y) - .15
        for a, b in ([(-h, h)] if not hole(-1.5, m) else [(-h, -2.5), (-.5, h)]): put(OAK, (a, y - .19, m), (b, y - .19, m), .20, .22, ends=False)
HX0, HX1, HZ0, HZ1 = -2.38, -.62, 3.2, 7.0; hatch = lambda x, z: HX0 < x < HX1 and HZ0 < z < HZ1
deck(HD, -15.4, 13.2, c2=.62); deck(DK, -H + .1, 16.95, hatch); deck(QD, -H + .1, ZQ + .05)
if GA: deck(PD, -H + .1, ZP + .05)
# ---- cabin front and stern ----
def wall(z, y0, y1, doors=(), pane=None, w=.33, c=OAK, S=Wd):
    x = -5.
    while x < 5.:
        xm = x + w / 2; x += w
        if abs(xm) > min(hw(z, y0 + .2), hw(z, y1)) - .02: continue
        sp = [(y0, y1)]
        for d in doors:
            if abs(xm - d[0]) < d[1]: sp = [(d[2], y1)]
        if pane and any(abs(xm - p) < pane[3] for p in pane[0]): sp = [(y0, pane[1]), (pane[2], y1)]
        for a, b in sp: beam(S, (xm, a, z), (xm, b, z), w - .006, .11, tint(c, .16, .07), up=(0, 0, 1), ends=False, b=.016)
wall(ZQ, DK, QD - .08, [(0, .66, 6.10)], None, .33, TEAL, Pt)
for s in (-1, 1): put(GOLD, (s * .72, DK, ZQ + .05), (s * .72, 6.12, ZQ + .05), .15, .16, up=(0, 0, 1)); put(CREAM, (s * 1.28, DK, ZQ + .05), (s * 1.28, QD - .25, ZQ + .05), .18, .14, up=(0, 0, 1)); block(TEAL, T((s * 1.02, DK + 1.02, ZQ + .33)) @ Y(s * 1.15), .62, 1.96, .07); [block(CREAM, T((s * 1.02, DK + y, ZQ + .33)) @ Y(s * 1.15) @ T((0, 0, .04)), .44, .72, .03) for y in (.55, 1.42)]
for i in range(9): a = pi * i / 9; b = pi * (i + 1) / 9; put(GOLD, (math.cos(a) * .74, 6.06 + math.sin(a) * .26, ZQ + .07), (math.cos(b) * .74, 6.06 + math.sin(b) * .26, ZQ + .07), .13, .14, up=(0, 0, 1))
h = hw(ZQ, QD); put(RAIL, (-h, QD - .10, ZQ + .10), (h, QD - .10, ZQ + .10), .34, .22); put(GOLD, (-h + .15, QD - .26, ZQ + .09), (h - .15, QD - .26, ZQ + .09), .10, .08)
ZS = -H; PX = [-.95, 0, .95] if FA else [q * .92 for q in range(-3, 4)] if GA else [-2.22, -1.11, 0, 1.11, 2.22]
[put(OAK, (-hw(ZS, y), y, ZS + .05), (hw(ZS, y), y, ZS + .05), .12, .235, up=(0, 1, 0)) for y in np.arange(1.0, DK, .24)]; wall(ZS + .04, DK, QD - .05, (), (PX, 4.72, 5.98, .38), .185, TEAL, Pt); GA and wall(ZS + .04, QD, PD, (), (PX, 7.02, 8.28, .38), .184, RED, Pt); wall(ZS + .04, PD, 8.25 + PU, c=TEAL, S=Pt)
S = Soup(); [S.box(T((x, 5.35 + q, ZS + .04)), .76, 1.26, .03, [1, 1, 1, 1]) for x in PX for q in ((0, PU) if GA else (0,))]; S.out('pane', 'pane')
def light(x):   # arched lights with gilt frames and lead bars
    for s in (-1, 1): put(GOLD, (x + s * .40, 4.68, ZS - .06), (x + s * .40, 5.72, ZS - .06), .085, .12, up=(0, 0, 1))
    for i in range(6): a, b = pi * i / 6, pi * (i + 1) / 6; put(GOLD, (x + math.cos(a) * .40, 5.72 + math.sin(a) * .30, ZS - .06), (x + math.cos(b) * .40, 5.72 + math.sin(b) * .30, ZS - .06), .085, .12, up=(0, 0, 1))
    for q in (-.13, .13): put(WALE, (x + q, 4.7, ZS), (x + q, 6.0, ZS), .035, .05, up=(0, 0, 1))
    for y in (5.03, 5.38, 5.72): put(WALE, (x - .38, y, ZS), (x + .38, y, ZS), .035, .05)
def shifted(dy, f, *a):   # the same carving again, one storey up
    n = [len(q.v) for q in (Wd, Pt, Gd)]; k = len(sl.parts); f(*a)
    for q, i in zip((Wd, Pt, Gd), n): q.v[i:] = [(p[0], p[1] + dy, p[2]) for p in q.v[i:]]
    for o in sl.parts[k:]:
        for v in o.data.vertices: v.co.z += dy
[light(x) for x in PX]; GA and [shifted(PU, light, x) for x in PX]
def post(x): lathe([(0, .13), (.10, .13), (.13, .08), (.75, .095), (1.45, .07), (1.50, .12), (1.62, .13), (1.64, 0)], 'gold', T((x, 4.55, ZS - .10)) @ UP, 12, GOLD)
PO = [(a + b) / 2 for a, b in zip(PX[:-1], PX[1:])]; PO = [PX[0] - (PO[0] - PX[0]), *PO, PX[-1] + (PO[0] - PX[0])]; [post(x) for x in PO]; GA and [shifted(PU, post, x) for x in PO]
for y, w, hh, c, dz in ((DK - .10, .34, .30, RAIL, -.12), (4.45, .30, .14, CREAM, -.14), (4.56, .12, .08, GOLD, -.26), (6.24, .30, .14, CREAM, -.14), (6.36, .14, .09, GOLD, -.27), (7.55, .16, .10, GOLD, -.07)) + (((4.45 + PU, .30, .14, CREAM, -.14), (4.56 + PU, .12, .08, GOLD, -.26), (6.24 + PU, .30, .14, CREAM, -.14), (6.36 + PU, .14, .09, GOLD, -.27), (7.55 + PU, .16, .10, GOLD, -.07)) if GA else ()): h = hw(ZS, y) + .06; put(c, (-h, y, ZS + dz), (h, y, ZS + dz), w, hh)
WS = hw(ZS, 7.9 + PU) / 3.36
def crest(x): u = abs(x) / (3.6 * WS); return 8.05 + .22 * math.exp(-(u * 2.1) ** 2) if FA else 8.35 + PU + 1.15 * math.exp(-(u * 2.1) ** 2) + .18 * u
xs = np.linspace(-3.55 * WS, 3.55 * WS, 23)
for a, b in zip(xs[:-1], xs[1:]):
    y = min(crest(a), crest(b)); put(TEAL, ((a + b) / 2, 7.9 + PU, ZS), ((a + b) / 2, y, ZS), (b - a) - .006, .13, up=(0, 0, 1), ends=False); put(GOLD, (a, crest(a) + .04, ZS), (b, crest(b) + .04, ZS), .22, .13)
def scroll(cx, cy, z, r, s, turns=1.6, th=.075, mat='gold', c=GOLD): P = [(cx + s * math.cos(a) * r * (1 - .80 * k), cy + math.sin(a) * r * (1 - .80 * k), z) for k, a in ((k, pi * .5 - k * turns * 2 * pi) for k in np.linspace(0, 1, 26))]; tube('scr', P, np.linspace(th * .6, th, 26), mat, 6, 2., (*c, 1))
def carving():
  for s in (-1, 1): scroll(s * 3.35 * WS, 8.62, ZS - .02, .36, -s, 1.5, .09); scroll(s * 1.75, 8.18, ZS - .10, .27, s); scroll(s * 2.55, 7.98, ZS - .10, .20, -s)
  lathe([(0, .46), (.05, .46), (.09, .38), (.10, .33), (.13, .30), (.16, .18), (.17, 0)], 'gold', T((0, 8.78, ZS - .06)) @ Y(pi), 24, GOLD)
  for i in range(12): a = i / 12 * 2 * pi; put(GOLD, (math.cos(a) * .40, 8.78 + math.sin(a) * .40, ZS - .09), (math.cos(a) * (.66 if i % 2 else .56), 8.78 + math.sin(a) * (.66 if i % 2 else .56), ZS - .07), .11, .06, up=(0, 0, 1))
FA or shifted(PU, carving)
NAMES = {'sloop': {'skip': 'Skipjack'}, 'schooner': {'gull': 'Quick Gull'}, 'galleon': {'queen': "Queen's Ransom"}}.get(KIND, {'tide': 'Low Tide', 'ox': 'Red Ox', 'widow': 'Black Widow'}); PLATE = []
for key, words in NAMES.items() if FONT else ():
    cu = bpy.data.curves.new('nm', 'FONT'); cu.body = words; cu.font = bpy.data.fonts.load(FONT); cu.size = .92 if len(words) < 12 else .78; cu.extrude = .035; cu.bevel_depth = .012; cu.bevel_resolution = 0; cu.align_x = 'CENTER'; cu.resolution_u = 3; o = bpy.data.objects.new('nm', cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); V = [(-v.co.x, v.co.y + 6.72 + PU, ZS - .10 - v.co.z) for v in me.vertices]; F = [list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); PLATE.append(bl.mesh('name_' + key, V, F, 'gold', None, [[1, 1, 1, 1]] * len(V), smooth=False))
def lantern(p, s=1., hang=False):
    m = T(p) @ SC(s, s, s) @ UP; lathe([(0, 0), (0, .10), (.05, .20), (.10, .22), (.14, .20)], 'gold', m, 6, GOLD); lathe([(.14, .185), (.62, .225)], 'pane', m, 6, GOLD); lathe([(.62, .26), (.66, .27), (.70, .20), (.86, .11), (.90, .12), (.94, .07), (1.04, .05), (1.08, 0)], 'gold', m, 6, GOLD)
    for i in range(6): a = i / 6 * 2 * pi; q = lambda r, y: T(p) @ Vector((math.cos(a) * r * s, y * s, math.sin(a) * r * s)); tube('lb', [q(.20, .12), q(.24, .64)], .018 * s, 'gold', 4, 2., (*GOLD, 1))
for x, y, s in ((0, 8.75, 1.25),) if FA else ((-2.75 * WS, 8.95 + PU, 1.15 + PU * .15), (0, 9.85 + PU, 1.5 + PU * .15), (2.75 * WS, 8.95 + PU, 1.15 + PU * .15)): lantern((x, y, ZS - .32), s); tube('arm', [(x, y - .75, ZS - .02), (x, y - .55, ZS - .30), (x, y + .02, ZS - .32)], .055, 'iron', 6)
# ---- stairs, rails ----
def stairs(x, y0, y1, z0, z1, w):
    n = int(round((y1 - y0) / .27))
    for i in range(n): t = (i + .5) / n; block(HONEY, T((x, y0 + (y1 - y0) * (i + 1) / n - .04, z0 + (z1 - z0) * t)) @ Y(pi / 2), abs(z1 - z0) / n + .06, .08, w)
    for s in (-1, 1): put(RAIL, (x + s * w / 2, y0 - .05, z0), (x + s * w / 2, y1 - .1, z1), .11, .30)
stairs(-1.5, HD, DK, HZ0 + .05, HZ1 - .35, 1.4)
for s in (-1, 1): stairs(s * 2.75, DK, QD, -4.55, ZQ + .1, 1.25)
BAL = [(0, .075), (.06, .075), (.07, .045), (.14, .040), (.24, .078), (.33, .070), (.44, .036), (.52, .050), (.56, .036), (.66, .058), (.70, .058)]
def rail(pts, h=.92, step=.36, foot=True):
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = Vector(a), Vector(b); put(RAIL, a + Vector((0, h, 0)), b + Vector((0, h, 0)), .21, .12); foot and put(RAIL, a + Vector((0, .05, 0)), b + Vector((0, .05, 0)), .17, .10); n = max(2, int((b - a).length / step)); k = (h - .12) / .70
        for t in (np.arange(n) + .5) / n: p = a.lerp(b, t); lathe([(q * k + .08, r) for q, r in BAL], 'lacq', T(p) @ UP, 8, IVORY)
def newel(x, y, z, h=1.08): put(RAIL, (x, y, z), (x, y + h, z), .23, .23, up=(0, 0, 1)); lathe([(0, .09), (.03, .13), (.12, .15), (.21, .11), (.26, .03), (.27, 0)], 'gold', T((x, y + h, z)) @ UP, 12, GOLD)
rail([(-2.0, QD, ZQ - .02), (2.0, QD, ZQ - .02)]); [newel(x, QD, ZQ - .02) for x in (-2.06, 2.06)]
rail([(HX0 - .06, DK, HZ1 + .12), (HX1 + .06, DK, HZ1 + .12)], .86) if False else None; rail([(HX1 + .10, DK, HZ1 + .1), (HX1 + .10, DK, HZ0)], .86); rail([(HX0 - .10, DK, HZ1 + .1), (HX0 - .10, DK, HZ0)], .86); [newel(x, DK, z, .98) for x in (HX0 - .1, HX1 + .1) for z in (HZ0, HZ1 + .1)]; rail([(HX0 - .1, DK, HZ0), (HX1 + .1, DK, HZ0)], .86)
for s in (-1, 1):
    for q in () if FA else (np.linspace(-16.6, -13.7, 3), np.linspace(-12.7, -8.4, 4)) if GA else (np.linspace(-16.6, -8.4, 5),): rail([(s * (hw(z, 7.6 + (PU if z < ZP else 0)) - .08), float(sheer(z)) + .08, z) for z in q], .50, .40, False)
def poop():   # the deck above the wheel: a great cabin with a painted front, one stair up to it
    h = hw(ZP, PD); wall(ZP, QD, PD - .08, [(0, .62, QD + 1.86)], ([-1.7, 1.7], QD + .75, QD + 1.65, .36), .33, RED, Pt); S = Soup(); [S.box(T((x, QD + 1.2, ZP)), .74, .92, .03, [1, 1, 1, 1]) for x in (-1.7, 1.7)]; S.out('pane', 'pane')
    for x in (-1.7, 1.7):
        for a, b in (((x - .39, QD + .72), (x + .39, QD + .72)), ((x + .39, QD + .72), (x + .39, QD + 1.68)), ((x + .39, QD + 1.68), (x - .39, QD + 1.68)), ((x - .39, QD + 1.68), (x - .39, QD + .72))): put(GOLD, (*a, ZP + .07), (*b, ZP + .07), .09, .10, up=(0, 0, 1))
        put(WALE, (x, QD + .72, ZP + .05), (x, QD + 1.68, ZP + .05), .04, .05, up=(0, 0, 1)); put(WALE, (x - .38, QD + 1.2, ZP + .05), (x + .38, QD + 1.2, ZP + .05), .04, .05)
    block(TEAL, T((0, QD + .92, ZP - .02)), 1.2, 1.84, .08); [block(CREAM, T((sx * .29, QD + y, ZP + .03)), .42, .66, .03) for sx in (-1, 1) for y in (.50, 1.32)]; [put(GOLD, (sx * .66, QD, ZP + .05), (sx * .66, QD + 1.9, ZP + .05), .13, .15, up=(0, 0, 1)) for sx in (-1, 1)]; put(GOLD, (-.72, QD + 1.92, ZP + .05), (.72, QD + 1.92, ZP + .05), .13, .15)
    put(RAIL, (-h, PD - .10, ZP + .10), (h, PD - .10, ZP + .10), .34, .22); put(GOLD, (-h + .15, PD - .26, ZP + .09), (h - .15, PD - .26, ZP + .09), .10, .08); stairs(3.05, QD, PD, ZP + 2.75, ZP + .1, 1.0); rail([(-h + .3, PD, ZP - .02), (2.45, PD, ZP - .02)]); newel(2.5, PD, ZP - .02)
def quarter(s):   # a glazed gallery hung on each quarter, as on every galleon worth robbing
    z0, z1 = -16.75, -13.9; X = lambda z, y: s * (hw(z, y) + .02)
    for lo, hi, out in ((4.35, 6.35, .82), (4.35 + PU, 6.35 + PU, .70)):
        zs = np.linspace(z0, z1, 4)
        for y, t, w, c in ((lo, .20, .10, RAIL), (lo + .62, .12, .06, GOLD), (hi, .20, .12, RAIL), (hi - .14, .10, .07, GOLD)): block(c, T((X(-15.3, y) + s * (out / 2 + .08 + w / 2), y, (z0 + z1) / 2)), out + w, t, z1 - z0 + w * 2)
        block(TEAL, T((X(-15.3, lo) + s * (out - .10), lo + .32, (z0 + z1) / 2)), .10, .56, z1 - z0); [block(TEAL, T((X(-15.3, lo) + s * (out / 2 + .06), lo + .32, z)), out - .06, .56, .10) for z in (z0 + .05, z1 - .05)]
        S = Soup(); S.box(T((X(-15.3, lo) + s * (out - .12), lo + 1.24, (z0 + z1) / 2)), .03, 1.16, z1 - z0 - .1, [1, 1, 1, 1]); [S.box(T((X(-15.3, lo) + s * (out / 2 + .06), lo + 1.24, z)) @ Y(pi / 2), .03, 1.16, out - .06, [1, 1, 1, 1]) for z in (z0 + .06, z1 - .06)]; S.out('pane', 'pane')
        for z in zs: lathe([(0, .10), (.08, .10), (.12, .06), (.6, .075), (1.1, .055), (1.16, .10), (1.2, .10)], 'gold', T((X(-15.3, lo) + s * (out - .07), lo + .66, z)) @ UP, 9, GOLD)
        for z in np.linspace(z0, z1, 10): put(WALE, (X(-15.3, lo) + s * (out - .09), lo + .68, z), (X(-15.3, lo) + s * (out - .09), hi - .15, z), .035, .05, up=(0, 0, 1))
        put(WALE, (X(-15.3, lo) + s * (out - .09), lo + 1.25, z0), (X(-15.3, lo) + s * (out - .09), lo + 1.25, z1), .035, .05)
    for k in range(5): f = 1 - k / 5; block(TEAL if k % 2 else GOLD, T((X(-15.3, 4) + s * (.32 * f + .16), 4.18 - k * .22, -15.3 - .1 * k)), .64 * f + .2, .22, (z1 - z0) * (.35 + .6 * f))   # the drop underneath
    for k in range(4): f = 1 - k / 4; block(RAIL if k % 2 else TEAL, T((X(-15.3, 8.8) + s * (.31 * f + .16), 6.55 + PU + k * .14, -15.3)), .62 * f + .2, .14, (z1 - z0) * (.45 + .55 * f))
if GA:
    poop(); [quarter(s) for s in (-1, 1)]
    for s in (-1, 1):   # a second tier of guns, lids shut
        for p in (-5.2, -1.2, 2.35, 6.05, 9.6): block(WALE, T((s * (hw(p, 3.42) + .05), 3.42, p)) @ Z(-s * .08), .12, .84, 1.12); block(RED, T((s * (hw(p, 3.42) + .10), 3.42, p)) @ Z(-s * .08), .10, .66, .92); lathe([(0, .13), (.03, .13), (.07, .07), (.08, 0)], 'gold', T((s * (hw(p, 3.42) + .15), 3.42, p)) @ Y(s * pi / 2), 10, GOLD)
# ---- on deck ----
block(OAK, T((0, QD + .10, -9.55)), .95, .20, .75); put(RAIL, (0, QD + .1, -9.65), (0, QD + .98, -9.65), .42, .34, up=(0, 0, 1)); block(TEAL, T((0, QD + .58, -9.47)), .30, .58, .05); block(GOLD, T((0, QD + 1.04, -9.65)), .52, .10, .44)
lathe([(0, .30), (.06, .30), (.10, .22), (.60, .17), (.72, .26), (.80, .28), (.84, .24)], 'plank', T((1.35, QD, -8.75)) @ UP, 12, RAIL); lathe([(.82, .27), (.86, .29), (.92, .27), (.94, .22)], 'gold', T((1.35, QD, -8.75)) @ UP, 16, GOLD); lathe([(.92, .225), (.925, .0)], 'paint', T((1.35, QD, -8.75)) @ UP, 16, IVORY)
for z, r in ((1.2, .62),) if KIND == 'sloop' else ((1.2, .62), (10.4, .56)):   # mast steps, belaying rails with pins
    lathe([(0, r), (.10, r), (.16, r - .08), (.30, r - .14), (.32, .30)], 'plank', T((0, DK, z)) @ UP, 14, WALE)
    for s in (-1, 1): put(RAIL, (s * .95, DK, z - .75), (s * .95, DK + 1.0, z - .75), .19, .19, up=(0, 0, 1))
    put(RAIL, (-1.25, DK + .90, z - .75), (1.25, DK + .90, z - .75), .24, .12)
    for i in range(7): x = -1.02 + i * .34; lathe([(-.24, .022), (.05, .026), (.07, .045), (.18, .05), (.26, .03), (.27, 0)], 'plank', T((x, DK + .92, z - .75)) @ UP, 7, HONEY); (i % 2 == 0) and [tube('coil', [(x + math.cos(a) * (.10 + .01 * k), DK + .62 + math.sin(a) * .20, z - .75 + .10 + .025 * k) for a in np.linspace(0, 2 * pi, 11)], .022, 'rope', 4, .4) for k in range(3)]
for x, z in ((-2.9, 11.6), (2.5, 12.6), (3.2, -6.2)):   # flaked rope on deck
    P = [(x + math.cos(a) * r, DK + .04 + .055 * j, z + math.sin(a) * r) for j in range(3) for a, r in ((a, .16 + .30 * a / (6 * pi)) for a in np.linspace(0, 6 * pi, 38))]; tube('flake', P, .035, 'rope', 5, .4)
bx = 0.; put(RAIL, (-.55, DK, 9.0), (-.55, DK + 1.75, 9.0), .16, .16, up=(0, 0, 1)); put(RAIL, (.55, DK, 9.0), (.55, DK + 1.75, 9.0), .16, .16, up=(0, 0, 1)); put(TEAL, (-.80, DK + 1.80, 9.0), (.80, DK + 1.80, 9.0), .26, .14); put(GOLD, (-.6, DK + 1.90, 9.0), (.6, DK + 1.90, 9.0), .12, .07); lathe([(0, .03), (.03, .08), (.12, .11), (.26, .15), (.36, .22), (.37, .19), (.2, .1)], 'gold', T((0, DK + 1.70, 9.0)) @ X(pi / 2), 16, GOLD)
S = Wood()   # hatch grating forward
for i in range(8): beam(Wd, (.55, DK + .10, 5.2 + i * .30), (2.35, DK + .10, 5.2 + i * .30), .09, .07, tint(RAIL)); beam(Wd, (.62 + i * .24, DK + .12, 5.05), (.62 + i * .24, DK + .12, 7.45), .09, .06, tint(RAIL))
for p, q in (((.45, 5.0), (2.45, 5.0)), ((2.45, 5.0), (2.45, 7.5)), ((2.45, 7.5), (.45, 7.5)), ((.45, 7.5), (.45, 5.0))): put(OAK, (p[0], DK + .10, p[1]), (q[0], DK + .10, q[1]), .22, .24)
lathe([(0, .74), (.10, .74), (.14, .66), (.16, 0)], 'plank', T((0, DK - .02, 13.0)) @ UP, 16, WALE)
for s in (-1, 1): lantern((s * 1.62, QD - 1.02, ZQ + .38), .75); tube('br', [(s * 1.62, QD - .30, ZQ + .1), (s * 1.62, QD - .16, ZQ + .38), (s * 1.62, QD - .24, ZQ + .38)], .03, 'iron', 5)
lantern((0, float(sheer(16.4)) + (.95 if FA else .75 if GA else .57), 16.9), 1.0)
# cabin: bunk, chart table, shelves of rolled charts
for z in np.linspace(-15.9, -14.0, 7): block(HONEY, T((2.35, 4.46, z)) @ Y(pi / 2), .30, .06, 1.05)
block(RED, T((2.35, 4.60, -15.0)), 1.0, .20, 2.0); block(IVORY, T((2.35, 4.74, -15.75)), .8, .16, .42)
for x in (1.80, 2.90): put(RAIL, (x, 4.55, -16.0), (x, 4.55, -13.9), .10, .34); [put(RAIL, (x, DK, z), (x, 5.05, z), .13, .13, up=(0, 0, 1)) for z in (-16, -13.9)]
for i in range(5): Wd.box(T((-1.92 + i * .26, 4.84, -12.6)), .255, .07, 1.9, tint(HONEY))
for x in (-1.95, -.85): [put(RAIL, (x, DK, z), (x, 4.82, z), .12, .12, up=(0, 0, 1)) for z in (-13.4, -11.8)]
block(IVORY, T((-1.40, 4.885, -12.55)) @ Y(.12), .85, .012, 1.25, b=0.001)
for i in range(4): lathe([(0, .045), (.8, .045)], 'paint', T((-2.0 + i * .1, 4.93, -11.85)) @ Y(pi / 2 + .1 * i), 7, IVORY)
# ---- figurehead: a tentacle rearing up out of the bow, gilt suckers ----
def tentacle(P, r0, r1, suck=1, c=TEAL):
    n = len(P); rad = np.linspace(r0, r1, n); tube('ten', P, rad, 'paint', 12, 2., (*[x * 1.35 for x in c], 1))
    for i in range(1, n - 1, 1):
        p = Vector(P[i]); d = (Vector(P[i + 1]) - Vector(P[i - 1])).normalized(); o = Vector((1, 0, 0)).cross(d).normalized() * suck
        for s in (-1, 1): v = (o + Vector((s * .52, 0, 0))).normalized(); m = Matrix.Translation(p + v * rad[i] * .90) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4(); k = rad[i] * .42; lathe([(0, k), (.35 * k, k * 1.05), (.55 * k, k * .8), (.35 * k, k * .4), (.3 * k, 0)], 'gold', m, 8, GOLD)
def beak():   # the long galleon beak: a knee, curved head rails each side, a gilt scroll and a crown on the end
    K = [(0, 4.3 + 2.2 * t ** 1.5, 17.3 + 5.2 * t) for t in np.linspace(0, 1, 10)]
    for i, (a, b) in enumerate(zip(K[:-1], K[1:])): put(WALE, a, b, .34 - .012 * i, 1.0 - .07 * i, up=(1, 0, 0), ends=False)
    for s in (-1, 1):
        for y0, y1, g in ((5.0, 6.35, 0), (5.9, 6.75, 1), (6.8, 7.1, 0)):
            Q = [(s * ((hw(16.8, y0) + .05) * (1 - t) ** .8 + .14), y0 + (y1 - y0) * t - .5 * math.sin(pi * t), 16.8 + 5.4 * t) for t in np.linspace(0, 1, 10)]; [put(GOLD if g else RAIL, a, b, .16, .15, ends=False) for a, b in zip(Q[:-1], Q[1:])]
        for t in (.2, .4, .6, .8): x = (hw(16.8, 6) + .05) * (1 - t) ** .8 + .14; put(TEAL, (s * x, 5.0 + 1.35 * t - .5 * math.sin(pi * t), 16.8 + 5.4 * t), (s * x, 6.8 + .3 * t - .5 * math.sin(pi * t), 16.8 + 5.4 * t), .12, .14, up=(0, 0, 1))
        for i in range(9): z = 17.2 + i * .42; x = (hw(16.8, 6) + .05) * (1 - (z - 16.8) / 5.4) ** .8; put(HONEY, (-x, 5.55 + (z - 16.8) * .16, z), (x, 5.55 + (z - 16.8) * .16, z), .20, .06) if s > 0 else None
    tube('scr', [(0, 6.75 + .72 * (1 - .8 * k) * math.sin(-pi / 2 + k * 10.5) + .72, 22.6 + .72 * (1 - .8 * k) * math.cos(-pi / 2 + k * 10.5)) for k in np.linspace(0, 1, 34)], np.linspace(.30, .13, 34), 'gold', 9, 2., (*GOLD, 1)); tube('scr', [(0, 5.4, 21.2), (0, 6.0, 22.1), (0, 6.75, 22.6)], [.12, .26, .30], 'gold', 9, 2., (*GOLD, 1))
def billet():   # a plain working bow: one small gilt scroll
    tube('scr', [(0, 7.0 + .40 * (1 - .8 * k) * math.sin(-pi / 2 + k * 9.6) + .40, 18.35 + .40 * (1 - .8 * k) * math.cos(-pi / 2 + k * 9.6)) for k in np.linspace(0, 1, 26)], np.linspace(.15, .07, 26), 'gold', 8, 2., (*GOLD, 1)); put(WALE, (0, 5.2, 17.6), (0, 7.05, 18.4), .26, .5, up=(1, 0, 0))
if GA: beak()
if FA: billet()
P = [(0, 4.6 + 3.2 * t ** 1.25, 17.55 + 2.7 * math.sin(t * 1.9) - .5 * t) for t in np.linspace(0, 1, 12)]; cx, cy = P[-1][1], P[-1][2]; P += [(0, cx + .78 * math.sin(a) * (1 - k * .78), cy + .78 - .78 * math.cos(a) * (1 - k * .78)) for k, a in ((k, k * 2 * pi * 1.35) for k in np.linspace(.06, 1, 17))]; KIND == 'brig' and tentacle(P, .40, .07, -1)
for s in (-1, 1) if KIND == 'brig' else (): tentacle([(s * (hw(min(z, 16.9), y) + .10 + .05), y, z) for z, y in ((16.9 - 3.9 * t, 5.2 + .55 * math.sin(t * 5.5)) for t in np.linspace(0, 1, 15))], .24, .05, 1)
flush(); hull = take(); rope_ = hull.pop('rope'); iron = hull.pop('iron'); o = bl.join(KIND + '_plank', [hull[k] for k in ('plank', 'paint', 'lacq', 'gold', 'pane')]); o.name = o.data.name = KIND + '_plank'; iron.name = iron.data.name = 'iron_'; FARO = o.copy(); FARO.data = o.data.copy(); bpy.context.scene.collection.objects.link(FARO); FARO.name = FARO.data.name = KIND + '_plank_far'; sl.parts.append(rope_)
# ---- masts, yards, rigging ----
MC, TC = (.40, .235, .115, 1), (.30, .155, .07, 1); MAIN, FORE = (31.5, 0) if KIND == 'sloop' else (29.5, 27.0) if FA else (33.4, 29.6) if GA else (28.8, 25.2)
def mast(z, y0, y1, r, lean, tops):
    at = lambda y: Vector((0, y, z - lean * (y - DK) / 24)); tube('mast', [at(y) for y in np.linspace(y0, tops, 6)], np.linspace(r, r * .78, 6), 'spar', 14, 2., MC); q = at(0) + Vector((0, 0, r * 1.15)); up = lambda y: at(y) + Vector((0, 0, r * 1.15)); tube('top', [up(y) for y in np.linspace(tops - 1.9, y1, 6)], np.linspace(r * .66, r * .26, 6), 'spar', 10, 2., TC)
    for y in np.arange(DK + 1.6, tops - 2, 2.35): tube('band', [at(y), at(y + .15)], r * 1.03, 'iron', 14)
    for y in np.arange(DK + 2.7, tops - 2, 2.35): [tube('wool', [at(y + k * .05), at(y + k * .05 + .045)], r * 1.045, 'rope', 14, .4) for k in range(5)]
    for y in (tops - 1.7, tops - .15): [tube('cap', [p - Vector((0, .12, 0)), p + Vector((0, .12, 0))], r * 1.25, 'spar', 10, 2., (*WALE, 1)) for p in (at(y) + Vector((0, 0, r * .5)),)]
    lathe([(0, .10), (.05, .17), (.12, .19), (.19, .15), (.24, .05), (.25, 0)], 'gold', T(up(y1)) @ UP, 12, GOLD)
mast(1.2, 1.4, MAIN, .40, .8, 23.2 if FA else 19.6); FORE and mast(10.4, 1.6, FORE, .36, .3, 21.4 if FA else 17.4); GA and mast(-14.7, 6.3, 23.6, .27, .3, 16.6); BT = Vector((0, 10.4, 30.5) if FA else (0, 11.6, 27.6) if GA else (0, 9.9, 25.6))
tube('bow', line((0, 6.0, 14.6), BT, 5), np.linspace(.30, .12, 6), 'spar', 12, 2., MC); [tube('bb', [Vector((0, 6.0, 14.6)).lerp(BT, t), Vector((0, 6.0, 14.6)).lerp(BT, t + .014)], .30 - .17 * t, 'iron', 12) for t in (.36, .55, .74, .95)]
YARD = [(17.4, 1.62, 7.1), (25.6, 1.25, 5.1), (15.4, 10.95, 6.2), (22.4, 10.75, 4.5)]
if FA: YARD = [(28.6, 1.05, 4.6)] if KIND == 'sloop' else []
if GA: YARD = [(y, z, w * 1.05) for y, z, w in YARD] + [(31.2, 1.15, 3.7), (27.9, 10.75, 3.3), (9.5, 25.0, 2.9)]
# gaff sails: mast, how high the boom and gaff meet it, how long they are, how far the gaff climbs
GAFF = [(1.2, 10.6, 20.4, 14.6, 9.6, 5.0)] if KIND == 'sloop' else [(1.2, 10.6, 20.2, 14.2, 8.6, 4.4), (10.4, 9.6, 19.0, 7.7, 6.0, 4.0)] if FA else []
for z, yb, yg, lb, lg, rise in GAFF:
    z -= .55; tube('boom', [(0, yb, z + .2), (0, yb - .05, z - lb * .5), (0, yb - .15, z - lb - .5)], [.14, .17, .10], 'spar', 10, 2., TC); tube('gaff', [(0, yg, z + .15), (0, yg + rise * .5, z - lg * .5), (0, yg + rise * 1.03, z - lg * 1.03)], [.13, .14, .07], 'spar', 10, 2., TC)
    for q in np.linspace(yb + .8, yg - .6, 9): tube('hoop', [(math.cos(a) * .47, q, z + .5 + math.sin(a) * .47) for a in np.linspace(0, 2 * pi, 13)], .03, 'spar', 5, 2., (*HONEY, 1))
if GA: tube('lat', [(0, 11.4, -11.9), (0, 16.4, -15.0), (0, 21.8, -18.6)], [.07, .15, .05], 'spar', 10, 2., TC)
for y, z, w in YARD:
    tube('yard', [(x * w, y, z) for x in (-1, -.72, -.3, .3, .72, 1)], [.075, .13, .19, .19, .13, .075], 'spar', 10, 2., TC)
    for x in (-.72, -.32, .32, .72): tube('yb', [(x * w - .06, y, z), (x * w + .06, y, z)], .20 - .055 * abs(x) / .72 * 1.0, 'iron', 10)
    for i in np.linspace(-.93, .93, 13): tube('las', [(i * w + math.sin(a) * .03, y + math.cos(a) * .17, z + math.sin(a) * .17) for a in np.linspace(0, 2 * pi, 8)], .020, 'rope', 4, .4)
def nest(y, z, r):
    S = Wood()
    for a in np.linspace(0, 2 * pi, 16, endpoint=False): c, s = math.cos(a), math.sin(a); beam(S, (c * r * .82, y, z + s * r * .82), (c * r, y + .92, z + s * r), .38 * r, .07, tint(OAK, .18), up=(c, 0, s))
    for i in range(-3, 4): x = i * .30 * r; L = math.sqrt(max((r * .86) ** 2 - x * x, 0.01)); beam(S, (x, y + .03, z - L), (x, y + .03, z + L), .29 * r, .07, tint(HONEY))
    S.out('nest', 'spar'); tube('hoop', [(math.cos(a) * r * 1.03, y + .92, z + math.sin(a) * r * 1.03) for a in np.linspace(0, 2 * pi, 17)], .065, 'spar', 6, 2., (*RAIL, 1)); tube('hoop2', [(math.cos(a) * r * .90, y + .28, z + math.sin(a) * r * .90) for a in np.linspace(0, 2 * pi, 17)], .035, 'iron', 5)
FA or nest(18.3, .95, 1.25); GA and nest(16.2, 10.65, 1.05)
def rope(a, b, sag, r=.025, n=6): return sl.rope(a, b, sag, r, n)
def bk(p, s=1.): lathe([(-.16, 0), (-.14, .07), (0, .11), (.14, .07), (.16, 0)], 'spar', T(p) @ SC(s, s, s) @ UP, 7, RAIL)
for side in (-1, 1):
    for zb, ym, zm, n, sp in (((-2.7, 22.0, .75, 5, .68), (7.2, 20.4, 10.2, 5, .70))[:1 if KIND == 'sloop' else 2] if FA else ((-2.7, 18.4, .75, 6, .68), (7.2, 16.6, 10.2, 5, .70))):
        f = lambda z: float(base(z)) + .92; ends = [((side * (hw(z, f(z)) + .30), f(z), z), (side * .30, ym, zm)) for z in zb + np.arange(n) * sp]
        for a, b in ends:
            a, b = Vector(a), Vector(b); d = (b - a).normalized(); rope(a + d * .62, b, .03, .030, 2)
            for t in (.10, .62): lathe([(-.06, .05), (-.04, .12), (.04, .12), (.06, .05)], 'spar', T(a + d * t) @ Y(pi / 2) @ Z(0), 8, WALE)
            [rope(a + d * .12 + Vector((0, 0, k)), a + d * .60 + Vector((0, 0, k)), 0, .012, 1) for k in (-.05, .05)]
        for k in range(2, 21): t = k / 24; rope(Vector(ends[0][0]).lerp(Vector(ends[0][1]), t), Vector(ends[-1][0]).lerp(Vector(ends[-1][1]), t), .05, .016, 2)
    for y, z, w in [q for q in YARD if q[1] < 20]: e = (side * w * .96, y - .2, z); bk(e); rope(e, (side * (hw(z - 5, 5) - .10), float(sheer(z - 5)) + .1, z - 5), .7, .018, 5); rope((side * w * .96, y + .1, z), (0, y + 3.0, z - .2), .05, .018, 2)
TIP = lambda t: tuple(Vector((0, 6.0, 14.6)).lerp(BT, t))
if FORE: rope((0, MAIN - .3, 1.0), (0, FORE - .6, 10.6), .5, .03); rope((0, FORE - .6, 10.6), TIP(.96), .4, .03); rope((0, 17.0, 10.7), TIP(.67), .4, .035)
else: rope((0, MAIN - .6, 1.4), TIP(.97), .5, .03); rope((0, 23.0, 1.5), TIP(.55), .4, .035)
if not FA: rope((0, MAIN - .3, 1.0), (0, 23.2, -14.9) if GA else (0, 8.7, -16.7), .7, .03); rope((0, 19.2, 1.4), (0, DK + 1.2, 9.6), .4, .035)
for z, yb, yg, lb, lg, rise in GAFF: z -= .55; rope((0, yg + 5.5, z + .3), (0, yg + rise * .8, z - lg * .8), .1, .022); rope((0, yb - .15, z - lb + .3), (0, 7.4 if z < 5 else DK + .3, max(z - lb - .9, -16.4)), .05, .03, 2)
if GA:
    rope((0, 21.6, -18.5), (0, 11.0, -17.0), .2, .02); rope((0, 11.5, -12.0), (0, QD + 2.6, -12.9), .1, .02)
    for s in (-1, 1): [rope((s * (hw(z, 9) + .05), float(sheer(z)) + .1, z), (0, 16.4, -14.8), .03, .026, 2) for z in (-13.9, -14.9, -15.9)]
flush()
g = take()
for k, o in g.items(): o.name = f'{KIND}_{k}'; o.data.name = o.name
j = [g[k] for k in ('iron', 'gold') if k in g] + [iron]; o = bl.join(KIND + '_iron', j); o.name = o.data.name = KIND + '_iron'
# ---- moving parts, each around its own origin ----
def part(name, build): build(); flush(); g = take(); o = bl.join(name, list(g.values())) if len(g) > 1 else list(g.values())[0]; o.name = o.data.name = name; return o
def ring(prof, mat, a0, a1, n, c, jit=0):
    """prof: closed (radius, z) outline swept round the axle"""
    V, F, U = [], [], []; k = len(prof); per = np.cumsum([0] + [math.dist(prof[i], prof[(i + 1) % k]) for i in range(k)]); u0 = R.uniform(0, 1, 2)
    for i in range(n + 1): a = a0 + (a1 - a0) * i / n; V += [(math.cos(a) * r, math.sin(a) * r, z) for r, z in prof]
    for i in range(n):
        for j in range(k): q = (j + 1) % k; F.append([i * k + j, i * k + q, (i + 1) * k + q, (i + 1) * k + j]); s0, s1 = (a0 + (a1 - a0) * i / n) * .6 / 2, (a0 + (a1 - a0) * (i + 1) / n) * .6 / 2; U += [(u0[0] + s0, u0[1] + per[j]), (u0[0] + s0, u0[1] + per[j + 1]), (u0[0] + s1, u0[1] + per[j + 1]), (u0[0] + s1, u0[1] + per[j])]
    F += [list(range(k)), [n * k + j for j in range(k)][::-1]]; U += [(0, 0)] * (2 * k); o = bl.mesh('ring', V, F, mat, U, [[*c, 1]] * len(V), smooth=False); sl.parts.append(o)
def wheel():
    RAIL, HONEY, TEAL, RED, IVORY = (.30, .115, .042), (.62, .36, .14), (.012, .30, .31), (.62, .045, .025), (.80, .70, .50); CREAM = (.95, .72, .36)
    for i in range(8):   # eight solid felloes, two alternating colours, brass at every joint
        a0, a1 = (i + .5) / 8 * 2 * pi + .012, (i + 1.5) / 8 * 2 * pi - .012; c = RAIL; ring([(.535, -.045), (.550, -.060), (.690, -.060), (.705, -.045), (.705, .045), (.690, .060), (.550, .060), (.535, .045)], 'plank', a0, a1, 6, [x for x in c]); ring([(.585, -.068), (.655, -.068), (.655, .068), (.585, .068)], 'lacq', a0 + .05, a1 - .05, 6, TEAL if i % 2 else RED)
        a = (i + .5) / 8 * 2 * pi; ring([(.528, -.070), (.712, -.070), (.712, .070), (.528, .070)], 'gold', a - .045, a + .045, 2, GOLD)
    for r in (.570, .670): ring([(r - .006, -.069), (r + .006, -.069), (r + .006, .069), (r - .006, .069)], 'gold', 0, 2 * pi, 40, GOLD)
    ring([(.235, -.035), (.30, -.035), (.30, .035), (.235, .035)], 'lacq', 0, 2 * pi, 24, IVORY)
    for i in range(8):
        a = i / 8 * 2 * pi; m = Z(a) @ Y(pi / 2); king = i == 2; lathe([(.10, .046), (.15, .046), (.17, .030), (.23, .030), (.25, .040), (.30, .040), (.33, .028), (.40, .044), (.46, .040), (.50, .028), (.54, .036)], 'plank', m, 10, HONEY); lathe([(.70, .036), (.725, .050), (.745, .050), (.755, .030)], 'gold', m, 10, GOLD)
        lathe([(.75, .028), (.79, .040), (.86, .045), (.93, .038), (.97, .030), (1.00, .036), (1.02, .030), (1.028, 0)], 'lacq' if not king else 'gold', m, 10, GOLD if king else (RED, CREAM, TEAL, CREAM)[i % 4])
    lathe([(-.15, 0), (-.15, .10), (-.11, .155), (.10, .155), (.12, .145)], 'plank', n=20, c=WALE); 
    for s in (-1, 1):   # hub: a red dish with a raised gilt compass star
        m = Y(0 if s > 0 else pi); lathe([(.10, .168), (.128, .168), (.140, .155), (.140, .138), (.125, .132)], 'gold', m, 24, GOLD); lathe([(.128, .134), (.1281, 0)], 'lacq', m, 24, RED); V, F = [(0, 0, s * .178)], []
        for i in range(16): a = i / 16 * 2 * pi; k = (.128, .036, .082, .036)[i % 4]; V.append((math.cos(a) * k, math.sin(a) * k, s * .134))
        F = [[0, 1 + i, 1 + (i + 1) % 16][::s] for i in range(16)]; sl.parts.append(bl.mesh('star', V, F, 'gold', None, [[1, 1, 1, 1]] * 17, smooth=False)); lathe([(.168, .030), (.186, .026), (.196, .014), (.198, 0)], 'gold', m, 10, GOLD)
KIND == 'brig' and part('wheel', wheel)
def capstan():
    lathe([(0, .52), (.10, .52), (.16, .40)], 'plank', UP, 18, WALE); lathe([(.12, .40), (.20, .34), (.62, .28), (.74, .40)], 'plank', UP, 18, OAK); lathe([(.74, .47), (.78, .50), (.98, .50), (1.02, .46)], 'paint', UP, 18, TEAL); lathe([(1.02, .47), (1.05, .46), (1.08, .20), (1.13, .13), (1.14, 0)], 'gold', UP, 18, GOLD); lathe([(.70, .42), (.74, .43), (.76, .42)], 'gold', UP, 18, GOLD); S = Wood()
    for i in range(8): a = i / 8 * 2 * pi; beam(S, (math.cos(a) * .385, .16, math.sin(a) * .385), (math.cos(a) * .37, .72, math.sin(a) * .37), .07, .12, tint(RAIL), up=(math.cos(a), 0, math.sin(a)))
    S.out('whelp')
    for i in range(6): a = i / 6 * 2 * pi; tube('bar', [(math.cos(a) * r, .88, math.sin(a) * r) for r in (.45, .9, 1.42, 1.62)], [.052, .052, .042, .046], 'plank', 8, 2., (*HONEY, 1))
KIND == 'brig' and part('capstan', capstan)
def rudder(): S = Wood(); [beam(S, (0, y, -.02), (0, y, -.02 - 1.1 + .25 * abs(y - .8) / 2), .16, .52, tint(TAR)) for y in (-.4, .1, .6, 1.1, 1.6, 2.1)]; S.out('rudder'); I = Soup(); [I.box(T((0, y, -.45)), .20, .09, .95, [1, 1, 1, 1]) for y in (.1, 1.1, 2.0)]; I.out('strap', 'iron')
KIND == 'brig' and part('rudder', rudder)
def cannon():
    lathe([(-.98, 0), (-.97, .05), (-.92, .075), (-.86, .07), (-.84, .045), (-.80, .15), (-.76, .185), (-.70, .185), (-.68, .165), (-.45, .160), (-.44, .175), (-.40, .175), (-.39, .155), (.0, .140), (.01, .155), (.05, .155), (.06, .135), (.74, .105), (.78, .115), (.86, .150), (.92, .155), (.96, .135), (.96, .075), (.5, .07)], 'iron', n=18, c=(1.25, 1.2, 1.15))
    for a, b, r in ((-.735, -.72, .19), (-.425, -.415, .18), (.02, .04, .16), (.885, .905, .159)): lathe([(a - .012, r - .02), (a - .008, r), (b + .008, r), (b + .012, r - .02)], 'gold', n=18, c=GOLD)
    [tube('tr', line((s * .10, -.01, .08), (s * .30, -.01, .08), 1), .05, 'iron', 8) for s in (-1, 1)]
KIND == 'brig' and part('cannon', cannon)
def carriage():
    for s in (-1, 1):
        for z, h, L in ((-.62, .20, .34), (-.30, .28, .34), (.04, .36, .38)): block(RED, T((s * .215, -.29 + h / 2, z)), .11, h, L)
        block(RAIL, T((s * .215, -.31, -.29)), .13, .09, 1.05)
        for z in (-.62, .10): m = T((s * .33, -.36, z)) @ Y(pi / 2); lathe([(-.05, 0), (-.05, .125), (-.035, .14), (.035, .14), (.05, .125), (.05, 0)], 'plank', m, 14, OAK); lathe([(-.052, .10), (-.056, .125), (-.03, .145), (.03, .145), (.056, .125), (.052, .10)], 'iron', m, 14); lathe([(.05, .045), (.075, .04), (.08, 0)], 'gold', T((s * .33, -.36, z)) @ Y(s * pi / 2), 10, GOLD)
    for z in (-.62, .10): put(RAIL, (-.34, -.36, z), (.34, -.36, z), .10, .10)
    block(RED, T((0, -.22, .04)), .34, .16, .10)
KIND == 'brig' and part('carriage', carriage)
def sail(name, w0, w1, drop, belly, mat='sail', nx=18, ny=16):
    V, F, U, C, UV = [], [], [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1): u, v = i / nx, j / ny; w = w0 + (w1 - w0) * v; V.append(((u * 2 - 1) * w, 0, 0)); UV.append((u, v)); C.append([drop / 13., belly * math.sin(pi * min(1, u)) ** .6 * math.sin(pi * (.12 + .80 * v)) / 5., .06 * math.sin(pi * u) ** 2 * drop / 1.3 * v ** 6, v])
    for j in range(ny):
        for i in range(nx): q = [j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i]; F.append(q); U += [UV[k] for k in q]
    return bl.mesh(name, V, F, mat, U, C)
if KIND == 'brig': sail('sail_main', 6.6, 6.9, 8.2, 2.0, 'sailp'); sail('sail_main2', 4.7, 6.3, 7.3, 1.5); sail('sail_fore', 5.7, 6.0, 6.5, 1.7); sail('sail_fore2', 4.1, 5.5, 6.2, 1.3)
if GA: sail('sail_gal', 3.4, 4.4, 4.7, 1.0); sail('sail_spr', 2.6, 2.7, 2.7, .7)
def gaff(name, L0, rise, L1, luff, foot, mat='sail', nx=16, ny=16):   # laced to the mast on one side, hauled out along the boom; hangs along x, turned to face aft in the game
    V, F, U, C, UV = [], [], [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1): u, v = i / nx, j / ny; V.append((u * (L0 + (L1 - L0) * v), u * rise, 0)); UV.append((u, v)); C.append([(luff + u * (rise + foot)) / 13., 1.3 * math.sin(pi * u) ** .7 * math.sin(pi * (.10 + .80 * v)) / 5., 0, v])
    for j in range(ny):
        for i in range(nx): q = [j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i]; F.append(q); U += [UV[k] for k in q]
    return bl.mesh(name, V, F, mat, U, C)
for (z, yb, yg, lb, lg, rise), n in zip(GAFF, ('gaff', 'gaff2')): gaff(f'{KIND}_{n}', lg - .3, rise * .97, lb - .4, yg - yb - .35, .12, 'sailp' if n == 'gaff' else 'sail')
if KIND == 'sloop': sail('sail_top', 4.1, 5.2, 4.3, .9)
def jib(name, A, B_, D, bulge):
    V, F, U, C, ix = [], [], [], [], {}; A, B_, D = Vector(A), Vector(B_), Vector(D); n = 10
    for i in range(n + 1):
        for j in range(n + 1 - i): a, b = i / n, j / n; ix[i, j] = len(V); V.append((B_ * a + D * b + A * (1 - a - b) + Vector((bulge * 6 * a * b * (1 - a - b) + bulge * .3 * b * (1 - b), 0, 0)))[:]); U.append((V[-1][2] / 14, (22 - V[-1][1]) / 14)); C.append([min(1, 3 * min(a, b, 1 - a - b))] * 3 + [1])
    for i in range(n):
        for j in range(n - i):
            F.append([ix[i, j], ix[i + 1, j], ix[i, j + 1]])
            if i + j < n - 1: F.append([ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]])
    return bl.mesh(name, V, F, 'jib', [U[k] for f in F for k in f], C)
JIBS = [((0, 28.2, 1.9), (0, 9.9, 28.6), (0, 8.9, 5.2), 2.6), ((0, 21.0, 1.9), (0, 7.9, 20.5), (0, 7.6, 3.6), 1.6)] if KIND == 'sloop' else [((0, 24.6, 10.9), (0, 10.0, 29.0), (0, 8.9, 12.8), 2.2), ((0, 18.4, 11.0), (0, 8.3, 21.5), (0, 8.0, 12.0), 1.4)] if FA else [((0, 25.6, 11.0), (0, 11.2, 26.6), (0, 9.9, 13.6), 2.2), ((0, 15.6, 11.4), (0, 9.8, 21.4), (0, 9.2, 12.4), 1.4), ((0, 21.4, -18.3), (0, 11.7, -12.1), (0, 11.3, -17.4), 2.0)] if GA else None
JIBS and bl.join(KIND + '_jib', [jib('jj%d' % i, *q) for i, q in enumerate(JIBS)])
JIBS or bl.join('sail_jib', [jib('sail_jib', (0, 21.6, 11.6), (0, 10.5, 24.2), (0, 8.7, 13.2), 2.2), jib('j2', (0, 15.6, 11.4), (0, 9.4, 20.6), (0, 8.2, 12.2), 1.5)])
def flag(name, L, h0, h1, mat, nx=22, ny=8, tail=0.):
    V, F, U = [], [], []; Q = lambda i, j: (i / nx, j / ny)
    for i in range(nx + 1):
        for j in range(ny + 1): u, v = Q(i, j); h = h0 + (h1 - h0) * u; V.append((u * L * (1 - tail * (1 - abs(v * 2 - 1)) * u ** 4), (.5 - v) * h, 0))
    for i in range(nx):
        for j in range(ny): q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; F.append([a * (ny + 1) + b for a, b in q]); U += [Q(*k) for k in q]
    bl.mesh(name, V, F, mat, U, [[1, 1, 1, 1]] * len(V))
if KIND == 'brig': flag('ensign', 4.4, 2.9, 2.7, 'ensign'); flag('pennant', 6.5, .95, .32, 'pennant', 26, 4, .22)
bl.save(f'{BL}/{KIND}.blend'); print({o.name: len(o.data.polygons) for o in bpy.data.objects})
