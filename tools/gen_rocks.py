import sys, numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates, label
import bl
O, BL = sys.argv[1:3]
rng = np.random.default_rng(3); n = 96
def n3(seed, beta, lo, hi):
    f = np.fft.rfftn(np.random.default_rng(seed).standard_normal((n, n, n))); k1 = np.fft.fftfreq(n, 1 / n); kz = np.fft.rfftfreq(n, 1 / n)
    k = np.sqrt(k1[:, None, None] ** 2 + k1[None, :, None] ** 2 + kz[None, None] ** 2)
    o = np.fft.irfftn(f * np.where((k >= lo) & (k <= hi), np.maximum(k, 1.) ** (-beta / 2 - 1), 0), s=(n, n, n)); return (o / o.std()).astype(np.float32)
A, B = n3(1, 2.2, 1, 24), n3(2, 2.2, 1, 24)
def N(p, s, which=A, off=0): return map_coordinates(which, [(p[i] / s * n + off * (i + 1) * 17.3) % n for i in range(3)], order=1, mode='grid-wrap')
def axes(lo, hi, vx): 
    a = [np.arange(l, h + vx, vx, dtype=np.float32) for l, h in zip(lo, hi)]; return np.meshgrid(*a, indexing='ij')
def mc(name, d, lo, vx, dec=None, material='rock'):
    lab, k = label(d < 0); keep = np.argmax(np.bincount(lab.ravel())[1:]) + 1; d = np.where((lab != keep) & (d < 0), .05, d)  # no floating crumbs
    v, f, _, _ = marching_cubes(d, 0, spacing=(vx,) * 3, gradient_direction='descent'); v += np.array(lo); o = bl.mesh(name, v, f, material)
    if dec: bl.modifier(o, 'DECIMATE', ratio=dec)
    return o
def terrace(y, step, k): f = y / step; r = np.round(f); return (r + np.sign(f - r) * np.abs(2 * (f - r)) ** k / 2) * step
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)

bl.reset(); objs = []
for i in range(5):  # boulders ~2 m, cut by random planes so they have real facets
    lo, hi = (-1.7,) * 3, (1.7,) * 3; vx = .075; p = axes(lo, hi, vx); s = rng.uniform(.75, 1.15, 3) * (1, .8, 1)
    d = np.sqrt(sum((p[k] / s[k]) ** 2 for k in range(3))) - 1
    for _ in range(9):
        q = rng.normal(size=3); q /= np.linalg.norm(q); d = np.maximum(d, sum(q[k] * p[k] for k in range(3)) - rng.uniform(.58, .85))
    d += .09 * N(p, 5, A, i + 1) + .035 * N(p, 1.7, B, i) ; objs.append(mc(f'boulder{i}', d, lo, vx, .3))
for i in range(3):  # sea stacks ~ 9 m wide, 20 m tall
    lo, hi = (-9, -4, -9), (9, 23, 9); vx = .33; p = axes(lo, hi, vx); y = p[1]
    ty = terrace(y + .8 * N(p, 40, B, i), 2.6, 2.5); r = np.interp(ty, [-4, 0, 3, 9, 15, 19], [6.8, 5.6, 3.9, 4.4, 3.6, 2.1]) + 1.3 * N((p[0], p[1] * .35, p[2]), 26, A, i + 2) + .32 * N(p, 7, B, i + 4)
    ang = np.arctan2(p[2], p[0]); d = np.hypot(p[0] * (1 + .15 * i), p[2]) - r - .5 * np.abs(np.sin(ang * (3 + i) + i))
    d = np.maximum(d, y - (17.5 + 2.2 * i - 1.5) - 1.1 * N(p, 18, A, 9 + i)); objs.append(mc(f'stack{i}', d, lo, vx, .32))
for i in range(2):  # cliff dressing slabs
    lo, hi = (-9, -14, -17), (9, 16, 17); vx = .42; p = axes(lo, hi, vx)
    d = np.maximum(np.abs(p[0]) - 4.5, np.maximum(np.abs(p[1] - 1) - 11, np.abs(p[2]) - 12)) * .8
    d = d - 1.7 * np.abs(N((p[0], p[1] * .3, p[2]), 24, A, 5 + i)) - .45 * N((p[0], terrace(p[1], 1.9, 3) * 2, p[2]), 13, B, i) + 1; objs.append(mc(f'cliff{i}', d, lo, vx, .3))
