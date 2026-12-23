"""Seaweed: the painted sheet and the plants built from it. Shapes follow the real ones:
0 giant kelp blade: a pear-shaped float, then a long wrinkled blade with a toothed edge. 1 a length of kelp stem with its blades, for far plants.
2 sargassum: branching sprays of small toothed leaves with round floats. 3 red algae: fine feathery fans.
usage: gen_weeds.py <kelp.webp> <weeds.json>"""
import sys, os, math, json, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); part = lambda f, stop: open(os.path.join(D, f)).read().split(stop)[0]
L = {}; exec(part('gen_leaves.py', '\ndef mango'), L); T_ = {}; exec(part('gen_trees.py', '\ndef crown'), T_)
Tile, S, ND, ss, xx, yy, Image = [L[k] for k in ('Tile', 'S', 'ND', 'ss', 'xx', 'yy', 'Image')]; Model, un, V, OUT, TILE = [T_[k] for k in ('Model', 'un', 'V', 'OUT', 'TILE')]
R = np.random.default_rng(12); G = lambda a, b: float(R.uniform(a, b)); pi = math.pi; mix = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))
nz = lambda s, seed: (lambda q: (q - q.mean()) / q.std())(ND.gaussian_filter(np.random.default_rng(seed).random((S, S)).astype(np.float32), s))
OLD, NEW = (.17, .105, .018), (.42, .29, .045)
def float_(t, x, y, r, c):
    d = np.hypot(xx - x, (yy - y) * .72) / r; m = np.clip((1 - d) * r * S / 1.2, 0, 1); hi = np.exp(-(((xx - x + r * .3) / (r * .35)) ** 2 + ((yy - y + r * .4) / (r * .6)) ** 2)); col = np.array(c, np.float32) * (1.25 - .55 * d[..., None] ** 2) + hi[..., None] * .22; t.c = t.c * (1 - m[..., None]) + col * m[..., None]; t.a = np.maximum(t.a, m)
def blade():
    t = Tile(); v = 1 - yy; k = np.clip((v - .13) / .86, 0, 1); warp = .012 * np.sin(v * 17) + .006 * np.sin(v * 41); w = .30 * np.clip(k / .16, 0, 1) ** .7 * (1 - np.clip((k - .16) / .84, 0, 1) ** 2.3) ** .9; edge = np.abs(((v * 34 + np.sign(xx - .5) * .27) % 1) - .5) * 2; u = (xx - .5 - warp) / np.maximum(w, 1e-4); m = np.clip((w * (1 - .055 * edge) + .012 * np.sin(v * 47 + np.sign(xx - .5)) * (w > .1) - np.abs(xx - .5 - warp)) * S / 1.3, 0, 1) * (k > 0) * (k < 1)
    # the wrinkles run up the blade and break into each other
    ph = (xx * 1.0 + .10 * nz(38, 1) * .35) * 74 + nz(26, 2) * 2.2 + 3 * np.sin(v * 9); wr = np.sin(ph) * (.65 + .35 * np.sin(v * 53 + nz(20, 3) * 2)); c = np.array(NEW, np.float32) * (.80 + .20 * wr + .07 * nz(4, 4))[..., None]; c = c * (1 - .30 * ss(.72, 1., np.abs(u)))[..., None]; c = mix_(c, np.array((.50, .38, .10), np.float32), ss(.35, 1., wr) * .35); spot = ss(1.5, 2.3, nz(9, 5)); c = mix_(c, np.array((.10, .055, .012), np.float32), spot * .6); c = c * (1.15 - .35 * k)[..., None]; t.c = c * m[..., None]; t.a = m.astype(np.float32); t.twig([(.5, 1.), (.5, .93)], .016, OLD); float_(t, .5, .885, .042, (.45, .31, .06)); return t
mix_ = lambda a, b, m: a * (1 - m[..., None]) + b * m[..., None]
def stem():
    t = Tile()
    for i in range(15):
        y = .995 - i * .067; s = 1 if i % 2 else -1; a = s * G(.75, 1.25); l = G(.36, .46); x = .5 + s * .035; t.leaf(x, y - .02, a, l, l * .13, mix(OLD, NEW, G(.45, 1)), (.5, .38, .12), bend=s * G(.10, .30), veins=30, peak=.30, tip=2., light=G(.75, 1.05))
    t.twig([(.5, 1.), (.5, 0.)], .010, (.16, .11, .02))
    for i in range(15): float_(t, .5 + (.026 if i % 2 else -.026), .985 - i * .067, .013, (.42, .29, .06))
    return t
