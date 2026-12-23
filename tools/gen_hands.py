"""Your own two arms: the MakeHuman body (CC0) cut down to its arms, given weathered skin, and dressed in two kinds of sleeve.
usage: ~/bl/bin/python gen_hands.py <mpfb2 clone> <young_lightskinned_male_diffuse.png> <out dir>
writes hands.json, hands_a.webp (colour; alpha: gloss on the hand, ink on the forearm) and hands_n.webp"""
import sys, json, gzip, base64, numpy as np, bpy, bmesh
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MP, SKIN, OUT = sys.argv[1:4]; D = MP + '/src/mpfb/data/'; rng = np.random.default_rng(7)
nrm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

# ---------- the body, grown into a strong man ----------
V, VT, F, FT, G, grp = [], [], [], [], [], ''
for l in open(D + '3dobjs/base.obj'):
    s = l.split()
    if not s: continue
    if s[0] == 'v': V.append([float(x) for x in s[1:4]])
    elif s[0] == 'vt': VT.append([float(x) for x in s[1:3]])
    elif s[0] == 'g': grp = s[1]
    elif s[0] == 'f': a = [p.split('/') for p in s[1:]]; F.append([int(p[0]) - 1 for p in a]); FT.append([int(p[1]) - 1 for p in a]); G.append(grp)
V = np.array(V); VT = np.array(VT)
def morph(n, w):
    for l in gzip.open(f'{D}targets/{n}.target.gz', 'rt'):
        s = l.split()
        if len(s) == 4 and s[0][0] != '#': V[int(s[0])] += w * np.array([float(x) for x in s[1:]])
U = 'macrodetails/universal-male-'
for n, w in (('macrodetails/caucasian-male-young', .7), ('macrodetails/caucasian-male-old', .3), (U + 'young-averagemuscle-averageweight', .30), (U + 'young-maxmuscle-averageweight', .55), (U + 'old-averagemuscle-averageweight', .15), ('hands/l-hand-fingers-diameter-incr', .30)): morph(n, w)
V *= .1; J = {}
for f, g in zip(F, G):
    if g.startswith('joint-l-') or g.startswith('joint-r-'): J.setdefault(g[6:], set()).update(f)
J = {k: V[list(v)].mean(0) for k, v in J.items()}
W = json.load(open(D + 'rigs/standard/weights.default.json'))['weights']
sh, el, wr = J['l-shoulder'], J['l-elbow'], J['l-hand']; fj = [[J[f'l-finger-{f + 1}-{k + 1}'] for k in range(4)] for f in range(5)]

# ---------- bones: X runs along the bone, Y is the way it curls, Z = X x Y ----------
X = nrm(fj[2][0] - wr); T = fj[1][0] - fj[4][0]; T = nrm(T - X * (T @ X))           # toward the thumb
Y = np.cross(X, T); mid = np.mean([fj[k][0] for k in range(1, 5)], 0); Y = Y if Y @ (fj[0][3] - mid) > 0 else -Y
def frame(o, x, y): x = nrm(x); y = nrm(y - x * (y @ x)); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, np.cross(x, y), o; return m
NAIL = np.asarray(Image.open(D + 'textures/mpfb_fingernails.jpg').convert('L')).astype(float) / 255
NAMES = ['UpperArm', 'Forearm', 'Twist', 'Hand'] + [f'F{f}{k}' for f in range(5) for k in range(3)]; PAR = [-1, 0, 1, 1] + [3 if k == 0 else 4 + f * 3 + k - 1 for f in range(5) for k in range(3)]
VN = np.zeros_like(V)
for f in F:
    n = np.cross(V[f[2]] - V[f[0]], V[f[3 % len(f)]] - V[f[1]]); VN[f] += n
VN = nrm(VN); vuv = {}
for f, t in zip(F, FT):
    for a, b in zip(f, t): vuv[a] = VT[b]
def nail(v): u = vuv.get(v); return 0 if u is None else NAIL[min(int((1 - u[1]) * NAIL.shape[0]), NAIL.shape[0] - 1), min(int(u[0] * NAIL.shape[1]), NAIL.shape[1] - 1)]
R = [frame(sh, el - sh, Y), frame(el, wr - el, Y), frame(el, wr - el, Y), frame(wr, X, Y)]
for f in range(5):
    tip = [i for i, w in W[f'finger{f + 1}-3.L'] if w > .5]; pick = [i for i in tip if nail(i) > .5]; n = nrm(VN[pick].mean(0)) if len(pick) > 3 else -Y; print('finger', f, 'nail', len(pick), 'len', [round(float(np.linalg.norm(fj[f][k + 1] - fj[f][k])) * 1000) for k in range(3)])
    for k in range(3): R.append(frame(fj[f][k], fj[f][k + 1] - fj[f][k], -n if f == 0 else (-n * .5 * k + Y * (2 - .5 * k * 1.)) if k < 2 else -n))
R = np.array(R); print('hand', round(np.linalg.norm(fj[2][3] - wr) * 1000), 'fore', round(np.linalg.norm(wr - el) * 1000), 'upper', round(np.linalg.norm(el - sh) * 1000))
MAP = {'upperarm01.L': 0, 'upperarm02.L': 0, 'lowerarm01.L': 1, 'lowerarm02.L': 2, 'wrist.L': 3, **{f'metacarpal{k}.L': 3 for k in range(1, 5)}, **{f'finger{f + 1}-{k + 1}.L': 4 + f * 3 + k for f in range(5) for k in range(3)}}
Wv = np.zeros((len(V), 19))
for k, l in W.items():
    if k in MAP:
        for i, w in l: Wv[i, MAP[k]] += w

