"""People. Bodies, faces and walks come from Microsoft Rocketbox (MIT); this dresses them as pirates. Real bones come from BodyParts3D (CC BY 4.0).
usage: gen_people.py <rocketbox/Assets> <human-atlas/public/models> <out dir>     writes people.json, people.bin and ppl_<name>.webp / ppl_<name>_n.webp"""
import bpy, sys, json, glob, math, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ND
from scipy.spatial import cKDTree
RB, HA, OUT = sys.argv[-3:]; G = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))); rng = np.random.default_rng(4)
FACE = {'Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'}
KEEP = ['Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'] + [f'{s} {b}' for s in 'LR' for b in ['Clavicle', 'UpperArm', 'Forearm', 'Hand'] + [f'Finger{f}{k}' for f in range(5) for k in ('', '1')]] + [f'{s} {b}' for s in 'LR' for b in ('Thigh', 'Calf', 'Foot', 'Toe0')]
IX = {b: i for i, b in enumerate(KEEP)}
PAR = {'Pelvis': None, 'Spine': 'Pelvis', 'Spine1': 'Spine', 'Spine2': 'Spine1', 'Neck': 'Spine2', 'Head': 'Neck'}
for s in 'LR':
    PAR.update({f'{s} Clavicle': 'Neck', f'{s} UpperArm': f'{s} Clavicle', f'{s} Forearm': f'{s} UpperArm', f'{s} Hand': f'{s} Forearm', f'{s} Thigh': 'Pelvis', f'{s} Calf': f'{s} Thigh', f'{s} Foot': f'{s} Calf', f'{s} Toe0': f'{s} Foot'})
    for f in range(5): PAR[f'{s} Finger{f}'] = f'{s} Hand'; PAR[f'{s} Finger{f}1'] = f'{s} Finger{f}'
def keepof(n):   # which kept bone carries a dropped one
    n = n.replace('Bip01 ', '')
    if n in IX: return IX[n]
    if 'Finger' in n: return IX[n[:-1] + '1']
    return IX['Head']
def norm(m): l, r, s = m.decompose(); return Matrix.Translation(l) @ r.to_matrix().to_4x4()

# ---- one avatar ----
class Body:
    def __init__(self, name):
        self.name = name; d = glob.glob(f'{RB}/Avatars/*/{name}')[0]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{d}/Export/{name}.fbx')
        arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); ob = next(o for o in bpy.data.objects if o.type == 'MESH' and 'hipoly' in o.name); W = G @ arm.matrix_world
        self.rest = [norm(W @ arm.data.bones['Bip01 ' + b].matrix_local) for b in KEEP]; self.tip = {b.name.replace('Bip01 ', ''): (W @ b.matrix_local).translation.copy() for b in arm.data.bones}; me = ob.data; me.calc_loop_triangles(); M = np.array(G @ ob.matrix_world)
        co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); self.v = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        w = np.zeros((len(self.v), len(KEEP))); gi = {g.index: keepof(g.name) for g in ob.vertex_groups}
        for v in me.vertices:
            for g in v.groups: w[v.index, gi[g.group]] += g.weight
        self.w = w / np.maximum(w.sum(1, keepdims=True), 1e-9); lo = floor = self.v[:, 1].min(); self.v[:, 1] -= floor; T = Matrix.Translation((0, -floor, 0)); self.rest = [T @ m for m in self.rest]; self.tip = {k: v - Vector((0, floor, 0)) for k, v in self.tip.items()}
        n = len(me.loop_triangles); self.t = np.array([t.vertices for t in me.loop_triangles]); L = np.array([t.loops for t in me.loop_triangles]); self.tm = np.array([t.material_index for t in me.loop_triangles]); uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv); self.uv = uv.reshape(-1, 2)[L]; cn = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3) @ M[:3, :3].T; self.nr = (cn / np.linalg.norm(cn, axis=1, keepdims=True))[L]
        self.kind = ['head' if 'head' in m.name else 'opacity' if 'opacity' in m.name else 'body' for m in me.materials]; self.img = {}; self.nrm = {}
        for k in set(self.kind):
            f = glob.glob(f'{d}/Textures/*_{k}_color.tga'); self.img[k] = Image.open(f[0]) if f else None; f = glob.glob(f'{d}/Textures/*_{k}_normal.tga'); self.nrm[k] = Image.open(f[0]).convert('RGB') if f else None
    def raster(self, k, N):
        """For every texel of a texture: where on the body it sits, and which bone moves it."""
        P = np.zeros((N, N, 3), np.float32); R = np.full((N, N), -1, np.int16); dom = self.w.argmax(1); q = self.kind.index(k)
        for t, uv in zip(self.t[self.tm == q], self.uv[self.tm == q]):
            a = np.stack([uv[:, 0] % 1.00001 * N, (1 - uv[:, 1] % 1.00001) * N], 1); lo = np.floor(a.min(0) - 1).astype(int).clip(0, N - 1); hi = np.ceil(a.max(0) + 1).astype(int).clip(0, N - 1); d = (a[1, 1] - a[2, 1]) * (a[0, 0] - a[2, 0]) + (a[2, 0] - a[1, 0]) * (a[0, 1] - a[2, 1])
            if abs(d) < 1e-9: continue
            y, x = np.mgrid[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1] + .5; b0 = ((a[1, 1] - a[2, 1]) * (x - a[2, 0]) + (a[2, 0] - a[1, 0]) * (y - a[2, 1])) / d; b1 = ((a[2, 1] - a[0, 1]) * (x - a[2, 0]) + (a[0, 0] - a[2, 0]) * (y - a[2, 1])) / d; b = np.stack([b0, b1, 1 - b0 - b1], -1); m = b.min(-1) > -.06; s = np.s_[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1]; P[s][m] = (b @ self.v[t])[m]; R[s][m] = dom[t][b.argmax(-1)][m]
        return P, R
blur = lambda a, s: ND.gaussian_filter(a, (s, s) + (0,) * (a.ndim - 2), mode='nearest')
def noise(P, f, seed=0): r = np.random.default_rng(seed); g = r.random((48, 48, 48)).astype(np.float32); q = (P * f + 300) % 48; return ND.map_coordinates(g, [q[..., 1], q[..., 2], q[..., 0]], order=1, mode='grid-wrap')
fbm = lambda P, f, s=0: noise(P, f, s) * .55 + noise(P, f * 2.3, s + 1) * .3 + noise(P, f * 5.1, s + 2) * .15
def isin(R, *b): return np.isin(R, [IX[q] for n in b for q in KEEP if q == n or q[2:] == n or (n.endswith('*') and n[:-1] in q)])
SM = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def poly(N, p, S): m = Image.new('L', (N, N)); ImageDraw.Draw(m).polygon([(x * N / S, y * N / S) for x, y in p], fill=255); return np.array(m) > 128

