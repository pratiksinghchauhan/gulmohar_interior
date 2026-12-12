"""Shared helpers: units, primitives, materials, placement.
Plan coords (feet): u = from SOUTH interior wall face toward NORTH, v = from REAR (west) interior wall toward FRONT (east).
Blender world: X = east (v), Y = north (u), Z = up (metres)."""
import bpy, bmesh, math, os, random
FINAL = os.environ.get('GVAR') == 'f'        # final (combined) version: budget base + chosen full-spec items
BUDGET = os.environ.get('GBUDGET') == '1' or FINAL   # 15-20 lakh version
SUF = '_f' if FINAL else ('_b' if BUDGET else '')
# full-spec items kept in the final version (see costs_final.py)
FULLK = {'ceil', 'mould', 'sconce', 'chand', 'wseat', 'geyser', 'pooja', 'granite', 'doorframe'} if FINAL else set()
def FULL(k):
    return (not BUDGET) or (k in FULLK)
from mathutils import Vector, Matrix, Euler

FT = 0.3048
IN = FT / 12
ASSETS = '/tmp/claude-0/s/502535891025/scratchpad/assets'
FLOOR_Z = {0: 0.0, 1: 3.048, 2: 6.096}
CEIL = 2.85          # clear height (approx 9'4")

U_MAX = 19.55
def MU(u):
    """Model is authored in the old (mirrored) frame; the real house is its N-S mirror."""
    return U_MAX - u

def mirror_ns():
    """Mirror every top-level object north<->south about the plot centre line (u = 9.775 ft)."""
    import bpy
    from mathutils import Matrix
    M = Matrix.Translation((0, U_MAX * FT, 0)) @ Matrix.Scale(-1, 4, (0, 1, 0))
    bpy.context.view_layer.update()   # make every matrix_world current before mirroring
    for ob in list(bpy.context.scene.objects):   # scene only: model-library sources must stay put
        if ob.parent is None and ob.type not in ('CAMERA',) and not (ob.type == 'LIGHT' and ob.data.type == 'SUN'):
            ob.matrix_world = M @ ob.matrix_world

def use_gpu(sc):
    """GPU=1 in the environment: render on the CUDA/OptiX GPU (Colab T4); otherwise CPU."""
    if os.environ.get('GPU') != '1':
        sc.cycles.device = 'CPU'; return False
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = kind; prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == kind]
            if devs:
                for d in prefs.devices: d.use = (d.type == kind)
                sc.cycles.device = 'GPU'
                print('GPU', kind, [d.name for d in devs], flush=True)
                return True
        except Exception as e:
            print('gpu fail', kind, e, flush=True)
    sc.cycles.device = 'CPU'; return False

def W(u, v, z=0.0):
    return Vector((v * FT, u * FT, z))

_coll_stack = []
def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c

CUR = {'coll': None}
def set_coll(name):
    CUR['coll'] = coll(name)

def link(ob):
    (CUR['coll'] or bpy.context.scene.collection).objects.link(ob)
    return ob

# ---------------------------------------------------------------- materials
_mats = {}
def _img(path, non_color=False):
    img = bpy.data.images.load(path, check_existing=True)
    if non_color:
        img.colorspace_settings.name = 'Non-Color'
    return img

def _tex_dir(name):
    return f'{ASSETS}/tex/{name}'

def mat(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, tex=None, scale=1.0, tint=None,
        desat=False, nor=1.0, emit=None, emit_strength=0.0, transmission=0.0, ior=1.45,
        coat=0.0, sheen=0.0, alpha=1.0, box=True, rough_mul=None, bump_noise=0.0, spec=0.5, diff=True):
    """Generic PBR material. tex = polyhaven texture folder name (uses diff/rough/nor)."""
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Specular IOR Level'].default_value = spec
    if transmission:
        bsdf.inputs['Transmission Weight'].default_value = transmission
        bsdf.inputs['IOR'].default_value = ior
    if coat:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.08
    if sheen:
        bsdf.inputs['Sheen Weight'].default_value = sheen
        bsdf.inputs['Sheen Roughness'].default_value = 0.4
    if emit is not None:
        bsdf.inputs['Emission Color'].default_value = (*emit, 1)
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    if alpha < 1:
        bsdf.inputs['Alpha'].default_value = alpha
    if tex:
        d = _tex_dir(tex)
        tc = nodes.new('ShaderNodeTexCoord')
        mp = nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1 / scale, 1 / scale, 1 / scale)
        links.new(tc.outputs['Object'], mp.inputs['Vector'])
        def imgnode(fn, nc):
            n = nodes.new('ShaderNodeTexImage')
            n.image = _img(f'{d}/{fn}', nc)
            if box:
                n.projection = 'BOX'; n.projection_blend = 0.2
            links.new(mp.outputs['Vector'], n.inputs['Vector'])
            return n
        if diff and os.path.exists(f'{d}/diff.jpg'):
            dn = imgnode('diff.jpg', False)
            col_out = dn.outputs['Color']
            if desat or tint:
                hs = nodes.new('ShaderNodeHueSaturation')
                hs.inputs['Saturation'].default_value = 0.0 if desat else 1.0
                links.new(col_out, hs.inputs['Color'])
                col_out = hs.outputs['Color']
            if tint:
                mix = nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
                mix.inputs['Factor'].default_value = 1.0
                links.new(col_out, mix.inputs[6])
                mix.inputs[7].default_value = (*tint, 1)
                col_out = mix.outputs[2]
            links.new(col_out, bsdf.inputs['Base Color'])
        if os.path.exists(f'{d}/rough.jpg') and rough_mul is not None:
            rn = imgnode('rough.jpg', True)
            mth = nodes.new('ShaderNodeMath'); mth.operation = 'MULTIPLY'; mth.inputs[1].default_value = rough_mul
            links.new(rn.outputs['Color'], mth.inputs[0]); links.new(mth.outputs[0], bsdf.inputs['Roughness'])
        if os.path.exists(f'{d}/nor.jpg') and nor > 0:
            nn = imgnode('nor.jpg', True)
            nm = nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = nor
            links.new(nn.outputs['Color'], nm.inputs['Color'])
            links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    elif bump_noise:
        tc = nodes.new('ShaderNodeTexCoord')
        nz = nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; nz.inputs['Detail'].default_value = 8
        links.new(tc.outputs['Object'], nz.inputs['Vector'])
        bp = nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump_noise; bp.inputs['Distance'].default_value = 0.002
        links.new(nz.outputs['Fac'], bp.inputs['Height']); links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    _mats[name] = m
    return m

