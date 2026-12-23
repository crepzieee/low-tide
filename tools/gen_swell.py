"""The open sea. Bakes a looping choppy ocean (Tessendorf's method) with foam that is born on folding crests, spreads and thins with age, and a foam texture of lace, froth and loose bubbles.
usage: gen_swell.py <out dir>   writes swell_d.webp (displacement), swell_s.webp (slope + foam), lace.webp"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
O = sys.argv[1]; N, T, L, LOOP, RD, RS = 256, 64, 128.0, 16.0, 5.0, 1.6
rng = np.random.default_rng(11); g = 9.81
k1 = np.fft.fftfreq(N, 1 / N) * 2 * np.pi / L; kx, kz = np.meshgrid(k1, k1); k = np.hypot(kx, kz); k[0, 0] = 1
wind = np.array([.35, 1.0]); wind /= np.linalg.norm(wind); Lp = 8.6
c = (kx * wind[0] + kz * wind[1]) / k
P = np.exp(-1 / (k * Lp) ** 2) / k ** 3.85 * (np.abs(c) ** 2 * .8 + .2) * np.where(c < 0, .10, 1) * np.exp(-(k * .20) ** 2); P[0, 0] = 0
h0 = (rng.standard_normal((N, N)) + 1j * rng.standard_normal((N, N))) * np.sqrt(P / 2); h0m = np.conj(np.roll(h0[::-1, ::-1], 1, (0, 1)))
w0 = 2 * np.pi / LOOP; w = np.maximum(np.round(np.sqrt(g * k) / w0), 1) * w0
def field(t):
    h = h0 * np.exp(-1j * w * t) + h0m * np.exp(1j * w * t); f = lambda a: np.fft.ifft2(a).real * N * N
    return f(h), f(-1j * kx / k * h), f(-1j * kz / k * h), f(1j * kx * h), f(1j * kz * h), f(kx * kx / k * h), f(kz * kz / k * h), f(kx * kz / k * h)
sc = .88 / field(0)[0].std(); lam = 1.3; D = np.zeros((T, N, N, 3), np.float32); S = np.zeros_like(D); foam = np.zeros((N, N))
gx, gz = np.meshgrid(np.arange(N), np.arange(N))
for pas in range(3):
    for i in range(T):
        h, dx, dz, sx, sz, jxx, jzz, jxz = [a * sc for a in field(i * LOOP / T)]
        J = (1 - lam * jxx) * (1 - lam * jzz) - (lam * jxz) ** 2
        old = map_coordinates(gaussian_filter(foam, .55, mode='wrap'), [gz - wind[1] * .28, gx - wind[0] * .28], order=1, mode='grid-wrap')
        foam = np.maximum(old * .948, np.clip((.56 - J) * 1.9, 0, 1))
        if pas == 2: D[i] = np.dstack([-dx * lam, h, -dz * lam]); S[i] = np.dstack([sx, sz, foam])
print('height', D[..., 1].min(), D[..., 1].max(), 'side', np.abs(D[..., [0, 2]]).max(), 'slope', np.abs(S[..., :2]).max(), S[..., :2].std(), 'foam', S[..., 2].mean(), (S[..., 2] > .5).mean())
atlas = lambda a: a.reshape(8, 8, *a.shape[1:]).swapaxes(1, 2).reshape(8 * a.shape[1], 8 * a.shape[2], 3)
b8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype(np.uint8)
Image.fromarray(b8(atlas(D[:, ::2, ::2]) / RD * .5 + .5)).save(f'{O}/swell_d.webp', lossless=True, method=4)
Image.fromarray(b8(atlas(np.concatenate([S[..., :2] / RS * .5 + .5, S[..., 2:]], -1)))).save(f'{O}/swell_s.webp', quality=88, method=4)
# foam: every layer tiles
M = 1024; r = np.random.default_rng(3); yy, xx = np.mgrid[0:M, 0:M] / M
def noise(f, s):
    q = np.random.default_rng(s).standard_normal((M, M)); K = np.hypot(*np.meshgrid(np.fft.fftfreq(M, 1 / M), np.fft.fftfreq(M, 1 / M))); a = np.fft.ifft2(np.fft.fft2(q) * np.exp(-((K - f) / (f * .5)) ** 2)).real; return a / a.std()
def cells(n, warp, s, wf=5):
    u = np.random.default_rng(s).random((n, 2)); q = np.stack([xx + warp * noise(wf, s + 50), yy + warp * noise(wf, s + 60)], -1) % 1; d, _ = cKDTree(u, boxsize=1).query(q.reshape(-1, 2) % 1, k=2, workers=-1); return (d[:, 1] - d[:, 0]).reshape(M, M) * n ** .5, d[:, 0].reshape(M, M) * n ** .5
a, _ = cells(70, .035, 1); b, _ = cells(420, .012, 2, 9); e, _ = cells(2600, .004, 3, 20)
thin = .5 + .5 * np.clip(noise(4, 7) * .6 + .2, -1, 1)                                       # threads swell and die away
lace = np.clip(np.exp(-(a / (.05 + .10 * thin)) ** 1.2) * (.35 + .65 * thin) + np.exp(-(b / .13) ** 1.2) * .62 * np.clip(noise(6, 8) * .5 + .45, 0, 1) + np.exp(-(e / .2) ** 1.2) * .22 * np.clip(noise(8, 9) * .5 + .3, 0, 1), 0, 1)
f1, _ = cells(1500, .004, 4, 20); f2, _ = cells(7000, .002, 5, 30); froth = np.clip(1 - .55 * np.clip(f1 / .55, 0, 1) - .40 * np.clip(f2 / .6, 0, 1) + .12 * noise(10, 10), 0, 1)
u = r.random((2600, 2)); d, i = cKDTree(u, boxsize=1).query(np.stack([xx, yy], -1).reshape(-1, 2), workers=-1); R = (.0009 + .0028 * r.random(2600) ** 4) * np.clip(noise(5, 12)[(u[:, 1] * M).astype(int), (u[:, 0] * M).astype(int)] * .6 + .5, 0, 1.3); t = (d / np.maximum(R[i], 1e-5)).reshape(M, M); dots = np.clip(1.25 - t, 0, 1)
Image.fromarray(b8(np.dstack([lace, froth, dots]))).save(f'{O}/lace.webp', quality=90, method=4)
