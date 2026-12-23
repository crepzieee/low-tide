import sys, numpy as np
from texlib import *
O = sys.argv[1]; which = sys.argv[2:]; N = 2048

def sand():   # tile = 4 m, wave ripples with grain
    X, Y = grid(N)
    w = fnoise(N, 1, 3.2, 1, 12) * .013 + fnoise(N, 2, 3, 5, 40) * .0025
    ph = (Y + w) * 26 + .5 * np.sin(2 * np.pi * X)
    f = ph % 1
    rip = np.where(f < .68, np.sin(f / .68 * np.pi / 2) ** 1.5, np.cos((f - .68) / .32 * np.pi / 2) ** 1.2)
    # forks: a second family fades in through a mask
    f2 = ((Y + w * .7 + .02 * np.sin(2 * np.pi * (X * 2))) * 23 + X * 2) % 1
    rip2 = np.sin(f2 * np.pi) ** 1.4
    m = ss(-.3, .6, fnoise(N, 3, 3, 2, 9))
    rip = mix(rip, rip2, m) * (.45 + .55 * n01(fnoise(N, 4, 3, 1, 6)))
    grain = fnoise(N, 5, .2, 200); lump = fnoise(N, 6, 2, 8, 200)
    d, i = worley(N, 900, 7, 1); r = np.random.default_rng(8).random(900)
    peb = np.sqrt(np.clip(1 - (d[..., 0] / (.10 + .13 * r[i[..., 0]])) ** 2, 0, 1)) * (r[i[..., 0]] > .93) * .75
    h = rip * .010 + lump * .0009 + grain * .00022 + peb * .006
    c = mix(col('8d7656'), col('c9b48c'), n01(rip * 1.6 - .6 + lump * .5, 1.6))
    c = c * (1 + .10 * grain[..., None])
    dark = fnoise(N, 9, 1, 60) > 2.1
    c = mix(c, col('3c3128'), dark * .7)
    pc = np.stack([col(h) for h in ('e8dfcf', '6b5f55', 'b98f70', '3f3a38')])[(r * 997).astype(int) % 4][i[..., 0]]
    c = mix(c, pc, (peb > .05) * 1.0)
    save('sand', c, h, .82 - .25 * peb + .04 * grain, 1.0, O)

def rock():   # tile = 5 m, layered dark coastal rock
    wx = fnoise(N, 11, 2.6, 2, 40); wy = fnoise(N, 12, 2.6, 2, 40)
    base = fnoise(N, 13, 2.4, 1)
    rid = 1 - np.abs(fnoise(N, 14, 2.3, 2, 300)) / 1.6
    d, i = worley(N, 34, 15, 2, wx * .018, wy * .018); r = np.random.default_rng(16).random((34, 3))
    facet = r[i[..., 0], 0] * .5 + (r[i[..., 0], 1] - .5) * grid(N)[0] * 0
    crack = ss(0, .07, d[..., 1] - d[..., 0])
    d2, _ = worley(N, 420, 17, 2, wx * .012, wy * .012); c2 = ss(0, .09, d2[..., 1] - d2[..., 0])
    X, Y = grid(N); strata = np.sin(2 * np.pi * (Y * 14 + wx * .22)) * .5 + np.sin(2 * np.pi * (Y * 37 + wy * .3)) * .25
    pits = -np.clip(fnoise(N, 18, 1.2, 40, 500) - 1.1, 0, 2)
    fine = fnoise(N, 19, 1.3, 60)
    h = base * .012 + rid * .012 + facet * .016 + crack * .007 + c2 * .004 * n01(wx) + strata * .0035 + pits * .004 + fine * .0009
    t = n01(base * .6 + rid * .5 + fine * .35)
    c = mix(col('39352f'), col('8d8372'), t)
    c = mix(c, col('7a5a3c'), .55 * ss(.4, 1.6, fnoise(N, 20, 2.2, 2, 90)))
    c = mix(c, col('a9a493'), .5 * ss(.9, 2, fnoise(N, 21, 1.6, 6)))
    c = c * (.68 + .32 * crack)[..., None] * (.75 + .25 * c2)[..., None]
    save('rock', c, h, .78 + .06 * fine - .1 * n01(base), 1.0, O)

