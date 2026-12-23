"""Things for 1.2: the grappling hook, the drowned horn, the strongroom with its door, an iron cage with a door, and the navy's colours.
usage: gen_more.py <blend dir>   then  web_pack.py more.json more.blend"""
import sys, math, numpy as np, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_wild.py')).read(); exec(src[:src.index('# ---- blades. Edge toward')])
sl.seed(1212); IR = (.50, .46, .44, 1); DK_ = (.30, .27, .26, 1)
def blk(S, x0, x1, y0, y1, z, th, hole=None, rot=None, bh=.5):   # courses of dressed stone, along x, or along z when rot is given
    y = y0; r = 0; m0 = rot or Matrix()
    while y < y1 - .05:
        x = x0 - (r % 2) * .35; hh = min(bh, y1 - y)
        while x < x1 - .02:
            w = U(.6, 1.05); a, b = max(x, x0), min(x + w, x1); x += w
            if b - a < .12 or (hole and hole((a + b) / 2, y + hh / 2)): continue
            S.box(m0 @ T(((a + b) / 2, y + hh / 2, z + U(-.02, .02))) @ Ry(pi / 2), th * U(.95, 1.03), hh - .02, b - a - .02, [1, 1, 1, 1])
        y += hh; r += 1
# ---- a four-clawed grapnel, held by the shank: the ring is below the fist, the claws are above it ----
def hook():
    b = M(); b.tube('iron2', [(0, -.11, 0), (0, .02, 0), (0, .16, 0), (0, .235, 0)], [.013, .015, .017, .022], 9, [IR] * 4); b.tube('gilt', [(0, .125, 0), (0, .140, 0), (0, .155, 0)], [.021, .026, .021], 10, [O1] * 3); b.tube('wrap', [(0, -.075 + i * .024, 0) for i in range(8)], [.0185 + .0022 * (i % 2) for i in range(8)], 8, [(.10, .05, .03, 1)] * 8)
    for i in range(4):
        a = i / 4 * 2 * pi + pi / 4; c, s = math.cos(a), math.sin(a); P = [(.0, .222), (.050, .262), (.098, .250), (.128, .198), (.132, .140), (.118, .095)]; b.tube('iron2', [(c * r, y, s * r) for r, y in P], [.0165, .0150, .0135, .0120, .0095, .0015], 7, [IR] * 5 + [(1.1, 1.08, 1.05, 1)])
        b.tube('iron2', [(c * r, y, s * r) for r, y in ((.128, .182), (.150, .150), (.170, .128))], [.0095, .0065, .001], 5, [IR] * 3)
    b.tube('iron2', [(math.sin(a) * .028, -.136 + math.cos(a) * .028, 0) for a in np.linspace(0, 2 * pi, 15)], .0062, 6, [IR] * 15); b.done('w_hook')
hook()
# ---- a war horn cut from something bigger than a cow. Mouthpiece toward +z (the face), bell toward -z and up ----
def horn():
    b = M(); n = 26; P, R_, C = [], [], []
    for i in range(n + 1):
        t = i / n; a = -.35 + 1.75 * t; P.append((.0, -.06 + .30 * t ** 2.1, .20 - .46 * math.sin(t * 1.45))); R_.append(.011 + .064 * t ** 1.55 + (.008 if i > n - 2 else 0)); k = .5 + .5 * math.sin(t * 23); C.append((*[lp(x, y, t) * (.86 + .14 * k) for x, y in zip((.10, .075, .055), (.80, .72, .54))], 1))
    b.tube('bone', P, R_, 14, C)
    for t0, w in ((.05, .017), (.40, .033), (.68, .049), (.93, .069)):
        i = int(t0 * n); q = P[i]; d = np.array(P[i + 1]) - np.array(P[i - 1]); d = d / np.linalg.norm(d); b.tube('gilt', [tuple(np.array(q) + d * k) for k in (-.016, -.010, 0, .010, .016)], [w * .98, w * 1.10, w * 1.14, w * 1.10, w * .98], 16, [O1] * 5)
    q = np.array(P[-1]); d = q - np.array(P[-2]); d = d / np.linalg.norm(d); b.tube('tide', [tuple(q + d * .003), tuple(q + d * .006)], [.066, .001], 14, [(.05, .9, .5, 1), (.02, .5, .3, 1)]); b.tube('gilt', [(0, -.062, .205), (0, -.064, .225), (0, -.066, .240)], [.013, .012, .019], 10, [O1] * 3); b.done('w_horn')
