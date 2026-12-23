"""The room under the wheel, the same on every ship: door leaves, the captain's strongbox, the crew's bunks and their mess table.
usage: gen_cabin.py <blend dir> <gen_brig.py>   then  web_pack.py cabin.json cabin.blend ao:k_bunk,k_mess"""
import sys, re
src = open(sys.argv[2]).read(); exec(compile(src[src.index('import sys'):src.index("ports = (")].replace('sys.argv[2]', "''"), 'gen_brig', 'exec'))
U = lambda a, b: float(R.uniform(a, b))
def flush():
    for S_, n, mat in ((Wd, 'wood', 'plank'), (Pt, 'paint', 'paint'), (Gd, 'gilt', 'gold')):
        if S_.v: S_.out(n, mat); S_.__init__()
def done(name): flush(); g = take(); o = bl.join(name, list(g.values())) if len(g) > 1 else list(g.values())[0]; o.name = o.data.name = name
rod = lambda p, q, r, mat='iron', c=(1, 1, 1): tube('rod', [p, q], [r, r], mat, 7, 2., (*c, 1))
# ---- door leaf: hinge at the origin, runs along +x, outside face towards +z ----
W, HT = .645, 2.06
for i in range(4): w = W / 4; put(TEAL, (w * (i + .5), .01, 0), (w * (i + .5), HT, 0), w - .005, .06, up=(0, 0, 1))
for s in (-1, 1):
    for y, h in ((.11, .20), (1.02, .16), (HT - .10, .18)): put(RAIL, (.0, y, s * .042), (W, y, s * .042), .035, h, up=(0, 1, 0))
    for x in (.055, W - .055): put(RAIL, (x, .01, s * .042), (x, HT, s * .042), .10, .035, up=(0, 0, 1))
    for y0, y1 in ((.26, .90), (1.16, 1.82)):   # raised cream panels with a gilt bead
        block(CREAM, T((W / 2, (y0 + y1) / 2, s * .040)), W - .26, y1 - y0 - .06, .022)
        for a, b in (((.115, y0), (W - .115, y0)), ((.115, y1), (W - .115, y1)), ((.115, y0), (.115, y1)), ((W - .115, y0), (W - .115, y1))): put(GOLD, (*a, s * .052), (*b, s * .052), .022, .022)
    for y in (.32, 1.74):   # strap hinges
        rod((-.01, y - .07, s * .035), (-.01, y + .07, s * .035), .022); put((.10, .10, .11), (0, y, s * .066), (.40, y, s * .066), .012, .055, up=(0, 1, 0))
    lathe([(0, .05), (.012, .05), (.02, .018), (.05, .018), (.06, .038), (.085, .040), (.10, .022), (.104, 0)], 'gold', T((W - .055, 1.03, s * .058)) @ (Matrix() if s > 0 else Y(pi)), 12, GOLD)
done('k_door')
# ---- the captain's strongbox: 1.24 wide, back at -z, lid hinged at (0, .50, -.33) ----
L, D, HB = 1.24, .66, .50; WL = 0
for k in range(3):
    y = .07 + (k + .5) * (HB - .07) / 3
    for s in (-1, 1): put(OAK, (-L / 2, y, s * (D / 2 - .025)), (L / 2, y, s * (D / 2 - .025)), .05, (HB - .07) / 3 - .004, up=(0, 1, 0)); put(OAK, (s * (L / 2 - .025), y, -D / 2 + .05), (s * (L / 2 - .025), y, D / 2 - .05), .05, (HB - .07) / 3 - .004, up=(0, 1, 0))