def wood():   # tile = 2 m, 8 planks along X, sea-rotted
    P = 8; X, Y = grid(N); py = Y * P; pi = np.floor(py).astype(int); v = py % 1
    r = np.random.default_rng(31).random((P, 6))
    g = fnoise(N, 32, 1.5, 3, None, (.07, 1.0))  # stretched along X
    g = fnoise(N, 32, 1.4, 2, None, (1.0, 14.0))
    big = fnoise(N, 33, 2.6, 1, 30, (1.0, 5.0)); fine = fnoise(N, 34, .8, 60, None, (1.0, 22.0))
    knots = np.zeros((N, N), np.float32); ks = np.random.default_rng(35)
    for _ in range(15):
        kx, ky = ks.random(2); dx = np.abs((X - kx + .5) % 1 - .5); dy = np.abs((Y - ky + .5) % 1 - .5)
        knots += np.exp(-((dx / .022) ** 2 + (dy / .009) ** 2))
    rings = np.sin((v * 9 + big * 1.6 + knots * 7 + r[pi, 0] * 20) * 2 * np.pi * .8) * .5 + .5
    edge = np.minimum(v, 1 - v); gap = ss(.012, .055 , edge + .012 * g * .5)
    butt = np.ones((N, N), np.float32)
    for p in range(P):
        for o in (0, .5):
            q = np.abs((X - r[p, 1] - o + .5) % 1 - .5); butt = np.where(pi == p, np.minimum(butt, ss(.0008, .0035, q + .0006 * g)), butt)
    split = np.clip(g - 1.35, 0, 2)
    nails = np.zeros((N, N), np.float32)
    for p in range(P):
        for o in (0, .5):
            for s in (-1, 1):
                for yy in (.25, .75):
                    dx = np.abs((X - (r[p, 1] + o + s * .018) + .5) % 1 - .5); dy = np.abs(Y - (p + yy) / P)
                    nails = np.maximum(nails, ss(.0062, .0045, np.hypot(dx, dy)))
    h = gap * .009 + butt * .006 + (rings * .0012 + g * .0008 + fine * .0004) - split * .004 + r[pi, 2] * .004 + nails * .002
    t = n01(rings * 1.3 - .6 + g * .55 + big * .5, 2)
    c = mix(col('2b1d12'), col('86694a'), t); c = c * (.65 + .6 * r[pi, 3])[..., None]
    c = mix(c, col('7f8074'), .42 * ss(-.4, 1.6, big + .5 * g)); c = mix(c, col('2a3a1c'), .45 * ss(.7, 1.8, fnoise(N, 36, 2.2, 2, 100)))
    c = c * (.12 + .88 * gap * butt)[..., None] * (1 - .55 * np.clip(split, 0, 1))[..., None]
    c = mix(c, col('4a2412'), nails * .85); c = mix(c, col('3c1d0e'), .5 * blur(nails, 14) * 1.0)
    save('wood', c, h, .74 + .08 * fine - .05 * t, 1.0, O)

def crust():  # tile = 1.5 m, barnacles + weed over anything that lives underwater
    h = np.zeros((N, N), np.float32); c = np.zeros((N, N, 3), np.float32) + col('4b4a3a')
    fine = fnoise(N, 41, 1.2, 40); lump = fnoise(N, 42, 2.4, 3)
    c = mix(c, col('6a6b45'), n01(lump)); h += lump * .002 + fine * .0006
    for k, (cnt, sd) in enumerate(((2600, 43), (700, 44))):
        d, i = worley(N, cnt, sd, 1); r = np.random.default_rng(sd + 9).random((cnt, 3)); s = 1 / np.sqrt(cnt)
        rad = .18 + .26 * r[i[..., 0], 0]; q = d[..., 0] / rad; on = (q < 1) & (r[i[..., 0], 1] > .35)
        dome = np.clip(1 - q, 0, 1); cone = np.minimum(dome / .55, 1) - ss(.62, .8, dome) * .75
        hh = cone * rad * s * .85
        top = np.where(on, hh, 0); m = on & (top > .0004)
        cc = mix(col('8b8674'), col('ddd6c2'), np.clip(cone + .2 * fine, 0, 1)); cc = cc * (.7 + .5 * r[i[..., 0], 2])[..., None]
        cc = mix(cc, col('1b1712'), ss(.66, .82, dome))
        c = np.where(m[..., None], cc, c); h = np.where(m, h * .4 + top, h - .0004)
    save('crust', c, h, .72 + .05 * fine, 1.0, O)

