"""Procedural furniture. Each builder works in a parent empty's local frame:
width along X (centred), depth along Y with FRONT at -Y (y from -d/2..d/2), z from 0 up. Units metres."""
import bpy, math, random
from mathutils import Vector
from lib import *

# ---------------------------------------------------------------- palette
def P():
    return dict(
        wall=mat('wall_paint', (0.80, 0.74, 0.65), 0.85, bump_noise=0.05),
        ceiling=mat('ceiling_paint', (0.90, 0.89, 0.86), 0.9),
        trim=mat('trim_paint', (0.86, 0.83, 0.77), 0.45),
        cab_ivory=mat('cab_ivory', (0.83, 0.79, 0.71), 0.38, coat=0.1),
        cab_sage=mat('cab_sage', (0.47, 0.51, 0.42), 0.40, coat=0.1),
        oak=mat('oak', tex='white_oak_veneer', scale=0.9, tint=(1.0, 0.93, 0.82), rough=0.45, nor=0.4),
        oak_dark=mat('oak_warm', tex='oak_veneer_01', scale=0.9, tint=(0.85, 0.72, 0.58), rough=0.4, nor=0.4),
        walnut=mat('walnut', tex='natural_walnut_veneer', scale=0.8, tint=(0.72, 0.55, 0.40), rough=0.4, nor=0.4),
        teak=mat('teak', tex='teak_veneer', scale=0.8, tint=(0.95, 0.80, 0.62), rough=0.45, nor=0.4),
        linen=mat('linen_oat', tex='rough_linen', desat=True, tint=(0.86, 0.80, 0.70), scale=0.25, nor=0.8, rough=0.9, sheen=0.4),
        linen_white=mat('linen_white', tex='rough_linen', desat=True, tint=(1.05, 1.03, 1.0), scale=0.25, nor=0.6, rough=0.9, sheen=0.3),
        boucle=mat('boucle', (0.80, 0.76, 0.68), tex='wool_boucle', diff=False, scale=0.12, nor=1.5, rough=0.95, sheen=0.5),
        sage=mat('fabric_sage', tex='rough_linen', desat=True, tint=(0.60, 0.65, 0.52), scale=0.25, nor=0.8, rough=0.9, sheen=0.4),
        camel=mat('velvet_camel', tex='velour_velvet', desat=True, tint=(0.95, 0.70, 0.45), scale=0.3, nor=0.5, rough=0.7, sheen=1.0),
        navy=mat('fabric_navy', tex='rough_linen', desat=True, tint=(0.35, 0.40, 0.52), scale=0.25, nor=0.8, rough=0.9, sheen=0.4),
        rug=mat('rug_wool', tex='hessian_230', desat=True, tint=(1.15, 1.08, 0.97), scale=0.35, nor=1.0, rough=1.0),
        brass=mat('brass', (0.78, 0.60, 0.36), 0.22, metal=1.0),
        brass_brushed=mat('brass_brushed', (0.74, 0.58, 0.37), 0.38, metal=1.0),
        steel=mat('steel', (0.72, 0.72, 0.72), 0.25, metal=1.0),
        black=mat('black_matte', (0.03, 0.03, 0.03), 0.5),
        screen=mat('tv_screen', (0.005, 0.005, 0.006), 0.05, coat=1.0),
        white=mat('white_gloss', (0.88, 0.88, 0.87), 0.25),
        porcelain=mat('porcelain', (0.92, 0.92, 0.90), 0.08, coat=0.5),
        quartz=mat('quartz_white', (0.90, 0.88, 0.84), 0.12, bump_noise=0.02),
        travertine=mat('travertine', tex='marble_01', scale=1.6, rough=0.55, nor=0.6, desat=True, tint=(1.12, 1.06, 0.97)),
        glass=glass_mat('glass'),
        fluted=glass_mat('glass_fluted', frosted=True),
        mattress=mat('mattress', tex='rough_linen', desat=True, tint=(1.08, 1.07, 1.05), scale=0.2, nor=0.5, rough=0.95),
        plant_pot=mat('pot_terracotta', (0.62, 0.42, 0.30), 0.8),
        alu=mat('alu_champagne', (0.62, 0.56, 0.46), 0.35, metal=1.0),
        paper=mat('paper', (0.9, 0.88, 0.84), 0.8),
        lampshade=mat('lampshade', (0.95, 0.90, 0.80), 0.9, transmission=0.0, emit=(1.0, 0.78, 0.5), emit_strength=0.0),
    )

def soft(ob, w=0.03, seg=4):
    return ob

def B(p, name, x0, x1, y0, y1, z0, z1, m, bevel=0.004, seg=2, sub=0):
    return bx(name, x0, x1, y0, y1, z0, z1, m, bevel, seg, parent=p, sub=sub)

def C(p, name, r, h, x, y, z, m, r2=None, verts=24, rot=None):
    return cyl(name, r, h, (x, y, z + h / 2), m, verts, parent=p, r2=r2, rot=rot)

# ---------------------------------------------------------------- seating
def sofa(p, w, d=0.98, h=0.80, fab=None, legs=None, n_seat=3, arm=0.20, bolsters=True, pillows=None):
    M = P(); fab = fab or M['linen']; legs = legs or M['brass']
    seat_h, base_h = 0.44, 0.12
    x0, x1, y0, y1 = -w / 2, w / 2, -d / 2, d / 2
    # plinth/base
    B(p, 'sofa_base', x0 + 0.02, x1 - 0.02, y0 + 0.04, y1 - 0.02, base_h, 0.30, fab, 0.04, 4)
    # arms (track arms, softened)
    for s in (-1, 1):
        xa = x1 if s > 0 else x0
        B(p, 'sofa_arm', xa - arm if s > 0 else xa, xa if s > 0 else xa + arm, y0 + 0.02, y1, base_h, 0.62, fab, 0.06, 6)
    # back
    B(p, 'sofa_back', x0 + arm - 0.02, x1 - arm + 0.02, y1 - 0.20, y1, base_h, h, fab, 0.06, 6)
    # seat cushions
    iw = (w - 2 * arm) / n_seat
    for i in range(n_seat):
        a = x0 + arm + i * iw
        B(p, f'seat{i}', a + 0.005, a + iw - 0.005, y0 + 0.02, y1 - 0.18, 0.30, seat_h + 0.04, fab, 0.06, 6)
        B(p, f'backc{i}', a + 0.01, a + iw - 0.01, y1 - 0.38, y1 - 0.18, seat_h + 0.02, h - 0.02, fab, 0.08, 6)
    # legs
    for xx in (x0 + 0.08, x1 - 0.08):
        for yy in (y0 + 0.1, y1 - 0.08):
            C(p, 'leg', 0.018, base_h, xx, yy, 0, legs, r2=0.012)
    # pillows
    pillows = pillows or [M['sage'], M['boucle'], M['camel'], M['boucle'], M['sage']]
    k = 0
    for i, xx in enumerate([x0 + arm + 0.28, x0 + arm + 0.55, x1 - arm - 0.55, x1 - arm - 0.28]):
        pm = pillows[i % len(pillows)]
        o = B(p, 'pillow', xx - 0.22, xx + 0.22, y1 - 0.42, y1 - 0.30, seat_h + 0.05, seat_h + 0.47, pm, 0.06, 5)
        o.rotation_euler = (math.radians(-12), 0, math.radians(random.uniform(-8, 8)))
    return p

def armchair(p, w=0.78, d=0.82, h=0.78, fab=None, legs=None):
    M = P(); fab = fab or M['boucle']; legs = legs or M['oak_dark']
    x0, x1, y0, y1 = -w / 2, w / 2, -d / 2, d / 2
    B(p, 'ac_base', x0, x1, y0 + 0.03, y1, 0.16, 0.36, fab, 0.05, 5)
    for s in (-1, 1):
        B(p, 'ac_arm', (x1 - 0.14) if s > 0 else x0, x1 if s > 0 else x0 + 0.14, y0 + 0.03, y1, 0.16, 0.62, fab, 0.06, 6)
    B(p, 'ac_back', x0 + 0.06, x1 - 0.06, y1 - 0.16, y1, 0.16, h, fab, 0.07, 6)
    B(p, 'ac_seat', x0 + 0.14, x1 - 0.14, y0 + 0.04, y1 - 0.14, 0.34, 0.46, fab, 0.05, 5)
    for xx in (x0 + 0.06, x1 - 0.06):
        for yy in (y0 + 0.08, y1 - 0.06):
            C(p, 'acleg', 0.02, 0.16, xx, yy, 0, legs, r2=0.014)
    return p

def pouf(p, r=0.24, h=0.42, fab=None):
    M = P(); fab = fab or M['camel']
    o = C(p, 'pouf', r, h, 0, 0, 0, fab, verts=40)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = 0.04; bv.segments = 5
    return p

def dining_chair(p, fab=None, wood=None):
    M = P(); fab = fab or M['linen']; wood = wood or M['oak']
    w, d = 0.50, 0.54
    for xx in (-0.21, 0.21):
        for yy in (-0.22, 0.22):
            C(p, 'dcl', 0.018, 0.46, xx, yy, 0, wood, r2=0.014)
    B(p, 'dcseat', -0.25, 0.25, -0.27, 0.25, 0.44, 0.52, fab, 0.03, 4)
    o = B(p, 'dcback', -0.23, 0.23, 0.20, 0.27, 0.52, 0.92, fab, 0.035, 5)
    o.rotation_euler = (math.radians(-8), 0, 0)
    for xx in (-0.21, 0.21):
        o = B(p, 'dcpost', xx - 0.015, xx + 0.015, 0.21, 0.25, 0.45, 0.90, wood, 0.005, 2)
    return p

# ---------------------------------------------------------------- tables
def coffee_table_oval(p, w=1.25, d=0.70, h=0.40, top=None):
    M = P(); top = top or M['travertine']
    o = C(p, 'ct_top', 0.5, 0.06, 0, 0, h - 0.06, top, verts=64); o.scale = (w, d, 1)
    o2 = C(p, 'ct_base', 0.5, h - 0.06, 0, 0, 0, top, verts=64); o2.scale = (w * 0.55, d * 0.5, 1)
    return p

def side_table(p, r=0.24, h=0.55, top=None, base=None):
    M = P(); top = top or M['travertine']; base = base or M['brass_brushed']
    C(p, 'st_top', r, 0.03, 0, 0, h - 0.03, top, verts=48)
    C(p, 'st_stem', 0.025, h - 0.03, 0, 0, 0, base)
    C(p, 'st_foot', r * 0.6, 0.02, 0, 0, 0, base, verts=40)
    return p

def dining_table(p, w=1.85, d=0.95, h=0.76, top=None, legs=None):
    M = P(); top = top or M['oak']; legs = legs or M['oak']
    B(p, 'dt_top', -w / 2, w / 2, -d / 2, d / 2, h - 0.045, h, top, 0.012, 3)
    B(p, 'dt_apron', -w / 2 + 0.12, w / 2 - 0.12, -d / 2 + 0.1, d / 2 - 0.1, h - 0.12, h - 0.045, top, 0.003, 1)
    for xx in (-w / 2 + 0.1, w / 2 - 0.1):
        for yy in (-d / 2 + 0.08, d / 2 - 0.08):
            C(p, 'dt_leg', 0.035, h - 0.045, xx, yy, 0, legs, r2=0.024)
    return p