block(WALE, T((0, .075, 0)), L - .06, .03, D - .06)
for s in (-1, 1):
    put(RAIL, (-L / 2 - .02, .05, s * (D / 2 - .01)), (L / 2 + .02, .05, s * (D / 2 - .01)), .08, .10, up=(0, 1, 0)); put(RAIL, (s * (L / 2 - .01), .05, -D / 2), (s * (L / 2 - .01), .05, D / 2), .08, .10, up=(0, 1, 0))
    for x in (-L / 2 + .03, -.27, .27, L / 2 - .03): put((.16, .15, .15), (x, .02, s * (D / 2 + .008)), (x, HB, s * (D / 2 + .008)), .075, .016, up=(0, 0, 1)); [lathe([(0, .016), (.008, .014), (.014, 0)], 'gold', T((x, y, s * (D / 2 + .016))) @ (Matrix() if s > 0 else Y(pi)), 7, GOLD) for y in (.13, .28, .44)]
    tube('hnd', [(s * (L / 2 + .01), .34, -.11), (s * (L / 2 + .06), .31, -.09), (s * (L / 2 + .065), .29, 0), (s * (L / 2 + .06), .31, .09), (s * (L / 2 + .01), .34, .11)], .014, 'iron', 6)
block(GOLD, T((0, .36, D / 2 + .018)), .17, .20, .02); block((.03, .025, .02), T((0, .35, D / 2 + .029)), .022, .07, .004, b=.0005); lathe([(0, .024), (.004, .024), (.005, 0)], 'iron', T((0, .385, D / 2 + .028)), 9)
done('k_box')
def arc(t, r=1.): a = pi * t; return (-math.cos(a) * D / 2 * r, math.sin(a) * .25 * r)   # z, y over the lid
n = 9
for i in range(n): (z0, y0), (z1, y1) = arc(i / n), arc((i + 1) / n); m = ((z0 + z1) / 2, (y0 + y1) / 2); put(OAK, (-L / 2, m[1], m[0] + D / 2), (L / 2, m[1], m[0] + D / 2), math.hypot(z1 - z0, y1 - y0) + .012, .035, up=(0, max(.05, math.sin(pi * (i + .5) / n)), -math.cos(pi * (i + .5) / n) * .8))
for s in (-1, 1):   # the two ends of the lid
    for i in range(6): z = -D / 2 + (i + .5) * D / 6; put(OAK, (s * (L / 2 - .03), 0, z + D / 2), (s * (L / 2 - .03), .25 * math.sqrt(max(0, 1 - (z / (D / 2)) ** 2)) - .01, z + D / 2), D / 6, .04, up=(1, 0, 0), ends=False)
for x in (-L / 2 + .03, -.27, .27, L / 2 - .03):
    for i in range(n): (z0, y0), (z1, y1) = arc(i / n, 1.075), arc((i + 1) / n, 1.075); put((.16, .15, .15), (x, y0, z0 + D / 2), (x, y1, z1 + D / 2), .075, .014, up=(0, math.sin(pi * (i + .5) / n), -math.cos(pi * (i + .5) / n)), ends=False)
put(RAIL, (-L / 2 - .02, .01, D - .005), (L / 2 + .02, .01, D - .005), .045, .05); block(GOLD, T((0, -.01, D + .035)), .11, .15, .025)
# a gilt skull on top of the lid's front
lathe([(0, 0), (.0, .055), (.03, .066), (.07, .058), (.095, .03), (.10, 0)], 'gold', T((0, .19, D / 2 + .20)) @ X(.75), 14, GOLD)
done('k_lid')
# ---- two bunks, one over the other: 2.05 along z, .86 deep, wall side at -x ----
LZ, DX = 2.05, .86
for z in (-LZ / 2, LZ / 2):
    for x in (-DX / 2, DX / 2): put(RAIL, (x, 0, z), (x, 1.98, z), .085, .085, up=(0, 0, 1)); lathe([(0, .05), (.03, .06), (.08, .045), (.10, 0)], 'plank', T((x, 1.98, z)) @ UP, 9, RAIL)
    for y in (.34, 1.30): put(OAK, (-DX / 2, y + .12, z), (DX / 2, y + .12, z), .05, .30, up=(0, 1, 0))