# ---------- the skin, one step finer ----------
keep = [i for i, (f, g) in enumerate(zip(F, G)) if g == 'body' and Wv[f][:, 1:].sum(1).min() > .55]
ids = sorted({v for i in keep for v in F[i]}); re = {v: k for k, v in enumerate(ids)}; me = bpy.data.meshes.new('skin'); me.from_pydata([V[i] for i in ids], [], [[re[v] for v in F[i]] for i in keep]); uvl = me.uv_layers.new(name='uv')
for p, i in zip(me.polygons, keep):
    for l, t in zip(p.loop_indices, FT[i]): uvl.data[l].uv = VT[t]
ob = bpy.data.objects.new('skin', me); bpy.context.collection.objects.link(ob)
for b in range(19): g = ob.vertex_groups.new(name=str(b)); [g.add([k], float(Wv[v, b]), 'REPLACE') for k, v in enumerate(ids) if Wv[v, b] > .002]
m = ob.modifiers.new('s', 'SUBSURF'); m.levels = 1; bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='s'); me = ob.data
def arrays(ob):
    me = ob.data; me.calc_loop_triangles(); nl = len(me.loops); P = np.array([v.co[:] for v in me.vertices]); vi = np.empty(nl, int); me.loops.foreach_get('vertex_index', vi); uv = np.empty(nl * 2); me.uv_layers[0].data.foreach_get('uv', uv); T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('loops', T); N = np.array([v.normal[:] for v in me.vertices]); w = np.zeros((len(P), 19))
    for v in me.vertices:
        for g in v.groups: w[v.index, int(ob.vertex_groups[g.group].name)] = g.weight
    return P, N, w, vi, uv.reshape(-1, 2), T.reshape(-1, 3)
P, N, WW, vi, uv, TT = arrays(ob); hand_uv = uv[:, 1] < .5; print('skin verts', len(P), 'tris', len(TT))

