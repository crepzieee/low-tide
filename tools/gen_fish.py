"""Turns real fish (CC0 photo scans by ffish.asia / floraZia) and MIT reef animals into light game models.
Each becomes a near mesh, a far mesh and one texture. Fish face +z, y is up, colour alpha is how much a point swings with the tail or wing.
Scans are photographed from both sides and the pictures laid back on a simplified body, so a 150k triangle scan survives as 1500.
usage: gen_fish.py <scan dir> <reef glb dir> <open-water animals dir> <web/a>   (credits: CREDITS.md)"""
import sys, os, json, base64, math, numpy as np, bpy, bmesh
from mathutils import Matrix, Vector
from PIL import Image
from scipy import ndimage as nd
SC, RF, OW, OUT = sys.argv[1:5]; only = sys.argv[5:]; TMP = '/tmp/fishtmp'; os.makedirs(TMP, exist_ok=True)
# name: source, file, metres long, near and far triangles, texture width, kind (tail side to side, FLAP wings, VERT tail up and down, STILL)
L = dict(
  sardine=(SC, 'scan_sardine', .19, 420, 90, 512, ''), fusilier=(SC, 'scan_fusilier', .32, 600, 110, 512, ''), neptune=(SC, 'scan_neptune', .46, 1100, 160, 1024, ''), parrot=(SC, 'scan_steephead', .72, 1300, 180, 1024, ''),
  knifejaw=(SC, 'scan_knifejaw_barred', .46, 1000, 150, 512, ''), lion=(SC, 'scan_lionfish', .40, 2000, 300, 1024, ''), snap=(SC, 'scan_redseabream', .62, 1000, 150, 512, ''), trevally=(SC, 'scan_gianttrevally', 1.15, 1200, 170, 1024, ''),
  cuda=(SC, 'scan_barracuda', 1.45, 1000, 150, 1024, ''), grouper=(SC, 'scan_yellowgrouper', 2.4, 2600, 350, 2048, ''), tuna=(SC, 'scan_bluefin', 2.7, 1900, 260, 1024, ''), moray=(SC, 'scan_moray', 2.5, 1500, 260, 1024, ''), puffer=(SC, 'scan_stripedpuffer', .45, 900, 140, 512, ''), wrasse=(SC, 'scan_wrasse_kyusen', .34, 700, 120, 512, ''),
  anthias=(RF, 'anthias', .13, 600, 90, 256, ''), chromis=(RF, 'chromis', .11, 500, 80, 256, ''), clown=(RF, 'clownfish', .13, 1100, 130, 512, ''), tang=(RF, 'bluetang', .27, 1000, 130, 512, ''), ytang=(RF, 'yellowtang', .22, 900, 120, 512, ''), butter=(RF, 'butterflyfish', .21, 900, 120, 512, ''), angel=(RF, 'angelfish', .38, 1200, 160, 512, ''),
  hammer=(RF, 'hammerhead', 4.6, 3400, 500, 1024, ''), blacktip=(RF, 'blacktip', 2.1, 2200, 320, 1024, ''), whaleshark=(RF, 'whaleshark', 11., 4600, 800, 1024, ''), turtle=(RF, 'turtle', 1.35, 3400, 450, 1024, 'FLAP'), ray=(RF, 'eagleray', 2.6, 2600, 350, 1024, 'FLAP'),
  shark=(OW, 'fish/shark', 5.2, 4200, 600, 2048, ''), whale=(OW, 'blue_whale_-_textured', 21., 2500, 900, 1024, 'VERT'),
  redcrab=(RF, 'redcrab', .34, 1500, 200, 512, 'STILL'), hermit=(RF, 'hermitcrab', .26, 1300, 180, 512, 'STILL'), urchin=(RF, 'urchin', .34, 1500, 260, 256, 'STILL'), starfish=(RF, 'starfish', .42, 900, 120, 512, 'STILL'))
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=path); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); keep = []
    for o in [o for o in bpy.data.objects if o.type == 'MESH']:
        n = len(o.data.polygons)
        if n in (12, 80) or 'Icosphere' in o.name: continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); keep.append((o.name, me))
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    obs = []
    for n, me in keep: q = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(q); obs.append(q)
    bpy.ops.object.select_all(action='DESELECT')
    for q in obs: q.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    return bpy.context.view_layer.objects.active
