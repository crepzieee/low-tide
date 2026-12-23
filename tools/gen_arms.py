"""Things for the 0.8 pirates: bow, arrow, blunderbuss, musket, a sabre, the gold sack and hoard, hats for the dead, wall torches.
Weapons are held along +y like the ones in gen_sea.py; guns have their grip bending to +z. usage: gen_arms.py <blend dir>   then  web_pack.py arms.json arms.blend"""
import sys, math, numpy as np, bl, bpy, os, re
from mathutils import Matrix, Vector
# the helpers live at the top of gen_sea.py and its weapons section
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_sea.py')).read(); head = src[:src.index('def fish(')]; exec(head); i = src.index('# ---- weapons, held'); exec(src[i:src.index("b = M(); blade(b, .62", i)])
bl.reset(); O1 = (1, 1, 1, 1); W = lambda k=1.: (.30 * k, .150 * k, .062 * k, 1)
def curve_blade(b, L, w, c, bend, y0=.10, n=18):   # a proper ground edge: bright bevel, dark fuller, false edge near the point
    rows, cols, us = [], [], []
    for i in range(n + 1):
        t = i / n; z = bend * t * t; k = w * (1 - .18 * t) * (1 if t < .80 else math.sqrt(max(0, 1 - ((t - .80) / .20) ** 2)) + .015); y = y0 + L * t; q = .0055 * (1 - .45 * t)
        rows.append([(0, y, z - k), (q * .55, y, z - k * .62), (q, y, z - k * .10), (q * .55, y, z + k * .22), (q, y, z + k * .48), (0, y, z + k * .60), (-q, y, z + k * .48), (-q * .55, y, z + k * .22), (-q, y, z - k * .10), (-q * .55, y, z - k * .62)]); cols.append([(*[x * s for x in c], 1) for s in (1.75, 1.6, 1.15, .80, 1.1, 1.3, 1.1, .80, 1.15, 1.6)]); us.append([(j / 10, y * 3) for j in range(10)])
    b.loft('steel', rows, cols, us)
b = M(); curve_blade(b, .69, .037, ST, .085); grip(b, -.080, .088, .0145, (.075, .045, .035)); shell_guard(b, .098, .042, ONE); bow(b, .092, -.088, .060, .0065, ONE); b.tube('gilt', [(0, .096, .02), (0, .094, .050), (0, .104, .068)], [.007, .006, .010], 6, [O1] * 3); knob(b, -.096, .020, ONE); b.done('w_cutlass')
b = M(); curve_blade(b, .62, .034, [v * .9 for v in RU], .07); grip(b, -.078, .088, .0145, (.15, .10, .06)); RD = (.24, .16, .11); shell_guard(b, .096, .046, RD, 'rusty'); bow(b, .092, -.086, .058, .006, RD, 'rusty'); knob(b, -.094, .018, RD, 'rusty')
for k in [q for q in b.p if q[0] == 'steel']: b.p[('rusty', True, 'x')] = b.p.pop(k)
b.p = {(k[0], k[1]) + (() if len(k) < 3 else ()): v for k, v in b.p.items() if len(k) < 3} | {('rust2', True): v for k, v in b.p.items() if len(k) > 2}; b.done('w_rust')
b = M(); curve_blade(b, .76, .034, ST, .115); grip(b, -.080, .088, .0145, (.16, .022, .018)); shell_guard(b, .096, .046, ONE); bow(b, .092, -.088, .062, .0065, ONE); b.tube('gilt', [(0, .096, .02), (0, .092, .055), (0, .100, .080), (0, .118, .088)], [.007, .006, .006, .009], 6, [O1] * 4); knob(b, -.096, .022, ONE); b.done('w_sabre')
# ---- bow: archer's side is -z, the arrow leaves toward +z ----
b = M(); P, r = [], []
for i in range(33):
    t = i / 16 - 1; a = abs(t); y = .64 * t; z = .012 - .19 * a ** 2.1 + .085 * ss(.80, 1.0, a); P.append((0, y, z)); r.append(a)
rs, cs, us = [], [], []
for (x, y, z), a in zip(P, r):
    w, h = float(np.interp(a, [0, .10, .16, .6, 1], [.014, .015, .0195, .0150, .0055])), float(np.interp(a, [0, .10, .16, .6, 1], [.018, .019, .011, .0085, .0055])); rs.append([(math.cos(g) * w, y, z + math.sin(g) * h) for g in np.arange(10) / 10 * 2 * pi]); k = .75 + .30 * math.sin(y * 60) * .3; cs.append([(*mix((.34, .16, .06), (.60, .40, .20), .5 + .5 * math.sin(g)), 1) for g in np.arange(10) / 10 * 2 * pi]); us.append([(j / 10, y) for j in range(10)])
b.loft('haft', rs, cs, us); b.tube('wrap', [(0, y, .012) for y in np.linspace(-.085, .085, 19)], [.0205 if i % 2 else .0190 for i in range(19)], 10, [(.17, .06, .035, 1) if i % 2 else (.11, .035, .02, 1) for i in range(19)])
for s in (-1, 1):
    for q in (.155, .40, .565): zz = float(np.interp(q, [p[1] for p in P[16:]], [p[2] for p in P[16:]])); b.tube('gilt' if q < .2 else 'wrap', [(0, s * (q - .012), zz), (0, s * (q + .012), zz)], .0195 if q < .2 else .015, 10, [O1 if q < .2 else (.35, .26, .15, 1)] * 2)
b.done('w_bow')
b = M(); b.tube('haft', [(0, y, 0) for y in (0, .3, .70)], .0042, 7, [(.62, .46, .26, 1)] * 3); b.add('steel', [(0, .775, 0), (.013, .695, 0), (0, .705, .004), (-.013, .695, 0), (0, .705, -.004)], [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1], [1, 4, 3, 2]], [(0, 0)] * 5, [(.7, .7, .72, 1)] * 5, False)
for k in range(3):
    a = k * 2 * pi / 3 + .5; u = Vector((math.cos(a), 0, math.sin(a))); q = [Vector((0, .02, 0)) + u * .004, Vector((0, .03, 0)) + u * .020, Vector((0, .105, 0)) + u * .019, Vector((0, .15, 0)) + u * .004]; c = (.62, .08, .05, 1) if k == 0 else (.80, .77, .70, 1); b.add('rag', [tuple(x) for x in q], [[0, 1, 2, 3]], [(0, 0)] * 4, [c] * 4, False)