def glass_mat(name='glass', color=(1, 1, 1), rough=0.0, frosted=False):
    """Architectural glass: refracts for camera, transparent to shadow rays (cleaner interiors)."""
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name)
    nt = m.node_tree; nodes, links = nt.nodes, nt.links
    out = nodes['Material Output']; bsdf = nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Transmission Weight'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.25 if frosted else rough
    bsdf.inputs['IOR'].default_value = 1.45
    if frosted:
        tc = nodes.new('ShaderNodeTexCoord'); wv = nodes.new('ShaderNodeTexWave')
        wv.inputs['Scale'].default_value = 1.0; wv.bands_direction = 'X'
        mp = nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (40, 40, 40)
        links.new(tc.outputs['Object'], mp.inputs['Vector']); links.new(mp.outputs['Vector'], wv.inputs['Vector'])
        bp = nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8
        links.new(wv.outputs['Fac'], bp.inputs['Height']); links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    lp = nodes.new('ShaderNodeLightPath')
    tr = nodes.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.92, 0.95, 0.93, 1)
    mx = nodes.new('ShaderNodeMixShader')
    links.new(lp.outputs['Is Shadow Ray'], mx.inputs['Fac'])
    links.new(bsdf.outputs['BSDF'], mx.inputs[1]); links.new(tr.outputs['BSDF'], mx.inputs[2])
    links.new(mx.outputs['Shader'], out.inputs['Surface'])
    _mats[name] = m
    return m

def emit_mat(name, color=(1, 0.85, 0.65), strength=10.0):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name)
    nt = m.node_tree; nodes, links = nt.nodes, nt.links
    for n in list(nodes):
        if n.type != 'OUTPUT_MATERIAL': nodes.remove(n)
    em = nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*color, 1); em.inputs['Strength'].default_value = strength
    links.new(em.outputs[0], nodes['Material Output'].inputs['Surface'])
    _mats[name] = m
    return m

