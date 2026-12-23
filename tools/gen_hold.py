"""Below decks: the magazine, the crew's berth and the galley, shot racks on the gun deck, and the furniture a captain can put in the cabin.
usage: gen_hold.py <blend dir> <gen_brig.py>   then  web_pack.py hold.json hold.blend ao:hold"""
import sys, re
src = open(sys.argv[2]).read(); exec(compile(src[src.index('import sys'):src.index("ports = (")].replace('sys.argv[2]', "''").replace("BL = sys.argv[1]", "BL = sys.argv[1]"), 'gen_brig', 'exec'))
U = lambda a, b: float(R.uniform(a, b)); IRON = 'iron'
def done(name): flush(); g = take(); o = bl.join(name, list(g.values())) if len(g) > 1 else list(g.values())[0]; o.name = o.data.name = name
def flush():
    for S_, n, mat in ((Wd, 'wood', 'plank'), (Pt, 'paint', 'paint'), (Gd, 'gilt', 'gold')):
        if S_.v: S_.out(n, mat); S_.__init__()
def cask(x, y, z, h=.86, r=.32, c=OAK, band=None, n=12, m=None):
    m = m or T((x, y, z)) @ UP; lathe([(0, 0), (0, r * .80), (h * .02, r * .84), (h * .25, r * .97), (h * .5, r * 1.03), (h * .75, r * .97), (h * .98, r * .84), (h, r * .80), (h * .97, r * .74), (h * .97, 0)], 'plank', m, n, tint(c, .15))
    for t in (.06, .28, .72, .94): k = r * (1.03 - .20 * (abs(t - .5) * 2) ** 2.2); lathe([(h * t - .025, k), (h * t - .025, k + .012), (h * t + .025, k + .012), (h * t + .025, k)], 'paint' if band else 'iron', m, n, band or (1, 1, 1))
def bulk(z, door):   # plank wall across the hull with a doorway
    x = -4.6
    while x < 4.6:
        w = .30; xm = x + w / 2; x += w; lo = 1.5
        if abs(xm) > hw(z, 2.6) - .14: continue
        while abs(xm) > hw(z, lo) - .16 and lo < 3: lo += .1
        hi = 3.72; lo = 3.42 if abs(xm - door) < .62 else lo; put(OAK, (xm, lo, z), (xm, hi, z), w - .008, .08, up=(0, 0, 1), ends=False)
    for s in (-1, 1): put(RAIL, (door + s * .66, 1.5, z), (door + s * .66, 3.45, z), .14, .16, up=(0, 0, 1))
    put(RAIL, (door - .74, 3.45, z), (door + .74, 3.45, z), .18, .14)
# ---- the magazine, aft: shot in racks, powder in red-banded kegs ----
bulk(-6.6, 0); RK = []
for s in (-1, 1):
    x = s * 2.55
    for k in range(3):
        y = 1.86 + k * .50; d = .30 - k * .03
        for q in (-1, 1): put(RAIL, (x + s * .1 * k + q * .20, y, -12.6), (x + s * .1 * k + q * .20, y, -8.0), .07, .10)
        put(OAK, (x + s * .1 * k, y - .10, -12.6), (x + s * .1 * k, y - .10, -8.0), .36, .05)
        for i in range(10): RK.append((round(x + s * .1 * k, 3), round(y + .07, 3), round(-12.35 + i * .455, 3)))
    for z in (-12.65, -10.3, -7.95): put(OAK, (x - .27, 1.5, z), (x - .10, 3.15, z), .12, .10, up=(0, 0, 1)); put(OAK, (x + s * .32, 1.5, z), (x + s * .42, 3.15, z), .12, .10, up=(0, 0, 1))
