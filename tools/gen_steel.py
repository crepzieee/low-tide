"""The second rack at Hagan's: katana, anchor, harpoon, throwing knife, powder pot, crossbow, double pistol, duckfoot, volley gun, hand mortar and its bomb.
Real pieces were the guide: a Nock seven-barrel, a duckfoot, a boarding harpoon, a brass hand mortar. Held along +y like the rest, edge toward -z, gun grips toward +z.
usage: gen_steel.py <blend dir>   then  web_pack.py steel.json steel.blend"""
import sys, math, numpy as np, bl, bpy, os, re
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HERE, 'gen_sea.py')).read(); exec(src[:src.index('def fish(')]); i = src.index('# ---- weapons, held'); exec(src[i:src.index("b = M(); blade(b, .62", i)])
g_ = open(os.path.join(HERE, 'gen_arms.py')).read()
O1 = (1, 1, 1, 1); BR = O1; exec(g_[g_.index('def lock('):g_.index("b = M(); BR =")]); bl.reset()
C4 = lambda c, k=1.: (c[0] * k, c[1] * k, c[2] * k, 1); circ = lambda n: np.arange(n) / n * 2 * pi
def ring(b, mat, c, R_, r, axis='y', n=20, m=8, col=ONE):
    P = [(c[0] + math.cos(a) * R_, c[1], c[2] + math.sin(a) * R_) if axis == 'y' else (c[0], c[1] + math.cos(a) * R_, c[2] + math.sin(a) * R_) if axis == 'x' else (c[0] + math.cos(a) * R_, c[1] + math.sin(a) * R_, c[2]) for a in np.linspace(0, 2 * pi, n + 1)]; b.tube(mat, P, r, m, [C4(col)] * (n + 1))
def band(b, mat, y, r, h, col=ONE, x=0, z=0, n=14): b.tube(mat, [(x, y - h, z), (x, y - h * .8, z), (x, y + h * .8, z), (x, y + h, z)], [r * .96, r * 1.05, r * 1.05, r * .96], n, [C4(col)] * 4)
def barrel(b, mat, p, d, L, prof, n=12, col=(.34, .34, .35), bore=.6):
    """A gun barrel from p along d, profile [(t, r)], with a dark hole in the end."""
    p, d = Vector(p), Vector(d).normalized(); b.tube(mat, [tuple(p + d * L * t) for t, r in prof], [r for t, r in prof], n, [C4(col)] * len(prof)); r = prof[-1][1] * bore; e = p + d * (L * prof[-1][0] + .0006); b.tube('steel', [tuple(e), tuple(e - d * .05)], [r, r * .6], n, [C4((.02, .02, .02))] * 2)
def buttplate(b, y=-.355, z=.120, w=.0245, h=.058): b.loft('gilt', [[(math.cos(g) * a, y + q, z + math.sin(g) * k) for g in circ(12)] for q, a, k in ((.005, w, h), (-.007, w * .98, h * .98), (-.009, .001, .001))], [[BR] * 12] * 3)

# ---- katana: narrow, single edged, a bright temper line, black guard with gold, long laced grip ----
b = M(); n = 26; rows, cols, us = [], [], []
for i in range(n + 1):
    t = i / n; z = .085 * t * t - .012; y = .135 + .74 * t; w = .0172 * (1 - .22 * t) * (1 if t < .94 else max(.03, 1 - (t - .94) / .06)); q = .0040 * (1 - .3 * t); wv = .10 * math.sin(i * 2.1)
    rows.append([(0, y, z - w), (q * .75, y, z - w * (.45 + wv)), (q, y, z + w * .35), (q * .55, y, z + w * .92), (0, y, z + w), (-q * .55, y, z + w * .92), (-q, y, z + w * .35), (-q * .75, y, z - w * (.45 + wv))]); hi, md, lo = C4((.92, .95, 1.)), C4((.86, .88, .92)), C4((.30, .32, .36)); cols.append([hi, md, lo, lo, lo, lo, lo, md]); us.append([(j / 8, y * 3) for j in range(8)])
