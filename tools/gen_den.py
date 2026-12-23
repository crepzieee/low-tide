"""A hill with a cave in it: mouth, a bend, a guard room and a throne room. Torchlight is worked out here and kept in the vertex colours.
Mouth faces +z, floor is y 0. usage: gen_den.py <noise dir> <blend dir>   then  web_pack.py den.json den.blend"""
import sys, os, math, re
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_rocks.py')).read(); exec(src[:src.index('bl.reset()')])
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUTD = BL if len(sys.argv) > 2 else O
bl.reset(); W = lambda p, s, w=A, off=0: N(p, s, w, off)
# ---- the shape. These numbers are repeated in web/js/den.js, which has to know where the walls are ----
PATH = [(0, 34, 2.3), (0, 21, 2.2), (4.5, 15, 2.3), (6, 8, 6.3), (3, .5, 2.4), (-1, -12, 13)]   # x, z, radius
PIL = [(-8.0, -7.5, 1.05), (5.4, -6.4, 1.1), (6.8, -17.0, 1.15), (-8.6, -17.6, 1.1)]
SCONCE = [(-1.95, 2.3, 24, 1, 0), (6.4, 2.4, 15.6, -.8, -.4), (.35, 2.5, 9.5, 1, 0), (11.6, 2.5, 6.4, -1, 0), (5.1, 2.4, .2, -1, 0), (-8.0, 2.7, -6.2, 0, 1), (5.4, 2.7, -5.1, 0, 1), (-13.2, 2.8, -12.5, 1, 0), (11.3, 2.8, -12, -1, 0), (6.8, 2.7, -15.6, 0, 1), (-8.6, 2.7, -16.2, 0, 1), (-1, 3.1, -24.0, 0, 1)]   # x, y, z, way it faces
def cap(p, a, b, h0, h1):   # a passage: round roof, flat enough floor
    x, y, z = p; ax, az, ar = a; bx, bz, br = b; dx, dz = bx - ax, bz - az; t = np.clip(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1); r = ar + (br - ar) * t; h = h0 + (h1 - h0) * t; q = np.hypot(x - ax - dx * t, z - az - dz * t); return (np.sqrt((q / r) ** 2 + (np.maximum(y - .6, 0) / (h - .6)) ** 2) - 1) * np.minimum(r, h)
def room(p, c, r, h): x, y, z = p; q = np.hypot(x - c[0], z - c[1]); return (np.sqrt((q / r) ** 4 + (np.maximum(y - 1.5, 0) / (h - 1.5)) ** 2.6) ** .8 - 1) * min(r, h) * .8
def inner(p):
    x, y, z = p; d = cap(p, (0, 36, 2.3), (0, 21, 2.2), 4.2, 3.7); d = smin(d, cap(p, (0, 21, 2.2), (4.5, 15, 2.3), 3.7, 3.7), .8); d = smin(d, cap(p, (4.5, 15, 2.3), (6, 8, 3), 3.7, 4.2), .8); d = smin(d, room(p, (6, 8), 6.4, 5.4), 1.); d = smin(d, cap(p, (6, 8, 3), (3, .5, 2.4), 4.2, 3.8), .8); d = smin(d, cap(p, (3, .5, 2.4), (1, -5, 2.6), 3.8, 4.4), .8); d = smin(d, room(p, (-1, -12), 13.2, 10.5), 1.4)
    for a, b, r in PIL: d = np.maximum(d, -(np.hypot(x - a, z - b) - r * (1 + .55 * np.clip(np.abs(y - 4.2) / 4.2, 0, 1) ** 2.2) - .16 * W(p, 5, B, 3)))
    return d
def outer(p):
    x, y, z = p; ty = terrace(y + .9 * W(p, 40, B, 4), 3.0, 2.2); k = np.clip(ty / 17.5, 0, 1.2); r = 1 - .34 * k - .30 * k ** 4; q = np.hypot((x - .5) / 21.5, (z + 2.5) / 28.5); d = (q - r) * 21; d = np.maximum(d, y - 16.8 - 1.5 * W(p, 22, A, 9)); d += 2.1 * W((x, y * .45, z), 27, A, 2) + .5 * W((x, ty * 2, z), 11, B, 6)
    m = np.maximum(np.maximum(np.abs(x) - 6.2 + .14 * y, y - 7.6 + .10 * x * x * .4), np.maximum(z - 27.5, 18 - z)) + .9 * W(p, 13, B, 8); return smin(d, m, 2.2)
