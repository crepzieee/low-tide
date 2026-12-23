import sys, json, numpy as np
from layout import *
from PIL import Image
O = sys.argv[1]; X, Z, h, m, pools = build()
h.tofile(f'{O}/height.bin'); Image.fromarray((m * 255).astype(np.uint8)).save(f'{O}/../tex/mask.png')
S = sampler(h); r = np.random.default_rng(77); M = lambda x, z, c: m[int(round(z)) - Z0, int(round(x)) - X0, c]
clear = [(SHIP['x'], SHIP['z'], 30), (CAVE['x'], CAVE['z'], 44), (WHALE['x'], WHALE['z'], 11), (SLOOP['x'], SLOOP['z'], 7), (TOWER['x'], TOWER['z'], 8)]
def scatter(num, lo, hi, x=(-215, 215), z=(-255, 110), f=None, sep=0):
    o = []; tries = 0
    while len(o) < num and tries < num * 60:
        tries += 1; px, pz = r.uniform(*x), r.uniform(*z)
        if any(np.hypot(px - c[0], pz - c[1]) < c[2] for c in clear) or (f and not f(px, pz)): continue
        if sep and any(np.hypot(px - q[0], pz - q[2]) < sep for q in o): continue
        o.append([round(px, 2), round(float(S(px, pz)[0]), 2), round(pz, 2), round(r.uniform(0, 6.283), 2), round(lo + (hi - lo) * r.random() ** 2.4, 2)])
    return o
near_pool = lambda x, z: any(abs(np.hypot(x - p[0], z - p[2]) - p[3] * .8) < 2.6 for p in pools)
out = dict(pools=pools, ship=SHIP, cave=CAVE, whale=WHALE, sloop=SLOOP, tower=TOWER, arch=ARCH, camp=CAMP,
  boulder=scatter(150, .5, 3.2, sep=3) + scatter(170, .25, 1.1, f=near_pool),
  stack=scatter(15, .8, 1.5, x=(-190, 190), z=(-250, 20), sep=36), cliff=[],
  shell=scatter(900, .5, 1.4, z=(-250, 118)), star=scatter(110, .7, 1.4, f=near_pool), coral=scatter(330, .5, 1.6, f=lambda x, z: near_pool(x, z) or r.random() < .08),
  weed=scatter(2600, .6, 1.5, f=lambda x, z: M(x, z, 2) > r.random() * .9 + .08), palm=scatter(34, .8, 1.25, x=(-190, 190), z=(118, 215), f=lambda x, z: abs(x - 10 * np.sin((z - 196) * .05)) > 6 and np.hypot(x, z - 196) > 13 and M(x, z, 1) < .3, sep=7),
  bush=scatter(170, .6, 1.6, x=(-200, 200), z=(135, 285), f=lambda x, z: M(x, z, 3) > .5 and np.hypot(x, z - 196) > 11, sep=2.5))
for sx in (-1, 1):
    for zc in range(-215, 200, 24):
        zz = zc + r.uniform(-7, 7); xs = np.arange(150, 300, 1.); hh = S(sx * xs, np.full_like(xs, zz)); g = np.gradient(hh); i = int(np.argmax(g))
        out['cliff'].append([round(float(sx * (xs[i] + 3)), 2), round(float(hh[i] - 5), 2), round(float(zz), 2), round(r.uniform(0, 6.28), 2), round(r.uniform(.8, 1.35), 2)])
json.dump(out, open(f'{O}/layout.json', 'w')); print({k: len(v) for k, v in out.items()}, h.min(), h.max())
gz, gx = np.gradient(h); sh = np.clip(.55 + (-gx * .6 + gz * .5), 0, 1); im = np.dstack([sh * (1 - .4 * m[..., 0]), sh * (.6 + .4 * m[..., 3]), sh * (1 - .6 * m[..., 3])])
im[np.abs(h - 0) < .15] = (1, 0, 0); Image.fromarray((im * 255).astype(np.uint8)).save(sys.argv[2])