b.loft('steel', rows, cols, us); b.loft('gilt', [[(math.cos(g) * .0075, y, math.sin(g) * .0205 - .010) for g in circ(10)] for y in (.105, .142)], [[BR] * 10] * 2)
b.loft('steel', [[(math.cos(g) * r * (1 + .06 * math.cos(4 * g)), y, math.sin(g) * r * (1 + .06 * math.cos(4 * g))) for g in circ(28)] for y, r in ((.098, .001), (.098, .036), (.100, .039), (.104, .039), (.106, .036), (.106, .001))], [[C4((.06, .06, .07))] * 28] * 6); ring(b, 'gilt', (0, .102, 0), .0405, .0024)
for a in range(4): b.tube('gilt', [(math.cos(a * pi / 2 + .78) * r, .107, math.sin(a * pi / 2 + .78) * r) for r in (.018, .026, .032)], [.0012, .0024, .001], 6, [BR] * 3)
b.loft('wrap', [[(math.cos(g) * .0125, y, math.sin(g) * .0165) for g in circ(12)] for y in np.linspace(-.135, .098, 5)], [[C4((.62, .58, .50))] * 12] * 5)
for s in (0, 1):
    for k in (0, 1): m = 58; b.tube('wrap', [(math.cos(a) * .0137, .092 - .222 * j / m, math.sin(a) * .0180) for j in range(m + 1) for a in [(1 if s else -1) * j / m * 6.5 * pi + k * pi]], .0036, 5, [C4((.030, .034, .085))] * (m + 1))
b.loft('gilt', [[(math.cos(g) * a, y, math.sin(g) * a * 1.3) for g in circ(12)] for y, a in ((-.130, .0142), (-.145, .0148), (-.152, .010), (-.153, .001))], [[C4((.8, .8, .8))] * 12] * 4); b.done('w_katana')

# ---- a ship's boat anchor on a haft. Nobody asks where you got it ----
b = M(); IR = (.17, .17, .18); b.tube('iron', [(0, y, 0) for y in (-.42, -.40, .0, .30, .56, .66, .685)], [.012, .019, .019, .021, .026, .034, .012], 10, [C4(IR)] * 7); ring(b, 'iron', (0, -.462, 0), .046, .0085, 'x', col=(.20, .19, .18))
for i, (y0, y1) in enumerate(((-.26, -.10), (-.05, .09))): m = 40; b.tube('rope', [(math.cos(a) * .0235, y0 + (y1 - y0) * j / m, math.sin(a) * .0235) for j in range(m + 1) for a in [j / m * 11 * 2 * pi]], .0068, 5, [C4((.52, .44, .30))] * (m + 1))
for s in (-1, 1):
    A = [(0, .665 - .30 * (1 - math.cos(a)) , s * .30 * math.sin(a)) for a in np.linspace(0, 1.28, 9)]; b.tube('iron', A, [.034, .033, .031, .029, .027, .025, .023, .021, .014], 10, [C4(IR)] * 9, up=(1, 0, 0)); e, d = Vector(A[-1]), (Vector(A[-1]) - Vector(A[-3])).normalized(); f = Vector((0, d.z, -d.y)) * s
    pl = [(0, .085), (.055, -.010), (.050, -.060), (0, -.085), (-.050, -.060), (-.055, -.010)]; v = [tuple(e + d * q + Vector((1, 0, 0)) * p + f * (.010 * k)) for k in (-1, 1) for p, q in pl]; b.add('iron', v, [[0, 1, 2, 3, 4, 5][::-1], [6, 7, 8, 9, 10, 11]] + [[j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j] for j in range(6)], [(p[0] * 4, p[1] * 4) for p in v], [C4(IR, 1.7 if j % 6 in (0, 1, 5) else 1.1) for j in range(12)], False)
b.tube('haft', [(x, .13, 0) for x in (-.17, -.165, -.10, 0, .10, .165, .17)], [.008, .014, .019, .025, .019, .014, .008], 10, [C4((.26, .14, .07))] * 7); [b.tube('iron', [(x - .008, .13, 0), (x + .008, .13, 0)], [.0235, .0235], 10, [C4(IR)] * 2) for x in (-.07, .07)]; b.done('w_anchor')

