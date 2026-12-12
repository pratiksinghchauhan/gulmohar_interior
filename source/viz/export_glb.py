"""Export the house as a light GLB for the in-page 3D viewer.
usage: [GBUDGET=1] python viz/export_glb.py OUT.glb
Objects are grouped by storey: f0/f1/f2 (floor contents), c0/c1/c2 (ceiling slabs, roofs and covers above each storey), site.
Materials become flat colours (mean of each texture), so the file stays small."""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy, bmesh
import numpy as np
from lib import *
import house

OUT = sys.argv[-1]
t0 = time.time()
house.build(day=True, evening=False)
sc = bpy.context.scene
bpy.context.view_layer.update()

# 1. drop lights/cameras, realise collection instances
for o in list(sc.objects):
    if o.type in ('LIGHT', 'CAMERA', 'LIGHT_PROBE'):
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:
    if o.instance_type == 'COLLECTION' and o.instance_collection:
        o.select_set(True)
if bpy.context.selected_objects:
    bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    bpy.ops.object.duplicates_make_real(use_base_parent=False, use_hierarchy=False)
bpy.context.view_layer.update()

# 2. flat materials
_img_mean = {}
def img_mean(img):
    if img.name in _img_mean: return _img_mean[img.name]
    try:
        n = len(img.pixels)
        a = np.empty(n, dtype=np.float32); img.pixels.foreach_get(a)
        a = a.reshape(-1, 4)[::7, :3]
        c = a.mean(axis=0)
        if not img.colorspace_settings.is_data:   # pixels are linear already in Blender
            pass
        _img_mean[img.name] = tuple(float(x) for x in c)
    except Exception:
        _img_mean[img.name] = (0.7, 0.7, 0.7)
    return _img_mean[img.name]

def find_color(sock, depth=0):
    """Follow a colour socket back to something with a colour."""
    if depth > 6: return None
    if not sock.is_linked:
        v = sock.default_value
        try: return tuple(v[:3])
        except TypeError: return (v, v, v)
    n = sock.links[0].from_node
    if n.type == 'TEX_IMAGE' and n.image: return img_mean(n.image)
    if n.type == 'RGB': return tuple(n.outputs[0].default_value[:3])
    if n.type in ('MIX', 'MIX_RGB'):
        ins = [s for s in n.inputs if s.type == 'RGBA']
        cs = [find_color(s, depth + 1) for s in ins]
        cs = [c for c in cs if c]
        if not cs: return None
        if n.type == 'MIX' and getattr(n, 'blend_type', 'MIX') == 'MULTIPLY' and len(cs) == 2:
            return tuple(a * b for a, b in zip(*cs))
        return tuple(sum(x) / len(cs) for x in zip(*cs))
    if n.type == 'VALTORGB':
        els = n.color_ramp.elements
        return tuple(sum(e.color[i] for e in els) / len(els) for i in range(3))
    for s in n.inputs:
        if s.type == 'RGBA':
            c = find_color(s, depth + 1)
            if c: return c
    return None

OVR = {'floor_marble': (0.86, 0.83, 0.78), 'bath_wall': (0.84, 0.81, 0.76), 'grass': (0.28, 0.36, 0.18),
       'velvet_camel': (0.62, 0.45, 0.30), 'linen_oat': (0.80, 0.75, 0.66), 'linen_white': (0.92, 0.90, 0.86),
       'mattress': (0.92, 0.90, 0.86), 'drape_linen': (0.82, 0.78, 0.70), 'bath_floor': (0.82, 0.79, 0.73)}