for i, (x, z) in enumerate(((-1.0, -13.4), (-.35, -13.5), (.35, -13.45), (1.0, -13.35), (-.66, -12.85), (.68, -12.8))): cask(x, 1.5, z, .58, .23, OAK, (.42, .035, .02))
for x in (-.35, .32): cask(x, 2.08, -13.45, .58, .23, OAK, (.42, .035, .02))
block(OAK, T((0, 1.62, -10.3)), .9, .24, 1.3); put(RAIL, (-.45, 1.80, -10.95), (-.45, 1.80, -9.65), .06, .12); put(RAIL, (.45, 1.80, -10.95), (.45, 1.80, -9.65), .06, .12); put(RAIL, (-.45, 1.80, -10.95), (.45, 1.80, -10.95), .06, .12); put(RAIL, (-.45, 1.80, -9.65), (.45, 1.80, -9.65), .06, .12)
for i in range(3):
    for j in range(5): RK.append((round(-.25 + i * .25, 3), 1.85, round(-10.8 + j * .25, 3)))
block(RED, T((0, 3.18, -6.52)), 1.0, .26, .04)
# ---- the berth: hammocks, a mess table, sea chests ----
def hammock(x, z0, z1, y, c):
    V, F, U_, C = [], [], [], []; n = 12; w = .46
    for i in range(n + 1):
        t = i / n; z = z0 + (z1 - z0) * (.12 + .76 * t); sag = .52 * (1 - (2 * t - 1) ** 2); k = .30 + .70 * math.sin(pi * t) ** .6
        for j in range(7): u = j / 6 * 2 - 1; V.append((x + u * w * k, y - sag + .22 * u * u * k, z)); C.append([q * (.82 + .25 * abs(u)) for q in c] + [1])
    for i in range(n):
        for j in range(6): q = i * 7 + j; F.append([q, q + 1, q + 8, q + 7]); U_ += [(0, 0)] * 4
    sl.parts.append(bl.mesh('ham', V, F, 'rope', U_, C))
    for e, z in ((0, z0), (n, z1)):
        for j in (0, 2, 4, 6): sl.rope(V[e * 7 + j], (x, y + .12, z), .02, .012, 2)
for x, z0, z1, y, c in ((-2.75, -5.9, -3.2, 2.95, (1.7, 1.55, 1.2)), (2.75, -5.9, -3.2, 2.95, (1.5, 1.45, 1.3)), (2.75, -3.0, -.3, 2.95, (1.7, 1.35, .95)), (-2.75, -3.0, -.3, 2.95, (1.5, 1.5, 1.35))):
    hammock(x, z0, z1, y, c)
for x in (-2.75, 2.75):
    for z in (-6.0, -3.1, -.2): put(OAK, (x, 1.5, z), (x, 3.7, z), .16, .16, up=(0, 0, 1))
for i in range(4): put(HONEY, (-.42 + i * .28, 2.24, -4.9), (-.42 + i * .28, 2.24, -2.3), .27, .06)
for z in (-4.6, -2.6): put(RAIL, (-.45, 1.5, z), (-.3, 2.2, z), .10, .10, up=(0, 0, 1)); put(RAIL, (.45, 1.5, z), (.3, 2.2, z), .10, .10, up=(0, 0, 1))
for s in (-1, 1): put(HONEY, (s * .95, 1.93, -4.8), (s * .95, 1.93, -2.4), .28, .06); [put(RAIL, (s * .95, 1.5, z), (s * .95, 1.9, z), .22, .07, up=(0, 0, 1)) for z in (-4.5, -2.7)]
for x, z in ((-.2, -4.3), (.22, -3.6), (-.15, -2.9)): lathe([(0, .055), (.02, .06), (.15, .055), (.16, .045), (.10, .04), (.03, .04)], 'plank', T((x, 2.27, z)) @ UP, 9, tint(OAK))
lathe([(0, .02), (.01, .14), (.03, .16), (.035, .13), (.02, 0)], 'gold', T((.1, 2.27, -4.0)) @ UP, 14, (.8, .75, .7))
# ---- galley forward: brick hearth, iron pot, casks and sacks ----
for i in range(4):
    for j in range(5): block(RED if False else OAK, T((-.62 + j * .31 + (.155 if i % 2 else 0) * (j < 4), 1.56 + i * .12, 9.6)), .30, .11, 1.1, b=.012)