def desk(p, w=1.6, d=0.72, h=0.75, top=None):
    M = P(); top = top or M['walnut']
    B(p, 'desk_top', -w / 2, w / 2, -d / 2, d / 2, h - 0.035, h, top, 0.006, 2)
    B(p, 'desk_ped', w / 2 - 0.45, w / 2 - 0.02, -d / 2 + 0.03, d / 2 - 0.02, 0.0, h - 0.035, top, 0.004, 2)
    for zz in (0.08, 0.30, 0.50):
        B(p, 'desk_pull', w / 2 - 0.28, w / 2 - 0.18, -d / 2 + 0.015, -d / 2 + 0.03, zz + 0.1, zz + 0.115, M['brass'])
    for xx in (-w / 2 + 0.05,):
        B(p, 'desk_leg', xx - 0.025, xx + 0.025, -d / 2 + 0.04, d / 2 - 0.04, 0, h - 0.035, M['brass_brushed'])
    return p

def wall_desk(p, w=1.37, d=0.53, h=0.75, top=None):
    """Floating desk fixed to the wall: slab top, one hanging drawer box, hidden wall cleat. No legs."""
    M = P(); top = top or M['oak']
    B(p, 'wd_top', -w / 2, w / 2, -d / 2, d / 2, h - 0.035, h, top, 0.004, 2)
    B(p, 'wd_cleat', -w / 2, w / 2, d / 2 - 0.03, d / 2, h - 0.16, h - 0.035, top)
    B(p, 'wd_drawer', w / 2 - 0.50, w / 2 - 0.04, -d / 2 + 0.04, d / 2 - 0.02, h - 0.17, h - 0.035, top, 0.004, 2)
    B(p, 'wd_pull', w / 2 - 0.32, w / 2 - 0.22, -d / 2 + 0.025, -d / 2 + 0.04, h - 0.11, h - 0.095, M['brass'])
    return p

def office_chair(p):
    M = P()
    C(p, 'oc_base', 0.30, 0.04, 0, 0, 0.04, M['black'], verts=5)
    C(p, 'oc_post', 0.025, 0.4, 0, 0, 0.05, M['steel'])
    B(p, 'oc_seat', -0.25, 0.25, -0.24, 0.24, 0.45, 0.53, M['camel'], 0.04, 4)
    o = B(p, 'oc_back', -0.23, 0.23, 0.20, 0.27, 0.55, 1.05, M['camel'], 0.05, 5); o.rotation_euler = (math.radians(-10), 0, 0)
    return p

# ---------------------------------------------------------------- beds
def bed(p, mw=1.52, ml=1.98, head_h=1.25, fab=None, linen=None, throw=None, storage=True):
    """mw/ml mattress size. Headboard at +Y (back), foot towards -Y (front)."""
    M = P(); fab = fab or M['linen']; linen = linen or M['linen_white']; throw = throw or M['sage']
    fw = mw + 0.12; fl = ml + 0.10
    y1 = fl / 2; y0 = -fl / 2
    # storage platform (hydraulic lift) upholstered
    B(p, 'bed_base', -fw / 2, fw / 2, y0, y1 - 0.08, 0.03, 0.36, fab, 0.03, 4)
    B(p, 'bed_plinth', -fw / 2 + 0.05, fw / 2 - 0.05, y0 + 0.05, y1 - 0.12, 0.0, 0.04, M['black'])
    # headboard: channel-tufted panel
    nch = 9
    cw = (fw + 0.10) / nch
    for i in range(nch):
        a = -(fw + 0.10) / 2 + i * cw
        B(p, 'hb_ch', a + 0.003, a + cw - 0.003, y1 - 0.08, y1 + 0.02, 0.30, head_h, fab, 0.035, 5)
    # mattress
    B(p, 'mattress', -mw / 2, mw / 2, y0 + 0.04, y1 - 0.10, 0.36, 0.58, M['mattress'], 0.05, 5)
    # duvet folded, draped
    B(p, 'duvet', -mw / 2 - 0.05, mw / 2 + 0.05, y0 + 0.02, y1 - 0.62, 0.40, 0.62, linen, 0.06, 6)
    B(p, 'duvet_fold', -mw / 2 - 0.05, mw / 2 + 0.05, y1 - 0.80, y1 - 0.58, 0.58, 0.66, linen, 0.05, 5)
    # throw across foot
    B(p, 'throw', -mw / 2 - 0.07, mw / 2 + 0.07, y0 + 0.18, y0 + 0.62, 0.60, 0.64, throw, 0.02, 3)
    # pillows
    for xx in (-mw / 4, mw / 4):
        o = B(p, 'pillow_b', xx - 0.34, xx + 0.34, y1 - 0.34, y1 - 0.18, 0.58, 0.98, linen, 0.07, 6); o.rotation_euler = (math.radians(-14), 0, 0)
        o = B(p, 'pillow_f', xx - 0.30, xx + 0.30, y1 - 0.50, y1 - 0.36, 0.58, 0.90, linen, 0.07, 6); o.rotation_euler = (math.radians(-12), 0, 0)
    o = B(p, 'pillow_acc', -0.25, 0.25, y1 - 0.62, y1 - 0.50, 0.60, 0.88, M['camel'], 0.06, 6); o.rotation_euler = (math.radians(-10), 0, 0)
    return p

def nightstand(p, w=0.50, d=0.42, h=0.52, body=None):
    M = P(); body = body or M['oak']
    B(p, 'ns_body', -w / 2, w / 2, -d / 2, d / 2, 0.08, h, body, 0.006, 2)
    for xx in (-w / 2 + 0.04, w / 2 - 0.04):
        for yy in (-d / 2 + 0.04, d / 2 - 0.04):
            C(p, 'ns_leg', 0.015, 0.08, xx, yy, 0, M['brass'])
    B(p, 'ns_line', -w / 2 + 0.02, w / 2 - 0.02, -d / 2 - 0.002, -d / 2, h / 2 + 0.03, h / 2 + 0.035, M['brass'])
    C(p, 'ns_knob', 0.012, 0.02, 0, -d / 2 - 0.01, h * 0.72, M['brass'], rot=(math.radians(90), 0, 0))
    return p

def table_lamp(p, h=0.58, base=None, z=0.0, on=0.0):
    M = P(); base = base or mat('lamp_ceramic', (0.86, 0.82, 0.74), 0.3, coat=0.4)
    o = C(p, 'tl_base', 0.09, h * 0.45, 0, 0, z, base, r2=0.06, verts=32)
    C(p, 'tl_stem', 0.008, h * 0.2, 0, 0, z + h * 0.45, M['brass'])
    sh = mat('shade_linen_on' if on else 'shade_linen', (0.95, 0.90, 0.80), 0.9, emit=(1.0, 0.75, 0.45), emit_strength=on * 6)
    C(p, 'tl_shade', 0.17, h * 0.35, 0, 0, z + h * 0.62, sh, r2=0.12, verts=40)
    if on:
        light_point('tl_bulb', (0, 0, z + h * 0.75), energy=25 * on, radius=0.04).parent = p
    return p

def floor_lamp(p, h=1.6, on=0.0):
    M = P()
    C(p, 'fl_base', 0.15, 0.025, 0, 0, 0, M['brass_brushed'], verts=40)
    C(p, 'fl_stem', 0.012, h - 0.3, 0, 0, 0.025, M['brass'])
    sh = mat('shade_linen_on' if on else 'shade_linen', (0.95, 0.90, 0.80), 0.9, emit=(1.0, 0.75, 0.45), emit_strength=on * 6)
    C(p, 'fl_shade', 0.23, 0.32, 0, 0, h - 0.32, sh, r2=0.18, verts=40)
    if on:
        light_point('fl_bulb', (0, 0, h - 0.18), energy=40 * on, radius=0.05).parent = p
    return p

# ---------------------------------------------------------------- joinery
def shaker_door(p, x0, x1, z0, z1, yfront, m, handle=None, frame=0.065, glass=None, handle_side='right', handle_v='mid', knob=False):
    """A shaker door: thin slab + raised frame rails; optional glass centre."""
    M = P(); handle = handle if handle is not None else M['brass']
    t = 0.018
    if glass is None:
        B(p, 'dr_slab', x0 + 0.002, x1 - 0.002, yfront, yfront + t, z0 + 0.002, z1 - 0.002, m, 0.002, 1)
    else:
        B(p, 'dr_glass', x0 + frame, x1 - frame, yfront + 0.008, yfront + 0.012, z0 + frame, z1 - frame, glass, 0, 1)
    f = frame; e = 0.008
    for (a0, a1, b0, b1) in [(x0, x1, z0, z0 + f), (x0, x1, z1 - f, z1), (x0, x0 + f, z0, z1), (x1 - f, x1, z0, z1)]:
        B(p, 'dr_rail', a0 + 0.002, a1 - 0.002, yfront - e, yfront + (t if glass is None else 0.02), b0 + 0.002, b1 - 0.002, m, 0.003, 2)
    if handle:
        hx = x1 - f / 2 - 0.01 if handle_side == 'right' else x0 + f / 2 + 0.01
        if knob:
            C(p, 'knob', 0.014, 0.025, hx, yfront - e - 0.012, (z0 + z1) / 2, handle, rot=(math.radians(90), 0, 0))
        else:
            hz = {'mid': (z0 + z1) / 2, 'top': z0 + 0.12 + 0.11, 'bot': z1 - 0.12 - 0.11}[handle_v]
            B(p, 'pull', hx - 0.008, hx + 0.008, yfront - e - 0.03, yfront - e - 0.012, hz - 0.11, hz + 0.11, handle, 0.004, 2)
            for zz in (hz - 0.10, hz + 0.10):
                B(p, 'pullp', hx - 0.006, hx + 0.006, yfront - e - 0.03, yfront - e, zz - 0.006, zz + 0.006, handle)

def wardrobe(p, w, d=0.60, h=2.85, body=None, door_w=0.50, loft=0.55, mirror_idx=None, profile='shaker'):
    """Full-height wardrobe with loft. front at -Y."""
    M = P(); body = body or M['cab_ivory']
    y0, y1 = -d / 2, d / 2
    B(p, 'wd_carcass', -w / 2, w / 2, y0 + 0.02, y1, 0.0, h, body, 0.002, 1)
    B(p, 'wd_plinth', -w / 2 + 0.01, w / 2 - 0.01, y0 + 0.04, y0 + 0.06, 0, 0.08, M['trim'])
    n = max(2, round(w / door_w)); dw = w / n
    split = h - loft
    for i in range(n):
        a = -w / 2 + i * dw
        side = 'right' if i % 2 == 0 else 'left'
        gm = mat('mirror', (0.9, 0.9, 0.9), 0.02, metal=1.0) if (mirror_idx is not None and i in mirror_idx) else None
        shaker_door(p, a + 0.002, a + dw - 0.002, 0.09, split - 0.004, y0, body, handle_side=side, glass=gm)
        if loft > 0.05: shaker_door(p, a + 0.002, a + dw - 0.002, split + 0.004, h - 0.01, y0, body, handle=False)
    return p