def sarg():
    """One plume: a wavy main stem, side sprays that shorten towards the tip, toothed leaves and floats with water showing between."""
    t = Tile(); cx = lambda v: .5 + .035 * math.sin(v * 7); t.twig([(cx(k / 14), .995 - .93 * k / 14) for k in range(15)], .0075, (.20, .13, .03)); B = []
    for k in range(17):
        v = .10 + .84 * k / 17; s = 1 if k % 2 else -1; l = (.10 + .36 * math.sin(pi * min(1, .22 + v * .80)) ** 1.2) * G(.8, 1.1); a = s * G(.85, 1.15); x, y = cx(v), .995 - .93 * v; p = [(x, y)]
        for q in range(6): a -= s * .085; x += math.sin(a) * l / 6; y -= math.cos(a) * l / 6; p.append((x, y)); B.append((x, y, a, v))
        t.twig(p, .0042, (.24, .16, .035))
    for k in range(14): B.append((cx(k / 14), .995 - .93 * k / 14 - .02, 0, k / 14))
    for x, y, a, v in B:
        for s in (-1, 1):
            if R.random() < .88: l = G(.050, .078); t.leaf(x, y, a + s * G(.45, 1.0), l, l * .17, mix((.20, .12, .025), (.50, .34, .08), G(0, 1)), (.55, .40, .13), veins=5, peak=.45, light=G(.7, 1.15))
        if R.random() < .4: float_(t, x + G(-.018, .018), y + G(-.012, .012), .009, (.54, .40, .12))
    return t
def red():
    """One feather of red weed, branching twice."""
    t = Tile(); cx = lambda v: .5 + .03 * math.sin(v * 6 + 1); t.twig([(cx(k / 12), .995 - .95 * k / 12) for k in range(13)], .0065, (.22, .015, .04))
    for k in range(26):
        v = .06 + .92 * k / 26; s = 1 if k % 2 else -1; l = (.05 + .38 * math.sin(pi * min(1, .20 + v * .82)) ** 1.1) * G(.85, 1.1); a = s * G(.80, 1.0); x, y = cx(v), .995 - .95 * v; p = [(x, y)]; c = mix((.30, .02, .05), (.66, .11, .15), G(.2, 1))
        for q in range(8):
            a -= s * .05; x += math.sin(a) * l / 8; y -= math.cos(a) * l / 8; p.append((x, y)); f = l * .26 * (1 - q / 9)
            for z in (-1, 1): e = a + z * .75; t.twig([(x, y), (x + math.sin(e) * f, y - math.cos(e) * f)], .0022, c)
        t.twig(p, .0034, c)
    return t