# ---------- pictures ----------
S = Image.open(SKIN).convert('RGB'); SW = S.size[0]; AW, AH, HW = 2048, 1280, 1264; boxes = {}
for k, sel, (x0, y0, x1, y1) in (('hand', hand_uv, (0, 0, HW, AH)), ('fore', ~hand_uv, (HW, 0, AW, AH))): lo, hi = uv[sel].min(0) - .006, uv[sel].max(0) + .006; boxes[k] = (lo, hi, x0, y0, x1, y1)
at = np.zeros_like(uv); img = np.zeros((AH, AW, 3), np.float32); nailm = np.zeros((AH, AW), np.float32); NI = Image.fromarray((NAIL * 255).astype(np.uint8))
for k, sel in (('hand', hand_uv), ('fore', ~hand_uv)):
    lo, hi, x0, y0, x1, y1 = boxes[k]; q = (uv[sel] - lo) / (hi - lo); at[sel] = np.c_[(x0 + q[:, 0] * (x1 - x0)) / AW, (y0 + (1 - q[:, 1]) * (y1 - y0)) / AH]
    for src, im in ((S, img), (NI, nailm)): z = src.size[0]; im[y0:y1, x0:x1] = np.asarray(src.crop((int(lo[0] * z), int((1 - hi[1]) * z), int(hi[0] * z), int((1 - lo[1]) * z))).resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(np.float32) / 255
# where on the arm every pixel is
pos = np.zeros((AH, AW, 3), np.float32); nor = np.zeros((AH, AW, 3), np.float32); bone = np.zeros((AH, AW), np.int16) - 1; BW = WW.argmax(1)
for t in TT:
    a = at[t] * (AW, AH); lo = np.maximum(np.floor(a.min(0) - 2), 0).astype(int); hi = np.minimum(np.ceil(a.max(0) + 3), (AW, AH)).astype(int); d = (a[1, 0] - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (a[1, 1] - a[0, 1])
    if abs(d) < 1e-6: continue
    y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; u = ((x - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (y - a[0, 1])) / d; v = ((a[1, 0] - a[0, 0]) * (y - a[0, 1]) - (x - a[0, 0]) * (a[1, 1] - a[0, 1])) / d; e = 2.2 / max(np.sqrt(abs(d)), 1); ok = (u > -e) & (v > -e) & (u + v < 1 + e); ii = (u >= 0) & (v >= 0) & (u + v <= 1)
    sl = (slice(lo[1], hi[1]), slice(lo[0], hi[0])); put = ok & ((bone[sl] < 0) | ii); w = np.stack([1 - u - v, u, v], -1)[put]; q = vi[t]; pos[sl][put] = w @ P[q]; nor[sl][put] = w @ N[q]; bone[sl][put] = BW[q[0]]
ins = bone >= 0; nor = nrm(nor); inv = lambda m, p: (p - m[:3, 3]) @ m[:3, :3]; hp = inv(R[3], pos) * 1000; back = -(nor @ R[3][:3, 1]); dors = smooth(-.05, .55, back) * ins; palm = smooth(.0, .5, -back) * ins       # millimetres in the hand's own space
noise = lambda s, seed=0: (lambda a: (a - a.mean()) / a.std())(nd.gaussian_filter(np.random.default_rng(seed).standard_normal((AH, AW)).astype(np.float32), s)); H = np.zeros((AH, AW), np.float32); ishand = np.zeros((AH, AW), bool); ishand[:, :HW] = True
# fine cells, like real skin: long on the back, tight on the palm
py, px = np.mgrid[0:AH, 0:AW]; pt = np.c_[px.ravel(), py.ravel()].astype(np.float32)
def cells(n, sx, sy, seed): r = np.random.default_rng(seed); q = r.random((n, 2)) * (AW / sx, AH / sy); d, _ = cKDTree(q).query(pt / (sx, sy), k=2, workers=-1); e = (d[:, 1] - d[:, 0]).reshape(AH, AW); return np.clip(e / np.percentile(e, 80), 0, 1).astype(np.float32)
c1 = cells(62000, 1, 1, 3); c2 = cells(15000, 1, 1, 4); H += (c1 - .5) * .050 * (.45 + .55 * dors) + (c2 - .5) * .050 * dors + noise(1.1, 5) * .006
# creases where the joints fold
wob = noise(9, 8) * .9; red = np.zeros((AH, AW), np.float32)
for f in range(5):
    own = (bone >= 4 + f * 3) & (bone < 7 + f * 3) | (bone == 3)
    for k in range(3):
        M = R[4 + f * 3 + k]; q = inv(M, pos) * 1000; near = ins & own & (np.abs(q[..., 0]) < 16) & (np.hypot(q[..., 1], q[..., 2]) < (15 if k else 17)); s = q[..., 0] + wob; dk = smooth(.1, .6, -(nor @ M[:3, 1])); pk = smooth(.1, .6, nor @ M[:3, 1]); side = 1 - .5 * smooth(4, 9, np.abs(q[..., 2]))
        if k or f == 0:
            A = [0, .30, .16][k] if f or k else .10; H -= near * dk * side * A * np.exp(-(s / 5.2) ** 2) * (.5 + .5 * np.cos(s * 2 * np.pi / 2.3 + np.abs(q[..., 2]) * .25)) ** 2.2; H += near * dk * .22 * np.exp(-(s / 6.5) ** 2) * np.exp(-(q[..., 2] / 6) ** 2)
            for o in ((-1.1, 1.3) if k == 1 else (0,)): H -= near * pk * .34 * np.exp(-((s - o) / .55) ** 2)
        elif f: H -= near * dk * .10 * np.exp(-((s + 1) / 5) ** 2) * (.5 + .5 * np.cos(s * 2 * np.pi / 3.1)) ** 2; H -= near * pk * .30 * np.exp(-((s - 19 + wob) / .6) ** 2)
        red += near * dk * np.exp(-(s / 7) ** 2) * (.9 if k < 2 else .5)
# tendons and veins under the back of the hand
def line(pts, sig, amp, warp=1.3):
    global H; w = hp[..., [0, 2]] + np.stack([noise(26, 11), noise(26, 12)], -1) * warp; b = np.full((AH, AW), 1e9, np.float32); p = np.array(pts, float)
    for a, c in zip(p[:-1], p[1:]): t = np.clip(((w - a) @ (c - a)) / ((c - a) @ (c - a)), 0, 1); b = np.minimum(b, np.linalg.norm(w - a - t[..., None] * (c - a), axis=-1))
    H += amp * np.exp(-(b / sig) ** 2) * dors * (bone == 3) ; return np.exp(-(b / sig) ** 2) * dors * (bone == 3)
kn = [inv(R[3], fj[f][0]) * 1000 for f in range(5)]; vein = 0
for f in range(1, 5): line([(8, kn[f][2] * .28), (kn[f][0] - 6, kn[f][2])], 2.6, .55, .4)
z = lambda a, b, u: kn[a][2] * (1 - u) + kn[b][2] * u; vx = kn[2][0]
for pts in ([(vx - 8, z(1, 2, .5)), (vx - 32, z(1, 2, .7)), (vx - 55, z(2, 3, .3)), (4, z(1, 2, .8))], [(vx - 10, z(2, 3, .5)), (vx - 34, z(2, 3, .6)), (vx - 55, z(2, 3, .3))], [(vx - 14, z(3, 4, .5)), (vx - 36, z(3, 4, .3)), (vx - 34, z(2, 3, .6))], [(vx - 36, z(3, 4, .3)), (10, z(3, 4, .2))]): vein = np.maximum(vein, line(pts, 1.7, .62))
fp = inv(R[1], pos) * 1000; L = np.linalg.norm(wr - el) * 1000; fo = ins & ~ishand
for a, b, c in ((-6, .018, 0), (9, -.03, 2), (22, .02, 4)): dd = np.abs(fp[..., 2] - (a + b * fp[..., 0] + 5 * np.sin(fp[..., 0] / 27 + c) + noise(30, 20 + c) * 1.5)); v = np.exp(-(dd / 2.0) ** 2) * fo * smooth(.0, .5, -(nor @ R[1][:3, 1])); H += v * .55; vein = np.maximum(vein, v)
# what the photograph knows
lum = img.mean(-1); hi_ = lum - nd.gaussian_filter(lum, 14); H += np.clip(hi_, -.08, .05) * 5.5 * ins * (1 - nailm) * np.where(ishand, 1, .5); H *= 1 - .92 * nailm; H += nd.gaussian_filter(nailm, 1.5) * .30
# colour: sun, salt and work
a = img ** 2.2; base = nd.gaussian_filter(a, (30, 30, 0)); a = a * .72 + base * .28; a *= np.array([.80, .66, .56]); cav = np.clip((nd.gaussian_filter(H, 3.5) - H) * 3.2, -.5, 1); a *= (1 - .42 * np.clip(cav, 0, 1) - .10 * cav)[..., None]; mott = noise(16, 31) * .5 + noise(5, 32) * .5; a *= (1 + .045 * mott)[..., None] * (1 + np.array([.05, 0, -.03]) * noise(40, 33)[..., None]); red = np.clip(red, 0, 1)
a *= 1 + np.array([.10, -.13, -.13]) * red[..., None]; a = a * (1 - (vein * .20)[..., None]) + a * (vein * .20)[..., None] * np.array([.62, .95, 1.12]); a *= 1 + np.array([.10, -.02, -.03]) * palm[..., None] * .8; dirt = smooth(.3, 1.6, noise(22, 41) + noise(4, 42) * .4) * .20; a *= 1 - (dirt * ins)[..., None] * np.array([.42, .52, .60])
ne = np.clip(nailm - nd.minimum_filter(nailm, 7), 0, 1); a = a * (1 - nailm[..., None] * .55) + nailm[..., None] * .55 * np.array([.52, .31, .23]); a *= 1 - (ne * .55)[..., None]
# an old cut across the back of the hand, freckles, and hair on the arm
scar = np.exp(-(np.abs((hp[..., 0] - 40) * .55 + (hp[..., 2] - 2) * .85 + 1.2 * np.sin(hp[..., 0] / 5)) / .9) ** 2) * dors * (bone == 3) * smooth(18, 26, hp[..., 0]) * smooth(66, 56, hp[..., 0]); a = a * (1 - .55 * scar[..., None]) + .55 * scar[..., None] * np.array([.62, .40, .32]); H += scar * .22
hair = Image.new('L', (AW, AH), 0); dr = ImageDraw.Draw(hair); ys, xs = np.nonzero(fo & ((nor @ R[1][:3, 1]) < .15)); fa = np.gradient(fp[..., 0], axis=1), np.gradient(fp[..., 0], axis=0)
for i in rng.choice(len(ys), 1500):
    x, y = float(xs[i]), float(ys[i]); g = np.array([fa[0][ys[i], xs[i]], fa[1][ys[i], xs[i]]]); g = g / (np.linalg.norm(g) + 1e-6); th = rng.normal(0, .35) + .5; c, s = np.cos(th), np.sin(th); g = np.array([g[0] * c - g[1] * s, g[0] * s + g[1] * c]); ln = rng.uniform(14, 34); q = [(x, y)]
    for k in range(3): x += g[0] * ln / 3; y += g[1] * ln / 3; q.append((x, y)); th = .16; g = np.array([g[0] - g[1] * th, g[1] + g[0] * th])
    dr.line(q, fill=int(rng.uniform(70, 170)), width=1)
hair = nd.gaussian_filter(np.asarray(hair).astype(np.float32) / 255, .5); a = a * (1 - hair[..., None] * .75) + hair[..., None] * .75 * np.array([.05, .028, .014]); H += hair * .05
# ink: a swallow over crossed bones and a compass rose, drawn on a sheet laid along the outside of the forearm
K = 900; ink = Image.new('L', (K, K), 0); d = ImageDraw.Draw(ink); cx, cy = 450, 450; circ = lambda r, w: d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=255, width=w)
for r, w in ((330, 14), (300, 5), (180, 8)): circ(r, w)
for i in range(32): t = i / 32 * 2 * np.pi; r0 = 300 if i % 4 else 285; d.line((cx + r0 * np.cos(t), cy + r0 * np.sin(t), cx + 325 * np.cos(t), cy + 325 * np.sin(t)), fill=255, width=5)
for i, (r, wd) in enumerate([(425, 46), (270, 40)] * 4 if False else [(425, 46), (265, 38)] * 4):
    t = i * np.pi / 4; u = np.array([np.cos(t), np.sin(t)]); n = np.array([-u[1], u[0]]); c = np.array([cx, cy]); d.polygon([tuple(c + u * r), tuple(c + (u + n) * wd), tuple(c)], fill=255); d.polygon([tuple(c + u * r), tuple(c + (u - n) * wd), tuple(c)], fill=60, outline=255, width=6)
d.ellipse((cx - 52, cy - 58, cx + 52, cy + 40), fill=255); d.rectangle((cx - 28, cy + 20, cx + 28, cy + 66), fill=255)
for s in (-1, 1): d.ellipse((cx + s * 23 - 14, cy - 24, cx + s * 23 + 14, cy + 6), fill=0)
for s in (-9, 0, 9): d.line((cx + s, cy + 40, cx + s, cy + 66), fill=0, width=3)
ink = np.asarray(ink.filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32) / 255; dF = -(nor @ R[1][:3, 1]); ang = np.arctan2(fp[..., 2], -fp[..., 1]); rad = np.hypot(fp[..., 1], fp[..., 2]); u = (fp[..., 0] - L * .60) / 74 + .5; v = (ang * 36 + 2) / 74 + .5; IK = nd.map_coordinates(ink, [np.clip(v, 0, 1) * (K - 1), np.clip(u, 0, 1) * (K - 1)], order=1) * fo * (u > 0) * (u < 1) * (v > 0) * (v < 1); IK *= .82 + .18 * np.clip(noise(6, 51), -1, 1)
alpha = np.where(ishand, .25 + .75 * nailm, .25 + .75 * IK)
# bleed past the edges so nothing pale creeps in
idx = nd.distance_transform_edt(~ins, return_distances=False, return_indices=True); a = a[idx[0], idx[1]]; alpha = alpha[idx[0], idx[1]]; H = np.where(ins, H, H[idx[0], idx[1]])
pmm = HW / ((boxes['hand'][1] - boxes['hand'][0])[0]) ; ext = np.median(np.linalg.norm(np.diff(pos, axis=1), axis=-1)[ins[:, 1:] & ins[:, :-1] & ishand[:, 1:]]) * 1000; exf = np.median(np.linalg.norm(np.diff(pos, axis=1), axis=-1)[fo[:, 1:] & fo[:, :-1]]) * 1000; eyf = np.median(np.linalg.norm(np.diff(pos, axis=0), axis=-1)[fo[1:] & fo[:-1]]) * 1000; print('mm per pixel', ext, exf, eyf)
gx = nd.gaussian_filter1d(H, .7, axis=1, order=1) / np.where(ishand, ext, exf); gy = nd.gaussian_filter1d(H, .7, axis=0, order=1) / np.where(ishand, ext, eyf); k = 1.15; nm = nrm(np.stack([-gx * k, gy * k, np.ones_like(gx)], -1))
Image.fromarray(np.dstack([np.clip(a, 0, 1) ** (1 / 2) * 255, alpha * 255]).astype(np.uint8)).save(OUT + '/hands_a.webp', quality=88, method=5, exact=True); Image.fromarray(((nm * .5 + .5) * 255).round().astype(np.uint8)).save(OUT + '/hands_n.webp', quality=90, method=5)

# ---------- parts: position, normal, uv, bones, kind (0 skin 1 wool 2 cuff 3 linen 4 metal 5 leather) ----------
PARTS = {}
def part(name, P, N, w, uv, T, kind): PARTS.setdefault(name, []).append((np.asarray(P, float), np.asarray(N, float), np.asarray(w, float), np.asarray(uv, float), np.asarray(T, int), kind))
key = np.round(np.c_[vi, at * 65535]).astype(int); u_, first, inv_ = np.unique(key, axis=0, return_index=True, return_inverse=True); inv_ = inv_.ravel(); sT = inv_[TT]; sP, sN, sW, sU = P[vi[first]], N[vi[first]], WW[vi[first]], at[first]
fx = inv(R[1], sP)[:, 0]; far = (inv(R[3], sP)[:, 0] < -.022) & (sW[:, 3:].sum(1) < .5); arm = far[sT].all(1)
part('hand', sP, sN, sW, sU, sT[~arm], 0); part('fore', sP, sN, sW, sU, sT[arm & (fx[sT].min(1) > .06)], 0)

def grid(P, ring, close=True, flip=False):
    n = len(P) // ring; T = []
    for i in range(n - 1):
        for j in range(ring if close else ring - 1): a, b = i * ring + j, i * ring + (j + 1) % ring; c, e = a + ring, b + ring; T += [[a, c, b], [b, c, e]] if not flip else [[a, b, c], [b, e, c]]
    return np.array(T)
def normals(P, T): n = np.zeros_like(P); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); [np.add.at(n, T[:, k], f) for k in range(3)]; return nrm(n)
def ringed(name, C, kind, ring, w, us, vs):
    """C: rows of rings, closed round; the seam is doubled so the cloth pattern does not smear."""
    n = len(C); T = grid(C.reshape(-1, 3), ring); N = normals(C.reshape(-1, 3), T); c = C.mean(1, keepdims=True)
    if (N.reshape(n, ring, 3) * (C - c)).sum() < 0: T = T[:, ::-1]; N = -N
    P2 = np.concatenate([C, C[:, :1]], 1).reshape(-1, 3); N = N.reshape(n, ring, 3); N2 = np.concatenate([N, N[:, :1]], 1).reshape(-1, 3); T2 = grid(P2, ring + 1, False); f = np.cross(P2[T2[:, 1]] - P2[T2[:, 0]], P2[T2[:, 2]] - P2[T2[:, 0]]); T2 = T2 if (f * N2[T2[:, 0]]).sum() > 0 else T2[:, ::-1]
    uv = np.stack(np.broadcast_arrays(np.linspace(0, us, ring + 1)[None], np.asarray(vs)[:, None]), -1).reshape(-1, 2); w = np.repeat(w, ring + 1, 0); part(name, P2, N2, w, uv, T2, kind)
xa, ya, za = nrm(wr - el), None, None; ya = R[1][:3, 1]; za = R[1][:3, 2]; xu = nrm(el - sh); LU = np.linalg.norm(el - sh); LF = np.linalg.norm(wr - el)
skb = BVHTree.FromPolygons([tuple(v) for v in V], [f for f, g in zip(F, G) if g == 'body'])
def spine(s):          # metres along the arm from the shoulder; round the elbow in a curve
    t = smooth(-.05, .05, s - LU); d = nrm(xu * (1 - t) + xa * t); p = sh + xu * min(s, LU) + xa * max(s - LU, 0); k = .010 * np.exp(-((s - LU) / .04) ** 2); y = nrm(ya - d * (ya @ d)); return p, d, y, np.cross(d, y)
def around(s, ring, extra, lo=0):
    p, d, y, z = spine(s); o = []
    for j in range(ring):
        t = j / ring * 2 * np.pi; r = y * np.cos(t) + z * np.sin(t); h = skb.ray_cast(Vector(p), Vector(r), .14); o.append(max((h[3] if h[0] else .05), lo) + extra)
    o = np.array(o); o = np.minimum(o, np.median(o) * 1.35); o = nd.gaussian_filter1d(o, 1.5, mode='wrap'); t = np.arange(ring) / ring * 2 * np.pi; return p + (y[None] * np.cos(t)[:, None] + z[None] * np.sin(t)[:, None]) * o[:, None]
def wts(s):            # how a ring follows the arm: a soft elbow, then more and more of the wrist's turn
    w = np.zeros(19); t = smooth(-.06, .06, s - LU); w[0] = 1 - t; f = smooth(.35, .95, (s - LU) / LF); w[1] = t * (1 - f); w[2] = t * f; return w
def cloth(s0, s1, n, ring, extra, grow, seed, fr=36, lo=0):
    """A real tube of cloth, a size too long for the arm, left to settle on it."""
    ss = np.linspace(s0, s1, n); C = np.array([around(s, ring, extra(s), lo) for s in ss]); P0 = C.reshape(-1, 3) + np.random.default_rng(seed).normal(0, .0012, (n * ring, 3)); T = [[i * ring + j, i * ring + (j + 1) % ring, (i + 1) * ring + (j + 1) % ring, (i + 1) * ring + j] for i in range(n - 1) for j in range(ring)]
    m = bpy.data.meshes.new('c'); m.from_pydata([tuple(p) for p in P0], [], T); o = bpy.data.objects.new('c', m); bpy.context.collection.objects.link(o); g = o.vertex_groups.new(name='pin'); g.add(list(range(ring)) + list(range((n - 1) * ring, n * ring)), 1, 'REPLACE')
    c = o.modifiers.new('cl', 'CLOTH'); q = c.settings; q.vertex_group_mass = 'pin'; q.shrink_min = -grow; q.quality = 6; q.mass = .25; q.tension_stiffness = q.compression_stiffness = 28; q.shear_stiffness = 10; q.bending_stiffness = 6; q.air_damping = 3; q.effector_weights.gravity = .35; c.collision_settings.distance_min = .0025; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .002; c.point_cache.frame_end = fr
    for f in range(1, fr + 1): bpy.context.scene.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); Q = np.array([v.co[:] for v in e.vertices]).reshape(n, ring, 3); bpy.data.objects.remove(o)
    for _ in range(3): Q = Q * .5 + (np.roll(Q, 1, 1) + np.roll(Q, -1, 1)) * .125 + (np.concatenate([Q[:1], Q[:-1]]) + np.concatenate([Q[1:], Q[-1:]])) * .125
    return ss, Q