def appliance_tower(p, w, d=0.46, h=2.85, body=None, niche=(0.98, 1.46), loft=0.5):
    """Tall unit with doors below and above an OPEN appliance niche (microwave), lit, with a pull-out tray. Front -Y."""
    M = P(); body = body or M['cab_sage']
    y0, y1 = -d / 2, d / 2
    za, zb = niche
    t = 0.018
    B(p, 'at_back', -w / 2, w / 2, y1 - t, y1, 0, h, body)
    for x in (-w / 2, w / 2 - t):
        B(p, 'at_side', x, x + t, y0 + 0.02, y1, 0, h, body)
    B(p, 'at_plinth', -w / 2 + 0.01, w / 2 - 0.01, y0 + 0.04, y0 + 0.06, 0, 0.08, M['trim'])
    B(p, 'at_low', -w / 2 + t, w / 2 - t, y0 + 0.02, y1 - t, 0.08, za - t, body)
    B(p, 'at_shelf', -w / 2 + t, w / 2 - t, y0 + 0.02, y1 - t, za - t, za, body)       # niche floor
    B(p, 'at_roof', -w / 2 + t, w / 2 - t, y0 + 0.02, y1 - t, zb, zb + t, body)          # niche ceiling
    B(p, 'at_niche_back', -w / 2 + t, w / 2 - t, y1 - t - 0.01, y1 - t, za, zb, mat('niche_dark', (0.30, 0.31, 0.27), 0.5))
    B(p, 'at_led', -w / 2 + 0.05, w / 2 - 0.05, y0 + 0.05, y0 + 0.07, zb - 0.006, zb - 0.001, emit_mat('led_warm', (1.0, 0.78, 0.5), 25))
    B(p, 'at_up', -w / 2 + t, w / 2 - t, y0 + 0.02, y1 - t, zb + t, h, body)
    n = max(2, round(w / 0.42)); dw = w / n
    split = h - loft
    for i in range(n):
        a = -w / 2 + i * dw; side = 'right' if i % 2 == 0 else 'left'
        shaker_door(p, a + 0.002, a + dw - 0.002, 0.09, za - 0.02, y0, body, handle_side=side, handle_v='bot')
        shaker_door(p, a + 0.002, a + dw - 0.002, zb + 0.02, split - 0.004, y0, body, handle_side=side, handle_v='top')
        shaker_door(p, a + 0.002, a + dw - 0.002, split + 0.004, h - 0.01, y0, body, handle=False)
    return p

def swivel_chair(p, fab=None):
    """Upholstered tub chair on a brass disc swivel base (works at a desk and at a dresser). Front -Y."""
    M = P(); fab = fab or M['camel']
    C(p, 'sw_disc', 0.24, 0.015, 0, 0, 0.0, M['brass_brushed'], verts=40)
    C(p, 'sw_post', 0.03, 0.36, 0, 0, 0.015, M['brass_brushed'])
    o = C(p, 'sw_seat', 0.27, 0.10, 0, 0, 0.37, fab, verts=40); bv = o.modifiers.new('bv', 'BEVEL'); bv.width = 0.03; bv.segments = 4
    o = C(p, 'sw_cush', 0.24, 0.06, 0, -0.01, 0.47, fab, verts=40); bv = o.modifiers.new('bv', 'BEVEL'); bv.width = 0.025; bv.segments = 4
    # curved back: ring of slim boxes around the rear half
    for k in range(9):
        a = math.radians(15 + k * 18.75)
        o = B(p, 'sw_back', -0.055, 0.055, -0.04, 0.04, 0.45, 0.78, fab, 0.025, 3)
        o.location = (0.25 * math.cos(a), 0.25 * math.sin(a), 0.615); o.rotation_euler = (0, 0, a - math.pi / 2)
    return p

def study_dresser(p, w, d, mirror_w=0.46, dress_w=0.76, fin_w=0.06, on=0.35, h=2.85):
    """Wall run, left to right (local x): full-length mirror | wall-hung dresser with lit mirror | oak partition fin |
    wall-hung desk with a drawer pedestal; overhead cabinets to the ceiling across the whole run. Back +Y, front -Y."""
    M = P(); body = M['cab_ivory']; oak = M['oak']
    y0, y1 = -d / 2, d / 2
    mir = mat('mirror', (0.9, 0.9, 0.9), 0.02, metal=1.0)
    led = emit_mat('led_warm', (1.0, 0.78, 0.5), 18)
    xm0 = -w / 2; xm1 = xm0 + mirror_w; xd0 = xm1; xd1 = xd0 + dress_w; xf0 = xd1; xf1 = xf0 + fin_w; xk0 = xf1; xk1 = w / 2
    zc = 2.06                                       # underside of the overhead cabinets
    yc = y1 - 0.36
    # overhead cabinets (14" deep) with LED under-strip
    B(p, 'sd_upper', -w / 2, w / 2, yc + 0.02, y1, zc, h - 0.01, body)
    n = max(2, round(w / 0.45)); dw = w / n
    for i in range(n):
        a = -w / 2 + i * dw
        shaker_door(p, a + 0.002, a + dw - 0.002, zc + 0.004, h - 0.012, yc, body, handle=False)
    B(p, 'sd_upled', -w / 2 + 0.03, w / 2 - 0.03, yc + 0.05, yc + 0.07, zc - 0.006, zc - 0.002, led)
    # full-length mirror (floor to 6'6") with a slim oak frame and an LED edge glow
    B(p, 'sd_fm_frame', xm0 + 0.03, xm1 - 0.03, y1 - 0.035, y1 - 0.01, 0.10, 1.98, oak, 0.004, 2)
    B(p, 'sd_fm', xm0 + 0.05, xm1 - 0.05, y1 - 0.04, y1 - 0.034, 0.12, 1.96, mir)
    B(p, 'sd_fm_glow', xm0 + 0.02, xm1 - 0.02, y1 - 0.01, y1 - 0.005, 0.09, 1.99, emit_mat('mirror_halo', (1.0, 0.86, 0.66), 3))
    # dresser: drawer band + quartz top, lit mirror above, knee space below (the shared chair slides in)
    dd = d - 0.08
    B(p, 'sd_dbody', xd0 + 0.01, xd1, y1 - dd, y1, 0.58, 0.74, oak, 0.004, 2)
    B(p, 'sd_dtop', xd0 + 0.01, xd1, y1 - dd - 0.01, y1, 0.74, 0.765, M['quartz'], 0.003, 2)
    for k in range(2):
        a = xd0 + 0.01 + k * (dress_w - 0.01) / 2; b = a + (dress_w - 0.01) / 2
        B(p, 'sd_ddr', a + 0.004, b - 0.004, y1 - dd - 0.012, y1 - dd, 0.595, 0.725, oak, 0.003, 2)
        B(p, 'sd_dpull', (a + b) / 2 - 0.06, (a + b) / 2 + 0.06, y1 - dd - 0.024, y1 - dd - 0.012, 0.70, 0.71, M['brass'])
    B(p, 'sd_dglow', xd0 + 0.06, xd1 - 0.06, y1 - 0.02, y1 - 0.012, 0.86, 1.92, emit_mat('led_warm', (1.0, 0.78, 0.5), 22))
    B(p, 'sd_dmirror', xd0 + 0.08, xd1 - 0.08, y1 - 0.03, y1 - 0.02, 0.88, 1.90, mir)
    # partition fin: oak, floor to the cabinets, 2" proud of the counters
    B(p, 'sd_fin', xf0, xf1, y0 - 0.05, y1, 0.0, zc, oak, 0.006, 2)
    # desk: oak top, cable tray, 3-drawer pedestal at the window end, open shelf + pinboard above
    B(p, 'sd_ktop', xk0, xk1, y1 - dd, y1, 0.73, 0.765, oak, 0.004, 2)
    pw_ = 0.42
    B(p, 'sd_ped', xk1 - pw_, xk1, y1 - dd + 0.02, y1, 0.08, 0.73, body)
    for (z0_, z1_) in [(0.085, 0.36), (0.365, 0.55), (0.555, 0.725)]:
        B(p, 'sd_pdr', xk1 - pw_ + 0.004, xk1 - 0.004, y1 - dd + 0.008, y1 - dd + 0.02, z0_, z1_, body, 0.003, 2)
        B(p, 'sd_ppull', xk1 - pw_ / 2 - 0.06, xk1 - pw_ / 2 + 0.06, y1 - dd - 0.004, y1 - dd + 0.008, z1_ - 0.05, z1_ - 0.04, M['brass'])
    B(p, 'sd_pin', xk0 + 0.05, xk1 - 0.05, y1 - 0.02, y1, 0.95, 1.85, mat('pinboard', (0.62, 0.58, 0.48), 0.95), 0.004, 2)
    B(p, 'sd_kshelf', xk0 + 0.02, xk1 - 0.02, y1 - 0.24, y1 - 0.02, 1.40, 1.425, oak, 0.003, 2)
    return p

def pedestal(p, w, d, h=0.70, body=None):
    """3-drawer pedestal on a recessed plinth. Front -Y."""
    M = P(); body = body or M['cab_ivory']
    y0, y1 = -d / 2, d / 2
    B(p, 'pd_toe', -w / 2 + 0.02, w / 2 - 0.02, y0 + 0.04, y1, 0, 0.06, mat('plinth_dark', (0.25, 0.22, 0.19), 0.6))
    B(p, 'pd_body', -w / 2, w / 2, y0 + 0.015, y1, 0.06, h, body, 0.003, 2)
    for (z0, z1) in [(0.065, 0.33), (0.335, 0.52), (0.525, h - 0.005)]:
        B(p, 'pd_dr', -w / 2 + 0.004, w / 2 - 0.004, y0, y0 + 0.015, z0, z1, body, 0.003, 2)
        B(p, 'pd_pull', -0.06, 0.06, y0 - 0.012, y0, z1 - 0.05, z1 - 0.04, M['brass'])
    return p

def office_tower(p, w, d, h=2.85, body=None):
    """Round 8: full-height storage beside the desk, closed all the way (no open niche, no gap): printer + router
    behind the lower shutters (ventilated), files behind the tall middle shutters, loft to the ceiling."""
    M = P(); body = body or M['cab_ivory']
    y0, y1 = -d / 2, d / 2
    B(p, 'ot_carcass', -w / 2, w / 2, y0 + 0.02, y1, 0, h, body, 0.002, 1)
    B(p, 'ot_plinth', -w / 2 + 0.01, w / 2 - 0.01, y0 + 0.04, y0 + 0.06, 0, 0.07, M['trim'])
    for i in range(2):
        a = -w / 2 + i * w / 2; side = 'right' if i else 'left'
        shaker_door(p, a + 0.002, a + w / 2 - 0.002, 0.075, 0.745, y0, body, handle_side=side, handle_v='top')
        shaker_door(p, a + 0.002, a + w / 2 - 0.002, 0.755, 2.25, y0, body, handle_side=side, handle_v='mid')
        shaker_door(p, a + 0.002, a + w / 2 - 0.002, 2.26, h - 0.01, y0, body, handle=False)
    for k in range(6):   # vent slots on the printer shutters
        B(p, 'ot_vent', -w / 2 + 0.06, w / 2 - 0.06, y0 - 0.002, y0, 0.12 + k * 0.025, 0.128 + k * 0.025, mat('plinth_dark', (0.25, 0.22, 0.19), 0.6))
    return p