def co(o): a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def put(o, a): o.data.vertices.foreach_set('co', a.astype(np.float32).ravel()); o.data.update()
def straighten(p, spread=False):
    """Scans lie at an angle and a little bent: thickness to x, length to z (nose +), then the spine is pulled straight."""
    p = p - p.mean(0); w, v = np.linalg.eigh(np.cov(p[::7].T)); th, le = v[:, 0], v[:, 2]
    if spread: th = np.array([0, 1., 0]); le = np.array([1., 0, 0])   # a lionfish is as wide as it is tall
    if le[0] > 0: le = -le                      # heads point to -x in the scans
    up = np.cross(le, th); 
    if up[2] < 0: th = -th; up = np.cross(le, th)
    x = np.cross(up, le); q = np.stack([p @ x, p @ up, p @ le], 1); z = q[:, 2]; e = np.linspace(z.min(), z.max(), 26); m = .5 * (e[1:] + e[:-1]); c = np.array([np.median(q[(z >= a) & (z <= b), 0]) if ((z >= a) & (z <= b)).sum() > 5 else 0 for a, b in zip(e, e[1:])]); f = np.polyfit(m, c, 4); q[:, 0] -= np.polyval(f, z); return q
def weld(o, d): b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=d); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=d * .2); b.to_mesh(o.data); b.free()
def islands(o, least):
    """Drops loose crumbs of a scan."""
    b = bmesh.new(); b.from_mesh(o.data); seen = set(); kill = []; 
    for v in b.verts:
        if v in seen: continue
        st = [v]; seen.add(v); g = []
        while st:
            u = st.pop(); g.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w not in seen: seen.add(w); st.append(w)
        if len(g) < least: kill += g
    bmesh.ops.delete(b, geom=kill, context='VERTS'); b.to_mesh(o.data); b.free()
def decimate(o, n):
    k = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if k > n: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / k; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
def simplify(o, n):
    """For scans, whose layers and pinholes stop Blender's own. Their own texture map is not needed any more."""
    import fast_simplification as fs
    me = o.data; me.calc_loop_triangles(); f = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', f); f = f.reshape(-1, 3); p, f = fs.simplify(co(o), f, target_reduction=max(0., 1 - n / len(f)), agg=5); m = bpy.data.meshes.new('s'); m.from_pydata(p.tolist(), [], f.tolist()); m.validate(); o.data = m
def skin(o):
    """One closed skin over a scan that came in overlapping pieces: mark every cell the surface touches, fill the inside, wrap it."""
    from skimage.measure import marching_cubes
    me = o.data; me.calc_loop_triangles(); f = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', f); t = co(o)[f.reshape(-1, 3)]; lo = t.min((0, 1)); h = float(np.ptp(t.reshape(-1, 3), 0).max()) / 340; pad = 5; g = np.zeros(np.ceil(np.ptp(t.reshape(-1, 3), 0) / h).astype(int) + 2 * pad + 1, bool)
    for a in np.linspace(0, 1, 5):
        for b in np.linspace(0, 1 - a, 5): i = ((t[:, 0] * (1 - a - b) + t[:, 1] * a + t[:, 2] * b - lo) / h + pad).round().astype(int); g[i[:, 0], i[:, 1], i[:, 2]] = True
    g = nd.binary_closing(g, iterations=2); g = nd.binary_fill_holes(g)
    for ax in range(3): g |= np.stack([nd.binary_fill_holes(q) for q in np.moveaxis(g, ax, 0)], ax) if ax != 1 else False   # slices close what a pinhole leaves open
    l, n = nd.label(g); g = l == np.argmax(np.bincount(l.ravel())[1:]) + 1; v, f, _, _ = marching_cubes(nd.gaussian_filter(g.astype(np.float32), .7), .42); m = bpy.data.meshes.new('k'); m.from_pydata(((v - pad) * h + lo).tolist(), [], f[:, ::-1].tolist()); o.data = m
