"""Dinosaurs from measurements: a distance field of muscles over a real skeleton's proportions, meshed, thinned, coloured and weighted to bones.
Sizes: T. rex 12.4 m long, hip 3.7 m, skull 1.45 m. Utahraptor 5.5 m. Triceratops 8 m, skull 2.3 m, brow horns 1 m. Spinosaurus 14 m with 1.65 m spines.
Brachiosaurus 21 m, forelegs longer than hind. Quetzalcoatlus 10.5 m wings. Bodies level, tails off the ground.
Each point of a chain is (x, y, z, half width, half height, bone). +z is forward. usage: gen_dino.py <out.json> [names...]"""
import sys, json, base64, os, numpy as np, math
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates, gaussian_filter
import bpy
OUT = sys.argv[1]; ONLY = sys.argv[2:]
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode(); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); L3 = lambda a, b, t: [a[i] + (b[i] - a[i]) * t for i in range(3)]
_r = np.random.default_rng(4); _N = gaussian_filter(_r.standard_normal((96, 96, 96)), 1.6, mode='wrap'); _N /= _N.std()
def noise(p, f, o=3):
    r = 0; a = 1
    for k in range(o): r = r + a * map_coordinates(_N, (np.asarray(p).T * f * 6 * 2 ** k + 17 * k) % 96, order=1, mode='grid-wrap'); a *= .5
    return r / 1.3

class Dino:
    def __init__(s, name, vox, tris): s.name, s.vox, s.tris = name, vox, tris; s.J = []; s.ix = {}; s.pieces = {}; s.bits = []; s.sides = []
    def bone(s, n, parent, x, y, z): s.ix[n] = len(s.J); s.J.append((n, s.ix.get(parent, -1), x, y, z))
    def chain(s, pts, k=.12, piece='body', mirror=False):
        """Fat line through points. Bones blend along it."""
        for m in ((1, -1) if mirror else (1,)):
            q = [(a[0] * m, a[1], a[2], a[3], a[4], (a[5] + ('L' if m > 0 else 'R')) if mirror and a[5] + 'L' in s.ix else a[5]) for a in pts]
            for a, b in zip(q, q[1:]): s.pieces.setdefault(piece, []).append((np.array(a[:3], float), np.array(b[:3], float), np.array(a[3:5], float), np.array(b[3:5], float), s.ix[a[5]], s.ix[b[5]], k))
    def blob(s, x, y, z, rx, ry, rz, bone, k=.1, piece='body', mirror=False):
        for m in ((1, -1) if mirror else (1,)): bn = bone + ('L' if m > 0 else 'R') if mirror and bone + 'L' in s.ix else bone; s.pieces.setdefault(piece, []).append((np.array([x * m, y, z]), np.array([rx, ry, rz]), None, None, s.ix[bn], s.ix[bn], k))
    def dist(s, prim, P):
        a, b, ra, rb, i, j, k = prim
        if ra is None: q = (P - a) / b; r = np.sqrt((q * q).sum(-1)); return (r - 1) * b.min() * (.6 + .4 * np.clip(r, 0, 1)), np.zeros(P.shape[:-1], np.float32)
        v = b - a; L2 = v @ v; t = np.clip(((P - a) @ v) / L2, 0, 1); r = ra + (rb - ra) * t[..., None]; d = P - (a + v * t[..., None]); dx = d[..., 0] / r[..., 0]; dy = np.sqrt(d[..., 1] ** 2 + d[..., 2] ** 2) / r[..., 1]; q = np.sqrt(dx * dx + dy * dy); return (q - 1) * r.min(-1), t
    def field(s, piece, cut, disp):
        pr = s.pieces[piece]; lo = np.min([np.minimum(p[0], p[1] if p[2] is not None else p[0]) - (p[2].max() if p[2] is not None else p[1].max()) - .1 for p in pr], 0); hi = np.max([np.maximum(p[0], p[1] if p[2] is not None else p[0]) + (max(p[2].max(), p[3].max()) if p[2] is not None else p[1].max()) + .1 for p in pr], 0)
        h = s.vox; n = np.ceil((hi - lo) / h).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * h for i in range(3)]; F = np.full(n, 9., np.float32)
        for p in pr:
            R = (max(p[2].max(), p[3].max()) if p[2] is not None else p[1].max()) + p[6] * 1.6 + h * 5; l = np.minimum(p[0], p[1]) - R if p[2] is not None else p[0] - p[1] - p[6] * 1.6 - h * 5; u = np.maximum(p[0], p[1]) + R if p[2] is not None else p[0] + p[1] + p[6] * 1.6 + h * 5
            I = [slice(max(0, int((l[i] - lo[i]) / h)), min(n[i], int((u[i] - lo[i]) / h) + 2)) for i in range(3)]; G = np.stack(np.meshgrid(*[ax[i][I[i]] for i in range(3)], indexing='ij'), -1).astype(np.float32); d = s.dist(p, G)[0].astype(np.float32); f = F[tuple(I)]; k = p[6]; w = np.clip(.5 + .5 * (f - d) / k, 0, 1); F[tuple(I)] = f + (d - f) * w - k * w * (1 - w)
        if cut or disp:
            G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype(np.float32)
            if disp: near = np.abs(F) < h * 6; F[near] += disp(G[near]).astype(np.float32)
            if cut: c = cut(G).astype(np.float32); k = h * 1.5; w = np.clip(.5 + .5 * (c - F) / k, 0, 1); F = F + (c - F) * w + k * w * (1 - w)
        return F, lo
    def weights(s, piece, P):
        pr = s.pieces[piece]; n = len(s.J); W = np.zeros((len(P), n)); D = []; T = []
        for p in pr: d, t = s.dist(p, P); D.append(d); T.append(t)
        D = np.array(D); m = D.min(0); sc = np.array([max(.04, (min(p[2].min(), p[3].min()) if p[2] is not None else p[1].min()) * .35) for p in pr])[:, None]; E = np.exp(-np.clip((D - m) / sc, 0, 30) * 1.6)
        for q, p in enumerate(pr): t = ss(.12, .88, T[q]) if p[2] is not None else T[q]; W[:, p[4]] += E[q] * (1 - t); W[:, p[5]] += E[q] * t
        return W
    def cone(s, a, b, r, mat, bone, col, n=6, bend=None, seg=3, flat=1.):
        """A tooth, a claw or a horn: from a to b, bent toward bend."""
        a, b = np.array(a, float), np.array(b, float); c = np.array(bend, float) if bend is not None else (a + b) / 2; pts = [(1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b for t in np.linspace(0, 1, seg + 1)]; V = []; N = []; C = []; F = []
        for i, p in enumerate(pts):
            d = pts[min(i + 1, seg)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d); u = np.cross(d, [1, 0, 0] if abs(d[0]) < .8 else [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); R = r * (1 - i / seg) ** .8
            for k in range(n): g = k / n * 6.2832; o = u * math.cos(g) + v * math.sin(g) * flat; V.append(p + o * R); N.append(o); C.append(np.array(col) * (.62 + .38 * (i / seg)))
        for i in range(seg):
            for k in range(n): A, B, C_, D_ = i * n + k, i * n + (k + 1) % n, (i + 1) * n + k, (i + 1) * n + (k + 1) % n; F += [[A, B, D_], [A, D_, C_]]
        s.bits.append((np.array(V), np.array(N), np.array(C), np.array(F), mat, bone))
    def ball(s, c, r, mat, bone, col, n=12):
        V = [[math.sin(i / 8 * math.pi) * math.cos(k / n * 6.2832), math.cos(i / 8 * math.pi), math.sin(i / 8 * math.pi) * math.sin(k / n * 6.2832)] for i in range(9) for k in range(n)]; V = np.array(V); F = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n] for i in range(8) for k in range(n)] + [[i * n + k, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(8) for k in range(n)]; s.bits.append((V * r + np.array(c), V, np.tile(col, (len(V), 1)), np.array(F), mat, bone))
    def sheet(s, rows, mat, bones, col):
        """A thin skin or a feather: rows of points, one bone (or two and a share) for each."""
        V = np.array(rows, float); m, n = V.shape[:2]; du = np.gradient(V, axis=0); dv = np.gradient(V, axis=1); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; F = [[i * n + k, i * n + k + 1, (i + 1) * n + k + 1] for i in range(m - 1) for k in range(n - 1)] + [[i * n + k, (i + 1) * n + k + 1, (i + 1) * n + k] for i in range(m - 1) for k in range(n - 1)]; C = np.array(col, float); C = np.broadcast_to(C, V.shape) if C.ndim < 3 else C; s.bits.append((V.reshape(-1, 3), N.reshape(-1, 3), C.reshape(-1, 3), np.array(F), mat, bones))
    def edge(s, piece, y, z, side):
        """How far out the surface is at this height and place along the head."""
        F, lo = s.F[piece]; x = np.arange(0, .9, s.vox * .5) * side; P = np.stack([x, np.full_like(x, y), np.full_like(x, z)]); v = map_coordinates(F, (P - lo[:, None]) / s.vox, order=1, cval=9.); i = np.where(v < 0)[0]; return abs(x[i[-1]]) if len(i) else 0
    def mesh(s, piece, share, cut=None, disp=None, keep=None):
        F, lo = s.field(piece, cut, disp); s.F = getattr(s, 'F', {}); s.F[piece] = (F, lo); V, T, _, _ = marching_cubes(F, 0); V = V * s.vox + lo; T = T[:, ::-1]; me = bpy.data.meshes.new('m'); me.from_pydata(V.tolist(), [], T.tolist()); o = bpy.data.objects.new('m', me); bpy.context.collection.objects.link(o); md = o.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, s.tris * share / len(T))
        if keep: g = o.vertex_groups.new(name='k'); w = keep(V); [g.add(np.where(np.abs(w - q) < .126)[0].tolist(), float(q), 'REPLACE') for q in (0, .25, .5, .75, 1)]; md.vertex_group = 'k'; md.vertex_group_factor = 1.2; md.invert_vertex_group = True
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); V = np.array([v.co[:] for v in e.vertices]); T = np.array([t.vertices[:] for t in e.loop_triangles]); bpy.data.objects.remove(o)
        sm = gaussian_filter(F, .8); g = lambda P, f=sm: map_coordinates(f, (P - lo).T / s.vox, order=1, mode='nearest'); e = s.vox * .9; N = np.stack([g(V + np.eye(3)[i] * e) - g(V - np.eye(3)[i] * e) for i in range(3)], -1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]);
        if (fn * N[T[:, 0]]).sum() < 0: T = T[:, ::-1]
        ao = np.ones(len(V)); S = max(p[2].max() if p[2] is not None else p[1].max() for p in s.pieces[piece])
        for h, w in ((.05, .30), (.14, .34), (.34, .30)): h *= S * 1.6; ao -= w * np.clip(1 - np.minimum(g(V + N * h, F), h) / h, 0, 1)
        s.sides.append((piece, V, N, T, np.clip(ao, .12, 1))); print('  ', piece, len(V), len(T))
    def write(s, paint):
        """paint(P, N, piece, W) gives colour. mat goes in uv.x: 0 hide, 1 bone, 2 eye, 3 wet mouth, 4 feather, 5 thin skin."""
        P, N, C, U, W, I = [], [], [], [], [], []; n = 0; nb = len(s.J)
        for piece, V, Nn, T, ao in s.sides: w = s.weights(piece, V); c, m = paint(V, Nn, piece, w); P.append(V); N.append(Nn); C.append(np.clip(c, 0, 1)); U.append(np.stack([m, ao], -1)); W.append(w); I.append(T + n); n += len(V)
        for V, Nn, c, T, mat, bone in s.bits:
            w = np.zeros((len(V), nb))
            if isinstance(bone, str): w[:, s.ix[bone]] = 1
            else: [w.__setitem__((slice(None), s.ix[b]), np.asarray(q).ravel()) for b, q in bone]
            P.append(V); N.append(Nn); C.append(np.clip(c, 0, 1)); U.append(np.stack([np.full(len(V), mat), np.ones(len(V))], -1)); W.append(w); I.append(T + n); n += len(V)
        P, N, C, U, W, I = [np.concatenate(q) for q in (P, N, C, U, W, I)]; o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w /= w.sum(1, keepdims=True) + 1e-9; w8 = np.round(w * 255).astype(int); w8[:, 0] += 255 - w8.sum(1); assert n < 65536, n; lo, hi = P.min(0), P.max(0); q = np.round((P - lo) / (hi - lo).max() * 65535).astype(np.uint16)
        d = dict(n=n, lo=[round(float(v), 4) for v in lo], sc=round(float((hi - lo).max()), 5), p=b64(q), nr=b64(np.round(np.clip(N, -1, 1) * 127).astype(np.int8)), uv=b64(np.stack([U[:, 0] * 25, U[:, 1] * 255], -1).round().astype(np.uint8)), ji=b64(o.astype(np.uint8)), w=b64(w8.astype(np.uint8)), c=b64(np.round(C ** .5 * 255).astype(np.uint8)), i=b64(I.astype(np.uint16)), J=[[a, b] + [round(float(v), 4) for v in p] for a, b, *p in s.J]); print(s.name, n, 'verts', len(I), 'tris', nb, 'bones', 'size', np.round(hi - lo, 2)); return d

