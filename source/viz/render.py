import sys, os, math, argparse, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
from lib import *
import house

ap = argparse.ArgumentParser()
ap.add_argument('--view', default='living')
ap.add_argument('--res', default='960x600')
ap.add_argument('--samples', type=int, default=64)
ap.add_argument('--evening', action='store_true')
ap.add_argument('--out', default='/tmp/claude-0/s/502535891025/scratchpad/renders')
ap.add_argument('--save_blend', action='store_true')
ap.add_argument('--exposure', type=float, default=None)
args = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])

# view: (floor, cam_u, cam_v, cam_h_m, look_u, look_v, look_h_m, lens_mm, sun(az,el), exposure, shift_y)
VIEWS = {
    'living':      (0, 11.2, 20.8, 1.35, 16.5, 33.0, 1.25, 17, (105, 30), 2.0, 0.04),
    'dining':      (0, 10.6, 25.4, 1.40, 16.5, 12.5, 1.60, 16, (105, 30), 2.0, 0.06),
    'void':        (0, 12.0, 21.3, 1.30, 17.5, 15.5, 5.50, 14, (105, 30), 2.0, 0.0),
    'kitchen':     (0, 15.6, 9.9, 1.45, 15.6, 0.0, 1.35, 15, (250, 35), 2.3, 0.0),
    'understair':  (0, 10.4, 18.6, 1.45, 2.0, 15.2, 1.00, 16, (105, 30), 2.1, -0.02),
    'guest':       (0, 0.9, 1.0, 1.45, 8.4, 8.6, 0.85, 16, (250, 30), 2.2, 0.0),
    'parents':     (1, 10.9, 3.4, 1.45, 4.8, 9.8, 0.85, 16, (250, 30), 2.2, 0.0),
    'gseat':       (0, 10.0, 9.0, 1.40, 4.6, -0.5, 0.80, 16, (250, 30), 2.2, 0.0),
    'pseat':       (1, 11.6, 9.4, 1.40, 5.6, -0.5, 0.80, 16, (250, 30), 2.2, 0.0),
    'handwash':    (0, 16.4, 17.6, 1.60, 17.6, 10.4, 1.05, 18, (105, 30), 2.1, 0.0),
    'stair1':      (1, 13.8, 18.8, 1.50, 5.0, 12.5, 1.30, 15, (105, 30), 2.4, 0.0),
    'stairfoot':   (1, 12.0, 17.5, 1.60, 6.5, 12.0, 0.40, 18, (105, 30), 2.4, 0.0),
    'mstudy':      (1, 10.6, 33.2, 1.45, 18.8, 36.4, 1.10, 16, (105, 30), 2.6, 0.0),
    'bathfx':      (1, 7.2, 29.6, 1.55, 0.3, 29.5, 1.30, 14, (105, 30), -0.9, 0.0),
    'pward':       (1, 17.3, 6.8, 1.45, 14.0, 9.8, 1.10, 13, (250, 30), 2.6, 0.0),
    'master':      (1, 11.3, 38.6, 1.45, 18.0, 26.0, 1.0, 15, (105, 30), 2.75, 0.0),
    'pooja':       (2, 5.1, 27.0, 1.45, 1.6, 32.4, 1.15, 15, (105, 30), 0.1, 0.0),
    'master2':     (1, 11.6, 20.9, 1.45, 14.5, 38.0, 1.1, 16, (105, 30), 2.7, 0.0),
    'bath':        (1, 8.4, 32.0, 1.50, 2.0, 27.0, 1.25, 15, (105, 30), -0.9, 0.0),
    'gbath':       (0, 7.6, 21.3, 1.55, 0.4, 22.3, 1.25, 13, (105, 30), -0.7, 0.0),
    'gvan':        (0, 2.7, 20.25, 1.5, 8.0, 23.6, 1.1, 14, (105, 30), -0.7, 0.0),
    'pbath':       (1, 13.55, 5.35, 1.50, 19.2, 1.2, 1.15, 13, (250, 30), -0.7, 0.0),
    'bath2':       (2, 13.05, 4.75, 1.50, 19.2, 1.0, 1.15, 13, (250, 30), -0.7, 0.0),
    'office':      (2, 10.6, 8.6, 1.45, 0.5, 4.2, 1.0, 15, (250, 30), 1.6, 0.0),
    'terrace':     (2, 12.0, 39.0, 1.60, 17.0, 24.0, 1.2, 16, (105, 30), 0.4, 0.05),
    'pooja_out':   (2, 12.8, 30.2, 1.55, 3.0, 28.6, 1.25, 15, (105, 30), 0.8, 0.0),
    'backyard':    (0, 0.9, -3.4, 1.60, 17.0, -6.0, 1.1, 16, (250, 40), 0.5, 0.05),
}