lo, hi, vx = (-27, -2.5, -34), (27, 24, 32), .42; p = axes(lo, hi, vx); inn = inner(p) + .34 * W(p, 9, A, 5) * np.clip(p[1] + .2, 0, 1) + .13 * W(p, 3.2, B, 2)
for i, (a, b, l) in enumerate([(-3, -6, 2.6), (2.5, -10, 1.8), (-5.5, -12, 3.0), (3.5, -16, 2.4), (-2, -19, 2.2), (-9.5, -12.5, 2.0), (8, 9.6, 1.3), (4, 6, 1.0), (0, -14.5, 1.5)]):   # teeth hanging from the roof
    q = np.hypot(p[0] - a, p[2] - b); top = 10.6 if b < 0 else 5.6; inn = np.maximum(inn, -(q - .95 * np.clip((p[1] - (top - l - 1.2)) / (l + 1.2), 0, 1.3) ** 1.3))
inn = np.maximum(inn, -1.4 - p[1]); out = outer(p); inn = np.maximum(inn, np.where(np.broadcast_to(p[2], inn.shape) < 20, out + 1.5, inn)); d = np.maximum(out, -inn); d = np.maximum(d, -2.2 - p[1])
lab, k = label(d < 0); keep = np.argmax(np.bincount(lab.ravel())[1:]) + 1; d = np.where((lab != keep) & (d < 0), .05, d)
v, f, _, _ = marching_cubes(d, 0, spacing=(vx,) * 3, gradient_direction='descent'); v += np.array(lo)
def pt(v): return [v[:, i] for i in range(3)]
c = v[f].mean(1); near = tuple(np.clip(((c - np.array(lo)) / vx).round().astype(int), 0, np.array(d.shape) - 1).T); isin = (np.abs(np.broadcast_to(inn, d.shape)[near]) < np.abs(np.broadcast_to(out, d.shape)[near])) & (c[:, 1] > -1.6)
# behind the mouth the two skins never touch, so whatever hangs together with the throne room wall is inside
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
m = c[:, 2] < 22; e = f[m]; _, cc = connected_components(coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 2]])), shape=(len(v),) * 2), directed=False)
room_ = cc[f[np.argmin(np.abs(inner(pt(c))) + 9 * (np.hypot(c[:, 0] + 1, c[:, 2] + 12) > 14) + 9 * (np.abs(c[:, 1] - 4) > 1)), 0]]; isin[m] = cc[f[m, 0]] == room_
bot = c[:, 1] < -1.9
def piece(name, mask, mat, dec):
    F = f[mask]; u, i = np.unique(F, return_inverse=True); o = bl.mesh(name, v[u], i.reshape(-1, 3), mat); bl.modifier(o, 'DECIMATE', ratio=dec); return o
oi, oo = piece('den_in', isin & ~bot, 'cavewall', .13), piece('den_out', ~isin & ~bot, 'rock', .10); of = piece('den_far', ~isin & ~bot, 'rock', .025)
# floor: beaten earth and drip stone, a hand above the ground under it
s = .8; gx, gz = np.arange(-15.2, 14, s), np.arange(-26.4, 29, s); X, Z = np.meshgrid(gx, gz, indexing='ij'); ins = inner([X.ravel(), np.full(X.size, .7), Z.ravel()]).reshape(X.shape) < 1.3; H = .10 + .025 * W([X.ravel(), np.zeros(X.size), Z.ravel()], 6, A, 1).reshape(X.shape); id_ = np.arange(X.size).reshape(X.shape); q = ins[:-1, :-1] | ins[1:, :-1] | ins[:-1, 1:] | ins[1:, 1:]; a = np.argwhere(q); F = np.array([[id_[i, j], id_[i, j + 1], id_[i + 1, j + 1], id_[i + 1, j]] for i, j in a]); u, i = np.unique(F, return_inverse=True); V = np.stack([X.ravel(), H.ravel(), Z.ravel()], 1)[u]; ofl = bl.mesh('den_floor', V, i.reshape(-1, 4), 'cavefloor')
# the seat: hewn blocks, set where he sits
V, F = [], []
def bar(x0, y0, z0, x1, y1, z1, top=1.):
    n = len(V); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; V.extend([(cx + (x - cx) * (top if y == y1 else 1), y, cz + (z - cz) * (top if y == y1 else 1)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]); F.extend([[n + i for i in q] for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))])