def tall_glass_cabinet(p, w, d=0.36, h=2.4, body=None, shelf_n=4, lit=True, items=True, door_w=0.5, base_h=0.85):
    """Crockery/display: closed base, glass upper with shelves & LED, plates/bowls."""
    M = P(); body = body or M['cab_ivory']
    y0, y1 = -d / 2, d / 2
    B(p, 'cr_back', -w / 2, w / 2, y1 - 0.02, y1, 0, h, M['oak'])
    B(p, 'cr_sides', -w / 2, -w / 2 + 0.02, y0, y1, 0, h, body); B(p, 'cr_sides2', w / 2 - 0.02, w / 2, y0, y1, 0, h, body)
    B(p, 'cr_top', -w / 2, w / 2, y0, y1, h - 0.03, h, body)
    B(p, 'cr_base_top', -w / 2, w / 2, y0 - 0.01, y1, base_h - 0.03, base_h, M['quartz'], 0.003, 1)
    n = max(2, round(w / door_w)); dw = w / n
    for i in range(n):
        a = -w / 2 + i * dw
        shaker_door(p, a + 0.002, a + dw - 0.002, 0.08, base_h - 0.035, y0, body, handle_side='right' if i % 2 == 0 else 'left')
        shaker_door(p, a + 0.002, a + dw - 0.002, base_h + 0.01, h - 0.035, y0, body, glass=M['glass'], handle_side='right' if i % 2 == 0 else 'left', frame=0.04)
    sh = (h - base_h - 0.05) / (shelf_n)
    plate = M['porcelain']; gl = glass_mat('glassware')
    random.seed(int(w * 1000))
    for k in range(1, shelf_n + 1):
        z = base_h + k * sh - 0.02 if k < shelf_n else None
        zs = base_h + (k - 1) * sh + 0.002
        if k > 1:
            B(p, 'cr_shelf', -w / 2 + 0.02, w / 2 - 0.02, y0 + 0.03, y1 - 0.02, zs - 0.012, zs, M['glass'])
        if lit:
            B(p, 'cr_led', -w / 2 + 0.03, w / 2 - 0.03, y0 + 0.04, y0 + 0.05, zs + sh - 0.04, zs + sh - 0.032, emit_mat('led_warm', (1.0, 0.78, 0.5), 25))
        if items:
            x = -w / 2 + 0.08
            while x < w / 2 - 0.12:
                kind = random.choice(['plates', 'bowls', 'glasses', 'stand'])
                if kind == 'plates':
                    for j in range(5):
                        o = C(p, 'plate', 0.13, 0.015, x + 0.13, y1 - 0.06, zs + 0.015 + j * 0.0, plate, verts=40)
                        o.rotation_euler = (math.radians(78), 0, 0); o.location.z = zs + 0.135; o.location.y = y1 - 0.08 - j * 0.018
                    x += 0.30
                elif kind == 'bowls':
                    for j in range(4):
                        C(p, 'bowl', 0.075, 0.06, x + 0.08, y1 - 0.14, zs + j * 0.045, plate, r2=0.05, verts=32)
                    x += 0.2
                elif kind == 'glasses':
                    for j in range(3):
                        C(p, 'glass', 0.035, 0.14, x + 0.05 + j * 0.08, y1 - 0.12, zs, gl, r2=0.04, verts=24)
                    x += 0.26
                else:
                    C(p, 'tea', 0.08, 0.13, x + 0.09, y1 - 0.12, zs, plate, r2=0.06, verts=32)
                    x += 0.2
    return p

def base_cabinets(p, w, d=0.60, h=0.86, body=None, top=None, door_w=0.45, drawers=False, top_over=0.02, sink_at=None, hob_at=None, toe=0.10):
    M = P(); body = body or M['cab_sage']; top = top or M['quartz']
    y0, y1 = -d / 2, d / 2
    B(p, 'bc_carcass', -w / 2, w / 2, y0 + 0.02, y1, toe, h - 0.03, body)
    B(p, 'bc_toe', -w / 2, w / 2, y0 + 0.06, y1, 0, toe, M['black'])
    tp = B(p, 'bc_top', -w / 2, w / 2, y0 - top_over, y1, h - 0.03, h + 0.01, top, 0.004, 2)
    n = max(1, round(w / door_w)); dw = w / n
    for i in range(n):
        a = -w / 2 + i * dw
        if drawers:
            hh = (h - 0.03 - toe)
            for (f0, f1) in [(0, 0.28), (0.28, 0.64), (0.64, 1.0)]:
                shaker_door(p, a + 0.002, a + dw - 0.002, toe + hh * f0 + 0.002, toe + hh * f1 - 0.002, y0, body, handle_side='right', handle_v='mid')
        else:
            shaker_door(p, a + 0.002, a + dw - 0.002, toe + 0.002, h - 0.035, y0, body, handle_side='right' if i % 2 == 0 else 'left', handle_v='bot')
    if sink_at is not None:
        sx = sink_at
        B(p, 'sink_bowl', sx - 0.30, sx + 0.30, y0 + 0.08, y1 - 0.10, h - 0.20, h + 0.012, M['steel'])
        B(p, 'sink_in', sx - 0.28, sx + 0.28, y0 + 0.10, y1 - 0.12, h - 0.19, h + 0.02, mat('sink_dark', (0.25, 0.25, 0.25), 0.3, metal=1.0))
        kitchen_mixer(p, sx, y1 - 0.06, h + 0.012)
        o = C(p, 'spout', 0.012, 0.22, sx, y1 - 0.16, h + 0.30, M['brass'], rot=(math.radians(90), 0, 0))
    if hob_at is not None:
        hx = hob_at
        B(p, 'hob', hx - 0.38, hx + 0.38, y0 + 0.06, y1 - 0.06, h + 0.01, h + 0.02, mat('hob_glass', (0.01, 0.01, 0.01), 0.05, coat=1.0))
        for (bx_, by_) in [(-0.22, -0.08), (0.22, -0.08), (0, 0.12)]:
            C(p, 'burner', 0.07, 0.03, hx + bx_, by_, h + 0.02, M['steel'])
            C(p, 'trivet', 0.11, 0.008, hx + bx_, by_, h + 0.05, M['black'], verts=8)
        for k in range(3):
            C(p, 'knobh', 0.02, 0.025, hx - 0.15 + k * 0.15, y0 - 0.012, h - 0.12, M['steel'], rot=(math.radians(90), 0, 0))
    return p

def wall_cabinets(p, w, d=0.35, h=0.72, z0=1.45, body=None, door_w=0.45, glass_idx=()):
    M = P(); body = body or M['cab_ivory']
    y0, y1 = -d / 2, d / 2
    B(p, 'wc_carcass', -w / 2, w / 2, y0 + 0.02, y1, z0, z0 + h, body)
    B(p, 'wc_led', -w / 2 + 0.02, w / 2 - 0.02, y0 + 0.04, y0 + 0.06, z0 - 0.006, z0 - 0.002, emit_mat('led_warm', (1.0, 0.78, 0.5), 25))
    n = max(1, round(w / door_w)); dw = w / n
    for i in range(n):
        a = -w / 2 + i * dw
        shaker_door(p, a + 0.002, a + dw - 0.002, z0 + 0.002, z0 + h - 0.002, y0, body, handle_side='right' if i % 2 == 0 else 'left', handle_v='top',
                    glass=M['fluted'] if i in glass_idx else None)
    return p

def chimney_hood(p, w=0.90, z0=1.60):
    M = P()
    B(p, 'hood_low', -w / 2, w / 2, -0.25, 0.25, z0, z0 + 0.10, M['cab_ivory'], 0.01, 2)
    B(p, 'hood_body', -w / 2 + 0.05, w / 2 - 0.05, -0.20, 0.25, z0 + 0.10, z0 + 0.55, M['cab_ivory'], 0.01, 2)
    B(p, 'hood_trim', -w / 2 - 0.01, w / 2 + 0.01, -0.26, 0.25, z0 + 0.10, z0 + 0.13, M['brass'])
    B(p, 'hood_duct', -0.15, 0.15, -0.0, 0.25, z0 + 0.55, 2.85, M['cab_ivory'])
    light_spot('hood_led', (0, 0, z0 - 0.01), energy=15, angle=100).parent = p
    return p

def fridge(p, w=0.70, d=0.72, h=1.85, finish=None):
    M = P(); finish = finish or mat('fridge_steel', (0.68, 0.67, 0.65), 0.35, metal=1.0)
    B(p, 'fr_body', -w / 2, w / 2, -d / 2, d / 2, 0.02, h, finish, 0.012, 3)
    B(p, 'fr_gap', -w / 2 - 0.001, w / 2 + 0.001, -d / 2 - 0.001, -d / 2 + 0.01, h * 0.66, h * 0.66 + 0.006, M['black'])
    B(p, 'fr_handle', w / 2 - 0.07, w / 2 - 0.05, -d / 2 - 0.04, -d / 2, h * 0.30, h * 0.62, M['steel'])
    B(p, 'fr_handle2', w / 2 - 0.07, w / 2 - 0.05, -d / 2 - 0.04, -d / 2, h * 0.70, h * 0.90, M['steel'])
    return p

def tv(p, w=1.45, h=0.83, z=0.95):
    M = P()
    B(p, 'tv_frame', -w / 2, w / 2, 0.0, 0.035, z, z + h, M['black'], 0.003, 1)
    B(p, 'tv_screen', -w / 2 + 0.008, w / 2 - 0.008, -0.002, 0.0, z + 0.008, z + h - 0.008, M['screen'])
    return p

def floating_console(p, w, d=0.40, h=0.42, z=0.30, body=None, slats=True):
    M = P(); body = body or M['oak']
    B(p, 'fc_body', -w / 2, w / 2, -d / 2, d / 2, z, z + h, body, 0.006, 2)
    if slats:
        n = int(w / 0.03)
        for i in range(n):
            x = -w / 2 + 0.02 + i * (w - 0.04) / n
            B(p, 'flute', x, x + 0.018, -d / 2 - 0.012, -d / 2, z + 0.03, z + h - 0.03, body, 0.007, 3)
    B(p, 'fc_led', -w / 2 + 0.05, w / 2 - 0.05, -d / 2 + 0.05, -d / 2 + 0.07, z - 0.004, z - 0.002, emit_mat('led_warm', (1.0, 0.78, 0.5), 25))
    return p

def ac_unit(p, w=0.95, h=0.30, d=0.22):
    M = P()
    B(p, 'ac', -w / 2, w / 2, -d / 2, d / 2, 0, h, M['white'], 0.04, 5)
    B(p, 'ac_vent', -w / 2 + 0.05, w / 2 - 0.05, -d / 2 - 0.002, -d / 2 + 0.01, 0.02, 0.06, mat('ac_grey', (0.6, 0.6, 0.6), 0.4))
    return p

