"""Adds the dinosaurs' island to isles.json without touching any other. Run after gen_world.py. usage: gen_valley.py <isles.json> [map.png]
A bowl of plain inside a ring of cliffs that opens toward home. Lagoon by the sea, meadow, bone field, and a rock with a nest on top."""
import sys, os, json, math, base64, tempfile, numpy as np
J = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HERE, 'gen_world.py')).read(); tmp = tempfile.NamedTemporaryFile(suffix='.bin', delete=False); np.zeros((641, 641), np.float32).tofile(tmp.name); keep = sys.argv; sys.argv = ['x', tmp.name, '/tmp']; exec(src[:src.index('tiles = []')]); sys.argv = keep; os.unlink(tmp.name)
NAME, CX, CZ, S, SEED = 'Thunderfoot', -780, 1150, 270, 34; D = json.load(open(J)); D['tiles'] = [t for t in D['tiles'] if t['name'] != NAME]; old = D['sites'].pop(NAME, None)
def unpack(d, n): b = np.frombuffer(base64.b64decode(d), np.uint8).astype(np.int64); q = (b[:n * n] | b[n * n:] << 8).reshape(n, n); return (np.cumsum(q, 1) & 65535) / 65535 * 200 - 70
W = D['w']; WN, WS = W['n'], W['s']; world = unpack(W['d'], WN); gz, gx = np.mgrid[0:WN, 0:WN] * float(WS); gx += W['x']; gz += W['z']
A0 = math.atan2(60 - CZ, 0 - CX); ca, sa = math.cos(A0), math.sin(A0); XZ = lambda u, v: (u * ca - v * sa, u * sa + v * ca)   # u toward home, v to its left hand
ZONES = dict(rex=(-78, 62, 30, 8.2), trike=(52, 84, 31, 7.4), spino=(92, -58, 34, -.10), nest=(-62, -84, 19, 27.0), land=(150, 26, 18, 2.6), mid=(20, 0, 26, 7.6))
def valley(x, z):
    r = np.hypot(x, z) / S; a = np.arctan2(z, x); u = x * ca + z * sa; v = -x * sa + z * ca; n = noise(x, z, 70, 5, SEED + 3); w = np.clip(noise(x, z, S * .9, 4, SEED), -1.6, 1.8) * .10 * ss(.08, .4, r); rr = r + w * (1 - ss(1.0, 1.3, r)); g = np.abs(np.arctan2(np.sin(a - A0), np.cos(a - A0))); ridge = 1 - np.abs(noise(x, z, 60, 4, SEED + 5))
    lumps = noise(x, z, 38, 4, SEED + 8); wall = r + .10 * np.clip(noise(x, z, S * .8, 4, SEED + 12), -1.5, 1.5) + .022 * noise(x, z, 30, 3, SEED + 30); shelf = -8.5 * ss(.66, .88, rr) - 7.5 * ss(.90, 1.12, rr) + (1.5 * lumps + 1.3 * noise(x, z, 14, 3, SEED + 9)) * ss(.76, .90, rr) * (1 - ss(1.2, 1.4, r)); sea = shelf - 3 * np.abs(noise(x, z, 26, 2, SEED + 32)) * ss(.90, 1.0, r) * (1 - ss(1.12, 1.25, r)) - 15 * ss(1.09, 1.15, wall) - 14 * ss(1.24, 1.32, wall)
    h = 8.4 * (1 - ss(.46, .74, rr)) + 1.2 * n * (1 - ss(.5, .74, rr)) + 2.6 * ss(.2, 1.3, noise(x, z, 55, 3, SEED + 2)) * (1 - ss(.35, .55, rr)); G = ss(.80, 1.22, g + .10 * noise(x, z, 60, 3, SEED + 6))
    H = (44 + 13 * noise(x, z, 85, 3, SEED + 7)) * (.68 + .44 * ridge); d = rr - .615; ring = np.exp(-(np.clip(-d - .02, 0, 9) / .070) ** 2) * np.exp(-(np.clip(d - .015, 0, 9) / .072) ** 2); h = h + np.clip(H, 16, 78) * ring * G; hard = G * ss(.40, .50, rr)
    crag = (1 - np.abs(noise(x, z, 34, 4, SEED + 14))) * 5 + noise(x, z, 13, 3, SEED + 15) * .9 - 3; h = h + crag * ss(9, 22, h) * hard; h = cliffs(h, x, z, hard, SEED + 11)
    # the nest: a table of rock with one way up
    U, V, R, Y = ZONES['nest']; q = np.hypot(u - U, v - V) + 1.6 * noise(x, z, 22, 3, SEED + 40); k = 1 - ss(R, R + 7, q); h = h * (1 - k) + np.maximum(h, Y) * k; h = np.where(np.hypot(u - U, v - V) < R - 3, h * .1 + Y * .9, h)
    e0, e1 = (U + 13, V + 15), (U + 58, V + 44); L = math.hypot(e1[0] - e0[0], e1[1] - e0[1]); t = ((u - e0[0]) * (e1[0] - e0[0]) + (v - e0[1]) * (e1[1] - e0[1])) / L / L; off = np.abs((u - e0[0]) * (e1[1] - e0[1]) - (v - e0[1]) * (e1[0] - e0[0])) / L; k = (1 - ss(4.2, 9, off)) * ss(-.12, .0, t) * (1 - ss(1.0, 1.12, t)); h = h * (1 - k) + (Y + (8.2 - Y) * np.clip(t, 0, 1)) * k
    for K in ('rex', 'trike', 'mid'): U, V, R, Y = ZONES[K]; k = 1 - ss(R, R + 20, np.hypot(u - U, v - V)); h = h * (1 - k) + (Y + .25 * n) * k
    U, V, R, Y = ZONES['spino']; q = np.hypot(u - U, (v - V) * 1.12) + 2.2 * noise(x, z, 30, 3, SEED + 41); k = 1 - ss(R - 1, R + 17, q); h = h * (1 - k) + (Y - .5 * (1 - ss(5, 16, q))) * k
    c = np.abs(v - V - 7 * np.sin((u - U) / 30) + .06 * (u - U)); k = (1 - ss(7, 19, c)) * ss(U, U + 14, u); h = h * (1 - k) + np.minimum(h, -2.3) * k; return h + sea