def marble_floor_mat(name='floor_marble', tile=(2.0, 4.0), base=(0.93, 0.90, 0.85), vein=(0.62, 0.58, 0.53),
                     grout=(0.80, 0.77, 0.72), gloss=0.18, joint_mm=2.0, rot90=False, axes='XY', vein_w=0.10, wave_scale=0.55, distortion=9.0,
                     base2=None, vein2=None, diag=False):
    """Large-format marble-look porcelain: per-tile random vein offset, fine grout joints.
    tile = (along v/X, along u/Y) in feet."""
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name)
    nt = m.node_tree; nodes, links = nt.nodes, nt.links
    bsdf = nodes['Principled BSDF']
    tc = nodes.new('ShaderNodeTexCoord')
    sep = nodes.new('ShaderNodeSeparateXYZ'); links.new(tc.outputs['Object'], sep.inputs[0])
    tx, ty = tile[0] * FT, tile[1] * FT
    def math(op, a, b=None):
        n = nodes.new('ShaderNodeMath'); n.operation = op
        for i, val in enumerate([a, b]):
            if val is None: continue
            if isinstance(val, (int, float)): n.inputs[i].default_value = val
            else: links.new(val, n.inputs[i])
        return n.outputs[0]
    A0, A1 = sep.outputs[axes[0]], sep.outputs[axes[1]]
    if diag:   # tiles laid at 45 degrees
        r2 = 0.70710678
        A0, A1 = math('MULTIPLY', math('ADD', A0, A1), r2), math('MULTIPLY', math('SUBTRACT', A0, A1), r2)
    ix = math('FLOOR', math('DIVIDE', A0, tx))
    iy = math('FLOOR', math('DIVIDE', A1, ty))
    fx = math('SUBTRACT', math('DIVIDE', A0, tx), ix)   # 0..1 within tile
    fy = math('SUBTRACT', math('DIVIDE', A1, ty), iy)
    comb = nodes.new('ShaderNodeCombineXYZ'); links.new(ix, comb.inputs[0]); links.new(iy, comb.inputs[1])
    wn = nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; links.new(comb.outputs[0], wn.inputs['Vector'])
    # random offset for vein pattern per tile
    vsc = nodes.new('ShaderNodeVectorMath'); vsc.operation = 'SCALE'; vsc.inputs['Scale'].default_value = 7.0
    links.new(wn.outputs['Color'], vsc.inputs[0])
    vadd = nodes.new('ShaderNodeVectorMath'); vadd.operation = 'ADD'
    links.new(tc.outputs['Object'], vadd.inputs[0]); links.new(vsc.outputs[0], vadd.inputs[1])
    # veins: distorted wave
    wave = nodes.new('ShaderNodeTexWave'); wave.wave_type = 'BANDS'; wave.bands_direction = 'DIAGONAL'
    wave.inputs['Scale'].default_value = wave_scale; wave.inputs['Distortion'].default_value = distortion
    wave.inputs['Detail'].default_value = 6.0; wave.inputs['Detail Scale'].default_value = 1.4; wave.inputs['Detail Roughness'].default_value = 0.62
    links.new(vadd.outputs[0], wave.inputs['Vector'])
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*vein, 1)
    ramp.color_ramp.elements[1].position = vein_w; ramp.color_ramp.elements[1].color = (*base, 1)
    links.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    col_out = ramp.outputs['Color']
    if base2 is not None:   # chequerboard of two marbles
        ramp2 = nodes.new('ShaderNodeValToRGB')
        ramp2.color_ramp.elements[0].position = 0.0; ramp2.color_ramp.elements[0].color = (*(vein2 or base2), 1)
        ramp2.color_ramp.elements[1].position = vein_w; ramp2.color_ramp.elements[1].color = (*base2, 1)
        links.new(wave.outputs['Fac'], ramp2.inputs['Fac'])
        par = math('FLOORED_MODULO', math('ADD', ix, iy), 2.0)
        chk = nodes.new('ShaderNodeMix'); chk.data_type = 'RGBA'
        links.new(par, chk.inputs['Factor']); links.new(ramp.outputs['Color'], chk.inputs[6]); links.new(ramp2.outputs['Color'], chk.inputs[7])
        col_out = chk.outputs[2]
    # cloudy secondary variation
    nz = nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 4
    links.new(vadd.outputs[0], nz.inputs['Vector'])
    cl = nodes.new('ShaderNodeMix'); cl.data_type = 'RGBA'; cl.blend_type = 'MULTIPLY'
    fac = math('MULTIPLY', nz.outputs['Fac'], 0.10)
    links.new(fac, cl.inputs['Factor']); links.new(col_out, cl.inputs[6]); cl.inputs[7].default_value = (0.86, 0.82, 0.76, 1)
    # grout mask
    jx = joint_mm / 1000 / tx; jy = joint_mm / 1000 / ty
    gx = math('LESS_THAN', fx, jx); gy = math('LESS_THAN', fy, jy)
    g = math('MAXIMUM', gx, gy)
    mix = nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    links.new(g, mix.inputs['Factor']); links.new(cl.outputs[2], mix.inputs[6]); mix.inputs[7].default_value = (*grout, 1)
    links.new(mix.outputs[2], bsdf.inputs['Base Color'])
    rgh = math('ADD', math('MULTIPLY', g, 0.6), gloss)
    links.new(rgh, bsdf.inputs['Roughness'])
    bp = nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.0015
    links.new(math('SUBTRACT', 1.0, g), bp.inputs['Height']); links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    _mats[name] = m
    return m