# natural arch, 38 m span
lo, hi = (-28, -5, -9), (28, 27, 9); vx = .4; p = axes(lo, hi, vx)
ring = np.hypot(np.hypot(p[0] / 1.25, (p[1] + 2)) - 15, p[2] * .85) - 3.9 - 1.1 * np.abs(p[0]) / 18
ring += -1.5 * N(p, 34, A, 3) - .45 * N((p[0], terrace(p[1], 2.2, 2.5), p[2]), 11, B, 3); objs.append(mc('arch', ring, lo, vx, .33))
bl.export(f'{O}/rocks.glb', objs); bl.save(f'{BL}/rocks.blend')

# --- the cave island. local origin = CAVE xz, seabed y=0 (world -12.6) ---
bl.reset(); lo, hi = (-46, -5, -36), (46, 31, 36); vx = .42; p = axes(lo, hi, vx); x, y, z = p
ty = terrace(y + 1.2 * N(p, 50, B, 1), 3.1, 2.2); prof = np.interp(ty, [-5, 0, 6, 14, 21, 25], [1.14, 1.05, .93, .97, .84, .62])
a = N((x, y * .3, z), 60, A, 2)
d = (np.sqrt((x / 38) ** 2 + (z / 28) ** 2) - prof) * 26 - 3.1 * a - .55 * N((x, ty * 1.5, z), 13, B, 5) - .22 * N(p, 5, A, 7)
d = np.maximum(d, y - 24.5 - 1.8 * N(p, 40, A, 4))
def tube(pts, ra):
    o = np.full_like(x, 99.); pts = np.array(pts, float)
    for q0, q1, r0, r1 in zip(pts[:-1], pts[1:], ra[:-1], ra[1:]):
        v = q1 - q0; t = np.clip(((x - q0[0]) * v[0] + (y - q0[1]) * v[1] + (z - q0[2]) * v[2]) / (v @ v), 0, 1)
        o = smin(o, np.sqrt((x - q0[0] - t * v[0]) ** 2 + (y - q0[1] - t * v[1]) ** 2 + (z - q0[2] - t * v[2]) ** 2) - (r0 + (r1 - r0) * t), 1.4)
    return o
MAIN = [(46, 2.4, 14), (31, 2.4, 11), (22, 2.8, 14), (13, 3.2, 7), (4, 3.6, 2)]
cav = tube(MAIN, [4.4, 3.4, 2.7, 2.9, 4.2])
hall = np.sqrt(((x + 9) / 14) ** 2 + ((y - 4.8) / 8.6) ** 2 + ((z + 1) / 11.5) ** 2) - 1; cav = smin(cav, hall * 9, 2.2)
cav = smin(cav, tube([(-20, 3.4, 5), (-25, 4.4, 11), (-20, 5.2, 17), (-12, 5.6, 18)], [2.6, 1.9, 1.9, 3.1]), 1.2)   # side passage to the key
cav = smin(cav, tube([(-10, 11, -2), (-8, 19, -4), (-9, 30, -6)], [3.6, 2.7, 4.4]), 1.6)                           # skylight
cav = cav + .75 * N(p, 14, B, 8) + .28 * N(p, 5, A, 3)
floor = np.interp(np.clip(x, -46, 46), [-28, -16, 6, 24, 46], [1.9, .25, .9, .35, -.3]) + .28 * N((x, y * 0, z), 16, A, 6)
floor = np.where(z > 9, np.interp(x, [-30, -20, -8, 10, 24], [2.6, 3.4, 3.7, .6, .35]) + .2 * N((x, y * 0, z), 16, A, 6), floor)
pool = 1.5 * np.exp(-(((x + 11) / 6.2) ** 2 + ((z + 3) / 4.8) ** 2)); floor = floor - pool
cav = np.maximum(cav, (floor - y) * .8)
r2 = np.random.default_rng(8)  # stalactites and stalagmites
for _ in range(95):
    sx, sz = r2.uniform(-21, 3), r2.uniform(-11, 9); L = r2.uniform(1., 4.2); R = r2.uniform(.22, .6)
    top = 4.8 + 8.6 * np.sqrt(max(0, 1 - ((sx + 9) / 14) ** 2 - ((sz + 1) / 11.5) ** 2)); 
    if np.hypot(sx + 10, sz + 2) < 4.2 or top < 6.5: continue
    c = np.hypot(x - sx, z - sz) - R * np.clip((y - (top - L)) / L, 0, 1.6); c = np.where(y > top - L, c, 9.); cav = np.maximum(cav, -c)
    if r2.random() < .4 and np.hypot(sx + 9, sz + 1) > 6.5: c = np.hypot(x - sx, z - sz) - R * 1.3 * np.clip((2.1 * L * .45 + .6 - y) / (L * .5), 0, 1.5); cav = np.maximum(cav, -c)
d = np.maximum(d, -cav); d[:, 0] = 1
o = mc('cave', d, lo, vx, .42)
bl.export(f'{O}/cave.glb'); bl.save(f'{BL}/cave.blend')