def pad(y, c, seed):   # a mattress, a pillow and a blanket somebody has slept under
    q = np.random.default_rng(seed); block(IVORY, T((0, y + .10, 0)), DX - .10, .13, LZ - .10, b=.035); block((.55, .50, .38), T((.0, y + .20, -LZ / 2 + .25)) @ X(.10), DX - .28, .12, .34, b=.05)
    nx, nz = 14, 26; V, F, U_, C = [], [], [], []; z0, z1 = -LZ / 2 + .55, LZ / 2 - .05
    for i in range(nz + 1):
        for j in range(nx + 1):
            u, v = j / nx * 2 - 1, i / nz; o = max(0, abs(u) - .82) / .18; x = u * (DX / 2 - .01); h = y + .19 + .035 * math.sin(u * 4 + seed) * math.sin(v * 9 + seed) + .022 * math.sin(u * 11 + v * 7) + .05 * math.exp(-((u + .2) / .5) ** 2) - .13 * o ** 1.5; V.append((x, h, z0 + (z1 - z0) * v + .03 * math.sin(u * 5 + seed) * (v < .1))); st = .62 if int(v * 13) % 4 == 0 else 1; k = float(q.uniform(.9, 1.1)); C.append([a * k * st for a in c] + [1])
    for i in range(nz):
        for j in range(nx): a = i * (nx + 1) + j; F.append([a, a + nx + 1, a + nx + 2, a + 1]); U_ += [(V[k][0], V[k][2]) for k in (a, a + nx + 1, a + nx + 2, a + 1)]
    sl.parts.append(bl.mesh('blanket', V, F, 'rope', U_, C))
for y, c, sd in ((.34, (.62, .11, .07), 1), (1.30, (.10, .30, .42), 5)):
    for x in (-DX / 2, DX / 2): put(OAK, (x, y + .06, -LZ / 2), (x, y + .06, LZ / 2), .05, .18, up=(0, 1, 0))
    for i in range(8): put(HONEY, (-DX / 2, y - .01, -LZ / 2 + (i + .5) * LZ / 8), (DX / 2, y - .01, -LZ / 2 + (i + .5) * LZ / 8), .18, .03)
    pad(y, c, sd)
for y in (.62, .92, 1.22): put(RAIL, (DX / 2 + .045, y, LZ / 2 - .52), (DX / 2 + .045, y, LZ / 2 - .08), .04, .06)
for z in (LZ / 2 - .52, LZ / 2 - .08): put(RAIL, (DX / 2 + .045, .0, z), (DX / 2 + .045, 1.5, z), .05, .06, up=(0, 0, 1))
tube('strap', [(DX / 2 + .05, 1.72, -LZ / 2 + .02), (DX / 2 + .10, 1.40, -LZ / 2 + .05), (DX / 2 + .06, 1.10, -LZ / 2 + .02)], .012, 'rope', 5); lathe([(0, .0), (.01, .10), (.10, .14), (.24, .12), (.30, .05), (.31, 0)], 'rope', T((DX / 2 + .12, .86, -LZ / 2 + .06)) @ UP, 11, (.75, .55, .35))   # somebody's kit bag on the post
done('k_bunk')
# ---- the crew's table: 1.7 along z, .84 deep; a bench on +x, two stools on -x ----
for i in range(4): put(HONEY, (-.42 + .105 + i * .21, .76, -.85), (-.42 + .105 + i * .21, .76, .85), .204, .05)
for z in (-.62, .62):
    for x in (-.26, .26): put(OAK, (x, 0, z), (x * .75, .74, z), .10, .09, up=(0, 0, 1))
    put(OAK, (-.36, .69, z), (.36, .69, z), .08, .09); put(OAK, (-.36, .05, z), (.36, .05, z), .10, .09)