def emit(o):
    for m in o.data.materials:
        t = m.node_tree; im = next(l.from_node for n in t.nodes if n.type == 'BSDF_PRINCIPLED' for l in n.inputs['Base Color'].links) if any(n.type == 'BSDF_PRINCIPLED' for n in t.nodes) else next(n for n in t.nodes if n.type == 'TEX_IMAGE'); e = t.nodes.new('ShaderNodeEmission'); 
        while im.type != 'TEX_IMAGE': im = next(l.from_node for i in im.inputs for l in i.links)
        t.links.new(im.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
def side(o, s, lo, hi, W, H, f):
    """Flat photograph of one side. The body is in game axes: x thickness, y up, z forward."""
    S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = 5; S.cycles.use_denoising = False; S.render.film_transparent = True; S.view_settings.view_transform = 'Standard'; S.render.resolution_x, S.render.resolution_y = W, H; S.cycles.max_bounces = 0
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; q = bpy.data.objects.new('c', c); S.collection.objects.link(q); S.camera = q; D = max(hi - lo); c.ortho_scale = hi[2] - lo[2]; c.clip_end = D * 9; c.clip_start = D * .001; m = .5 * (lo + hi)
    q.matrix_world = Matrix(((0, 0, s, s * D * 3), (0, 1, 0, m[1]), (-s, 0, 0, m[2]), (0, 0, 0, 1))); S.render.pixel_aspect_x = 1; S.render.pixel_aspect_y = ((hi[1] - lo[1]) / H) / ((hi[2] - lo[2]) / W) if True else 1
    if S.render.pixel_aspect_y < 1: S.render.pixel_aspect_x = 1 / S.render.pixel_aspect_y; S.render.pixel_aspect_y = 1
    S.render.filepath = f; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(q); a = np.asarray(Image.open(f).convert('RGBA')).astype(np.float32); return a
def bleed(a):
    k = nd.binary_erosion(a[..., 3] > 250, iterations=1); i = nd.distance_transform_edt(~k, return_distances=False, return_indices=True); return a[..., :3][i[0], i[1]]
D = {}
def pack(name, o, uvf, wf, sc):
    me = o.data; me.calc_loop_triangles()
    for p in me.polygons: p.use_smooth = True
    nl = len(me.loops); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); P = co(o)[vi] * sc; nr = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3); lt = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', lt)
    uv = uvf(P / sc, nr, lt); lo, hi = P.min(0), P.max(0); s = float((hi - lo).max()); um = float(max(np.abs(uv).max(), 1e-6)); col = np.c_[np.full((nl, 3), 1 / 1.3), wf(P)]
    r = np.zeros(nl, dtype=[('p', 'u2', 3), ('u', 'i2', 2), ('n', 'i1', 3), ('c', 'u1', 4)]); r['p'] = np.round((P - lo) / s * 65535); r['u'] = np.round(uv / um * 32767); r['n'] = np.round(nr * 127); r['c'] = np.round(np.clip(col, 0, 1) * 255); _, first, inv = np.unique(r.view(f'V{r.itemsize}'), return_index=True, return_inverse=True); R = r[first]; idx = inv.ravel()[lt]
    D[name] = dict(n=len(R), lo=[round(float(x), 4) for x in lo], sc=round(s, 5), um=round(um, 5), cs=1.3, g=[['fish', 0, len(idx)]], p=b64(R['p']), u=b64(R['u']), nr=b64(np.c_[R['n'], np.zeros(len(R), np.int8)]), c=b64(R['c']), i=b64(idx.astype(np.uint16)), big=False); print(name, len(R), 'verts', len(idx) // 3, 'tris', np.round(hi - lo, 2), flush=True)
def weight(kind, P):
    lo, hi = P.min(0), P.max(0); t = (hi[2] - P[:, 2]) / (hi[2] - lo[2])
    if kind == 'FLAP': return ss(.16, 1., np.abs(P[:, 0]) / hi[0])
    if kind == 'STILL': return np.ones(len(P))
    return ss(.20, .97, t)
for name, (src, f, LEN, near, far, W, kind) in L.items():
    if only and name not in only: continue
    o = load(f'{src}/{f}.glb'); scan = src == SC; flat = scan or name in ('anthias', 'chromis', 'clown', 'tang', 'ytang', 'butter', 'angel')
    if scan:
        weld(o, 1e-6); put(o, straighten(co(o), name == 'lion')); ext = np.ptp(co(o), 0); weld(o, ext[2] * 3e-4); islands(o, 400)
    else:                                         # y up in glTF is z up here; heads: reef +x, shark and whale found by eye
        p = co(o); p = np.stack([-p[:, 1], p[:, 2], p[:, 0]], 1) if src == RF else np.stack([-p[:, 1], p[:, 2], -p[:, 0]], 1) if name == 'shark' else np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1)
        if src == RF: p[:, 0] *= -1; p = p * [-1, 1, 1]
        p = p * [1, 1, 1]; put(o, p); weld(o, np.ptp(p, 0)[2] * 1e-5)
    p = co(o); lo, hi = p.min(0), p.max(0); p = (p - .5 * (lo + hi)) * 10 / (hi[2] - lo[2])   # one size for all, the simplifier dislikes tiny numbers
    if name == 'starfish': p = p[:, [1, 0, 2]] * [-1, 1, 1]   # flat on the sand
    if kind == 'STILL': p[:, 1] -= p[:, 1].min()
    put(o, p); lo, hi = p.min(0), p.max(0); sc = LEN / (hi[2] - lo[2]); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    # make sure the outside is out
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); 
    if scan: bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    if flat:
        emit(o); H = W // 2; a = [bleed(side(o, s, lo, hi, W, H, f'{TMP}/{name}{s}.png')) for s in (1, -1)]; Image.fromarray(np.clip(np.concatenate(a), 0, 255).astype(np.uint8)).save(f'{OUT}/fish_{name}.webp', quality=86, method=6)
        def uvf(P, n, lt):
            # one side per triangle, so nothing smears across the back; v runs down the picture
            T = lt.reshape(-1, 3); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])[:, 0]; s = np.zeros(len(P)); s[T] = np.where(np.abs(fn) < 1e-12, n[T[:, 0], 0], fn)[:, None]; r = s > 0
            u = np.where(r, (hi[2] - P[:, 2]), (P[:, 2] - lo[2])) / (hi[2] - lo[2]); v = np.clip((hi[1] - P[:, 1]) / (hi[1] - lo[1]), .004, .996) * .5 + np.where(r, 0, .5); return np.stack([u, v], 1)
    else:
        ims = []
        for m in o.data.materials:
            b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None); q = b.inputs['Base Color'].links[0].from_node
            while q.type != 'TEX_IMAGE': q = next(l.from_node for i in q.inputs for l in i.links)
            ims.append(q.image)
        im = ims[0]; assert len({i.name for i in ims}) == 1, [i.name for i in ims]; a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3]; Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).resize((min(W, im.size[0]),) * 2, Image.LANCZOS).save(f'{OUT}/fish_{name}.webp', quality=86, method=6)
        def uvf(P, n, lt): u = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); return np.stack([u[:, 0], 1 - u[:, 1]], 1)
    if scan and name not in ('fusilier', 'neptune'): skin(o)   # those two came as one clean piece
    (simplify if flat else decimate)(o, near); pack('f_' + name, o, uvf, lambda P: weight(kind, P), sc); (simplify if flat else decimate)(o, far); pack('f_' + name + '_far', o, uvf, lambda P: weight(kind, P), sc)
    D['f_' + name]['kind'] = kind
j = f'{OUT}/fish.json'; old = json.load(open(j)) if only and os.path.exists(j) else {}; old.update(D); json.dump(old, open(j, 'w'), separators=(',', ':')); print(os.path.getsize(j))