TEETH, CLAW = (.80, .68, .46), (.10, .085, .07)
def theropod(s, sp, hip, knee, ank, toe, r, arm, toes, tw, fat=1.):
    """Bones, legs and arms every two-legged one shares. sp: spine points by name (y, z, half width, half height)."""
    B = s.bone; B('root', '', 0, sp['pelvis'][0], sp['pelvis'][1])
    for a, b in (('waist', 'root'), ('chest', 'waist'), ('neck1', 'chest'), ('neck2', 'neck1'), ('neck3', 'neck2'), ('head', 'neck3')): B(a, b, 0, *sp[a][:2])
    B('jaw', 'head', 0, *sp['jaw'][:2]); T = [k for k in sp if k.startswith('tail')]
    for i, k in enumerate(T): B(k, T[i - 1] if i else 'root', 0, *sp[k][:2])
    for m, d in ((1, 'L'), (-1, 'R')):
        for n, q, par in (('thigh', hip, 'root'), ('shin', knee, 'thigh' + d), ('foot', ank, 'shin' + d), ('toe', toe, 'foot' + d)): B(n + d, par, q[0] * m, q[1], q[2])
        for n, q, par in (('arm', arm[0], 'chest'), ('fore', arm[1], 'arm' + d), ('hand', arm[2], 'fore' + d)): B(n + d, par, q[0] * m, q[1], q[2])
    e = sp['end']; s.chain([(0, *sp[k][:4], k) for k in reversed(T)][::-1] + [(0, *e[:4], T[-1])], .16 * r); s.chain([(0, *sp[T[0]][:4], T[0]), (0, *sp['pelvis'][:4], 'root'), (0, *sp['waist'][:4], 'waist'), (0, *sp['chest'][:4], 'chest'), (0, *sp['neck1'][:4], 'neck1'), (0, *sp['neck2'][:4], 'neck2'), (0, *sp['neck3'][:4], 'neck3'), (0, *sp['head'][:4], 'head')], .22 * r)
    x, y, z = hip; kx, ky, kz = knee; ax, ay, az = ank; tx, ty, tz = toe; M = lambda a, b, t: L3(a, b, t)
    s.chain([(x, y + .10 * r, z - .05 * r, .30 * r, .62 * r, 'thigh'), (*M(hip, knee, .45), .29 * r * fat, .50 * r * fat, 'thigh'), (kx, ky, kz, .185 * r * fat, .23 * r * fat, 'shin')], .16 * r, mirror=True)
    s.blob(x * .82, y - .05 * r, z - .50 * r, .24 * r, .36 * r, .55 * r, 'thigh', .22 * r, mirror=True)
    s.chain([(kx, ky, kz, .18 * r * fat, .22 * r * fat, 'shin'), (*[a + b for a, b in zip(M(knee, ank, .3), (0, 0, -.07 * r))], .185 * r * fat, .26 * r * fat, 'shin'), (*M(knee, ank, .72), .115 * r * fat, .145 * r * fat, 'shin'), (ax, ay, az, .115 * r * fat, .135 * r * fat, 'foot')], .08 * r, mirror=True)
    s.chain([(ax, ay, az, .115 * r * fat, .14 * r * fat, 'foot'), (*M(ank, toe, .5), .115 * r * fat, .115 * r * fat, 'foot'), (tx, ty, tz, .17 * r * fat, .13 * r * fat, 'toe')], .06 * r, mirror=True)
    for ang, L, cr in toes:
        s_, c_ = math.sin(ang), math.cos(ang); e = (tx + s_ * L, .075 * tw, tz + c_ * L); mid = (tx + s_ * L * .5, .115 * tw + .02, tz + c_ * L * .5); s.chain([(tx, ty * .9, tz, .11 * tw, .10 * tw, 'toe'), (*mid, .085 * tw, .085 * tw, 'toe'), (*e, .062 * tw, .062 * tw, 'toe')], .035 * r, mirror=True)
        for m, d in ((1, 'L'), (-1, 'R')): s.cone((e[0] * m, e[1] + .02 * tw, e[2] - .03 * tw), ((e[0] + s_ * cr) * m, .012, e[2] + c_ * cr), .052 * tw, 1, 'toe' + d, CLAW, 7, bend=((e[0] + s_ * cr * .6) * m, e[1] + .07 * tw, e[2] + c_ * cr * .6), seg=4)
