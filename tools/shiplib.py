"""Plank-by-plank building blocks shared by the sailing ship and the island buildings. Seed with shiplib.seed(n)."""
import math, numpy as np, bl
from mathutils import Matrix, Vector
R = np.random.default_rng(1); parts = []
def seed(n): global R; R = np.random.default_rng(n)
def shade(lo=.72, hi=1.08): g = R.uniform(lo, hi); w = R.uniform(-.04, .05); return [g + w, g, g - w, 1]
class Soup:
    def __init__(s): s.v, s.f, s.u, s.c = [], [], [], []
    def quad(s, p, uv, c): n = len(s.v); s.v += [list(q) for q in p]; s.f.append([n, n + 1, n + 2, n + 3]); s.u += [list(q) for q in uv]; s.c += [c] * 4
    def box(s, m, sx, sy, sz, c=None, ends=True):
        """m 4x4; long axis z. uv follows the grain."""
        c = c or shade(); ua = R.uniform(0, 1, 2); x, y, z = sx / 2, sy / 2, sz / 2; P = lambda a, b, d: (m @ Vector((a * x, b * y, d * z)))[:]
        for q, w in ((((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), sy), (((-1, -1, 1), (-1, 1, 1), (-1, 1, -1), (-1, -1, -1)), sy), (((-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1)), sx), (((-1, -1, 1), (-1, -1, -1), (1, -1, -1), (1, -1, 1)), sx)):
            s.quad([P(*a) for a in q], [(ua[0] + a[2] * sz / 4, ua[1] + (a[1] if w == sy else a[0]) * w / 4) for a in q], c)
        if ends:
            for d in (1, -1): s.quad([P(-1, -1, d), P(1, -1, d), P(1, 1, d), P(-1, 1, d)][::d], [(ua[0] + a * .1, ua[1] + b * .1) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))][::d], [q * .55 for q in c[:3]] + [1])
    def out(s, name, mat='plank'): o = bl.mesh(name, s.v, s.f, mat, s.u, s.c, smooth=False); parts.append(o); return o
def frame(p, q, up=(0, 1, 0), roll=0):
    p, q = Vector(p), Vector(q); d = (q - p); L = d.length; d.normalize(); up = Vector(up); x = up.cross(d)
    if x.length < 1e-3: x = Vector((1, 0, 0))
    x.normalize(); y = d.cross(x); m = Matrix((x, y, d)).transposed().to_4x4(); m.translation = (p + q) / 2; return m @ Matrix.Rotation(roll, 4, 'Z'), L
def beam(s, p, q, w, h, c=None, up=(0, 1, 0), roll=0): m, L = frame(p, q, up, roll); s.box(m, w, h, L, c)
line = lambda a, b, n: [Vector(a).lerp(Vector(b), i / n) for i in range(n + 1)]
def tube(name, pts, rad, mat, seg=10, v=2.0, col=(.85, .82, .78, 1)):
    V, F, U = [], [], []; pts = [Vector(p) for p in pts]; L = 0; rings = []; rr = lambda i: rad[i] if hasattr(rad, '__len__') else rad
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); x = d.cross(Vector((.123, .21, .97))).normalized(); y = d.cross(x); L += (p - pts[i - 1]).length if i else 0; rings.append(L)
        for j in range(seg): a = 2 * math.pi * j / seg; V.append((p + (x * math.cos(a) + y * math.sin(a)) * rr(i))[:])
    c = 2 * math.pi * rr(0) / v
    for i in range(len(pts) - 1):
        for j in range(seg): k = (j + 1) % seg; F.append([i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j]); U += [(rings[i] / v, j / seg * c), (rings[i] / v, (j + 1) / seg * c), (rings[i + 1] / v, (j + 1) / seg * c), (rings[i + 1] / v, j / seg * c)]
    F.append(list(range(seg))[::-1]); U += [(0, 0)] * seg; F.append([(len(pts) - 1) * seg + j for j in range(seg)]); U += [(0, 0)] * seg
    o = bl.mesh(name, V, F, mat, U, [list(col)] * len(V)); parts.append(o); return o
def rope(a, b, sag, r=.025, n=6): a, b = Vector(a), Vector(b); return tube('rope', [a.lerp(b, i / n) - Vector((0, sag * math.sin(math.pi * i / n), 0)) for i in range(n + 1)], r, 'rope', 4, .4)
def lathe(name, prof, mat, m=Matrix(), n=16, col=(1, 1, 1, 1)):
    """prof [(height along z, radius)]"""
    V, F, U = [], [], []
    for z, r in prof:
        for j in range(n): t = 2 * math.pi * j / n; V.append((m @ Vector((math.cos(t) * r, math.sin(t) * r, z)))[:])
    for a in range(len(prof) - 1):
        for j in range(n): k = (j + 1) % n; F.append([a * n + j, a * n + k, (a + 1) * n + k, (a + 1) * n + j]); U += [(j / n, prof[a][0]), ((j + 1) / n, prof[a][0]), ((j + 1) / n, prof[a + 1][0]), (j / n, prof[a + 1][0])]
    o = bl.mesh(name, V, F, mat, U, [list(col)] * len(V)); parts.append(o); return o
def take():
    """Everything built since the last call, joined per material."""
    g = {}
    for o in parts: g.setdefault(o.data.materials[0].name, []).append(o)
    parts.clear(); return {k: (bl.join(k, v) if len(v) > 1 else v[0]) for k, v in g.items()}
