"""Shared world layout. Godot axes: x right, y up, -z out to sea. High tide = y 0."""
import numpy as np
from scipy.ndimage import gaussian_filter
X0, X1, Z0, Z1 = -320, 320, -340, 300
SHIP = dict(x=38., z=-98., yaw=-62., roll=13., pitch=-3.)
CAVE = dict(x=-128., z=-66.)
WHALE = dict(x=92., z=2., yaw=35.)
SLOOP = dict(x=-52., z=30., yaw=200.)
TOWER = dict(x=-28., z=-196.)
ARCH = dict(x=128., z=-168.)
CAMP = dict(x=0., z=196.)
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def fn(n, seed, beta, lo, hi=None):
    r = np.random.default_rng(seed); f = np.fft.rfft2(r.standard_normal((n, n)))
    k = np.hypot(np.fft.fftfreq(n, 1 / n)[:, None], np.fft.rfftfreq(n, 1 / n)[None])
    a = np.where(k >= lo, np.maximum(k, .5) ** (-beta / 2 - .5), 0) * (np.exp(-(k / hi) ** 4) if hi else 1)
    o = np.fft.irfft2(f * a, s=(n, n)); return o / o.std()
def build():
    n = 641; x = np.linspace(X0, X1, n); z = np.linspace(Z0, Z1, n); X, Z = np.meshgrid(x, z)
    a = fn(n, 1, 3, 2, 14); b = fn(n, 2, 2.6, 6, 60); c = fn(n, 3, 2.2, 20); w = fn(n, 4, 3, 1, 8)
    zz = Z + 7 * w + 3 * a
    base = np.interp(zz, [-345, -300, -220, -120, -40, 40, 90, 122, 142, 160, 182, 235, 300],
                         [-30, -23, -19, -16, -12, -7, -2.6, .3, 3.2, 9, 14.5, 18, 27])
    base = gaussian_filter(base, 4)
    land = ss(120, 175, zz)
    h = base + a * (.55 + 1.0 * land) + b * .16 + c * .035
    # drainage channels winding out to sea
    for sx, amp, ph, dep in ((-30, 34, .4, 1.5), (70, 26, 2.1, 1.2)):
        cx = sx + amp * np.sin(Z * .021 + ph) + 9 * np.sin(Z * .063 + ph * 2)
        h -= dep * np.exp(-((X - cx) / 5.5) ** 2) * ss(112, 70, Z)
    # side cliffs and headlands
    ax = np.abs(X) + 11 * w + 5 * b + .8 * c - 14 * ss(60, 200, Z)
    cl = ss(196, 236, ax) * ss(-262, -205, Z + 12 * a)
    ch = 24 + 7 * a + 3 * b + 8 * ss(100, 260, Z)
    terr = np.round(ch / 1 * 0 + (h + (ch - h) * cl) / 5) * 5
    h2 = h + (ch - h) * cl; h = h2 + (terr - h2) * .35 * cl * (1 - cl) * 4 + c * .14 * cl
    def flat(cx, cz, r0, r1, y, k=1.):
        nonlocal h
        m = ss(r1, r0, np.hypot(X - cx, Z - cz)) * k; h = h + (y + .12 * b - h) * m
    flat(SHIP['x'], SHIP['z'], 26, 52, -15.6); flat(CAVE['x'], CAVE['z'], 38, 62, -12.6); flat(CAMP['x'], CAMP['z'], 14, 34, 14.6)
    flat(WHALE['x'], WHALE['z'], 12, 26, -9.6); flat(SLOOP['x'], SLOOP['z'], 7, 18, -8.2); flat(TOWER['x'], TOWER['z'], 14, 30, -18.4)
    flat(CAVE['x'], CAVE['z'], 24, 37, -16.5)
    # path from camp down to beach
    px = 10 * np.sin((Z - 196) * .05); m = np.exp(-((X - px) / 3.2) ** 2) * ss(196, 180, Z) * ss(112, 130, Z)
    tgt = np.interp(Z, [115, 135, 185], [.6, 3.2, 14.6]); h = h + (tgt - h) * m
    # tide pools
    r = np.random.default_rng(12); pools = []
    keep = [(SHIP['x'], SHIP['z'], 40), (CAVE['x'], CAVE['z'], 50), (WHALE['x'], WHALE['z'], 20), (SLOOP['x'], SLOOP['z'], 14), (TOWER['x'], TOWER['z'], 18)]
    pools_xy = [(18., -58., 9.), (62., -66., 7.), (4., -118., 8.), (-78., -52., 9.)]
    while len(pools_xy) < 40:
        q = (r.uniform(-175, 175), r.uniform(-215, 78), r.uniform(3, 10.5))
        if all(np.hypot(q[0] - k[0], q[1] - k[1]) > k[2] + q[2] for k in keep) and all(np.hypot(q[0] - p[0], q[1] - p[1]) > q[2] + p[2] + 5 for p in pools_xy): pools_xy.append(q)
    wet = np.zeros_like(h)
    for cx, cz, rad in pools_xy:
        th = np.arctan2(Z - cz, X - cx); R = rad * (1 + .18 * np.sin(3 * th + cx) + .1 * np.sin(5 * th + cz)); d = np.hypot(X - cx, Z - cz) / R
        ring = (d > .9) & (d < 1.15); lv = h[ring].min() + .02
        rim = ss(1.7, 1.0, d); h = h + (np.maximum(h, lv + .06) - h) * 0 + (np.clip(h, lv - .3, lv + .35) - h) * rim
        h = np.where(d < 1.0, np.minimum(h, lv - (rad * .13) * (1 - d ** 2) - .02), h)
        pools.append([cx, float(lv - .05), cz, float(rad * 1.45)]); wet = np.maximum(wet, ss(1.9, .9, d))
    gy, gx = np.gradient(h); slope = np.hypot(gx, gy)
    rock = np.clip(ss(.62, 1.05, slope + .1 * c) + .0, 0, 1)
    weed = np.clip(ss(.35, 1.5, fn(n, 9, 2.3, 5, 90) + .35 * b) * ss(5, -4, h), 0, 1)
    grass = ss(3.6, 6.5, h + 1.1 * a) * (1 - rock)
    grass *= 1 - .95 * np.exp(-((X - px) / 2.2) ** 2) * ss(200, 190, Z) - 0; grass *= ss(4, 9, np.hypot(X - CAMP['x'], Z - CAMP['z']))
    return X, Z, h.astype(np.float32), np.dstack([wet, rock, weed, np.clip(grass, 0, 1)]).astype(np.float32), pools
def sampler(h):
    from scipy.ndimage import map_coordinates
    return lambda x, z: map_coordinates(h, [np.atleast_1d(np.asarray(z, float)) - Z0, np.atleast_1d(np.asarray(x, float)) - X0], order=1, mode='nearest')