bm = bpy.data.meshes.new('b'); bf = [f for f, g in zip(F, G) if g == 'body']; bm.from_pydata([tuple(v) for v in V], [], bf); body = bpy.data.objects.new('body', bm); bpy.context.collection.objects.link(body); body.modifiers.new('k', 'COLLISION'); body.collision.thickness_outer = .003
def lathe(name, prof, kind, ring, us, extra_w=None, wave=None, vscale=1.):
    """prof: (metres from the elbow along the forearm, metres outside the skin)"""
    C, w, vs, v = [], [], [], 0; last = None
    for s, e in prof:
        c = around(LU + s, ring, 0, .0); p, dd, y, z = spine(LU + s); r = c - p; L_ = np.linalg.norm(r, axis=1, keepdims=True); r = r / L_; L_ = L_.mean() * .55 + L_ * .45; t = np.arange(ring) / ring * 2 * np.pi; ee = e + (wave(t, s) if wave else 0); q = p + r * (L_ + np.asarray(ee).reshape(-1, 1)); C.append(q); w.append(wts(LU + s)); v += 0 if last is None else np.linalg.norm(q - last, axis=1).mean(); last = q; vs.append(v * vscale)
    ringed(name, np.array(C), kind, ring, np.array(w), us, vs)
def button(name, s, t, r, kind=4, lift=.0, e=0):
    c = around(LU + s, 48, e, 0); p, dd, y, z = spine(LU + s); j = int(t / (2 * np.pi) * 48) % 48; o = c[j]; n = nrm(o - p); a = nrm(dd - n * (dd @ n)); b = np.cross(n, a); C = []
    for rr, h in ((r, -.002), (r, .0012), (r * .92, .0022), (r * .74, .0020), (r * .62, .0030), (r * .30, .0040), (.0002, .0043)): C.append([o + n * (h + lift) + (a * np.cos(q) + b * np.sin(q)) * rr for q in np.arange(14) / 14 * 2 * np.pi])
    ringed(name, np.array(C), kind, 14, np.repeat(wts(LU + s)[None], 7, 0), .1, np.linspace(0, .1, 7))