st = 3; n = -(-int(2 * S * OUT / st) // 32) * 32 + 1; S2 = (n - 1) * st / 2; Z, X = np.mgrid[0:n, 0:n] * float(st) - S2; h = valley(X, Z); q_ = ss(1.27, 1.47, np.hypot(X, Z) / S); h = np.maximum(h * (1 - q_) + deep(X + CX, Z + CZ) * q_, -69)
D['tiles'].append(dict(name=NAME, x=CX - S2, z=CZ - S2, n=n, s=st, d=pack(h), kind='valley', tint=[.95, 1.0, .86])); H_ = lambda x, z: float(map_coordinates(h, [[(z + S2) / st], [(x + S2) / st]], order=1)[0]); slope = lambda x, z: math.hypot(H_(x + 1.5, z) - H_(x - 1.5, z), H_(x, z + 1.5) - H_(x, z - 1.5)) / 3
inn = (np.abs(gx - CX) < S2) & (np.abs(gz - CZ) < S2); hs = map_coordinates(h, [(gz - CZ + S2) / st, (gx - CX + S2) / st], order=1, cval=-999); base = deep(gx, gz); world = np.where(inn, hs, world); D['w']['d'] = pack(world)
Z_ = {k: [round(CX + XZ(q[0], q[1])[0], 1), round(H_(*XZ(q[0], q[1])), 2), round(CZ + XZ(q[0], q[1])[1], 1), q[2]] for k, q in ZONES.items()}; free = lambda x, z, m=0: all(math.hypot(CX + x - q[0], CZ + z - q[2]) > q[3] + m for k, q in Z_.items() if k != 'mid') and math.hypot(CX + x - Z_['mid'][0], CZ + z - Z_['mid'][2]) > 12
# the ramp, the way in from the beach, and the two paths across stay open
P = [XZ(u, v) for u, v in ((150, 26), (90, 22), (20, 0), (-4, -40), (-49, -69))], [XZ(u, v) for u, v in ((20, 0), (52, 84))], [XZ(u, v) for u, v in ((20, 0), (-78, 62))], [XZ(u, v) for u, v in ((60, 12), (92, -58))]
def path(x, z):
    b = 99.
    for l in P:
        for (ax, az), (bx, bz) in zip(l, l[1:]): t = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1); b = min(b, math.hypot(x - ax - (bx - ax) * t, z - az - (bz - az) * t))
    return b
