"""The three that live under the ship.
lamp: a black seadevil (Melanocoetus): ball of a body, tiny eyes, mouth as wide as the fish, glassy teeth that point inward, a rod with a light on it. The real one is a hand long. This one is 15 m.
pale: the thing Antarctic crews are said to have seen (Ningen): white, smooth, the shape of a person, two holes for eyes and a slit for a mouth. Arms and fingers too long.
krak: what the arms belong to. Skin and slot pupil from a giant Pacific octopus, eye proportions from a colossal squid.
+z is forward, +y up, metres. usage: gen_deep.py <out.json> [names...]"""
import os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_dino.py')).read(); exec(_s[:_s.index('\ndef rex')])
class Deep(Dino):
    def edge(s, piece, y, z, side, far=6.):
        F, lo = s.F[piece]; x = np.arange(0, far, s.vox * .5) * side; P = np.stack([x, np.full_like(x, y), np.full_like(x, z)]); v = map_coordinates(F, (P - lo[:, None]) / s.vox, order=1, cval=9.); i = np.where(v < 0)[0]; return abs(x[i[-1]]) if len(i) else 0
ell = lambda G, c, r: (1 - np.sqrt((((G - np.array(c)) / np.array(r)) ** 2).sum(-1))) * min(r)

def lamp():
    s = Deep('lamp', .085, 17000); B = s.bone; B('root', '', 0, 0, 0); B('jaw', 'root', 0, -1.15, 1.0); B('tail1', 'root', 0, .2, -3.4); B('tail2', 'tail1', 0, .25, -5.2); B('tail3', 'tail2', 0, .3, -6.7)
    for m, d in ((1, 'L'), (-1, 'R')): B('fin' + d, 'root', 2.5 * m, -.3, -1.2)
    R = [(2.55, 3.9), (4.1, 3.7), (5.5, 4.6), (6.0, 6.0), (5.6, 7.3)]; prev = 'root'
    for i, (y, z) in enumerate(R): B(f'rod{i + 1}', prev, 0, y, z); prev = f'rod{i + 1}'
    B('esca', prev, 0, 4.75, 8.0)
    s.chain([(0, 1.05, 3.9, 1.75, 1.5, 'root'), (0, .75, 2.2, 2.75, 2.35, 'root'), (0, .45, .2, 3.05, 2.85, 'root'), (0, .25, -1.9, 2.55, 2.55, 'root'), (0, .22, -3.6, 1.45, 1.65, 'tail1'), (0, .25, -5.2, .72, .98, 'tail2'), (0, .3, -6.7, .36, .72, 'tail3')], .9)
    s.blob(0, -1.7, -.2, 2.2, 1.7, 2.4, 'root', .8); s.blob(1.15, 2.35, 3.15, .55, .42, .75, 'root', .35, mirror=True); s.blob(0, 2.45, 2.9, .5, .45, 1.2, 'root', .4); s.chain([(.5, 3.05, 2.6, .20, .22, 'root'), (1.35, 2.75, 1.2, .24, .3, 'root'), (1.9, 2.3, -.6, .2, .3, 'root')], .35, mirror=True); s.chain([(2.55, 1.2, 1.9, .3, .5, 'root'), (2.95, .3, .4, .35, .7, 'root')], .4, mirror=True)
    s.chain([(1.9, 1.0, 4.2, .42, .40, 'root'), (2.75, .15, 2.4, .45, .50, 'root'), (2.75, -.9, 1.1, .40, .5, 'root')], .35, mirror=True)
    lipU = lambda z: -.9 + .62 * (z - 1.0) - .045 * (z - 1.0) ** 2        # the mouth runs up and forward
    cutU = lambda G: np.maximum(np.minimum(lipU(G[..., 2]) - G[..., 1], G[..., 2] - .9), ell(G, (0, .2, 3.4), (2.05, 1.45, 3.1)))
    rough = lambda P: .17 * noise(P, .055, 2) + .06 * np.abs(noise(P, .22, 2)) + .03 * noise(P, .6, 1)
    s.mesh('body', .66, cutU, rough, lambda P: ss(1.5, 3.5, P[:, 2]))
    # the lower jaw: a scoop bigger than the head it belongs to
    s.chain([(0, -1.9, .9, 2.35, 1.35, 'jaw'), (0, -1.35, 2.7, 2.7, 1.6, 'jaw'), (0, -.35, 4.4, 2.2, 1.35, 'jaw'), (0, .55, 5.35, 1.35, .95, 'jaw')], .8, 'jaw')
    lipL = lambda z: lipU(z) - .02
    s.mesh('jaw', .30, lambda G: np.maximum(np.maximum(G[..., 1] - lipL(G[..., 2]), ell(G, (0, .15, 3.1), (2.35, 1.75, 2.95))), .2 - G[..., 2]), rough)
    glass = (.72, .74, .66); rg = np.random.default_rng(3)
    for up in (True, False):
        n = 11 if up else 10; piece = 'body' if up else 'jaw'
        for sd in (1, -1):
            for i in range(n):
                t = (i + .5) / n; z = 1.5 + (5.25 if up else 5.75) * t - (1.5 * t if up else .9 * t); t += (rg.random() - .5) * .05; L = (.40 + 1.7 * rg.random() ** 1.5) * (1.25 if i % 3 == 0 else .55) * (.75 + .7 * t) * (1 if up else 1.25)
                y = lipU(z); x = s.edge(piece, y + (.12 if up else -.12), z, sd) - .16
                if x < .1: continue
                dn = -1 if up else 1; s.cone((x * sd, y - dn * .22, z), (x * sd * .80, y + dn * L, z - .28 * L), .085 + .035 * L, 1, 'root' if up else 'jaw', glass, 6, bend=(x * sd * 1.03, y + dn * L * .55, z + .10 * L), seg=4)
    # front teeth, across the middle
    for i in range(5):
        x = (i - 2) * .42; s.cone((x, lipU(5.0) + .25, 5.05 - abs(x) * .3), (x * .8, lipU(5.0) - .75 - .4 * (i % 2), 4.75), .10, 1, 'root', glass, 6, bend=(x, lipU(5.0) - .4, 5.25)); s.cone((x, lipU(5.9) - .35, 6.05 - abs(x) * .35), (x * .8, lipU(5.9) + 1.0 + .5 * (i % 2), 5.6), .12, 1, 'jaw', glass, 6, bend=(x, lipU(5.9) + .5, 6.25))
    for m in (1, -1): s.ball((1.62 * m, 2.42, 3.55), .17, 2, 'root', (.62, .74, .70), 14)
    s.ball((0, -.35, 1.35), np.array((2.45, 1.75, 1.5)), 3, 'root', (.10, .014, .016), 18)
    # rod, light, and the threads that hang from it
    P = [(0, 2.45, 3.6)] + [(0, y, z) for y, z in R] + [(0, 5.05, 7.95)]; W = ['root'] + [f'rod{i + 1}' for i in range(5)] + ['esca']; s.chain([(p[0], p[1], p[2], .17 - .012 * i, .17 - .012 * i, b) for i, (p, b) in enumerate(zip(P, W))], .06, 'rod'); s.mesh('rod', .04)
    s.ball((0, 4.62, 8.0), np.array((.36, .44, .36)), 7, 'esca', (.95, .85, .55), 16)
    for k in range(7): a = k * .9; s.cone((.26 * math.cos(a), 4.35, 8.0 + .26 * math.sin(a)), (.5 * math.cos(a * 1.7), 3.3 - .5 * (k % 3), 8.0 + .5 * math.sin(a * 1.3)), .035, 0, 'esca', (.22, .20, .17), 5, seg=5)
    # soft fins like torn wet cloth: rays with skin between
    def fin(pts, tips, bone, n):
        rows = []; col = []
        for i in range(n):
            t = i / (n - 1); a = np.array([np.interp(t, np.linspace(0, 1, len(pts)), [p[j] for p in pts]) for j in range(3)]); b = np.array([np.interp(t, np.linspace(0, 1, len(tips)), [p[j] for p in tips]) for j in range(3)]); L = 1 - .22 * (i % 2) - .12 * rg.random(); rows.append([tuple(a + (b - a) * L * u) for u in np.linspace(0, 1, 5)]); col.append([np.array((.045, .042, .045)) * (1.7 if i % 2 == 0 else .8) * (1 + .6 * u) for u in np.linspace(0, 1, 5)])
        s.sheet(rows, 5, bone, col)
    fin([(0, 1.55, -5.0), (0, 1.0, -6.9), (0, .3, -7.2), (0, -.4, -6.9)], [(0, 2.6, -7.6), (0, 1.9, -9.7), (0, .2, -10.2), (0, -1.6, -9.5)], 'tail3', 17); fin([(0, 2.55, -2.4), (0, 1.35, -5.0)], [(0, 4.0, -4.0), (0, 2.9, -6.6)], 'tail1', 15)
    for m, d in ((1, 'L'), (-1, 'R')): fin([(2.4 * m, .25, -1.1), (2.4 * m, -.9, -1.3)], [(4.4 * m, .9, -2.9), (4.0 * m, -1.7, -3.0)], 'fin' + d, 11)
    def paint(P, N, piece, W):
        x, y, z = P.T; n = noise(P, .16); c = np.tile(A3(.040, .036, .040), (len(P), 1)) * (1 + .35 * n)[:, None]; pale = ss(.8, 1.7, np.abs(noise(P, .5, 2))) * .5; c = c + A3(.10, .09, .085) * pale[:, None]; m = np.zeros(len(P))
        inn = (ell(P, (0, .2, 3.4), (2.2, 1.6, 3.3)) > 0) & (N[:, 1] < .5) if piece == 'body' else (ell(P, (0, .15, 3.1), (2.5, 1.9, 3.1)) > 0) & (N[:, 1] > -.2) if piece == 'jaw' else np.zeros(len(P), bool)
        d = ss(4.5, .8, z)[:, None]; c[inn] = (A3(.30, .055, .050) * (1 - d) + A3(.05, .006, .008) * d)[inn]; m[inn] = 3
        gum = np.abs(y - lipU(z)) < .20; gum &= (z > 1) & (piece != 'rod'); c[gum] = A3(.17, .075, .070); return c, m
    return s.write(paint)