# ---- harpoon: ash shaft, long iron shank, two-flued head, its line whipped on ----
b = M(); b.tube('haft', [(0, y, 0) for y in np.linspace(-.80, .66, 9)], [.013, .017, .018, .018, .018, .018, .018, .019, .020], 10, [C4((.40, .25, .125))] * 9); band(b, 'iron', .65, .022, .02, IR); b.tube('steel', [(0, y, 0) for y in (.62, .70, .80, 1.06, 1.14)], [.021, .015, .0095, .0085, .011], 8, [C4((.42, .42, .44))] * 5)
for s in (-1, 1): v = [(0, 1.30, 0), (0, 1.12, s * .004), (0, 1.055, s * .072), (0, 1.13, s * .040), (.0085, 1.17, s * .010), (-.0085, 1.17, s * .010)]; b.add('steel', v, [[0, 4, 3], [4, 2, 3], [4, 1, 2], [0, 3, 5], [5, 3, 2], [5, 2, 1]], [(p[2] * 6, p[1] * 3) for p in v], [C4((.95, .97, 1)), C4((.4, .4, .42)), C4((.95, .97, 1)), C4((.95, .97, 1)), C4((.5, .5, .53)), C4((.5, .5, .53))], False); b.add('steel', [(0, 1.30, 0), (.0085, 1.17, s * .010), (.0085, 1.17, -s * .010), (0, 1.12, 0)], [[0, 2, 1][::s], [3, 1, 2][::s]], [(0, 0)] * 4, [C4((.6, .6, .62))] * 4, False)
m = 60; b.tube('rope', [(math.cos(a) * .0225, .36 + .16 * j / m, math.sin(a) * .0225) for j in range(m + 1) for a in [j / m * 13 * 2 * pi]], .0062, 5, [C4((.60, .50, .34))] * (m + 1)); grip(b, -.10, .10, .0200, (.16, .07, .04)); b.tube('rope', [(0, .52, .022), (.004, .47, .040), (.0, .40, .046), (-.003, .34, .034)], .0060, 5, [C4((.60, .50, .34))] * 4); b.done('w_harpoon')

# ---- throwing knife: one piece of steel, corded ----
b = M(); P = [(-.105, .010), (-.100, .0125), (-.02, .0085), (.030, .0095), (.045, .0175), (.10, .0205), (.165, .0135), (.205, .0008)]; b.loft('steel', [[(0, y, -w), (.0030, y, -w * .3), (.0030, y, w * .3), (0, y, w), (-.0030, y, w * .3), (-.0030, y, -w * .3)] for y, w in P], [[C4((.95, .97, 1.)), C4((.42, .43, .46)), C4((.42, .43, .46)), C4((.95, .97, 1.)), C4((.42, .43, .46)), C4((.42, .43, .46))]] * 8); m = 130; b.tube('wrap', [(math.cos(a) * .0052, -.080 + .105 * j / m, math.sin(a) * .0112) for j in range(m + 1) for a in [j / m * 16 * 2 * pi]], .0031, 4, [C4((.30, .03, .02))] * (m + 1)); ring(b, 'steel', (0, -.115, 0), .0105, .0032, 'x', 14, 6, (.55, .55, .58)); b.done('w_knife')

# ---- powder pot: a fired clay jar by the neck, pitch and rag, a slow match ----
b = M(); CL = (.42, .18, .085); PR = [(-.075, .001), (-.075, .024), (-.066, .027), (-.056, .021), (-.02, .0165), (.028, .0175), (.050, .030), (.085, .058), (.125, .067), (.165, .058), (.192, .034), (.198, .001)]; b.loft('wrap', [[(math.cos(g) * r, y, math.sin(g) * r) for g in circ(18)] for y, r in PR], [[C4(CL, .8 + .3 * math.sin(y * 90 + g * 2) * .4) for g in circ(18)] for y, r in PR])
for y, r in ((.085, .0595), (.165, .0595)): ring(b, 'rope', (0, y, 0), r, .0055, 'y', 26, 6, (.50, .41, .26))
for a in circ(5): b.tube('rope', [(math.cos(a) * r, y, math.sin(a) * r) for y, r in ((.085, .061), (.105, .066), (.125, .069), (.145, .066), (.165, .061))], .0048, 5, [C4((.50, .41, .26))] * 5)
b.tube('rag', [(0, -.070, 0), (.004, -.092, .004), (.012, -.112, .012), (.010, -.130, .022)], [.020, .017, .012, .004], 8, [C4((.40, .34, .24)), C4((.34, .28, .2)), C4((.12, .08, .05)), C4((.05, .03, .02))]); b.done('w_pot')