def tiled_tex_mat(name, tex, tile=(2.0, 2.0), tex_scale=0.6, tint=None, grout=(0.75, 0.72, 0.68), joint_mm=2.5, rough=0.5, desat=False, axes='XY', nor=0.6):
    """Image-textured tiles (stone/wood-look) with per-tile random offset & joints. axes: which object axes form the tile plane."""
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name)
    nt = m.node_tree; nodes, links = nt.nodes, nt.links
    bsdf = nodes['Principled BSDF']
    tc = nodes.new('ShaderNodeTexCoord')
    sep = nodes.new('ShaderNodeSeparateXYZ'); links.new(tc.outputs['Object'], sep.inputs[0])
    a, b = axes[0], axes[1]
    tx, ty = tile[0] * FT, tile[1] * FT
    def math(op, x, y=None):
        n = nodes.new('ShaderNodeMath'); n.operation = op
        for i, val in enumerate([x, y]):
            if val is None: continue
            if isinstance(val, (int, float)): n.inputs[i].default_value = val
            else: links.new(val, n.inputs[i])
        return n.outputs[0]
    ia = math('FLOOR', math('DIVIDE', sep.outputs[a], tx)); ib = math('FLOOR', math('DIVIDE', sep.outputs[b], ty))
    fa = math('SUBTRACT', math('DIVIDE', sep.outputs[a], tx), ia); fb = math('SUBTRACT', math('DIVIDE', sep.outputs[b], ty), ib)
    comb = nodes.new('ShaderNodeCombineXYZ'); links.new(ia, comb.inputs[0]); links.new(ib, comb.inputs[1])
    wn = nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; links.new(comb.outputs[0], wn.inputs['Vector'])
    uvc = nodes.new('ShaderNodeCombineXYZ')
    links.new(math('ADD', math('DIVIDE', sep.outputs[a], tex_scale), math('MULTIPLY', wn.outputs['Value'], 13.7)), uvc.inputs[0])
    links.new(math('ADD', math('DIVIDE', sep.outputs[b], tex_scale), math('MULTIPLY', wn.outputs['Value'], 7.3)), uvc.inputs[1])
    d = _tex_dir(tex)
    im = nodes.new('ShaderNodeTexImage'); im.image = _img(f'{d}/diff.jpg'); links.new(uvc.outputs[0], im.inputs['Vector'])
    col = im.outputs['Color']
    if desat or tint:
        hs = nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.0 if desat else 1.0
        links.new(col, hs.inputs['Color']); col = hs.outputs['Color']
    if tint:
        mx = nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        links.new(col, mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); col = mx.outputs[2]
    ja = joint_mm / 1000 / tx; jb = joint_mm / 1000 / ty
    g = math('MAXIMUM', math('LESS_THAN', fa, ja), math('LESS_THAN', fb, jb))
    mix = nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    links.new(g, mix.inputs['Factor']); links.new(col, mix.inputs[6]); mix.inputs[7].default_value = (*grout, 1)
    links.new(mix.outputs[2], bsdf.inputs['Base Color'])
    links.new(math('ADD', math('MULTIPLY', g, 0.4), rough), bsdf.inputs['Roughness'])
    if os.path.exists(f'{d}/nor.jpg') and nor:
        nn = nodes.new('ShaderNodeTexImage'); nn.image = _img(f'{d}/nor.jpg', True); links.new(uvc.outputs[0], nn.inputs['Vector'])
        nm = nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = nor
        links.new(nn.outputs['Color'], nm.inputs['Color'])
        bp = nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4; bp.inputs['Distance'].default_value = 0.002
        links.new(math('SUBTRACT', 1.0, g), bp.inputs['Height']); links.new(nm.outputs['Normal'], bp.inputs['Normal'])
        links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    _mats[name] = m
    return m

# ---------------------------------------------------------------- geometry
def _finish(ob, m, bevel, seg, smooth=False, sub=0):
    if m is not None:
        ob.data.materials.append(m)
    if bevel:
        bv = ob.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = seg; bv.limit_method = 'ANGLE'
        bv.harden_normals = False
    if sub:
        sd = ob.modifiers.new('sd', 'SUBSURF'); sd.levels = sub; sd.render_levels = sub
    if smooth or bevel:
        for p in ob.data.polygons: p.use_smooth = True if (smooth or seg > 1) else False
    return ob

def cube_mesh(name, sx, sy, sz):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bm.to_mesh(me); bm.free()
    return me

_BXN = 0

def bx(name, x0, x1, y0, y1, z0, z1, m=None, bevel=0.0, seg=1, parent=None, sub=0):
    """Box in metres (local or world coords)."""
    global _BXN
    _BXN += 1
    e = 0.0003 + 0.0012 * ((_BXN * 0.6180339887) % 1.0)   # per-box 0.3-1.5 mm growth: no coplanar faces between boxes
    sx, sy, sz = abs(x1 - x0) + e, abs(y1 - y0) + e, abs(z1 - z0) + e
    me = cube_mesh(name, max(sx, 1e-4), max(sy, 1e-4), max(sz, 1e-4))
    ob = bpy.data.objects.new(name, me)
    ob.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    link(ob)
    if parent: ob.parent = parent
    return _finish(ob, m, bevel, seg, sub=sub)

def box_uv(name, u0, u1, v0, v1, z0, z1, m=None, bevel=0.0, seg=1):
    """Box from plan coords (feet) and z in metres (world)."""
    return bx(name, v0 * FT, v1 * FT, u0 * FT, u1 * FT, z0, z1, m, bevel, seg)

