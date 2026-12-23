"""Open world: island height tiles, a 4 m sea-floor map for the water shader, and what stands on each island. usage: gen_world.py <height.bin> <outdir>"""
import sys, json, math, base64, numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, label
H, O = sys.argv[1:3]; rng = np.random.default_rng(77); bay = np.fromfile(H, np.float32).reshape(641, 641)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
NZ = [gaussian_filter(rng.standard_normal((512, 512)), s, mode='wrap') for s in (10, 5, 2.4)]; NZ = [n / n.std() for n in NZ]
def noise(x, z, wl, oct=4, seed=0):
    o, a, t = 0, 1, 0
    for k in range(oct): f = 512 / 25 / wl * 2 ** k * .5 / 1; o = o + a * map_coordinates(NZ[0], [(z * f + 91 * k + seed * 37) % 512, (x * f + 53 * k + seed * 71) % 512], order=1, mode='wrap'); t += a * a; a *= .5
    return o / np.sqrt(t)
ISL = [  # name, x, z, half size, kind
 ('Port Mercy', 640, -780, 200, 'port'), ("Widow's Crown", -720, -920, 240, 'volcano'), ('The Bone Ring', 210, -1540, 200, 'atoll'), ('Fort Dread', 1180, -1560, 200, 'fort'), ('Green Hell', -930, -1840, 260, 'jungle'),
 ("Gull's Rest", 330, -560, 90, 'islet'), ('Dead Man', -250, -720, 90, 'islet'), ('Two Trees', 820, -1230, 90, 'islet'), ('Lost Boot', -380, -1430, 90, 'islet'), ('Rotwater', 640, -2100, 100, 'islet'), ('Cold Supper', -1420, -1180, 90, 'islet'),
 ("Parrot's Teeth", 1640, -760, 210, 'karst'), ('Frostjaw', -1830, -560, 210, 'cove'), ('Table Rock', 1840, -2220, 220, 'mesa'), ('The Twins', -1680, -2560, 240, 'twin'), ('Blue Throat', 120, -2520, 200, 'hole'), ('Coral Throne', -1180, 330, 200, 'reef'),
 ('Lantern Rock', 1230, -160, 100, 'islet'), ('Old Nan', -640, -2960, 100, 'islet'), ('Broken Keel', 1010, -2980, 100, 'islet'), ('Quiet Cay', -2060, -1640, 100, 'islet'), ("Devil's Thumb", 2010, -1420, 110, 'karst'),
 # the far waters
 ('Ember Crown', 2560, -3300, 240, 'volcano'), ('The Drowned Court', -2740, -420, 200, 'atoll'), ("Kraken's Nest", -2700, -3000, 210, 'karst'), ('Hangman Bay', 380, -3900, 210, 'cove'), ('Sleeping Giant', -1250, -3850, 240, 'twin'), ('High Table', 2620, -640, 210, 'mesa'),
 ('Jade Maze', 1560, -3900, 230, 'jungle'), ('Ash Reef', -2450, 720, 200, 'reef'), ('Pale Sisters', 1750, 760, 110, 'karst'), ('Lonely Fire', 2680, -1950, 100, 'islet'), ('Cinder Rock', -2780, -1950, 100, 'islet'), ('Last Light', 480, 1260, 100, 'islet')]
def deep(x, z):
    """Open sea floor: hills and basins, cut by long black trenches."""
    return np.clip(-51 + 9 * noise(x, z, 520, 3, 21) + 3.2 * noise(x, z, 110, 4, 22) - 24 * (1 - ss(.02, .20, np.abs(noise(x, z, 760, 2, 23)))), -69, -34)
OUT = 1.5   # the shelf runs out this far past an island's own radius before it falls away
def cliffs(h, x, z, k, seed, step=8.):
    """Pulls smooth hills into ledges and faces where the rock is hard."""
    q = (h + 1.5 * noise(x, z, 45, 3, seed)) / step; f = np.floor(q); t = (f + ss(.30, .72, q - f)) * step; m = ss(-.35, .55, noise(x, z, 95, 3, seed + 1)) * ss(5, 10, h) * k; return h * (1 - m) + t * m