# ---- crossbow: walnut tiller, steel prod, a bolt in the groove ----
def crossbow(full):
    b = M(); stock(b, [(.50, .012, .010, .010, 0), (.48, .014, .017, .015, 0), (.30, .018, .019, .018, 0), (.10, .024, .021, .021, 0), (.0, .029, .024, .023, 0), (-.06, .040, .020, .024, .1), (-.10, .055, .017, .022, .3), (-.17, .076, .018, .028, .3), (-.27, .100, .021, .046, .1), (-.34, .114, .022, .054, .05), (-.350, .116, .003, .010, 0)]); buttplate(b, -.342, .115, .0230, .055)
    PB = [(math.copysign(1, t) * .30 * math.sin(abs(t) * 1.25) / math.sin(1.25), .455 - .135 * (1 - math.cos(abs(t) * 1.25)) / (1 - math.cos(1.25)), .004) for t in np.linspace(-1, 1, 21)]; b.loft('steel', [[(x, y + math.cos(g) * .0065, z + math.sin(g) * (.020 - .011 * abs(i - 10) / 10)) for g in circ(8)] for i, (x, y, z) in enumerate(PB)], [[C4((.46, .47, .50))] * 8] * 21)
    ys = .165 if full else .318; b.tube('rope', [PB[0], (-.15, (PB[0][1] + ys) / 2, .0), (0, ys, -.004), (.15, (PB[0][1] + ys) / 2, .0), PB[-1]], .0034, 5, [C4((.80, .72, .55))] * 5); m = 30; b.tube('rope', [(math.cos(a) * .026 , .455 + .02 * math.sin(3 * a), .006 + math.sin(a) * .025) for a in np.linspace(0, 6 * pi, m)], .0055, 5, [C4((.50, .41, .26))] * m)
    if full:
        b.tube('haft', [(0, .17, -.010), (0, .54, -.010)], .0048, 7, [C4((.62, .46, .26))] * 2); b.add('steel', [(0, .60, -.010), (.010, .54, -.010), (0, .54, -.004), (-.010, .54, -.010), (0, .54, -.016)], [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1], [1, 4, 3, 2]], [(0, 0)] * 5, [C4((.8, .8, .84))] * 5, False)
        for s in (0, 1, 2): a = s * 2 * pi / 3 - pi / 2; b.add('rag', [(math.cos(a) * r, y, -.010 + math.sin(a) * r) for r, y in ((.004, .18), (.019, .185), (.017, .225), (.004, .25))], [[0, 1, 2, 3], [3, 2, 1, 0]], [(0, 0)] * 4, [C4((.55, .06, .04))] * 4, False)
    band(b, 'gilt', .16, .0085, .010, z=-.004); ring(b, 'steel', (0, .535, .006), .030, .0042, 'x', 18, 6, (.35, .35, .37)); b.tube('gilt', [(0, y, z) for y, z in ((.02, .048), (-.005, .072), (-.045, .078), (-.075, .060))], .0042, 6, [BR] * 4); b.tube('steel', [(0, -.02, .046), (0, -.034, .068)], [.004, .003], 5, [C4((.4, .4, .42))] * 2); b.done('w_cross' if full else 'w_crosse')
crossbow(True); crossbow(False)

# ---- double pistol: two barrels abreast, two cocks ----
PG = [(.27, .020, .024, .010), (.15, .024, .026, .015), (.02, .026, .025, .021), (-.04, .038, .021, .025), (-.09, .070, .018, .023), (-.125, .107, .019, .023), (-.14, .132, .025, .027), (-.15, .147, .006, .006)]
def pgrip(b, c=(.26, .125, .050), wide=1.): b.loft('haft', [[(math.cos(g) * w * (wide if y > -.05 else 1), y + math.sin(g) * h * .55, z + math.sin(g) * h * .9) for g in circ(12)] for y, z, w, h in PG], [[C4(c, .85 + .3 * math.sin(y * 60 + math.cos(g)) ** 2) for g in circ(12)] for y, *_ in PG]); b.loft('gilt', [[(math.cos(g) * r, y + math.sin(g) * r * .5, z + math.sin(g) * r) for g in circ(12)] for y, z, r in ((-.136, .126, .027), (-.146, .138, .029), (-.156, .148, .020), (-.158, .150, .001))], [[BR] * 12] * 4)
def cock(b, x, s): b.tube('steel', [(x, -.012, -.002), (x + s * .004, -.028, -.030), (x + s * .002, -.010, -.046), (x, .006, -.040)], [.008, .007, .008, .005], 6, [C4((.45, .45, .47))] * 4); b.tube('steel', [(x, .024, -.004), (x, .030, -.026)], [.006, .007], 6, [C4((.5, .5, .52))] * 2)
def guard(b): b.tube('gilt', [(0, .015, .046), (0, .0, .073), (0, -.035, .079), (0, -.055, .061)], .0037, 6, [BR] * 4); b.tube('steel', [(0, -.020, .046), (0, -.030, .066)], [.004, .003], 5, [C4((.4, .4, .42))] * 2)
b = M(); [barrel(b, 'steel', (x, -.02, 0), (0, 1, 0), .35, [(0, .012), (.05, .0170), (.3, .0160), (.93, .0135), (.95, .0165), (1, .0160)], col=(.26, .25, .24)) for x in (-.0155, .0155)]; pgrip(b, (.17, .07, .035)); guard(b); cock(b, .031, 1); cock(b, -.031, -1); [b.tube('gilt', [(-.0165, y, .001), (.0165, y, .001)], .0172, 12, [BR] * 2) for y in (.115, .245)]; b.done('w_double')