def cyl(name, r, h, loc=(0, 0, 0), m=None, verts=32, parent=None, r2=None, bevel=0.0, seg=1, rot=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.location = loc
    if rot: ob.rotation_euler = rot
    link(ob)
    if parent: ob.parent = parent
    _finish(ob, m, bevel, seg)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def sphere(name, r, loc, m=None, parent=None, seg=24, scale=(1, 1, 1)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.location = loc; ob.scale = scale; link(ob)
    if parent: ob.parent = parent
    if m: ob.data.materials.append(m)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def empty(name, loc=(0, 0, 0), rot_z=0.0):
    e = bpy.data.objects.new(name, None); e.location = loc; e.rotation_euler = (0, 0, rot_z); link(e)
    e.empty_display_size = 0.2
    return e

FACING = {'-v': -90.0, '+v': 90.0, '-u': 0.0, '+u': 180.0}
def group(name, u, v, z, facing='-u'):
    """Parent empty at plan point (feet), local -Y = front facing direction."""
    return empty(name, W(u, v, z), math.radians(FACING[facing]))

def light_area(name, loc, size=(1, 1), energy=100, color=(1, 1, 1), rot=(0, 0, 0), portal=False, shape='RECTANGLE', spread=None):
    ld = bpy.data.lights.new(name, 'AREA'); ld.shape = shape; ld.size = size[0]; ld.size_y = size[1]
    ld.energy = energy; ld.color = color
    if spread: ld.spread = spread
    if portal: ld.cycles.is_portal = True
    ob = bpy.data.objects.new(name, ld); ob.location = loc; ob.rotation_euler = rot; link(ob)
    return ob

def light_point(name, loc, energy=50, color=(1, 0.8, 0.6), radius=0.05):
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = energy; ld.color = color; ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld); ob.location = loc; link(ob); return ob

def light_spot(name, loc, energy=200, color=(1, 0.82, 0.62), angle=60, blend=0.6, radius=0.03, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(name, 'SPOT'); ld.energy = energy; ld.color = color; ld.spot_size = math.radians(angle)
    ld.spot_blend = blend; ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld); ob.location = loc; ob.rotation_euler = rot; link(ob); return ob

# ---------------------------------------------------------------- imported models
_model_cache = {}
def import_model(aid, loc=(0, 0, 0), rot_z=0.0, scale=1.0, parent=None, target_h=None, target_w=None):
    """Import a Poly Haven glTF model (cached: later copies are linked duplicates)."""
    if aid not in _model_cache:
        path = f'{ASSETS}/models/{aid}/{aid}.gltf'
        if not os.path.exists(path):
            print('MISSING MODEL', aid)
            return empty(f'{aid}_missing', loc, rot_z)
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        new = [o for o in bpy.data.objects if o not in before]
        # move to hidden library collection
        for o in new:
            for c in list(o.users_collection): c.objects.unlink(o)
        roots = [o for o in new if o.parent is None]
        # compute bbox
        mins = Vector((1e9, 1e9, 1e9)); maxs = Vector((-1e9, -1e9, -1e9))
        for o in new:
            if o.type == 'MESH':
                for c in o.bound_box:
                    p = o.matrix_world @ Vector(c)
                    mins = Vector(map(min, mins, p)); maxs = Vector(map(max, maxs, p))
        _model_cache[aid] = (new, roots, mins, maxs)
    new, roots, mins, maxs = _model_cache[aid]
    size = maxs - mins
    s = scale
    if target_h: s = target_h / size.z
    if target_w: s = target_w / max(size.x, size.y)
    holder = empty(f'{aid}_inst', loc, rot_z)
    if parent: holder.parent = parent
    holder.scale = (s, s, s)
    # instance via collection instance for memory efficiency
    cname = f'_m_{aid}'
    c = bpy.data.collections.get(cname)
    if not c:
        c = bpy.data.collections.new(cname)
        for o in new: c.objects.link(o)
        c.instance_offset = Vector(((mins.x + maxs.x) / 2, (mins.y + maxs.y) / 2, mins.z))
    holder.instance_type = 'COLLECTION'; holder.instance_collection = c
    return holder

def model_size(aid):
    if aid not in _model_cache:
        import_model(aid)  # creates one instance; caller should avoid
    _, _, mins, maxs = _model_cache[aid]
    return maxs - mins

def glazed_tile_mat(name, color, tile=(0.25, 1.0), jitter=0.12, rough=0.15, grout=(0.86, 0.84, 0.80), joint_mm=2.0,
                    axes='XZ', brick=False, flute=0, wavy=0.0, hue_jit=0.0):
    """Procedural glazed ceramic tile (subway / kit-kat / zellige-look).
    tile = (along first axis, along second axis) in feet. jitter = per-tile brightness spread (zellige ~0.2),
    brick = half-tile offset on alternate rows, flute = number of vertical ribs per tile (fluted tile, 0 = flat),
    wavy = glaze undulation (handmade look)."""
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name)
    nt = m.node_tree; nodes, links = nt.nodes, nt.links
    bsdf = nodes['Principled BSDF']
    tc = nodes.new('ShaderNodeTexCoord')
    sep = nodes.new('ShaderNodeSeparateXYZ'); links.new(tc.outputs['Object'], sep.inputs[0])
    a, b = axes[0], axes[1]
    tx, ty = tile[0] * FT, tile[1] * FT
    def M_(op, x, y=None):
        n = nodes.new('ShaderNodeMath'); n.operation = op
        for i, val in enumerate([x, y]):
            if val is None: continue
            if isinstance(val, (int, float)): n.inputs[i].default_value = val
            else: links.new(val, n.inputs[i])
        return n.outputs[0]
    yb = M_('DIVIDE', sep.outputs[b], ty); ib = M_('FLOOR', yb)
    xa = M_('DIVIDE', sep.outputs[a], tx)
    if brick:
        xa = M_('ADD', xa, M_('MULTIPLY', M_('MODULO', ib, 2.0), 0.5))
    ia = M_('FLOOR', xa)
    fa = M_('SUBTRACT', xa, ia); fb = M_('SUBTRACT', yb, ib)
    comb = nodes.new('ShaderNodeCombineXYZ'); links.new(ia, comb.inputs[0]); links.new(ib, comb.inputs[1])
    wn = nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; links.new(comb.outputs[0], wn.inputs['Vector'])
    # per-tile colour: base * (1 - jitter/2 + jitter*rand)
    fac = M_('ADD', 1.0 - jitter / 2, M_('MULTIPLY', wn.outputs['Value'], jitter))
    rgb = nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (*color, 1)
    mul = nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
    links.new(rgb.outputs[0], mul.inputs[6])
    cfac = nodes.new('ShaderNodeCombineXYZ')
    for i in range(3): links.new(fac, cfac.inputs[i])
    links.new(cfac.outputs[0], mul.inputs[7])
    col = mul.outputs[2]
    if hue_jit:
        hs = nodes.new('ShaderNodeHueSaturation'); links.new(col, hs.inputs['Color'])
        links.new(M_('ADD', 0.5 - hue_jit / 2, M_('MULTIPLY', wn.outputs['Color'], hue_jit)), hs.inputs['Hue']); col = hs.outputs['Color']
    # glaze cloudiness inside each tile
    nz = nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9.0; nz.inputs['Detail'].default_value = 3
    links.new(tc.outputs['Object'], nz.inputs['Vector'])
    cl = nodes.new('ShaderNodeMix'); cl.data_type = 'RGBA'; cl.blend_type = 'MULTIPLY'
    links.new(M_('MULTIPLY', nz.outputs['Fac'], 0.10 + wavy), cl.inputs['Factor']); links.new(col, cl.inputs[6]); cl.inputs[7].default_value = (0.82, 0.80, 0.78, 1)
    col = cl.outputs[2]
    ja = joint_mm / 1000 / tx; jb = joint_mm / 1000 / ty
    g = M_('MAXIMUM', M_('LESS_THAN', fa, ja), M_('LESS_THAN', fb, jb))
    mix = nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    links.new(g, mix.inputs['Factor']); links.new(col, mix.inputs[6]); mix.inputs[7].default_value = (*grout, 1)
    links.new(mix.outputs[2], bsdf.inputs['Base Color'])
    links.new(M_('ADD', M_('MULTIPLY', g, 0.6), rough), bsdf.inputs['Roughness'])
    # relief: grout recess, optional flutes, optional handmade waviness
    h = M_('SUBTRACT', 1.0, g)
    if flute:
        rib = M_('ABSOLUTE', M_('SINE', M_('MULTIPLY', fa, 3.14159 * flute)))
        h = M_('MULTIPLY', h, M_('ADD', 0.35, M_('MULTIPLY', rib, 0.65)))
    if wavy:
        wz = nodes.new('ShaderNodeTexNoise'); wz.inputs['Scale'].default_value = 14.0
        links.new(tc.outputs['Object'], wz.inputs['Vector'])
        h = M_('ADD', h, M_('MULTIPLY', wz.outputs['Fac'], wavy))
    bp = nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6 if flute else 0.35
    bp.inputs['Distance'].default_value = 0.004 if flute else 0.0015
    links.new(h, bp.inputs['Height']); links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    _mats[name] = m
    return m