def jaws(s, lip, z0, z1, n, ln, r, piece='body', bone='head', sgn=-1, back=.35, big=None, inset=.86):
    """Teeth wherever the edge of the lip turns out to be."""
    for side in (1, -1):
        for i in range(n):
            t = (i + .5) / n; z = z0 + (z1 - z0) * t; y = lip(z); x = s.edge(piece, y - sgn * .035 * ln / .1, z, side) * inset
            if x <= .005: continue
            q = ln * (big(t) if big else .55 + .45 * math.sin(t * 3.1)) * (.75 + .4 * ((i * 7) % 5) / 5); s.cone((x * side, y - sgn * q * .35, z), (x * side * .97, y + sgn * q, z - q * back), r * (.7 + .3 * q / ln), 1, bone, TEETH, 6, bend=(x * side * 1.04, y + sgn * q * .45, z + q * .05), seg=3)
def countershade(P, N, back, side, belly, y0, y1): t = ss(-.55, .75, N[:, 1])[:, None]; c = np.where(t < .5, belly + (side - belly) * (t * 2), side + (back - side) * (t * 2 - 1)); return c
A3 = lambda *v: np.array(v, float)

def rex():
    s = Dino('rex', .03, 30000); sp = dict(pelvis=(3.42, 0, .60, .82), waist=(3.36, .95, .70, .90), chest=(3.38, 1.95, .80, 1.02), neck1=(3.80, 2.85, .56, .74), neck2=(4.28, 3.38, .43, .56), neck3=(4.66, 3.82, .38, .47), head=(4.76, 4.18, .36, .42), jaw=(4.50, 4.30), tail1=(3.46, -.95, .50, .66), tail2=(3.44, -1.95, .38, .52), tail3=(3.38, -2.95, .28, .38), tail4=(3.34, -3.9, .19, .27), tail5=(3.34, -4.8, .12, .17), tail6=(3.38, -5.6, .07, .10), end=(3.46, -6.55, .02, .03))
    theropod(s, sp, (.40, 3.25, -.02), (.56, 2.20, .74), (.52, 1.10, -.18), (.52, .26, .16), 1., ((.60, 3.02, 2.52), (.72, 2.62, 2.42), (.66, 2.50, 2.80)), ((-.36, .60, .20), (.03, .74, .22), (.42, .60, .20)), 1.9, 1.36)
    s.chain([(.60, 3.06, 2.50, .15, .19, 'arm'), (.72, 2.62, 2.42, .085, .10, 'fore'), (.66, 2.50, 2.80, .06, .065, 'hand')], .08, mirror=True)
    for m, d in ((1, 'L'), (-1, 'R')):
        for o in (-.05, .05): s.chain([(.66 * m, 2.50, 2.80, .05, .05, 'hand' + d), ((.64 + o) * m, 2.42, 2.96, .034, .034, 'hand' + d)], .03); s.cone(((.64 + o) * m, 2.43, 2.95), ((.62 + o) * m, 2.27, 3.05), .035, 1, 'hand' + d, CLAW, 6, bend=((.64 + o) * m, 2.41, 3.06))
    # belly ribs, breastbone and the big keel of the hips
    s.chain([(0, 2.55, 2.3, .42, .34, 'chest'), (0, 2.45, 1.4, .46, .40, 'waist'), (0, 2.60, .55, .36, .36, 'waist'), (0, 2.65, .1, .26, .34, 'root')], .3); s.blob(0, 4.05, .1, .26, .24, 1.1, 'root', .25)
    s.chain([(0, 4.36, 2.55, .20, .30, 'neck1'), (0, 4.72, 3.25, .20, .26, 'neck2'), (0, 5.0, 3.85, .20, .20, 'neck3')], .25); s.chain([(0, 3.45, 3.05, .30, .30, 'neck1'), (0, 3.95, 3.62, .26, .24, 'neck2'), (0, 4.28, 4.05, .24, .18, 'neck3')], .2)
    # the skull: wide at the back, a deep narrow box in front
    s.chain([(0, 4.78, 4.24, .42, .40, 'head'), (0, 4.84, 4.58, .37, .38, 'head'), (0, 4.76, 4.98, .245, .34, 'head'), (0, 4.70, 5.34, .215, .28, 'head'), (0, 4.66, 5.50, .185, .22, 'head')], .10)
    s.blob(.335, 4.60, 4.42, .13, .24, .24, 'head', .10, mirror=True); s.blob(.255, 5.14, 4.66, .075, .095, .13, 'head', .025, mirror=True); s.blob(.27, 5.10, 4.44, .075, .075, .10, 'head', .03, mirror=True); s.blob(.225, 4.86, 4.99, .055, .10, .15, 'head', .05, mirror=True); s.chain([(.20, 5.02, 4.80, .05, .05, 'head'), (.115, 4.98, 5.20, .045, .045, 'head'), (.09, 4.90, 5.46, .05, .05, 'head')], .04, mirror=True); s.blob(0, 5.03, 5.05, .075, .06, .36, 'head', .05)
    for i in range(6): s.blob(.03 * (-1) ** i, 5.10 - .035 * i, 4.84 + .10 * i, .05, .045, .05, 'head', .03)
    lip = lambda z: 4.44 + .05 * np.sin((z - 4.5) * 3.2) - .05 * ss(5.35, 5.6, z) + .03
    s.chain([(0, 4.40, 4.20, .37, .26, 'jaw'), (0, 4.36, 4.60, .32, .25, 'jaw'), (0, 4.38, 5.00, .215, .18, 'jaw'), (0, 4.40, 5.42, .165, .15, 'jaw')], .08, 'jaw')
    gap = lambda G: np.where(G[..., 2] > 4.50, lip(G[..., 2]) - G[..., 1], (lip(4.5) - G[..., 1]) - (4.50 - G[..., 2]) * 1.6); hide = lambda q, n: q
    fold = lambda P: .018 * np.sin(P[:, 2] * 26 + 3 * noise(P, .5)) * ss(2.6, 3.2, P[:, 2]) * (1 - ss(4.0, 4.25, P[:, 2])) + .016 * noise(P, 1.3) + .012 * np.abs(noise(P, 3.2, 2))
    face = lambda P: 1 - .75 * ss(3.9, 4.3, P[:, 2]); s.mesh('body', .86, lambda G: np.maximum(gap(G), -9), fold, lambda P: ss(3.9, 4.3, P[:, 2])); s.mesh('jaw', .14, lambda G: G[..., 1] - lip(G[..., 2]) + .02, lambda P: .010 * noise(P, 2.5))
    big = lambda t: (.45 + .75 * math.exp(-((t - .60) / .28) ** 2)) * (.72, 1.18, .95, 1.3, .8)[int(t * 11) % 5]; jaws(s, lip, 4.66, 5.52, 11, .185, .040, big=big); jaws(s, lambda z: lip(z) - .02, 4.72, 5.44, 11, .125, .032, 'jaw', 'jaw', 1, big=lambda t: .5 + .6 * math.exp(-((t - .8) / .3) ** 2), inset=.80)
    for m in (1, -1): x = s.edge('body', 4.93, 4.62, m); s.ball(((x - .035) * m, 4.93, 4.62), .062, 2, 'head', (.95, .55, .05))
    def paint(P, N, piece, W):
        z, y = P[:, 2], P[:, 1]; c = countershade(P, N, A3(.050, .042, .030), A3(.165, .115, .066), A3(.42, .33, .21), 0, 0); st = ss(.15, .75, np.sin(z * 4.6 + 1.6 * noise(P, .28) + np.abs(P[:, 0]) * 1.2)) * ss(-.35, .35, N[:, 1] + .35) * (1 - ss(3.6, 4.4, z) * .7); c = c * (1 - .62 * st[:, None]); r = ss(4.0, 4.6, z) * ss(4.75, 5.05, y); c = c * (1 - r[:, None] * .75) + A3(.30, .055, .025) * r[:, None] * .75; c *= (.82 + .16 * noise(P, .9))[:, None]
        m = np.zeros(len(P)); wet = (np.abs(y - lip(z)) < .05) & (np.abs(N[:, 1]) > .75) & (z > 4.42) & (np.abs(P[:, 0]) < .34); m[wet] = 3; c[wet] = A3(.30, .045, .04); return c, m
    return s.write(paint)

