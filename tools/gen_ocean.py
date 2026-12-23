"""Bakes a looping FFT ocean: 64 frames of 256x256, choppy displacement + slope/foam."""
import sys, numpy as np
O = sys.argv[1]; N, T, L, LOOP = 256, 64, 96.0, 12.0
rng = np.random.default_rng(5); g = 9.81
k1 = np.fft.fftfreq(N, 1 / N) * 2 * np.pi / L; kx, kz = np.meshgrid(k1, k1); k = np.hypot(kx, kz); k[0, 0] = 1
V, wind = 11.0, np.array([.35, 1.0]); wind /= np.linalg.norm(wind); Lp = V * V / g
c = (kx * wind[0] + kz * wind[1]) / k
P = np.exp(-1 / (k * Lp) ** 2) / k ** 4 * (np.abs(c) ** 2 * .85 + .15) * np.where(c < 0, .12, 1) * np.exp(-(k * .22) ** 2); P[0, 0] = 0
h0 = (rng.standard_normal((N, N)) + 1j * rng.standard_normal((N, N))) * np.sqrt(P / 2)
h0m = np.conj(np.roll(h0[::-1, ::-1], 1, (0, 1)))
w0 = 2 * np.pi / LOOP; w = np.maximum(np.round(np.sqrt(g * k) / w0), 1) * w0
D = np.zeros((T, N, N, 4), np.float32); S = np.zeros_like(D); sc = None; foam = np.zeros((N, N))
def field(t):
    h = h0 * np.exp(-1j * w * t) + h0m * np.exp(1j * w * t); f = lambda a: np.fft.ifft2(a).real * N * N
    return f(h), f(-1j * kx / k * h), f(-1j * kz / k * h), f(1j * kx * h), f(1j * kz * h), f(kx * kx / k * h), f(kz * kz / k * h), f(kx * kz / k * h)
sc = .62 / field(0)[0].std()
for pas in range(2):
    for i in range(T):
        h, dx, dz, sx, sz, jxx, jzz, jxz = [a * sc for a in field(i * LOOP / T)]
        lam = 1.25; J = (1 - lam * jxx) * (1 - lam * jzz) - (lam * jxz) ** 2
        foam = np.maximum(foam * .93, np.clip((.62 - J) * 1.7, 0, 1))
        if pas: D[i] = np.dstack([dx * lam, h, dz * lam, foam]); S[i] = np.dstack([sx, sz, foam, J])
print('height', D[..., 1].min(), D[..., 1].max(), 'foam', D[..., 3].mean(), 'dx', np.abs(D[..., 0]).max())
D.astype(np.float16).tofile(f'{O}/ocean_d.bin'); S.astype(np.float16).tofile(f'{O}/ocean_s.bin')