# ---------------------------------------------------------------- round 9: patterned floor tiles
class _NB:
    """Tiny node-math helper for procedural tile materials."""
    def __init__(self, m):
        self.nt = m.node_tree; self.n = self.nt.nodes; self.l = self.nt.links
    def op(self, op, x, y=None):
        n = self.n.new('ShaderNodeMath'); n.operation = op
        for i, val in enumerate([x, y]):
            if val is None: continue
            if isinstance(val, (int, float)): n.inputs[i].default_value = val
            else: self.l.new(val, n.inputs[i])
        return n.outputs[0]
    def rgb(self, c):
        n = self.n.new('ShaderNodeRGB'); n.outputs[0].default_value = (*c, 1); return n.outputs[0]
    def mix(self, fac, a, b):
        n = self.n.new('ShaderNodeMix'); n.data_type = 'RGBA'
        if isinstance(fac, (int, float)): n.inputs['Factor'].default_value = fac
        else: self.l.new(fac, n.inputs['Factor'])
        for idx, c in ((6, a), (7, b)):
            if isinstance(c, tuple): n.inputs[idx].default_value = (*c, 1)
            else: self.l.new(c, n.inputs[idx])
        return n.outputs[2]
    def noise_id(self, x, y):
        comb = self.n.new('ShaderNodeCombineXYZ'); self.l.new(x, comb.inputs[0]); self.l.new(y, comb.inputs[1])
        wn = self.n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; self.l.new(comb.outputs[0], wn.inputs['Vector'])
        return wn.outputs['Value']