lathe([(0, .10), (.02, .22), (.10, .30), (.24, .32), (.34, .27), (.36, .31), (.38, .30), (.36, .25), (.1, .24)], 'iron', T((0, 2.02, 9.6)) @ UP, 14)
tube('hang', [(-.6, 1.98, 9.6), (-.6, 2.9, 9.6), (0, 3.0, 9.6), (.6, 2.9, 9.6), (.6, 1.98, 9.6)], .025, 'iron', 5); tube('flue', [(.0, 2.95, 10.2), (0, 3.8, 10.2)], .16, 'iron', 9)
for x, z in ((-2.6, 8.2), (-1.9, 8.0), (-2.4, 8.9), (2.5, 8.1), (1.9, 7.8), (2.2, 8.9), (1.7, 10.6), (-1.6, 10.8)): cask(x, 1.5, z, U(.78, .92), U(.29, .34), OAK)
cask(-2.2, 2.42, 8.45, .8, .30, OAK, m=T((-2.6, 2.70, 8.45)) @ Y(pi / 2))
for x, z in ((3.0, 3.4), (3.0, 4.3), (2.6, 5.4), (3.0, 1.2)): s = U(.62, .78); block(HONEY, T((x, 1.5 + s / 2, z)) @ Y(U(-.2, .2)), s, s, s * 1.15); [block(OAK, T((x, 1.5 + s / 2, z)) @ T((0, q * s * .42, 0)), s * 1.04, s * .13, s * 1.19) for q in (-1, 1)]
for x, z, r in ((.75, 8.0, .30), (.55, 7.45, .26), (1.15, 7.4, .27)): lathe([(0, r * .8), (.06, r), (r * .9, r * 1.08), (r * 1.6, r * .7), (r * 1.85, r * .25), (r * 2.05, r * .34), (r * 2.0, 0)], 'rope', T((x, 1.5, z)) @ UP, 10, (1.5, 1.25, .85))
done('hold')
# ---- shot garland that stands beside each gun (origin on the deck, long side along z) ----
put(RAIL, (-.13, .06, -.42), (-.13, .06, .42), .06, .12); put(RAIL, (.13, .06, -.42), (.13, .06, .42), .06, .12); put(RAIL, (-.16, .06, -.42), (.16, .06, -.42), .06, .12); put(RAIL, (-.16, .06, .42), (.16, .06, .42), .06, .12); put(OAK, (0, .025, -.42), (0, .025, .42), .28, .04); done('d_garland')
# ---- furniture: origin on the floor, front towards +z ----
def rug(name, c, d, e, L=2.6, W=1.7):
    V, F, U_, C = [], [], [], []; nx, nz = 26, 40
    for i in range(nz + 1):
        for j in range(nx + 1):
            u, v = j / nx * 2 - 1, i / nz * 2 - 1; V.append((u * W / 2, .018 + .006 * math.sin(i * 1.3 + j * .6), v * L / 2)); b = max(abs(u) * W / 2 - W / 2, abs(v) * L / 2 - L / 2); q = abs(u) * 1.5 + abs(v) * 1.2; col = e if b > -.05 else d if b > -.13 else e if b > -.17 else c
            if b <= -.17: col = d if .52 < q < .66 or (abs(math.sin(u * 9)) * abs(math.sin(v * 13)) > .86) else e if q < .20 or .74 < q < .80 else c
            k = U(.85, 1.12); C.append([x * k for x in col] + [1])
    for i in range(nz):
        for j in range(nx): q = i * (nx + 1) + j; F.append([q, q + nx + 1, q + nx + 2, q + 1]); U_ += [(0, 0)] * 4
    sl.parts.append(bl.mesh('rug', V, F, 'rope', U_, C, smooth=False))
    for s in (-1, 1):
        for j in range(26): x = -W / 2 + (j + .5) * W / 26; tube('fr', [(x, .02, s * L / 2), (x + U(-.01, .01), .012, s * (L / 2 + .09))], .008, 'rope', 3, .4, (2, 1.9, 1.5, 1))
    done(name)