# ---- duckfoot: four barrels fanned out, for a man with four problems ----
b = M(); [barrel(b, 'gilt', (math.sin(a) * .02, .045 + .0 * abs(a), 0), (math.sin(a), math.cos(a), 0), .225, [(0, .0135), (.12, .0150), (.55, .0125), (.90, .0120), (.93, .0155), (1, .0150)], col=(.95, .9, .8)) for a in (-.42, -.14, .14, .42)]; b.loft('gilt', [[(math.cos(g) * w, y, math.sin(g) * h) for g in circ(16)] for y, w, h in ((-.035, .016, .014), (-.02, .027, .019), (.03, .042, .020), (.075, .056, .019), (.085, .054, .010))], [[BR] * 16] * 5); pgrip(b, (.24, .10, .045)); guard(b); cock(b, .0, 1); b.done('w_duck')

# ---- volley gun: seven barrels, one trigger, one shoulder ----
b = M(); H7 = [(0, 0)] + [(math.cos(a) * .0235, math.sin(a) * .0235) for a in circ(6)]; [barrel(b, 'steel', (x, -.02, z - .008), (0, 1, 0), .64, [(0, .0100), (.04, .0128), (.5, .0118), (.97, .0113), (1, .0118)], col=(.27, .27, .29), bore=.68) for x, z in H7]; [band(b, 'gilt', y, .0370, .012, z=-.008, n=20) for y in (.10, .34, .585)]
stock(b, [(.42, .026, .010, .008, 0), (.38, .030, .026, .012, 0), (.10, .032, .032, .020, 0), (.0, .034, .034, .028, 0), (-.06, .044, .026, .027, .1), (-.10, .060, .019, .024, .3), (-.17, .080, .019, .029, .3), (-.28, .106, .023, .050, .1), (-.36, .120, .025, .060, .05), (-.375, .122, .003, .010, 0)], .8); buttplate(b, -.366, .121, .0262, .0615); lock(b, .0, 1.45); b.done('w_nock')

# ---- hand mortar: a brass cup on a stock ----
b = M(); barrel(b, 'gilt', (0, -.02, 0), (0, 1, 0), .325, [(0, .014), (.04, .026), (.20, .026), (.25, .031), (.30, .028), (.42, .036), (.47, .054), (.52, .058), (.92, .058), (.94, .066), (1, .066)], n=22, col=(.92, .92, .92), bore=.80); [ring(b, 'gilt', (0, y, 0), r, .0045, 'y', 24, 6) for y, r in ((.155, .0585), (.215, .0585))]
stock(b, [(.10, .026, .014, .010, 0), (.08, .030, .027, .016, 0), (.0, .031, .029, .025, 0), (-.06, .042, .024, .026, .1), (-.10, .060, .020, .025, .3), (-.16, .082, .021, .030, .3), (-.26, .108, .025, .050, .1), (-.34, .121, .026, .060, .05), (-.355, .123, .003, .010, 0)], .75); buttplate(b, -.346, .122, .0270, .061); lock(b, .0, 1.25); b.tube('haft', [(0, .10, .040), (0, .24, .056), (0, .33, .062)], [.016, .015, .012], 10, [C4((.25, .11, .045))] * 3); band(b, 'gilt', .25, .016, .01, z=.057); b.done('w_mortar')
b = M(); b.loft('iron', [[(math.cos(g) * math.sin(a) * .052, -math.cos(a) * .052, math.sin(g) * math.sin(a) * .052) for g in circ(14)] for a in np.linspace(.01, pi - .01, 9)], [[C4((.10, .10, .11))] * 14] * 9); b.tube('gilt', [(0, .048, 0), (0, .060, 0)], [.012, .010], 8, [BR] * 2); b.tube('rope', [(0, .058, 0), (.004, .074, .002), (.012, .086, .004)], [.004, .004, .002], 5, [C4((.5, .4, .26))] * 3); b.done('w_bomb')
bl.save(sys.argv[1] + '/steel.blend')