b.done('w_arrow')
# ---- guns ----
def lock(b, y, s=1.):
    b.add('steel', [(.021 * s, y - .055, .010), (.021 * s, y + .055, .012), (.021 * s, y + .045, .036), (.021 * s, y - .045, .040)], [[0, 1, 2, 3]], [(0, 0), (1, 0), (1, 1), (0, 1)], [(.42, .42, .44, 1)] * 4, False)
    b.tube('steel', [(.026, y - .020, .012), (.030, y - .036, -.014), (.029, y - .024, -.034), (.027, y - .006, -.030)], [.008, .007, .007, .005], 6, [(.45, .45, .47, 1)] * 4); b.tube('steel', [(.027, y + .022, .008), (.028, y + .030, -.018), (.026, y + .018, -.030)], [.006, .006, .008], 6, [(.55, .55, .57, 1)] * 3)
    b.tube('gilt', [(0, y + .02, .048), (0, y - .005, .072), (0, y - .045, .078), (0, y - .075, .060)], .0042, 6, [O1] * 4); b.tube('steel', [(0, y - .02, .046), (0, y - .034, .068)], [.004, .003], 5, [(.4, .4, .42, 1)] * 2)
def stock(b, prof, k=1.): b.loft('haft', [[(math.cos(g) * w, y + math.sin(g) * h * sl, z + math.sin(g) * h) for g in np.arange(12) / 12 * 2 * pi] for y, z, w, h, sl in prof], [[(*[v * (.85 + .3 * math.sin(y * 34 + math.cos(g) * 1.2) ** 2) * k for v in (.33, .155, .058)], 1) for g in np.arange(12) / 12 * 2 * pi] for y, *_ in prof], [[(j / 12, y * 1.5) for j in range(12)] for y, *_ in prof])
b = M(); BR = (1, 1, 1, 1); b.tube('gilt', [(0, y, 0) for y in (-.03, .0, .06, .10, .26, .40, .47, .50, .505)], [.012, .0235, .0245, .021, .0195, .024, .036, .043, .041], 16, [BR] * 9); b.tube('steel', [(0, .5055, 0), (0, .44, 0), (0, .36, 0)], [.0395, .029, .016], 16, [(.03, .03, .03, 1)] * 3); [b.tube('gilt', [(0, y - .006, 0), (0, y, 0), (0, y + .006, 0)], [r_, r_ * 1.08, r_], 16, [BR] * 3) for y, r_ in ((.10, .023), (.27, .021))]
stock(b, [(.36, .020, .008, .008, 0), (.33, .022, .017, .014, 0), (.10, .026, .021, .019, 0), (.0, .029, .024, .023, 0), (-.06, .040, .021, .024, .1), (-.10, .058, .018, .023, .3), (-.16, .080, .019, .028, .3), (-.26, .105, .022, .046, .1), (-.34, .118, .023, .056, .05), (-.355, .120, .021, .054, .05), (-.360, .120, .003, .010, 0)]); b.loft('gilt', [[(math.cos(g) * w, y, .120 + math.sin(g) * h) for g in np.arange(12) / 12 * 2 * pi] for y, w, h in ((-.350, .0245, .0580), (-.362, .0240, .0570), (-.364, .001, .001))], [[BR] * 12] * 3); lock(b, .0); b.done('w_blunder')
b = M(); b.tube('steel', [(0, y, 0) for y in (-.03, .0, .10, .5, .98, .985, 1.0)], [.012, .0205, .0190, .0150, .0130, .0155, .0150], 12, [(.34, .34, .35, 1)] * 7); b.tube('steel', [(0, 1.0005, 0), (0, .95, 0)], [.0135, .008], 12, [(.02, .02, .02, 1)] * 2); [b.tube('gilt', [(0, y - .012, .006), (0, y + .012, .006)], r_, 14, [BR] * 2) for y, r_ in ((.26, .0245), (.52, .0225), (.80, .0205))]
stock(b, [(.90, .016, .006, .006, 0), (.88, .017, .0145, .011, 0), (.5, .020, .0165, .015, 0), (.10, .025, .020, .019, 0), (.0, .029, .023, .023, 0), (-.06, .040, .020, .024, .1), (-.10, .055, .017, .022, .3), (-.17, .076, .018, .028, .3), (-.30, .104, .021, .050, .1), (-.40, .120, .022, .061, .05), (-.415, .122, .020, .059, .05), (-.420, .122, .003, .010, 0)]); b.loft('gilt', [[(math.cos(g) * w, y, .122 + math.sin(g) * h) for g in np.arange(12) / 12 * 2 * pi] for y, w, h in ((-.408, .0235, .0630), (-.422, .0230, .0620), (-.424, .001, .001))], [[BR] * 12] * 3); lock(b, .0); b.tube('steel', [(0, .20, .046), (0, .97, .034)], .0035, 6, [(.5, .5, .52, 1)] * 2); b.done('w_musket')
# ---- the sack: tied neck at the origin, full of coin below ----
def sack(b, open_=False, seed=3):
    r_ = np.random.default_rng(seed); N, K = 28, 22; ph = r_.uniform(0, 6.28, 6); rows, cols, us = [], [], []
    for i in range(K + 1):
        t = i / K; y = .055 - .435 * t
        R0 = float(np.interp(t, [0, .06, .12, .16, .26, .45, .68, .86, .95, 1], [.066, .058, .032, .034, .085, .138, .158, .140, .090, .0])); row, cr = [], []
        for j in range(N):
            a = j / N * 2 * pi; pl = math.exp(-((t - .16) / .15) ** 2) * .16 * math.sin(a * 9 + ph[0]) + math.exp(-(t / .06) ** 2) * .16 * math.sin(a * 7 + ph[1]); lump = .035 * math.sin(a * 3 + ph[2] + t * 5) + .03 * math.sin(a * 5 + ph[3] - t * 9) + .022 * math.sin(a * 11 + t * 23 + ph[4]) * ss(.4, .8, t); rr = R0 * (1 + pl + lump); row.append((math.cos(a) * rr, y, math.sin(a) * rr * .92)); g = .85 + .9 * (pl + lump) + .10 * math.sin(a * 40) * math.sin(t * 60); cr.append((.50 * g, .375 * g, .215 * g, 1))
        rows.append(row); cols.append(cr); us.append([(j / N * 2, t * 1.5) for j in range(N)])
    b.loft('rag', rows, cols, us); b.tube('rope', [(math.cos(a) * .036, .001 + .010 * a / 6.28, math.sin(a) * .036) for a in np.linspace(0, 4 * pi, 26)], .0065, 6, [(.8, .7, .5, 1)] * 26); b.tube('rope', [(.036, .01, 0), (.062, -.02, .01), (.080, -.075, .02), (.092, -.12, .012)], [.006, .006, .006, .009], 6, [(.8, .7, .5, 1)] * 4)