rug('d_rug', (.95, .10, .06), (1.9, 1.3, .55), (.10, .14, .30)); rug('d_rug2', (.08, .30, .42), (1.9, 1.6, 1.1), (.75, .16, .06))
# armchair
for s in (-1, 1):
    for z, h in ((-.26, 1.18), (.26, .66)): put(RAIL, (s * .29, 0, z), (s * .29, h, z - (.10 if h > 1 else 0)), .07, .07, up=(0, 0, 1))
    put(RAIL, (s * .29, .68, -.30), (s * .29, .68, .32), .08, .06); block(RED, T((s * .29, .55, 0)), .04, .20, .46)
block(OAK, T((0, .40, 0)), .60, .08, .58); block(RED, T((0, .49, .01)), .54, .13, .52, b=.03); block(RED, T((0, .86, -.31)) @ X(.10), .52, .56, .09, b=.03); block(RAIL, T((0, 1.18, -.36)), .66, .10, .07); block(GOLD, T((0, 1.25, -.36)), .30, .05, .05); done('d_chair')
# writing desk with papers, ink and a skull
for i in range(4): put(HONEY, (-.72, .78, -.30 + i * .20), (.72, .78, -.30 + i * .20), .195, .05)
for s in (-1, 1): block(OAK, T((s * .52, .40, 0)), .36, .70, .68); [block(RAIL, T((s * .52, .20 + k * .21, .345)), .30, .17, .03) for k in range(3)]; [lathe([(0, .018), (.03, .022), (.035, 0)], 'gold', T((s * .52, .20 + k * .21, .36)), 7, GOLD) for k in range(3)]
block(IVORY, T((-.18, .812, .06)) @ Y(.2), .42, .006, .30, b=.0005); block(IVORY, T((.12, .816, .02)) @ Y(-.3), .30, .006, .40, b=.0005); lathe([(0, .04), (.05, .045), (.06, .02), (.075, .02)], 'gold', T((.42, .806, -.12)) @ UP, 9, GOLD); tube('quill', [(.42, .86, -.12), (.46, 1.0, -.14), (.52, 1.10, -.18)], [.004, .012, .002], 'paint', 4, 2., (*IVORY, 1)); done('d_desk')
# bookshelf
for s in (-1, 1): put(OAK, (s * .56, 0, 0), (s * .56, 1.95, 0), .06, .32, up=(0, 0, 1))
for y in (.08, .55, 1.0, 1.45, 1.92): put(OAK, (-.56, y, 0), (.56, y, 0), .32, .05)
block(OAK, T((0, 1.0, -.15)), 1.1, 1.9, .02)
for y in (.10, .575, 1.025, 1.475):
    x = -.50
    while x < .44:
        w = U(.03, .075); h = U(.24, .36); c = [RED, TEAL, OAK, WALE, CREAM][int(U(0, 5))]; lean = U(-.10, .02) if R.random() < .2 else 0
        if R.random() < .12: x += .12; continue
        block(c, T((x + w / 2, y + h / 2, .0)) @ Z(lean), w, h, U(.18, .24), b=.006); x += w + .004
done('d_shelf')
# globe on a stand
tube('gl', [(math.cos(a) * .30, .82 + math.sin(a) * .30, 0) for a in np.linspace(-1.2, 1.9, 15)], .018, 'gold', 6, 2., (*GOLD, 1)); lathe([(0, .26), (.04, .28), (.07, .20), (.10, .05), (.45, .035), (.52, .06)], 'plank', T((0, 0, 0)) @ UP, 12, RAIL)
V, F, U_, C = [], [], [], []
for i in range(17):
    for j in range(24):
        t = pi * i / 16; g = j / 24 * 2 * pi; p = Vector((math.sin(t) * math.cos(g), math.cos(t), math.sin(t) * math.sin(g))); n = math.sin(p.x * 3.1 + 1) + math.sin(p.y * 4 + p.z * 2.3) + math.sin(p.z * 5.1 - p.x * 2); V.append(p * .255 + Vector((0, .82, 0))); C.append([*((.50, .36, .13) if n > .55 else (.62, .52, .30) if n > .40 else (.05, .19, .21)), 1])