def raptor():
    s = Dino('raptor', .0135, 15000); sp = dict(pelvis=(1.38, 0, .175, .25), waist=(1.37, .36, .20, .27), chest=(1.40, .76, .215, .30), neck1=(1.58, 1.08, .135, .175), neck2=(1.80, 1.26, .105, .125), neck3=(2.0, 1.38, .092, .108), head=(2.08, 1.50, .085, .095), jaw=(2.01, 1.55), tail1=(1.42, -.34, .13, .175), tail2=(1.44, -.75, .09, .115), tail3=(1.46, -1.20, .065, .080), tail4=(1.48, -1.65, .048, .058), tail5=(1.50, -2.10, .036, .042), tail6=(1.52, -2.55, .026, .030), end=(1.54, -3.05, .010, .012))
    theropod(s, sp, (.15, 1.31, .0), (.20, .92, .32), (.19, .50, -.10), (.19, .115, .06), .345, ((.20, 1.24, .92), (.29, .98, .82), (.25, 1.0, 1.10)), ((-.02, .23, .07), (.34, .20, .06)), .50)
    s.chain([(.19, 1.25, .92, .062, .085, 'arm'), (.29, .98, .82, .040, .046, 'fore'), (.25, 1.0, 1.10, .030, .032, 'hand')], .04, mirror=True)
    for m, d in ((1, 'L'), (-1, 'R')):
        for k, o in enumerate((-.045, 0, .045)): e = ((.24 + o) * m, .93 - .02 * k, 1.26 - .03 * abs(k - 1)); s.chain([(.25 * m, 1.0, 1.10, .024, .024, 'hand' + d), (*e, .015, .015, 'hand' + d)], .015); s.cone(e, (e[0] - .01 * m, e[1] - .10, e[2] + .035), .016, 1, 'hand' + d, CLAW, 6, bend=(e[0], e[1] + .005, e[2] + .06))
        # the sickle: carried off the ground on the inner toe
        s.chain([(.17 * m, .115, .06, .036, .036, 'toe' + d), (.115 * m, .19, .16, .030, .030, 'toe' + d)], .02); s.cone((.115 * m, .195, .155), (.105 * m, .165, .315), .030, 1, 'toe' + d, CLAW, 7, bend=(.108 * m, .36, .27), seg=6)
    s.chain([(0, 1.17, .90, .12, .11, 'chest'), (0, 1.14, .5, .13, .12, 'waist'), (0, 1.17, .15, .10, .12, 'root')], .08); s.blob(0, 1.55, 1.30, .075, .10, .10, 'neck2', .06)
    s.chain([(0, 2.085, 1.50, .088, .092, 'head'), (0, 2.095, 1.60, .080, .082, 'head'), (0, 2.065, 1.74, .046, .058, 'head'), (0, 2.045, 1.90, .036, .040, 'head')], .03); s.blob(.058, 2.135, 1.60, .024, .018, .055, 'head', .015, mirror=True); s.blob(.064, 2.05, 1.52, .03, .05, .055, 'head', .025, mirror=True)
    lip = lambda z: 2.018 + .010 * np.sin((z - 1.6) * 16); s.chain([(0, 2.0, 1.52, .074, .046, 'jaw'), (0, 1.995, 1.64, .056, .040, 'jaw'), (0, 1.998, 1.88, .030, .030, 'jaw')], .02, 'jaw')
    gap = lambda G: np.where(G[..., 2] > 1.585, lip(G[..., 2]) - G[..., 1], lip(1.585) - G[..., 1] - (1.585 - G[..., 2]) * 1.6); s.mesh('body', .88, gap, lambda P: .0035 * noise(P, 4.) + .0045 * noise(P * A3(3.5, 3.5, .9), 2.4, 2) * (1 - ss(1.5, 1.6, P[:, 2])) * ss(.7, 1., P[:, 1]), lambda P: ss(1.4, 1.52, P[:, 2]) * .8); s.mesh('jaw', .12, lambda G: G[..., 1] - lip(G[..., 2]) + .006)
    jaws(s, lip, 1.63, 1.905, 12, .030, .0072); jaws(s, lambda z: lip(z) - .006, 1.64, 1.88, 12, .024, .0062, 'jaw', 'jaw', 1, inset=.8)
    for m in (1, -1): x = s.edge('body', 2.108, 1.60, m); s.ball(((x - .006) * m, 2.108, 1.60), .0185, 2, 'head', (1., .75, .05))
    DK, RD, CR = A3(.040, .046, .060), A3(.30, .11, .038), A3(.62, .50, .32)
    def feather(a, d, up, L, w, bone, c0, c1):
        a, d, up = map(lambda q: np.array(q, float), (a, d, up)); d /= np.linalg.norm(d); sd = np.cross(d, up); sd /= np.linalg.norm(sd); rows, cols = [], []
        for i in range(5): t = i / 4; ww = w * (.35 + .65 * math.sin(min(1, t * 1.3 + .12) * 2.2)) * (1 - .75 * max(0, t - .8) / .2); c = a + d * L * t - up * L * .16 * t * t; rows.append([c - sd * ww, c + up * ww * .25, c + sd * ww]); k = c1 if (int(t * 6 + .5) % 2 or t > .85) else c0; cols.append([k * .8, k, k * .8])
        s.sheet(rows, 4, bone, cols)
    for m, d in ((1, 'L'), (-1, 'R')):   # arm fans
        for i in range(11): t = i / 10; a = L3((.30 * m, .99, .82), (.25 * m, 1.0, 1.10), t); feather(a, (.62 * m, -.30 - .1 * t, -.95 + .35 * t), (m * .35, .9, 0), .42 - .16 * t, .034, 'fore' + d, CR * .85, RD * .8 if i % 3 else DK * 2)
        for i in range(8): t = i / 7; a = L3((.22 * m, 1.24, .90), (.31 * m, 1.0, .81), t); feather(a, (.55 * m, -.35, -.9), (m * .5, .8, 0), .25, .034, 'arm' + d, RD * 1.1, CR * .6)
        for i in range(9): t = i / 8; z = -1.35 - 1.55 * t; bn = ['tail3', 'tail4', 'tail5', 'tail6'][min(3, int(t * 4))]; feather((.03 * m, 1.47 + .05 * t, z), (.75 * m, .02, -1.), (0, 1, 0), .36 + .10 * math.sin(t * 3), .045, bn, CR * .75, DK)
    for i in range(9): t = i / 8; q = L3((0, 2.17, 1.55), (0, 1.88, 1.16), t); feather(q, (0, .55 + .3 * t, -1.), (0, .8, .6), .20 - .06 * t, .020, 'head' if t < .4 else 'neck3', A3(.46, .05, .02), DK)
    def paint(P, N, piece, W):
        z, y = P[:, 2], P[:, 1]; c = countershade(P, N, DK * 1.2, RD * .85, CR, 0, 0); st = ss(.1, .6, np.sin(z * 15 + 1.8 * noise(P, 1.1))) * ss(-.2, .5, N[:, 1] + .2) * (z < 1.3); c = c * (1 - .65 * st[:, None]); f = ss(1.50, 1.62, z); c = c * (1 - f[:, None]) + (A3(.10, .085, .075) + A3(.10, .02, 0) * ss(2.07, 2.13, y)[:, None]) * f[:, None]; g = 1 - ss(.55, .80, y) * 1.; c = c * (1 - g[:, None]) + A3(.13, .105, .06) * g[:, None]; c *= (.8 + .2 * noise(P, 2.6))[:, None]
        m = np.where((y > .75) & (z < 1.52), 4., 0); wet = (np.abs(y - lip(z)) < .012) & (np.abs(N[:, 1]) > .7) & (z > 1.56); m[wet] = 3; c[wet] = A3(.32, .06, .05); return c, m
    return s.write(paint)