b = M(); sack(b); b.done('sack')
# ---- a heap of gold for the hold and for the king ----
def coin(b, p, n, r=.020, h=.0045):
    n = Vector(n).normalized(); x = n.orthogonal().normalized(); y = n.cross(x); p = Vector(p); ring = lambda q, z: [tuple(p + (x * math.cos(a) + y * math.sin(a)) * q + n * z) for a in np.arange(8) / 8 * 2 * pi]; b.add('gold', ring(r, -h / 2) + ring(r, h / 2), [[j, (j + 1) % 8, 8 + (j + 1) % 8, 8 + j] for j in range(8)] + [[8 + j for j in range(8)]], [(0, 0)] * 16, [(1, 1, 1, 1)] * 16, False)
def heap(b, rad, hgt, n, seed):
    r_ = np.random.default_rng(seed); H = lambda x, z: hgt * max(0, 1 - ((x * x + z * z) / rad ** 2)) ** 1.25 * (1 + .18 * math.sin(x * 9 / rad + seed) * math.cos(z * 7 / rad)); G = 15; v, c = [], []
    for i in range(G):
        for j in range(G): x, z = [(q / (G - 1) * 2 - 1) * rad for q in (i, j)]; v.append((x, H(x, z) - .012, z)); c.append((.80, .74, .62, 1))
    b.add('gold', v, [[i * G + j, i * G + j + 1, (i + 1) * G + j + 1, (i + 1) * G + j] for i in range(G - 1) for j in range(G - 1) if min(v[i * G + j][1], v[(i + 1) * G + j + 1][1]) > -.0119 or True], [(0, 0)] * (G * G), c)
    for _ in range(n):
        a, q = r_.uniform(0, 6.28), rad * r_.uniform(0, 1.06) ** .6; x, z = math.cos(a) * q, math.sin(a) * q; e = .02; nx, nz = H(x - e, z) - H(x + e, z), H(x, z - e) - H(x, z + e); coin(b, (x, H(x, z) + .004, z), (nx / (2 * e) + r_.uniform(-.5, .5), 1, nz / (2 * e) + r_.uniform(-.5, .5)))