M_ = LU
# the coat: wool sleeve, a turned-back cuff with braid and three buttons, shirt linen at the wrist
ss, Q = cloth(.004, LU + LF - .085, 58, 60, lambda s: .013 + .006 * np.exp(-((s - LU) / .07) ** 2), .10, 1); ringed('coat', Q, 1, 60, np.array([wts(s) for s in ss]), .34, (ss - ss[0]) * 1.12)
c0, c1_ = LF - .125, LF - .010
fl = lambda s: .0105 + .0125 * smooth(0, 1, (c1_ - s) / (c1_ - c0)) ** 1.0
wv = lambda t, s: .0010 * np.sin(3 * t + 1 + s * 9) + .0008 * np.sin(7 * t + s * 30)
lathe('coat', [(c0 + .016, .0105)] + [(c0 + .004, fl(c0) - .003), (c0, fl(c0) - .0008), (c0 + .001, fl(c0) + .0012)] + [(s, fl(s) + .0018) for s in np.linspace(c0 + .005, c1_ - .004, 14)] + [(c1_ - .001, fl(c1_) + .0010), (c1_, fl(c1_) - .0008), (c1_ - .003, fl(c1_) - .0028), (c1_ - .025, .0055)], 2, 56, .34, wave=wv)
for k in range(3): button('coat', c0 + .024 + k * .032, np.pi * .72, .0078, lift=.0024, e=fl(c0 + .024 + k * .032))
ruf = lambda t, s: smooth(LF - .012, LF + .012, s) * (.0034 * np.sin(17 * t + 1.1 * np.sin(2 * t)) + .0016 * np.sin(29 * t + 2))
lathe('coat', [(LF - .030, .0045), (LF - .014, .0050), (LF - .006, .0056), (LF + .000, .0062), (LF + .005, .0072), (LF + .009, .0080), (LF + .0095, .0074), (LF + .004, .0058), (LF - .010, .0030)], 3, 136, .30, wave=ruf)
# rolled shirt sleeves: loose linen, rolled three times under the elbow
r0 = LF * .16; ss, Q = cloth(.004, LU + r0 + .012, 50, 60, lambda s: .017 + .007 * smooth(LU - .1, LU + r0, s), .20, 2); ringed('roll', Q, 3, 60, np.array([wts(s) for s in ss]), .36, (ss - ss[0]) * 1.2)
rw = lambda t, s: .0022 * np.sin(2 * t + s * 60) + .0014 * np.sin(5 * t + s * 140) + .0010 * np.sin(11 * t + s * 90)
pr = [(r0 - .004, .012)]
for k in range(3):
    a0 = r0 + k * .019; pr += [(a0 + .019 * q, .0135 + .0075 * np.sin(np.pi * q) ** .6 - k * .0012) for q in (.03, .15, .35, .6, .82, .96)]