def ceiling_fan(p, z_ceiling, drop=0.35, blade=0.62, finish=None, blades_m=None):
    M = P(); finish = finish or M['brass_brushed']; blades_m = blades_m or M['oak']
    C(p, 'fan_canopy', 0.07, 0.06, 0, 0, z_ceiling - 0.06, finish)
    C(p, 'fan_rod', 0.012, drop, 0, 0, z_ceiling - 0.06 - drop, finish)
    zc = z_ceiling - 0.06 - drop
    C(p, 'fan_motor', 0.11, 0.10, 0, 0, zc - 0.10, finish, verts=40)
    for k in range(3):
        a = k * 2 * math.pi / 3
        # box centred on its own origin, then placed radially so every blade hangs off the motor hub
        o = B(p, 'fan_blade', -blade / 2, blade / 2, -0.065, 0.065, -0.005, 0.005, blades_m, 0.01, 2)
        r = 0.08 + blade / 2
        o.location = (r * math.cos(a), r * math.sin(a), zc - 0.065)
        o.rotation_euler = (math.radians(4), 0, a)
        # blade root bracket into the motor
        k_ = B(p, 'fan_arm', -0.06, 0.06, -0.02, 0.02, -0.006, 0.006, finish)
        k_.location = (0.09 * math.cos(a), 0.09 * math.sin(a), zc - 0.065); k_.rotation_euler = (0, 0, a)
    return p

def curtain(p, w, h, sheer=True, folds=None, open_frac=0.0, z0=0.03, rod=True):
    """Wave-pleat curtain panel spanning width w (local X), hanging at y=0."""
    M = P()
    m = mat('sheer', (0.95, 0.93, 0.89), 0.9, transmission=0.55, sheen=0.3) if sheer else mat('drape_linen', tex='rough_linen', desat=True, tint=(1.0, 0.95, 0.86), scale=0.3, nor=0.6, rough=0.95, sheen=0.4)
    import bmesh
    me = bpy.data.meshes.new('curtain'); bm = bmesh.new()
    nx = max(8, int(w / 0.03)); nz = 2
    folds = folds or max(3, int(w / 0.13))
    amp = 0.045
    verts = []
    for i in range(nx + 1):
        x = -w / 2 + w * i / nx
        y = amp * math.sin(2 * math.pi * folds * i / nx)
        col = [bm.verts.new((x, y, z0 + h * k / nz)) for k in range(nz + 1)]
        verts.append(col)
    for i in range(nx):
        for k in range(nz):
            bm.faces.new((verts[i][k], verts[i + 1][k], verts[i + 1][k + 1], verts[i][k + 1]))
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('curtain', me); link(ob); ob.parent = p
    ob.data.materials.append(m)
    for pl in ob.data.polygons: pl.use_smooth = True
    so = ob.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.003
    if rod:
        C(p, 'rod', 0.012, w + 0.1, 0, 0, z0 + h + 0.03, M['brass'], rot=(0, math.radians(90), 0)).location = (0, 0, z0 + h + 0.03)
    return ob

def rug(p, w, d, m=None, border=None):
    M = P(); m = m or M['rug']
    B(p, 'rug', -w / 2, w / 2, -d / 2, d / 2, 0.012, 0.026, m, 0.004, 2)
    if border:
        for (a0, a1, b0, b1) in [(-w / 2, w / 2, -d / 2, -d / 2 + 0.08), (-w / 2, w / 2, d / 2 - 0.08, d / 2), (-w / 2, -w / 2 + 0.08, -d / 2, d / 2), (w / 2 - 0.08, w / 2, -d / 2, d / 2)]:
            B(p, 'rug_b', a0, a1, b0, b1, 0.012, 0.0265, border)
    return p

def wall_mouldings(p, w, h, z0=0.12, panels=None, m=None, depth=0.012, gap=0.10, cols=None):
    """Picture-frame mouldings on a wall: frame rectangles in the XZ plane at y=0 (wall face), protruding -Y."""
    M = P(); m = m or M['trim']
    cols = cols or max(1, round(w / 0.9))
    pw = (w - gap * (cols + 1)) / cols
    rows = [(z0 + 0.12, z0 + 0.12 + 0.62), (z0 + 0.12 + 0.62 + gap + 0.03, z0 + h - 0.12)] if h > 1.6 else [(z0 + 0.1, z0 + h - 0.1)]
    t = 0.022
    for c in range(cols):
        a0 = -w / 2 + gap + c * (pw + gap); a1 = a0 + pw
        for (b0, b1) in rows:
            for (x0, x1, zz0, zz1) in [(a0, a1, b0, b0 + t), (a0, a1, b1 - t, b1), (a0, a0 + t, b0, b1), (a1 - t, a1, b0, b1)]:
                B(p, 'mould', x0, x1, -depth, 0, zz0, zz1, m, 0.006, 2)
    # dado rail
    if h > 1.6:
        B(p, 'dado', -w / 2, w / 2, -depth - 0.006, 0, z0 + 0.12 + 0.62 + gap / 2, z0 + 0.12 + 0.62 + gap / 2 + 0.03, m, 0.008, 2)

def sconce(p, on=0.0):
    M = P()
    B(p, 'sc_plate', -0.05, 0.05, -0.012, 0, -0.08, 0.08, M['brass'], 0.004, 2)
    C(p, 'sc_arm', 0.008, 0.14, 0, -0.07, 0, M['brass'], rot=(math.radians(90), 0, 0)).location = (0, -0.07, 0)
    sh = mat('shade_linen_on' if on else 'shade_linen', (0.95, 0.90, 0.80), 0.9, emit=(1.0, 0.75, 0.45), emit_strength=on * 6)
    C(p, 'sc_shade', 0.08, 0.14, 0, -0.15, -0.02, sh, r2=0.06, verts=32)
    if on:
        light_point('sc_bulb', (0, -0.15, 0.05), energy=12 * on, radius=0.03).parent = p
    return p

def cascade_chandelier(p, top_z, bottom_z, spread=(0.55, 1.6), n=19, on=1.0, seed=3):
    """Cluster of hand-blown glass globes on brass rods dropping through the void."""
    M = P(); random.seed(seed)
    globe = glass_mat('globe_glass', color=(1.0, 0.98, 0.95), rough=0.08)
    bulb = emit_mat('bulb_warm', (1.0, 0.72, 0.42), 30 * on)
    B(p, 'canopy', -spread[0] / 2 - 0.05, spread[0] / 2 + 0.05, -spread[1] / 2 - 0.05, spread[1] / 2 + 0.05, top_z - 0.04, top_z, M['brass'])
    for i in range(n):
        x = random.uniform(-spread[0] / 2, spread[0] / 2); y = -spread[1] / 2 + spread[1] * (i + random.random()) / n
        z = random.uniform(bottom_z, bottom_z + (top_z - bottom_z) * 0.55)
        r = random.uniform(0.07, 0.11)
        C(p, 'cord', 0.004, top_z - z - r, x, y, z + r, M['brass'], verts=8)
        sphere('globe', r, (x, y, z), globe, parent=p, seg=24)
        sphere('bulbg', 0.018, (x, y, z), bulb, parent=p, seg=10)
        if on and i % 3 == 0:
            light_point('chand_pt', (x, y, z - 0.02), energy=18 * on, radius=0.05).parent = p
    return p

def downlight(loc, energy=40, angle=70, on=True):
    if not on: return
    s = light_spot('dl', loc, energy=energy, angle=angle, blend=0.7, radius=0.03)
    o = cyl('dl_trim', 0.045, 0.005, (loc[0], loc[1], loc[2] + 0.002), emit_mat('dl_face', (1.0, 0.85, 0.65), 8))
    return s

def pooja_unit(p, w=1.05, d=0.40, h=2.40, on=0.6):
    """Wall-mounted mandir: ivory lacquer frame, backlit arched jaali panel, floating platform, brass diyas."""
    M = P(); body = M['cab_ivory']
    y0, y1 = -d / 2, d / 2
    # frame
    B(p, 'pj_side', -w / 2, -w / 2 + 0.06, y0, y1, 0.45, h, body, 0.004, 2)
    B(p, 'pj_side2', w / 2 - 0.06, w / 2, y0, y1, 0.45, h, body, 0.004, 2)
    B(p, 'pj_top', -w / 2 + 0.061, w / 2 - 0.061, y0, y1, h - 0.12, h, body, 0.004, 2)
    B(p, 'pj_crown', -w / 2 - 0.03, w / 2 + 0.03, y0 - 0.03, y1, h + 0.001, h + 0.03, M['brass'])
    # storage base down to the floor (round 7): a row of 3 drawers (diyas, agarbatti, matches, cloth) over
    # 2 shutters (pooja thalis, kalash, festival items), recessed toe kick
    B(p, 'pj_toe', -w / 2 + 0.03, w / 2 - 0.03, y0 + 0.05, y1, 0.0, 0.08, mat('plinth_dark', (0.25, 0.22, 0.19), 0.6))
    B(p, 'pj_sideL', -w / 2, -w / 2 + 0.06, y0, y1, 0.0, 0.45, body, 0.004, 2)
    B(p, 'pj_sideR', w / 2 - 0.06, w / 2, y0, y1, 0.0, 0.45, body, 0.004, 2)
    B(p, 'pj_base', -w / 2 + 0.061, w / 2 - 0.061, y0 + 0.02, y1, 0.08, 0.90, body, 0.004, 2)
    nd = 3; dw = (w - 0.004) / nd
    for k in range(nd):
        a = -w / 2 + 0.002 + k * dw
        shaker_door(p, a + 0.002, a + dw - 0.002, 0.66, 0.895, y0, body, handle=False)
        C(p, 'pj_knob', 0.014, 0.02, a + dw / 2, y0 - 0.02, 0.78, M['brass'], rot=(math.radians(90), 0, 0))
    for k in range(2):
        a = -w / 2 + 0.002 + k * (w - 0.004) / 2
        shaker_door(p, a + 0.002, a + (w - 0.004) / 2 - 0.002, 0.085, 0.655, y0, body, handle=False)
        C(p, 'pj_knob', 0.014, 0.02, a + ((w - 0.004) / 2 - 0.06 if k == 0 else 0.06), y0 - 0.02, 0.56, M['brass'], rot=(math.radians(90), 0, 0))
    B(p, 'pj_platform', -w / 2 + 0.06, w / 2 - 0.06, y0 + 0.02, y1, 0.90, 0.95, M['walnut'])
    # back panel with arch jaali (simulated: backlit panel + arch frame)
    glow = emit_mat('pooja_glow', (1.0, 0.80, 0.52), 3.0 * on + 0.3)
    B(p, 'pj_back', -w / 2 + 0.06, w / 2 - 0.06, y1 - 0.02, y1, 0.95, h - 0.12, glow)
    # jaali lattice
    jm = M['cab_ivory']
    nx, nz = 8, 16
    for i in range(nx + 1):
        x = -w / 2 + 0.06 + (w - 0.12) * i / nx
        B(p, 'jl_v', x - 0.006, x + 0.006, y1 - 0.05, y1 - 0.02, 0.95, h - 0.12, jm)
    for k in range(nz + 1):
        z = 0.95 + (h - 1.07) * k / nz
        B(p, 'jl_h', -w / 2 + 0.06, w / 2 - 0.06, y1 - 0.05, y1 - 0.02, z - 0.006, z + 0.006, jm)
    # arch frame (two quarter blocks approximated by stacked boxes)
    for k in range(10):
        t = k / 9; ang = t * math.pi / 2
        xo = (w / 2 - 0.06) * (1 - math.cos(ang)) * 0.55
        zt = h - 0.12 - (1 - math.sin(ang)) * 0.35
        B(p, 'arch_l', -w / 2 + 0.06, -w / 2 + 0.06 + xo, y1 - 0.08, y1 - 0.04, zt - 0.04, h - 0.12, body)
        B(p, 'arch_r', w / 2 - 0.06 - xo, w / 2 - 0.06, y1 - 0.08, y1 - 0.04, zt - 0.04, h - 0.12, body)
    # bells
    for x in (-w / 2 + 0.18, w / 2 - 0.18):
        C(p, 'bell_chain', 0.003, 0.45, x, 0, h - 0.57, M['brass'], verts=6)
        C(p, 'bell', 0.035, 0.07, x, 0, h - 0.64, M['brass'], r2=0.012)
    if on:
        light_point('pooja_pt', (0, 0, 1.35), energy=10 * on, radius=0.05).parent = p
    return p

