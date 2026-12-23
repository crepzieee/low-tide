"""Paints the leaf picture (four 512 px tiles) used by trees and beach plants. Leaf shapes follow the real plants:
0 mango: whorls of long drooping blades with a pale midrib. 1 sea grape / sea almond: broad round leaves, red veins, some turning red.
2 banana: one long paddle torn along its veins. 3 beach grass: a tuft of arching blades with seed heads.
usage: gen_leaves.py <out.webp>"""
import sys, math, numpy as np
from PIL import Image
from scipy import ndimage as ND
S = 1024; PADK = .86; R = np.random.default_rng(4); yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
grain = ND.gaussian_filter(R.random((S, S)).astype(np.float32), 5); grain = (grain - grain.mean()) / grain.std()
class Tile:
    def __init__(s): s.c = np.zeros((S, S, 3), np.float32); s.a = np.zeros((S, S), np.float32)
    def leaf(s, x, y, a, L, W, col, rib, bend=0., peak=.42, veins=9, tip=1.3, tear=0., light=1., round_=False):
        """x, y root (0..1, y down); a angle (0 points up); L length; W half width; bend turns it along its length."""
        r = L * 1.15 + W; x0, x1, y0, y1 = [int(np.clip(q, 0, 1) * S) for q in (x - r, x + r, y - r, y + r)]
        if x1 - x0 < 2 or y1 - y0 < 2: return
        X, Y = xx[y0:y1, x0:x1] - x, -(yy[y0:y1, x0:x1] - y); ca, sa = math.cos(a), math.sin(a); u = X * sa + Y * ca; v = X * ca - Y * sa; u0 = u / L; v = v - bend * L * u0 * np.abs(u0); t = np.clip(u0, 0, 1)
        if round_: w = W * np.sqrt(np.clip(1 - (2 * np.clip(t, 0, 1) - 1) ** 2, 0, 1)) ** .85 * (1 + .15 * (t > .5))
        else: w = W * (np.clip(t / peak, 0, 1) ** .62) * (1 - np.clip((t - peak) / (1 - peak), 0, 1) ** tip)
        if tear: k = (t * 26 + np.abs(v) / W * 5 * (1 if True else 0)); n = np.sin(np.floor(k) * 12.9 + np.sign(v) * 4.1) * 43758.5; n = n - np.floor(n); f = k - np.floor(k); w = w * np.where((n < tear) & (f < .30) & (np.abs(v) > W * .18), .15, 1 - .10 * n)
        q = np.abs(v) / np.maximum(w, 1e-5); px = 1.2 / S; m = np.clip((w - np.abs(v)) / px, 0, 1) * (u0 > 0) * (u0 < 1); st = np.clip((.0045 - np.abs(v)) / px, 0, 1) * (u0 > -.12) * (u0 <= .02); vk = (t * veins + q * (.55 if not round_ else .8)) ; vein = ss(.80, .97, np.abs(((vk % 1) - .5) * 2)) * (q < .93); mid = ss(.012 * (1 if not round_ else 1.2), .0, np.abs(v) - .0016) * (t < .97)
        g = grain[y0:y1, x0:x1]; side = np.where(v > 0, 1.12, .84); c = np.array(col, np.float32)[None, None] * (light * side * (.80 + .35 * t) * (1 + .07 * g) * (1 - .30 * ss(.75, 1., q)))[..., None]; c = c * (1 - .28 * vein[..., None]) + np.array(rib, np.float32) * .28 * vein[..., None] * light; c = c * (1 - mid[..., None] * .75) + np.array(rib, np.float32) * mid[..., None] * .75 * light; c = np.where(st[..., None] > m[..., None], np.array(rib, np.float32) * .8 * light, c)
        k = np.maximum(m, st); sh = ND.gaussian_filter(k, 7) * .45; s.c[y0:y1, x0:x1] *= (1 - sh * (1 - k))[..., None]; s.c[y0:y1, x0:x1] = s.c[y0:y1, x0:x1] * (1 - k[..., None]) + c * k[..., None]; s.a[y0:y1, x0:x1] = np.maximum(s.a[y0:y1, x0:x1], k)
    def twig(s, p, w, c):
        p = np.array(p); 
        for a, b in zip(p[:-1], p[1:]):
            d = b - a; L = np.linalg.norm(d); t = np.clip(((xx - a[0]) * d[0] + (yy - a[1]) * d[1]) / L ** 2, 0, 1); D = np.hypot(xx - a[0] - t * d[0], yy - a[1] - t * d[1]); m = np.clip((w - D) * S / 1.2, 0, 1); s.c = s.c * (1 - m[..., None]) + np.array(c, np.float32) * m[..., None]; s.a = np.maximum(s.a, m)
    def out(s, pad=False):
        if pad:   # a little air round the edge so nothing is cut off
            k = int(S * .86); f = lambda q: np.stack([np.asarray(Image.fromarray(q[..., i]).resize((k, k), 1)) for i in range(q.shape[-1])], -1); c, a = f(s.c), f(s.a[..., None]); s.c[:] = 0; s.a[:] = 0; o = (S - k) // 2; s.c[S - k:, o:o + k] = c; s.a[S - k:, o:o + k] = a[..., 0]
        on = s.a > .5; ix = ND.distance_transform_edt(~on, return_distances=False, return_indices=True); c = s.c[ix[0], ix[1]]; c = np.sqrt(np.clip(c, 0, 1)) * 255; rgba = np.concatenate([c, s.a[..., None] * 255], -1).round().astype(np.uint8); return np.dstack([np.asarray(Image.fromarray(q).resize((512, 512), 1)) for q in (rgba[..., :3], rgba[..., 3])])
