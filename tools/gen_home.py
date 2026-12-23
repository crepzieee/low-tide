"""Things a pirate can build: log cabin pieces on a 3 m grid, camp furniture, and three boats (raft, lapstrake rowboat, small sailing cutter).
usage: gen_home.py <folder for home.blend>   then  web_pack.py home.json home.blend ao:..."""
import sys, math, numpy as np, bl, shiplib as sl, bpy
from mathutils import Matrix, Vector
from shiplib import Soup, beam, tube, rope, line, lathe, shade, take
BL = sys.argv[1]; bl.reset(); sl.seed(71); T = Matrix.Translation; X = lambda a: Matrix.Rotation(a, 4, 'X'); Y = lambda a: Matrix.Rotation(a, 4, 'Y'); Z = lambda a: Matrix.Rotation(a, 4, 'Z'); pi = math.pi; U = lambda a, b: float(sl.R.uniform(a, b))
def part(name, build): build(); g = take(); o = bl.join(name, list(g.values())) if len(g) > 1 else list(g.values())[0]; o.name = name; o.data.name = name
def log(p, q, r, n=8, col=None, cap=True):
    """A peeled log: a little crooked, a little tapered, with pale sawn ends."""
    p, q = Vector(p), Vector(q); g = U(.52, .82); c = col or [g, g * .90, g * .76, 1]; L = (q - p).length; up = Vector((0, 1, 0)) if abs((q - p).normalized().y) < .9 else Vector((1, 0, 0)); s = (q - p).cross(up).normalized(); t = s.cross(q - p).normalized(); k = max(2, int(L / 1.2)); P = [p.lerp(q, i / k) + (s * U(-.012, .012) + t * U(-.012, .012)) * (0 < i < k) for i in range(k + 1)]
    tube('log', P, [r * U(.93, 1.05) for _ in P], 'spar', n, .9, tuple(c))
    if cap:
        for e, d in ((p, -1), (q, 1)):
            V = [e + (s * math.cos(a) + t * math.sin(a)) * r * .97 + (q - p).normalized() * d * .012 for a in [i * 2 * pi / n for i in range(n)]]; F = list(range(n)) if d > 0 else list(range(n))[::-1]
            sl.parts.append(bl.mesh('end', V, [F], 'dry', [[.1 + .09 * math.cos(i * 2 * pi / n), .1 + .09 * math.sin(i * 2 * pi / n)] for i in F], [[1.15, 1.0, .74, 1]] * n, smooth=False))