for i in range(16):
    for j in range(24): a, b = i * 24 + j, i * 24 + (j + 1) % 24; F.append([a, a + 24, b + 24, b][::-1]); U_ += [(j / 8, i / 8)] * 4
sl.parts.append(bl.mesh('globe', V, F, 'paint', U_, C)); done('d_globe')
# candle stand
lathe([(0, .20), (.03, .21), (.06, .10), (.10, .035), (1.15, .028), (1.18, .06), (1.21, .02)], 'iron', UP, 9)
for i in range(3): a = i * 2.094; x, z = math.cos(a) * .20, math.sin(a) * .20; tube('arm', [(0, 1.05, 0), (x * .6, 1.02, z * .6), (x, 1.16, z)], .012, 'iron', 5); lathe([(0, .045), (.015, .05), (.02, .03), (.17, .027), (.172, 0)], 'paint', T((x, 1.16, z)) @ UP, 8, IVORY); lathe([(0, .008), (.02, .016), (.05, .010), (.08, 0)], 'pane', T((x, 1.335, z)) @ UP, 6, GOLD)
done('d_candle')
# rack of blades
block(OAK, T((0, .06, 0)), 1.2, .12, .34); [put(RAIL, (s * .55, 0, 0), (s * .55, 1.15, 0), .08, .10, up=(0, 0, 1)) for s in (-1, 1)]; put(RAIL, (-.6, .88, .0), (.6, .88, .0), .12, .06)
for i in range(4): x = -.39 + i * .26; tube('bl', [(x, .14, .09), (x + .015, .55, .09), (x - .03, .98, .09)], [.006, .022, .020], 'iron', 4); lathe([(0, .07), (.02, .075), (.04, .03)], 'gold', T((x - .03, .98, .09)) @ UP, 9, GOLD); tube('hd', [(x - .03, 1.0, .09), (x - .035, 1.14, .09)], [.018, .022], 'plank', 6, 2., (*WALE, 1))
done('d_rack')
# rum cask on a cradle
for z in (-.24, .24): block(OAK, T((0, .12, z)), .66, .24, .10)
cask(0, 0, 0, .92, .34, OAK, m=T((0, .52, -.46))); lathe([(0, .02), (.08, .025), (.09, .012)], 'gold', T((0, .34, .46)), 8, GOLD); done('d_cask')
# potted palm
lathe([(0, .16), (.02, .18), (.30, .24), (.33, .26), (.36, .24), (.33, .21), (.32, 0)], 'paint', UP, 14, TEAL)
for i in range(11):
    a = i * 2.399; L = U(.55, .85); e = U(.7, 1.35); p = Vector((0, .32, 0)); V, F, U_, C = [], [], [], []
    for k in range(7): d = Vector((math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))); s = Vector((-math.sin(a), 0, math.cos(a))); w = .055 * math.sin(pi * min(.08 + k / 6.2, 1)); V += [p - s * w, p + s * w]; C += [[.10 + .02 * k, .30 + .06 * k, .05, 1]] * 2; p = p + d * L / 6; e -= .28
    for k in range(6): F.append([k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2]); U_ += [(0, 0)] * 4
    sl.parts.append(bl.mesh('lf', V, F, 'paint', U_, C))