pr += [(r0 + .055, .008), (r0 + .045, .003)]; lathe('roll', pr, 3, 60, .36, wave=rw)
# a laced leather guard on the sword arm, a wound cord on the other wrist, and a ring
b0, b1 = LF * .50, LF * .90; lv = lambda t, s: .0004 * np.sin(4 * t + s * 80)
lathe('guard', [(b0 + .004, .0004), (b0 + .001, .0022), (b0, .0034), (b0 + .003, .0044)] + [(s, .0032 + .0004 * np.sin(s * 300)) for s in np.linspace(b0 + .008, b1 - .008, 9)] + [(b1 - .003, .0044), (b1, .0034), (b1 - .001, .0020), (b1 - .004, .0004)], 5, 48, .24, wave=lv)
for q in (.26, .74): s = b0 + (b1 - b0) * q; lathe('guard', [(s - .0062, .0030), (s - .0060, .0056), (s, .0062), (s + .0060, .0056), (s + .0062, .0030)], 6, 48, .24); button('guard', s, np.pi * .95, .0066, lift=.0008, e=.0050)
for k in range(4): s = LF - .030 + k * .0043; lathe('cord', [(s + .0021 * np.sin(a_), .0014 + .0019 * np.cos(a_)) for a_ in np.linspace(-2.2, 2.2, 7)], 5 if k % 2 else 3, 40, .2)
def ring_on(name, f, b, x, kind):
    M = R[b]; C = []
    for q in np.arange(26) / 26 * 2 * np.pi:
        r = M[:3, 1] * np.cos(q) + M[:3, 2] * np.sin(q); o = M[:3, 3] + M[:3, 0] * x; h = skb.ray_cast(Vector(o), Vector(r), .02); C.append((o, r, h[3] if h[0] else .009, q))
    rows = [[o + M[:3, 0] * dx + r * (h * .5 + .0046 + e + .0016 * max(0, -np.cos(q)) ** 6) for o, r, h, q in C] for dx, e in ((-.0026, -.0012), (-.0024, .0010), (-.0008, .0017), (.0008, .0017), (.0024, .0010), (.0026, -.0012))]; w = np.zeros((6, 19)); w[:, b] = 1; ringed(name, np.array(rows), kind, 26, w, .06, np.linspace(0, .01, 6))
    o = M[:3, 3] + M[:3, 0] * x; r = -M[:3, 1]; h = skb.ray_cast(Vector(o), Vector(r), .02); h = h[3] if h[0] else .009; a_, b_ = M[:3, 0], M[:3, 2]; rows = [[o + r * (h + z) + (a_ * np.cos(q) + b_ * np.sin(q)) * rr for q in np.arange(16) / 16 * 2 * np.pi] for rr, z in ((.0058, .0002), (.0062, .0022), (.0056, .0032), (.0048, .0030), (.0042, .0040), (.0002, .0044))]; w = np.zeros((6, 19)); w[:, b] = 1; ringed(name, np.array(rows[:4]), 4, 16, w[:4], .02, np.linspace(0, .004, 4)); ringed(name, np.array(rows[3:]), 7, 16, w[:3], .02, np.linspace(0, .004, 3))
