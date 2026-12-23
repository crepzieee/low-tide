"""Packs the Blender scenes for the browser: quantised, AO baked per vertex, base64 in JSON.
usage: web_pack.py <out.json> <blend> [name=decimate ...]"""
import sys, json, base64, numpy as np, bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out, blend = sys.argv[1:3]; dec = dict(a.split('=') for a in sys.argv[3:] if '=' in a); AO = {a[3:] for a in sys.argv[3:] if a.startswith('ao:')}; only = {a[5:] for a in sys.argv[3:] if a.startswith('only:')}
bpy.ops.wm.open_mainfile(filepath=blend); D = {}; rng = np.random.default_rng(1)
def rays(k):
    i = np.arange(k) + .5; z = 1 - i / k * .96; r = np.sqrt(1 - z * z); a = i * 2.39996; return np.stack([r * np.cos(a), r * np.sin(a), z], 1)
HS = rays(28); b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode(); MESH = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in MESH:
    if o.name in dec:
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = float(dec[o.name]); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
tree = None
if AO:
    V, F = [], []
    for o in MESH:
        if any(k in o.name for k in ('rope', 'sail', '_far')): continue
        n = len(V); V += [p.co[:] for p in o.data.vertices]; F += [[n + i for i in p.vertices] for p in o.data.polygons]
    tree = BVHTree.FromPolygons(V, F)
for o in MESH:
    if only and o.name not in only: continue
    me = o.data; me.calc_loop_triangles(); nl = len(me.loops); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); nr = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3)
    uv = np.zeros((nl, 2), np.float32)
    if me.uv_layers: me.uv_layers[0].data.foreach_get('uv', uv.ravel()) if False else None; u = np.empty(nl * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', u); uv = u.reshape(-1, 2)
    col = np.ones((nl, 4), np.float32); ca = me.color_attributes.get('Col')
    if ca: c = np.empty(len(me.vertices) * 4, np.float32); ca.data.foreach_get('color', c); col = c.reshape(-1, 4)[vi]
    ps = me.polygons; pid = np.empty(nl, np.int32); pc = np.empty(len(ps) * 3, np.float32); ps.foreach_get('center', pc); pc = pc.reshape(-1, 3); st = np.empty(len(ps), np.int32); tt = np.empty(len(ps), np.int32); ps.foreach_get('loop_start', st); ps.foreach_get('loop_total', tt); mi = np.empty(len(ps), np.int32); ps.foreach_get('material_index', mi)
    for s, t, i in zip(st, tt, range(len(ps))): pid[s:s + t] = i
    lt = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', lt); tp = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('polygon_index', tp)
    ao = np.ones(nl, np.float32)
    if o.name in AO:
        smooth = ps[0].use_smooth; key = vi if smooth else np.arange(nl); done = {}
        for l in range(nl):
            k = key[l]
            if k in done: ao[l] = done[k]; continue
            n = Vector(nr[l]); p = Vector(co[vi[l]]); p = p.lerp(Vector(pc[pid[l]]), .18) + n * .03; t = n.orthogonal().normalized(); b = n.cross(t); h = 0.
            for x, y, z in HS:
                r = tree.ray_cast(p, t * x + b * y + n * z, 13.)
                if r[0] is None: h += 1
                else: h += min(1, r[3] / 13.) * .55
            done[k] = ao[l] = h / len(HS)
    P = np.stack([co[vi][:, 0], co[vi][:, 2], -co[vi][:, 1]], 1); Nn = np.stack([nr[:, 0], nr[:, 2], -nr[:, 1]], 1); lo, hi = P.min(0), P.max(0); sc = max((hi - lo).max(), 1e-6)
    q = np.round((P - lo) / sc * 65535).astype(np.uint16); nq = np.round(Nn * 127).astype(np.int8); um = max(np.abs(uv).max(), 1e-6); uq = np.round(uv / um * 32767).astype(np.int16); cs = 1.3; cq = np.round(np.clip(np.c_[col[:, :3] / cs, ao if o.name in AO else col[:, 3]], 0, 1) * 255).astype(np.uint8)
    rec = np.zeros(nl, dtype=[('p', 'u2', 3), ('u', 'i2', 2), ('n', 'i1', 3), ('c', 'u1', 4)]); rec['p'], rec['u'], rec['n'], rec['c'] = q, uq, nq, cq; un, first, inv = np.unique(rec.view(f'V{rec.itemsize}'), return_index=True, return_inverse=True); inv = inv.ravel(); R_ = rec[first]; T = inv[lt].reshape(-1, 3)
    parts = {}
    for k, m in enumerate(me.materials):
        t = T[mi[tp] == k]; 
        if len(t): parts.setdefault(m.name, []).append(t)
    order = [np.concatenate(v) for v in parts.values()]; idx = np.concatenate(order).ravel(); g, s = [], 0
    remap = np.full(len(R_), -1, np.int64); u_, fi = np.unique(idx, return_index=True); ordv = u_[np.argsort(fi)]; remap[ordv] = np.arange(len(ordv)); idx = remap[idx]; R_ = R_[ordv]   # cache-friendly order, deltas compress well
    for n, t in zip(parts, order): g.append([n, s, len(t) * 3]); s += len(t) * 3
    big = len(R_) > 65535; D[o.name] = dict(n=len(R_), lo=[round(float(x), 4) for x in lo], sc=round(float(sc), 5), um=round(float(um), 5), cs=cs, g=g, p=b64(R_['p']), u=b64(R_['u']), nr=b64(np.c_[R_['n'], np.zeros(len(R_), np.int8)]), c=b64(R_['c']), i=b64(idx.astype(np.uint32 if big else np.uint16)), big=big)
    print(o.name, len(R_), 'verts', len(idx) // 3, 'tris', [x[0] for x in g])
json.dump(D, open(out, 'w'), separators=(',', ':'))