b = M(); heap(b, .52, .26, 190, 2)
for x, z, y, m, r_ in ((.10, .12, .235, 'gem', .022), (-.18, .05, .19, 'gem2', .019), (.02, -.24, .165, 'gem', .017), (.27, -.10, .13, 'pearl', .02)): b.loft(m, [[(x + math.cos(g) * q * r_, y + h * r_, z + math.sin(g) * q * r_) for g in np.arange(8) / 8 * 2 * pi] for h, q in ((-1, .05), (0, 1), (.5, .7), (.55, .02))], [[O1] * 8] * 4)
b.done('hoard')
# ---- hats. Origin at the middle of the skull, facing +z ----
b = M(); N = 40; F_ = (.105, .040, .030); fold = lambda a: .5 + .5 * math.cos(3 * (a - pi / 2))   # three sides turned up, a point in front
rows, cols = [], []
for y, r_ in ((.150, .001), (.148, .055), (.128, .088), (.095, .102), (.055, .108)): rows.append([(math.cos(a) * r_, y, math.sin(a) * r_ * 1.12 - .008) for a in np.arange(N) / N * 2 * pi]); cols.append([(*[v * (1.1 if y > .1 else .75) for v in F_], 1)] * N)
for t in (.35, .7, 1.0):
    row = [];
    for a in np.arange(N) / N * 2 * pi: k = fold(a); r_ = .108 + (.055 + .085 * k) * t; row.append((math.cos(a) * r_, .055 + (1 - k) * .115 * t ** 1.4 + k * .012 * t, math.sin(a) * r_ * 1.08 - .008))
    rows.append(row); cols.append([(*[v * (.8 + .4 * t) for v in F_], 1)] * N)
