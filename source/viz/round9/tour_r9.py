"""360 panoramas per room + 3D cutaway ("dollhouse") per floor.
usage: tour.py pano NAME[,NAME..] [--res 3072x1536] [--samples 40]
       tour.py cut 0|1|2 [--res 1920x1200] [--samples 64]
"""
import sys, math, json, time
BASE = '/tmp/claude-0/s/502535891025/scratchpad'
mode, which = sys.argv[1], sys.argv[2]
rest = sys.argv[3:]
opt = dict(zip(rest[::2], rest[1::2]))
sys.argv = [sys.argv[0], '--view', 'living']
src = open(f'{BASE}/viz/render.py').read().replace('\nmain()', '')
sys.path.insert(0, f'{BASE}/viz')
exec(compile(src, 'render.py', 'exec'))
import bpy
from mathutils import Vector

# name: (floor, u, v, eye_h, exposure)
PANOS = {
    'living':     (0, 11.6, 29.0, 1.5, 2.2),
    'dining':     (0, 10.9, 17.2, 1.5, 2.1),
    'kitchen':    (0, 15.8, 5.0, 1.5, 2.4),
    'understair': (0, 7.6, 16.6, 1.5, 2.3),
    'guest':      (0, 8.9, 7.8, 1.5, 2.5),
    'backyard':   (0, 9.0, -3.5, 1.6, 0.5),
    'lounge':     (1, 11.0, 15.6, 1.5, 2.0),
    'parents':    (1, 9.0, 4.5, 1.5, 2.5),
    'master':     (1, 13.0, 33.6, 1.5, 2.7),
    'mbath':      (1, 6.0, 29.8, 1.5, -0.7),
    'balcony':    (1, 4.4, 37.6, 1.5, 0.6),
    'office':     (2, 5.8, 5.5, 1.5, 2.0),
    'terrace':    (2, 11.5, 33.0, 1.6, 0.4),
    'pooja':      (2, 3.0, 28.0, 1.5, 0.8),
    'mdress':     (1, 15.0, 23.3, 1.5, 2.7),
    'pdress':     (1, 15.4, 7.3, 1.5, 3.0),
    'gbath':      (0, 5.2, 22.0, 1.5, -0.5),
    'pbath':      (1, 16.0, 3.2, 1.5, -0.3),
    'bath2':      (2, 15.6, 2.6, 1.5, -0.3),
    'terrace2':   (2, 9.9, 26.9, 1.6, 1.3),
}


def base_scene(samples, res):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 5; sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 8; sc.cycles.transparent_max_bounces = 8
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0; sc.cycles.sample_clamp_indirect = 8.0
    w, h = map(int, res.split('x'))
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    house.build(day=True, evening=False)
    use_gpu(sc)
    setup_world(day=True)
    return sc


if mode == 'pano':
    sc = base_scene(int(opt.get('--samples', 40)), opt.get('--res', '3072x1536'))
    setup_sun(105, 35)
    cam = bpy.data.cameras.new('pano'); cam.type = 'PANO'; cam.panorama_type = 'EQUIRECTANGULAR'
    cam.clip_start = 0.05
    ob = bpy.data.objects.new('pano', cam); sc.collection.objects.link(ob); sc.camera = ob
    ob.rotation_euler = (math.radians(90), 0, math.radians(-90))   # image centre faces east (+X)
    for name in which.split(','):
        fl, u, v, eh, ex = PANOS[name]
        ob.location = W(MU(u), v, FLOOR_Z[fl] + eh)
        sc.view_settings.exposure = ex
        sc.render.filepath = f'{BASE}/tour{SUF}/pano_{name}.png'
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print('DONE pano', name, round(time.time() - t0), 's', flush=True)

elif mode == 'cut':
    fl = int(which)
    sc = base_scene(int(opt.get('--samples', 64)), opt.get('--res', '1920x1200'))
    setup_sun(150, 55)
    cut = FLOOR_Z[fl] + 1.75
    dg = bpy.context.evaluated_depsgraph_get()
    hidden = 0
    for o in list(sc.objects):
        if o.type == 'EMPTY' and o.instance_type == 'COLLECTION':
            if o.matrix_world.translation.z > cut - 0.2 or 'tree' in o.name:
                o.hide_render = True; hidden += 1
            continue
        if o.type != 'MESH': continue
        mw = o.matrix_world
        zs = [(mw @ Vector(c)).z for c in o.bound_box]
        if min(zs) > cut - 0.01 or 'neighbour' in [m.name for m in o.data.materials if m] :
            o.hide_render = True; hidden += 1; continue
        if max(zs) > cut:
            mi = mw.inverted()
            for vtx in o.data.vertices:
                p = mw @ vtx.co
                if p.z > cut:
                    p.z = cut; vtx.co = mi @ p
            o.data.update()
    # also hide lights' visible emitters? keep lights, they still light the floor
    for o in sc.objects:
        if o.type == 'LIGHT' and o.data.type == 'AREA' and o.location.z > cut + 1.0:
            o.hide_render = True
    print('hidden', hidden)
    # camera: from south-east, elevated, looking at floor centre
    span = {0: (-9.0, 41.0), 1: (-0.5, 40.5), 2: (-0.5, 40.5)}[fl]
    cv = (span[0] + span[1]) / 2
    cam = bpy.data.cameras.new('cut'); cam.lens = {0: 27, 1: 30, 2: 30}[fl]; cam.sensor_width = 36
    ob = bpy.data.objects.new('cut', cam); sc.collection.objects.link(ob); sc.camera = ob
    tgt = W(13.0, cv, FLOOR_Z[fl])
    ob.location = W(-14.0, cv + 2.0, FLOOR_Z[fl] + 14.0)
    ob.rotation_euler = (tgt - ob.location).to_track_quat('-Z', 'Y').to_euler()
    sc.view_settings.exposure = 1.3
    sc.render.filepath = f'{BASE}/tour{SUF}/cut_{fl}.png'
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print('DONE cut', fl, round(time.time() - t0), 's', flush=True)