horn()
# ---- the strongroom: 6 by 5 outside, one way in, facing +z ----
def vault():
    S = Soup(); hole = lambda x, y: abs(x) < .86 and y < 2.30; blk(S, -3, 3, -1.2, 3.4, 2.2, .62, hole); blk(S, -3, 3, -1.2, 3.4, -2.2, .62)
    for s in (-1, 1): blk(S, -1.95, 1.95, -1.2, 3.4, s * 2.72, .56, None, Ry(pi / 2))
    for i in range(5): S.box(T((0, 3.55, -2.12 + i * 1.06)), 6.5, .36, 1.03, [1, 1, 1, 1])
    for i in range(6): S.box(T((-2.6 + i * 1.04, -.06, 0)), 1.0, .22, 4.2, [.82, .82, .82, 1])
    S.out('w', 'stone'); S = Soup(); c = [.42, .38, .36, 1]
    for s in (-1, 1): S.box(T((s * .92, 1.12, 2.46)), .20, 2.56, .20, c)
    S.box(T((0, 2.42, 2.46)), 2.04, .22, .20, c)
    for s in (-1, 1): S.box(T((s * 2.98, 1.1, 2.30)), .14, 4.6, .52, c)
    for x in (-2.0, 2.0): S.box(T((x, 1.7, 2.53)), .62, .46, .06, c); [S.box(T((x - .22 + k * .147, 1.7, 2.58)), .04, .46, .05, [.6, .55, .5, 1]) for k in range(4)]
    S.out('i', 'iron2')
part('vault', vault)
# ---- its door: hinge on the left at the origin, opens outward, a wheel and three rings of numbers ----
def vdoor():
    S = Soup(); c = [.50, .46, .44, 1]; S.box(T((.82, 1.12, 0)), 1.64, 2.24, .16, c)
    for y in (.24, 1.12, 2.0): S.box(T((.82, y, .10)), 1.64, .16, .05, [.34, .31, .30, 1])
    for x in (.09, 1.55): S.box(T((x, 1.12, .10)), .15, 2.24, .05, [.34, .31, .30, 1])
    for x in (.09, .45, .82, 1.19, 1.55):
        for y in (.24, 2.0): S.box(T((x, y, .14)) @ Rz(pi / 4), .055, .055, .04, [.85, .8, .72, 1])
    S.out('d', 'iron2'); C = T((.82, 1.24, .09))
    for r, y0, col in ((.44, .055, (.55, .5, .47, 1)), (.335, .085, (.9, .9, .9, 1)), (.23, .115, (.55, .5, .47, 1))): lathe('r%d' % (r * 100), [(0, y0), (r - .02, y0), (r, y0 - .012), (r, 0)], 'gold' if r == .335 else 'iron2', C, 30, col)
    for i in range(24): a = i / 24 * 2 * pi; tube('t%d' % i, [(.82 + math.cos(a) * .36, 1.24 + math.sin(a) * .36, .152), (.82 + math.cos(a) * .42, 1.24 + math.sin(a) * .42, .150)], .006, 'gold', 4)
    for i in range(5): a = i / 5 * 2 * pi; tube('w%d' % i, [(.82, 1.24, .235), (.82 + math.cos(a) * .17, 1.24 + math.sin(a) * .17, .245), (.82 + math.cos(a) * .21, 1.24 + math.sin(a) * .21, .245)], [.014, .012, .019], 'gold', 7)
    tube('wr', [(.82 + math.cos(a) * .165, 1.24 + math.sin(a) * .165, .245) for a in np.linspace(0, 2 * pi, 25)], .012, 'gold', 7); lathe('hub', [(0, .27), (.035, .262), (.045, .235), (.040, .10)], 'gold', C, 14)