r = np.random.default_rng(34); L = D['L']; box = lambda e: abs(e[0] - CX) < S2 and abs(e[2] - CZ) < S2
for k in L: L[k] = [e for e in L[k] if not box(e)]
KIT_ = dict(tree=250, palm=60, bush=170, boulder=70, shell=60, weed=70, stack=6, coral=14)
for k, c in KIT_.items():
    got = t = 0
    while got < c and t < c * 200:
        t += 1; x, z = r.uniform(-S, S, 2) * .92; y = H_(x, z); s = slope(x, z)
        if y > 0 and k not in ('shell',) and (not free(x, z, 3 if k in ('boulder', 'tree') else 0) or path(x, z) < (6 if k in ('tree', 'boulder', 'palm') else 3)): continue
        if dict(palm=1.6 < y < 9 and s < .5, tree=4 < y < 66 and s < 1.1 and noise(np.array([x + CX]), np.array([z + CZ]), 60, 2, 3)[0] > -.5, bush=2.2 < y < 55 and s < .8, boulder=-6 < y < 50 and s < 1.2, stack=-13 < y < -5, shell=-1.5 < y < 1.6 and s < .4, weed=-7 < y < -1.4, coral=-6 < y < -1.8)[k]: L[k].append([round(float(v), 2) for v in (CX + x, y, CZ + z, r.uniform(0, 6.28), r.uniform(.7, 1.25))]); got += 1
gy, gx_ = np.gradient(h, st); sl = np.hypot(gx_, gy); walk = (sl < .95) & (h > -1.2); lab, c = label(walk); beach = lab[tuple(int(round((v + S2) / st)) for v in (XZ(110, 20)[1], XZ(110, 20)[0]))]; print('landing', beach, H_(*XZ(150, 26)), H_(*XZ(110, 20))); I = np.argwhere((lab == beach) & (lab > 0) & (h > 1.8) & (sl < .42)); digs = []
for t in range(9000):
    if len(digs) >= 14 or not len(I): break
    q = I[r.integers(len(I))]; x, z = q[1] * st - S2, q[0] * st - S2
    if free(x, z, 5) and all(math.hypot(x - a, z - b) > 12 for a, b in digs): digs.append((float(x), float(z)))
D['sites'][NAME] = dict(x=CX, z=CZ, r=S, kind='valley', dig=[[round(CX + a, 1), round(CZ + b, 1)] for a, b in digs])
for k in ('nest', 'rex', 'trike', 'mid', 'land'): i, j = [int(round((v + S2) / st)) for v in (Z_[k][2] - CZ, Z_[k][0] - CX)]; print(k, Z_[k], 'reached on foot' if lab[i, j] == beach else 'CUT OFF')
print('lagoon', Z_['spino'], 'open toward', round(A0, 3), 'top %.0f' % h.max(), 'land %.0f%%' % (100 * (h > 0).mean()), 'dig', len(digs), 'n', n); json.dump(D, open(J, 'w'), separators=(',', ':'))
if len(sys.argv) > 2:
    from PIL import Image
    s = np.clip(150 + 40 * (gx_ + gy), 40, 255); ld = h > 0; im = np.stack([np.where(ld, s * np.clip(.7 + h / 90, 0, 1.2), 30), np.where(ld, s, np.clip(120 + h * 4, 40, 200)), np.where(ld, s * .6, np.clip(170 + h * 3, 80, 230))], -1).clip(0, 255).astype(np.uint8)
    for k, q in Z_.items(): i, j = int((q[2] - CZ + S2) / st), int((q[0] - CX + S2) / st); im[max(0, i - 2):i + 3, max(0, j - 2):j + 3] = (255, 0, 0)
    Image.fromarray(im).resize((n * 3, n * 3)).save(sys.argv[2])