def _tile_finish(nb, bsdf, col, grout_mask, grout, rough, jitter_id, jitter, bump=0.3):
    fac = nb.op('ADD', 1.0 - jitter / 2, nb.op('MULTIPLY', jitter_id, jitter))
    cf = nb.n.new('ShaderNodeCombineXYZ')
    for i in range(3): nb.l.new(fac, cf.inputs[i])
    mul = nb.n.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
    nb.l.new(col, mul.inputs[6]); nb.l.new(cf.outputs[0], mul.inputs[7])
    c = nb.mix(grout_mask, mul.outputs[2], grout)
    nb.l.new(c, bsdf.inputs['Base Color'])
    nb.l.new(nb.op('ADD', nb.op('MULTIPLY', grout_mask, 0.4), rough), bsdf.inputs['Roughness'])
    bp = nb.n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.0015
    nb.l.new(nb.op('SUBTRACT', 1.0, grout_mask), bp.inputs['Height']); nb.l.new(bp.outputs['Normal'], bsdf.inputs['Normal'])

def hex_tile_mat(name, color, r_ft=0.36, grout=(0.80, 0.78, 0.74), joint_mm=3.0, jitter=0.10, rough=0.75, axes='XY',
                 color2=None, mix2=0.0):
    """Procedural hexagon floor tile (pointy-top). r_ft = corner radius in feet (0.36 ft ~ 8" across flats ~ 200 mm hex).
    color2/mix2: a share of tiles in a second colour (mixed hex)."""
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); nb = _NB(m); bsdf = nb.n['Principled BSDF']
    tc = nb.n.new('ShaderNodeTexCoord'); sep = nb.n.new('ShaderNodeSeparateXYZ'); nb.l.new(tc.outputs['Object'], sep.inputs[0])
    x, y = sep.outputs[axes[0]], sep.outputs[axes[1]]
    R = r_ft * FT; a = R * 0.8660254; w = 2 * a; h = 3 * R
    def local(xx, yy):
        dx = nb.op('SUBTRACT', xx, nb.op('MULTIPLY', nb.op('ROUND', nb.op('DIVIDE', xx, w)), w))
        dy = nb.op('SUBTRACT', yy, nb.op('MULTIPLY', nb.op('ROUND', nb.op('DIVIDE', yy, h)), h))
        return dx, dy
    dxa, dya = local(x, y)
    xb = nb.op('SUBTRACT', x, a); yb = nb.op('SUBTRACT', y, 1.5 * R)
    dxb, dyb = local(xb, yb)
    da = nb.op('ADD', nb.op('MULTIPLY', dxa, dxa), nb.op('MULTIPLY', dya, dya))
    db = nb.op('ADD', nb.op('MULTIPLY', dxb, dxb), nb.op('MULTIPLY', dyb, dyb))
    sel = nb.op('LESS_THAN', da, db)
    dx = nb.op('ADD', dxb, nb.op('MULTIPLY', sel, nb.op('SUBTRACT', dxa, dxb)))
    dy = nb.op('ADD', dyb, nb.op('MULTIPLY', sel, nb.op('SUBTRACT', dya, dyb)))
    cx = nb.op('SUBTRACT', x, dx); cy = nb.op('SUBTRACT', y, dy)
    ax_ = nb.op('ABSOLUTE', dx); ay_ = nb.op('ABSOLUTE', dy)
    hd = nb.op('MAXIMUM', ax_, nb.op('ADD', nb.op('MULTIPLY', ax_, 0.5), nb.op('MULTIPLY', ay_, 0.8660254)))
    g = nb.op('GREATER_THAN', hd, a - joint_mm / 2000.0)
    rid = nb.noise_id(nb.op('MULTIPLY', cx, 7.13), nb.op('MULTIPLY', cy, 5.71))
    col = nb.rgb(color)
    if color2:
        rid2 = nb.noise_id(nb.op('MULTIPLY', cx, 3.31), nb.op('MULTIPLY', cy, 9.17))
        col = nb.mix(nb.op('LESS_THAN', rid2, mix2), col, nb.rgb(color2))
    _tile_finish(nb, bsdf, col, g, grout, rough, rid, jitter)
    _mats[name] = m
    return m