def spino():
    s = Dino('spino', .033, 30000); sp = dict(pelvis=(2.75, 0, .52, .68), waist=(2.78, 1.2, .62, .80), chest=(2.88, 2.5, .68, .88), neck1=(3.30, 3.55, .44, .56), neck2=(3.75, 4.20, .33, .40), neck3=(4.12, 4.75, .27, .32), head=(4.26, 5.12, .23, .26), jaw=(4.10, 5.22), tail1=(2.74, -1.1, .42, .56), tail2=(2.66, -2.2, .32, .46), tail3=(2.55, -3.35, .24, .38), tail4=(2.45, -4.5, .17, .31), tail5=(2.38, -5.6, .11, .24), tail6=(2.34, -6.6, .07, .17), end=(2.34, -7.6, .02, .05))
    theropod(s, sp, (.38, 2.58, -.05), (.52, 1.78, .55), (.50, .92, -.20), (.50, .22, .12), .86, ((.58, 2.52, 3.02), (.82, 1.90, 2.72), (.74, 1.55, 3.28)), ((-.45, .52, .20), (-.08, .64, .22), (.28, .60, .20), (.62, .42, .18)), 1.6, 1.25)
    s.chain([(.56, 2.58, 3.02, .20, .27, 'arm'), (.82, 1.90, 2.72, .13, .155, 'fore'), (.74, 1.55, 3.28, .10, .10, 'hand')], .10, mirror=True)
    for m, d in ((1, 'L'), (-1, 'R')):
        for o, L in ((-.13, .52), (0, .36), (.11, .32)): e = ((.72 + o) * m, 1.34, 3.52); s.chain([(.74 * m, 1.55, 3.28, .075, .075, 'hand' + d), (*e, .048, .048, 'hand' + d)], .04); s.cone(e, (e[0] - .02 * m, e[1] - L * .80, e[2] + L * .40), .062 if o < 0 else .045, 1, 'hand' + d, CLAW, 7, bend=(e[0], e[1] + .02, e[2] + L * .55), seg=5)
    s.chain([(0, 2.18, 2.8, .36, .30, 'chest'), (0, 2.12, 1.6, .42, .36, 'waist'), (0, 2.22, .5, .32, .32, 'root')], .28); s.chain([(0, 3.02, 3.8, .24, .26, 'neck1'), (0, 3.5, 4.45, .20, .20, 'neck2'), (0, 3.86, 4.95, .18, .14, 'neck3')], .18)
    # the sail, on spines a man and a half tall, and the paddle of a tail
    BN = ['chest', 'waist', 'root', 'tail1', 'tail2', 'tail3', 'tail4', 'tail5', 'tail6']; BZ = [2.5, 1.2, 0, -1.1, -2.2, -3.35, -4.5, -5.6, -6.6]
    def fin(zs, base, top, ribs, colr, m=9):
        n = len(zs); col = np.zeros((n, m, 3)); wt = {b: np.zeros((n, m)) for b in BN}; row = {q: np.zeros((n, m, 3)) for q in (1, -1)}
        for i, z in enumerate(zs):
            k = max(0, min(len(BZ) - 2, sum(z < q for q in BZ) - 1)); t = np.clip((BZ[k] - z) / (BZ[k] - BZ[k + 1]), 0, 1); rib = abs(math.sin(i * math.pi / ribs)) ** .7
            for j in range(m):
                v = j / (m - 1); wt[BN[k]][i, j] = 1 - t; wt[BN[k + 1]][i, j] = t; y = base(z) + (top(z) - base(z)) * v * (1 - .05 * rib * v); w = (.055 * (1 - rib) + .018) * (1 - v * .72); lean = -.16 * v * abs(top(z) - base(z)) / 1.6; row[1][i, j] = (w, y, z + lean); row[-1][i, j] = (-w, y, z + lean); col[i, j] = colr(v, rib, z)
        for q in (1, -1): s.sheet(row[q], 5, [(b, wt[b]) for b in BN], col)
    hump = lambda z: 1.78 * max(0, math.sin(math.pi * np.clip((3.25 - z) / 4.55, 0, 1))) ** .58 * (1 + .05 * math.sin(z * 2.3)); RED, GLD, BLK = A3(.40, .060, .018), A3(.60, .30, .045), A3(.045, .035, .035)
    def sail(v, rib, z): c = RED * (1 - v) + GLD * v; e = math.exp(-((v - .60) / .13) ** 2) * (.5 + .5 * math.sin(z * 4.2)); c = c * (1 - .85 * e) + BLK * .85 * e; return c * (.62 + .38 * rib) * (1 - .5 * max(0, v - .92) / .08)
    fin(np.linspace(3.25, -1.30, 73), lambda z: 3.22 + .12 * math.sin((3.1 - z) * .7), lambda z: 3.30 + hump(z), 4, sail)
    tz = lambda z: np.clip((-z - 1.4) / 6.1, 0, 1); yb = lambda z: 2.72 - .37 * tz(z); hh = lambda z: .80 * max(0, math.sin(math.pi * (tz(z) * .9 + .07))) ** .7; tfin = lambda v, rib, z: (A3(.07, .11, .10) * (1 - v) + RED * 1.1 * v) * (.6 + .4 * rib)
    fin(np.linspace(-1.5, -7.75, 81), yb, lambda z: yb(z) + .10 + hh(z) * 1.05, 4, tfin, 6); fin(np.linspace(-2.2, -7.70, 73), lambda z: yb(z) - .05, lambda z: yb(z) - .12 - hh(z) * .72, 4, tfin, 6)
    s.chain([(0, 4.28, 5.14, .25, .245, 'head'), (0, 4.31, 5.46, .215, .215, 'head'), (0, 4.22, 5.95, .125, .15, 'head'), (0, 4.14, 6.35, .095, .105, 'head'), (0, 4.10, 6.62, .125, .115, 'head'), (0, 4.09, 6.74, .10, .085, 'head')], .07); s.blob(.16, 4.49, 5.45, .06, .05, .13, 'head', .04, mirror=True); s.chain([(0, 4.50, 5.38, .03, .08, 'head'), (0, 4.62, 5.60, .022, .10, 'head'), (0, 4.42, 5.90, .02, .05, 'head')], .04)
    lip = lambda z: 4.075 + .035 * np.sin((z - 5.5) * 5.2) - .03 * ss(6.45, 6.75, z); s.chain([(0, 4.02, 5.18, .22, .17, 'jaw'), (0, 3.99, 5.6, .165, .13, 'jaw'), (0, 3.99, 6.2, .10, .095, 'jaw'), (0, 4.0, 6.64, .115, .09, 'jaw')], .06, 'jaw')
    gap = lambda G: np.where(G[..., 2] > 5.36, lip(G[..., 2]) - G[..., 1], lip(5.36) - G[..., 1] - (5.36 - G[..., 2]) * 1.6); s.mesh('body', .9, gap, lambda P: .014 * noise(P, 1.5) + .012 * np.abs(noise(P, 3.4, 2)), lambda P: ss(4.8, 5.2, P[:, 2])); s.mesh('jaw', .10, lambda G: G[..., 1] - lip(G[..., 2]) + .015)
    big = lambda t: .45 + .25 * math.sin(t * 9) + .7 * math.exp(-((t - .92) / .09) ** 2); jaws(s, lip, 5.52, 6.78, 19, .13, .026, back=.05, big=big); jaws(s, lambda z: lip(z) - .015, 5.55, 6.72, 18, .12, .024, 'jaw', 'jaw', 1, back=0, big=big, inset=.82)
    for m in (1, -1): x = s.edge('body', 4.385, 5.46, m); s.ball(((x - .025) * m, 4.385, 5.46), .048, 2, 'head', (.75, .95, .10))
    def paint(P, N, piece, W):
        z, y = P[:, 2], P[:, 1]; c = countershade(P, N, A3(.028, .050, .050), A3(.075, .115, .100), A3(.44, .40, .27), 0, 0); st = ss(.2, .7, np.sin(z * 3.6 + 1.5 * noise(P, .3))) * ss(-.3, .4, N[:, 1] + .3); c = c * (1 - .5 * st[:, None]); sail = ss(3.60, 3.90, y) * (z < 3.0) * (z > -1.9) * 0; t = ss(3.7, 5.1, y + .12 * noise(P, 1.)); q = A3(.42, .075, .020) * (1 - t[:, None]) + A3(.62, .30, .035) * t[:, None]; b = ss(.15, .55, np.sin(z * 5.5 + 1.2 * noise(P, .5))); q = q * (1 - .85 * (b * ss(3.8, 4.4, y))[:, None]); c = c * (1 - sail[:, None]) + q * sail[:, None]; tl = ss(-2., -3., z) * ss(.05, .3, np.abs(y - (2.72 + .063 * (z + 1.6)))); c = c * (1 - .7 * tl[:, None]) + A3(.36, .09, .02) * .7 * tl[:, None]; c *= (.82 + .16 * noise(P, 1.))[:, None]
        m = np.where(sail > .5, 5., 0); wet = (np.abs(y - lip(z)) < .035) & (np.abs(N[:, 1]) > .75) & (z > 5.3); m[wet] = 3; c[wet] = A3(.34, .09, .07); return c, m
    return s.write(paint)

