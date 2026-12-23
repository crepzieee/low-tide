"""Light focused by a rippling surface onto the sea floor: 32 frames of 256x256 that loop in space and time. usage: gen_caustic.py <outdir>"""
import sys, numpy as np; from PIL import Image
R = np.random.default_rng(4); N = 256; P = 1024; F = 32; tau = 2 * np.pi; g = (np.arange(P) + .5) / P; X, Y = np.meshgrid(g, g); W = []
while len(W) < 34:
    k = R.integers(-9, 10, 2); m = np.hypot(*k)
    if 2 <= m <= 9: W.append((k[0], k[1], max(1, round(m ** .5 * .8)) * (1 if R.random() < .8 else -1), R.uniform(0, tau), R.normal(0, 1) / m ** 1.75))
out = np.zeros((4 * N, 8 * N), np.uint8)
for f in range(F):
    gx = np.zeros_like(X); gy = np.zeros_like(X)
    for kx, ky, n, p, a in W: s = np.cos(tau * (kx * X + ky * Y - n * f / F) + p) * a; gx += s * kx; gy += s * ky
    q = .0225; u = ((X - q * gx) % 1) * N - .5; v = ((Y - q * gy) % 1) * N - .5; i = np.floor(u).astype(int); j = np.floor(v).astype(int); a = u - i; b = v - j; H = np.zeros(N * N)
    for di, dj, w in ((0, 0, (1 - a) * (1 - b)), (1, 0, a * (1 - b)), (0, 1, (1 - a) * b), (1, 1, a * b)): H += np.bincount((((j + dj) % N) * N + (i + di) % N).ravel(), w.ravel(), N * N)
    H = H.reshape(N, N) / 16; H = sum(w * np.roll(np.roll(H, dx, 1), dy, 0) for dx, dy, w in ((0, 0, .4), (1, 0, .15), (-1, 0, .15), (0, 1, .15), (0, -1, .15))); out[(f >> 3) * N:(f >> 3) * N + N, (f & 7) * N:(f & 7) * N + N] = np.clip(np.sqrt(H / 6), 0, 1) * 255
    if f == 0: print('mean', H.mean(), 'p5', np.percentile(H, 5), 'p99', np.percentile(H, 99))
Image.fromarray(out).save(sys.argv[1] + '/caustic.webp', quality=82); Image.fromarray(out[:256, :512]).save('/tmp/c.png')