TX, TZ = -1, -21.6
for b_ in [(-2.0, -.2, -1.5, 2.0, .22, 1.7, .96), (-1.55, .2, -1.4, 1.55, .44, 1.1, .96), (-1.0, .42, -1.0, 1.0, 1.08, .35, .97), (-1.05, .42, -1.35, 1.05, 3.1, -.85, .80), (-.62, 3.05, -1.3, .62, 3.75, -.9, .55), (-1.38, .42, -1.2, -.95, 1.72, .45, .85), (.95, .42, -1.2, 1.38, 1.72, .45, .85)]: bar(b_[0] + TX, b_[1], b_[2] + TZ, b_[3] + TX, b_[4], b_[5] + TZ, b_[6])
othr = bl.mesh('throne', V, F, 'cavewall', smooth=False); bl.modifier(othr, 'BEVEL', width=.05, segments=1); bl.modifier(othr, 'SUBSURF', levels=1, subdivision_type='SIMPLE')
# ---- light ----
def geo(o): me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); nr = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', nr); return co, t.reshape(-1, 3), nr.reshape(-1, 3)
co, t, _ = geo(oi); c2, t2, _ = geo(oo); tree = BVHTree.FromPolygons([Vector(q) for q in np.r_[co, c2]], np.r_[t, t2 + len(co)].tolist()); B_ = lambda x, y, z: Vector((x, -z, y)); L = [(B_(x + a * .45, y + .55, z + b * .45), 1.0) for x, y, z, a, b in SCONCE] + [(B_(-1, 1.2, -21.6), .8)]; gate = B_(0, 2.2, 27)
g_ = np.random.default_rng(5); HS = [Vector(q / np.linalg.norm(q)) for q in g_.normal(size=(18, 3))]
for o in (oi, ofl, othr):
    co, _, nr = geo(o); col = []
    for q, n in zip(co, nr):
        q, n = Vector(q), Vector(n); 
        if o is ofl: n = Vector((0, 0, 1))
        P = q + n * .22; e = 0.
        for l, k in L:
            r = l - P; D = r.length; r /= max(D, 1e-3)
            if D < 19 and tree.ray_cast(P, r, max(D - .35, .01))[0] is None: e += k * (max(r.dot(n), 0) * .82 + .18) / (.55 + D * D * .085)
        op = sum(min(1, (tree.ray_cast(P, h if h.dot(n) > 0 else -h, 5.)[3] or 5.) / 5.) for h in HS) / len(HS); r = gate - P; D = r.length; day = (max(r.normalized().dot(n), 0) * .8 + .2) * math.exp(-max(D - 3, 0) * .16) if tree.ray_cast(P, r.normalized(), D)[0] is None else .06 * math.exp(-max(D - 6, 0) * .16)
        z = -q.y; day = max(day, min(1, max(0, (z - 25.5) / 3))); b = 1 - math.exp(-(e * .85 + .035) * (.45 + .55 * op)); col.append((b, b * .60 + .16 * b * b, b * .27 + .17 * b ** 3, min(1, day * (.4 + .6 * op))))
    o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.asarray(col, np.float32).ravel())
# the gate to the king's hall: bars, two bands and a lock plate
V, F = [], []
def bar(x0, y0, z0, x1, y1, z1):
    n = len(V); V.extend([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]); F.extend([[n + i for i in q] for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))])
for i in range(11): x = -2.5 + i * .5; bar(x - .045, -.3, -.045, x + .045, 4.4, .045)
for y in (.5, 1.75, 3.2): bar(-2.7, y, -.07, 2.7, y + .14, .07)
bar(-.32, 1.35, -.10, .32, 2.05, .10); bl.mesh('den_gate', V, F, 'iron', smooth=False)
bl.save(os.path.join(OUTD, 'den.blend')); print({o.name: len(o.data.polygons) for o in bpy.context.scene.objects})