def quad(s, sp, hip, knee, ank, toe, sh, elb, wri, fin, neck):
    B = s.bone; B('root', '', 0, *sp['pelvis'][:2]); par = 'root'
    for a in ('waist', 'chest', *neck, 'head'): B(a, par, 0, *sp[a][:2]); par = a
    B('jaw', 'head', 0, *sp['jaw'][:2]); T = [k for k in sp if k.startswith('tail')]
    for i, k in enumerate(T): B(k, T[i - 1] if i else 'root', 0, *sp[k][:2])
    for m, d in ((1, 'L'), (-1, 'R')):
        for n, q, pr in (('thigh', hip, 'root'), ('shin', knee, 'thigh' + d), ('foot', ank, 'shin' + d), ('toe', toe, 'foot' + d), ('arm', sh, 'chest'), ('fore', elb, 'arm' + d), ('hand', wri, 'fore' + d), ('fin', fin, 'hand' + d)): B(n + d, pr, q[0] * m, q[1], q[2])
    return T
def trike():
    s = Dino('trike', .026, 26000); sp = dict(pelvis=(2.28, 0, .72, .72), waist=(2.24, .95, .88, .92), chest=(1.98, 1.95, .80, .88), neck1=(1.86, 2.62, .52, .58), neck2=(1.84, 2.95, .44, .48), head=(1.80, 3.25, .40, .44), jaw=(1.50, 3.42), tail1=(2.10, -.85, .48, .56), tail2=(1.88, -1.55, .34, .40), tail3=(1.66, -2.2, .22, .27), tail4=(1.48, -2.85, .13, .16), end=(1.34, -3.5, .03, .035))
    T = quad(s, sp, (.50, 2.05, .02), (.60, 1.35, .32), (.58, .58, -.12), (.58, .20, .04), (.62, 1.72, 2.12), (.82, 1.08, 1.86), (.70, .46, 2.14), (.70, .16, 2.22), ('neck1', 'neck2')); s.chain([(0, *sp[k][:4], k) for k in T] + [(0, *sp['end'], T[-1])], .16); s.chain([(0, *sp[k][:4], n) for k, n in (('tail1', 'tail1'), ('pelvis', 'root'), ('waist', 'waist'), ('chest', 'chest'), ('neck1', 'neck1'), ('neck2', 'neck2'), ('head', 'head'))], .24); s.blob(0, 1.62, 1.1, .74, .62, 1.0, 'waist', .3); s.blob(0, 2.78, .5, .30, .22, 1.2, 'root', .3)
    s.chain([(.50, 2.10, -.02, .34, .54, 'thigh'), (.60, 1.35, .32, .24, .29, 'shin'), (.59, .92, .06, .19, .22, 'shin'), (.58, .50, -.10, .17, .19, 'foot'), (.58, .20, .02, .22, .23, 'toe')], .13, mirror=True); s.chain([(.60, 1.85, 2.10, .28, .38, 'arm'), (.80, 1.10, 1.88, .19, .22, 'fore'), (.71, .50, 2.12, .145, .155, 'hand'), (.70, .18, 2.20, .20, .20, 'fin')], .12, mirror=True)
    for m, d in ((1, 'L'), (-1, 'R')):
        for x, z, bn, bx, bz, n in ((.58, .06, 'toe', .24, .24, 4), (.70, 2.24, 'fin', .22, .20, 3)):
            for i in range(n): g = -.9 + 1.8 * i / (n - 1); s.blob((x + math.sin(g) * bx) * m, .085, z + math.cos(g) * bz, .078, .085, .10, bn + d, .03); s.cone(((x + math.sin(g) * (bx + .03)) * m, .07, z + math.cos(g) * (bz + .03)), ((x + math.sin(g) * (bx + .13)) * m, .02, z + math.cos(g) * (bz + .13)), .075, 1, bn + d, (.20, .17, .13), 8, seg=2)
    # head: a third of the animal. Beak, cheeks, brow horns and a solid frill
    s.chain([(0, 1.80, 3.25, .40, .42, 'head'), (0, 1.78, 3.75, .36, .40, 'head'), (0, 1.62, 4.25, .24, .33, 'head'), (0, 1.46, 4.62, .15, .27, 'head'), (0, 1.30, 4.86, .06, .15, 'head')], .12); s.blob(.40, 1.50, 3.62, .15, .19, .26, 'head', .10, mirror=True); s.blob(.24, 2.12, 3.72, .13, .14, .17, 'head', .08, mirror=True); s.blob(0, 1.90, 4.30, .085, .12, .16, 'head', .08)
    for i in range(15):
        g = -1.32 + 2.64 * i / 14; R = 1.12 + .06 * math.cos(g * 2); tip = (math.sin(g) * R * .98, 1.98 + math.cos(g) * R * .86, 3.22 - math.cos(g) * .62 - .14); mid = L3((math.sin(g) * .30, 1.95, 3.42), tip, .55); s.chain([(math.sin(g) * .28, 1.92 + math.cos(g) * .12, 3.42, .13, .13, 'head'), (*mid, .16, .12, 'head'), (*tip, .13, .055, 'head')], .10); s.cone((tip[0] * .97, tip[1] - .02 * math.cos(g), tip[2] + .01), (tip[0] * 1.13, tip[1] + math.cos(g) * .15, tip[2] - .07), .085, 1, 'head', (.55, .44, .30), 7, seg=3)
    for m in (1, -1): s.cone((.25 * m, 2.14, 3.78), (.44 * m, 2.92, 4.66), .115, 1, 'head', (.66, .56, .40), 12, bend=(.40 * m, 2.42, 4.42), seg=10)
    s.cone((0, 1.93, 4.34), (0, 2.28, 4.62), .095, 1, 'head', (.60, .50, .36), 10, bend=(0, 2.05, 4.56), seg=6); s.cone((0, 1.44, 4.70), (0, .98, 4.94), .135, 1, 'head', (.17, .14, .11), 12, bend=(0, 1.44, 5.12), seg=8, flat=.55)
    lip = lambda z: 1.36 - .13 * ss(3.9, 4.7, z); s.chain([(0, 1.32, 3.42, .27, .19, 'jaw'), (0, 1.24, 3.95, .20, .16, 'jaw'), (0, 1.13, 4.45, .11, .12, 'jaw'), (0, 1.10, 4.62, .06, .08, 'jaw')], .07, 'jaw'); s.cone((0, 1.10, 4.50), (0, 1.17, 4.80), .10, 1, 'jaw', (.17, .14, .11), 10, bend=(0, 1.0, 4.74), seg=5, flat=.6)
    gap = lambda G: np.where(G[..., 2] > 3.72, lip(G[..., 2]) - G[..., 1], lip(3.72) - G[..., 1] - (3.72 - G[..., 2]) * 1.4); s.mesh('body', .93, gap, lambda P: .012 * noise(P, 1.6) + .016 * np.abs(noise(P, 2.6, 2)), lambda P: ss(2.8, 3.3, P[:, 2]) * .8); s.mesh('jaw', .07, lambda G: G[..., 1] - lip(G[..., 2]) + .012)
    for m in (1, -1): x = s.edge('body', 1.98, 3.82, m); s.ball(((x - .022) * m, 1.98, 3.82), .045, 2, 'head', (.75, .40, .08))
    def paint(P, N, piece, W):
        x, y, z = P.T; c = countershade(P, N, A3(.070, .065, .055), A3(.165, .140, .105), A3(.36, .29, .20), 0, 0); c *= (1 - .30 * ss(.2, .8, noise(P, .45)))[:, None]; fr = ss(1.95, 2.25, y) * ss(3.55, 3.25, z) * (z > 2.2) * ss(.35, .55, np.hypot(x, y - 1.95)); R = np.hypot(x, (y - 1.98) / .86); ey = np.exp(-(((np.abs(x) - .48) / .17) ** 2 + ((y - 2.50) / .19) ** 2)); q = A3(.34, .085, .035) * (.55 + .45 * ss(.4, 1.0, R))[:, None]; q = q * (1 - ss(.45, .7, ey)[:, None]) + A3(.70, .46, .10) * ss(.45, .7, ey)[:, None]; q = q * (1 - ss(.82, .95, ey)[:, None] * .95); c = c * (1 - fr[:, None]) + q * fr[:, None]; c *= (.84 + .15 * noise(P, 1.2))[:, None]
        m = np.zeros(len(P)); wet = (np.abs(y - lip(z)) < .03) & (np.abs(N[:, 1]) > .8) & (z > 3.7); m[wet] = 3; c[wet] = A3(.26, .09, .08); return c, m
    return s.write(paint)