def plant(p, aid='potted_plant_02', h=1.0):
    import_model(aid, (0, 0, 0), 0, parent=p, target_h=h)
    return p

def books(p, w=0.4):
    import_model('book_encyclopedia_set_01', (0, 0, 0), 0, parent=p, target_w=w)
    return p

# ---------------------------------------------------------------- round 4: dressing + bathroom heating
def dressing_table(p, w, d, body=None, top=None, mirror_w=None, mirror_h=1.05, stool=True, lit=True):
    """Wall-hung dressing table: floating drawer band (top at 0.76 m), backlit mirror above, stool tucked under.
    Back against the wall at +Y, front -Y."""
    M = P(); body = body or M['oak']; top = top or M['quartz']
    y0, y1 = -d / 2, d / 2
    B(p, 'dt_body', -w / 2, w / 2, y0 + 0.01, y1, 0.58, 0.74, body, 0.004, 2)
    B(p, 'dt_top', -w / 2 - 0.005, w / 2 + 0.005, y0, y1, 0.74, 0.765, top, 0.003, 2)
    n = max(2, round(w / 0.45)); dw = w / n
    for i in range(n):
        a = -w / 2 + i * dw
        B(p, 'dt_drawer', a + 0.004, a + dw - 0.004, y0, y0 + 0.012, 0.595, 0.725, body, 0.003, 2)
        B(p, 'dt_pull', a + dw / 2 - 0.06, a + dw / 2 + 0.06, y0 - 0.012, y0, 0.70, 0.71, M['brass'])
    mw_ = mirror_w or min(w * 0.75, 0.95)
    mir = mat('mirror', (0.9, 0.9, 0.9), 0.02, metal=1.0)
    z0 = 0.92
    if lit:
        B(p, 'dt_glow', -mw_ / 2 - 0.02, mw_ / 2 + 0.02, y1 - 0.02, y1 - 0.01, z0 - 0.02, z0 + mirror_h + 0.02, emit_mat('led_warm', (1.0, 0.78, 0.5), 25))
    B(p, 'dt_mirror_back', -mw_ / 2, mw_ / 2, y1 - 0.045, y1 - 0.02, z0, z0 + mirror_h, body, 0.006, 2)
    B(p, 'dt_mirror', -mw_ / 2 + 0.01, mw_ / 2 - 0.01, y1 - 0.05, y1 - 0.044, z0 + 0.01, z0 + mirror_h - 0.01, mir)
    if stool:
        sp = bpy.data.objects.new('dt_stool', None); link(sp); sp.parent = p
        sp.location = (0, y0 + 0.12, 0)
        pouf(sp, r=0.2, h=0.44, fab=M['camel'])
    return p

def geyser(p, length=0.52, r=0.17, z=2.28, y=-0.17, horizontal=True):
    """Storage water heater (white, horizontal) on the wall above the WC."""
    M = P(); wht = M['white']
    o = C(p, 'geyser', r, length, 0, 0, 0, wht, verts=40, rot=(0, math.radians(90), 0)); o.location = (0, y, z)
    for s in (-1, 1):
        e = C(p, 'geyser_cap', r * 0.98, 0.02, 0, 0, 0, mat('geyser_cap', (0.55, 0.55, 0.56), 0.4), verts=40, rot=(0, math.radians(90), 0))
        e.location = (s * (length / 2 + 0.01), y, z)
    B(p, 'geyser_bracket', -0.18, 0.18, y + r * 0.6, 0.0, z - 0.06, z + 0.06, M['brass_brushed'])
    B(p, 'geyser_led', -0.03, 0.03, y - r - 0.004, y - r + 0.004, z - 0.02, z + 0.02, emit_mat('geyser_led', (0.3, 0.6, 1.0), 6))
    return p

def bath_heater(p, w=0.30, h=0.44, d=0.10):
    """Wall-mounted splash-proof (IPX4) ceramic fan heater, upright; front -Y."""
    M = P(); grey = mat('heater_grey', (0.30, 0.30, 0.31), 0.5)
    B(p, 'heater', -w / 2, w / 2, -d, 0, 0, h, M['white'], 0.025, 3)
    for k in range(6):
        zz = 0.08 + k * 0.035
        B(p, 'heater_slot', -w / 2 + 0.05, w / 2 - 0.05, -d - 0.004, -d + 0.002, zz, zz + 0.014, grey)
    B(p, 'heater_dial', -0.03, 0.03, -d - 0.006, -d, h - 0.09, h - 0.05, grey, 0.01, 2)
    return p

def window_seat(p, w, d, body=None, cushion=None, h=0.42, pillows=None, drawers=2):
    """Built-in window seat under a low-sill window: ply box with deep drawers, a thick seat cushion,
    back cushions leaning on the window reveal. Local -Y = front (room side), +Y = window wall."""
    M = P(); body = body or M['oak']; cushion = cushion or M['linen']
    x0, x1, y0, y1 = -w / 2, w / 2, -d / 2, d / 2
    B(p, 'ws_plinth', x0 + 0.02, x1 - 0.02, y0 + 0.06, y1, 0.0, 0.08, mat('plinth_dark', (0.25, 0.22, 0.19), 0.6), 0.003, 1)
    B(p, 'ws_box', x0, x1, y0, y1, 0.08, h, body, 0.004, 2)
    for k in range(drawers):
        a = x0 + k * w / drawers + 0.006; b = x0 + (k + 1) * w / drawers - 0.006
        B(p, 'ws_drawer', a, b, y0 - 0.012, y0, 0.10, h - 0.02, body, 0.004, 2)
        B(p, 'ws_pull', (a + b) / 2 - 0.09, (a + b) / 2 + 0.09, y0 - 0.03, y0 - 0.012, h - 0.09, h - 0.075, M['brass'], 0.002, 1)
    B(p, 'ws_cushion', x0 + 0.01, x1 - 0.01, y0 + 0.01, y1 - 0.01, h, h + 0.09, cushion, 0.035, 5)
    pillows = pillows or [M['sage'], M['camel'], M['sage']]
    n = len(pillows)
    for i, pm in enumerate(pillows):
        cx = x0 + w * (i + 0.5) / n
        o = B(p, 'ws_pillow', cx - 0.21, cx + 0.21, y1 - 0.16, y1 - 0.02, h + 0.09, h + 0.50, pm, 0.06, 6)
        o.rotation_euler = (math.radians(-10), 0, 0)
    return p

def wardrobe_dresser(p, w, d=0.60, h=2.85, body=None, door_w=0.50, loft=0.55, niche_w=0.85, niche_at='center'):
    """Wardrobe run with a built-in dressing bay: floating drawer band + stone top at 0.76 m, full-width mirror with
    LED surround, a closed cabinet above the bay, and a stool that tucks under. Front at -Y."""
    M = P(); body = body or M['cab_ivory']
    y0, y1 = -d / 2, d / 2
    if niche_at == 'center':
        nx0 = -niche_w / 2
        sides = [(-w / 2, nx0), (niche_w / 2, w / 2)]
    elif niche_at == 'left':
        nx0 = -w / 2
        sides = [(-w / 2 + niche_w, w / 2)]
    else:
        nx0 = w / 2 - niche_w
        sides = [(-w / 2, w / 2 - niche_w)]
    nx1 = nx0 + niche_w
    for (a, b) in sides:                       # ordinary wardrobe sections either side
        sp = bpy.data.objects.new('wd_part', None); link(sp); sp.parent = p; sp.location = ((a + b) / 2, 0, 0)
        wardrobe(sp, b - a, d, h, body=body, door_w=door_w, loft=loft)
    split = h - loft if loft > 0.05 else h
    ztop = 1.98                                # underside of the cabinet above the bay
    B(p, 'dz_back', nx0, nx1, y1 - 0.02, y1, 0.0, h, body)
    for x in (nx0, nx1 - 0.018):
        B(p, 'dz_side', x, x + 0.018, y0 + 0.02, y1, 0.0, h, body)
    B(p, 'dz_ceiling', nx0, nx1, y0 + 0.02, y1, ztop, ztop + 0.02, body)
    shaker_door(p, nx0 + 0.02, nx1 - 0.02, ztop + 0.03, split - 0.004, y0, body, handle=False)
    if loft > 0.05: shaker_door(p, nx0 + 0.02, nx1 - 0.02, split + 0.004, h - 0.01, y0, body, handle=False)
    # drawer band + top (shallower than the wardrobe so it reads as a dressing counter)
    dy = y0 + 0.12
    B(p, 'dz_body', nx0 + 0.018, nx1 - 0.018, dy, y1 - 0.02, 0.58, 0.74, body, 0.004, 2)
    B(p, 'dz_top', nx0 + 0.018, nx1 - 0.018, dy - 0.01, y1 - 0.02, 0.74, 0.765, M['quartz'], 0.003, 2)
    for k in range(2):
        a = nx0 + 0.02 + k * (niche_w - 0.04) / 2; b = a + (niche_w - 0.04) / 2
        B(p, 'dz_drawer', a + 0.004, b - 0.004, dy - 0.012, dy, 0.595, 0.725, body, 0.003, 2)
        B(p, 'dz_pull', (a + b) / 2 - 0.06, (a + b) / 2 + 0.06, dy - 0.024, dy - 0.012, 0.70, 0.71, M['brass'])
    mir = mat('mirror', (0.9, 0.9, 0.9), 0.02, metal=1.0)
    B(p, 'dz_mirror', nx0 + 0.05, nx1 - 0.05, y1 - 0.03, y1 - 0.02, 0.80, ztop - 0.08, mir)
    B(p, 'dz_glow', nx0 + 0.03, nx1 - 0.03, y1 - 0.019, y1 - 0.015, 0.79, ztop - 0.07, emit_mat('led_warm', (1.0, 0.78, 0.5), 18))
    B(p, 'dz_strip', nx0 + 0.03, nx1 - 0.03, y0 + 0.06, y0 + 0.08, ztop - 0.012, ztop - 0.004, emit_mat('led_warm', (1.0, 0.78, 0.5), 25))
    sp = bpy.data.objects.new('dz_stool', None); link(sp); sp.parent = p
    sp.location = ((nx0 + nx1) / 2, y0 + 0.05, 0)
    pouf(sp, r=0.18, h=0.44, fab=M['camel'])
    return p