def encaustic_tile_mat(name, bg, fg, size_ft=0.66, grout=(0.82, 0.80, 0.76), joint_mm=2.0, rough=0.6, axes='XY', jitter=0.05, accent=None):
    """Procedural cement-look patterned tile (200x200 'encaustic'): ring, centre diamond, quarter circles in the corners
    and spokes, so four tiles make a larger rosette. accent = optional third colour for the centre diamond."""
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); nb = _NB(m); bsdf = nb.n['Principled BSDF']
    tc = nb.n.new('ShaderNodeTexCoord'); sep = nb.n.new('ShaderNodeSeparateXYZ'); nb.l.new(tc.outputs['Object'], sep.inputs[0])
    s = size_ft * FT
    xa = nb.op('DIVIDE', sep.outputs[axes[0]], s); yb = nb.op('DIVIDE', sep.outputs[axes[1]], s)
    ia = nb.op('FLOOR', xa); ib = nb.op('FLOOR', yb)
    fx = nb.op('SUBTRACT', nb.op('SUBTRACT', xa, ia), 0.5); fy = nb.op('SUBTRACT', nb.op('SUBTRACT', yb, ib), 0.5)
    ax_ = nb.op('ABSOLUTE', fx); ay_ = nb.op('ABSOLUTE', fy)
    r = nb.op('SQRT', nb.op('ADD', nb.op('MULTIPLY', fx, fx), nb.op('MULTIPLY', fy, fy)))
    ring = nb.op('LESS_THAN', nb.op('ABSOLUTE', nb.op('SUBTRACT', r, 0.30)), 0.035)
    dia = nb.op('LESS_THAN', nb.op('ADD', ax_, ay_), 0.16)
    cx_ = nb.op('SUBTRACT', 0.5, ax_); cy_ = nb.op('SUBTRACT', 0.5, ay_)
    corner = nb.op('LESS_THAN', nb.op('SQRT', nb.op('ADD', nb.op('MULTIPLY', cx_, cx_), nb.op('MULTIPLY', cy_, cy_))), 0.17)
    out = nb.op('GREATER_THAN', r, 0.335)
    spoke = nb.op('MULTIPLY', out, nb.op('MAXIMUM', nb.op('LESS_THAN', ax_, 0.022), nb.op('LESS_THAN', ay_, 0.022)))
    mask = nb.op('MINIMUM', 1.0, nb.op('ADD', nb.op('ADD', ring, corner), spoke))
    col = nb.mix(mask, nb.rgb(bg), nb.rgb(fg))
    col = nb.mix(dia, col, nb.rgb(accent or fg))
    ja = joint_mm / 1000 / s
    g = nb.op('MAXIMUM', nb.op('GREATER_THAN', ax_, 0.5 - ja), nb.op('GREATER_THAN', ay_, 0.5 - ja))
    rid = nb.noise_id(ia, ib)
    _tile_finish(nb, bsdf, col, g, grout, rough, rid, jitter)
    _mats[name] = m
    return m

def hx(h):
    """sRGB hex string -> linear RGB tuple (so a material's base colour IS the hex in the colour schedule)."""
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)

def terrazzo_mat(name, base, chips, tile_ft=1.97, grout=(0.80, 0.78, 0.74), rough=0.8, axes='XY', scale=55.0, cover=0.24):
    """Procedural terrazzo-look tile: light base with small chips in a few colours (chips = list of linear RGB)."""
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); nb = _NB(m); bsdf = nb.n['Principled BSDF']
    tc = nb.n.new('ShaderNodeTexCoord'); sep = nb.n.new('ShaderNodeSeparateXYZ'); nb.l.new(tc.outputs['Object'], sep.inputs[0])
    col = nb.rgb(base)
    for k, (sc, cv) in enumerate([(scale, cover), (scale * 0.45, cover * 0.7)]):
        vo = nb.n.new('ShaderNodeTexVoronoi'); vo.voronoi_dimensions = '3D'; vo.inputs['Scale'].default_value = sc
        nb.l.new(tc.outputs['Object'], vo.inputs['Vector'])
        sepc = nb.n.new('ShaderNodeSeparateColor'); nb.l.new(vo.outputs['Color'], sepc.inputs[0])
        r = sepc.outputs[0]
        keep = nb.op('LESS_THAN', sepc.outputs[1], 0.55 if k == 0 else 0.35)       # only some cells get a chip
        chip = nb.op('MULTIPLY', nb.op('LESS_THAN', vo.outputs['Distance'], cv), keep)
        cc = nb.rgb(chips[0])
        for j, c in enumerate(chips[1:], 1):
            cc = nb.mix(nb.op('GREATER_THAN', r, j / len(chips)), cc, nb.rgb(c))
        col = nb.mix(chip, col, cc)
    s = tile_ft * FT
    fa = nb.op('FRACT', nb.op('DIVIDE', sep.outputs[axes[0]], s)); fb = nb.op('FRACT', nb.op('DIVIDE', sep.outputs[axes[1]], s))
    j = 0.002 / s
    g = nb.op('MAXIMUM', nb.op('LESS_THAN', fa, j), nb.op('LESS_THAN', fb, j))
    _tile_finish(nb, bsdf, col, g, grout, rough, nb.op('MULTIPLY', fa, 0.0), 0.0, bump=0.2)
    _mats[name] = m
    return m