def setup_world(day=True):
    w = bpy.data.worlds.new('world'); bpy.context.scene.world = w
    nt = w.node_tree; nodes, links = nt.nodes, nt.links
    for n in list(nodes):
        if n.type != 'OUTPUT_WORLD': nodes.remove(n)
    out = [n for n in nodes if n.type == 'OUTPUT_WORLD'][0]
    tc = nodes.new('ShaderNodeTexCoord'); mp = nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(200))
    links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    env_vis = nodes.new('ShaderNodeTexEnvironment'); env_vis.image = bpy.data.images.load(f'{ASSETS}/hdri/residential_garden.hdr')
    env_light = nodes.new('ShaderNodeTexEnvironment')
    env_light.image = bpy.data.images.load(f'{ASSETS}/hdri/' + ('kloofendal_48d_partly_cloudy_puresky.hdr' if day else 'qwantani_dusk_2_puresky.hdr'))
    links.new(mp.outputs['Vector'], env_vis.inputs['Vector']); links.new(mp.outputs['Vector'], env_light.inputs['Vector'])
    bg_vis = nodes.new('ShaderNodeBackground'); bg_vis.inputs['Strength'].default_value = 1.0 if day else 0.15
    bg_l = nodes.new('ShaderNodeBackground'); bg_l.inputs['Strength'].default_value = 1.0 if day else 0.3
    links.new(env_vis.outputs['Color'], bg_vis.inputs['Color']); links.new(env_light.outputs['Color'], bg_l.inputs['Color'])
    lp = nodes.new('ShaderNodeLightPath'); mx = nodes.new('ShaderNodeMixShader')
    links.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac'])
    links.new(bg_l.outputs['Background'], mx.inputs[1]); links.new(bg_vis.outputs['Background'], mx.inputs[2])
    links.new(mx.outputs['Shader'], out.inputs['Surface'])

def setup_sun(az, el, strength=3.5, evening=False):
    if evening: return
    ld = bpy.data.lights.new('sun', 'SUN'); ld.energy = strength; ld.angle = math.radians(1.5); ld.color = (1.0, 0.94, 0.85)
    ob = bpy.data.objects.new('sun', ld); bpy.context.scene.collection.objects.link(ob)
    a, e = math.radians(az), math.radians(el)
    s = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    ob.rotation_euler = (-s).to_track_quat('-Z', 'Y').to_euler()

def setup_camera(view):
    fl, cu, cv, ch, lu, lv, lh, lens, sun, expo, shift = VIEWS[view]
    z0 = FLOOR_Z[fl]
    cam = bpy.data.cameras.new('cam'); cam.lens = lens; cam.sensor_width = 36; cam.shift_y = shift
    cam.clip_start = 0.05
    ob = bpy.data.objects.new('cam', cam); bpy.context.scene.collection.objects.link(ob)
    p = W(MU(cu), cv, z0 + ch); t = W(MU(lu), lv, z0 + lh)
    d = t - p
    ob.location = p
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = ob
    return sun, expo

def main():
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = args.samples
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 5; sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 8; sc.cycles.transparent_max_bounces = 8
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.cycles.sample_clamp_indirect = 8.0
    sc.render.threads_mode = 'AUTO'
    w, h = map(int, args.res.split('x'))
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    house.build(day=not args.evening, evening=args.evening)
    use_gpu(sc)
    setup_world(day=not args.evening)
    sun, expo = setup_camera(args.view)
    setup_sun(*sun, evening=args.evening)
    sc.view_settings.exposure = args.exposure if args.exposure is not None else (expo + (0.8 if args.evening else 0))
    os.makedirs(args.out, exist_ok=True)
    tag = args.view + ('_eve' if args.evening else '')
    sc.render.filepath = f'{args.out}/{tag}.png'
    if args.save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=f'{args.out}/house.blend')
    print('BUILD', round(time.time() - t0, 1), 's', flush=True)
    bpy.ops.render.render(write_still=True)
    print('DONE', tag, round(time.time() - t0, 1), 's', flush=True)

main()