# ---------------------------------------------------------------- round 8: realistic sanitaryware + fittings
import bmesh as _bm

def tube(p, name, pts, r, m, seg=14, caps=True):
    """Round pipe swept along a polyline of local points (smooth-shaded). Used for spouts, hoses, rails."""
    pts = [Vector(q) for q in pts]
    me = bpy.data.meshes.new(name); bm = _bm.new(); rings = []
    prev_n = None
    for i, c in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if prev_n is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            n = t.cross(ref).normalized()
        else:
            n = (prev_n - t * prev_n.dot(t)).normalized()       # parallel transport: no twisting
        b = t.cross(n).normalized(); prev_n = n
        rings.append([bm.verts.new(c + r * (math.cos(2 * math.pi * k / seg) * n + math.sin(2 * math.pi * k / seg) * b)) for k in range(seg)])
    for a, b2 in zip(rings[:-1], rings[1:]):
        for k in range(seg):
            bm.faces.new([a[k], a[(k + 1) % seg], b2[(k + 1) % seg], b2[k]])
    if caps:
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    _bm.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); link(ob); ob.parent = p
    ob.data.materials.append(m)
    for f in ob.data.polygons: f.use_smooth = True
    return ob

def arc(c, r, a0, a1, n=12, plane='yz'):
    """Points on a circular arc (local), angles in degrees, in the y-z plane (x fixed) or x-y plane."""
    out = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        if plane == 'yz': out.append((c[0], c[1] + r * math.cos(a), c[2] + r * math.sin(a)))
        else: out.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2]))
    return out

def lathe(p, name, profile, m, loc=(0, 0, 0), sx=1.0, sy=1.0, seg=48):
    """Surface of revolution from a (radius, z) profile chain, optionally squashed into an oval."""
    me = bpy.data.meshes.new(name); bm = _bm.new()
    vs = [bm.verts.new((r_, 0, z_)) for (r_, z_) in profile]
    es = [bm.edges.new((a, b)) for a, b in zip(vs[:-1], vs[1:])]
    _bm.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=seg, use_duplicate=False)
    _bm.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for v in bm.verts: v.co.x *= sx; v.co.y *= sy
    _bm.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.location = loc; link(ob); ob.parent = p
    ob.data.materials.append(m)
    for f in ob.data.polygons: f.use_smooth = True
    return ob

def tapered_block(p, name, xb, xf, y0, y1, zb, zf, z1, m, bevel=0.05, seg=6):
    """Box whose back (y1) is xb wide and bottom zb, front (y0) xf wide and bottom zf; top at z1. Rounded."""
    me = bpy.data.meshes.new(name); bm = _bm.new()
    V = [bm.verts.new(q) for q in [(-xf, y0, zf), (xf, y0, zf), (xb, y1, zb), (-xb, y1, zb),
                                     (-xf, y0, z1), (xf, y0, z1), (xb, y1, z1), (-xb, y1, z1)]]
    for f in [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]:
        bm.faces.new([V[i] for i in f])
    _bm.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); link(ob); ob.parent = p
    bv = ob.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = seg; bv.limit_method = 'NONE'
    ob.data.materials.append(m)
    for f in ob.data.polygons: f.use_smooth = True
    return ob

def CHROME():
    return mat('chrome', (0.80, 0.80, 0.80), 0.06, metal=1.0)

def basin_mixer(p, x, y, z, tall=False, m=None):
    """Single-lever basin mixer: round body on a base collar, curved spout with aerator, side lever. Spout faces -Y."""
    M = P(); m = m or M['brass']
    hb = 0.24 if tall else 0.13
    C(p, 'bm_collar', 0.030, 0.012, x, y, z, m, verts=32)
    C(p, 'bm_body', 0.022, hb, x, y, z + 0.012, m, verts=32)
    C(p, 'bm_cap', 0.022, 0.012, x, y, z + 0.012 + hb, m, r2=0.016, verts=32)
    zt = z + 0.012 + hb - 0.03
    pts = [(x, y, zt), (x, y - 0.05, zt + 0.006)] + arc((x, y - 0.10, zt - 0.03), 0.04, 80, -10, 6)[1:]
    pts = [(x, y, zt), (x, y - 0.06, zt + 0.004), (x, y - 0.10, zt), (x, y - 0.125, zt - 0.015), (x, y - 0.135, zt - 0.035)]
    tube(p, 'bm_spout', pts, 0.011, m, seg=16)
    C(p, 'bm_aer', 0.012, 0.012, x, y - 0.135, zt - 0.05, mat('aerator', (0.15, 0.15, 0.15), 0.4, metal=0.5), verts=16)
    # lever on the right side, tilted up
    o = C(p, 'bm_hub', 0.014, 0.03, 0, 0, 0, m, verts=16, rot=(0, math.radians(90), 0)); o.location = (x + 0.032, y, z + 0.012 + hb - 0.05)
    tube(p, 'bm_lever', [(x + 0.045, y, z + hb - 0.04), (x + 0.07, y + 0.01, z + hb - 0.02), (x + 0.10, y + 0.03, z + hb - 0.005)], 0.006, m, seg=10)
    return p

def kitchen_mixer(p, x, y, z, m=None):
    """Tall gooseneck kitchen mixer with a pull-down head. Spout faces -Y."""
    M = P(); m = m or M['brass']
    C(p, 'km_base', 0.032, 0.015, x, y, z, m, verts=32)
    C(p, 'km_body', 0.024, 0.20, x, y, z + 0.015, m, verts=32)
    zt = z + 0.215
    pts = [(x, y, zt)] + [(x, y - 0.11 + 0.11 * math.cos(math.radians(a)), zt + 0.11 * math.sin(math.radians(a))) for a in range(10, 181, 10)]
    pts += [(x, y - 0.22, zt - 0.04)]
    tube(p, 'km_neck', pts, 0.014, m, seg=16)
    C(p, 'km_head', 0.017, 0.09, x, y - 0.22, zt - 0.13, m, r2=0.019, verts=24)
    C(p, 'km_spray', 0.016, 0.005, x, y - 0.22, zt - 0.135, mat('aerator', (0.15, 0.15, 0.15), 0.4, metal=0.5), verts=24)
    tube(p, 'km_lever', [(x + 0.025, y, z + 0.17), (x + 0.06, y + 0.01, z + 0.19), (x + 0.085, y + 0.03, z + 0.205)], 0.007, m, seg=10)
    return p

def vessel_basin(p, x, y, z, w=0.50, d=0.38, h=0.13, m=None):
    """Thin-rim countertop basin (oval), flat foot, inner bowl and a pop-up waste."""
    M = P(); m = m or M['porcelain']
    R = w / 2
    prof = [(0.0, 0.0), (R * 0.62, 0.0), (R * 0.80, 0.012), (R * 0.93, h * 0.40), (R * 0.99, h * 0.82), (R, h),
            (R - 0.008, h), (R * 0.95, h * 0.80), (R * 0.86, h * 0.40), (R * 0.62, 0.022), (0.0, 0.016)]
    lathe(p, 'vb_bowl', prof, m, loc=(x, y, z), sy=d / w)
    C(p, 'vb_waste', 0.022, 0.006, x, y, z + 0.016, M['brass'], verts=24)
    return p

def wc_wallhung(p, y_wall=-0.05, m=None):
    """Rimless wall-hung WC: rounded tapered bowl, soft-close seat and closed lid with a visible shadow gap."""
    M = P(); m = m or M['porcelain']
    y1 = y_wall; y0 = y_wall - 0.53
    tapered_block(p, 'wc_body', 0.185, 0.14, y0, y1, 0.20, 0.27, 0.39, m, bevel=0.085, seg=8)
    tapered_block(p, 'wc_seat', 0.180, 0.145, y0 - 0.005, y1 - 0.06, 0.392, 0.392, 0.412, mat('wc_seat', (0.93, 0.93, 0.91), 0.15, coat=0.4), bevel=0.012, seg=3)
    tapered_block(p, 'wc_lid', 0.176, 0.140, y0 + 0.002, y1 - 0.065, 0.414, 0.414, 0.432, mat('wc_seat', (0.93, 0.93, 0.91), 0.15, coat=0.4), bevel=0.014, seg=4)
    for xs in (-0.11, 0.11):
        C(p, 'wc_hinge', 0.012, 0.035, xs, y1 - 0.045, 0.405, CHROME(), verts=16, rot=(0, math.radians(90), 0)).location = (xs, y1 - 0.045, 0.418)
    return p

def health_faucet(p, x, y, z, m=None):
    """Hand-held bidet spray (standard in Indian toilets): angle valve, braided hose, wall holder, spray head."""
    M = P(); m = m or CHROME()
    C(p, 'hf_valve', 0.022, 0.04, x, y, z, m, verts=20, rot=(math.radians(90), 0, 0)).location = (x, y - 0.02, z)
    C(p, 'hf_knob', 0.016, 0.02, x, y - 0.045, z + 0.025, m, verts=16)
    B(p, 'hf_holder', x - 0.02, x + 0.02, y - 0.05, y, z + 0.16, z + 0.20, m, 0.004, 2)
    o = C(p, 'hf_head', 0.017, 0.13, x, y - 0.06, z + 0.17, m, r2=0.012, verts=20); o.location = (x, y - 0.065, z + 0.235)
    C(p, 'hf_nozzle', 0.02, 0.05, x, y - 0.065, z + 0.30, m, r2=0.017, verts=20, rot=(math.radians(-70), 0, 0)).location = (x, y - 0.09, z + 0.31)
    hose = [(x, y - 0.045, z)] + [(x + 0.06 * math.sin(math.radians(a)), y - 0.06, z - 0.22 * math.sin(math.radians(a / 2))) for a in range(20, 361, 20)] + [(x, y - 0.065, z + 0.165)]
    tube(p, 'hf_hose', hose, 0.006, mat('hose_steel', (0.62, 0.62, 0.62), 0.35, metal=1.0), seg=8, caps=False)
    return p