b.loft('rag', rows, cols); b.tube('gilt', [(p[0], p[1] + .002, p[2]) for p in rows[-1]] + [rows[-1][0]], .0042, 5, [(1, 1, 1, 1)] * (N + 1))
for k in range(3): a0 = 2.7 + k * .12; b.loft('rag', [[(math.cos(a0) * .13 - t * .14 + s * .020 * math.sin(pi * min(1, t * 1.05)), .10 + .17 * t - .16 * t * t + s * .008, math.sin(a0) * .10 - .06 - t * .10 - k * .012 + s * .03 * math.sin(pi * min(1, t * 1.05))) for s in (-1, 0, 1)] for t in np.linspace(0, 1, 9)], [[(.55, .06, .045, 1)] * 3] * 9, None, False)
b.done('hat_tri')
b = M(); C = (.42, .045, .035)
b.loft('rag', [[(math.cos(a) * r_, y + (.012 * math.sin(a * 2)), math.sin(a) * r_ * 1.10 - .006) for a in np.arange(20) / 20 * 2 * pi] for y, r_ in ((.118, .001), (.114, .045), (.095, .076), (.060, .092), (.034, .097), (.022, .094))], [[(*[v * k for v in C], 1)] * 20 for k in (1, 1.1, 1, .8, .55, .4)])
for s in (-1, 1): b.loft('rag', [[(s * (.010 + .035 * t) + q * .018, .045 - .13 * t, -.105 - .035 * t + .01 * q) for q in (-1, 0, 1)] for t in np.linspace(0, 1, 5)], [[(*[v * .8 for v in C], 1)] * 3] * 5, None, False)
b.done('hat_band')
# ---- a wall torch. Fixed to a wall behind it (-z); the flame sits at the origin ----
b = M(); b.tube('haft', [(0, -.46, .0), (0, -.20, .0), (0, -.04, .0)], [.020, .024, .030], 9, [W(.6)] * 3); b.tube('rag', [(0, -.115, 0), (0, -.07, 0), (0, -.01, 0), (0, .012, 0)], [.036, .048, .046, .02], 10, [(.10, .07, .045, 1), (.13, .09, .05, 1), (.06, .04, .03, 1), (.04, .03, .02, 1)])
for y in (-.18, -.36): b.tube('iron', [(math.cos(a) * .032, y, math.sin(a) * .032) for a in np.linspace(0, 2 * pi, 11)], .0075, 5, [O1] * 11); b.tube('iron', [(0, y, -.030), (0, y - .02, -.10), (0, y - .02, -.20)], .009, 5, [O1] * 3)
b.add('iron', [(-.045, -.47, -.19), (.045, -.47, -.19), (.045, -.12, -.19), (-.045, -.12, -.19)], [[0, 1, 2, 3]], [(0, 0)] * 4, [O1] * 4, False); b.done('sconce')
# ---- iron cannon balls are for ships; these fly out of pistols ----
bl.save(f'{BL}/arms.blend')
