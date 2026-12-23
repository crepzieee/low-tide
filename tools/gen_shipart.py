"""Hand-painted look for the ship: soft carved wood grain, paint wear, and the crew's emblem. usage: gen_shipart.py <web asset dir>"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter1d
from texlib import *
O = sys.argv[1]; N = 1024; X, Y = grid(N)   # tile = 2 m along the grain, 1 m across
rng = np.random.default_rng(4)
# broad lazy grain that bends round knots, drawn with few lines instead of photographic noise
w = fnoise(N, 1, 2.8, 1, 9, (1., 3.)) * .035 + fnoise(N, 2, 2.4, 2, 30, (1., 6.)) * .008; kn = np.zeros((N, N), np.float32); push = np.zeros_like(kn)
for i in range(7):
    kx, ky = rng.random(2); r = rng.uniform(.012, .024); dx = ((X - kx + .5) % 1 - .5); dy = ((Y - ky + .5) % 1 - .5); d = np.hypot(dx / 2.1, dy); kn = np.maximum(kn, np.exp(-(d / r) ** 2)); push += np.sign(dy) * r * 1.5 * np.exp(-(np.hypot(dx / 3.4, dy) / (r * 2.2)) ** 2)
v = Y + w - push; line = np.abs(((v * 15) % 1) - .5) * 2; line2 = np.abs(((v * 38 + .3 * w * 30) % 1) - .5) * 2
wid = n01(fnoise(N, 3, 2.2, 1, 20, (1., 5.)), 1.8); groove = ss(.30 + .25 * wid, 0, 1 - line) if False else ss(.72 + .2 * wid, 1.0, line); thin = ss(.84, 1., line2) * ss(.35, .7, n01(fnoise(N, 5, 2., 1, 16, (1., 4.)), 1.6))
stroke = fnoise(N, 6, 1.2, 2, None, (1., 26.)); stroke = gaussian_filter1d(stroke, 14, axis=1, mode='wrap'); stroke /= stroke.std(); band = fnoise(N, 7, 2.4, 1, 14, (1., 4.))
check = np.clip(gaussian_filter1d(fnoise(N, 8, 1.3, 3, None, (1., 30.)), 22, axis=1, mode='wrap'), None, None); check /= check.std(); check = ss(2.15, 2.9, check)
h = -.55 * groove - .22 * thin + .18 * stroke * .3 - 1.4 * check + .35 * kn - .5 * ss(.55, .8, kn) * ss(1., .85, kn); h = blur(h, 1.1)
tone = np.clip(.62 - .34 * groove - .16 * thin + .10 * stroke + .13 * band - .55 * check - .32 * ss(.3, .9, kn), 0, 1)
chip = n01(.75 * gaussian_filter1d(fnoise(N, 9, 1.5, 3, 160, (1., 6.)), 5, axis=1, mode='wrap') * 1.4 + .5 * fnoise(N, 10, 2.2, 2, 30, (1., 3.)) + .5 * groove, 2.4); wash = n01(band * .6 + stroke * .55, 2.)
Image.fromarray((np.dstack([tone, chip, wash]) * 255).astype(np.uint8)).save(f'{O}/wood_a.webp', quality=88, method=6)
nn = normal(h * .0032, 1.0) * .5 + .5; Image.fromarray((np.dstack([nn[..., 0], nn[..., 1], np.clip(h * .35 + .72, 0, 1)]) * 255).astype(np.uint8)).save(f'{O}/wood_n.webp', quality=90, method=6)
# ---- emblem: a grinning skull over crossed cutlasses ----
S = 2048; im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im); P = lambda x, y: ((x * .5 + .5) * S, (y * .5 + .5) * S)
def bez(p, n=24):
    """Closed Catmull-Rom through points."""
    p = np.array(p, float); o = []
    for i in range(len(p)):
        a, b, c, e = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return o
def poly(p, f=255, smooth=True): d.polygon([P(*q) for q in (bez(p) if smooth else p)], fill=f)
sym = lambda p: p + [(-x, y) for x, y in p[::-1]]
def sword(s):
    c = lambda t, o: (s * (-.76 + 1.66 * t - .05 * math.sin(math.pi * t) + o * .62), .74 - 1.42 * t + .10 * math.sin(math.pi * t) + o * .8); ts = np.linspace(.14, 1, 30)
    poly([c(t, -.062 * (1 - max(0, (t - .72) / .28) ** 2) * (1 + .5 * t)) for t in ts] + [c(t, .045 * (1 - max(0, (t - .9) / .1))) for t in ts[::-1]], 255, False); g = c(.13, 0); d.line([P(*c(-.02, 0)), P(*g)], fill=255, width=int(S * .036)); e = c(-.03, 0); d.ellipse([*P(e[0] - .045, e[1] - .045), *P(e[0] + .045, e[1] + .045)], fill=255)
    d.line([P(g[0] - .11, g[1] - .085), P(g[0] + .11, g[1] + .085)][::1] if s > 0 else [P(g[0] - .11, g[1] + .085), P(g[0] + .11, g[1] - .085)], fill=255, width=int(S * .028)); d.arc([*P(g[0] - s * .06 - .13, g[1] + .06 - .13), *P(g[0] - s * .06 + .13, g[1] + .06 + .13)], 0, 360, fill=255, width=int(S * .016))
sword(1); sword(-1); _P = P; P = lambda x, y: _P(x * .90, y * .90 - .02)
skull = sym([(0, -.80), (.20, -.77), (.38, -.64), (.465, -.42), (.44, -.20), (.40, -.10), (.41, .02), (.32, .10), (.265, .13), (.25, .30), (.17, .385), (0, .405)])
halo = [(x * 1.10, (y + .2) * 1.09 - .2) for x, y in skull]; poly(halo, 0); poly(skull)
for s in (1, -1):
    poly([(s * .085, -.17), (s * .16, -.31), (s * .30, -.355), (s * .365, -.24), (s * .31, -.105), (s * .18, -.075)], 0); poly([(s * .012, -.045), (s * .058, .035), (s * .066, .075), (s * .02, .06)], 0)
    poly([(s * .30, .03), (s * .37, -.03), (s * .36, .03), (s * .29, .085)], 0)
for i in range(-3, 4): x = i * .062; d.line([P(x, .150 + .10 * abs(x)), P(x * .93, .335 - .25 * abs(x))], fill=0, width=int(S * .0105))
d.line([P(q, .245 - .55 * q * q) for q in np.linspace(-.23, .23, 30)], fill=0, width=int(S * .012), joint='curve')
d.line([P(*q) for q in ((.10, -.79), (.055, -.66), (.12, -.58), (.075, -.47), (.10, -.42))], fill=0, width=int(S * .011), joint='curve')
a = np.asarray(im.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255; rough = np.kron(n01(fnoise(1024, 12, 1.4, 12, 200), 2.2), np.ones((2, 2))); a = ss(.40, .60, a + (rough - .5) * .30)
Image.fromarray((a * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS).convert('RGB').save(f'{O}/emblem.webp', quality=92, method=6)
if len(sys.argv) > 2: b = Image.new('RGB', (1536, 512)); [b.paste(Image.open(f'{O}/{n}.webp').resize((512, 512)), (i * 512, 0)) for i, n in enumerate(('wood_a', 'wood_n', 'emblem'))]; b.save(sys.argv[2])