def pale():
    s = Deep('pale', .075, 20000); B = s.bone; B('root', '', 0, 0, 0); B('spine', 'root', 0, 2.6, .1); B('chest', 'spine', 0, 5.2, .1); B('neck', 'chest', 0, 7.9, .1); B('neck2', 'neck', 0, 8.9, .35); B('head', 'neck2', 0, 9.7, .55); B('jaw', 'head', 0, 10.15, .75)
    F = [(-.62, 1.9, -.10), (-.24, 2.5, .02), (.14, 2.7, .03), (.52, 2.35, -.02)]
    for m, d in ((1, 'L'), (-1, 'R')):
        B('arm' + d, 'chest', 2.25 * m, 7.1, .1); B('fore' + d, 'arm' + d, 3.3 * m, 2.7, .0); B('hand' + d, 'fore' + d, 3.9 * m, -2.1, .3); w = (3.9, -2.1, .3)
        for i, (o, L, _) in enumerate(F): B(f'f{i}a' + d, 'hand' + d, (w[0]) * m, w[1] - 1.25, w[2] + o); B(f'f{i}b' + d, f'f{i}a' + d, w[0] * m, w[1] - 1.25 - L * .5, w[2] + o * 1.5)
        B('tha' + d, 'hand' + d, w[0] * m, w[1] - .45, w[2] + .62); B('thb' + d, 'tha' + d, w[0] * m, w[1] - 1.25, w[2] + 1.25)
    # a starved body: long waist, a cage of ribs, collar bones
    s.chain([(0, -3.0, 0, 1.25, 1.0, 'root'), (0, 0, 0, 1.18, .88, 'root'), (0, 2.0, .1, 1.02, .72, 'spine'), (0, 3.6, .1, 1.35, .95, 'spine'), (0, 5.4, .1, 1.72, 1.16, 'chest'), (0, 6.8, .05, 1.75, 1.05, 'chest'), (0, 7.55, .1, .85, .70, 'chest')], .55)
    s.chain([(0, 7.4, .1, .72, .62, 'chest'), (0, 8.1, .15, .50, .50, 'neck'), (0, 8.95, .35, .46, .47, 'neck2'), (0, 9.8, .5, .52, .55, 'head')], .3)
    s.chain([(.25, 7.55, .85, .11, .11, 'chest'), (2.05, 7.55, .35, .13, .13, 'chest')], .16, mirror=True); s.chain([(.32, 8.9, .75, .10, .10, 'neck2'), (.10, 7.65, .85, .10, .10, 'chest')], .14, mirror=True)
    s.chain([(1.5, 7.35, .05, .62, .55, 'chest'), (2.25, 7.1, .1, .58, .55, 'arm'), (2.75, 4.9, .05, .40, .42, 'arm'), (3.3, 2.7, 0, .36, .38, 'fore'), (3.55, 1.2, .1, .38, .36, 'fore'), (3.9, -2.1, .3, .20, .24, 'hand')], .25, mirror=True)
    s.chain([(3.9, -2.1, .3, .22, .30, 'hand'), (3.9, -2.75, .3, .22, .60, 'hand'), (3.9, -3.35, .27, .19, .66, 'hand')], .18, mirror=True)
    for m, d in ((1, 'L'), (-1, 'R')):
        for i, (o, L, _) in enumerate(F):
            y0, x, z = -3.35, 3.9 * m, .3; s.chain([(x, y0 + .3, z + o, .17, .17, 'hand' + d), (x, y0, z + o, .175, .175, f'f{i}a' + d), (x, y0 - L * .5, z + o * 1.5, .15, .15, f'f{i}b' + d), (x, y0 - L * .96, z + o * 1.75, .085, .085, f'f{i}b' + d)], .07); s.cone((x, y0 - L * .92, z + o * 1.74), (x + .03 * m, y0 - L * 1.12, z + o * 1.8), .075, 1, f'f{i}b' + d, (.38, .36, .32), 6)
        s.chain([(3.9 * m, -2.55, .75, .20, .20, 'hand' + d), (3.9 * m, -3.35, 1.55, .15, .15, 'thb' + d), (3.9 * m, -4.0, 1.95, .085, .085, 'thb' + d)], .1)
    # the face: an egg with holes in it
    s.chain([(0, 12.2, .30, 1.18, 1.25, 'head'), (0, 11.2, .55, 1.16, 1.16, 'head'), (0, 10.2, .90, .84, .80, 'head')], .5); s.blob(.46, 11.66, 1.50, .40, .13, .20, 'head', .2, mirror=True); s.blob(.70, 10.75, 1.25, .30, .22, .28, 'head', .25, mirror=True); s.blob(0, 11.05, 1.72, .10, .28, .10, 'head', .2)
    s.chain([(0, 10.05, .75, .86, .55, 'jaw'), (0, 9.75, 1.15, .62, .42, 'jaw'), (0, 9.62, 1.45, .36, .26, 'jaw')], .3, 'jaw')
    mouth = lambda G: 10.13 + .16 * np.abs(G[..., 0]) ** 1.6 - .02 * np.sin(G[..., 0] * 9)
    s.mesh('body', .93, lambda G: np.maximum(np.maximum(ell(G * [1, 1, 1] - [0, 0, 0], (.47, 11.22, 1.66), (.19, .27, 1.0)), ell(G, (-.47, 11.22, 1.66), (.19, .27, 1.0))), np.maximum(np.minimum(np.minimum(mouth(G) - G[..., 1], G[..., 2] - .55), G[..., 1] - 9.55), ell(G, (0, 10.35, 1.15), (.72, .42, .75)))), lambda P: -.055 * np.clip(np.sin(P[:, 1] * 7.2 - np.abs(P[:, 0]) * 1.4), 0, 1) * ss(3.0, 3.9, P[:, 1]) * ss(6.9, 6.2, P[:, 1]) * ss(.2, .7, np.abs(P[:, 0])) * (np.abs(P[:, 0]) < 1.75) + .012 * noise(P, .8), lambda P: np.maximum(ss(9.4, 9.9, P[:, 1]) * ss(.3, .9, P[:, 2]), .6 * ss(-2.0, -2.7, P[:, 1])))
    s.mesh('jaw', .07, lambda G: np.maximum(G[..., 1] - mouth(G) + .012, ell(G, (0, 10.2, 1.15), (.64, .42, .72))))
    for m in (1, -1): s.ball((.45 * m, 11.20, 1.0), .042, 2, 'head', (.95, .95, .90), 10)
    s.ball((0, 10.12, .78), np.array((.66, .50, .52)), 6, 'head', (0, 0, 0), 14)
    # teeth like yours. That is the problem with them
    for k in range(13):
        a = (k - 6) / 6 * 1.05; x, z = .66 * math.sin(a), .92 + .78 * math.cos(a); w = .050 if abs(k - 6) > 1 else .062; s.ball((x, 10.10 + .16 * abs(x) ** 1.6, z), np.array((w, .115, .05)), 1, 'head', (.66, .60, .46), 8); s.ball((x * .94, 9.99 + .16 * abs(x) ** 1.6, z - .06), np.array((w * .9, .10, .05)), 1, 'jaw', (.62, .56, .42), 8)
    def paint(P, N, piece, W):
        x, y, z = P.T; n = noise(P, .22); c = np.tile(A3(.80, .80, .77), (len(P), 1)) * (1 - .07 * np.abs(n))[:, None]; v = ss(.10, .0, np.abs(noise(P, .30, 2))) * ss(.25, .9, np.abs(noise(P + 3, .12))); c = c * (1 - v[:, None] * A3(.42, .30, .16)); g = ss(2.0, -1.0, y) * (np.abs(x) < 2)
        c = c * (1 - .35 * g[:, None] * (.6 + .4 * n)[:, None] * A3(1, .75, .8)); f = ss(-2.4, -6, y) * (np.abs(x) > 2.4); c = c * (1 - f[:, None] * A3(.55, .60, .60)); m = np.zeros(len(P))
        for q in (.47, -.47): e = ell(P, (q, 11.22, 1.62), (.235, .32, 1.1)); k = ss(-.02, .02, e); m[e > 0] = 6; c = c * (1 - k[:, None]) + A3(.012, .008, .010) * k[:, None]; r = ss(-.30, -.02, e) * (1 - k); c = c * (1 - r[:, None] * A3(.55, .66, .62))
        inn = (ell(P, (0, 10.3, 1.10), (.71, .45, .75)) > 0) & ((N[:, 1] < -.1) if piece == 'body' else (N[:, 1] > .3)); m[inn] = 6; return c, m
    return s.write(paint)