def height(kind, x, z, S, seed):
    r = np.hypot(x, z) / S; a = np.arctan2(z, x); w = np.clip(noise(x, z, S * .9, 4, seed), -1.6, 1.8) * .17 * ss(.08, .4, r) + .10 * np.cos(2 * a + seed) * ss(.1, .5, r); n = noise(x, z, 70, 5, seed + 3); rr = (r + w * (1 - ss(1.0, 1.3, r))) * dict(islet=.80, volcano=.86, karst=.84, twin=.88, reef=.9).get(kind, 1); edge = r + .10 * np.clip(noise(x, z, S * .8, 4, seed + 12), -1.5, 1.5); ridge = 1 - np.abs(noise(x, z, 60, 4, seed + 5)); hard = 1.
    # sea floor: a drop off the beach, a wide shelf with sand hollows and rises, then the edge
    lumps = noise(x, z, 38, 4, seed + 8); shelf = -8.5 * ss(.62, .84, rr) - 7.5 * ss(.88, 1.12, rr) + (1.5 * lumps + 1.3 * noise(x, z, 14, 3, seed + 9)) * ss(.70, .86, rr) * (1 - ss(1.2, 1.4, r)); wall = edge + .022 * noise(x, z, 30, 3, seed + 30)
    # past the shelf the reef breaks into spurs, then a wall, a ledge, and a second wall into the dark. Ravines cut back through all of it.
    ravine = (1 - ss(.03, .17, np.abs(noise(x, z, 190, 2, seed + 31)))) * ss(.90, 1.04, r) * (1 - ss(1.25, 1.42, r)); spur = np.abs(noise(x, z, 26, 2, seed + 32)); shore = shelf - 3.4 * spur * ss(.90, 1.0, r) * (1 - ss(1.12, 1.25, r)) - 15 * ss(1.09, 1.15, wall) - 14 * ss(1.24, 1.32, wall) - 17 * ravine * (1 - .6 * ss(1.1, 1.3, r))
    if kind == 'islet': h = 7.5 * (1 - ss(.0, .56, rr)) + 5.5 * ss(.1, 1.2, noise(x, z, 60, 4, seed + 2)) * (1 - ss(.25, .5, rr)) + n * .9 * (1 - ss(.3, .7, rr)) - 4.5 * ss(.42, .66, rr)
    elif kind == 'port': h = 15 * (1 - ss(.08, .62, rr)) + 1.4 * n * (1 - ss(.4, .8, rr)) - 5 * ss(.52, .70, rr); flat = (1 - ss(28, 46, np.hypot(x + 0, z - 62))); h = h * (1 - flat) + 3.6 * flat; hard = 1 - ss(70, 40, np.hypot(x, z - 62))
    elif kind == 'volcano': c = np.clip(1 - rr / .74, 0, 1); h = 118 * c ** 1.75 * (.74 + .30 * ridge) - 36 * (1 - ss(.0, .13, r)) - 6 * ss(.60, .78, rr) + 2.5 * n * c ** .5; hard = .75
    elif kind == 'atoll': d = np.abs(rr - .50); gap = 1 - ss(.10, .22, np.abs(a + 1.3)) ; h = 6.5 * (1 - ss(.0, .16, d)) - 5.5 * (1 - ss(.0, .42, r)) * ss(.10, .2, d) + n * .7 - 9 * gap * (1 - ss(.10, .25, d)) - 5 * ss(.08, .22, d)
    elif kind == 'fort': p = 1 - ss(.30, .40, rr + .03 * n); b = (1 - ss(.35, .64, rr)); h = 7 * b + 14 * p + n * 1.0 * (1 - p) * b - 5 * ss(.55, .70, rr); ramp = (1 - ss(5, 9, np.abs(x + .12 * z))) * (z > 0) * ss(.72, .5, r); h = h * (1 - ramp) + ramp * (21 * (1 - ss(46, 122, z)) + .6); hard = 0
    elif kind == 'karst':   # towers of rock standing in shallow green water
        q = np.random.default_rng(seed * 7 + 1); h = 4.6 * (1 - ss(.05, .50, rr)) + n * .7 * (1 - ss(.3, .7, rr)) - 4.5 * ss(.36, .60, rr); K = S / 210
        for k in range(17 if S > 150 else 5): A = k * 2.4 + q.uniform(-.4, .4); R_ = (.16 + .62 * np.sqrt((k + .5) / 17)) * S if S > 150 else (.0 if k == 0 else q.uniform(.35, .7)) * S; cx, cz = math.cos(A) * R_, math.sin(A) * R_; w_ = q.uniform(11, 24) * (1 if S > 150 else 1.15); H = q.uniform(20, 62) * (1 - .35 * R_ / S); d = np.hypot((x - cx) * q.uniform(.8, 1.2), z - cz) + 3.2 * noise(x, z, 24, 3, seed + k); t = 1 - ss(.55 * w_, 1.12 * w_, d); h = np.maximum(h, h * (1 - t) + t * (H * (.62 + .38 * np.sqrt(1 - np.clip(d / w_, 0, .98) ** 2)) + 2.2 * noise(x, z, 15, 3, seed + 40 + k)))
        hard = 0
    elif kind == 'cove':   # a crescent: cliffs to the sea, a beach all the way round the inside
        g = np.abs(np.arctan2(np.sin(a - 1.25), np.cos(a - 1.25))); d = rr - .52; h = 26 * np.exp(-(np.clip(d + .02, 0, 9) / .085) ** 2) * np.exp(-(np.clip(-d - .02, 0, 9) / .19) ** 2) * (.7 + .35 * ridge) + 3.0 * np.exp(-(d / .24) ** 2) - 4.8 * (1 - np.exp(-(d / .22) ** 2)) + n * .6; gate = 1 - ss(.42, .80, g); h = h * (1 - gate * ss(.2, .4, r)) - 7 * gate * ss(.2, .4, r)
    elif kind == 'mesa': d = rr + .035 * n; h = 8.5 * (1 - ss(.30, .62, rr)) + 33 * (1 - ss(.31, .375, d)) + n * 1.1 * (1 - ss(.5, .75, rr)) - 5 * ss(.52, .70, rr); al = np.arctan2(np.sin(a + .6), np.cos(a + .6)); path = (1 - ss(.10, .17, np.abs(al - (r - .3) * 3.2))) * ss(.24, .32, r) * ss(.72, .60, r); h = h * (1 - path) + path * (41 * (1 - ss(.27, .62, r)) + 1.0); hard = 1 - ss(.0, .1, path)
    elif kind == 'twin': f = lambda cx, cz, A, B, H: H * np.exp(-(((x - cx) / A) ** 2 + ((z - cz) / B) ** 2)); h = (f(-72, -34, 52, 58, 66) + f(78, 40, 44, 50, 50)) * (.60 + .52 * ridge) + 4.6 * (1 - ss(.40, .64, np.minimum(np.hypot(x + 60, z + 28), np.hypot(x - 66, z - 34)) / S * 1.35 + w)) + n * 1.0 * (1 - ss(.4, .8, rr)) - 5 * ss(.44, .70, rr) - 1.4 * ss(.0, .4, r)
    elif kind == 'hole': d = np.abs(rr - .56); h = 5.6 * (1 - ss(.0, .13, d)) + n * .8 - 5.0 * ss(.07, .2, d) - 27 * (1 - ss(.20, .335, r + .02 * n)); gap = 1 - ss(.10, .24, np.abs(np.abs(a) - 1.6)); h -= 8 * gap * (1 - ss(.10, .25, d))
    elif kind == 'reef': h = -2.6 + 1.9 * n + 1.4 * noise(x, z, 22, 3, seed + 6) + 6.2 * np.exp(-(((x - 30) / 34) ** 2 + ((z + 20) / 26) ** 2)) + 5.2 * np.exp(-(((x + 85) / 20) ** 2 + ((z - 60) / 34) ** 2)); h = np.where(h > 3, 3 + (h - 3) * .4, h)
    else: hill = np.exp(-(((x + 50) / 75) ** 2 + ((z + 30) / 62) ** 2)) * 42 + np.exp(-(((x - 70) / 55) ** 2 + ((z - 40) / 70) ** 2)) * 25; h = (hill * (.62 + .50 * ridge) + 5) * (1 - ss(.35, .72, rr)) + 2.4 * n * (1 - ss(.4, .8, rr)) - 6 * ss(.56, .74, rr)
    crag = (1 - np.abs(noise(x, z, 34, 4, seed + 14))) * 5 + noise(x, z, 13, 3, seed + 15) * .9 - 3; h = h + crag * ss(7, 22, h) * np.clip(hard + (kind == 'karst') * .5, 0, 1); return cliffs(h, x, z, hard, seed + 11) + shore