def longneck():
    s = Dino('longneck', .060, 26000); neck = ['neck%d' % i for i in range(1, 7)]; NP = [(6.6, 3.9, .72, .86), (7.7, 4.9, .52, .62), (8.9, 5.7, .42, .50), (10.1, 6.35, .35, .42), (11.2, 6.95, .29, .34), (12.0, 7.55, .25, .29)]
    sp = dict(pelvis=(4.35, 0, 1.15, 1.25), waist=(4.55, 1.5, 1.42, 1.62), chest=(5.35, 3.0, 1.30, 1.62), **dict(zip(neck, NP)), head=(12.25, 8.0, .24, .28), jaw=(12.05, 8.08), tail1=(4.15, -1.4, .74, .88), tail2=(3.85, -2.7, .54, .64), tail3=(3.55, -4.0, .39, .46), tail4=(3.25, -5.4, .27, .31), tail5=(3.05, -6.8, .17, .19), tail6=(2.95, -8.2, .09, .10), end=(2.95, -9.8, .025, .025))
    T = quad(s, sp, (.88, 3.95, .0), (1.0, 2.15, .32), (.98, .72, -.02), (.98, .28, .10), (1.05, 4.55, 3.05), (1.16, 2.70, 2.86), (1.05, .98, 3.05), (1.05, .30, 3.12), neck); s.chain([(0, *sp[k][:4], k) for k in T] + [(0, *sp['end'], T[-1])], .3); s.chain([(0, *sp[k][:4], n) for k, n in (('tail1', 'tail1'), ('pelvis', 'root'), ('waist', 'waist'), ('chest', 'chest'), *zip(neck, neck), ('head', 'head'))], .45); s.blob(0, 3.55, 1.7, 1.15, 1.05, 1.9, 'waist', .5)
    s.chain([(.86, 3.95, -.02, .56, .86, 'thigh'), (.99, 2.15, .30, .37, .42, 'shin'), (.98, .80, .0, .30, .32, 'foot'), (.98, .28, .06, .41, .40, 'toe')], .25, mirror=True); s.chain([(1.0, 4.75, 3.05, .46, .66, 'arm'), (1.15, 2.70, 2.88, .33, .36, 'fore'), (1.06, 1.05, 3.04, .245, .26, 'hand'), (1.05, .28, 3.08, .34, .34, 'fin')], .25, mirror=True)
    for m, d in ((1, 'L'), (-1, 'R')):
        for x, z, bn, R in ((.98, .08, 'toe', .38), (1.05, 3.10, 'fin', .32)):
            for i in range(4): g = -.9 + 1.8 * i / 3; s.cone(((x + math.sin(g) * R * .9) * m, .13, z + math.cos(g) * R * .9), ((x + math.sin(g) * (R + .13)) * m, .03, z + math.cos(g) * (R + .13)), .10, 1, bn + d, (.25, .21, .16), 7, seg=2)
    s.chain([(0, 12.28, 8.02, .24, .28, 'head'), (0, 12.42, 8.28, .22, .27, 'head'), (0, 12.16, 8.60, .165, .17, 'head'), (0, 12.06, 8.88, .16, .13, 'head')], .12); s.blob(0, 12.60, 8.30, .13, .14, .17, 'head', .10); lip = lambda z: 12.02 - .02 * (z - 8.3); s.chain([(0, 11.96, 8.10, .18, .13, 'jaw'), (0, 11.94, 8.55, .145, .10, 'jaw'), (0, 11.95, 8.84, .13, .085, 'jaw')], .08, 'jaw')
    gap = lambda G: np.where(G[..., 2] > 8.3, lip(G[..., 2]) - G[..., 1], lip(8.3) - G[..., 1] - (8.3 - G[..., 2]) * 1.5); s.mesh('body', .95, gap, lambda P: .025 * noise(P, .7) + .022 * np.abs(noise(P, 1.4, 2)) + .02 * np.sin(P[:, 1] * 9 + 2 * noise(P, .3)) * ss(5.8, 7, P[:, 1]), lambda P: ss(11, 12, P[:, 1])); s.mesh('jaw', .05, lambda G: G[..., 1] - lip(G[..., 2]) + .02)
    for m in (1, -1): x = s.edge('body', 12.38, 8.28, m); s.ball(((x - .03) * m, 12.38, 8.28), .055, 2, 'head', (.35, .20, .06))
    def paint(P, N, piece, W):
        x, y, z = P.T; c = countershade(P, N, A3(.075, .085, .085), A3(.155, .150, .130), A3(.40, .36, .28), 0, 0); st = ss(.1, .7, np.sin(z * 1.5 - y * .9 + 1.6 * noise(P, .16))) * ss(-.4, .3, N[:, 1] + .3); c *= (1 - .42 * st)[:, None]; t = ss(9, 12, y) * ss(.2, -.5, N[:, 1] - N[:, 2] * .3); c = c * (1 - .55 * t[:, None]) + A3(.42, .16, .05) * .55 * t[:, None]; c *= (.84 + .15 * noise(P, .5))[:, None]; m = np.zeros(len(P)); return c, m
    return s.write(paint)