ring_on('hand_ring', 3, 4 + 3 * 3, .020, 4)

# ---------- shade, then pack both sides ----------
allP, allF = [], []; o = 0
for n in ('hand', 'fore', 'coat'):
    for P_, N_, w_, u_, T_, k_ in PARTS[n]: allP += [tuple(p) for p in P_]; allF += [tuple(t + o) for t in T_]; o += len(P_)
tr = {'coat': BVHTree.FromPolygons(allP, allF)}; allP, allF = [], []; o = 0
for n in ('hand', 'fore', 'roll'):
    for P_, N_, w_, u_, T_, k_ in PARTS[n]: allP += [tuple(p) for p in P_]; allF += [tuple(t + o) for t in T_]; o += len(P_)
tr['roll'] = BVHTree.FromPolygons(allP, allF); i = np.arange(26) + .5; z_ = 1 - i / 26 * .95; r_ = np.sqrt(1 - z_ * z_); HS = np.c_[r_ * np.cos(i * 2.39996), r_ * np.sin(i * 2.39996), z_]
def shade(P, N, tree, far=.045):
    o = np.ones(len(P))
    for k in range(len(P)):
        n = Vector(N[k]); p = Vector(P[k]) + n * .0012; t = n.orthogonal().normalized(); b = n.cross(t); h = 0
        for x, y, z in HS: r = tree.ray_cast(p, t * x + b * y + n * z, far); h += 1 if r[0] is None else r[3] / far * .7
        o[k] = h / len(HS)
    return o