def lash(p, r, ax='x'):
    p = Vector(p); f = {'x': lambda a: (0, math.cos(a), math.sin(a)), 'y': lambda a: (math.cos(a), 0, math.sin(a)), 'z': lambda a: (math.cos(a), math.sin(a), 0)}[ax]; o = Vector({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[ax])
    for k in range(3): tube('rope', [p + Vector(f(i * pi / 3)) * r + o * (k - 1) * .045 for i in range(7)], .022, 'rope', 4, .4)
N = 10; D = .26   # ten courses make 2.6 m
def wall(gap=None):
    for i in range(N):
        y = .13 + i * D; e = 1.62 if i % 2 else 1.5
        if gap and gap[2] < y < gap[3]: log((-e, y, 0), (gap[0], y, 0), .134); log((gap[1], y, 0), (e, y, 0), .134)
        else: log((-e, y, 0), (e, y, 0), .134)
def frame_(x0, x1, y0, y1, S):
    c = [.5, .44, .36, 1]
    for x in (x0, x1): beam(S, (x, y0, 0), (x, y1, 0), .10, .34, c, up=(0, 0, 1))
    beam(S, (x0 - .05, y1, 0), (x1 + .05, y1, 0), .34, .10, c)
part('h_wall', wall)
def door(): wall((-.55, .55, 0, 2.15)); S = Soup(); frame_(-.53, .53, 0, 2.14, S); S.out('f')
part('h_door', door)
def leaf():   # hangs on its left edge at the origin
    S = Soup()
    for i in range(5): beam(S, (.10 + i * .196, .04, 0), (.10 + i * .196, 2.06 + U(-.02, .02), 0), .19, .05, shade(.62, .95), up=(0, 0, 1))
    for y in (.35, 1.75): beam(S, (.03, y, .04), (.96, y, .04), .04, .13, [.55, .48, .40, 1])
    beam(S, (.08, .42, .04), (.90, 1.68, .04), .04, .11, [.55, .48, .40, 1]); S.out('l')
    for y in (.35, 1.75): S = Soup(); beam(S, (-.02, y, .068), (.42, y, .068), .012, .06, [1, 1, 1, 1]); S.out('i', 'iron')
    lathe('ring', [(-.02, .05), (0, .065), (.02, .05), (0, .036), (-.02, .05)], 'iron', T((.84, 1.05, .06)), 10)
part('h_leaf', leaf)
def window():
    wall((-.48, .48, 1.0, 1.85)); S = Soup(); frame_(-.47, .47, 1.03, 1.84, S); beam(S, (-.6, 1.03, .06), (.6, 1.03, .06), .42, .07, [.55, .5, .42, 1]); beam(S, (0, 1.05, 0), (0, 1.82, 0), .05, .05, up=(0, 0, 1)); beam(S, (-.46, 1.45, 0), (.46, 1.45, 0), .05, .05)
    for s in (-1, 1):
        for i in range(3): beam(S, (s * (.60 + i * .15), 1.0, .17), (s * (.60 + i * .15), 1.86, .17), .145, .035, [k * .9 for k in shade(.55, .85)[:3]] + [1], up=(0, 0, 1))
        beam(S, (s * .54, 1.2, .195), (s * .97, 1.2, .195), .03, .08); beam(S, (s * .54, 1.68, .195), (s * .97, 1.68, .195), .03, .08)
    S.out('w')
part('h_window', window)
def floor():
    S = Soup()
    for i in range(10): S.box(T((U(-.015, .015), -.035 + U(-.005, .005), -1.35 + i * .3)) @ Y(pi / 2), .288, .07, 3.0, shade(.60, .92))
    S.out('p')
    for x in (-1.2, 0, 1.2): log((x, -.20, -1.5), (x, -.20, 1.5), .12, 7)
    for x in (-1.3, 1.3):
        for z in (-1.3, 1.3): log((x, -3.2, z), (x, -.10, z), .15, 7, cap=False)
part('h_floor', floor)
def thatch(y0, z0, y1, z1, x0, x1, rows, S):
    """Palm thatch: overlapping rows of split leaves, ragged at the hem."""
    d = Vector((0, y1 - y0, z1 - z0)); L = d.length; d.normalize(); n = Vector((1, 0, 0)).cross(d); n = n if n.y > 0 else -n
    for r in range(rows):
        t = r / rows; m = int((x1 - x0) / .115)
        for i in range(m):
            x = x0 + (i + .5) / m * (x1 - x0) + U(-.03, .03); w = U(.10, .16); a = Vector((x, y0, z0)) + d * (L * t + U(-.10, .03) - .10) + n * (.055 + U(0, .03)); b = Vector((x + U(-.05, .05), y0, z0)) + d * min(L * (t + 1.9 / rows), L + .06) + n * (.10 + U(0, .03)); g = U(.62, 1.15); c = [g * 1.30, g * 1.12, g * .78, 1]; e = [g * .72, g * .60, g * .40, 1]; k = len(S.v)
            S.v += [list(a + Vector((-w * .2, 0, 0))), list(a + Vector((w * .2, 0, 0))), list(b + Vector((w * .55, 0, 0))), list(b + Vector((-w * .55, 0, 0)))]; S.f.append([k, k + 1, k + 2, k + 3]); S.u += [[0, 0], [.1, 0], [.1, 1], [0, 1]]; S.c += [e, e, c, c]
RISE = 1.75
def roof():   # one cell; low edge at z -1.5 with an overhang, ridge at z +1.5
    k = RISE / 3; S = Soup(); y = lambda z: 2.68 + (z + 1.5) * k
    S.box(T((0, (y(-1.95) + y(1.5)) / 2 + .03, -.225)) @ X(-math.atan(k)), 3.36, .05, math.hypot(3.45, 3.45 * k), [.55, .47, .33, 1]); S.out('b', 'rope')
    for x in (-1.42, 0, 1.42): log((x, y(-1.98) - .08, -1.98), (x, y(1.52) - .08, 1.52), .075, 6)
    S = Soup(); thatch(y(-1.95) + .06, -1.95, y(1.5) + .06, 1.52, -1.72, 1.72, 9, S); S.out('t', 'rope'); log((-1.7, y(1.5) + .02, 1.5), (1.7, y(1.5) + .02, 1.5), .085, 7)
    S = Soup()   # planked ends under the slope
    for s in (-1, 1):
        for i in range(11): z = -1.36 + i * .272; beam(S, (s * 1.46, 2.58, z), (s * 1.46, max(y(z) - .06, 2.62), z), .26, .04, [q * .85 for q in shade(.55, .85)[:3]] + [1], up=(1, 0, 0))
    S.out('g')
part('h_roof', roof)
def deck():   # an upper floor: the same planks on joists that rest on the walls
    S = Soup()
    for i in range(10): S.box(T((U(-.015, .015), -.035 + U(-.005, .005), -1.35 + i * .3)) @ Y(pi / 2), .288, .07, 3.0, shade(.60, .92))
    S.out('p')
    for x in (-1.3, -.45, .45, 1.3): log((x, -.13, -1.5), (x, -.13, 1.5), .062, 6)
part('h_deck', deck)
def steps():   # one storey, 2.68 m, climbs from z +1.4 to z -1.4
    S = Soup()
    for i in range(10): S.box(T((U(-.02, .02), .235 + i * .268, 1.22 - i * .285)) @ Y(pi / 2), .30, .06, 1.15, shade(.6, .92))
    S.out('s')
    for s in (-1, 1): log((s * .54, -.02, 1.52), (s * .54, 2.60, -1.32), .085, 7)
    for s in (-1, 1): log((s * .56, 0, .10), (s * .56, 1.2, .10), .06, 6)
part('h_steps', steps)
def stones(n, r, s0, s1, y=.02):
    for i in range(n):
        a = i / n * 2 * pi + U(-.06, .06); s = U(s0, s1); V, F = [], []; g = U(.7, 1.1); m, k = 5, 8
        for j in range(m + 1):
            for q in range(k): t = j / m * pi; e = q / k * 2 * pi; w = s * U(.86, 1.12); V.append((math.cos(a) * r + math.sin(t) * math.cos(e) * w * 1.15, y + s * .55 + math.cos(t) * w * .8, math.sin(a) * r + math.sin(t) * math.sin(e) * w))
        for j in range(m):
            for q in range(k): F.append([j * k + q, j * k + (q + 1) % k, (j + 1) * k + (q + 1) % k, (j + 1) * k + q])
        sl.parts.append(bl.mesh('st', V, F, 'hearth', [[0, 0]] * (4 * len(F)), [[g, g * .97, g * .92, 1]] * len(V)))
def fire():
    stones(10, .60, .15, .21)
    for i in range(6): a = i * pi / 3 + .3; log((math.cos(a) * .42, .07, math.sin(a) * .42), (-math.cos(a) * .05, .42, -math.sin(a) * .05), .05, 6, [.26, .21, .18, 1])
    for a in (.4, 2.0): log((math.cos(a) * .4, .08, math.sin(a) * .4), (-math.cos(a) * .4, .08, -math.sin(a) * .4), .06, 6, [.2, .17, .15, 1])
part('h_fire', fire)
def flame():
    for i in range(6): a = i * 1.05; h = U(.35, .75); r = 0 if i == 0 else .13; lathe('flame', [(0, .12), (.07, .2), (.085, .3), (.05, .2 + h * .6), (0, .2 + h)][0:0] or [(.12, 0), (.2, .07), (.3, .085), (.2 + h * .6, .05), (.2 + h, 0)], 'flame', T((math.cos(a) * r, 0, math.sin(a) * r)) @ X(-pi / 2), 8)
part('h_flame', flame)
part('h_tflame', lambda: lathe('flame', [(1.72, 0), (1.80, .07), (1.90, .08), (2.06, .045), (2.22, 0)], 'flame', X(-pi / 2), 8))
def stump(): log((0, -.6, 0), (0, .38, 0), .30, 10, [.42, .36, .30, 1])
part('h_stump', stump)
def stairs():   # floor edge at z 0, runs out along +z
    S = Soup()
    for i in range(6): S.box(T((U(-.02, .02), -.20 - i * .20, .16 + i * .29)) @ Y(pi / 2), .30, .07, 1.5, shade(.6, .92))
    S.out('s')
    for s in (-1, 1): log((s * .66, -.22, -.04), (s * .66, -1.62, 1.99), .10, 7); log((s * .66, -2.4, 1.6), (s * .66, -1.2, 1.6), .08, 6, cap=False)
part('h_stairs', stairs)
def fence():
    for i in range(11):
        x = -1.38 + i * .276; h = 2.25 + U(-.14, .16); g = U(.5, .78); c = [g, g * .9, g * .76, 1]; z = U(-.03, .03); log((x, -1.4, z), (x + U(-.02, .02), h, z), .125, 7, c, False); tube('tip', [(x, h - .01, z), (x, h + .34, z)], [.122, .006], 'dry', 7, 1., (1.12, .98, .74, 1))
    for y in (.55, 1.65): log((-1.5, y, -.17), (1.5, y, -.17), .07, 6)
    for i in (0, 5, 10):
        for y in (.55, 1.65): lash((-1.38 + i * .276, y, -.09), .19, 'y')
part('h_fence', fence)
def torch(): log((0, -.6, 0), (0, 1.55, 0), .045, 6, [.55, .46, .36, 1], False); lathe('wrap', [(1.42, .05), (1.48, .085), (1.70, .095), (1.78, .06), (1.79, 0)], 'rope', X(-pi / 2), 8, (.45, .36, .28, 1)); lathe('band', [(1.44, .09), (1.47, .10), (1.50, .09)], 'iron', X(-pi / 2), 8)
part('h_torch', torch)
def bed():
    for s in (-1, 1): log((s * .52, .30, -1.05), (s * .52, .30, 1.05), .075, 7); [log((s * .52, 0, z), (s * .52, .62 if z < 0 else .46, z), .07, 7) for z in (-1.0, 1.0)]
    log((-.55, .55, -1.0), (.55, .55, -1.0), .06, 6); log((-.55, .32, 1.0), (.55, .32, 1.0), .06, 6); S = Soup()
    for i in range(7): S.box(T((0, .33, -.9 + i * .3)) @ Y(pi / 2), .24, .035, 1.05)
    S.out('s')
    def pad(name, x0, x1, z0, z1, y, h, mat, col, n=9, m=11, sag=.02, wr=.012):
        V, F, C = [], [], []; UV = []
        for j in range(m + 1):
            for i in range(n + 1): u, v = i / n * 2 - 1, j / m * 2 - 1; e = (1 - abs(u) ** 6) * (1 - abs(v) ** 8); V.append((x0 + (x1 - x0) * i / n, y + h * e ** .5 + U(-wr, wr) * e - sag * (1 - u * u), z0 + (z1 - z0) * j / m)); C.append([q * (.8 + .2 * e) for q in col] + [1])
        for j in range(m):
            for i in range(n): f = [j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1]; F.append(f); UV += [(V[k][0], V[k][2]) for k in f]
        sl.parts.append(bl.mesh(name, V, F, mat, UV, C))
    pad('mat', -.50, .50, -.98, .98, .33, .17, 'linen', (1, .95, .8)); pad('pil', -.36, .36, -.94, -.56, .46, .15, 'linen', (1.2, 1.18, 1.1), 7, 5); pad('blk', -.56, .56, -.42, 1.0, .40, .14, 'coat', (1.1, 1, 1), 11, 13, .02, .02)
part('h_bed', bed)
# ---- boats: bow at +z, waterline at y 0 ----
def raft():
    for i in range(9): x = -1.28 + i * .32; log((x, .02 + U(-.015, .015), -2.2 + U(-.12, .12)), (x, .02 + U(-.015, .015), 2.25 + U(-.18, .22)), .165, 9)
    for z in (-1.7, 0, 1.7):
        log((-1.5, .245, z), (1.5, .245, z), .075, 7)
        for i in range(0, 9, 2): lash((-1.28 + i * .32, .13, z), .20, 'z')
    S = Soup()
    for i in range(6): S.box(T((U(-.03, .03), .335, -1.25 + i * .27)) @ Y(pi / 2), .25, .04, 2.0, shade(.6, .95))
    S.out('d'); log((.0, .35, -1.85), (0, 1.0, -1.95), .05, 6); S = Soup(); beam(S, (0, .98, -1.5), (0, .55, -3.3), .05, .05, up=(1, 0, 0)); beam(S, (0, .56, -3.2), (0, .10, -3.95), .05, .26, up=(0, 1, 0)); S.out('oar'); log((0, .3, .7), (0, 3.6, .62), .065, 8); log((-1.15, 3.25, .72), (1.15, 3.25, .72), .04, 6)
    for s in (-1, 1): rope((0, 3.45, .62), (s * 1.35, .26, -.2), .03, .014, 4)
    rope((0, 3.45, .62), (0, .3, 2.1), .03, .014, 4)
part('b_raft', raft)
def hull(L, B, H, keel, strakes, nst=14, tr=.72, sheer=.30, col=(1, 1, 1), top=None):
    """Lapstrake hull. Each strake is its own row of planking that overlaps the one below."""
    def pt(u, v):   # u 0 stern .. 1 bow, v 0 keel .. 1 gunwale
        v = max(v, 0); w = B / 2 * min(1, (1 - max(0, (u - .45) / .55) ** 2.4)) * (tr + (1 - tr) * min(1, u / .42) ** .8); s = math.sin(v * pi / 2) ** (.62 + .5 * max(0, u - .55)); y = -keel + (H + keel) * (v ** 1.25) + sheer * ((u - .42) / .58) ** 2 * v + (.30 * keel + .25 * H) * max(0, (u - .8) / .2) ** 2 * (1 - v); return Vector((w * s, y, -L / 2 + L * u + (.10 * L * max(0, u - .7) / .3) * v * .7))
    for side in (-1, 1):
        for k in range(strakes):
            V, F, UV, C = [], [], [], []; g = U(.66, .98); c = [g * q for q in ((top if top and k >= strakes - 2 else col))] + [1]
            for i in range(nst + 1):
                u = i / nst; a, b = pt(u, k / strakes - .012), pt(u, (k + 1) / strakes + .010); n = Vector((1, -.25, 0)) * .016; 
                for p in (a + n, b, a + n - Vector((.03, 0, 0)), b - Vector((.03, 0, 0))): V.append((p.x * side, p.y, p.z)); C.append(c)
            for i in range(nst):
                q = i * 4; f = [[q, q + 4, q + 5, q + 1], [q + 2, q + 3, q + 7, q + 6], [q, q + 2, q + 6, q + 4]]
                for e in f: e = e if side < 0 else e[::-1]; F.append(e); UV += [((V[j][2] + k * 1.7) * .5, (V[j][1] + 3) * .5 + k * .37) for j in e]
            sl.parts.append(bl.mesh('st', V, F, 'hull', UV, C, smooth=True))
        P = [pt(i / nst, 1.02) for i in range(nst + 1)]; tube('gun', [(p.x * side, p.y + .01, p.z) for p in P], .038, 'spar', 6, .9, (.62, .50, .38, 1))
        for u in [.08 + .11 * i for i in range(8)]: tube('rib', [((pt(u, v).x - .045) * side, pt(u, v).y + .02, pt(u, v).z) for v in (.06, .25, .5, .75, 1)], .022, 'spar', 5, .9, (.6, .5, .4, 1))
    S = Soup(); m = 7   # transom
    for i in range(m): v0, v1 = i / m, (i + 1) / m; a, b = pt(0, v0), pt(0, v1); beam(S, (-(a.x + b.x) / 2, (a.y + b.y) / 2, a.z), ((a.x + b.x) / 2, (a.y + b.y) / 2, a.z), .05, (b.y - a.y) * 1.02, [.8, .7, .55, 1])
    st = [pt(1, v) for v in (0, .3, .6, 1.08)]; [beam(S, (0, st[i].y, st[i].z), (0, st[i + 1].y, st[i + 1].z), .07, .12, [.6, .5, .4, 1], up=(1, 0, 0)) for i in range(3)]; beam(S, (0, -keel - .03, -L / 2), (0, -keel - .03, L * .33), .07, .12, [.55, .47, .38, 1]); S.out('tr', 'hull'); return pt
def row():
    pt = hull(4.6, 1.62, .46, .24, 7, 14, top=(.36, .62, .66)); S = Soup()
    for z, y in ((-1.75, .20), (-.35, .22), (1.05, .26)): w = 0
    for u, y in ((.10, .24), (.42, .24), (.70, .28)): p = pt(u, .72); beam(S, (-p.x + .03, y, p.z), (p.x - .03, y, p.z), .26, .045, shade(.75, 1.0))
    for i in range(5): beam(S, (-.30 + i * .15, -.12, -1.9), (-.30 + i * .15, -.12, 1.25), .14, .03, shade(.6, .85))
    S.out('in')
part('b_row', row)
def lid(L, B, H, keel, tr, sheer, name, f=.90):
    def go():
        n = 14; V, F = [], []
        for i in range(n + 1): u = .02 + .955 * i / n; w = B / 2 * min(1, (1 - max(0, (u - .45) / .55) ** 2.4)) * (tr + (1 - tr) * min(1, u / .42) ** .8) * f; y = H * .80 + sheer * ((u - .42) / .58) ** 2 * .8; z = -L / 2 + L * u + .05 * L * max(0, u - .7) / .3; V += [(-w, y, z), (w, y, z)]
        for i in range(n): F.append([i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2])
        sl.parts.append(bl.mesh('lid', V, F, 'lid', [[0, 0]] * 4 * n, [[1, 1, 1, 1]] * len(V)))
    part(name, go)
lid(4.6, 1.62, .46, .24, .72, .30, 'b_row_lid'); lid(8.2, 2.7, .82, .55, .70, .42, 'b_cut_lid')
def oar(): S = Soup(); beam(S, (0, 0, 0), (0, 0, .001), .001, .001); S = Soup(); tube('o', [(-.75, 0, 0), (1.75, 0, 0)], [.028, .026], 'spar', 6, .9, (.95, .85, .65, 1)); beam(S, (1.7, 0, 0), (2.35, 0, 0), .15, .025, [1, .9, .7, 1]); S.out('bl', 'dry')
part('b_oar', oar)
def cut():
    pt = hull(8.2, 2.7, .82, .55, 9, 18, .70, .42, (.95, .90, .80), (.62, .13, .10)); S = Soup()
    for i in range(9):   # sole
        x = -.72 + i * .18; beam(S, (x, .02, -3.7), (x, .02, 1.5), .17, .035, shade(.6, .9))
    for i in range(16): u = .66 + i * .0205; p = pt(u, .93); beam(S, (-p.x + .08, p.y - .02, p.z), (p.x - .08, p.y - .02, p.z), .178, .04, shade(.66, .95))   # foredeck
    p = pt(.655, .93); beam(S, (-p.x, p.y - .22, p.z), (p.x, p.y - .22, p.z), .05, .40, [.6, .5, .4, 1])
    for s in (-1, 1): beam(S, (s * .98, .40, -3.4), (s * 1.10, .40, .9), .36, .045, shade(.7, .95))
    q = pt(.05, .7); beam(S, (-q.x + .03, .40, q.z), (q.x - .03, .40, q.z), .4, .045, shade(.7, .95)); beam(S, (0, .92, -4.05), (0, 1.0, -2.75), .05, .06, [.9, .75, .5, 1], up=(1, 0, 0)); beam(S, (0, .95, -4.16), (0, -.6, -4.22), .05, .30, [.6, .5, .4, 1], up=(0, 0, 1)); S.out('in', 'hull')
    log((0, -.3, .95), (0, 7.4, .72), .085, 9, [.95, .82, .62, 1]); log((0, 1.62, .80), (0, 1.75, -3.55), .055, 7, [.9, .78, .58, 1]); log((0, .98, 3.6), (0, 1.35, 5.6), .06, 7, [.9, .78, .58, 1])
    for s in (-1, 1): rope((0, 6.4, .75), (s * 1.24, .95, .35), .02, .016, 4)
    rope((0, 6.5, .75), (0, 1.33, 5.5), .02, .016, 4); rope((0, 7.2, .72), (0, 1.75, -3.5), .02, .012, 4); rope((0, 1.72, -2.8), (0, .5, -3.0), .02, .016, 3)
part('b_cut', cut)
def sail(name, A, B, C, belly, n, col):
    """Three-cornered sail with stitched panels, bellied to one side."""
    A, B, C = Vector(A), Vector(B), Vector(C); V, F, UV, K = [], [], [], []
    for j in range(n + 1):
        for i in range(n + 1): v = j / n; u = i / n; p = A.lerp(C, v).lerp(B.lerp(C, v), u); p.x += belly * math.sin(pi * u) * (1 - v) ** .6 * math.sin(pi * min(1, .15 + v * .9)); V.append(p[:]); g = .92 if (i * 4 // n) % 2 else 1.; K.append([g * q for q in col] + [1])
    for j in range(n):
        for i in range(n): f = [j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i]; F.append(f); UV += [(k % (n + 1) / n, k // (n + 1) / n) for k in f]
    sl.parts.append(bl.mesh(name, V, F, 'sail', UV, K))
part('b_main', lambda: sail('m', (0, 1.80, .70), (0, 1.88, -3.45), (0, 7.1, .66), .42, 10, (1.25, 1.18, 1.0)))
part('b_jib', lambda: sail('j', (0, 1.6, 5.3), (0, 1.55, 1.15), (0, 6.2, .95), .34, 8, (1.25, 1.18, 1.0)))
part('b_rsail', lambda: sail('r', (-1.1, 3.2, .75), (1.1, 3.2, .75), (0, .9, .55), 0, 6, (1.2, 1.1, .9)))
def swap_square():
    o = bpy.data.objects['b_rsail']; bpy.data.objects.remove(o); V, F, UV, K = [], [], [], []; n = 8
    for j in range(n + 1):
        for i in range(n + 1): u, v = i / n * 2 - 1, j / n; V.append((u * (1.08 - .06 * (1 - v)), 1.05 + 2.16 * v, .76 + .34 * (1 - u * u) * math.sin(pi * (.15 + .8 * (1 - v))))); K.append([1.2, 1.08, .86, 1])
    for j in range(n):
        for i in range(n): f = [j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i]; F.append(f); UV += [(k % (n + 1) / n, k // (n + 1) / n) for k in f]
    sl.parts.append(bl.mesh('b_rsail', V, F, 'sail', UV, K))
part('b_rsail', swap_square)
bl.save(f'{BL}/home.blend'); print({o.name: len(o.data.polygons) for o in bpy.data.objects})
