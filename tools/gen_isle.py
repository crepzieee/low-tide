"""Buildings for the islands: pier, tavern hut, market stall, tide bell, fort walls, ruin arch, signpost, treasure mark, gallows sign."""
import sys, math, numpy as np, bl, shiplib as sl, bpy
from mathutils import Matrix, Vector
from shiplib import Soup, beam, tube, rope, line, lathe, shade, take
BL = sys.argv[1]; bl.reset(); sl.seed(33); R = sl.R; T = Matrix.Translation; X = lambda a: Matrix.Rotation(a, 4, 'X'); Y = lambda a: Matrix.Rotation(a, 4, 'Y')
def part(name, build): build(); g = take(); o = bl.join(name, list(g.values())) if len(g) > 1 else list(g.values())[0]; o.name = name; o.data.name = name
def pier():   # 40 m along z, deck at 0, legs 18 m so it still stands when the tide is out
    S = Soup()
    for i in range(133): S.box(T((R.uniform(-.05, .05), -.04 + R.uniform(-.012, .012), i * .3 + .15)) @ Y(math.pi / 2 + R.uniform(-.012, .012)), .285, .08, 3.4 + R.uniform(-.12, .12), ends=True)
    for s in (-1, 1): beam(S, (s * 1.2, -.22, 0), (s * 1.2, -.22, 40), .2, .26, [.6, .55, .5, 1])
    S.out('d')
    for z in range(2, 41, 4):
        for s in (-1, 1): tube('leg', line((s * 1.55, -18, z), (s * 1.5, .75 + R.uniform(0, .4), z), 3), .16, 'spar', 7)
        S2 = Soup(); beam(S2, (-1.7, -.42, z), (1.7, -.42, z), .18, .22, [.55, .5, .45, 1]); beam(S2, (-1.5, -4.5, z), (1.5, -1, z), .1, .16, [.5, .5, .42, 1]); S2.out('x')
        if z < 38: rope((1.5, .7, z), (1.5, .7, z + 4), .22, .025, 4)
part('pier', pier)
def hut():   # 7 x 6 m, floor at .5, door on +z
    S = Soup(); st = Soup()
    for a in ((-3.3, -2.8), (3.3, -2.8), (-3.3, 2.8), (3.3, 2.8), (0, -2.8), (0, 2.8)): beam(S, (a[0], -1.5, a[1]), (a[0], 3.3, a[1]), .22, .22, [.5, .42, .36, 1], up=(0, 0, 1)) if a != (0, 2.8) else None
    for i in range(23): S.box(T((-3.3 + i * .3, .46, .5)), .285, .08, 6.8)
    def wall(p, q, holes=()):
        p, q = Vector(p), Vector(q); n = int((q - p).length / .26)
        for i in range(n):
            u = (i + .5) / n; m = p.lerp(q, u); sp = [(.5, 3.2)]
            for a, b, y0, y1 in holes:
                if a < u < b: sp = [x for x in ((.5, y0), (y1, 3.2)) if x[1] - x[0] > .05]
            for a, b in sp: beam(S, m + Vector((0, a, 0)), m + Vector((0, b + R.uniform(-.03, .03), 0)), .25, .06, [k * .95 for k in shade(.6, 1.05)[:3]] + [1], up=(q - p).cross(Vector((0, 1, 0))).normalized())
    wall((-3.3, 0, 2.8), (3.3, 0, 2.8), [(.40, .60, .5, 2.6), (.10, .28, 1.4, 2.4), (.72, .90, 1.4, 2.4)]); wall((-3.3, 0, -2.8), (3.3, 0, -2.8), [(.38, .62, 1.4, 2.4)]); wall((-3.3, 0, -2.8), (-3.3, 0, 2.8), [(.38, .6, 1.4, 2.4)]); wall((3.3, 0, -2.8), (3.3, 0, 2.8))
    for s in (-1, 1):
        for i in range(24):
            for k in range(5): y0, x0 = 4.95 - k * .42, k * .78; a = (-3.75 + i * .325 + R.uniform(-.02, .02)); beam(S, (a, y0, s * x0), (a, y0 - .50 + R.uniform(-.03, .03), s * (x0 + .93)), .315, .035, [q * R.uniform(.5, .85) for q in (1, .95, .86)] + [1], up=(0, 1, s * .5))
    for s in (-3.35, 3.35):
        for i in range(20):
            z = -2.7 + i * .285; h = 3.2 + (1 - abs(z) / 3.0) * 1.55
            if h > 3.3: beam(S, (s, 3.15, z), (s, h, z), .27, .05, up=(1, 0, 0))
    beam(S, (-3.9, 4.95, 0), (3.9, 4.95, 0), .2, .2, [.5, .45, .4, 1]); 
    for i in range(3): S.box(T((0, .34 - i * .2, 4.05 + i * .3)) @ Y(math.pi / 2), .34, .07, 1.7)
    S.out('h'); lathe('ch', [(0, .5), (.9, .42), (3.4, .36), (6.3, .33), (6.3, .2)], 'stone', T((2.4, -1, -3.2)) @ X(-math.pi / 2), 9, (.9, .9, .9, 1))