A = np.zeros((1024, 1024, 4), np.uint8)
for i, t in enumerate((blade(), stem(), sarg(), red())): A[(i // 2) * 512:(i // 2 + 1) * 512, (i % 2) * 512:(i % 2 + 1) * 512] = t.out()
Image.fromarray(A).save(sys.argv[1], quality=86, method=6)

# ---- the plants. The fourth colour number is how far up the plant a point is: the current moves it that much. ----
def strip(m, P, Sd, tile, C, u0=0., u1=1., mid=None):
    """A long card through the points P with half widths Sd, folded a little along its middle."""
    p, t, c, f, n = [], [], [], [], len(P)
    for k, (q, s, col) in enumerate(zip(P, Sd, C)):
        for j in (-1, 0, 1): p.append(q + s * j + (mid[k] if mid is not None and j == 0 else 0)); t.append(TILE(tile, .5 + .5 * j, 1 - k / (n - 1))); c.append(col)
    for k in range(n - 1):
        for j in (0, 1): e = k * 3 + j; f += [(e, e + 1, e + 3), (e + 1, e + 4, e + 3)]
    N = []; 
    for k in range(n): d = P[min(k + 1, n - 1)] - P[max(k - 1, 0)]; nn = un(np.cross(Sd[k], d)); nn = nn if nn[1] >= 0 else -nn; N += [un(nn + V(0, .35, 0))] * 3
    m.add('kelpcard', p, N, t, c, f)
def kelp(name, H, st, step, seg, seed, far):
    global R; R = np.random.default_rng(seed); m = Model()
    for i in range(st):
        a = i / st * 2 * pi + G(-.5, .5); r = G(.05, .35); h = H * G(.74, 1); ox, oz = math.cos(a) * r, math.sin(a) * r; pt = lambda t: V(ox * (1 + 1.6 * t) + .10 * math.sin(t * 7 + i), h * t, oz * (1 + 1.6 * t) + .10 * math.cos(t * 6 + i * 2)); sh = lambda t: .52 + .48 * t
        if far:
            for g in (a, a + 1.4): 
                n = max(2, round(h / 1.7)); s = V(math.cos(g), 0, math.sin(g)) * .47
                for q in range(n): t0, t1 = (q + .03) / n, (q + 1.03) / n; strip(m, [pt(t0), pt(min(t1, 1))], [s, s], 1, [(sh(t0),) * 3 + (t0 * h / H,), (sh(t1),) * 3 + (min(t1, 1) * h / H,)])
            continue
        ts = np.linspace(0, 1, 9); pts = [pt(t) for t in ts]; before = len(m.m.get('kelpstem', [[]])[0]); m.tube(pts, np.linspace(.020, .008, 9), 4, (.15, .10, .02), 'kelpstem'); C = m.m['kelpstem'][3][-1]
        for k in range(9): C[k * 5:k * 5 + 5, 3] = ts[k] * h / H; C[k * 5:k * 5 + 5, :3] *= .8 + ts[k]
        y, k = .35 + G(0, .25), 0
        while y < h * .995:
            t = y / h; g = k * 2.4 + i + G(-.3, .3); l = G(.70, 1.0) * (1 - .30 * t) + .06; p0 = pt(t); d = V(math.cos(g), 0, math.sin(g)); up = G(.35, .75); s = V(-d[2], 0, d[0]); tw = G(-.7, .7); P, W, C2, M = [], [], [], []; al = y / H
            for q in range(seg + 1): e = q / seg; P.append(p0 + d * l * e * (.95 - .15 * e) + V(0, l * (up * e - (up + .28) * e * e), 0)); roll = tw * e; W.append((s * math.cos(roll) + V(0, 1, 0) * math.sin(roll)) * l * .165); b = sh(t) * (.80 + .28 * e); C2.append((b, b, b, al + .02 * e)); M.append(V(0, -.035 * l * math.sin(pi * e), 0))
            strip(m, P, W, 0, C2, mid=M); y += step * G(.8, 1.2); k += 1
        for g in (0, 2.1, 4.2): p0 = pt(.985); d = V(math.cos(g + i), .9, math.sin(g + i)); s = un(np.cross(d, V(0, 1, 0))) * .13; strip(m, [p0, p0 + d * .30, p0 + d * .52 + V(0, -.05, 0)], [s] * 3, 0, [(1.1, 1.1, 1.05, h / H)] * 3)
    m.out(name)
kelp('kelp0', 7.5, 3, .17, 2, 3, 0); kelp('kelp1', 5., 4, .17, 2, 4, 0); kelp('kelp0_far', 7.5, 3, 0, 0, 3, 1); kelp('kelp1_far', 5., 4, 0, 0, 4, 1)
def bush(name, tile, H, n, w, lean, seed, col=(1, 1, 1)):
    global R; R = np.random.default_rng(seed); m = Model()
    for i in range(n):
        g = i * 2.399; r = .05 + .07 * math.sqrt(i); d = V(math.cos(g), 0, math.sin(g)); h = H * G(.70, 1.05); le = lean * G(.5, 1.2) * (.25 + i / n); tn = g + pi / 2 + G(-.6, .6); s = V(math.cos(tn), G(-.12, .12), math.sin(tn)) * w * h * .5; b = G(.8, 1.1); P = [d * r + V(0, -.04, 0) + d * le * h * e * e + V(0, h * e * (1 - .22 * le * e), 0) for e in (0, .5, 1.)]; strip(m, P, [s, s, s], tile, [(*(np.array(col) * b * k), a) for k, a in ((.50, 0), (.85, .5), (1.12, 1))], mid=[V(0, 0, 0), -d * .05 * h, -d * .02 * h])
    m.out(name)
bush('wrack', 2, 1.10, 11, .74, .62, 21); bush('redweed', 3, .52, 11, .80, .85, 22)
json.dump(OUT, open(sys.argv[2], 'w'), separators=(',', ':'))
