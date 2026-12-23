"""Small Blender helpers. All modelling happens in Godot axes (x right, y up, -z forward) and is converted on the way in."""
import bpy, numpy as np, math, os
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name):
    m = bpy.data.materials.get(name)
    if not m: m = bpy.data.materials.new(name)
    return m
def mesh(name, v, f, material='rock', uv=None, color=None, smooth=True):
    """v (n,3) in Godot axes; f list/array of faces; uv per-loop (l,2); color per-vertex rgba"""
    v = np.asarray(v, np.float32); me = bpy.data.meshes.new(name)
    b = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
    me.from_pydata(b.tolist(), [], f.tolist() if hasattr(f, 'tolist') else f); 
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    if color is not None: me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.asarray(color, np.float32).ravel())
    me.materials.append(mat(material)); me.validate(); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def modifier(o, kind, **k):
    m = o.modifiers.new(kind, kind)
    for a, b in k.items(): setattr(m, a, b)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.modifier_apply(modifier=m.name); o.select_set(False); return o
def join(name, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); objs[0].name = name; objs[0].data.name = name; objs[0].select_set(False); return objs[0]
def export(path, objs=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in (objs or bpy.context.scene.objects): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_yup=True, export_apply=True, export_vertex_color='ACTIVE', export_animations=False, export_image_format='NONE', export_tangents=False)
    print(os.path.basename(path), [(o.name, len(o.data.polygons)) for o in (objs or bpy.context.scene.objects)][:12], round(os.path.getsize(path) / 1e6, 1), 'MB')
def save(path): bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