part('hut', hut)
def stall():
    S = Soup()
    for a in ((-1.6, -.9), (1.6, -.9), (-1.6, .9), (1.6, .9)): beam(S, (a[0], -.6, a[1]), (a[0], 2.5 - .3 * (a[1] > 0), a[1]), .11, .11, up=(0, 0, 1))
    for i in range(6): S.box(T((0, .98, .15 + i * .15)) @ Y(math.pi / 2), .145, .05, 3.3)
    for i in range(12): beam(S, (-1.5 + i * .27, -.1, .95), (-1.5 + i * .27, .95, .95), .26, .04, up=(0, 0, 1))
    S.out('s'); V, F, U, C = [], [], [], []
    for j in range(7):
        for i in range(13): u, v = i / 12, j / 6; V.append((-1.9 + 3.8 * u, 2.62 - .5 * v - .12 * math.sin(math.pi * u) - .1 * math.sin(math.pi * v), -1.15 + 2.5 * v)); C.append([1, 1, 1, 1])
    for j in range(6):
        for i in range(12): q = [j * 13 + i, j * 13 + i + 1, (j + 1) * 13 + i + 1, (j + 1) * 13 + i]; F.append(q); U += [(k % 13 / 4, k // 13 / 12) for k in q]
    sl.parts.append(bl.mesh('aw', V, F, 'awning', U, C))
part('stall', stall)
def bell():
    S = Soup()
    for s in (-1, 1): beam(S, (s * .8, -.5, 0), (s * .62, 2.5, 0), .16, .16, up=(0, 0, 1)); beam(S, (s * .75, .1, -.7), (s * .7, 1.2, 0), .1, .1); beam(S, (s * .75, .1, .7), (s * .7, 1.2, 0), .1, .1)
    beam(S, (-1, 2.5, 0), (1, 2.5, 0), .18, .2); beam(S, (-.35, 2.72, 0), (.35, 2.72, 0), 1.2, .05); S.out('b')
    lathe('bell', [(0, .0), (.0, .09), (.06, .15), (.2, .19), (.45, .23), (.62, .33), (.66, .36), (.66, .32), (.4, .2)], 'gold', T((0, 2.36, 0)) @ X(math.pi / 2), 18); tube('cl', [(0, 2.3, 0), (0, 1.62, 0)], [.02, .05], 'iron', 6); rope((0, 1.62, 0), (.06, .95, .04), .0, .018, 3)
part('bell', bell)
def blocks(S, x0, x1, y0, y1, z, th, hole=None, j=.03, bh=.55):
    y = y0; r = 0
    while y < y1 - .05:
        x = x0 - (r % 2) * .4; hh = min(bh, y1 - y)
        while x < x1 - .02:
            w = R.uniform(.7, 1.25); a, b = max(x, x0), min(x + w, x1); x += w
            if b - a < .12 or (hole and hole((a + b) / 2, y + hh / 2)): continue
            S.box(T(((a + b) / 2, y + hh / 2, z + R.uniform(-j, j))) @ Y(math.pi / 2), th * R.uniform(.94, 1.04), hh - .025, b - a - .025, [1, 1, 1, 1])
        y += hh; r += 1
def fortwall():   # 12 m, walk on top at 5 m, crenels on +z
    S = Soup(); blocks(S, -6, 6, -4, 5, 0, 1.9); blocks(S, -6, 6, 5, 6.5, .72, .42, lambda x, y: y > 5.6 and (x + 60) % 2.4 < .9); S.out('w', 'stone')
part('fortwall', fortwall)
def fortgate(): S = Soup(); blocks(S, -4, 4, -4, 6.2, 0, 2.0, lambda x, y: abs(x) < 1.7 - max(0, y - 2.8) * .9 and -.1 < y < 4.4); S.out('w', 'stone'); S = Soup(); [beam(S, (-1.6 + i * .4, 2.7, .3), (-1.6 + i * .4, 4.4, .3), .07, .07, up=(0, 0, 1)) for i in range(9)]; S.out('g', 'iron')
part('fortgate', fortgate)
def ruin():
    S = Soup(); blocks(S, -4.2, 4.2, -2, 5.2, 0, 1.1, lambda x, y: (abs(x) < 1.15 and y < 2.9 - abs(x) * .6) or y > 4.4 + .9 * math.sin(x * 1.7) or (x > 3 and y > 2)); S.out('r', 'stone')
    for x, h in ((-6.3, 4.2), (6.5, 2.1)): lathe('col', [(0, .62), (.25, .62), (.3, .48), (h - .2, .42), (h, .5), (h, 0)], 'stone', T((x, -.6, .4)) @ X(-math.pi / 2), 12)
    S = Soup(); [S.box(T((R.uniform(-6, 6), R.uniform(-.05, .15), R.uniform(1, 4))) @ Y(R.uniform(0, 3)) @ X(R.uniform(-.3, .3)), R.uniform(.4, .8), .45, R.uniform(.5, 1.2), [1, 1, 1, 1]) for _ in range(9)]; S.out('d', 'stone')
part('ruin', ruin)
def sign(): S = Soup(); beam(S, (0, -.6, 0), (0, 2.3, 0), .14, .14, up=(0, 0, 1)); beam(S, (-.1, 1.95, .1), (1.15, 2.02, .1), .3, .05); beam(S, (.1, 1.55, .1), (-1.0, 1.5, .1), .28, .05); S.out('s')
part('sign', sign)
def xmark(): S = Soup(); [S.box(T((0, .05, 0)) @ Y(a) @ X(.02 * a), .20, .09, 1.7, [1.1, .22, .12, 1]) for a in (.785, -.785)]; S.out('x')
part('xmark', xmark)
def shovelpile(): lathe('mound', [(0, 1.1), (.12, .85), (.25, .4), (.3, 0)], 'stone', X(-math.pi / 2), 9)
part('mound', shovelpile)
def ball(): lathe('ball', [(-.085, 0), (-.075, .04), (-.045, .073), (0, .085), (.045, .073), (.075, .04), (.085, 0)], 'iron', n=10)
part('ball', ball)
bl.save(f'{BL}/isle.blend'); print({o.name: len(o.data.polygons) for o in bpy.data.objects})
