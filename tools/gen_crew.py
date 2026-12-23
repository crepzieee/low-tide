"""The other pirates: a body, one leg and one arm, posed by the game. Faces +z, feet at 0. usage: gen_crew.py <blend dir>"""
import sys, math, bpy, bl, shiplib
from shiplib import *
from mathutils import Matrix, Vector
BL = sys.argv[-1]; bl.reset() if hasattr(bl, 'reset') else bpy.ops.wm.read_factory_settings(use_empty=True)
shiplib.seed(5); T = lambda p: Matrix.Translation(p); X = lambda a: Matrix.Rotation(a, 4, 'X'); Y = lambda a: Matrix.Rotation(a, 4, 'Y'); Z = lambda a: Matrix.Rotation(a, 4, 'Z'); S = lambda *s: Matrix.Diagonal((*s, 1)); UP = X(-math.pi / 2)
def part(n, f): f(); g = take(); o = bl.join(n, list(g.values())) if len(g) > 1 else list(g.values())[0]; o.name = o.data.name = n
up = lambda x, y, z, sx=1, sz=1: T((x, y, z)) @ S(sx, 1, sz) @ UP
def body():
    lathe('coat', [(.60, .315), (.70, .285), (.90, .215), (.98, .205), (1.12, .225), (1.30, .245), (1.40, .225), (1.47, .13), (1.50, .075)], 'coat', up(0, 0, 0, 1, .72), 20)
    lathe('skirt', [(.60, .30), (.61, .10), (.75, .10)], 'coat', up(0, 0, 0, 1, .72), 20, (.4, .4, .4, 1))
    lathe('shirt', [(-.17, .03), (-.1, .075), (.05, .09), (.17, .05)], 'linen', T((0, 1.24, .135)) @ S(1, 1, .45) @ UP, 12)
    lathe('belt', [(.945, .216), (.95, .228), (1.005, .228), (1.01, .21)], 'leather', up(0, 0, 0, 1, .74), 20)
    S_ = Soup(); S_.box(T((0, .978, .172)), .085, .075, .02, [1, 1, 1, 1]); S_.out('buckle', 'gold')
    for i in range(3): lathe('btn', [(0, .017), (.012, .012), (.014, 0)], 'gold', T((.115, 1.10 + i * .1, .150)), 8)
    S_ = Soup(); beam(S_, (-.20, 1.44, .05), (.17, 1.0, .165), .065, .014, [1, 1, 1, 1], up=(0, 0, 1)); beam(S_, (-.20, 1.44, -.05), (.17, 1.0, -.165), .065, .014, [1, 1, 1, 1], up=(0, 0, 1)); S_.out('strap', 'leather')
    lathe('neck', [(1.44, .065), (1.56, .058)], 'skin', up(0, 0, 0), 10)
    lathe('head', [(1.525, .02), (1.54, .062), (1.58, .088), (1.64, .101), (1.70, .102), (1.76, .088), (1.80, .05), (1.815, 0)], 'skin', up(0, 0, .012, .88, 1.02), 16)
    lathe('nose', [(0, .022), (.03, .017), (.045, 0)], 'skin', T((0, 1.655, .098)) @ X(.25), 8)
    for s in (1, -1): lathe('eye', [(0, .013), (.007, .009), (.009, 0)], 'ink', T((s * .036, 1.688, .100)), 8); lathe('ear', [(-.01, .02), (.012, .024), (.016, 0)], 'skin', T((s * .088, 1.665, .0)) @ Y(s * math.pi / 2), 8)
    lathe('beard', [(1.47, .0), (1.50, .035), (1.56, .072), (1.61, .088), (1.625, .08)], 'hair', T((0, 0, .034)) @ S(.92, 1, .95) @ UP, 14); lathe('hair', [(1.50, .05), (1.56, .088), (1.66, .106), (1.74, .10)], 'hair', T((0, 0, -.018)) @ S(.95, 1, .98) @ UP, 14)
    # tricorn: a round crown and a brim folded up on three sides
    lathe('crown', [(1.735, .108), (1.80, .104), (1.85, .085), (1.868, 0)], 'felt', up(0, 0, .004, .94, 1.05), 16); n = 36; V, F, U = [], [], []
    for k, r0 in enumerate((.10, .175, .245)):
        for j in range(n): a = 2 * math.pi * j / n; f = (.5 + .5 * math.cos(3 * (a - math.pi / 2))); r = r0 if k == 0 else (.10 + (r0 - .10) * (.42 + .62 * f)); V.append((math.cos(a) * r, 1.742 + (0, .030, .115)[k] * (1 - f) + (0, .0, .012)[k], math.sin(a) * r + .004))
    for k in range(2):
        for j in range(n): q = (j + 1) % n; F.append([k * n + j, k * n + q, (k + 1) * n + q, (k + 1) * n + j]); U += [(0, 0), (1, 0), (1, 1), (0, 1)]
    shiplib.parts.append(bl.mesh('brim', V, F, 'felt', U, [[1, 1, 1, 1]] * len(V))); rim = [Vector(v) for v in V[2 * n:]]; tube('trim', rim + [rim[0]], .006, 'gold', 5)
    lathe('scab', [(0, .012), (.05, .02), (.55, .022), (.6, .02)], 'leather', T((.225, .42, -.18)) @ X(-1.25), 8); lathe('hilt', [(0, .035), (.015, .04), (.03, .014), (.13, .014), (.15, .022), (.165, 0)], 'gold', T((.225, .985, -.005)) @ X(-1.25), 8)
def leg():
    lathe('thigh', [(-.52, .07), (-.40, .078), (-.18, .095), (.02, .105), (.05, .06)], 'linen', UP, 12, (.55, .47, .36, 1)); lathe('boot', [(-.885, .06), (-.87, .066), (-.74, .058), (-.55, .078), (-.44, .098), (-.425, .092), (-.45, .07)], 'leather', UP, 12)
    lathe('foot', [(-.05, .03), (-.03, .056), (.05, .062), (.13, .052), (.17, .02), (.175, 0)], 'leather', T((0, -.842, .03)) @ S(.95, .85, 1), 12)
def arm():   # hangs down from the shoulder
    lathe('sleeve', [(-.44, .072), (-.43, .078), (-.33, .070), (-.325, .056), (-.12, .068), (.0, .078), (.045, .05), (.06, 0)], 'coat', UP, 12); lathe('cuff', [(-.445, .073), (-.40, .080), (-.335, .076)], 'gold', UP @ S(1.012, 1.012, 1), 12, (.7, .7, .7, 1)); lathe('hand', [(-.60, 0), (-.59, .026), (-.54, .042), (-.48, .036), (-.42, .034)], 'skin', T((0, 0, .008)) @ S(.72, 1, 1) @ UP, 10)
part('c_body', body); part('c_leg', leg); part('c_arm', arm); bl.save(f'{BL}/crew.blend'); print({o.name: len(o.data.polygons) for o in bpy.data.objects})