flat = {}
def flat_mat(m):
    if m is None: return None
    if m.name in flat: return flat[m.name]
    col, alpha, emit, rough, metal = (0.75, 0.75, 0.75), 1.0, None, 0.6, 0.0
    if m.use_nodes:
        bs = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
        if bs:
            b = bs[0]
            col = find_color(b.inputs['Base Color']) or col
            rough = b.inputs['Roughness'].default_value if not b.inputs['Roughness'].is_linked else 0.6
            metal = b.inputs['Metallic'].default_value if not b.inputs['Metallic'].is_linked else 0.0
            tr = b.inputs.get('Transmission Weight') or b.inputs.get('Transmission')
            if tr is not None and not tr.is_linked and tr.default_value > 0.3: alpha = 0.12; col = (0.80, 0.86, 0.88); rough = 0.05
            if not b.inputs['Alpha'].is_linked and b.inputs['Alpha'].default_value < 0.9: alpha = min(alpha, max(0.2, b.inputs['Alpha'].default_value))
            es = b.inputs.get('Emission Strength')
            if es is not None and es.default_value > 0.5:
                ec = find_color(b.inputs['Emission Color'])
                if ec and max(ec) > 0.05: emit = ec
        elif any(n.type == 'EMISSION' for n in m.node_tree.nodes):
            e = [n for n in m.node_tree.nodes if n.type == 'EMISSION'][0]
            emit = find_color(e.inputs['Color']) or (1, 0.8, 0.5); col = emit
        elif any(n.type == 'BSDF_GLASS' for n in m.node_tree.nodes):
            alpha = 0.3; col = (0.85, 0.9, 0.92)
        else:
            col = tuple(m.diffuse_color[:3])
    for k, v in OVR.items():
        if m.name.startswith(k): col = v
    if 'neighbour' in m.name: col = (0.82, 0.8, 0.76)
    nm = bpy.data.materials.new('F_' + m.name)
    nm.use_nodes = True
    b = nm.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*[min(1.0, max(0.0, c)) for c in col], 1)
    b.inputs['Roughness'].default_value = max(0.25, rough)
    b.inputs['Metallic'].default_value = metal
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try: nm.surface_render_method = 'BLENDED'
        except Exception: nm.blend_method = 'BLEND'
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 1.0
    flat[m.name] = nm
    return nm

# 3. realise every object as a plain mesh (modifiers applied), decimate heavy ones
bpy.ops.object.select_all(action='DESELECT')
objs = [o for o in sc.objects if o.type in ('MESH', 'CURVE', 'FONT', 'SURFACE', 'META')]
for o in sc.objects:
    o.hide_viewport = False; o.hide_set(False)
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.convert(target='MESH')
for o in list(sc.objects):
    if o.type == 'EMPTY':
        pass
meshes = [o for o in sc.objects if o.type == 'MESH']
deps = bpy.context.evaluated_depsgraph_get()
tot = 0
DROP = ('island_tree', 'book_encyclopedia', 'potted_plant_01_pebble', 'globe')
for o in list(meshes):
    if o.name.startswith(DROP):
        meshes.remove(o); bpy.data.objects.remove(o, do_unlink=True)
for o in meshes:
    if o.data.users > 1: o.data = o.data.copy()
    nf = len(o.data.polygons)
    cap = 450
    if nf > cap:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bm.free()
        mod = o.modifiers.new('dec', 'DECIMATE'); mod.ratio = max(0.03, cap / nf)
        bpy.context.view_layer.objects.active = o
        try: bpy.ops.object.modifier_apply(modifier='dec')
        except Exception as e: print('dec fail', o.name, e)
    for i, s in enumerate(o.material_slots):
        if s.material: o.material_slots[i].material = flat_mat(s.material)
    tot += len(o.data.polygons)
print('meshes', len(meshes), 'faces', tot, flush=True)
import collections
_agg = collections.Counter()
for o in meshes: _agg[o.name.split('.')[0][:22]] += len(o.data.polygons)
print(_agg.most_common(25), flush=True)

# 4. bucket by storey and join
def bucket(o):
    mw = o.matrix_world
    zs = [(mw @ Vector(c)).z for c in o.bound_box]
    z0 = min(zs)
    if z0 < -0.05: return 'site'
    keep = o.name.startswith(('fan_', 'geyser'))   # ceiling fans + geysers stay with their room, not the ceiling layer
    for fl in (2, 1, 0):
        if z0 >= FLOOR_Z[fl] - 0.25:
            return f'c{fl}' if (z0 >= FLOOR_Z[fl] + 2.05 and not keep) else f'f{fl}'
    return 'f0'
from mathutils import Vector
groups = {}
for o in meshes:
    if any(m and 'neighbour' in m.name for m in o.data.materials):
        bpy.data.objects.remove(o, do_unlink=True); continue
    groups.setdefault(bucket(o), []).append(o)
for k, lst in groups.items():
    for o in lst:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.ops.object.select_all(action='DESELECT')
    for o in lst: o.select_set(True)
    bpy.context.view_layer.objects.active = lst[0]
    if len(lst) > 1: bpy.ops.object.join()
    lst[0].name = k
    print(k, len(lst), 'objects', len(lst[0].data.polygons), 'faces', flush=True)
for o in list(sc.objects):
    if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
# trim the ground plane to a small apron around the plot
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_apply=True, export_yup=True,
                          export_texcoords=False, export_normals=True, export_cameras=False, export_lights=False)
print('EXPORTED', OUT, os.path.getsize(OUT) // 1024, 'KB', round(time.time() - t0), 's', flush=True)