out = dict(bones=NAMES, par=PAR, geo={}); b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode(); mir = np.diag([-1, 1, 1]); RR = R.copy()
for b in range(19): x, y = mir @ R[b][:3, 0], mir @ R[b][:3, 1]; RR[b][:3, 0], RR[b][:3, 1], RR[b][:3, 2], RR[b][:3, 3] = x, y, np.cross(x, y), mir @ R[b][:3, 3]
out['rest'] = {'L': [[round(float(v), 6) for v in m.T.ravel()] for m in R], 'R': [[round(float(v), 6) for v in m.T.ravel()] for m in RR]}; out['tip'] = [round(float(np.linalg.norm(fj[f][3] - fj[f][2])), 4) for f in range(5)]
def rad(f, k): M = R[4 + 3 * f + k]; o = M[:3, 3] + M[:3, 0] * .012; h = skb.ray_cast(Vector(o), Vector(M[:3, 1]), .03); return round(float(h[3] if h[0] else .008), 4)
out['rad'] = [[rad(f, k) for k in range(3)] for f in range(5)]
GEO = {'skin': (['hand', 'hand_ring'], ['fore']), 'coat': (['coat'],), 'roll': (['roll'], ['guard'], ['cord'])}; SIDES = {'guard': 'R', 'cord': 'L', 'hand_ring': 'L'}
for name, groups in GEO.items():
    AP, AN, AU, AC, AB, AWt, AI, gs = [], [], [], [], [], [], [], []; off = 0; cache = {}
    for g in groups:
        start = sum(len(t) for t in AI) * 3
        for n in g:
            for q, (P_, N_, w_, u_, T_, k_) in enumerate(PARTS[n]):
                ao = cache.setdefault((n, q), shade(P_, N_, tr['coat' if name != 'roll' else 'roll'])); used = np.unique(T_); mp = np.full(len(P_), -1); mp[used] = np.arange(len(used)); P_, N_, w_, u_, ao, T_ = P_[used], N_[used], w_[used], u_[used], ao[used], mp[T_]
                for sd in SIDES.get(n, 'LR'):
                    m = np.eye(3) if sd == 'L' else mir; b = np.argsort(-w_, 1)[:, :4]; ww = np.take_along_axis(w_, b, 1); ww = ww / ww.sum(1, keepdims=True); wq = np.round(ww * 255).astype(int); wq[:, 0] += 255 - wq.sum(1); T2 = T_ if sd == 'L' else T_[:, ::-1]
                    pm = np.clip((N_ @ R[3][:3, 1]) * .5 + .5, 0, 1); AP.append(P_ @ m); AN.append(N_ @ m); AU.append(u_); AC.append(np.c_[np.full(len(P_), k_ * 30), ao * 255, pm * 255, np.full(len(P_), 255 if sd == 'R' else 0)]); AB.append(b + (19 if sd == 'R' else 0)); AWt.append(wq); AI.append(T2 + off); off += len(P_)
        gs.append([start, sum(len(t) for t in AI) * 3 - start])
    P_, N_, U_, C_, B_, W_, I_ = map(np.concatenate, (AP, AN, AU, AC, AB, AWt, AI)); lo = P_.min(0); sc = float((P_.max(0) - lo).max()); pad = lambda a, t: np.c_[a, np.zeros(len(a))].astype(t); print(name, len(P_), 'verts', len(I_), 'tris', gs); assert len(P_) < 65536
    out['geo'][name] = dict(n=len(P_), g=gs, lo=[round(float(v), 6) for v in lo], sc=sc, p=b64(pad(np.round((P_ - lo) / sc * 65535), np.uint16)), nr=b64(pad(np.round(nrm(N_) * 127), np.int8)), uv=b64(np.round(np.clip(U_, 0, 1) * 65535).astype(np.uint16)), c=b64(C_.astype(np.uint8)), sk=b64(B_.astype(np.uint8)), sw=b64(W_.astype(np.uint8)), ix=b64(I_.astype(np.uint16)))
json.dump(out, open(OUT + '/hands.json', 'w'), separators=(',', ':')); print('rad', out['rad'], 'tip', out['tip'])
