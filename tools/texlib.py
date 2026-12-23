"""Tileable procedural texture helpers (everything wraps)."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates, gaussian_filter
from PIL import Image

def fnoise(n, seed, beta=2.0, lo=1, hi=None, aniso=(1, 1)):
    """Spectral noise: power-law spectrum, band-limited to lo..hi cycles per tile. 0..1-ish."""
    r = np.random.default_rng(seed)
    f = np.fft.rfft2(r.standard_normal((n, n)).astype(np.float32))
    ky = np.fft.fftfreq(n, 1 / n)[:, None] * aniso[0]
    kx = np.fft.rfftfreq(n, 1 / n)[None] * aniso[1]
    k = np.hypot(kx, ky)
    a = np.where(k >= lo, np.maximum(k, .5) ** (-beta / 2 - .5), 0)
    if hi: a = a * np.exp(-(k / hi) ** 4)
    o = np.fft.irfft2(f * a, s=(n, n))
    o /= o.std() + 1e-9
    return o.astype(np.float32)

def n01(x, s=2.2): return np.clip(x / (2 * s) + .5, 0, 1)
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t):
    if np.ndim(t) == 2 and (np.ndim(a) == 3 or np.ndim(b) == 3 or np.shape(a) == (3,)): t = t[..., None]
    return a * (1 - t) + b * t
def col(h):
    """sRGB hex to linear"""
    c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
    return c ** 2.2
def grid(n):
    a = np.arange(n, dtype=np.float32) / n
    return np.meshgrid(a, a)

def warp(img, dx, dy):
    n = img.shape[0]; y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    return map_coordinates(img, [(y + dy * n) % n, (x + dx * n) % n], order=1, mode='grid-wrap')

def worley(n, count, seed, k=2, wx=0, wy=0):
    r = np.random.default_rng(seed); p = r.random((count, 2))
    t = cKDTree(p, boxsize=1); X, Y = grid(n)
    q = np.stack([(X + wx) % 1, (Y + wy) % 1], -1).reshape(-1, 2)
    d, i = t.query(q, k=k, workers=-1)
    s = np.sqrt(count)
    return (d * s).reshape(n, n, k).astype(np.float32), i.reshape(n, n, k)

def blur(x, s): return gaussian_filter(x, s, mode='wrap')

def normal(h, strength):
    """h in tile-width units * strength; OpenGL (+Y up) tangent normals."""
    n = h.shape[0]
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * n / 2 * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * n / 2 * strength
    v = np.stack([-dx, dy, np.ones_like(h)], -1)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)

def cavity(h, s): return h - blur(h, s)

def save(name, alb, h, rough, nstr, out):
    """<name>_a.png: sRGB albedo + height in alpha.  <name>_n.png: normal xy, roughness, AO."""
    a = np.clip(alb, 0, 1) ** (1 / 2.2)
    hh = (h - h.min()) / (np.ptp(h) + 1e-9)
    Image.fromarray((np.dstack([a, hh]) * 255 + .5).astype(np.uint8)).save(f'{out}/{name}_a.png')
    nn = normal(h, nstr)
    n = h.shape[0]
    ao = np.clip(1 + 2.2 * (cavity(hh, n / 170) + cavity(hh, n / 50)) , .25, 1)
    Image.fromarray((np.dstack([nn[..., 0] * .5 + .5, nn[..., 1] * .5 + .5, np.clip(rough, .02, 1), ao]) * 255 + .5).astype(np.uint8)).save(f'{out}/{name}_n.png')
    print(name, 'mean', a.mean((0, 1)).round(2))