def pack(h):
    h = np.clip(h, -69.9, 129.9); q = np.round((h + 70) / 200 * 65535).astype(np.int32); d = np.diff(np.concatenate([np.zeros((len(q), 1), np.int32), q], 1), axis=1).astype(np.int16).view(np.uint16); return base64.b64encode(np.concatenate([(d & 255).ravel(), (d >> 8).ravel()]).astype(np.uint8).tobytes()).decode()
tiles = []; W0, WN, WS = (-3288, -4648), 1281, 5; gz, gx = np.mgrid[0:WN, 0:WN] * float(WS); gx += W0[0]; gz += W0[1]; world = np.full((WN, WN), -70., np.float32); world = deep(gx, gz).astype(np.float32)
# land around the bay slides into the sea instead of ending in a cliff
def apron(x, z):
    cx, cz = np.clip(x, -320, 320), np.clip(z, -340, 300); d = np.hypot(x - cx, z - cz); e = map_coordinates(bay, [cz + 340, cx + 320], order=1); k = ss(0, 190, d + 26 * noise(x, z, 90, 3, 9) * ss(0, 60, d)); return e * (1 - k) + deep(x, z) * k + 3 * noise(x, z, 40, 4, 4) * ss(0, 40, d) * (1 - k)
dq = np.hypot(gx - np.clip(gx, -320, 320), gz - np.clip(gz, -340, 300)); world = np.where(dq < 191, apron(gx, gz), world).astype(np.float32); ap = []
def tile(name, x0, z0, n, st, h, kind, tint): tiles.append(dict(name=name, x=x0, z=z0, n=n, s=st, d=pack(h), kind=kind, tint=tint)); return h
AP = 66; st = 8   # four strips of 8 m cells around the bay
for (x0, z0) in [(-848, z) for z in (-868, -340, 188)] + [(320, z) for z in (-868, -340, 188)] + [(-320, 300), (208, 300), (-320, -868), (208, -868)]:
    n = 67; Z, X = np.mgrid[0:n, 0:n] * 8.; X += x0; Z += z0; h = apron(X, Z)
    inside = (np.abs(X) < 319) & (Z > -339) & (Z < 299); h = np.where(inside, -60, h)
    tile('', x0, z0, n, 8, h, 'coast', [1, 1, 1])