put(OAK, (0, .30, -.62), (0, .30, .62), .07, .10)
for i in range(2): put(OAK, (.78 + i * .16, .44, -.85), (.78 + i * .16, .44, .85), .155, .05)
for z in (-.6, .6): put(OAK, (.86, 0, z), (.86, .42, z), .28, .06, up=(0, 0, 1))
for z in (-.42, .42):
    lathe([(0, .19), (.045, .20), (.05, .19), (.05, 0)], 'plank', T((-.82, .42, z)) @ UP, 13, HONEY)
    for k in range(3): a = k * 2.094 + z; rod((-.82 + math.cos(a) * .11, .43, z + math.sin(a) * .11), (-.82 + math.cos(a) * .19, 0, z + math.sin(a) * .19), .022, 'plank', OAK)
def mug(x, z, a): m = T((x, .785, z)) @ Y(a); lathe([(0, .045), (.02, .05), (.11, .045), (.115, .040), (.095, .038), (.09, 0)], 'plank', m @ UP, 11, RAIL); [lathe([(y - .006, .051), (y + .006, .051)], 'iron', m @ UP, 11) for y in (.03, .09)]; tube('mh', [(.045, .09, 0), (.085, .08, 0), (.085, .04, 0), (.047, .03, 0)], .008, 'iron', 5) if False else tube('mh', [(m @ Vector(p))[:] for p in ((.045, .09, 0), (.085, .08, 0), (.085, .04, 0), (.047, .03, 0))], .008, 'iron', 5)
mug(.24, -.42, .4); mug(.26, .55, 2.2); mug(-.25, .30, 3.4); mug(-.10, -.66, 1.2)
lathe([(0, 0), (0, .05), (.13, .052), (.17, .03), (.20, .018), (.27, .018), (.275, .022), (.285, .022), (.285, 0)], 'gem', T((.06, .785, .12)) @ UP, 12, (.02, .10, .05)) if False else lathe([(0, 0), (0, .05), (.13, .052), (.17, .03), (.20, .018), (.27, .018), (.275, .022), (.285, .022), (.285, 0)], 'lacq', T((.06, .785, .12)) @ UP, 12, (.03, .10, .05))
for k, (x, z, a) in enumerate(((.20, -.12, .3), (.24, -.04, .7), (.19, .02, 1.2), (-.24, -.18, 2.1), (-.20, -.10, 2.6), (-.26, -.02, 3.3), (-.02, -.12, .1), (.0, -.20, 1.0))): block(IVORY, T((x, .788 + k * .0006, z)) @ Y(a), .062, .0012, .092, b=.0002); block(RED if k % 2 else WALE, T((x, .7888 + k * .0006, z)) @ Y(a), .022, .0008, .028, b=.0002)
for k in range(9): a = k * 2.4; r = .02 * math.sqrt(k); lathe([(0, .013), (.003, .013), (.0032, 0)], 'gold', T((-.02 + math.cos(a) * r * 1.6, .787 + .003 * (k % 3), -.34 + math.sin(a) * r * 1.6)) @ UP, 9, GOLD)
lathe([(0, .13), (.012, .14), (.02, .15), (.016, .13), (.008, 0)], 'iron', T((.02, .785, .62)) @ UP, 15); lathe([(0, 0), (.0, .07), (.05, .09), (.09, .05), (.095, 0)], 'paint', T((.02, .797, .62)) @ UP, 11, (.42, .22, .08)); block((.62, .42, .10), T((-.09, .83, .64)) @ Y(.5), .07, .05, .05)   # bread and cheese
lathe([(0, .07), (.012, .072), (.018, .02), (.03, .02), (.034, .028), (.14, .026), (.145, 0)], 'paint', T((.26, .785, .30)) @ UP, 10, IVORY); lathe([(0, .006), (.018, .012), (.045, .007), (.07, 0)], 'pane', T((.26, .925, .30)) @ UP, 7, GOLD)
done('k_mess')
bl.save(f'{BL}/cabin.blend'); print({o.name: len(o.data.polygons) for o in bpy.data.objects})