def ptero():
    s = Dino('ptero', .024, 9000); B = s.bone; B('root', '', 0, 0, 0); B('neck1', 'root', 0, .16, .52); B('neck2', 'neck1', 0, .34, 1.15); B('head', 'neck2', 0, .50, 1.80); B('jaw', 'head', 0, .44, 1.92)
    for m, d in ((1, 'L'), (-1, 'R')): B('arm' + d, 'root', .22 * m, .14, .36); B('fore' + d, 'arm' + d, .98 * m, .20, .16); B('hand' + d, 'fore' + d, 2.10 * m, .22, .72); B('fin' + d, 'hand' + d, 3.75 * m, .18, .20); B('thigh' + d, 'root', .15 * m, -.02, -.42); B('shin' + d, 'thigh' + d, .32 * m, .02, -1.05); B('foot' + d, 'shin' + d, .40 * m, 0, -1.85)
    s.chain([(0, .05, .40, .24, .26, 'root'), (0, .0, .0, .22, .23, 'root'), (0, -.02, -.48, .12, .13, 'root'), (0, 0, -.80, .03, .03, 'root')], .12); s.chain([(0, .08, .42, .16, .18, 'root'), (0, .18, .62, .105, .12, 'neck1'), (0, .34, 1.15, .080, .09, 'neck2'), (0, .48, 1.72, .075, .085, 'head')], .08); s.chain([(0, .50, 1.78, .085, .11, 'head'), (0, .52, 2.02, .075, .10, 'head'), (0, .46, 2.45, .045, .065, 'head'), (0, .40, 3.25, .014, .018, 'head')], .05); s.chain([(0, .60, 1.70, .018, .06, 'head'), (0, .78, 1.98, .016, .09, 'head'), (0, .62, 2.35, .014, .05, 'head')], .04)
    s.chain([(.18, .12, .36, .11, .13, 'arm'), (.98, .20, .16, .065, .07, 'fore'), (2.10, .22, .72, .045, .045, 'hand'), (3.75, .18, .20, .028, .028, 'fin'), (5.2, .12, -.75, .010, .010, 'fin')], .06, mirror=True); s.chain([(.15, -.02, -.42, .08, .085, 'thigh'), (.32, .02, -1.05, .045, .05, 'shin'), (.40, 0, -1.85, .026, .026, 'foot'), (.42, -.01, -2.12, .022, .014, 'foot')], .05, mirror=True)
    s.chain([(0, .43, 1.90, .06, .05, 'jaw'), (0, .37, 2.45, .032, .035, 'jaw'), (0, .335, 3.15, .010, .013, 'jaw')], .03, 'jaw'); s.mesh('body', .93, None, lambda P: .006 * noise(P, 2.5)); s.mesh('jaw', .07)
    for m, d in ((1, 'L'), (-1, 'R')):
        s.ball((.066 * m, .56, 2.0), .022, 2, 'head', (1, .6, .1)); lead = [(.18, .12, .36), (.55, .16, .27), (.98, .20, .16), (1.5, .21, .42), (2.10, .22, .72), (2.9, .20, .47), (3.75, .18, .20), (4.5, .15, -.22), (5.2, .12, -.75)]; trail = [(.10, -.02, -.60), (.28, 0, -1.0), (.40, 0, -1.70), (.9, .02, -1.42), (1.6, .05, -1.18), (2.5, .07, -1.0), (3.5, .09, -.92), (4.4, .11, -.90), (5.19, .12, -.77)]; rows = []; cols = []; wt = {k: [] for k in ('root', 'arm', 'fore', 'hand', 'fin', 'shin')}
        for i, (a, b) in enumerate(zip(lead, trail)):
            row, cl = [], []
            for k in range(6):
                t = k / 5; p = L3(a, b, t); p[1] += .05 * math.sin(t * 3.14); row.append((p[0] * m, p[1], p[2])); cl.append(A3(.30, .17, .085) * (.75 + .35 * math.sin(i * 1.3 + t * 5)) if .1 < t < .9 else A3(.11, .07, .045)); x = p[0]; w = dict.fromkeys(wt, 0.)
                if x < .98: q = max(0, min(1, (x - .1) / .5)); w['root'] = 1 - q; w['arm'] = q
                elif x < 2.1: q = (x - .98) / 1.12; w['arm'] = max(0, .5 - q); w['fore'] = 1 - w['arm']
                elif x < 3.75: q = (x - 2.1) / 1.65; w['fore'] = max(0, .5 - q * 1.5); w['hand'] = 1 - w['fore']
                else: w['hand'] = max(0, .5 - (x - 3.75)); w['fin'] = 1 - w['hand']
                [wt[j].append(w[j]) for j in wt]
            rows.append(row); cols.append(cl)
        s.sheet(rows, 5, [(j if j == 'root' else j + d, wt[j]) for j in wt], cols)
    def paint(P, N, piece, W):
        x, y, z = P.T; c = countershade(P, N, A3(.13, .085, .05), A3(.27, .19, .12), A3(.55, .47, .36), 0, 0); f = ss(1.7, 1.95, z); c = c * (1 - f[:, None]) + A3(.42, .30, .14) * f[:, None]; cr = ss(.62, .70, y) * (z > 1.6); c = c * (1 - cr[:, None]) + A3(.58, .07, .03) * cr[:, None]; return c * (.85 + .15 * noise(P, 2.))[:, None], np.where((z < 1.75) & (np.abs(x) < .5), 4., 0)
    return s.write(paint)
ALL = dict(rex=rex, raptor=raptor, spino=spino, trike=trike, longneck=longneck, ptero=ptero); D = json.load(open(OUT)) if ONLY and os.path.exists(OUT) else {}
for k, f in ALL.items():
    if not ONLY or k in ONLY: D[k] = f()
json.dump(D, open(OUT, 'w'), separators=(',', ':')); print(os.path.getsize(OUT))