part('vault_door', vdoor)
# ---- a cage you can stand up in. The door is separate, hinge at the origin ----
def bars(S, p, q, n, y0, y1, w=.034):
    for i in range(n): t = i / (n - 1); x, z = lp(p[0], q[0], t), lp(p[1], q[1], t); S.box(T((x, (y0 + y1) / 2, z)) @ Ry(.4), w, y1 - y0, w, [U(.36, .52)] * 3 + [1])
def cell():
    S = Soup(); h = 1.0
    for a, b in (((-h, -h), (h, -h)), ((-h, -h), (-h, h)), ((h, -h), (h, h))): bars(S, a, b, 11, .08, 2.3)
    bars(S, (.42, h), (h, h), 4, .08, 2.3)
    for y in (.08, 1.15, 2.3):
        for m, L in ((T((0, y, -h)), 2.08), (T((-h, y, 0)) @ Ry(pi / 2), 2.08), (T((h, y, 0)) @ Ry(pi / 2), 2.08), (T((.71, y, h)), .62)): S.box(m, L, .07, .05, [.42, .38, .36, 1])
    S.box(T((0, 2.3, h)), 2.08, .07, .05, [.42, .38, .36, 1]); S.box(T((-h, 1.2, h)), .08, 2.3, .08, [.42, .38, .36, 1])
    for i in range(9): S.box(T((-h + .125 * 2 * i, 2.32, 0)), .03, .03, 2.0, [.42, .38, .36, 1])
    S.out('i', 'iron2'); S = Soup(); [S.box(T((-.86 + i * .245, .02, 0)), .235, .07, 2.1, shade(.5, .9)) for i in range(8)]; S.out('f')
part('cell', cell)
def cdoor():
    S = Soup(); bars(S, (.06, 0), (1.34, 0), 8, .10, 2.24)
    for y in (.12, 1.15, 2.22): S.box(T((.70, y, 0)), 1.38, .07, .05, [.42, .38, .36, 1])
    S.box(T((1.30, 1.1, .05)), .20, .28, .10, [.75, .62, .40, 1]); S.out('i', 'iron2')
part('cell_door', cdoor)
# ---- navy colours: a long blue banner with a white cross, hung from a yard ----
def banner():
    nx, ny = 10, 22; V, F, UV, K = [], [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny; y = 3.2 * (1 - v) - (.35 * (1 - abs(u - .5) * 2) if j == ny else 0) * -1; V.append((1.3 * (u - .5) * (1 - .06 * v), y, .07 * math.sin(u * 9 + v * 3) * (.3 + v) + .02)); w = abs(u - .5) < .10 or abs(v - .34) < .055; e = u < .07 or u > .93; K.append([.80, .78, .70, 1] if w else [.62, .42, .12, 1] if e else [.035, .06, .17, 1])
    for j in range(ny):
        for i in range(nx): f = [j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i]; F.append(f); UV += [(k % (nx + 1) / nx, k // (nx + 1) / ny) for k in f]
    sl.parts.append(bl.mesh('c', V, F, 'coat', UV, K)); tube('y', [(-.82, 3.24, 0), (.82, 3.24, 0)], .035, 'spar', 8); [lathe('k%d' % (s + 1), [(0, .05), (.05, .02), (.05, -.02), (0, -.05)], 'gold', T((s * .84, 3.24, 0)), 10) for s in (-1, 1)]
part('banner', banner)
bl.save(f'{BL}/more.blend')