MODS = []; mr = np.random.default_rng(31)
# rock to swim through: (model, room it needs, ground depth range, height, scales). Tops stay well under any keel.
RK = dict(rk_hole=(27, (8, 15), 1.5, (1, 1)), rk_tunnel=(21, (15.5, 26), 11, (.9, 1.1)), rk_holes=(11, (13.5, 26), 10.5, (.8, 1.1)), rk_arch=(12, (14, 30), 12, (.8, 1.15)), rk_spire=(6, (25, 52), 20, (.8, 1.2)))
def place(name, h, cx, cz, S, S2, st, X, Z, seed):
    big = S > 150; want = [('rk_hole', 1 if (big and seed % 2 == 0) or name in ("Gull's Rest", 'Lantern Rock', 'Blue Throat', 'The Bone Ring') else 0), ('rk_tunnel', 2 if big else 1), ('rk_holes', 3 if big else 1), ('rk_arch', 3 if big else 1), ('rk_spire', 9 if big else 4)]; mine = []; log = {}
    for k, n in want:
        rad, (lo, hi), top, sc = RK[k]; got = 0
        for q in (1, 2, 3):
            best = []
            for _ in range(700):
                a, r = mr.uniform(0, 6.28), mr.uniform(.62, 1.36) * S; x, z = math.cos(a) * r, math.sin(a) * r
                if any(np.hypot(x - b[1], z - b[2]) < b[3] + rad + 4 for b in mine): continue
                i0, i1, j0, j1 = [int(v) for v in ((z + S2 - rad) / st, (z + S2 + rad) / st + 1, (x + S2 - rad) / st, (x + S2 + rad) / st + 1)]
                if min(i0, j0) < 1 or max(i1, j1) > len(h) - 2: continue
                w = h[i0:i1, j0:j1]; m = w.mean()
                if -m < lo or -m > hi or w.max() > -4.5: continue
                best.append((w.std() + abs(r / S - 1) * 1.5, x, z, m))
            best.sort()
            for _, x, z, m in best:
                if got >= n: break
                if any(np.hypot(x - b[1], z - b[2]) < b[3] + rad + 4 for b in mine): continue
                s = mr.uniform(*sc); s = min(s, (-m - 4.4) / top) if k != 'rk_hole' else 1; d = np.hypot(X - x, Z - z)
                if k == 'rk_hole': t = 1 - ss(rad * .98, rad * 1.7, d); h += (m - .5 + .15 * (h - m) - h) * t; pit = 1 - ss(rad - 6.5, rad - 2.0, d); h += (m - 37 - h) * pit; y = m
                else: t = 1 - ss(rad * .5, rad * 1.15, d); h += (m + .3 * (h - m) - h) * t; y = m
                MODS.append([k, round(cx + x, 2), round(float(y), 2), round(cz + z, 2), round(mr.uniform(0, 6.28), 3), round(float(s), 3)]); mine.append((k, x, z, rad)); got += 1
            if got >= n: break
        log[k] = got
    print('   rocks', log)