# ---- small tiles for hats, belts and gold ----
def tiles():
    N = 256; T = np.zeros((512, 1024, 3), np.float32); y, x = np.mgrid[0:N, 0:N] / N; r = np.random.default_rng(3)
    def ns(s, seed=0): return ND.gaussian_filter(np.random.default_rng(seed).random((N, N)), s, mode='wrap') 
    def n1(s, k): a = ns(s, k); return (a - a.min()) / (a.max() - a.min())
    def put(i, a): T[(i // 4) * N:(i // 4 + 1) * N, (i % 4) * N:(i % 4 + 1) * N] = a
    g = lambda a, c: np.asarray(c)[None, None] * a[..., None]
    weave = .86 + .14 * np.sin(x * N * 1.57) * np.sin(y * N * 1.57); put(0, g(weave * (.72 + .4 * n1(9, 1)), (1, 1, 1)))                               # cloth, tinted by the model
    cr = np.abs(n1(3, 5) - .5) * 2; put(1, g((.55 + .5 * n1(14, 2)) * (.80 + .25 * SM(0, .25, cr)), (1, 1, 1)))                                     # leather, tinted
    put(2, g(.62 + .42 * n1(6, 6) + .15 * (n1(1.2, 7) - .5), (1., .74, .30)))                                                                      # gold
    put(3, g(.60 + .3 * n1(1.0, 8) + .3 * n1(12, 9), (1, 1, 1)))                                                                                  # felt, tinted
    d = np.zeros((N, N)); 
    for j in range(8):
        for i in range(8): cx, cy = (i + .5 + .5 * (j % 2)) / 8, (j + .5) / 8; dx = np.abs(x - cx); dx = np.minimum(dx, 1 - dx); d = np.maximum(d, 1 - SM(.018, .026, np.hypot(dx, y - cy)))
    put(4, g(weave * (.7 + .4 * n1(9, 3)), (1, 1, 1)) * (1 - d[..., None]) + g(weave, (2.2, 2.0, 1.75)) * d[..., None] * .8)                                # dotted headscarf, tinted
    hair = ND.gaussian_filter(np.random.default_rng(4).random((N, N)), (26, .8), mode='wrap'); hair = (hair - hair.min()) / (hair.max() - hair.min()); put(5, g(.35 + .9 * hair, (1, 1, 1)))      # hair, tinted
    put(6, g(.55 + .5 * n1(5, 11) + .35 * (n1(1, 12) - .5), (.86, .88, .92)))                                                                             # steel
    put(7, g(np.ones((N, N)), (1, 1, 1))); return np.clip(T, 0, 1)
TILE = tiles(); W, H = 2048, 1536
def tuv(i, u, v): u = np.asarray(u) % 1; v = np.asarray(v) % 1; return np.stack([(1024 * 0 + (i % 4) * 256 + 3 + u * 250) / W, (1024 + (i // 4) * 256 + 3 + v * 250) / H], -1)

# ---- things to wear ----
class Wear:
    def __init__(self, B):
        self.B = B; self.V, self.T, self.U, self.C, self.S = [], [], [], [], []; self.n = 0; k = np.array([q != 'opacity' for q in B.kind])[B.tm]; self.tr = B.t[k]; self.tree = cKDTree(B.v); dom = B.w.argmax(1); self.dom = dom
        self.torso = self.bvh('Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Clavicle', 'Thigh', 'UpperArm'); self.trunk = self.bvh('Pelvis', 'Spine', 'Spine1', 'Spine2', 'Thigh'); self.head = self.bvh('Head', 'Neck'); 
    def bvh(self, *b): m = isin(self.dom, *b); t = self.tr[m[self.tr].all(1)]; return BVHTree.FromPolygons([tuple(p) for p in self.B.v], [tuple(map(int, q)) for q in t])
    def add(self, V, T, tile, uv, col, bone=None, w=None):
        V = np.asarray(V, float); T = np.asarray(T); c = np.broadcast_to(np.asarray(col, float), (len(V), 3)); 
        if w is None:
            if bone: w = np.zeros((len(V), len(KEEP))); w[:, IX[bone]] = 1
            else: d, i = self.tree.query(V, k=6); k = 1 / (d + .004); w = (self.B.w[i] * k[..., None]).sum(1) / k.sum(1)[:, None]
        # split where the tile wraps, so one triangle never spans the whole tile
        uv = np.asarray(uv, float); f = uv[T]; f = f - np.floor(f.min(1, keepdims=True)); f = np.minimum(f, 1.0) if f.max() <= 1.3 else f / np.maximum(f.max((1, 2), keepdims=True), 1)
        self.V.append(V); self.T.append(T + self.n); self.U.append(np.stack([tuv(tile, f[:, i, 0] * .999, f[:, i, 1] * .999) for i in range(3)], 1)); self.C.append(c); self.S.append(w); self.n += len(V)
    def grid(self, P, tile, col, us=1, vs=1, close=False, **k):
        """A sheet from rows of points."""
        P = np.asarray(P); a, b = P.shape[:2]; T = []; uv = np.stack(np.meshgrid(np.arange(b) / max(b - 1, 1) * us, np.arange(a) / max(a - 1, 1) * vs), -1)
        for i in range(a - 1):
            for j in range(b - 1): p = i * b + j; T += [[p, p + 1, p + b + 1], [p, p + b + 1, p + b]]
        c = np.asarray(col, float); self.add(P.reshape(-1, 3), T, tile, uv.reshape(-1, 2), c.reshape(-1, 3) if c.ndim == 3 else c, **k)
    def ring(self, bv, o, nrm, n=40, r=.6, fwd=(0, 0, 1)):
        """Where a tape pulled tight round the body in a plane would touch it."""
        o = Vector(o); nrm = Vector(nrm).normalized(); X = nrm.cross(Vector(fwd)).normalized(); Z = X.cross(nrm).normalized(); out = []
        for i in range(n + 1): a = 2 * math.pi * i / n; d = X * math.sin(a) + Z * math.cos(a); h = bv.ray_cast(o + d * r, -d, r); out.append(((h[0] - o).length if h[0] else np.nan, d))
        R = np.array([q[0] for q in out]); R = np.where(np.isnan(R), np.nanmedian(R) if np.isfinite(R).any() else .07, R)
        # tape does not follow hollows
        P = np.array([np.array(q[1]) * r_ for q, r_ in zip(out, R)]); e1, e2 = np.array(X), np.array(Z); xy = np.stack([P @ e1, P @ e2], 1); ang = np.linspace(0, 2 * np.pi, n + 1); dr = np.stack([np.sin(ang), np.cos(ang)], 1); hull = self.hull(xy); rr = np.array([self.hit(hull, d) for d in dr]); rr[-1] = rr[0]; return np.array(o), dr @ np.stack([e1, e2]), rr
    @staticmethod
    def hull(p):
        from scipy.spatial import ConvexHull; return p[ConvexHull(p).vertices]
    @staticmethod
    def hit(h, d):
        best = .01
        for a, b in zip(h, np.roll(h, -1, 0)):
            e = b - a; D = d[0] * -e[1] + d[1] * e[0]
            if abs(D) < 1e-12: continue
            t = (a[0] * -e[1] + a[1] * e[0]) / D; s = (d[0] * a[1] - d[1] * a[0]) / D
            if -1e-6 <= s <= 1 + 1e-6 and t > best: best = t
        return best
    def band(self, bv, o, nrm, wd, th, tile, col, prof=5, puff=.35, fold=0, n=44, us=4, **k):
        rows = []; nn = np.array(Vector(nrm).normalized()); 
        for i in range(prof): s = i / (prof - 1) * 2 - 1; c, d, r = self.ring(bv, np.array(o) + nn * s * wd / 2, nrm, n); bulge = th * (1 - puff * s * s) if 0 < i < prof - 1 else -.004; f = fold * np.sin(np.arange(n + 1) * 1.9 + s * 6) * (1 - s * s); rows.append(c + d * (r + bulge + f)[:, None])
        self.grid(rows, tile, col, us, 1, **k); return rows
    def ball(self, c, r, tile, col, sc=(1, 1, 1), n=8, **k):
        P = [[(c[0] + r * sc[0] * math.sin(b) * math.sin(a), c[1] + r * sc[1] * math.cos(b), c[2] + r * sc[2] * math.sin(b) * math.cos(a)) for a in np.linspace(0, 2 * math.pi, n + 1)] for b in np.linspace(0, math.pi, n // 2 + 2)]; self.grid(P[::-1], tile, col, 1, 1, **k)
    def strip(self, pts, wid, side, tile, col, th=.006, us=1, vs=2, **k):
        """A hanging tail of cloth: a flat loop along a path."""
        side = np.asarray(side, float); pts = np.asarray(pts, float); w = np.asarray(wid) if np.ndim(wid) else np.full(len(pts), wid); f = np.cross(side, pts[-1] - pts[0]); f /= np.linalg.norm(f) + 1e-9; self.grid([[p - side * a, p + f * th, p + side * a, p - f * th, p - side * a] for p, a in zip(pts, w)], tile, col, us, vs, **k)
    def tube(self, pts, r, tile, col, n=6, us=1, vs=4, **k):
        pts = np.asarray(pts, float); rows = []; up = np.array([.2, 1, .1])
        for i, p in enumerate(pts): d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; a = np.cross(d, up); a /= np.linalg.norm(a) + 1e-9; b = np.cross(d, a); q = r[i] if np.ndim(r) else r; rows.append([p + (a * math.cos(t) + b * math.sin(t)) * q for t in np.linspace(0, 2 * math.pi, n + 1)])
        self.grid(rows, tile, col, us, vs, **k)
    def box(self, c, s, R, tile, col, **k):
        P = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * np.array(s) / 2; F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; V, T, U = [], [], []
        for f in F: b = len(V); V += [np.array(c) + R @ P[i] for i in f]; T += [[b, b + 1, b + 2], [b, b + 2, b + 3]]; U += [(0, 0), (1, 0), (1, 1), (0, 1)]
        self.add(V, T, tile, U, col, **k)
    # the pieces
    def sash(self, y, col, side=1, tile=0):
        self.band(self.trunk, (0, y, 0), (.10 * side, 1, .05), .105, .017, tile, col, 7, .5, .004, us=5); c, d, r = self.ring(self.trunk, (0, y - .01, 0), (.10 * side, 1, .05)); j = 6 if side > 0 else 38; q = c + d[j] * (r[j] + .022); self.ball(q, .032, tile, col, (1, 1.1, .8))
        for m, (dx, L) in enumerate(((.012, .34), (-.03, .27))):
            pts = [q + np.array([dx * t * 2.2 * side, -.01 - L * t, .012 + .018 * math.sin(t * 3 + m)]) for t in np.linspace(0, 1, 7)]; self.strip(pts, [.018, .03, .036, .038, .040, .041, .034], (.93, 0, -.35 * side), tile, col)
    def belt(self, y, col, tilt=0, buckle=(.075, .062)):
        self.band(self.trunk, (0, y, 0), (tilt, 1, .02), .05, .012, 1, col, 4, .1, us=6); c, d, r = self.ring(self.trunk, (0, y, 0), (tilt, 1, .02)); q = c + d[0] * (r[0] + .016); a, b = buckle; I = np.eye(3)
        for x, z, sx, sy in ((0, b / 2, a, .012), (0, -b / 2, a, .012), (a / 2, 0, .012, b), (-a / 2, 0, .012, b)): self.box(q + [x, z, 0], (sx, sy, .010), I, 2, (1, 1, 1), bone='Spine')
    def baldric(self, col, side=1, w=.062, sword=True):
        y0, y1 = 1.43, .96; hip = np.array([-.17 * side, y1, 0]); sh = np.array([.095 * side, y1 + .53, -.0]); ax = sh - hip; o = (sh + hip) / 2; nrm = np.cross(ax, [0, 0, 1]) * side; self.band(self.torso, o + [0, 0, .0], nrm, w, .013, 1, col, 4, .15, n=52, us=8)
        c, d, r = self.ring(self.torso, o, nrm, 52); q = c + d[0] * (r[0] + .016); self.box(q, (w * 1.15, w * 1.0, .010), np.array(Matrix.Rotation(-.9 * side, 3, 'Z')), 2, (1, 1, 1), bone='Spine2')
    def scabbard(self, col, side=1):
        c, d, r = self.ring(self.trunk, (0, .93, 0), (0, 1, 0)); j = 11 if side > 0 else 33; p = c + d[j] * (r[j] + .035); e = np.array([.05 * side, -.62, -.42]); pts = [p + e * t + np.array([0, -.05 * math.sin(t * 3.1), 0]) for t in np.linspace(-.06, 1, 8)]; self.tube(pts, [.026, .026, .025, .024, .022, .020, .017, .008], 1, col, 7, bone='Pelvis'); u = -e / np.linalg.norm(e)
        self.ball(pts[0], .034, 2, (1, 1, 1), (.6, .6, 1), bone='Pelvis'); self.tube([pts[0] + u * t for t in (0, .05, .10, .13)], [.014, .016, .015, .013], 1, (.10, .06, .04), 7, bone='Pelvis'); self.ball(pts[0] + u * .14, .019, 2, (1, 1, 1), bone='Pelvis')
        g = pts[0]; self.tube([g + u * .005 + np.array([.045 * math.sin(a) * side, 0, 0]) + u * (.065 - .065 * math.cos(a)) for a in np.linspace(0, 3.0, 8)], .006, 2, (1, 1, 1), 5, bone='Pelvis')
    def cuffs(self, y, col, flare=.028, h=.09):
        for s in 'LR':
            bv = self.bvh(f'{s} Thigh', f'{s} Calf', f'{s} Foot'); k = self.B.rest[IX[f'{s} Calf']].translation; f = self.B.rest[IX[f'{s} Foot']].translation; t = (y - f.y) / (k.y - f.y); o = np.array(f.lerp(k, t)); rows = []
            for dy, e in ((-h, .002), (-h * .4, .010), (0, flare), (.004, flare + .004), (-.004, flare - .008), (-h * .5, .000)): c, d, r = self.ring(bv, o + [0, dy, 0], (0, 1, 0), 20, .3); rows.append(c + d * (np.minimum(r, .11) + e)[:, None])
            self.grid(rows, 1, col, 3, 1)
    def brow(self):   # the ring a hat sits on
        h = self.B.v[self.dom == IX['Head']]; self.top = h[:, 1].max(); return self.top
    def hatring(self, y, tilt=.12, n=48): self.brow(); z = self.B.rest[IX['Head']].translation.z + .015; return self.ring(self.head, (0, y, z), (0, 1, tilt), n, .4)
    def tricorn(self, col, trim=(1, 1, 1), drop=.088, spin=0):
        self.brow(); y = self.top - drop; c, d, r = self.hatring(y); n = len(r) - 1; up = np.array([0, 1, .12]); up /= np.linalg.norm(up); rows = []
        for h, k in ((-.012, 1.03), (.03, 1.05), (.075, 1.02), (.105, .90), (.122, .62), (.128, .02)): rows.append(c + up * h + d * (np.maximum(r, .098) * k + .006)[:, None])
        self.grid(rows, 3, col, 2, 1, bone='Head'); rim = []
        for k, t in enumerate((0, .35, .7, 1, 1.0, .7, .3)):
            ring = []
            for i in range(n + 1): a = 2 * math.pi * i / n + spin; f = .5 + .5 * math.cos(3 * a); R = max(r[i], .098) + .006; out = t * (.052 + .075 * f); lift = t ** 1.3 * .105 * (1 - f) + t * .012; ring.append(c + d[i] * (R + out) + up * (lift - .008 - (.006 if k > 3 else 0)))
            rim.append(ring)
        self.grid(rim, 3, col, 3, 1, bone='Head'); self.tube(rim[3], .0055, 2, trim, 5, 1, 12, bone='Head'); b = np.array(rim[3][n // 6 * 5]); return c, up
    def widehat(self, col, band):
        self.brow(); y = self.top - .080; c, d, r = self.hatring(y, .10); n = len(r) - 1; up = np.array([0, 1, .10]); up /= np.linalg.norm(up); R = np.maximum(r, .098); g = lambda h, k, e=.006: c + up * h + d * (R * k + e)[:, None]
        self.grid([g(-.008, 1.03), g(.05, 1.03), g(.095, .95), g(.12, .72), g(.112, .02)], 3, col, 2, 1, bone='Head'); a = np.arange(n + 1) / n * 2 * np.pi; wv = np.sin(a * 2 + .6) * .022 + np.sin(a * 3) * .008; e = lambda t, dh=0: c + d * (R + .006 + t * .115)[:, None] + up * (t * (wv - .012) + dh - .006)[:, None]; self.grid([e(0), e(.5), e(1), e(1, -.006), e(.5, -.007), e(.05, -.006)], 3, col, 3, 1, bone='Head'); self.grid([g(.0, 1.05, .009), g(.032, 1.05, .009)], 1, band, 4, 1, bone='Head')
    def scarf(self, col, tile=4, tail=1, line=.098):
        """A headscarf: the scalp itself lifted off a little, tied at the back."""
        B = self.B; self.brow(); hz = B.rest[IX['Head']].translation.z; f = lambda p: p[:, 1] - (self.top - line) - (p[:, 2] - hz) * .22; m = (self.dom == IX['Head']); s = f(B.v); k = np.array([q == 'head' for q in B.kind])[B.tm]; c, d, r = self.ring(self.head, (0, self.top - line, hz + .01), (0, 1, -.22), 40, .4); n = np.array(Vector((0, 1, -.22)).normalized()); H = line - .004; rows = []
        for j in range(9):
            a = j / 8 * math.pi / 2; h = math.sin(a) * H; rr = r * max(math.cos(a), 0) ** .78 * (1 + .03 * math.sin(a * 2)); dd = d
            rows.append(np.array(c) + n * (h + .006) + dd * (rr + .008 + .0025 * np.sin(np.arange(41) * 1.3 + j))[:, None])
        rows = [rows[0] - n * .010 - d * .010, rows[0] - n * .010] + rows; self.grid(rows, tile, col, 2, 1, bone='Head'); q = np.array(rows[2][20]) + [0, 0, -.012]; self.ball(q, .020, tile, col, (1.1, .9, .8), bone='Head')
        for m, (x, L) in enumerate(((.02, .17), (-.022, .13))): self.strip([q + np.array([x * t * 2, -L * t, -.03 * math.sin(t * 2.6)]) for t in np.linspace(0, 1, 6)], [.012, .024, .03, .032, .03, .016], (1, 0, 0), tile, col, .003, bone='Head' if m else 'Head')
    def patch(self, side=1):
        B = self.B; e = B.tip[('L' if side > 0 else 'R') + 'Eye']; e = np.array(e); c, d, r = self.ring(self.head, e + [-e[0], .012, -.03], (-.45 * side, 1, .05), 44, .4); self.grid([c + d * (r + .003)[:, None] + np.array([0, h, 0]) for h in (-.004, .004)], 1, (.045, .035, .03), 4, 1, bone='Head')
        P = []; 
        for a in np.linspace(0, 1, 4): P.append([e + np.array([math.sin(t) * .024 * a, math.cos(t) * .021 * a + .002, .021 - .012 * a * a + (0 if a < 1 else -.004)]) for t in np.linspace(0, 2 * math.pi, 15)])
        self.grid(P, 1, (.05, .04, .035), 1, 1, bone='Head')
    def earring(self, side=1):
        h = self.B.v[self.dom == IX['Head']]; e = h[np.argmax(h[:, 0] * side - np.abs(h[:, 1] - self.B.tip['LEye'].y + .045) * .8)]; self.tube([e + np.array([.003 * side, -.012 + .012 * math.cos(a), .012 * math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 11)], .0028, 2, (1, 1, 1), 5, bone='Head')
    def bangle(self, s, col=(1, 1, 1)): pass
    def out(self): return (np.concatenate(self.V), np.concatenate(self.T), np.concatenate(self.U), np.concatenate(self.C), np.concatenate(self.S)) if self.V else None

# ---- paint ----
def cloth(I, m, col, s=26, k=1., lo=.35, hi=1.7):
    """Keeps the folds and creases of the photographed cloth and gives it a new colour."""
    l = I @ [.3, .59, .11]; mm = m.astype(np.float32); b = blur(l * mm, s) / np.maximum(blur(mm, s), .02); d = np.clip((l + 6) / (b + 6), lo, hi) ** k; return np.asarray(col, float) * d[..., None] if np.ndim(col) < 3 else col * d[..., None]
def edge(m, px): return ND.binary_dilation(m, iterations=px) & ~m
def paint(name, B):
    N = 1024; I = np.array(B.img['body'].convert('RGB').resize((N, N), 1), np.float32); P, R = B.raster('body', N); X, Y, Z = P[..., 0], P[..., 1], P[..., 2]; O = I.copy(); sat = I.max(-1) - I.min(-1); on = R >= 0; hand = isin(R, 'Hand', 'Finger*'); leg = isin(R, 'Thigh', 'Calf'); foot = isin(R, 'Foot', 'Toe0'); arm = isin(R, 'UpperArm', 'Forearm'); skin = (hand | isin(R, 'Forearm')) & (I[..., 0] > 95) & (I[..., 0] - I[..., 2] > 32) & (I[..., 0] > I[..., 1] + 14); skin = ND.binary_opening(ND.binary_closing(skin, iterations=3), iterations=2); u, v = np.meshgrid(np.arange(N) / N, np.arange(N) / N); n = fbm(P, 9); n2 = fbm(P, 60, 9); kn = B.rest[IX['L Calf']].translation.y; elbow = lambda: None
    def put(m, c): O[m] = np.clip(c, 0, 255)[m]
    def boots(top, col): m = (leg | foot) & (Y < top); put(m, cloth(I, m, col, 30, .8) * (.75 + .5 * n[..., None])); return m
    wr = np.array(B.rest[IX['L Hand']].translation); el = np.array(B.rest[IX['L Forearm']].translation); ax = wr - el; along = ((np.stack([np.abs(X), Y, Z], -1) - el) @ ax) / (ax @ ax); shp = np.array(B.rest[IX['L UpperArm']].translation); ax2 = el - shp; along2 = ((np.stack([np.abs(X), Y, Z], -1) - shp) @ ax2) / (ax2 @ ax2)
    if name == 'gunner': skin = hand & (along > .985)
    if name == 'captain':
        shirt = poly(N, [(298, 315), (330, 300), (368, 315), (380, 370), (352, 425), (352, 530), (316, 530), (314, 425), (296, 370)], 662) & on; tr = ((u < .285) | (u > .715)) & (v < .44) & on; sho = foot & (v > .6); coat = on & ~shirt & ~tr & ~hand & ~skin & ~sho
        put(coat, cloth(I, coat, (88, 24, 25), 22, 1.6) * (.72 + .5 * n[..., None])); put(shirt, cloth(I, shirt, (205, 194, 170), 22, 1.2)); put(tr, cloth(I, tr, (138, 118, 88), 22, 1.4) * (.75 + .45 * n[..., None])); boots(kn + .02, (48, 32, 24)); put(sho, cloth(I, sho, (40, 28, 22), 20, .7)); g = np.array((196, 146, 56)) * (.75 + .5 * n2[..., None])
        lap = edge(shirt, 11) & coat; put(lap, g); cf = coat & isin(R, 'Forearm', 'Hand') & (along > .66); put(cf, cloth(I, cf, (24, 28, 46), 22, 1.4)); put(coat & isin(R, 'Forearm', 'Hand') & (np.abs(along - .67) < .022), g); put(coat & isin(R, 'Forearm', 'Hand') & (np.abs(along - .92) < .015), g); hem = coat & isin(R, 'Thigh', 'Pelvis'); 
        if hem.any(): y0 = np.percentile(Y[hem], 1); put(hem & (np.abs(Y - y0 - .035) < .009), g)
    elif name == 'gunner':
        sh = (isin(R, 'Spine', 'Spine1', 'Spine2', 'Neck', 'Clavicle', 'UpperArm', 'Forearm', 'Pelvis', 'Hand')) & (I[..., 0] > I[..., 2] * 1.35 + 5) & ~skin | (isin(R, 'Spine*', 'Clavicle', 'UpperArm', 'Forearm') & on); fr = isin(R, 'Forearm') & on & (along < .93) & (I[..., 0] > I[..., 1] * 2.1); sh = sh & ~skin & (Y > .93) | fr; blu = blur((I[..., 2] > I[..., 0]).astype(np.float32), 3) > .5; sh &= ~(blu & isin(R, 'Pelvis', 'Thigh', 'Spine')); jean = (leg | isin(R, 'Pelvis', 'Spine')) & ~sh & on; s = np.where(arm | isin(R, 'Hand'), np.where(isin(R, 'UpperArm'), along2 * .30, .30 + along * .27), Y); st = SM(.42, .50, np.abs((s / .062) % 1 - .5) * 2); c = np.array((196, 184, 156)) * st[..., None] + np.array((32, 46, 82)) * (1 - st[..., None]); red = I[..., 0]; mm = sh.astype(np.float32); f = np.clip((blur(red, 2) + 20) / (blur(red * mm, 18) / np.maximum(blur(mm, 18), .02) + 20), .45, 1.5) ** .9; put(sh, c * f[..., None] * (.70 + .5 * n[..., None])); put(jean, cloth(I, jean, (84, 62, 42), 24, 1.1) * (.7 + .55 * n[..., None])); boots(kn - .02, (40, 28, 22)); rd = isin(R, 'Hand', 'Forearm') & ~fr & (along < 1.3) & (I[..., 0] > I[..., 1] * 2.1); put(rd, np.full(I.shape, 1.) * (30, 42, 72))
    elif name == 'mate':
        j = isin(R, 'Spine*', 'Clavicle', 'UpperArm', 'Forearm', 'Neck') & on & ~skin; put(j, I * np.array((1.05, .82, .70)) * (.75 + .4 * n[..., None])); t = leg & (Y > kn - .12) & (I[..., 1] > 42); put(t, cloth(I, t, (62, 52, 50), 22, 1.3) * (.75 + .5 * n[..., None])); pel = isin(R, 'Pelvis', 'Spine') & (Y < 1.02) & ~skin; put(pel, cloth(I, pel, (52, 46, 46), 22, 1.))
    elif name == 'cook':
        dark = (I @ [.3, .59, .11]); tr = ((u < .285) | (u > .72)) & (v < .435) & on; slv = ((u < .29) | (u > .71)) & (v >= .42) & (v < .86) & on & ~skin; light = blur(dark, 2) > 62; shirt = slv | (on & ~tr & light & ~skin & ~hand & (v < .7) & (Y > 1.0)); vest = on & ~tr & ~slv & ~shirt & ~skin & ~hand & ~foot; put(shirt, cloth(I, shirt, (176, 160, 128), 22, 1.4) * (.72 + .5 * n[..., None])); put(vest, cloth(I, vest, (92, 52, 28), 22, 1.4) * (.65 + .6 * n[..., None])); put(tr, cloth(I, tr, (66, 72, 66), 22, 1.6) * (.7 + .5 * n[..., None])); boots(kn - .05, (44, 30, 22)); put(foot, cloth(I, foot, (40, 28, 22), 20, .8))
    elif name == 'trader':
        red = (I[..., 0] > I[..., 1] * 1.7) & ~skin & ~hand; tr = ((u < .30) | (u > .69)) & (v < .435) & on; jk = on & ~tr & ~red & ~skin & ~hand & ~foot; put(jk, cloth(blur(I, 1.2), jk, (38, 62, 50), 20, .75) * (.7 + .55 * n[..., None])); put(red, cloth(I, red, (190, 176, 144), 14, 1.)); put(tr, cloth(I, tr, (92, 70, 50), 22, 1.4) * (.75 + .5 * n[..., None])); boots(kn - .03, (46, 30, 22)); g = np.array((186, 140, 58)) * (.75 + .5 * n2[..., None]); cf = jk & isin(R, 'Forearm') & (np.abs(along - .82) < .02); put(cf, g); put(edge(red & (v < .7) & (u > .4) & (u < .6), 8) & jk, g * .8)
    elif name == 'bosun':
        blue = (I[..., 2] > I[..., 0] + 25) | ((I[..., 0] > I[..., 1] + 45) & ~skin & ~hand & isin(R, 'Spine*', 'Neck')); grey = (I.min(-1) > 78) & (sat < 26) & on & ~foot; tr = ((u < .285) | (u > .72)) & (v < .43) & on; jk = on & ~tr & ~blue & ~grey & ~hand & ~skin & ~foot; put(jk, cloth(I, jk, (78, 58, 40), 24, 1.1) * (.7 + .55 * n[..., None])); put(blue, cloth(I * 0 + I.mean(-1, keepdims=True), blue, (150, 44, 34), 24, .3) * (.8 + .4 * n[..., None])); put(grey, cloth(I, grey, (170, 150, 116), 18, 1.)); put(tr, cloth(I, tr, (108, 92, 66), 22, 1.4) * (.7 + .5 * n[..., None])); boots(kn - .08, (42, 28, 20)); put(foot, cloth(blur(I, 6), foot, (40, 28, 20), 30, .4))
    dirt = SM(.45, .8, fbm(P, 6, 30) + SM(.7, .1, Y) * .28); O *= 1 - (dirt * .34 * ~skin)[..., None]; O[~on] = 0; idx = ND.distance_transform_edt(~on, return_distances=False, return_indices=True); O = O[idx[0], idx[1]]
    # the face: salt, sun and dirt; caps recoloured
    HD = np.array(B.img['head'].convert('RGB').resize((N, N), 1), np.float32); PH, RH = B.raster('head', N); top = B.v[:, 1].max(); eye = B.tip['LEye'].y; fc = (RH >= 0) & (PH[..., 1] > eye - .25) & ~((u < .36) & (v > .58)); nn = fbm(PH, 26, 50); tan = {'captain': (.94, .84, .76), 'gunner': (.96, .86, .78), 'mate': (.96, .87, .80), 'cook': (.90, .78, .70), 'trader': (.94, .84, .76), 'bosun': (.92, .88, .84)}[name]; HD[fc] = (HD * np.array(tan) * (.86 + .24 * nn[..., None]))[fc]
    if name == 'gunner': cap = (RH >= 0) & (v < .36) & (HD.max(-1) - HD.min(-1) < 26) & (PH[..., 1] > eye - .035); HD[cap] = (cloth(HD, cap, (92, 26, 24), 20, 1.2))[cap]
    if name == 'mate': hr = (v < .42) & (HD[..., 0] > HD[..., 2] * 1.35) & (HD[..., 0] - HD[..., 2] > 55) & ((np.abs(PH[..., 0]) > .066) | (PH[..., 1] > eye + .06)); hr = blur(hr.astype(np.float32), 3)[..., None]; HD = HD * (1 - hr) + np.clip(HD * np.array((.50, .28, .17)), 0, 255) * hr
    A = np.zeros((H, W, 4), np.uint8); A[:1024, :1024, :3] = np.clip(O, 0, 255); A[:1024, 1024:, :3] = np.clip(HD, 0, 255); A[1024:, :1024, :3] = (TILE * 255).astype(np.uint8); A[..., 3] = 255
    if B.img.get('opacity'):
        o = np.array(B.img['opacity'].convert('RGBA').resize((512, 512), 1)); c = o[..., :3].astype(np.float32); 
        if name == 'mate': c *= np.array((.50, .28, .17))
        if name == 'bosun': c = np.minimum(c, 200) * .34
        ix = ND.distance_transform_edt(o[..., 3] < 150, return_distances=False, return_indices=True); c = c[ix[0], ix[1]]; A[1024:, 1024:1536, :3] = c; A[1024:, 1024:1536, 3] = o[..., 3]
    NM = Image.new('RGB', (W, H), (128, 128, 255)); NM.paste(B.nrm['body'].resize((1024, 1024), 1), (0, 0)); NM.paste(B.nrm['head'].resize((1024, 1024), 1), (1024, 0)); return A, NM.resize((W // 2, H // 2), 1)

def dress(name, B):
    w = Wear(B); r = B.rest; hip = r[IX['L Thigh']].translation.y
    if name == 'captain': w.tricorn((.045, .040, .050)); w.belt(hip + .115, (.13, .075, .045)); w.baldric((.17, .095, .055), 1); w.scabbard((.10, .055, .035), 1); w.cuffs(r[IX['L Calf']].translation.y + .01, (.14, .085, .055))
    if name == 'gunner': w.sash(hip + .10, (.40, .10, .07), 1); w.baldric((.16, .09, .05), -1); w.scarf((.30, .055, .045)); w.earring(1); w.cuffs(r[IX['L Calf']].translation.y - .03, (.11, .07, .05), .02, .07)
    if name == 'mate': w.sash(hip + .085, (.10, .21, .22), -1); w.baldric((.10, .06, .04), 1); w.scabbard((.08, .05, .035), 1); w.scarf((.09, .19, .20)); w.earring(1); w.earring(-1)
    if name == 'cook': w.sash(hip + .085, (.55, .38, .12), -1); w.patch(1); w.earring(-1); w.belt(hip + .15, (.10, .06, .04)); w.cuffs(r[IX['L Calf']].translation.y - .06, (.12, .075, .05), .018, .06)
    if name == 'trader': w.widehat((.10, .065, .04), (.45, .10, .06)); w.belt(hip + .11, (.12, .07, .04)); w.cuffs(r[IX['L Calf']].translation.y - .03, (.12, .075, .05), .02, .07)
    if name == 'bosun': w.sash(hip + .09, (.34, .09, .06), 1); w.baldric((.13, .075, .045), -1); w.scabbard((.10, .06, .04), -1); w.scarf((.42, .27, .08)); w.earring(1)
    return w.out()

# ---- packing ----
BIN = bytearray(); META = {'bones': KEEP, 'par': [IX[PAR[b]] if PAR[b] else -1 for b in KEEP], 'who': {}, 'clips': {}, 'geo': {}}
def blob(a): 
    while len(BIN) % 4: BIN.append(0)
    o = len(BIN); BIN.extend(np.ascontiguousarray(a).tobytes()); return o
def pack(name, V, NR, UV, C, SW, T):
    """V, NR, UV, C, SW are per corner; welds and quantises."""
    k4 = np.argsort(-SW, 1)[:, :4]; ww = np.take_along_axis(SW, k4, 1); ww /= ww.sum(1, keepdims=True); wq = np.round(ww * 255).astype(int); wq[:, 0] += 255 - wq.sum(1); lo = V.min(0); sc = float((V.max(0) - lo).max()); q = np.round((V - lo) / sc * 65535).astype(np.uint16); nq = np.round(np.clip(NR, -1, 1) * 127).astype(np.int8); uq = np.round(np.clip(UV, 0, 1) * 65535).astype(np.uint16); cq = np.round(np.clip(C, 0, 1) ** .5 * 255).astype(np.uint8)
    rows = np.concatenate([q.astype(int), nq, uq, cq, k4, wq], 1); u, inv = np.unique(rows, axis=0, return_inverse=True); t = inv.reshape(-1)[T]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    # order vertices by first use
    first = np.full(len(u), 1 << 30); np.minimum.at(first, t.ravel(), np.arange(t.size)); o = np.argsort(first); rk = np.empty(len(u), int); rk[o] = np.arange(len(u)); u = u[o]; t = rk[t]; n = len(u); z = np.zeros((n, 1), int)
    META['geo'][name] = {'n': n, 'i': len(t) * 3, 'lo': [round(float(x), 5) for x in lo], 'sc': sc, 'p': blob(np.concatenate([u[:, :3], z + 65535], 1).astype(np.uint16)), 'nr': blob(np.concatenate([u[:, 3:6], z], 1).astype(np.int8)), 'uv': blob(u[:, 6:8].astype(np.uint16)), 'c': blob(np.concatenate([u[:, 8:11], z + 255], 1).astype(np.uint8)), 'sk': blob(u[:, 11:15].astype(np.uint8)), 'sw': blob(u[:, 15:19].astype(np.uint8)), 'ix': blob(t.astype(np.uint16))}; print('  ', name, n, 'verts', len(t), 'tris')
def fnorm(V, T):
    n = np.zeros_like(V); f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); [np.add.at(n, T[:, i], f) for i in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
def thin(V, T, corner, ratio):
    """Fewer triangles for further away; corner data follows by nearest match."""
    me = bpy.data.meshes.new('d'); me.from_pydata([tuple(v) for v in V], [], [tuple(map(int, t)) for t in T]); ul = me.uv_layers.new(); ul.data.foreach_set('uv', corner['UV'].astype(np.float32).ravel()); a = me.attributes.new('id', 'FLOAT', 'POINT'); ob = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d'); me = ob.data; me.calc_loop_triangles(); v = np.array([q.co[:] for q in me.vertices]); t = np.array([q.vertices[:] for q in me.loop_triangles]); l = np.array([q.loops[:] for q in me.loop_triangles]); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)[l]; bpy.data.objects.remove(ob); return v, t, uv
def person(name, src):
    print(name, src); B = Body(src); A, NM = paint(name, B); k = np.array([{'body': 0, 'head': 1, 'opacity': 2}[q] for q in B.kind])[B.tm]; uv = B.uv % 1.00001; uv = np.stack([uv[..., 0], 1 - uv[..., 1]], -1); S = np.array([[1024 / W, 1024 / H], [1024 / W, 1024 / H], [512 / W, 512 / H]]); D = np.array([[0, 0], [1024 / W, 0], [1024 / W, 1024 / H]]); uv = uv * S[k][:, None] + D[k][:, None]
    keep = np.ones(len(B.t), bool)
    if name == 'captain': q = B.uv.mean(1) % 1; q[:, 1] = 1 - q[:, 1]; keep &= ~((k == 0) & (q[:, 0] > .42) & (q[:, 0] < .62) & (q[:, 1] > .875) & (B.v[B.t].mean(1)[:, 1] > .5)); c = B.v[B.t].mean(1); hh = c[:, 1] > B.v[:, 1].max() - .075; keep &= ~hh | (k == 1)
    if name in ('gunner', 'mate'): pass
    if name == 'mate': c = B.v[B.t].mean(1); q = B.uv.mean(1) % 1; keep &= ~((k == 1) & (q[:, 0] > .64) & (q[:, 1] < .40)); keep &= ~((k == 2) & (c[:, 1] > B.v[:, 1].max() - .09))
    if name == 'bosun': keep &= k != 2
    ti = B.t[keep]; V = B.v; L = [V[ti].reshape(-1, 3), B.nr[keep].reshape(-1, 3), uv[keep].reshape(-1, 2), np.ones((len(ti) * 3, 3)), B.w[ti].reshape(-1, len(KEEP))]; o = dress(name, B)
    if o: v, t, u, c, w = o; n = fnorm(v, t); L = [np.concatenate(x) for x in zip(L, [v[t].reshape(-1, 3), n[t].reshape(-1, 3), u.reshape(-1, 2), c[t].reshape(-1, 3), w[t].reshape(-1, len(KEEP))])]
    pack(name, *L, np.arange(len(L[0])).reshape(-1, 3)); V2 = np.concatenate([V] + ([v] if o else [])); T2 = np.concatenate([ti] + ([t + len(V)] if o else [])); W2 = np.concatenate([B.w] + ([w] if o else [])); C2 = np.concatenate([np.ones_like(V)] + ([c] if o else [])); UV2 = np.concatenate([uv[keep]] + ([u] if o else []))
    tv, tt, tu = thin(V2, T2, {'UV': UV2}, 2200 / len(T2)); i = cKDTree(V2).query(tv)[1]; n = fnorm(tv, tt); pack(name + '_far', tv[tt].reshape(-1, 3), n[tt].reshape(-1, 3), tu.reshape(-1, 2), C2[i][tt].reshape(-1, 3), W2[i][tt].reshape(-1, len(KEEP)), np.arange(tt.size).reshape(-1, 3))
    Image.fromarray(A).save(f'{OUT}/ppl_{name}.webp', quality=86, method=6, exact=True); NM.save(f'{OUT}/ppl_{name}_n.webp', quality=84, method=6); META['who'][name] = {'rest': rest(B), 'h': round(float(V[:, 1].max()), 3)}; return B
def rest(B):
    out = []
    for i, b in enumerate(KEEP): m = B.rest[i] if not PAR[b] else B.rest[IX[PAR[b]]].inverted() @ B.rest[i]; l, r, s = m.decompose(); out.append([round(v, 5) for v in (*l, r.x, r.y, r.z, r.w)])
    return out

# ---- moves ----
def clip(name, f, fps=15, still=True, a=None, b=None, loop=True):
    p = glob.glob(f'{RB}/Animations/*{"static" if still else "xy"}/{f}.max.fbx')[0]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p); o = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); sc = bpy.context.scene; r = [x.frame_range[:] for x in bpy.data.actions]; n0 = min(x[0] for x in r) if a is None else a; n1 = max(x[1] for x in r) if b is None else b; F = max(2, round((n1 - n0) / 30 * fps)); Q, Pz = [], []
    for k in range(F + 1):
        t = n0 + (n1 - n0) * k / F; sc.frame_set(int(t), subframe=t % 1); Wm = G @ o.matrix_world; M = {b_: norm(Wm @ o.pose.bones['Bip01 ' + b_].matrix) for b_ in KEEP}; Q.append([(M[b_] if not PAR[b_] else M[PAR[b_]].inverted() @ M[b_]).to_quaternion() for b_ in KEEP]); Pz.append(M['Pelvis'].translation.copy())
    Pz = np.array(Pz); d = (Pz[-1] - Pz[0]); d[1] = 0; dist = float(np.linalg.norm(d)); Pz = Pz - np.linspace(0, 1, F + 1)[:, None] * d; Pz[:, [0, 2]] -= Pz[:, [0, 2]].mean(0) if dist > .3 else 0
    A = np.array([[[q.x, q.y, q.z, q.w] for q in r_] for r_ in Q])
    if loop:   # ease the end back into the start
        m = min(F // 3, 6 if dist > .3 else 12)
        for k in range(m + 1):
            w = k / m * (.5 if False else 1); j = F - m + k; s = np.sign((A[j] * A[0]).sum(-1, keepdims=True)); s[s == 0] = 1; A[j] = A[j] * (1 - w) + A[0] * s * w; A[j] /= np.linalg.norm(A[j], axis=-1, keepdims=True); Pz[j] = Pz[j] * (1 - w) + Pz[0] * w
    for k in range(1, F + 1): s = np.sign((A[k] * A[k - 1]).sum(-1, keepdims=True)); s[s == 0] = 1; A[k] *= s
    META['clips'][name] = {'n': F, 'fps': fps, 'd': round(dist, 3), 'q': blob(np.round(A * 32767).astype(np.int16)), 'p': blob(Pz.astype(np.float32))}; print('  clip', name, F, round(dist, 2), len(BIN) >> 10, 'KB')

# ---- the drowned: real bones on the same joints ----
def drowned(B):
    d = json.load(open(f'{HA}/atlas.json')); buf = [open(f'{HA}/body-{i}.bin', 'rb').read() for i in range(len(d['chunks']))]; P = {}
    for p in d['parts']:
        if p['system'] != 'skeletal': continue
        n = p['name'].lower()
        if any(k in n for k in ('gingiva', 'fibularis', 'tibialis', 'iliotibial', 'subscap', 'levator', 'cartilage', 'hyoid', 'sesamoid', 'ethmoid', 'vomer', 'palatine')) and 'costal' not in n: continue
        b = buf[p['chunk']]; P[n] = (np.frombuffer(b, np.float32, p['vertexCount'] * 3, p['positions']).reshape(-1, 3).astype(float), np.frombuffer(b, np.uint32, p['indexCount'], p['indices']).reshape(-1, 3))
    J = {k: np.array(v) for k, v in B.tip.items()}; parts = []
    def seg(names, bone, a0, a1, b0, b1, roll=None, wide=1.):
        """Move bones so the line a0-a1 lands on b0-b1; roll is a pair of side directions."""
        a0, a1, b0, b1 = [np.asarray(x, float) for x in (a0, a1, b0, b1)]; u = a1 - a0; v = b1 - b0; s = np.linalg.norm(v) / np.linalg.norm(u); u /= np.linalg.norm(u); v /= np.linalg.norm(v)
        if roll: fr = lambda x, r: (lambda z: np.stack([x, z, np.cross(x, z)], 1))((lambda q: q / np.linalg.norm(q))(np.asarray(r[0]) - x * np.dot(r[0], x))) ; R = fr(v, (roll[1],)) @ fr(u, (roll[0],)).T
        else: R = np.array(Vector(u).rotation_difference(Vector(v)).to_matrix())
        for n in names: X = P[n][0] - a0; al = X @ u; X = (X - np.outer(al, u)) * wide + np.outer(al, u) * s; parts.append((bone, X @ R.T + b0, P[n][1]))
    ends = lambda n, ax=1: (lambda v: (v[v[:, ax] > np.percentile(v[:, ax], 94)].mean(0), v[v[:, ax] < np.percentile(v[:, ax], 6)].mean(0)))(P[n][0])
    # trunk and head: one stretch to the rig's hips, chest and skull
    hipS = np.mean([ends(f'{s} femur')[0] for s in ('left', 'right')], 0); y0, y1 = .875, 1.40; Jh = (J['L Thigh'] + J['R Thigh']) / 2; sh = (J['L UpperArm'] + J['R UpperArm']) / 2; k = (sh[1] - Jh[1]) / (y1 - y0); zz = lambda y: np.interp(y, [y0, 1.15, y1], [Jh[2] + .045, J['Spine1'][2] + .045, J['Spine2'][2] + .045]); trunk = lambda X: np.stack([X[:, 0] * 1.06, Jh[1] + (X[:, 1] - y0) * k, X[:, 2] * 1.04 + zz(X[:, 1])], 1)
    for n, (X, t) in P.items():
        if any(q in n for q in ('rib', 'vertebra', 'intervertebral', 'sternum', 'manubrium', 'xiphoid', 'sacrum', 'hip bone', 'clavicle', 'scapula', 'costal', 'axis', 'atlas')):
            c = X.mean(0); b = 'Pelvis' if 'hip bone' in n or 'sacrum' in n else 'Spine' if 'lumbar' in n else 'Spine2' if any(q in n for q in ('rib', 'costal', 'sternum', 'manub', 'xiph', 'clav', 'scap')) or c[1] > 1.30 and c[1] < 1.44 else 'Neck' if c[1] >= 1.44 else 'Spine1'; parts.append((b, trunk(X), t))
    eyeS = np.array([0, 1.592, .055]); eyeD = (J['LEye'] + J['REye']) / 2 
    for n, (X, t) in P.items():
        if any(q in n for q in ('frontal', 'maxilla', 'nasal', 'parietal', 'temporal', 'zygomatic', 'mandible', 'occipital', 'sphenoid', 'tooth')): Y = (X - eyeS) * 1.04; jaw = 'mandible' in n or 'lower' in n; Y[:, 1] -= .010 * jaw; parts.append(('Head', Y + eyeD - [0, 0, .012], t))
    for s, S, sg in (('left', 'L', 1), ('right', 'R', -1)):
        a, b = ends(f'{s} humerus'); seg([f'{s} humerus'], f'{S} UpperArm', a, b, J[f'{S} UpperArm'], J[f'{S} Forearm']); a, b = ends(f'{s} ulna'); r0, r1 = ends(f'{s} radius'); seg([f'{s} radius', f'{s} ulna'], f'{S} Forearm', (a + r0) / 2, (b + r1) / 2, J[f'{S} Forearm'], J[f'{S} Hand']); a, b = ends(f'{s} femur'); seg([f'{s} femur'], f'{S} Thigh', a, b, J[f'{S} Thigh'], J[f'{S} Calf']); a, b = ends(f'{s} tibia'); seg([f'{s} tibia', f'{s} fibula', f'{s} patella'], f'{S} Calf', a + [0, .01, 0], b, J[f'{S} Calf'], J[f'{S} Foot'])
        an = ends(f'{s} tibia')[1]; ft = J[f'{S} Foot']; ys = ft[1] / an[1]
        for n, (X, t) in P.items():
            if s in n and any(q in n for q in ('calcaneus', 'cuboid', 'cuneiform', 'talus', 'navicular', 'metatars', 'toe')): Y = (X - an) * [1.05, ys, 1.05] + ft; parts.append((f'{S} Toe0' if 'toe' in n else f'{S} Foot', Y, t))
        wr = np.mean([P[f'{s} {n}'][0].mean(0) for n in ('lunate', 'scaphoid')], 0) + [0, .012, 0]; kS = P[f'proximal phalanx of {s} middle finger'][0]; kS = ends(f'proximal phalanx of {s} middle finger')[0]; iS, lS = ends(f'proximal phalanx of {s} index finger')[0], ends(f'proximal phalanx of {s} little finger')[0]; roll = (iS - lS, J[f'{S} Finger1'] - J[f'{S} Finger4']); hand = [n for n in P if s in n and any(q in n for q in ('metacarp', 'capitate', 'hamate', 'lunate', 'pisiform', 'scaphoid', 'trapez', 'triquetral')) and 'first' not in n]; seg(hand, f'{S} Hand', wr, kS, J[f'{S} Hand'], J[f'{S} Finger2'], roll, 1.0)
        for f, nm in enumerate(('thumb', 'index finger', 'middle finger', 'ring finger', 'little finger')):
            j0, j1, j2 = [J[f'{S} Finger{f}{q}'] for q in ('', '1', '2')]; j3 = j2 + (j2 - j1) * .85; ph = [f'proximal phalanx of {s} {nm}', f'middle phalanx of {s} {nm}', f'distal phalanx of {s} {nm}']
            if f == 0: a, b = ends(f'{s} first metacarpal bone'); seg([f'{s} first metacarpal bone'], f'{S} Finger0', a, b, j0, j1); ph = [ph[0], ph[2]]; js = [(j1, j2, '1'), (j2, j3, '1')]
            else: js = [(j0, j1, ''), (j1, j2, '1'), (j2, j3, '1')]
            for n, (p, q, e) in zip(ph, js): a, b = ends(n); seg([n], f'{S} Finger{f}{e}', a, b, p, q)
    V, T, Wt = [], [], []; n = 0
    for b, v, t in parts:
        bm = Vector; v = np.asarray(v); q = cKDTree(v); v2, t2, _ = thin(v, t, {'UV': np.zeros((len(t), 3, 2))}, min(1, max(12, len(t) * (.013 if len(t) > 1500 else .036 if len(t) > 400 else .06)) / len(t))); V.append(v2); T.append(t2 + n); w = np.zeros((len(v2), len(KEEP))); w[:, IX[b]] = 1; Wt.append(w); n += len(v2)
    return np.concatenate(V), np.concatenate(T), np.concatenate(Wt)
def bones(B, kinds):
    v, t, w = drowned(B); n = fnorm(v, t); L0 = [v[t].reshape(-1, 3), n[t].reshape(-1, 3), np.zeros((t.size, 2)), None, w[t].reshape(-1, len(KEEP))]; nz = fbm(v, 14, 70); c0 = np.stack([.78 + .1 * nz, .70 + .1 * nz, .52 + .08 * nz], 1) * (.45 + .75 * nz[:, None]); L0[3] = c0[t].reshape(-1, 3); print('  bones', len(t)); META['who']['bones'] = {'rest': rest(B), 'h': 1.82}; L0[2][:] = tuv(1, *(np.stack([v[:, 0] * 3 + v[:, 2] * 2, v[:, 1] * 3 + v[:, 2]]) % 1))[t].reshape(-1, 2); return L0
if __name__ == '__main__':
    only = None; WHO = {'captain': 'Medical_Male_01', 'gunner': 'Delivery_Male_01', 'mate': 'Female_Adult_04', 'cook': 'Business_Male_04', 'trader': 'Male_Adult_03', 'bosun': 'Male_Adult_04'}; Bs = {n: person(n, s) for n, s in WHO.items()}
    B = Bs['captain']; L0 = bones(B, 0); coat = lambda who, b, yl: None
    def rags(who, names, y0, y1, col, hat):
        C = Bs[who]; k = np.array([q == 'body' for q in C.kind])[C.tm]; dom = C.w.argmax(1); ok = isin(dom, *names); c = C.v[C.t].mean(1); m = k & ok[C.t].all(1) & (c[:, 1] > y0) & (c[:, 1] < y1); t = C.t[m]; uv = C.uv[m] % 1.00001; uv = np.stack([uv[..., 0] * 1024 / W, (1 - uv[..., 1]) * 1024 / H], -1); return [C.v[t].reshape(-1, 3), C.nr[m].reshape(-1, 3), uv.reshape(-1, 2), np.broadcast_to(col, (len(t) * 3, 3)), C.w[t].reshape(-1, len(KEEP))]
    looks = {'bones0': [('captain', ['Pelvis', 'Spine', 'Spine1', 'Spine2', 'Clavicle', 'UpperArm', 'Thigh', 'Neck'], .55, 1.55, (.5, .5, .5), 0)], 'bones1': [('gunner', ['Pelvis', 'Thigh', 'Calf', 'Spine'], .42, 1.06, (.6, .6, .55), 0)], 'bones2': [('cook', ['Pelvis', 'Spine', 'Spine1', 'Spine2', 'Clavicle'], 1.0, 1.6, (.6, .6, .6), 0), ('cook', ['Pelvis', 'Thigh', 'Calf'], .5, 1.05, (.5, .5, .5), 0)]}
    for n, l in looks.items():
        Ls = [L0]
        for a in l:
            q = rags(*a); q[2] = q[2].copy(); Ls.append(q)
        w = Wear(Bs[l[0][0]]); 
        eg = (np.array(Bs['captain'].tip['LEye']), np.array(Bs['captain'].tip['REye'])); [w.ball(e + [0, .004, -.004], .0095, 7, (.10, 1, .50), n=6, bone='Head') for e in eg]
        if n == 'bones0': w.tricorn((.03, .03, .035), (.6, .5, .3), .062); w.baldric((.10, .07, .05), 1)
        if n == 'bones1': h_ = w.B; w2 = Wear(Bs['captain']); w2.scarf((.30, .05, .045), 0, 1, .092); w.V += [v - np.array([0, .038, 0]) for v in w2.V]; w.T += [t + w.n for t in w2.T]; w.U += w2.U; w.C += w2.C; w.S += w2.S; w.n += w2.n; w.sash(1.0, (.28, .07, .05), 1)
        if n == 'bones2': w.belt(1.0, (.09, .06, .04)); w.patch(1)
        v, t, u, c, ww = w.out(); nn = fnorm(v, t); Ls.append([v[t].reshape(-1, 3), nn[t].reshape(-1, 3), u.reshape(-1, 2), c[t].reshape(-1, 3), ww[t].reshape(-1, len(KEEP))]); L = [np.concatenate(x) for x in zip(*Ls)]; nb = len(L0[0]); mk = np.zeros(len(L[0])); mk[nb:len(L[0]) - t.size] = 1; L[2] = L[2]; pack(n, *L, np.arange(len(L[0])).reshape(-1, 3)); META['geo'][n]['img'] = l[0][0]
        k = np.round(L[0] * 1e4).astype(int); _, first, inv = np.unique(np.concatenate([k, np.round(L[3] * 40).astype(int)], 1), axis=0, return_index=True, return_inverse=True); fv, ft = L[0][first], inv.reshape(-1).reshape(-1, 3); so = np.sort(ft, 1); ok = (so[:, 0] != so[:, 1]) & (so[:, 1] != so[:, 2]); uq = np.zeros(len(ft), bool); uq[np.unique(so, axis=0, return_index=True)[1]] = True; ok &= uq; ft = ft[ok]; tv, tt, tu = thin(fv, ft, {'UV': L[2].reshape(-1, 3, 2)[ok]}, 2600 / len(ft)); i = cKDTree(fv).query(tv)[1]; fn = fnorm(tv, tt); pack(n + '_far', tv[tt].reshape(-1, 3), fn[tt].reshape(-1, 3), tu.reshape(-1, 2), L[3][first][i][tt].reshape(-1, 3), L[4][first][i][tt].reshape(-1, len(KEEP)), np.arange(tt.size).reshape(-1, 3)); META['geo'][n + '_far']['img'] = l[0][0]
    clip('idle', 'm_idle_breathe_01'); clip('look', 'm_idle_look_around_01'); clip('walk', 'm_walk_neutral', 20, False); clip('run', 'm_run_neutral', 24, False); clip('sit', 'm_sit_chair_idle_relaxed_01', 8, a=1, b=420); clip('drink', 'm_drink_drinking', 10, a=1, b=520); clip('talk', 'm_gestic_talk_relaxed_01', 12, a=1, b=420); clip('laugh', 'm_gestic_laugh_loud', 12, a=1, b=300); clip('work', 'm_work_table', 10)
    open(f'{OUT}/people.bin', 'wb').write(BIN); json.dump(META, open(f'{OUT}/people.json', 'w'), separators=(',', ':')); print('bin', len(BIN) >> 10, 'KB')