def shower_set(p, m=None, rail=True, xr=0.30):
    """Wall-mounted single-lever shower mixer + diverter, hand shower on a 70 cm slide rail with hose.
    Local origin on the wall surface, front -Y."""
    M = P(); m = m or M['brass']
    C(p, 'sm_plate', 0.075, 0.008, 0, -0.004, 0.0, m, verts=48, rot=(math.radians(90), 0, 0)).location = (0, -0.004, 1.00)
    C(p, 'sm_body', 0.028, 0.05, 0, -0.03, 0.0, m, verts=32, rot=(math.radians(90), 0, 0)).location = (0, -0.03, 1.00)
    tube(p, 'sm_lever', [(0, -0.05, 1.00), (0, -0.085, 1.015), (0, -0.10, 1.04), (0, -0.105, 1.09)], 0.008, m, seg=10)
    C(p, 'sm_div', 0.012, 0.03, 0, -0.02, 0.0, m, verts=16, rot=(math.radians(90), 0, 0)).location = (0, -0.02, 0.93)
    if rail:
        C(p, 'sr_bar', 0.011, 0.72, xr, -0.045, 1.02, m, verts=16)
        for zz in (1.04, 1.72):
            o = C(p, 'sr_brk', 0.014, 0.045, xr, -0.022, 0.0, m, verts=16, rot=(math.radians(90), 0, 0)); o.location = (xr, -0.022, zz)
        B(p, 'sr_slider', xr - 0.025, xr + 0.025, -0.07, -0.035, 1.50, 1.56, m, 0.006, 2)
        o = C(p, 'sr_handle', 0.016, 0.20, xr, -0.085, 1.30, m, r2=0.013, verts=20); o.location = (xr, -0.085, 1.48)
        o = C(p, 'sr_head', 0.052, 0.025, 0, 0, 0, m, verts=40, rot=(math.radians(-60), 0, 0)); o.location = (xr, -0.10, 1.60)
        C(p, 'sr_face', 0.046, 0.003, 0, 0, 0, mat('spray_face', (0.12, 0.12, 0.12), 0.4), verts=40, rot=(math.radians(-60), 0, 0)).location = (xr, -0.112, 1.607)
        hose = [(0.0, -0.03, 0.93)] + [(0.05 + (xr - 0.05) * k / 10, -0.05 - 0.01 * math.sin(k / 3), 0.93 - 0.42 * math.sin(math.pi * k / 10)) for k in range(1, 10)] + [(xr, -0.085, 1.37)]
        tube(p, 'sr_hose', hose, 0.007, mat('hose_steel', (0.62, 0.62, 0.62), 0.35, metal=1.0), seg=8, caps=False)
    return p

def towel_mat(name, col):
    """Terry towel: matt, soft sheen, fine pile bump."""
    m = mat(name, col, 0.95, bump_noise=0.6)
    try:
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Sheen Weight'].default_value = 0.6; b.inputs['Sheen Roughness'].default_value = 0.5
    except Exception:
        pass
    return m

def towel_hooks(p, towel_col=(0.86, 0.83, 0.77), m=None, n_hooks=3, on_glass=False, scheme='x'):
    """Round 9: hanging set INSIDE the shower enclosure, on the wall (or the fixed glass panel) opposite the shower:
    62 cm towel rail at 1.2 m with a bath towel draped over it, and 3 clothes hooks at 1.65 m (one with a hand towel).
    On glass the rail and hooks are through-bolted (holes drilled before the glass is toughened). Origin on the
    wall / glass surface, front -Y."""
    M = P(); m = m or M['brass']
    tm = towel_mat('towel9_' + scheme, towel_col)
    hem = towel_mat('towel9_hem_' + scheme, tuple(c * 0.62 for c in towel_col))
    hw = 0.27 if on_glass else 0.31
    for e in (-hw, hw):
        o = C(p, 'th_post', 0.012, 0.07, e, -0.035, 0.0, m, verts=16, rot=(math.radians(90), 0, 0)); o.location = (e, -0.035, 1.22)
        C(p, 'th_rose', 0.022, 0.008, e, 0, 0.0, m, verts=20, rot=(math.radians(90), 0, 0)).location = (e, -0.004, 1.22)
        if on_glass:   # back nut on the outside of the glass
            C(p, 'th_nut', 0.02, 0.012, e, 0, 0.0, m, verts=20, rot=(math.radians(90), 0, 0)).location = (e, 0.018, 1.22)
    tube(p, 'th_bar', [(-hw - 0.01, -0.07, 1.22), (hw + 0.01, -0.07, 1.22)], 0.011, m, seg=16)
    # bath towel folded in three lengthwise and draped over the rail (front longer than the back)
    o = C(p, 'th_roll', 0.03, 2 * hw - 0.12, 0, 0, 0.0, tm, verts=20, rot=(0, math.radians(90), 0)); o.location = (0, -0.07, 1.225)
    B(p, 'th_front', -hw + 0.06, hw - 0.06, -0.1, -0.07, 0.66, 1.23, tm, 0.012, 3)
    B(p, 'th_back', -hw + 0.06, hw - 0.06, -0.07, -0.042, 0.84, 1.23, tm, 0.012, 3)
    B(p, 'th_hem', -hw + 0.059, hw - 0.059, -0.102, -0.072, 0.70, 0.725, hem, 0.004, 2)
    hs = 0.22 if on_glass else 0.24
    for k in range(n_hooks):
        x = -hs + k * hs
        C(p, 'th_hrose', 0.02, 0.012, x, -0.006, 0.0, m, verts=20, rot=(math.radians(90), 0, 0)).location = (x, -0.006, 1.65)
        tube(p, 'th_hook', [(x, -0.01, 1.65), (x, -0.05, 1.65), (x, -0.065, 1.665), (x, -0.065, 1.685)], 0.007, m, seg=10)
        if on_glass:
            C(p, 'th_hnut', 0.018, 0.012, x, 0, 0.0, m, verts=20, rot=(math.radians(90), 0, 0)).location = (x, 0.018, 1.65)
    # hand towel hanging by its loop from the first hook (the other two hooks are free for clothes)
    xr = -hs
    B(p, 'th_htowel', xr - 0.13, xr + 0.13, -0.09, -0.06, 1.20, 1.63, tm, 0.012, 3)
    B(p, 'th_hhem', xr - 0.131, xr + 0.131, -0.087, -0.066, 1.24, 1.26, hem, 0.004, 2)
    tube(p, 'th_loop', [(xr - 0.02, -0.07, 1.63), (xr, -0.068, 1.67), (xr + 0.02, -0.07, 1.63)], 0.004, tm, seg=6)
    return p

def niche2(p, w, h=0.62, depth=0.11, m_box=None, on=6):
    """Two-shelf tiled shower niche box (local origin at the wall surface, bottom at z 1.15, projecting to -Y):
    shampoo, conditioner, body wash, face wash on the lower shelf; soap dish + loofah on the upper one."""
    M = P(); z0 = 1.15
    box = m_box or M['quartz']
    back = mat('niche_shadow', (0.50, 0.46, 0.41), 0.4)
    B(p, 'n2_back', -w / 2, w / 2, -0.01, 0.0, z0, z0 + h, back)
    for xs in (-w / 2 - 0.03, w / 2):
        B(p, 'n2_side', xs, xs + 0.03, -depth, 0.0, z0 - 0.03, z0 + h + 0.03, box, 0.003, 2)
    B(p, 'n2_top', -w / 2 - 0.03, w / 2 + 0.03, -depth, 0.0, z0 + h, z0 + h + 0.03, box, 0.003, 2)
    for zz in (z0 - 0.03, z0 + 0.30):
        B(p, 'n2_shelf', -w / 2, w / 2, -depth - 0.012, 0.0, zz, zz + 0.03, M['quartz'], 0.003, 2)
    for (a, b, c, d) in [(-w / 2 - 0.035, w / 2 + 0.035, z0 + h + 0.03, z0 + h + 0.04)]:
        B(p, 'n2_trim', a, b, -depth - 0.005, 0.0, c, d, M['brass'], 0.0, 1)
    B(p, 'n2_led', -w / 2 + 0.03, w / 2 - 0.03, -depth + 0.01, -depth + 0.03, z0 + h - 0.008, z0 + h, emit_mat('led_strip', (1.0, 0.80, 0.55), on))
    cols = [(0.86, 0.84, 0.78), (0.52, 0.40, 0.30), (0.30, 0.36, 0.32), (0.80, 0.62, 0.50)]
    hs = [0.19, 0.19, 0.16, 0.13]
    n = len(cols); sp = (w - 0.06) / n
    for k in range(n):
        x = -w / 2 + 0.03 + sp * (k + 0.5)
        C(p, 'n2_bottle', 0.026, hs[k], x, -depth / 2, z0, mat('bottle_%d' % k, cols[k], 0.3, coat=0.3), verts=20)
        C(p, 'n2_pump', 0.008, 0.035, x, -depth / 2, z0 + hs[k], M['black'], verts=10)
    zs = z0 + 0.33
    B(p, 'n2_soapdish', -w / 2 + 0.04, -w / 2 + 0.16, -depth + 0.02, -0.02, zs, zs + 0.012, M['oak'], 0.003, 2)
    B(p, 'n2_soap', -w / 2 + 0.06, -w / 2 + 0.14, -depth + 0.03, -0.03, zs + 0.012, zs + 0.035, mat('soap_bar', (0.90, 0.84, 0.70), 0.4), 0.01, 3)
    sphere('n2_loofah', 0.05, (w / 2 - 0.09, -depth / 2, zs + 0.05), mat('loofah', (0.86, 0.72, 0.62), 0.95), parent=p, scale=(1.0, 0.8, 0.85))
    return p

def study_desk(p, w, d, on=0.35, h=2.85, zc=1.75):
    """Round 8 (MB1): clean wall-hung study desk. Oak top with a slim 2-drawer band, knee space below, open wall
    above (no fin, no shelf), overhead cabinets from 5'9" to the ceiling with an LED under-strip. Back +Y, front -Y."""
    M = P(); body = M['cab_ivory']; oak = M['oak']
    y0, y1 = -d / 2, d / 2
    led = emit_mat('led_warm', (1.0, 0.78, 0.5), 18)
    yc = y1 - 0.36
    B(p, 'sk_upper', -w / 2, w / 2, yc + 0.02, y1, zc, h - 0.01, body)
    n = max(2, round(w / 0.45)); dw = w / n
    for i in range(n):
        a = -w / 2 + i * dw
        shaker_door(p, a + 0.002, a + dw - 0.002, zc + 0.004, h - 0.012, yc, body, handle_side='right' if i % 2 else 'left', handle_v='bot')
    B(p, 'sk_upled', -w / 2 + 0.03, w / 2 - 0.03, yc + 0.05, yc + 0.07, zc - 0.006, zc - 0.002, led)
    dd = d - 0.06
    B(p, 'sk_top', -w / 2, w / 2, y1 - dd, y1, 0.735, 0.765, oak, 0.004, 2)
    B(p, 'sk_band', -w / 2 + 0.01, w / 2 - 0.01, y1 - dd + 0.02, y1, 0.62, 0.735, oak, 0.003, 2)
    for k in range(2):
        a = -w / 2 + 0.01 + k * (w - 0.02) / 2; b = a + (w - 0.02) / 2
        B(p, 'sk_dr', a + 0.004, b - 0.004, y1 - dd + 0.008, y1 - dd + 0.02, 0.625, 0.73, oak, 0.003, 2)
        B(p, 'sk_pull', (a + b) / 2 - 0.07, (a + b) / 2 + 0.07, y1 - dd - 0.004, y1 - dd + 0.008, 0.66, 0.67, M['brass'])
    return p