for k, x, z, a, s in (('rk_holes', 62, -44, .6, .8), ('rk_tunnel', 58, -222, .3, .92), ('rk_arch', -46, -146, 1.1, .95), ('rk_holes', -120, -262, 2., 1.)): MODS.append([k, x, round(float(bay[z + 340, x + 320]) - .2, 2), z, a, s])   # and four inside the home bay
sites = {}; L = dict(tree=[], boulder=[], stack=[], palm=[], bush=[], weed=[], shell=[], coral=[], cliff=[]); r = np.random.default_rng(5)
KIT = dict(port=dict(palm=30, bush=50, boulder=30, shell=50, weed=60), volcano=dict(palm=26, bush=60, boulder=90, shell=30, weed=40, stack=10), atoll=dict(palm=26, bush=26, boulder=34, shell=120, coral=50, weed=60), fort=dict(palm=20, bush=40, boulder=56, weed=40, stack=6), jungle=dict(palm=165, bush=200, boulder=60, shell=60, weed=50, coral=20), islet=dict(palm=9, bush=14, boulder=20, shell=24, weed=16, coral=6),
 karst=dict(palm=22, bush=50, boulder=44, shell=40, weed=40, stack=4), cove=dict(palm=52, bush=60, boulder=44, shell=70, weed=50, stack=4), mesa=dict(palm=40, bush=70, boulder=80, shell=40, weed=30, stack=5), twin=dict(palm=80, bush=110, boulder=60, shell=60, weed=40), hole=dict(palm=24, bush=24, boulder=30, shell=80, coral=30, weed=40), reef=dict(palm=5, bush=6, boulder=26, shell=70, coral=40, weed=50))