def krak():
    s = Deep('krak', .10, 15000); B = s.bone; B('root', '', 0, 0, 0); B('eye', 'root', 0, 0, -.35); B('lidU', 'root', 0, 0, -.35); B('lidL', 'root', 0, 0, -.35); B('sip', 'root', 3.6, -2.2, -.6); C = 'root'
    s.chain([(0, -6.5, -4.2, 5.0, 4.6, C), (0, -2.5, -4.0, 5.4, 4.6, C), (0, 1.6, -4.4, 5.0, 4.4, C), (-.8, 5.2, -6.0, 3.9, 3.8, C)], 1.2); s.blob(0, .2, -1.3, 2.7, 2.6, 1.7, C, .9)
    s.chain([(-2.4, .9, -.9, .55, .5, C), (-1.2, 1.95, -.35, .62, .55, C), (.6, 2.1, -.30, .66, .60, C), (2.3, 1.2, -.8, .5, .45, C)], .45); s.chain([(-2.1, -1.3, -.8, .42, .4, C), (0, -2.0, -.45, .48, .42, C), (2.0, -1.4, -.8, .42, .4, C)], .5); s.blob(.2, 3.3, -1.2, .5, 1.0, .5, C, .4); s.blob(-1.4, 3.0, -1.4, .35, .8, .4, C, .35)
    s.chain([(3.4, -2.4, -2.2, 1.0, 1.0, C), (3.7, -2.2, -.7, .85, .85, 'sip'), (3.9, -1.9, .5, .62, .62, 'sip')], .5)
    wart = lambda P: .10 * noise(P, .10) + .09 * np.clip(noise(P, .32, 2) - .5, 0, 2) + .03 * np.abs(noise(P, .9, 2)) * ss(1.2, 2.2, np.hypot(P[:, 0], P[:, 1]))
    s.mesh('body', .9, lambda G: np.maximum(ell(G, (0, 0, -.35), (1.42, 1.36, 1.42)), np.maximum(ell(G, (3.95, -1.85, .75), (.40, .40, 1.1)), -90 - G[..., 1])), wart, lambda P: ss(3.2, 1.6, np.hypot(P[:, 0], P[:, 1])) * (P[:, 2] > -2))
    V = []; n, k = 40, 24; s.bits.append((lambda V: (V * 1.30 + np.array((0, 0, -.35)), V, np.tile((.75, .52, .16), (len(V), 1)), np.array([[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n] for i in range(k) for j in range(n)] + [[i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(k) for j in range(n)]), 2, 'eye'))(np.array([[math.sin(i / k * math.pi) * math.cos(j / n * 6.28318), math.sin(i / k * math.pi) * math.sin(j / n * 6.28318), -math.cos(i / k * math.pi)] for i in range(k + 1) for j in range(n)])))
    # lids: half shells that slide over it, drawn open
    for sg, b in ((1, 'lidU'), (-1, 'lidL')):
        rows = []; col = []
        for i in range(9):
            t = i / 8; e = .62 + 1.15 * t; rows.append([(0 + 1.40 * math.sin(a) * (math.cos(e) * .25 + .75), sg * 1.42 * math.sin(e), -.35 + 1.42 * math.cos(e) * math.cos(a * .92) + (.10 if i == 0 else 0)) for a in np.linspace(-1.5, 1.5, 21)]); col.append([A3(.20, .075, .070) * (.65 + .35 * t) * (1 + .15 * math.sin(a * 13 + i)) for a in np.linspace(-1.5, 1.5, 21)])
        s.sheet(rows if sg > 0 else [r[::-1] for r in rows], 0, b, col)
    def paint(P, N, piece, W):
        x, y, z = P.T; n = noise(P, .11); q = noise(P, .5, 2); c = np.tile(A3(.155, .042, .040), (len(P), 1)); t = ss(.1, 1.1, n); c = c * (1 - t[:, None]) + A3(.075, .030, .045) * t[:, None]; w = ss(.7, 1.4, noise(P, .32, 2)); c = c * (1 - w[:, None]) + A3(.36, .21, .15) * w[:, None]; r = np.hypot(x, y); e = ss(2.3, 1.4, r) * (z > -1.6); c = c * (1 - .55 * e[:, None]) + A3(.10, .015, .020) * .55 * e[:, None]; return c * (.85 + .2 * q)[:, None], np.zeros(len(P))
    return s.write(paint)
ALL = dict(lamp=lamp, pale=pale, krak=krak); D = json.load(open(OUT)) if ONLY and os.path.exists(OUT) else {}
for k, f in ALL.items():
    if not ONLY or k in ONLY: D[k] = f()
json.dump(D, open(OUT, 'w'), separators=(',', ':')); print(os.path.getsize(OUT))
