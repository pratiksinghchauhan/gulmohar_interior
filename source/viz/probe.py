import sys, math
sys.argv = [sys.argv[0]] + ['--view', sys.argv[1], '--res', '1440x900', '--samples', '1'] ; PIX = None
src = open('/tmp/claude-0/s/502535891025/scratchpad/viz/render.py').read().replace('\nmain()', '')
sys.path.insert(0, '/tmp/claude-0/s/502535891025/scratchpad/viz')
exec(compile(src, 'render.py', 'exec'))
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1440, 900
house.build(day=True, evening=False)
setup_camera(args.view)
cam = sc.camera
dg = bpy.context.evaluated_depsgraph_get()
fr = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]  # tr, br, bl, tl
tr, br, bl, tl = fr
for (px, py) in [(1150, 215), (1190, 225), (640, 290), (600, 292), (540, 585), (560, 300), (1130, 210)]:
    fx, fy = px / 1440, py / 900
    top = tl.lerp(tr, fx); bot = bl.lerp(br, fx)
    pt = top.lerp(bot, fy)
    d = (pt - cam.location).normalized()
    hit, loc, nor, idx, ob, mw = sc.ray_cast(dg, cam.location, d)
    print('PIX', px, py, hit, ob.name if ob else None, tuple(round(x, 2) for x in loc), tuple(round(x, 2) for x in nor), ob.active_material.name if ob and ob.active_material else None)
def inside(ob, p, eps=0.02):
    if ob.type != 'MESH': return False
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    mn = [min(v[i] for v in bb) for i in range(3)]; mx = [max(v[i] for v in bb) for i in range(3)]
    return all(mn[i] - eps <= p[i] <= mx[i] + eps for i in range(3))
for p in [Vector((10.18, 2.84, 2.67)), Vector((10.2, 5.96, 2.67)), Vector((9.45, 5.87, 0.82)), Vector((9.42, 5.7, 2.39))]:
    print('AT', tuple(round(x,2) for x in p), [o.name for o in sc.objects if inside(o, p)])
for o in sc.objects:
    if o.type == 'LIGHT' and 9.5 < o.location.x < 11 : print('LIGHT', o.name, o.data.type, tuple(round(x,2) for x in o.location), getattr(o.data,'is_portal',None), o.data.energy)