for i, (name, cx, cz, S, kind) in enumerate(ISL):
    st = 2 if S <= 110 else 3; n = -(-int(2 * S * OUT / st) // 32) * 32 + 1; S2 = (n - 1) * st / 2; Z, X = np.mgrid[0:n, 0:n] * float(st) - S2; h = height(kind, X, Z, S, i); q_ = ss(1.27, 1.47, np.hypot(X, Z) / S); h = h * (1 - q_) + deep(X + cx, Z + cz) * q_; h = np.maximum(h, -69); place(name, h, cx, cz, S, S2, st, X, Z, i); tint = dict(volcano=[.36, .34, .36], atoll=[1.1, 1.06, 1.0], hole=[1.12, 1.07, 1.0], fort=[.8, .78, .74], mesa=[1.02, .84, .68], karst=[.88, .94, .92]).get(kind, [1, 1, 1])
    kit = dict(KIT[kind]); kit['tree'] = dict(port=46, volcano=130, atoll=16, fort=46, jungle=330, islet=22, karst=120, cove=170, mesa=120, twin=300, hole=16, reef=2)[kind]; kit['palm'] = 2 if name == 'Two Trees' else kit['palm']; kit = {k: v // 3 for k, v in kit.items()} if kind == 'karst' and S < 150 else kit
    tile(name, cx - S2, cz - S2, n, st, h, kind, tint); hs = map_coordinates(h, [(gz - cz + S2) / st, (gx - cx + S2) / st], order=1, cval=-999); [hs.__setitem__((lambda d: (d > 8) & (d < 29))(np.hypot(gx - m[1], gz - m[3])), m[2]) for m in MODS if m[0] == 'rk_hole' and np.hypot(m[1] - cx, m[3] - cz) < S2]; inn = (np.abs(gx - cx) < S2) & (np.abs(gz - cz) < S2); world = np.where(inn, np.maximum(hs, np.where(world > -34, world, -99)), world).astype(np.float32)
    H_ = lambda x, z: float(map_coordinates(h, [[(z + S2) / st], [(x + S2) / st]], order=1)[0]); slope = lambda x, z: np.hypot(H_(x + 1.5, z) - H_(x - 1.5, z), H_(x, z + 1.5) - H_(x, z - 1.5)) / 3
    clear = [(0, 62, 34)] if kind == 'port' else [(0, 0, 44)] if kind == 'fort' else [(-8, 60, 14), (40, -20, 14)] if kind == 'jungle' else []
    # treasure only goes where a pirate can walk to from the beach
    gz_, gx_ = np.gradient(h, st); walk = (np.hypot(gx_, gz_) < .95) & (h > -1.2); lab, c = label(walk); beach = set(np.unique(lab[walk & (h < 1.0)])) - {0}; reach = np.isin(lab, list(beach)) & (h > 1.8) & (np.hypot(gx_, gz_) < .42); I = np.argwhere(reach); digs = []
    for t in range(4000):
        if len(digs) >= 14 or not len(I): break
        q = I[r.integers(len(I))]; x, z = q[1] * st - S2, q[0] * st - S2
        if all(np.hypot(x - a, z - b) > 11 for a, b in digs) and not any(np.hypot(x - a, z - b) < c_ for a, b, c_ in clear): digs.append((float(x), float(z)))
    sites[name] = dict(x=cx, z=cz, r=S, kind=kind, dig=[[round(cx + a, 1), round(cz + b, 1)] for a, b in digs]); print(name, kind, 'top %.0f' % h.max(), 'land %.0f%%' % (100 * (h > 0).mean()), 'dig', len(digs))
    for k, c in kit.items():
        got = t = 0
        while got < c and t < c * 160:
            t += 1; x, z = r.uniform(-S, S, 2) * .9; y = H_(x, z); s = slope(x, z)
            if any(np.hypot(x - a, z - b) < q for a, b, q in clear): continue
            ok = dict(palm=1.6 < y < 14 and s < .5, tree=3.4 < y < 72 and s < 1.15 and (kind == 'karst' or noise(np.array([x + cx]), np.array([z + cz]), 60, 2, 3)[0] > -.6), bush=2.2 < y < 60 and s < .8, boulder=-7 < y < 50 and s < 1.2, stack=-13 < y < -4, shell=-2 < y < 1.6 and s < .4, weed=-7 < y < -1.2, coral=-6 < y < -1.0, cliff=False)[k]
            if ok: L[k].append([round(float(v), 2) for v in (cx + x, y, cz + z, r.uniform(0, 6.28), r.uniform(.7, 1.25) * (1.25 if k == 'boulder' and kind == 'volcano' else 1))]); got += 1
json.dump(dict(tiles=tiles, sites=sites, mods=MODS, L=L, w=dict(x=W0[0], z=W0[1], n=WN, s=WS, d=pack(world))), open(f'{O}/isles.json', 'w'), separators=(',', ':'))
print(len(MODS), 'rocks'); print(len(tiles), {k: len(v) for k, v in L.items()}, [(t['name'], t['n']) for t in tiles if t['name']], sum(t['n'] ** 2 for t in tiles))
from PIL import Image
ly = np.gradient(world); sh = np.clip(150 + 22 * (ly[1] + ly[0]), 40, 255); land = world > 0; im = np.stack([np.where(land, sh, np.clip(30 + (world + 30) * 3, 0, 150)), np.where(land, sh, np.clip(80 + (world + 30) * 5, 40, 220)), np.where(land, sh * .75, np.clip(120 + (world + 30) * 3, 90, 220))], -1); Image.fromarray(im.astype(np.uint8)).save('/root/t/world.png')