G = lambda a, b: float(R.uniform(a, b)); mixc = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))
def mango():
    t = Tile(); base = (.5, .98); tips = [(.5, .16), (.20, .36), (.80, .34), (.33, .12), (.70, .13), (.10, .62), (.90, .60), (.36, .50), (.64, .50)]
    for q in tips: t.twig([base, (.5 + (q[0] - .5) * .35, .98 + (q[1] - .98) * .55), q], .0055, (.09, .065, .035))
    order = sorted(range(len(tips)), key=lambda i: tips[i][1])
    for ring in (0, 1):
        for i in order:
            x, y = tips[i]; out = math.atan2(x - .5, -(y - .75)); young = i in (0, 3)
            for k in range(9 if ring == 0 else 7):
                a = out + (k - 4) * .62 + G(-.2, .2) + (.3 if ring else 0); L = G(.20, .27) * (1 if ring == 0 else .82); c = mixc((.030, .085, .014), (.085, .19, .030), G(0, 1)); c = mixc(c, (.23, .22, .045), .55) if young and ring and k < 4 else c; t.leaf(x + G(-.015, .015), y + G(-.02, .02), a, L, L * G(.125, .15), c, (.28, .34, .10), bend=.35 * math.sin(a) * (1 if math.cos(a) > 0 else -.3) + G(-.12, .12), light=.72 if ring == 0 else 1.12, veins=13)
    return t
def grape():
    t = Tile(); base = (.5, .98); tips = [(.5, .20), (.18, .40), (.82, .42), (.32, .16), (.74, .18), (.14, .70), (.86, .72), (.40, .52), (.62, .56), (.5, .78)]
    for q in tips: t.twig([base, (.5 + (q[0] - .5) * .4, .98 + (q[1] - .98) * .5), q], .006, (.14, .055, .03))
    for ring in (0, 1):
        for x, y in sorted(tips, key=lambda q: q[1]):
            out = math.atan2(x - .5, -(y - .8))
            for k in range(6 if ring == 0 else 4): a = out + (k - 2.2) * (.95 if ring == 0 else 1.25) + G(-.25, .25); L = G(.15, .20); c = mixc((.045, .115, .025), (.12, .24, .045), G(0, 1)); c = mixc(c, (.42, .075, .02), .8) if R.random() < .09 else mixc(c, (.34, .26, .04), .7) if R.random() < .07 else c; t.leaf(x + G(-.02, .02), y + G(-.02, .02), a, L, L * .47, c, (.38, .20, .08), light=.70 if ring == 0 else 1.1, veins=6, round_=True)
    return t
def banana():
    t = Tile(); t.leaf(.5, .995, 0, .985, .235, (.10, .235, .030), (.36, .46, .12), veins=46, peak=.35, tip=2.6, tear=.34); return t
def grass():
    t = Tile()
    for i in range(64):
        a = G(-.62, .62); L = G(.45, .92); c = mixc((.16, .19, .055), (.42, .36, .15), G(0, 1)); t.leaf(.5 + a * .12 + G(-.05, .05), .995, a * .55, L, G(.0055, .0095), c, c, bend=a * G(.3, .8), light=G(.65, 1.1), veins=1, peak=.2)
    for i in range(7):
        a = G(-.35, .35); L = G(.75, .92); x = .5 + a * .1; bx = a * .5; t.leaf(x, .995, a * .5, L, .0042, (.46, .37, .17), (.5, .4, .2), bend=bx, veins=1, peak=.2); th = a * .5; e = [x + (math.sin(th) + 0) * L + bx * L * math.cos(th), .995 - math.cos(th) * L + bx * L * math.sin(th)]
        for k in range(16): t.leaf(e[0] - .003 * k * math.sin(th + bx) , e[1] + .011 * k, th + bx + (-1) ** k * G(.3, .7), .055, .008, (.55, .43, .20), (.6, .5, .3), veins=2)
    return t
A = np.zeros((1024, 1024, 4), np.uint8); T = [mango().out(True), grape().out(True), banana().out(), grass().out()]
for i, q in enumerate(T): A[i // 2 * 512:i // 2 * 512 + 512, i % 2 * 512:i % 2 * 512 + 512] = q
Image.fromarray(A).save(sys.argv[1], quality=88, method=6, exact=True); g = Image.new('RGB', (1024, 1024), (150, 175, 200)); g.paste(Image.fromarray(A[..., :3]), (0, 0), Image.fromarray(A[..., 3])); g.save('/tmp/leaves.jpg')