def ground(): # tile = 4 m, headland turf and soil
    a = fnoise(N, 51, 1.7, 2); f = fnoise(N, 52, .7, 90); b = fnoise(N, 53, 2.4, 1, 60)
    c = mix(col('3c4a20'), col('7d8142'), n01(a + .6 * f)); c = mix(c, col('6d5a3a'), ss(.2, 1.2, b)); c = mix(c, col('a99a62'), .6 * ss(.8, 2, f + a * .4))
    save('ground', c, a * .004 + f * .0012 + b * .004, .9 + .02 * f, 1.0, O)

def foam():   # single channel web foam, packed RGB = three densities
    wx = fnoise(1024, 61, 2.6, 2, 40) * .02; wy = fnoise(1024, 62, 2.6, 2, 40) * .02; o = []
    for cnt, sd in ((60, 63), (260, 64), (1100, 65)):
        d, _ = worley(1024, cnt, sd, 2, wx, wy); o.append(1 - ss(0, .34, d[..., 1] - d[..., 0]))
    n = n01(fnoise(1024, 66, 1.4, 3))
    a = np.clip(o[0] * .8 + o[1] * .5, 0, 1) * (.5 + .8 * n); b = np.clip(o[1] * .8 + o[2] * .5, 0, 1) * (.5 + .8 * n)
    Image.fromarray((np.clip(np.dstack([a, b, n, n01(fnoise(1024, 67, 2.4, 1))]), 0, 1) * 255).astype(np.uint8)).save(f'{O}/foam.png')

def noise():  # RGBA tiling noise used by sky, fog and wetness masks
    a = [n01(fnoise(1024, 70 + i, b, l)) for i, (b, l) in enumerate(((2.2, 2), (2.2, 3), (1.6, 6), (2.8, 1)))]
    d, _ = worley(1024, 90, 79, 1, a[0] * .05, a[1] * .05); a[2] = np.clip(1 - d[..., 0], 0, 1) * .6 + a[2] * .4
    Image.fromarray((np.dstack(a) * 255).astype(np.uint8)).save(f'{O}/noise.png')

def metal():  # tile = 1 m, tarnished metal; tint in material
    a = fnoise(1024, 81, 1.8, 2); f = fnoise(1024, 82, .8, 60); s = fnoise(1024, 83, 1, 3, None, (1, 18))
    t = n01(a * .8 + f * .3); c = mix(col('6e6a62'), col('e8e6e0'), t); save('metal', c, a * .002 + f * .0005 + s * .0004, .5 - .22 * t + .05 * s, 1.0, O)

def timber(): # tile = 2 m, one continuous board: grain, checks, rot. Individual planks are real geometry.
    X, Y = grid(N); g = fnoise(N, 132, 1.4, 2, None, (1.0, 14.0)); big = fnoise(N, 133, 2.6, 1, 30, (1.0, 5.0)); fine = fnoise(N, 134, .8, 60, None, (1.0, 22.0))
    knots = np.zeros((N, N), np.float32); ks = np.random.default_rng(135)
    for _ in range(12):
        kx, ky = ks.random(2); dx = np.abs((X - kx + .5) % 1 - .5); dy = np.abs((Y - ky + .5) % 1 - .5); knots += np.exp(-((dx / .024) ** 2 + (dy / .010) ** 2))
    rings = np.sin((Y * 60 + big * 1.7 + knots * 6) * 2 * np.pi) * .5 + .5; split = np.clip(g - 1.15, 0, 2)
    worm = (worley(N, 5000, 136, 1)[0][..., 0] < .085) * ss(.3, 1.2, fnoise(N, 137, 2.4, 1))
    h = rings * .0014 + g * .0011 + fine * .0005 - split * .006 - worm * .003
    t = n01(rings * 1.2 - .6 + g * .6 + big * .5, 2)
    c = mix(col('33241a'), col('8f7456'), t); c = mix(c, col('83857a'), .45 * ss(-.4, 1.6, big + .5 * g)); c = mix(c, col('2c3a1e'), .40 * ss(.8, 1.9, fnoise(N, 138, 2.2, 2, 100)))
    c = c * (1 - .7 * np.clip(split * 1.4, 0, 1))[..., None] * (1 - .6 * worm)[..., None] * (1 - .35 * np.clip(knots, 0, 1))[..., None]
    save('timber', c, h, .74 + .08 * fine - .05 * t, 1.0, O)

for w in which: globals()[w]()