done('d_plant')
# shark jaw on a board (hangs on a wall, back at z=0, centre at the origin)
block(OAK, T((0, 0, .02)), 1.15, .82, .04); jw = [(math.cos(a) * .40, math.sin(a) * .28 + .01, .09 + .05 * abs(math.cos(a))) for a in np.linspace(0, 2 * pi, 25)]; tube('jaw', jw, [.045] * 25, 'paint', 6, 2., (*IVORY, 1))
for i in range(24): p, q = Vector(jw[i]), Vector(jw[i + 1]); m = (p + q) / 2; c = -Vector((m.x, m.y, 0)).normalized(); s = (q - p) * .42; sl.parts.append(bl.mesh('t', [m - s + c * .03, m + s + c * .03, m + c * .13 + Vector((0, 0, .03)), m + c * .03 + Vector((0, 0, .02))], [[0, 1, 2], [1, 3, 2], [3, 0, 2]], 'paint', [(0, 0)] * 9, [[.9, .88, .8, 1]] * 4, smooth=False))
done('d_jaw')
# framed sea chart for the wall
block(IVORY, T((0, 0, .02)), 1.30, .86, .02, b=.001)
for p, q in (((-.68, -.46), (.68, -.46)), ((.68, -.46), (.68, .46)), ((.68, .46), (-.68, .46)), ((-.68, .46), (-.68, -.46))): put(GOLD, (*p, .035), (*q, .035), .07, .05, up=(0, 0, 1))
for cx, cy, r in ((-.32, .12, .17), (.22, .18, .11), (.36, -.16, .15), (-.10, -.20, .09), (-.46, -.22, .06)): V = [(cx + math.cos(a) * r * (1 + .22 * math.sin(a * 3 + cx * 9)), cy + math.sin(a) * r * .7 * (1 + .2 * math.sin(a * 5)), .032) for a in np.linspace(0, 2 * pi, 19)[:-1]]; sl.parts.append(bl.mesh('is', V, [list(range(18))], 'paint', [(0, 0)] * 18, [[.42, .30, .13, 1]] * 18, smooth=False))
for i in range(7): block(RED, T((-.26 + i * .10, .02 - .05 * math.sin(i), .034)) @ Z(.3), .05, .012, .004, b=.0004)
done('d_map')
# black banner for the wall
V, F, U_, C = [], [], [], []
for i in range(13):
    for j in range(9): u, v = j / 8, i / 12; V.append((-.45 + .9 * u, .62 - 1.3 * v + (.16 * abs(u - .5) * 2 if i == 12 else 0), .05 + .025 * math.sin(u * 14 + v * 2) * (.3 + v))); C.append([.16, .025, .02, 1])
for i in range(12):
    for j in range(8): q = i * 9 + j; F.append([q, q + 9, q + 10, q + 1]); U_ += [(0, 0)] * 4
sl.parts.append(bl.mesh('ban', V, F, 'paint', U_, C)); put(GOLD, (-.54, .66, .05), (.54, .66, .05), .05, .05); sl.parts.append(bl.mesh('sk', [(math.cos(a) * .17, .10 + math.sin(a) * (.17 if math.sin(a) > -.2 else .20), .10) for a in np.linspace(0, 2 * pi, 17)[:-1]], [list(range(16))], 'paint', [(0, 0)] * 16, [[*IVORY, 1]] * 16, smooth=False))
for x in (-.065, .065): sl.parts.append(bl.mesh('ey', [(x + math.cos(a) * .042, .11 + math.sin(a) * .048, .104) for a in np.linspace(0, 2 * pi, 11)[:-1]], [list(range(10))], 'paint', [(0, 0)] * 10, [[.01, .01, .01, 1]] * 10, smooth=False))
for s in (-1, 1): block(IVORY, T((0, -.16, .09)) @ Z(s * .7), .5, .045, .012, b=.004)
done('d_banner')
bl.save(f'{BL}/hold.blend'); json_ = __import__('json'); json_.dump(RK, open(f'{BL}/racks.json', 'w'), separators=(',', ':')); print(len(RK), 'shot in racks', {o.name: len(o.data.polygons) for o in bpy.data.objects})
