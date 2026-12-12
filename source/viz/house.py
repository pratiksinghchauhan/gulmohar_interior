"""Gulmohar villa (mirrored unit, east-facing) — architecture + interior layout.
Plan coords in feet: u = south->north (0 = south interior face, 19.55 = north interior face),
v = rear(west)->front(east) (0 = rear interior face)."""
import bpy, math, json, random
from mathutils import Vector
from lib import *
import furn as F
if not FULL('mould'): F.wall_mouldings = lambda *a, **k: None   # budget version: no wall mouldings
if not FULL('sconce'): F.sconce = lambda *a, **k: None
if BUDGET:
    _ac = F.ac_unit   # only the two first-floor bedrooms get ACs now
    F.ac_unit = lambda p, *a, **k: _ac(p, *a, **k) if 4.0 < p.location.z < 7.0 else None

H = 3.048            # floor to floor
FOOT = []            # footprints for 2D plans
PLAN = dict(walls=[], windows=[], doors=[])

# ================================================================ helpers
def rects_minus(outer, holes):
    u0, u1, v0, v1 = outer
    us = sorted({u0, u1, *[c for h in holes for c in (h[0], h[1]) if u0 < c < u1]})
    vs = sorted({v0, v1, *[c for h in holes for c in (h[2], h[3]) if v0 < c < v1]})
    out = []
    for i in range(len(us) - 1):
        row = None
        for j in range(len(vs) - 1):
            cu, cv = (us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
            inside = any(h[0] <= cu <= h[1] and h[2] <= cv <= h[3] for h in holes)
            if not inside:
                if row and abs(row[3] - vs[j]) < 1e-6: row[3] = vs[j + 1]
                else:
                    if row: out.append(tuple(row))
                    row = [us[i], us[i + 1], vs[j], vs[j + 1]]
            else:
                if row: out.append(tuple(row)); row = None
        if row: out.append(tuple(row))
    return out

def wall(name, u0, u1, v0, v1, fl, ops=(), h=None, m=None, z_base=0.0):
    """Wall box with openings. ops: (a0, a1, zb_ft, zt_ft) along long axis (feet)."""
    PLAN['walls'].append(dict(name=name, u0=u0, u1=u1, v0=v0, v1=v1, fl=fl, ops=[list(o) for o in ops], h=h))
    M = F.P(); m = m or M['wall']
    z0 = FLOOR_Z[fl] + z_base; z1 = FLOOR_Z[fl] + (h if h is not None else H)
    along_u = (u1 - u0) >= (v1 - v0)
    a0w, a1w = (u0, u1) if along_u else (v0, v1)
    def seg(a, b, za, zb):
        if b - a < 1e-3 or zb - za < 1e-3: return
        if along_u: box_uv(name, a, b, v0, v1, za, zb, m)
        else: box_uv(name, u0, u1, a, b, za, zb, m)
    cur = a0w
    for (a, b, zb, zt) in sorted(ops):
        seg(cur, a, z0, z1)
        seg(a, b, z0, FLOOR_Z[fl] + zb * FT)
        seg(a, b, FLOOR_Z[fl] + zt * FT, z1)
        cur = b
    seg(cur, a1w, z0, z1)

def floor_finish(u0, u1, v0, v1, fl, m, t=0.012):
    z = FLOOR_Z[fl]
    return box_uv('floor', u0, u1, v0, v1, z, z + t, m)

def window(name, u0, u1, v0, v1, fl, sill_ft, head_ft, along='u', panes=2, sill_m=None, frame=None, seat=None):
    """Sliding aluminium window centred in wall thickness.
    seat (rear walls only): the frame moves to the OUTER face and the deep reveal becomes a built-in seat:
    solid-wood seat board on the sill, cushion + bolsters, a 4" nosing and nothing on the floor below."""
    PLAN['windows'].append(dict(name=name, u0=u0, u1=u1, v0=v0, v1=v1, fl=fl, along=along, sill=sill_ft, head=head_ft))
    M = F.P(); fr = frame or M['alu']; gl = M['glass']
    z0 = FLOOR_Z[fl] + sill_ft * FT; z1 = FLOOR_Z[fl] + head_ft * FT
    sill_m = sill_m or mat('sill_stone', (0.86, 0.83, 0.78), 0.25)
    t = 0.05
    if along == 'u':
        vc = (v0 + v1) / 2 * FT
        a0, a1 = u0 * FT, u1 * FT
        def BX(x0, x1, y0, y1, z0_, z1_, m_): bx(name, y0, y1, x0, x1, z0_, z1_, m_)
        if seat is not None and seat.get('bay'):
            # Round 8 (guest room): the seat sits IN the window, not in front of it. The window is pushed out into a
            # 15" box-bay (powder-coated aluminium cheeks, roof and soffit) so the 9" wall reveal + the bay give a
            # 24" deep seat at 18". Cantilevered solid-wood seat board, nothing below it, nothing on the room floor.
            bo = seat['bay'] * FT
            vo = v0 * FT - bo                        # outer face of the bay
            vc = vo + 0.045
            ins = v1 * FT
            body = seat.get('body') or M['oak']; cush = seat.get('cushion') or M['linen']
            clad = mat('bay_clad', (0.30, 0.28, 0.26), 0.45, metal=0.3)
            BX(a0 - 0.08, a0, vo - 0.02, v0 * FT, z0 - 0.16, z1 + 0.14, clad)              # bay side cheeks
            BX(a1, a1 + 0.08, vo - 0.02, v0 * FT, z0 - 0.16, z1 + 0.14, clad)
            BX(a0 - 0.10, a1 + 0.10, vo - 0.06, v0 * FT, z1, z1 + 0.14, clad)              # bay roof (drip edge)
            BX(a0 - 0.08, a1 + 0.08, vo - 0.02, v0 * FT, z0 - 0.16, z0 - 0.045, clad)      # bay soffit / seat bearer
            zs = z0 - 0.045
            BX(a0, a1, vc + 0.04, ins + 0.05, zs, z0, body)                                 # seat board, 2" nosing only
            BX(a0 + 0.015, a1 - 0.015, vc + 0.05, ins + 0.03, z0, z0 + 0.10, cush)         # 4" cushion, full depth
            for (x0_, x1_) in [(a0, a0 + 0.012), (a1 - 0.012, a1)]:                        # oak-lined reveals into the bay
                BX(x0_, x1_, vc + 0.04, ins, z0, z1, body)
            BX(a0, a1, vc + 0.04, ins, z1 - 0.012, z1, body)                               # lined head
            nb = max(2, round((a1 - a0) / 0.55)); bw = (a1 - a0 - 0.30) / nb
            pm = seat.get('pillows') or [M['sage'], M['camel']]
            for k in range(nb):
                x0_ = a0 + 0.15 + k * bw + 0.02; x1_ = x0_ + bw - 0.04
                o = bx(name + '_backc', -(x1_ - x0_) / 2, (x1_ - x0_) / 2, -0.07, 0.07, 0.0, 0.40, (M['linen'] if k % 2 == 0 else pm[k % len(pm)]), 0.05, 5)
                o.location = (vc + 0.16, (x0_ + x1_) / 2, z0 + 0.10 + 0.20)
                o.rotation_euler = (math.radians(-12), 0, math.radians(90))
            for (k, pmm) in enumerate(pm[:2]):
                xb = a0 + 0.10 if k == 0 else a1 - 0.10
                o = cyl(name + '_bolster', 0.09, 0.20, (0, 0, 0), pmm, verts=24)
                o.location = ((vc + ins) / 2 + 0.05, xb, z0 + 0.10 + 0.09); o.rotation_euler = (0, math.radians(90), 0)
            BX(a0 + 0.03, a1 - 0.03, ins - 0.06, ins - 0.02, z1 - 0.30, z1 - 0.012, mat('roman_blind', (0.86, 0.82, 0.74), 0.9))
            for k in range(3):
                BX(a0 + 0.03, a1 - 0.03, ins - 0.075, ins - 0.02, z1 - 0.30 + k * 0.09, z1 - 0.27 + k * 0.09, mat('roman_blind', (0.86, 0.82, 0.74), 0.9))
        elif seat is not None:
            # Built-in window seat (round 7): frame at the outer face, the 9" reveal PLUS a 12" bench inside the room
            # = a 21" deep seat at 18" height. Drawer base to the floor (no floating ledge), 4" cushion over the full
            # depth, back cushions against the glass, bolsters at the ends, Roman blind inside the reveal.
            vc = v0 * FT + 0.045                     # frame at the outer face
            ins = v1 * FT                            # inner wall face
            proj = seat.get('proj', 1.0) * FT        # bench depth inside the room
            front = ins + proj
            body = seat.get('body') or M['oak']; cush = seat.get('cushion') or M['linen']
            zs = z0 - 0.045                          # underside of the seat board
            zf = FLOOR_Z[fl]
            BX(a0, a1, v0 * FT - 0.03, vc - 0.03, z0 - 0.03, z0, sill_m)                    # outer drip sill
            BX(a0, a1, vc + 0.04, front + 0.02, zs, z0, body)                                # seat board, 3/4" nosing
            BX(a0 + 0.01, a1 - 0.01, ins, front - 0.02, zf, zf + 0.08, mat('plinth_dark', (0.25, 0.22, 0.19), 0.6))   # toe kick
            BX(a0, a1, ins, front - 0.06, zf + 0.08, zs, body)                                    # drawer base
            nd = max(2, round((a1 - a0) / 0.62)); dw = (a1 - a0) / nd
            for k in range(nd):
                x0_ = a0 + k * dw + 0.005; x1_ = x0_ + dw - 0.01
                BX(x0_, x1_, front - 0.06, front - 0.04, zf + 0.10, zs - 0.015, body)             # drawer fronts
                BX((x0_ + x1_) / 2 - 0.10, (x0_ + x1_) / 2 + 0.10, front - 0.04, front - 0.025, zs - 0.07, zs - 0.055, M['brass'])
            BX(a0 + 0.015, a1 - 0.015, vc + 0.05, front - 0.01, z0, z0 + 0.10, cush)         # 4" seat cushion
            for (x0_, x1_) in [(a0, a0 + 0.012), (a1 - 0.012, a1)]:                          # lined side reveals
                BX(x0_, x1_, vc + 0.04, ins, z0, z1, body)
            BX(a0, a1, vc + 0.04, ins, z1 - 0.012, z1, body)                                 # lined head
            # back cushions leaning on the glass
            nb = max(2, round((a1 - a0) / 0.55)); bw = (a1 - a0 - 0.30) / nb
            pm = seat.get('pillows') or [M['sage'], M['camel']]
            for k in range(nb):
                x0_ = a0 + 0.15 + k * bw + 0.02; x1_ = x0_ + bw - 0.04
                o = bx(name + '_backc', -(x1_ - x0_) / 2, (x1_ - x0_) / 2, -0.07, 0.07, 0.0, 0.40, (M['linen'] if k % 2 == 0 else pm[k % len(pm)]), 0.05, 5)
                o.location = (vc + 0.16, (x0_ + x1_) / 2, z0 + 0.10 + 0.20)
                o.rotation_euler = (math.radians(-12), 0, math.radians(90))
            for (k, pmm) in enumerate(pm[:2]):                                                # bolsters at the ends
                xb = a0 + 0.10 if k == 0 else a1 - 0.10
                o = cyl(name + '_bolster', 0.09, 0.20, (0, 0, 0), pmm, verts=24)
                o.location = ((vc + front) / 2 + 0.05, xb, z0 + 0.10 + 0.09); o.rotation_euler = (0, math.radians(90), 0)
            # Roman blind, pulled up, inside the reveal head
            BX(a0 + 0.03, a1 - 0.03, ins - 0.06, ins - 0.02, z1 - 0.30, z1 - 0.012, mat('roman_blind', (0.86, 0.82, 0.74), 0.9))
            for k in range(3):
                BX(a0 + 0.03, a1 - 0.03, ins - 0.075, ins - 0.02, z1 - 0.30 + k * 0.09, z1 - 0.27 + k * 0.09, mat('roman_blind', (0.86, 0.82, 0.74), 0.9))
        else:
            BX(a0, a1, v0 * FT - 0.03, v1 * FT + 0.03, z0 - 0.03, z0, sill_m)  # sill
        for (x0, x1) in [(a0, a0 + t), (a1 - t, a1)]: BX(x0, x1, vc - 0.04, vc + 0.04, z0, z1, fr)
        for (zz0, zz1) in [(z0, z0 + t), (z1 - t, z1)]: BX(a0, a1, vc - 0.04, vc + 0.04, zz0, zz1, fr)
        pw = (a1 - a0) / panes
        for i in range(panes):
            p0 = a0 + i * pw; off = (-0.02 if i % 2 == 0 else 0.02)
            BX(p0, p0 + 0.04, vc + off - 0.015, vc + off + 0.015, z0, z1, fr); BX(p0 + pw - 0.04, p0 + pw, vc + off - 0.015, vc + off + 0.015, z0, z1, fr)
            BX(p0 + 0.04, p0 + pw - 0.04, vc + off - 0.004, vc + off + 0.004, z0 + t, z1 - t, gl)
        light_area(name + '_portal', ((v0 + v1) / 2 * FT, (u0 + u1) / 2 * FT, (z0 + z1) / 2), size=((u1 - u0) * FT, z1 - z0),
                   rot=(math.radians(90), 0, math.radians(-90 if v0 < 1 else 90)), portal=True)
    else:
        uc = (u0 + u1) / 2 * FT
        a0, a1 = v0 * FT, v1 * FT
        bx(name, a0, a1, u0 * FT - 0.03, u1 * FT + 0.03, z0 - 0.03, z0, sill_m)
        for (x0, x1) in [(a0, a0 + t), (a1 - t, a1)]: bx(name, x0, x1, uc - 0.04, uc + 0.04, z0, z1, fr)
        for (zz0, zz1) in [(z0, z0 + t), (z1 - t, z1)]: bx(name, a0, a1, uc - 0.04, uc + 0.04, zz0, zz1, fr)
        pw = (a1 - a0) / panes
        for i in range(panes):
            p0 = a0 + i * pw; off = (-0.02 if i % 2 == 0 else 0.02)
            bx(name, p0 + 0.04, p0 + pw - 0.04, uc + off - 0.004, uc + off + 0.004, z0 + t, z1 - t, gl)
        light_area(name + '_portal', ((v0 + v1) / 2 * FT, uc, (z0 + z1) / 2), size=((v1 - v0) * FT, z1 - z0),
                   rot=(math.radians(90), 0, 0 if u0 < 1 else math.radians(180)), portal=True)

def door(name, u0, u1, v0, v1, fl, along='u', open_deg=0, hinge='a0', m=None, swing=1, h_ft=7.0, panel='groove', casing=True):
    """Flush door leaf in opening; open_deg rotates around hinge."""
    PLAN['doors'].append(dict(name=name, u0=u0, u1=u1, v0=v0, v1=v1, fl=fl, along=along, hinge=hinge, swing=swing))
    M = F.P(); m = m or mat('door_enamel', (0.86, 0.83, 0.77), 0.3, coat=0.2)
    z0 = FLOOR_Z[fl]; hz = h_ft * FT
    if casing:
        cm = M['teak'] if m is M['teak'] else mat('door_casing', (0.80, 0.77, 0.71), 0.35, coat=0.2)
        cw = 0.23; pr = 0.05; ht = h_ft * FT
        if along == 'u':
            for (c0, c1) in [(v0 - pr, v0), (v1, v1 + pr)]:
                box_uv(name + '_cas', u0 - cw, u0, c0, c1, z0, z0 + ht + cw * FT, cm)
                box_uv(name + '_cas', u1, u1 + cw, c0, c1, z0, z0 + ht + cw * FT, cm)
                box_uv(name + '_cas', u0 - cw, u1 + cw, c0, c1, z0 + ht, z0 + ht + cw * FT, cm)
            box_uv(name + '_jamb', u0, u0 + 0.06, v0, v1, z0, z0 + ht, cm); box_uv(name + '_jamb', u1 - 0.06, u1, v0, v1, z0, z0 + ht, cm)
            box_uv(name + '_jamb', u0, u1, v0, v1, z0 + ht - 0.02, z0 + ht, cm)
        else:
            for (c0, c1) in [(u0 - pr, u0), (u1, u1 + pr)]:
                box_uv(name + '_cas', c0, c1, v0 - cw, v0, z0, z0 + ht + cw * FT, cm)
                box_uv(name + '_cas', c0, c1, v1, v1 + cw, z0, z0 + ht + cw * FT, cm)
                box_uv(name + '_cas', c0, c1, v0 - cw, v1 + cw, z0 + ht, z0 + ht + cw * FT, cm)
            box_uv(name + '_jamb', u0, u1, v0, v0 + 0.06, z0, z0 + ht, cm); box_uv(name + '_jamb', u0, u1, v1 - 0.06, v1, z0, z0 + ht, cm)
            box_uv(name + '_jamb', u0, u1, v0, v1, z0 + ht - 0.02, z0 + ht, cm)
    if along == 'u':
        hu = u0 if hinge == 'a0' else u1; length = (u1 - u0) * FT
        piv = empty(name, W(hu, (v0 + v1) / 2, z0), 0)
        sgn = 1 if hinge == 'a0' else -1
        # leaf along +Y from hinge
        bx(name + '_leaf', -0.02, 0.02, 0 if sgn > 0 else -length, length if sgn > 0 else 0, 0.01, hz, m, 0.003, 1).parent = piv
        hx = length - 0.08 if sgn > 0 else -length + 0.08
        for s in (-1, 1):
            bx(name + '_h', s * 0.035 - 0.008, s * 0.035 + 0.008, hx - 0.07, hx + 0.07, 1.0, 1.02, M['brass']).parent = piv
        if panel == 'groove':
            for k in range(4):
                zz = 0.35 + k * 0.48
                for s in (-1, 1):
                    bx(name + '_g', s * 0.021 - 0.001, s * 0.021 + 0.001, 0.12 * sgn if sgn > 0 else -length + 0.12, (length - 0.12) if sgn > 0 else -0.12, zz, zz + 0.006, mat('groove', (0.6, 0.57, 0.52), 0.6)).parent = piv
        piv.rotation_euler.z = math.radians(open_deg * swing * sgn)
    else:
        hv = v0 if hinge == 'a0' else v1; length = (v1 - v0) * FT
        piv = empty(name, W((u0 + u1) / 2, hv, z0), 0)
        sgn = 1 if hinge == 'a0' else -1
        bx(name + '_leaf', 0 if sgn > 0 else -length, length if sgn > 0 else 0, -0.02, 0.02, 0.01, hz, m, 0.003, 1).parent = piv
        hx = length - 0.08 if sgn > 0 else -length + 0.08
        for s in (-1, 1):
            bx(name + '_h', hx - 0.07, hx + 0.07, s * 0.035 - 0.008, s * 0.035 + 0.008, 1.0, 1.02, M['brass']).parent = piv
        piv.rotation_euler.z = math.radians(open_deg * swing * sgn)
    return piv

def place(kind, u0, u1, v0, v1, fl, facing, label=None, z=0.0, build=None, **kw):
    """Create parent empty at rect centre; builder gets (parent, w, d)."""
    w = (v1 - v0) if facing in ('-u', '+u') else (u1 - u0)
    d = (u1 - u0) if facing in ('-u', '+u') else (v1 - v0)
    p = group(kind, (u0 + u1) / 2, (v0 + v1) / 2, FLOOR_Z[fl] + z, facing)
    FOOT.append(dict(kind=kind, label=label or '', fl=fl, u0=u0, u1=u1, v0=v0, v1=v1, facing=facing))
    if build: build(p, w * FT, d * FT, **kw)
    return p

def cove(u0, u1, v0, v1, fl, drop=0.18, width=0.42, on=1.0, skip=()):
    """Gypsum perimeter drop ceiling with concealed warm LED cove."""
    if not FULL('ceil'):   # budget: plain painted ceiling, one 2x2 ft surface LED panel at the centre
        if on:
            zc = FLOOR_Z[fl] + CEIL; cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
            box_uv('led_panel', cu - 1, cu + 1, cv - 1, cv + 1, zc - 0.03, zc, emit_mat('panel_led', (1.0, 0.86, 0.68), 1.5 * on))
            light_area('panel_l', W(cu, cv, zc - 0.035), size=(0.6, 0.6), energy=16 * on, color=(1.0, 0.86, 0.68))
        return
    M = F.P(); zc = FLOOR_Z[fl] + CEIL; w = width / FT
    led = emit_mat('cove_led', (1.0, 0.76, 0.48), 4.0 * on)
    ua = u0 + w if 's' not in skip else u0; ub = u1 - w if 'n' not in skip else u1
    sides = {'s': (u0, u0 + w, v0, v1), 'n': (u1 - w, u1, v0, v1), 'r': (ua, ub, v0, v0 + w), 'f': (ua, ub, v1 - w, v1)}
    for k, (a, b, c, d) in sides.items():
        if k in skip: continue
        box_uv('cove', a, b, c, d, zc - drop, zc, M['ceiling'])
    # inner lip + led strip
    iu0, iu1, iv0, iv1 = u0 + w, u1 - w, v0 + w, v1 - w
    for (a, b, c, d) in [(iu0 - 0.05, iu0, iv0, iv1), (iu1, iu1 + 0.05, iv0, iv1), (iu0, iu1, iv0 - 0.05, iv0), (iu0, iu1, iv1, iv1 + 0.05)]:
        box_uv('cove_lip', a, b, c, d, zc - drop - 0.0, zc - drop + 0.05, M['ceiling'])
    if on:
        for (a, b, c, d) in [(iu0 + 0.02, iu0 + 0.06, iv0, iv1), (iu1 - 0.06, iu1 - 0.02, iv0, iv1), (iu0, iu1, iv0 + 0.02, iv0 + 0.06), (iu0, iu1, iv1 - 0.06, iv1 - 0.02)]:
            box_uv('cove_led', a, b, c, d, zc - drop + 0.03, zc - drop + 0.035, led)

def skirting(segments, fl, m=None, h=0.09):
    """segments: list of (u0,u1,v0,v1) thin boxes."""
    m = m or mat('skirting', (0.86, 0.83, 0.77), 0.35)
    for (a, b, c, d) in segments:
        box_uv('skirt', a, b, c, d, FLOOR_Z[fl], FLOOR_Z[fl] + h, m)

def room_skirt(u0, u1, v0, v1, fl, gaps=()):
    t = 0.04
    segs = [(u0, u1, v0, v0 + t), (u0, u1, v1 - t, v1), (u0, u0 + t, v0, v1), (u1 - t, u1, v0, v1)]
    skirting(segs, fl)

def stairs(fl, on_mat=None):
    """Dog-leg stair: flight1 along -u (u 9.05 -> 3.25) at v 10.4-14.0, landing u0-3.25, flight2 along +v (14.2 -> 19.4) at u 0-3.35."""
    M = F.P(); z0 = FLOOR_Z[fl]; r = H / 16
    tread_m = on_mat or mat('stair_stone', (0.88, 0.85, 0.80), 0.25, bump_noise=0.02)
    soffit = M['wall']
    d1 = (9.05 - 3.25) / 7
    for i in range(7):
        ua, ub = 9.05 - (i + 1) * d1, 9.05 - i * d1
        zt = z0 + (i + 1) * r
        box_uv('tread', ua, ub + 0.08, 10.4, 14.0, zt - 0.035, zt, tread_m, 0.004, 2)
        box_uv('riser', ub - 0.02, ub, 10.4, 14.0, zt - r, zt - 0.035, tread_m)
    # landing
    box_uv('landing', 0, 3.25, 10.4, 14.2, z0 + 8 * r - 0.17, z0 + 8 * r, tread_m)
    d2 = (19.4 - 14.2) / 7
    for j in range(7):
        va, vb = 14.2 + j * d2, 14.2 + (j + 1) * d2
        zt = z0 + 8 * r + (j + 1) * r
        box_uv('tread', 0, 3.35, va - 0.08, vb, zt - 0.035, zt, tread_m, 0.004, 2)
        box_uv('riser', 0, 3.35, va, va + 0.02, zt - r, zt - 0.035, tread_m)
    # stair waist (underside): a prism that follows the flight and stops AT the floor (no slab poking up in front
    # of the first step); 9" waist below the nosing line
    wst = 0.23
    k1 = 8 * r / (9.05 - 3.25)
    prism_uz('waist1', [(9.05, z0), (3.25, z0 + 8 * r), (3.25, z0 + 8 * r - 0.17), (9.05 - wst / k1, z0)], 10.4, 14.2, soffit)   # to 14.2: closes the gap to the slab edge
    k2 = 8 * r / (19.4 - 14.2)
    prism_vz('waist2', [(14.2, z0 + 8 * r - 0.17), (14.2, z0 + 8 * r), (19.4, z0 + 16 * r), (19.4, z0 + 16 * r - wst)], 0.0, 3.35, soffit)
    # railing: continuous teak handrail 0.9 m above the nosing line, square champagne balusters at <=4" gaps,
    # newel posts at the bottom, at the landing turn and at the top
    rail = M['teak']; bal = M['brass_brushed']; HR = 0.90
    z1n = lambda u: z0 + r + (9.05 - u) / d1 * r                  # flight-1 nosing line (rises toward -u)
    z2n = lambda v: z0 + 9 * r + (v - 14.2) / d2 * r              # flight-2 nosing line (rises toward +v)
    tread1 = lambda u: z0 + (min(7, int((9.05 - u) / d1)) + 1) * r
    tread2 = lambda v: z0 + 8 * r + (min(7, int((v - 14.2) / d2)) + 1) * r
    VB = 13.93; UB = 3.31
    n1 = int((8.95 - 3.40) / 0.36)
    for i in range(n1 + 1):
        uu = 8.95 - i * (8.95 - 3.40) / n1
        box_uv('baluster', uu - 0.05, uu + 0.05, VB - 0.05, VB + 0.05, tread1(uu), z1n(uu) + HR, bal)
    n2 = int((19.3 - 14.3) / 0.36)
    for j in range(n2 + 1):
        vv = 14.3 + j * (19.3 - 14.3) / n2
        box_uv('baluster', UB - 0.05, UB + 0.05, vv - 0.05, vv + 0.05, tread2(vv), z2n(vv) + HR, bal)
    rail_seg('handrail1', W(9.05, VB, z1n(9.05) + HR), W(3.31, VB, z1n(3.31) + HR), rail)
    rail_seg('handrail_turn', W(3.31, VB, z1n(3.31) + HR), W(UB, 14.2, z2n(14.2) + HR), rail)
    rail_seg('handrail2', W(UB, 14.2, z2n(14.2) + HR), W(UB, 19.4, z2n(19.4) + HR), rail)
    for (uu, vv, zb, zt_) in [(9.05, VB, z0 + r, z1n(9.05) + HR + 0.05), (UB, VB, z0 + 8 * r, z1n(3.31) + HR + 0.05)]:
        box_uv('newel', uu - 0.12, uu + 0.12, vv - 0.12, vv + 0.12, zb, zt_, rail)

def _prism(name, verts2d, a0, a1, to_world, m):
    """Extrude a closed polygon (2D points) between a0 and a1 along the third axis."""
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    n = len(verts2d)
    lo = [bm.verts.new(to_world(x, y, a0)) for (x, y) in verts2d]
    hi = [bm.verts.new(to_world(x, y, a1)) for (x, y) in verts2d]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([lo[i], lo[j], hi[j], hi[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); link(ob); ob.data.materials.append(m)
    return ob

def prism_uz(name, pts, v0, v1, m):
    """Polygon in the (u ft, z m) plane extruded across v0..v1 (ft)."""
    return _prism(name, pts, v0, v1, lambda u, z, v: W(u, v, z), m)

def prism_vz(name, pts, u0, u1, m):
    """Polygon in the (v ft, z m) plane extruded across u0..u1 (ft)."""
    return _prism(name, pts, u0, u1, lambda v, z, u: W(u, v, z), m)

def rail_seg(name, p0, p1, m, w=0.065, h=0.05):
    """Box handrail running from world point p0 to p1."""
    d = p1 - p0; L = d.length
    o = bx(name, -L / 2, L / 2, -w / 2, w / 2, -h / 2, h / 2, m, 0.012, 2)
    o.location = (p0 + p1) / 2
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.normalized().to_track_quat('X', 'Z')
    return o

def guard(name, pts, fl, h=1.0):
    """Floor-level guard rail along an open slab edge: teak top rail + balusters + base rail (polyline of (u, v))."""
    M = F.P(); z = FLOOR_Z[fl]
    for (a, b) in zip(pts[:-1], pts[1:]):
        p0, p1 = W(a[0], a[1], z + h), W(b[0], b[1], z + h)
        rail_seg(name, p0, p1, M['teak'])
        rail_seg(name + '_base', W(a[0], a[1], z + 0.06), W(b[0], b[1], z + 0.06), M['brass_brushed'], w=0.04, h=0.03)
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / 0.36))
        for k in range(n + 1):
            uu = a[0] + (b[0] - a[0]) * k / n; vv = a[1] + (b[1] - a[1]) * k / n
            box_uv(name + '_bal', uu - 0.05, uu + 0.05, vv - 0.05, vv + 0.05, z, z + h, M['brass_brushed'])
    for (uu, vv) in (pts[0], pts[-1]):
        box_uv(name + '_newel', uu - 0.12, uu + 0.12, vv - 0.12, vv + 0.12, z, z + h + 0.05, M['teak'])

def side_curtains(ua, ub, fl, v_wall):
    """Curtains on a ceiling rod, stacked to both sides of the window so the reveal seat stays open."""
    z = FLOOR_Z[fl]
    for (uc, wd) in [(ua - 0.55, 0.50), (ub + 0.55, 0.50)]:
        cp = group('curt', uc, v_wall + 0.55, z, '+v'); cp.rotation_euler.z = math.radians(90)
        F.curtain(cp, wd, 2.3, sheer=False, rod=False)
    rp = group('curt_rod', (ua + ub) / 2, v_wall + 0.55, z, '+v'); rp.rotation_euler.z = math.radians(90)
    F.C(rp, 'rod', 0.012, (ub - ua + 2.4) * FT, 0, 0, 2.36, F.P()['brass'], rot=(0, math.radians(90), 0)).location = (0, 0, 2.36)

# ================================================================ BUILD
def build(day=True, evening=False):
    random.seed(7)
    M = F.P()
    on = 1.0 if evening else 0.35
    floor_m = marble_floor_mat('floor_marble', tile=(4.0, 2.0))          # 600x1200 (2'x4') laid along the length
    bath_floor = tiled_tex_mat('bath_floor', 'granite_tile', tile=(2.0, 2.0), tex_scale=1.1, tint=(1.75, 1.6, 1.38), rough=0.92, nor=1.4)   # 600x600 matt anti-skid (R11)
    bath_floor_cotto = tiled_tex_mat('bath_floor_cotto', 'granite_tile', tile=(2.0, 2.0), tex_scale=1.1, tint=(2.05, 1.70, 1.32), rough=0.92, nor=1.4)   # warm matt anti-skid (R11)
    bath_floor_terrazzo = tiled_tex_mat('bath_floor_terrazzo', 'terrazzo_tiles', tile=(2.0, 2.0), tex_scale=0.9, tint=(1.85, 1.80, 1.70), desat=True, rough=0.9, nor=1.0)   # matt terrazzo-look anti-skid
    bath_floor_dark = tiled_tex_mat('bath_floor_dark', 'granite_tile', tile=(2.0, 2.0), tex_scale=1.1, tint=(0.95, 0.93, 0.92), rough=0.92, nor=1.4)   # charcoal matt anti-skid
    bath_wall = marble_floor_mat('bath_wall', tile=(2.0, 4.0), base=(0.73, 0.63, 0.51), vein=(0.55, 0.46, 0.37), gloss=0.12)
    deck = tiled_tex_mat('deck_tile', 'teak_veneer', tile=(0.66, 4.0), tex_scale=0.8, tint=(0.95, 0.82, 0.68), rough=0.6, grout=(0.3, 0.27, 0.24), joint_mm=4)
    park = tiled_tex_mat('parking_tile', 'granite_tile', tile=(2.0, 2.0), tex_scale=1.2, tint=(1.4, 1.4, 1.38), rough=0.7)
    grass = mat('grass', tex='leafy_grass', scale=1.5, rough=0.95, nor=1.0, tint=(0.85, 1.0, 0.75))
    paver = tiled_tex_mat('stone_paver', 'stone_pavers', tile=(2.0, 2.0), tex_scale=1.0, tint=(1.5, 1.45, 1.38), rough=0.8)
    travert = M['cab_ivory'] if BUDGET else M['travertine']

    # ------------------------------------------------ ground & surroundings
    set_coll('site')
    box_uv('ground', -40, 60, -60, 90, -0.30, -0.02, grass)
    box_uv('plot_slab', -0.85, 20.4, -0.75, 41, -0.30, 0.0, mat('plinth', (0.7, 0.68, 0.64), 0.8))
    # neighbours (row villas) — simple masses with plaster
    nb = mat('neighbour', (0.82, 0.79, 0.74), 0.85)
    box_uv('nb_s', -22.5, -0.85, -0.75, 40.5, 0, 9.2, nb)
    box_uv('nb_n', 20.4, 42.5, -0.75, 40.5, 0, 9.2, nb)
    # villament: shared side walls continue as boundary walls along the backyard
    box_uv('by_wall_s', -0.85, 0, -9.3, -0.75, 0, 1.9, mat('boundary', (0.80, 0.77, 0.71), 0.9))
    box_uv('by_wall_n', 19.55, 20.4, -9.3, -0.75, 0, 1.9, mat('boundary', (0.80, 0.77, 0.71), 0.9))
    # rear boundary wall with creeper colour
    box_uv('rear_wall', -0.85, 20.4, -9.3, -8.6, 0, 1.9, mat('boundary', (0.80, 0.77, 0.71), 0.9))
    # trees beyond (tea-estate greenery in the distance comes from HDRI)
    for (u, v, h) in [(4, -30, 6.0), (15, -33, 7.5), (30, 56, 6.5), (-10, 58, 7.0), (10, 62, 8.0), (32, -28, 6.0)]:   # far enough that no branch reaches the house
        import_model('island_tree_02', W(u, v, 0), random.uniform(0, 6), target_h=h)

    # ================================================== GROUND FLOOR
    set_coll('GF')
    # exterior walls
    wall('gf_S', -0.85, 0, -0.75, 41, 0)
    wall('gf_N', 19.55, 20.4, -0.75, 35.35, 0)
    wall('gf_rear', 0, 19.55, -0.75, 0, 0, ops=[(1.65, 8.45, 1.5, 7.0), (12.95, 14.45, 3.5, 7.0), (15.15, 17.25, 0, 7.0)])
    wall('gf_front', 8.25, 19.55, 34.6, 35.35, 0, ops=[(9.55, 12.55, 0, 7.5), (12.95, 18.35, 2.25, 7.0)])
    # interior partitions
    wall('kit_bed', 12.3, 12.7, 0, 10.0, 0)
    wall('bed_front', 0, 12.3, 10.0, 10.4, 0, ops=[(9.25, 12.25, 0, 7.0)])
    wall('toil_rear', 0, 8.65, 19.4, 19.8, 0, ops=[(5.8, 8.25, 0, 7.0)])
    wall('toil_front', 0, 8.25, 24.2, 24.6, 0)
    wall('liv_park', 8.25, 8.65, 19.4, 34.6, 0)
    # windows / doors
    window('w_gbed', 1.65, 8.45, -0.75, 0, 0, 1.5, 7.0, 'u', panes=3, seat=dict(bay=1.25, body=(M['oak'] if FULL('wseat') else M['cab_ivory']), pillows=[M['navy'], M['camel']]))
    window('w_kit', 12.95, 14.45, -0.75, 0, 0, 3.5, 7.0, 'u')
    window('w_liv', 12.95, 18.35, 34.6, 35.35, 0, 2.25, 7.0, 'u', panes=3)
    door('d_gbed', 9.25, 12.25, 10.0, 10.4, 0, 'u', open_deg=0, hinge='a1')
    door('d_gtoil', 5.8, 8.25, 19.4, 19.8, 0, 'u', open_deg=0)
    door('d_kback', 15.15, 17.25, -0.75, 0, 0, 'u', open_deg=0, swing=-1, m=mat('alu_glass_door', (0.62, 0.56, 0.46), 0.35, metal=1.0), casing=False)
    main = door('d_main', 9.55, 12.55, 34.6, 35.35, 0, 'u', open_deg=0, hinge='a0', h_ft=7.5, m=M['teak'], panel=None)
    # main door brass inlay lines
    for k in range(5):
        box_uv('md_inlay', 9.8 + k * 0.55, 9.84 + k * 0.55, 34.58, 34.6, 0.15, 2.1, M['brass'])
    # floors
    for r in [(0, 12.3, 0, 10.0), (12.7, 19.55, 0, 10.4), (8.65, 19.55, 10.4, 34.6), (3.35, 8.65, 14.0, 19.4)]:
        floor_finish(*r, 0, floor_m)
    floor_finish(0, 8.25, 19.8, 24.2, 0, bath_floor_m('gf'))
    floor_finish(0, 8.25, 24.6, 41.0, 0, park)
    floor_finish(8.65, 19.55, 35.35, 41.0, 0, paver)
    floor_finish(0, 19.55, -8.6, -0.75, 0, grass, t=0.005)
    # slab above GF (= 1F floor), with void + stair hole
    holes = [(14.65, 19.55, 11.2, 20.0), (0, 9.05, 10.4, 14.2), (0, 3.35, 14.2, 19.4)]
    for r in rects_minus((-0.85, 20.4, -0.75, 40.45), holes):
        box_uv('slab1', *r, CEIL, H, M['ceiling'])
    stairs(0)
    # coves
    cove(8.65, 19.55, 20.6, 34.6, 0, on=on, skip=('r',))      # living
    cove(12.7, 19.55, 0.0, 10.0, 0, on=0)                     # (kitchen: flat)
    # living downlights
    for (u, v) in [(11.0, 24.5), (11.0, 30.0), (17.5, 24.0), (17.5, 30.0)]:
        F.downlight(W(u, v, CEIL - 0.19), energy=30 * on * 2)
    room_skirt(8.65, 19.55, 22.0, 34.6, 0)

    # ---------------- LIVING
    place('rug', 11.3, 18.8, 22.7, 30.7, 0, '-u', 'Rug 8x7.5', build=lambda p, w, d: F.rug(p, w, d, border=M['camel']))
    place('sofa', 16.3, 19.5, 22.6, 30.4, 0, '-u', '3-seater sofa 7\'10"', build=lambda p, w, d: F.sofa(p, w, d))
    place('coffee', 12.75, 14.85, 25.6, 29.4, 0, '-u', ('Oval coffee table' if BUDGET else 'Travertine oval coffee table'), build=lambda p, w, d: F.coffee_table_oval(p, w, d))
    place('armchair', 12.5, 15.1, 22.4, 25.0, 0, '+v', 'Armchair', build=lambda p, w, d: F.armchair(p, w, d, fab=M['sage']))
    place('armchair', 13.1, 15.7, 30.9, 33.5, 0, '-v', 'Armchair', build=lambda p, w, d: F.armchair(p, w, d, fab=M['sage']))
    if not BUDGET:
        st = place('side', 15.8, 17.0, 31.0, 32.2, 0, '-u', 'Side table', build=lambda p, w, d: F.side_table(p))
        F.table_lamp(group('lamp', 16.4, 31.6, 0.55, '-u'), on=on)
    # TV wall: travertine cladding + fluted floating console + TV
    if not BUDGET: box_uv('tv_clad', 8.65, 8.75, 22.6, 31.0, 0.0, CEIL, travert)
    place('tv_console', 8.75, 10.05, 23.4, 30.2, 0, '+u', 'Wall-hung TV unit (laminate)' if BUDGET else 'Floating TV console (fluted oak)', build=lambda p, w, d: F.floating_console(p, w, d, slats=not BUDGET))
    F.tv(group('tv', 8.78, 26.8, 0, '+u'), w=1.45, h=0.83, z=1.0)
    # entry: slim console + arched mirror
    place('entry_console', 8.65, 9.4, 31.2, 33.6, 0, '+u', 'Slim shoe console 9"', build=lambda p, w, d: F.base_cabinets(p, w, d, 0.82, body=M['oak'], top=travert, door_w=0.36, toe=0.0))
    import_model('ornate_mirror_01', W(8.70, 32.4, 1.0), math.radians(180), target_h=1.05)
    import_model('brass_vase_02', W(9.0, 31.8, 0.83), 0, target_h=0.42)
    # corner by the front window (pooja moved to the top-floor pooja room): console + tall plant
    if not BUDGET:
        place('console', 18.5, 19.55, 31.0, 33.4, 0, '-u', 'Console + plant', build=lambda p, w, d: F.base_cabinets(p, w, d, 0.80, body=M['oak'], top=travert, door_w=0.40, drawers=True, toe=0.0))
        import_model('brass_vase_02', W(19.0, 31.7, 0.80), 0, target_h=0.42)
    import_model('potted_plant_02', W(18.75, 34.0, 0.0), 1.1, target_h=1.05)
    # curtains front window
    # window is u 12.95-18.35; main door u 9.55-12.55 must stay clear; console starts at u 18.5
    cp = group('curt', 15.42, 34.35, 0, '-v'); F.curtain(cp, 5.5 * FT, 2.3, sheer=True)
    cp2 = group('curt', 13.35, 34.22, 0, '-v'); F.curtain(cp2, 0.42, 2.3, sheer=False, rod=False)
    cp3 = group('curt', 17.5, 34.22, 0, '-v'); F.curtain(cp3, 0.42, 2.3, sheer=False, rod=False)
    # art above sofa (gold-framed landscape) + plant
    import_model('fancy_picture_frame_01', W(19.5, 26.5, 1.30), 0, target_w=1.1)
    import_model('potted_plant_02', W(18.75, 21.6, 0.0), 0.3, target_h=1.1)
    import_model('ceramic_vase_04', W(13.6, 27.2, 0.40), 0, target_h=0.25)
    import_model('book_encyclopedia_set_01', W(14.4, 28.0, 0.40), 0.4, target_w=0.30)
    F.ac_unit(group('ac', 15.6, 34.45, 2.33, '-v'))
    F.ceiling_fan(group('fan', 14.1, 27.5, 0, '-u'), CEIL - 0.19, drop=0.25)

    # ---------------- DINING (under the 3-storey void)
    # round 8: hand-wash basin on the dining face of the (now solid) kitchen wall, beside the open kitchen entrance;
    # no stub partition, no kitchen doors. You face the kitchen wall (west) while washing.
    if not BUDGET or FINAL: box_uv('wash_clad', 16.95, 19.55, 10.4, 10.43, 0.0, 2.2, glazed_tile_mat('wash9', hx('#D6C7AF'), tile=(1.97, 0.98), jitter=0.08, rough=0.4, grout=hx('#CBBFAD'), axes='YZ') if FINAL else travert)   # travertine-look 300x600
    wb = group('handwash', 18.3, 10.43, 0, '+v'); ww = 0.62
    F.B(wb, 'hw_van', -ww / 2, ww / 2, -0.42, 0.0, 0.50, 0.80, M['oak'], 0.004, 2)
    F.B(wb, 'hw_top', -ww / 2 - 0.01, ww / 2 + 0.01, -0.44, 0.0, 0.80, 0.83, M['quartz'], 0.003, 2)
    F.B(wb, 'hw_drawer', -ww / 2 + 0.004, ww / 2 - 0.004, -0.432, -0.42, 0.52, 0.78, M['oak'], 0.003, 2)
    F.B(wb, 'hw_pull', -0.08, 0.08, -0.45, -0.432, 0.72, 0.735, M['brass'])
    F.vessel_basin(wb, 0.0, -0.26, 0.83, w=0.44, d=0.34)
    F.basin_mixer(wb, 0.0, -0.045, 0.83, tall=True)
    o = F.C(wb, 'hw_mirror', 0.26, 0.02, 0, -0.02, 1.0, mat('mirror', (0.9, 0.9, 0.9), 0.02, metal=1.0), verts=64, rot=(math.radians(90), 0, 0)); o.location = (0, -0.03, 1.55)
    o = F.C(wb, 'hw_mframe', 0.28, 0.015, 0, -0.02, 1.0, M['brass'], verts=64, rot=(math.radians(90), 0, 0)); o.location = (0, -0.02, 1.55)
    F.B(wb, 'hw_soap', 0.20, 0.25, -0.12, -0.07, 0.83, 0.95, mat('soap_amber', (0.55, 0.38, 0.22), 0.2))
    F.B(wb, 'hw_towel_ring', -ww / 2 - 0.07, -ww / 2 - 0.06, -0.10, -0.0, 1.10, 1.14, M['brass'])
    F.B(wb, 'hw_towel', -ww / 2 - 0.10, -ww / 2 - 0.03, -0.12, -0.04, 0.78, 1.12, mat('towel_hw', (0.56, 0.58, 0.42), 0.95), 0.015, 3)
    F.downlight(W(18.3, 11.6, CEIL), energy=30 * on * 2)
    FOOT.append(dict(kind='handwash', label='Hand-wash on kitchen wall', fl=0, u0=17.3, u1=19.3, v0=10.4, v1=11.85, facing='+v'))
    place('sideboard', 18.3, 19.55, 13.75, 19.1, 0, '-u', 'Crockery sideboard (drawers)', build=lambda p, w, d: F.base_cabinets(p, w, d, 0.88, body=M['cab_ivory'], top=travert, door_w=0.46, drawers=True, toe=0.12))
    if not BUDGET:
        place('crockery', 18.4, 19.55, 19.1, 21.6, 0, '-u', 'Crockery display (glass)', build=lambda p, w, d: F.tall_glass_cabinet(p, w, d, h=2.45, lit=True))
        box_uv('void_clad', 19.45, 19.55, 13.65, 21.6, 0.88, 9.0, travert)
    import_model('fancy_picture_frame_01', W(19.36, 16.1, 1.55), 0, target_w=1.3)
    import_model('brass_vase_01', W(18.9, 14.4, 0.88), 0, target_h=0.5)
    import_model('ceramic_vase_01', W(18.9, 18.1, 0.88), 0, target_h=0.4)
    place('dining_table', 12.9, 15.9, 14.0, 20.0, 0, '-u', '6-seater dining 6x3', build=lambda p, w, d: F.dining_table(p, w, d))
    for vv in (15.0, 17.0, 19.0):
        place('dchair', 15.95, 17.65, vv - 0.82, vv + 0.82, 0, '-u', 'Chair', build=lambda p, w, d: F.dining_chair(p))
        place('dchair', 11.15, 12.85, vv - 0.82, vv + 0.82, 0, '+u', 'Chair', build=lambda p, w, d: F.dining_chair(p))
    import_model('ceramic_vase_02', W(14.7, 16.4, 0.76), 0, target_h=0.32)
    import_model('wooden_bowl_01', W(14.7, 17.8, 0.76), 0, target_w=0.32)
    if not FULL('chand'):   # three simple pendants instead of the cascade
        F.cascade_chandelier(group('chand', 15.45, 17.0, 0, '-u'), top_z=8.9, bottom_z=1.75, spread=(1.1, 0.05), n=3, on=max(on, 0.6))
    else:
        F.cascade_chandelier(group('chand', 15.45, 17.0, 0, '-u'), top_z=8.9, bottom_z=1.62, spread=(1.6, 0.42), n=21, on=max(on, 0.6))
    # dining downlights at edges
    for (u, v) in [(11.0, 12.0), (11.0, 21.0)]:
        F.downlight(W(u, v, CEIL), energy=35 * on * 2)

    # ---------------- KITCHEN (round 8: solid wall to the dining, open 3 ft entrance, no doors)
    wall('kit_din', 12.7, 19.55, 10.0, 10.4, 0, ops=[(14.6, 17.15, 0, 7.0)])
    for uu in (14.6, 17.1):        # slim oak lining on the open entrance jambs
        box_uv('kd_jamb', uu, uu + 0.05, 9.98, 10.42, 0, 7.0 * FT, M['oak'])
    box_uv('kd_head', 14.6, 17.15, 9.98, 10.42, 7.0 * FT - 0.03, 7.0 * FT, M['oak'])
    place('k_north', 17.55, 19.55, 0.0, 7.5, 0, '-u', 'Hob counter 7\'6" (drawers)', build=lambda p, w, d: F.base_cabinets(p, w, d, 0.86, drawers=True, hob_at=4.75 * FT - w / 2 + 0.0, door_w=0.6))
    place('k_wall1', 18.4, 19.55, 0.0, 3.3, 0, '-u', '', build=lambda p, w, d: F.wall_cabinets(p, w, d, z0=1.42, glass_idx=(0,)))
    place('k_wall2', 18.4, 19.55, 6.2, 7.5, 0, '-u', '', build=lambda p, w, d: F.wall_cabinets(p, w, d, z0=1.42))
    F.chimney_hood(group('hood', 18.7, 4.75, 0, '-u'), w=0.9, z0=1.55)
    place('fridge', 17.15, 19.55, 7.6, 9.95, 0, '-u', 'Fridge (end of run)', build=lambda p, w, d: F.fridge(p, 0.70, 0.70, 1.85))
    place('fridge_loft', 17.15, 19.55, 7.55, 10.0, 0, '-u', '', z=1.92, build=lambda p, w, d: F.wardrobe(p, w, d, h=CEIL - 1.92, loft=0.0, door_w=0.4))
    place('k_south_base', 12.7, 14.55, 0.0, 10.0, 0, '+u', 'Counter runs to the wall: sink in the corner, microwave at the end', build=lambda p, w, d: F.base_cabinets(p, w, d, 0.86, sink_at=w / 2 - 0.37, door_w=0.4))
    place('k_south_wall', 12.7, 13.85, 2.0, 10.0, 0, '+u', '', build=lambda p, w, d: F.wall_cabinets(p, w, d, z0=1.42))
    place('k_south_loft', 12.7, 13.85, 2.0, 10.0, 0, '+u', '', build=lambda p, w, d: F.wall_cabinets(p, w, d, h=CEIL - 2.17, z0=2.155, door_w=0.5))
    # round 9: no tall pantry; the sink-side counter runs to the kitchen wall, base units below, wall units + loft above
    # backsplash
    bs = glazed_tile_mat('backsplash9', hx('#DDD8CF'), tile=(0.98, 0.25), jitter=0.05, rough=0.12, grout=hx('#CFCAC1'), axes='XZ', brick=True)   # 75x300 gloss dado
    box_uv('backsplash', 19.53, 19.55, 0.0, 7.5, 0.86, 1.42, bs)
    bs2 = glazed_tile_mat('backsplash9y', hx('#DDD8CF'), tile=(0.98, 0.25), jitter=0.05, rough=0.12, grout=hx('#CFCAC1'), axes='YZ', brick=True)
    box_uv('backsplash', 12.7, 14.55, 0.0, 0.02, 0.86, 1.06, bs2)
    box_uv('backsplash', 12.7, 12.72, 0.0, 10.0, 0.86, 1.42, bs)
    # appliances on counter
    mw = group('microwave', 13.35, 8.95, 0.875, '+u')   # on the counter at the end of the run, wall units above
    F.B(mw, 'mw', -0.26, 0.26, -0.20, 0.18, 0, 0.31, M['black'], 0.01, 2); F.B(mw, 'mwd', -0.24, 0.12, -0.205, -0.20, 0.03, 0.28, M['screen'])
    F.B(mw, 'mwp', 0.15, 0.24, -0.205, -0.20, 0.05, 0.27, mat('mw_panel', (0.12, 0.12, 0.12), 0.3))
    af = group('airfryer', 18.9, 6.85, 0.88, '+u'); F.C(af, 'af', 0.14, 0.32, 0, 0, 0, M['black'], r2=0.12)
    ro = group('ro', 12.85, 1.0, 1.0, '+u'); F.B(ro, 'ro', -0.13, 0.13, -0.1, 0.1, 0, 0.45, M['white'], 0.02, 3)
    import_model('potted_plant_04', W(13.0, 4.8, 0.88), 0, target_h=0.25)
    import_model('jug_01', W(18.9, 1.3, 0.88), 0, target_h=0.22)
    for (u, v) in [(15.8, 2.5), (15.8, 7.0)]:
        F.downlight(W(u, v, CEIL), energy=30 * on * 2)

    # ---------------- GUEST BEDROOM (model frame SW = real NW, ground floor)
    room_skirt(0, 12.3, 0, 10.0, 0)
    cove(0, 12.3, 0, 10.0, 0, on=on)
    place('bed', 1.55, 7.95, 3.0, 10.0, 0, '-v', ('King box-storage bed (head east)' if BUDGET else 'King bed w/ hydraulic storage (head east)'), build=lambda p, w, d: F.bed(p, 1.83, 1.98, throw=M['navy']))
    place('ns', 0.1, 1.5, 8.5, 9.9, 0, '-v', 'Nightstand', build=lambda p, w, d: F.nightstand(p))
    place('ns', 8.0, 9.2, 8.5, 9.9, 0, '-v', 'Nightstand', build=lambda p, w, d: F.nightstand(p))
    F.table_lamp(group('l', 0.8, 9.2, 0.52, '-v'), on=on); F.table_lamp(group('l', 8.6, 9.2, 0.52, '-v'), on=on)
    place('wardrobe', 10.3, 12.3, 0.2, 7.0, 0, '-u', ('Wardrobe 7ft, mirror door' if (BUDGET and not FINAL) else ("Wardrobe 6'10\" + loft, mirror door" if FINAL else 'Wardrobe 7ft + loft, mirror door')), build=lambda p, w, d: F.wardrobe(p, w, d, h=2.13 if (BUDGET and not FINAL) else 2.85, loft=0.0 if (BUDGET and not FINAL) else 0.55, mirror_idx=(2,)))
    # seat built INTO the window reveal (frame moved to the outer face); nothing stands on the floor
    FOOT.append(dict(kind='wseat', label='Bay window seat 24" deep (in the window)', fl=0, u0=1.65, u1=8.45, v0=-2.0, v1=0.15, facing='+v'))
    F.wall_mouldings(group('mould', 4.6, 10.0, 0, '-v'), 9.0 * FT, CEIL - 0.2)
    F.ac_unit(group('ac', 5.0, 0.0, 2.33, '+v'))
    F.ceiling_fan(group('fan', 6.0, 5.0, 0, '-u'), CEIL - 0.18)
    import_model('fancy_picture_frame_01', W(0.12, 5.0, 1.45), math.radians(180), target_w=0.8)

    # ---------------- UNDER-STAIR UTILITY + LAUNDRY + INVERTER
    body = M['oak']
    # flight-1 face (v=14.0): 3 sloped-height pull-outs
    for (a, b, hh, lab) in [(3.35, 5.3, 0.74, 'Deep pull-out: dinner sets / big vessels'), (5.3, 7.2, 0.27, 'Low pull-out: festive/ occasional items')]:
        p = place('ustair', a, b, 10.45, 14.0, 0, '+v', lab)
        F.B(p, 'us_body', -(b - a) * FT / 2, (b - a) * FT / 2, -(14.0 - 10.45) * FT / 2, (14.0 - 10.45) * FT / 2, 0, hh, body)
        F.shaker_door(p, -(b - a) * FT / 2 + 0.003, (b - a) * FT / 2 - 0.003, 0.05, hh - 0.01, -(14.0 - 10.45) * FT / 2, body, handle_side='right', handle_v='mid')
    # under landing/flight-2 face (u=3.35): inverter cabinet with louvered doors
    p = place('inverter', 0.05, 3.35, 14.2, 16.9, 0, '+u', 'Inverter + batteries (louvered)')
    w_ = 2.7 * FT
    F.B(p, 'inv_body', -w_ / 2, w_ / 2, -0.5, 0.5, 0, 1.30, body)
    for k in range(13):
        z = 0.12 + k * 0.088
        o = F.B(p, 'louvre', -w_ / 2 + 0.03, w_ / 2 - 0.03, -0.52, -0.50, z, z + 0.05, body); o.rotation_euler.x = math.radians(35)
    # laundry tall unit (u 3.35-5.6, v 16.9-19.4), washing machine visible
    p = place('laundry', 3.35, 5.6, 16.9, 19.4, 0, '+u', 'Laundry: front-load W/M + detergent cabinet')
    lw, ld = 2.4 * FT, 2.25 * FT
    F.B(p, 'lu_side', -lw / 2, -lw / 2 + 0.02, -ld / 2, ld / 2, 0, CEIL, body); F.B(p, 'lu_side2', lw / 2 - 0.02, lw / 2, -ld / 2, ld / 2, 0, CEIL, body)
    F.B(p, 'lu_top', -lw / 2, lw / 2, -ld / 2, ld / 2, 0.88, 0.92, M['quartz'])
    F.B(p, 'wm', -0.30, 0.30, -0.28, 0.30, 0.0, 0.85, M['white'], 0.02, 3)
    F.C(p, 'wm_door', 0.16, 0.03, 0, -0.30, 0.48, mat('wm_glass', (0.2, 0.2, 0.22), 0.05, metal=0.5), rot=(math.radians(90), 0, 0)).location = (0, -0.29, 0.48)
    F.shaker_door(p, -lw / 2 + 0.02, 0, 0.95, CEIL - 0.02, -ld / 2, body, handle_side='right')
    F.shaker_door(p, 0, lw / 2 - 0.02, 0.95, CEIL - 0.02, -ld / 2, body, handle_side='left')
    # GF toilet fixtures (common)
    bathroom_fixtures(0, 8.25, 19.8, 24.2, 0, wc=(3.35, 4.95, '-v'), basin=(6.25, 8.15, '-v'), shower=(0, 2.35, 'u'), bath_wall=bath_wall, scheme='gf', towel_bar=(8.25, 22.7, '-u'),
                      zone=(0, 2.35, 19.8, 24.2), fit=(1.175, 19.9, '+v', 1.4), rain=(1.175, 20.75), hooks=(1.2, 24.1, '-v'))

    # ---------------- BACKYARD: the whole yard under one roof (wet kitchen + utility + planters)
    # Clear multiwall polycarbonate on a powder-coated steel frame: ledger on the house wall at 9'6" (above the GF window
    # heads, below the 1F sills), slopes to a gutter on 3 posts along the rear boundary wall. Paved throughout.
    set_coll('backyard')
    floor_finish(0, 19.55, -8.6, -0.75, 0, paver, t=0.02)
    place('wet_kitchen', 12.6, 19.4, -8.5, -6.5, 0, '+v', ('Wet kitchen: utensil sink + drying' if BUDGET else 'Wet kitchen: utensil sink + dishwasher + drying'), build=lambda p, w, d: F.base_cabinets(p, w, d, 0.86, body=M['cab_sage'], sink_at=-0.45, door_w=0.5))
    steel = mat('frame_steel', (0.20, 0.19, 0.18), 0.45, metal=0.6)
    zh, zl = 2.90, 2.55                      # house side / boundary side
    box_uv('by_ledger', 0, 19.55, -0.95, -0.75, zh - 0.15, zh, steel)
    for u in (0.35, 12.1, 19.2):
        box_uv('by_post', u - 0.2, u + 0.2, -8.55, -8.15, 0, zl, steel)
    box_uv('by_beam', 0, 19.55, -8.6, -8.1, zl - 0.15, zl, steel)
    box_uv('by_gutter', 0, 19.55, -8.95, -8.6, zl - 0.12, zl - 0.02, steel)
    sl = math.atan2(zh - zl, (8.6 - 0.95) * FT); Lr = (8.6 - 0.75) * FT / math.cos(sl)
    for k in range(14):
        u = 0.15 + k * (19.25 / 13)
        o = bx('by_rafter', -Lr / 2, Lr / 2, -0.03, 0.03, -0.05, 0.05, steel)
        o.location = W(u, (-0.75 - 8.6) / 2, (zh + zl) / 2); o.rotation_euler = (0, -sl, 0)
    o = bx('by_roof', -Lr / 2 - 0.05, Lr / 2 + 0.05, -19.55 * FT / 2, 19.55 * FT / 2, 0.0, 0.016, glass_mat('polycarb', color=(0.93, 0.93, 0.91), rough=0.45))
    o.location = W(19.55 / 2, (-0.75 - 8.6) / 2, (zh + zl) / 2 + 0.055); o.rotation_euler = (0, -sl, 0)
    light_area('by_roof_portal', W(19.55 / 2, (-0.75 - 8.6) / 2, (zh + zl) / 2 + 0.03), size=((8.6 - 0.75) * FT, 19.55 * FT), rot=(0, -sl, 0), portal=True)
    for (u, v) in [(4.0, -4.6), (14.0, -4.6)]:
        F.downlight(W(u, v, 2.62), energy=40 * on * 2)
    # raised planter bed along the rear boundary wall (gets daylight through the clear roof)
    bedm = mat('planter_stone', (0.72, 0.68, 0.62), 0.8)
    box_uv('plant_bed', 0.6, 11.6, -8.6, -7.2, 0, 0.45, bedm)
    box_uv('plant_soil', 0.75, 11.45, -8.45, -7.35, 0.45, 0.46, mat('soil', (0.22, 0.16, 0.11), 0.95))
    for k, kind in enumerate(['potted_plant_02', 'potted_plant_01', 'potted_plant_02', 'potted_plant_01', 'potted_plant_02']):
        import_model(kind, W(1.6 + k * 2.15, -7.9, 0.40), k * 1.3, target_h=0.75 if kind == 'potted_plant_02' else 0.9)

    # ================================================== FIRST FLOOR
    set_coll('1F')
    wall('ff_S', -0.85, 0, -0.75, 40.45, 1)
    wall('ff_N', 19.55, 20.4, -0.75, 40.45, 1)
    wall('ff_rear', 0, 19.55, -0.75, 0, 1, ops=[(3.15, 8.85, 1.5, 7.0), (15.05, 18.55, 5.0, 7.0)])
    wall('ff_front', 8.75, 19.55, 39.7, 40.45, 1, ops=[(9.35, 15.15, 1.5, 7.0)])
    window('w_par', 3.15, 8.85, -0.75, 0, 1, 1.5, 7.0, 'u', panes=3, seat=dict(bay=1.25, body=(M['oak'] if FULL('wseat') else M['cab_ivory']), pillows=[M['camel'], M['sage']]))
    window('w_t1', 15.05, 18.55, -0.75, 0, 1, 5.0, 7.0, 'u')
    window('w_mas', 9.35, 15.15, 39.7, 40.45, 1, 1.5, 7.0, 'u', panes=3)
    wall('t1_part', 12.95, 13.25, 0, 6.0, 1)
    wall('t1_bot', 13.25, 19.55, 5.6, 6.0, 1, ops=[(13.65, 15.85, 0, 7.0)])
    wall('dr_stub', 12.95, 13.45, 9.2, 10.8, 1)
    wall('par_front', 0, 12.95, 10.3, 10.8, 1, ops=[(9.65, 12.65, 0, 7.0)])
    wall('dr_front', 12.95, 19.55, 10.8, 11.2, 1)
    wall('mas_rear', 12.65, 19.55, 20.0, 20.4, 1)
    wall('mas_south', 8.75, 9.15, 20.0, 39.7, 1, ops=[(30.3, 32.4, 0, 7.0), (32.9, 35.0, 0, 7.0)])
    wall('st_front', 0, 8.75, 26.1, 26.6, 1)
    wall('t2_front', 0, 8.75, 32.4, 32.9, 1, ops=[(2.55, 6.55, 5.0, 7.0)])
    wall('stair_mas', 8.75, 9.15, 15.0, 20.0, 1, h=0.0)  # (open)
    door('d_par', 9.65, 12.65, 10.3, 10.8, 1, 'u', open_deg=0, hinge='a0')       # re-hinged (recommendation)
    wall('mas_lintel', 9.15, 12.65, 20.0, 20.4, 1, z_base=7.0 * FT)
    door('d_mas', 9.15, 12.65, 20.0, 20.4, 1, 'u', open_deg=0, hinge='a0', swing=1)
    door('d_t1', 13.65, 15.85, 5.6, 6.0, 1, 'u', open_deg=0, hinge='a1')
    door('d_mtoil', 8.75, 9.15, 30.3, 32.4, 1, 'v', open_deg=0)
    # balcony sliding glass door
    for (a, b) in [(32.9, 34.0), (33.9, 35.0)]:
        box_uv('bal_glass', 8.88, 8.92, a, b, FLOOR_Z[1] + 0.05, FLOOR_Z[1] + 2.1, M['glass'])
    for v in (32.9, 34.0, 34.95):
        box_uv('bal_fr', 8.8, 9.05, v, v + 0.06, FLOOR_Z[1], FLOOR_Z[1] + 2.13, M['alu'])
    # floors
    for r in [(0, 12.95, 0, 10.3), (12.95, 19.55, 6.0, 10.8), (9.05, 14.65, 10.8, 20.0), (9.15, 19.55, 20.4, 39.7), (0, 8.95, 19.4, 26.1), (3.35, 9.05, 14.2, 19.4)]:
        floor_finish(*r, 1, floor_m)
    floor_finish(13.25, 19.55, 0, 5.6, 1, bath_floor_m('mb2'))
    floor_finish(0, 8.75, 26.6, 32.4, 1, bath_floor_m('mb1'))
    floor_finish(0, 8.75, 32.9, 38.0, 1, deck)
    # balcony railing
    for k in range(22):
        u = 0.2 + k * 0.4
        box_uv('bal_bal', u, u + 0.05, 37.85, 37.9, FLOOR_Z[1], FLOOR_Z[1] + 1.05, M['brass_brushed'])
    box_uv('bal_rail', 0, 8.75, 37.8, 37.95, FLOOR_Z[1] + 1.05, FLOOR_Z[1] + 1.1, M['teak'])
    # void glass railing at 1F (lounge edge)
    box_uv('void_rail_glass', 14.55, 14.6, 11.2, 20.0, FLOOR_Z[1], FLOOR_Z[1] + 1.05, M['glass'])
    box_uv('void_rail_cap', 14.5, 14.65, 11.2, 20.0, FLOOR_Z[1] + 1.05, FLOOR_Z[1] + 1.09, M['teak'])
    box_uv('void_edge', 14.45, 14.65, 11.2, 20.0, FLOOR_Z[1] - 0.2, FLOOR_Z[1] + 0.02, M['ceiling'])
    # slab above 1F (2F floor)
    for r in rects_minus((-0.85, 20.4, -0.75, 40.45), [(14.65, 19.55, 11.2, 20.0), (0, 9.05, 10.4, 14.2), (0, 3.35, 14.2, 19.4)]):
        box_uv('slab2', *r, FLOOR_Z[1] + CEIL, FLOOR_Z[2], M['ceiling'])
    stairs(1)
    guard('guard1', [(3.42, 19.3), (3.42, 14.3)], 1)          # pocket edge over the ground-floor flight

    # ---------------- LOUNGE (1F)
    # round 8: the picture that floated in mid-air at the foot of the top-floor stair is removed (no wall there)
    F.downlight(W(10.8, 13.0, FLOOR_Z[1] + CEIL), energy=30 * on * 2); F.downlight(W(10.8, 18.0, FLOOR_Z[1] + CEIL), energy=30 * on * 2)

    # ---------------- PARENTS' BEDROOM (model frame SW = real NW, 1F)
    room_skirt(0, 12.95, 0, 10.3, 1)
    cove(0, 12.95, 0, 10.3, 1, on=on)
    place('bed', 1.6, 8.0, 3.3, 10.3, 1, '-v', 'King bed w/ storage (head east)', build=lambda p, w, d: F.bed(p, 1.83, 1.98, fab=M['linen'], throw=M['sage']))
    place('ns', 0.15, 1.55, 8.8, 10.2, 1, '-v', 'Nightstand', build=lambda p, w, d: F.nightstand(p))
    place('ns', 8.05, 9.45, 8.8, 10.2, 1, '-v', 'Nightstand', build=lambda p, w, d: F.nightstand(p))
    F.table_lamp(group('l', 0.85, 9.5, FLOOR_Z[1] + 0.52, '-v'), on=on); F.table_lamp(group('l', 8.75, 9.5, FLOOR_Z[1] + 0.52, '-v'), on=on)
    F.wall_mouldings(group('mould', 4.8, 10.3, FLOOR_Z[1], '-v'), 9.4 * FT, CEIL - 0.2)
    FOOT.append(dict(kind='wseat', label='Bay window seat 24" deep (in the window)', fl=1, u0=3.15, u1=8.85, v0=-2.0, v1=0.15, facing='+v'))
    place('rug', 1.2, 8.4, 2.2, 8.6, 1, '-v', 'Rug', build=lambda p, w, d: F.rug(p, w, d))
    place('wardrobe', 17.55, 19.55, 6.0, 10.8, 1, '-u', 'Wardrobe (dressing)', build=lambda p, w, d: F.wardrobe(p, w, d))
    # round 7: no dresser here; the bay becomes wardrobe and a full-length mirror is fixed on the OUTSIDE of one shutter
    place('wardrobe', 13.45, 17.55, 8.8, 10.8, 1, '-v', 'Wardrobe + mirror shutter', build=lambda p, w, d: F.wardrobe(p, w, d, mirror_idx=(1,)))
    F.ac_unit(group('ac', 6.0, 0.0, FLOOR_Z[1] + 2.33, '+v'))
    F.ceiling_fan(group('fan', 6.0, 5.0, FLOOR_Z[1], '-u'), CEIL - 0.18)
    bathroom_fixtures(13.25, 19.55, 0, 5.6, 1, wc=(17.75, 19.55, '-u_at_n'), basin=(13.35, 15.3, '+v'), shower=(16.45, 19.55, 'u1'), bath_wall=bath_wall, scheme='mb2', towel_bar=(13.25, 2.6, '+u'), wc_v=4.2,
                      glass=[(16.43, 16.47, 0.05, 2.4), (18.2, 19.55, 3.28, 3.32)], zone=(16.45, 19.55, 0, 3.3), fit=(19.45, 1.45, '-u', 1.6), rain=(18.85, 1.45),
                      hooks=(16.47, 1.22, '+u', 'glass'), openings=[(0, 15.05, 18.55, 5.0, 7.0)])
    # grab bars for Master Bedroom 2's toilet (beside the WC and inside the shower)
    box_uv('grab', 19.40, 19.48, 3.3, 5.0, FLOOR_Z[1] + 0.78, FLOOR_Z[1] + 0.82, M['steel'])
    box_uv('grab', 16.52, 16.56, 0.4, 2.0, FLOOR_Z[1] + 0.95, FLOOR_Z[1] + 0.99, M['steel'])

    # ---------------- MASTER BEDROOM (model frame NE = real SE, 1F)
    room_skirt(9.15, 19.55, 20.4, 39.7, 1)
    cove(9.15, 19.55, 22.2, 39.7, 1, on=on)
    F.wall_mouldings(group('mould', 19.55, 29.4, FLOOR_Z[1], '-u'), 5.6 * FT, CEIL - 0.2, cols=2)
    # round 8: bed moved so the hinged wardrobe on the rear wall keeps 3'0\" clear in front of it
    place('bed', 12.35, 19.55, 26.9, 31.9, 1, '-u', 'Queen bed w/ hydraulic storage (head south, away from toilet)', build=lambda p, w, d: F.bed(p, 1.52, 1.98, head_h=1.35, fab=M['boucle'], throw=M['camel']))
    place('ns', 18.2, 19.5, 25.15, 26.45, 1, '-u', 'Nightstand 16"', build=lambda p, w, d: F.nightstand(p, w=0.40))
    place('ns', 18.2, 19.5, 32.35, 33.65, 1, '-u', 'Nightstand 16"', build=lambda p, w, d: F.nightstand(p, w=0.40))
    for vv in (25.8, 33.0):
        F.sconce(group('sconce', 19.55, vv, FLOOR_Z[1] + 1.35, '-u'), on=on)
    place('rug', 11.4, 17.4, 25.4, 33.4, 1, '-u', 'Rug', build=lambda p, w, d: F.rug(p, w, d, border=M['sage']))
    # wardrobe on the rear wall: plain shutters (round 7: the only mirror in this room is at the dresser)
    place('wardrobe', 12.9, 19.55, 20.4, 22.15, 1, '+v', ('Wardrobe 6\'8" + loft (hinged)' if BUDGET else 'Sliding wardrobe 6\'8" (21" deep)'), build=lambda p, w, d: F.wardrobe(p, w, d, door_w=0.45 if BUDGET else 0.68))
    # round 8: no dresser (one mirror only). South wall beside the bed: tall 2'6" cupboard with a full-length mirror on
    # its outer shutter (faces north, never reflects the bed or the door; heavy storage on the south wall per vastu),
    # then a clean wall-hung study desk with overhead cabinets. One swivel chair.
    place('mcup', 17.55, 19.55, 33.75, 36.25, 1, '-u', 'Tall cupboard + full-length mirror shutter', build=lambda p, w, d: F.wardrobe(p, w, d, door_w=0.38, mirror_idx=(1,)))
    place('mdesk', 17.9, 19.55, 36.3, 39.65, 1, '-u', 'Wall-hung study desk + overhead cabinets', build=lambda p, w, d: F.study_desk(p, w, d, on=on))
    place('schair', 16.3, 17.9, 37.2, 38.8, 1, '+u', 'Swivel chair', build=lambda p, w, d: F.swivel_chair(p, fab=M['camel']))
    import_model('classic_laptop', W(18.9, 38.0, FLOOR_Z[1] + 0.765), math.radians(-90), target_w=0.33)
    cp = group('curt', 12.25, 39.45, FLOOR_Z[1], '-v'); F.curtain(cp, 6.4 * FT, 2.3)
    F.ac_unit(group('ac', 16.3, 39.7, FLOOR_Z[1] + 2.33, '-v'))
    F.ceiling_fan(group('fan', 14.4, 29.4, FLOOR_Z[1], '-u'), CEIL - 0.18)
    # master bath
    bathroom_fixtures(0, 8.75, 26.6, 32.4, 1, wc=(3.75, 5.15, '+v'), basin=(5.9, 8.6, '+v'), shower=(0, 3.35, 'u'), bath_wall=bath_wall, vanity=True, scheme='mb1', towel_bar=(8.75, 28.95, '-u'),
                      zone=(0, 3.35, 26.6, 32.4), fit=(1.675, 26.7, '+v', 2.0), rain=(1.675, 27.7), hooks=(1.3, 32.3, '-v'), openings=[(1, 2.55, 6.55, 5.0, 7.0)])
    window('w_t2v', 2.55, 6.55, 32.4, 32.9, 1, 5.0, 7.0, 'u')     # ventilator to the balcony (frosted)
    # balcony furniture
    place('bal_chair', 1.6, 3.3, 34.4, 36.0, 1, '+u', 'Chair', build=lambda p, w, d: F.dining_chair(p, fab=M['linen'], wood=M['teak']))
    place('bal_chair', 5.1, 6.8, 34.4, 36.0, 1, '-u', 'Chair', build=lambda p, w, d: F.dining_chair(p, fab=M['linen'], wood=M['teak']))
    place('side', 3.6, 4.8, 34.6, 35.8, 1, '-u', 'Tea table', build=lambda p, w, d: F.side_table(p, h=0.5))
    import_model('tea_set_01', W(4.2, 35.2, FLOOR_Z[1] + 0.5), 0, target_w=0.3)
    for k in range(3):
        import_model('potted_plant_01' if k != 1 else 'potted_plant_02', W(0.8 + k * 3.4, 37.6, FLOOR_Z[1]), k, target_h=0.75)

    # ================================================== SECOND FLOOR
    set_coll('2F')
    z2 = FLOOR_Z[2]
    wall('sf_S', -0.85, 0, -0.75, 26.5, 2)
    wall('sf_S_par', -0.85, 0, 32.85, 38.0, 2, h=1.05)
    wall('pj_side', -0.85, 0, 26.5, 32.85, 2, h=1.05)     # parapet only: no construction on the terrace
    wall('sf_N', 19.55, 20.4, -0.75, 20.4, 2)
    wall('sf_N_par', 19.55, 20.4, 20.4, 40.45, 2, h=1.05)
    wall('sf_rear', 0, 19.55, -0.75, 0, 2, ops=[(3.05, 8.45, 2.5, 7.0), (14.55, 18.55, 5.0, 7.0)])
    window('w_off', 3.05, 8.45, -0.75, 0, 2, 2.5, 7.0, 'u', panes=3)
    window('w_t3', 14.55, 18.55, -0.75, 0, 2, 5.0, 7.0, 'u')
    wall('t3_off', 12.35, 12.75, 0, 5.4, 2, ops=[(2.6, 5.0, 0, 7.0)])
    wall('t3_cl', 12.75, 19.55, 5.0, 5.4, 2)
    wall('cl_stub', 12.35, 12.75, 8.9, 10.8, 2)
    wall('off_front', 0, 12.35, 10.4, 10.8, 2, ops=[(9.25, 12.15, 0, 7.0)])
    wall('cl_front', 12.35, 19.55, 10.4, 10.8, 2)
    wall('cut_s', 14.25, 14.65, 10.8, 20.4, 2)
    wall('cut_f', 14.25, 19.55, 20.0, 20.4, 2)
    wall('stair_n', 8.95, 9.15, 10.8, 26.5, 2, ops=[(14.3, 17.3, 0, 7.0)])
    wall('stair_f', 0, 9.15, 26.1, 26.5, 2)
    wall('par_front', 8.75, 19.55, 39.7, 40.45, 2, h=1.05)
    wall('par_front2', 0, 8.75, 37.6, 38.0, 2, h=1.05)
    wall('par_step', 8.35, 8.75, 38.0, 40.45, 2, h=1.05)
    door('d_off', 9.25, 12.15, 10.4, 10.8, 2, 'u', open_deg=0, hinge='a0')
    door('d_t3', 12.35, 12.75, 2.6, 5.0, 2, 'v', open_deg=0, hinge='a1')
    door('d_terr', 8.95, 9.15, 14.3, 17.3, 2, 'v', open_deg=0, m=mat('alu_glass_door', (0.62, 0.56, 0.46), 0.35, metal=1.0), casing=False)
    for r in [(0, 12.35, 0, 10.4), (12.35, 19.55, 5.4, 10.4), (0, 8.95, 19.4, 26.1), (3.35, 8.95, 14.2, 19.4), (9.15, 14.25, 10.8, 14.8)]:
        floor_finish(*r, 2, floor_m)
    guard('guard2', [(3.42, 19.3), (3.42, 14.3), (8.9, 14.3)], 2)   # top-floor stair well
    floor_finish(12.75, 19.55, 0, 5.0, 2, bath_floor_m('t2'))
    for r in rects_minus((0, 19.55, 14.8, 40.45), [(0, 9.15, 14.8, 26.5), (14.25, 19.55, 14.8, 20.4), (0, 8.35, 38.0, 40.45)]):
        floor_finish(*r, 2, deck)
    # roof slab over enclosed 2F parts + skylight over void
    for r in [(-0.85, 20.4, -0.75, 10.8), (-0.85, 9.15, 10.8, 26.5), (9.15, 14.25, 10.8, 14.8)]:
        box_uv('roof', *r, z2 + CEIL, z2 + CEIL + 0.2, M['ceiling'])
    box_uv('roof_cut', 14.25, 20.4, 10.8, 11.2, z2 + CEIL, z2 + CEIL + 0.2, M['ceiling'])
    box_uv('skylight', 14.65, 19.55, 11.2, 20.0, z2 + CEIL + 0.15, z2 + CEIL + 0.17, glass_mat('skylight_frp', color=(0.98, 0.98, 0.96), rough=0.35))
    light_area('sky_portal', (15.6 * FT, 17.1 * FT, z2 + CEIL + 0.1), size=(8.8 * FT, 4.9 * FT), portal=True)
    # ---------------- OFFICE + guest/gathering
    room_skirt(0, 12.35, 0, 10.4, 2)
    cove(0, 12.35, 0, 10.4, 2, on=on)
    place('desk', 0.0, 1.75, 3.6, 8.1, 2, '+u', 'Wall-mounted desk 4.5ft (you face NORTH)', build=lambda p, w, d: F.wall_desk(p, w, d, top=M['cab_ivory'] if BUDGET else M['oak']))
    place('ochair', 2.0, 3.8, 4.95, 6.75, 2, '-u', 'Office chair', build=lambda p, w, d: F.office_chair(p))
    # round 7: storage on one side of the desk: a full-height unit (files, printer, router) + a 3-drawer pedestal under the desk
    place('ostore', 0.0, 1.5, 1.95, 3.55, 2, '+u', 'Tall storage to ceiling: printer, router, files', build=lambda p, w, d: F.office_tower(p, w, d, body=(M['oak'] if not BUDGET else M['cab_ivory'])))
    place('oped', 0.05, 1.55, 3.57, 4.87, 2, '+u', '3-drawer pedestal', build=lambda p, w, d: F.pedestal(p, w, d, body=(M['oak'] if not BUDGET else M['cab_ivory'])))
    mon = group('monitor', 0.45, 5.85, z2 + 0.75, '+u')
    F.B(mon, 'mon', -0.33, 0.33, -0.02, 0.02, 0.12, 0.50, M['black'], 0.005, 1); F.B(mon, 'mons', -0.32, 0.32, -0.023, -0.02, 0.13, 0.49, M['screen'])
    F.C(mon, 'monst', 0.08, 0.12, 0, 0.0, 0, M['steel'])
    import_model('desk_lamp_arm_01', W(0.5, 4.1, z2 + 0.75), 4.1, target_h=0.45)
    import_model('potted_plant_04', W(0.6, 7.6, z2 + 0.75), 0, target_h=0.3)
    F.wall_mouldings(group('mould', 0.0, 5.2, z2, '+u'), 10.0 * FT, CEIL - 0.2)
    for k in range(2):
        sh = group('shelf', 0.0, 6.1, z2 + 1.55 + k * 0.42, '+u')
        F.B(sh, 'sh', -0.7, 0.7, -0.12, 0.12, 0, 0.035, M['walnut'])
        import_model('book_encyclopedia_set_01', W(0.4, 4.85 + k * 1.0, z2 + 1.585 + k * 0.42), math.radians(90), target_w=0.4)
    import_model('ceramic_vase_03', W(0.4, 7.05, z2 + 1.585), 0, target_h=0.28)
    place('sofabed', 3.6, 8.5, 0.2, 3.1, 2, '+v', 'Sofa-cum-bed (opens to 4.5x6.5)', build=lambda p, w, d: F.sofa(p, w, d, h=0.82, fab=M['linen'], n_seat=2, pillows=[M['navy'], M['sage']]))
    place('mirror', 4.6, 9.0, 10.32, 10.4, 2, '-v', 'Gym mirror + yoga zone')
    box_uv('gym_mirror', 4.6, 9.0, 10.33, 10.4, z2 + 0.3, z2 + 2.1, mat('mirror', (0.9, 0.9, 0.9), 0.02, metal=1.0))
    place('rug', 4.8, 8.2, 6.8, 9.8, 2, '-u', 'Yoga mat / rug', build=lambda p, w, d: F.rug(p, w, d, m=M['sage']))
    p = place('dumbbell', 0.6, 2.6, 9.3, 10.4, 2, '-v', 'Dumbbell rack')
    F.B(p, 'rack', -0.3, 0.3, -0.15, 0.15, 0, 0.75, M['black'])
    side_curtains(3.05, 8.45, 2, 0)
    for (u, v) in [(3.2, 3.0), (3.2, 7.4), (8.6, 3.0), (8.6, 7.4)]:
        F.downlight(W(u, v, z2 + CEIL - 0.19), energy=30 * on * 2)
    F.ac_unit(group('ac', 1.5, 0.0, z2 + 2.33, '+v'))
    F.ceiling_fan(group('fan', 6.6, 5.0, z2, '-u'), CEIL - 0.18)
    place('wardrobe', 17.55, 19.55, 5.4, 10.4, 2, '-u', 'Walk-in: hanging + shelves', build=lambda p, w, d: F.wardrobe(p, w, d))
    place('wardrobe', 12.75, 17.55, 8.4, 10.4, 2, '-v', 'Walk-in: seasonal storage', build=lambda p, w, d: F.wardrobe(p, w, d))
    bathroom_fixtures(12.75, 19.55, 0, 5.0, 2, wc=(17.75, 19.55, '-u_at_n'), basin=(12.85, 14.65, '+v'), shower=(16.3, 19.55, 'u1'), bath_wall=bath_wall, scheme='t2', towel_bar=(15.45, 0.0, '+v'), wc_v=3.95,
                      glass=[(16.28, 16.32, 0.05, 2.2), (18.1, 19.55, 2.88, 2.92)], zone=(16.3, 19.55, 0, 2.9), fit=(19.45, 1.4, '-u', 1.5), rain=(18.85, 1.35),
                      hooks=(16.32, 1.12, '+u', 'glass'), openings=[(0, 14.55, 18.55, 5.0, 7.0)])
    # ---------------- TERRACE
    set_coll('terrace')
    # POOJA CABIN (2F, north-east): nothing may be built on the terrace, so the pooja room is a REMOVABLE
    # prefab cabin: light steel frame + insulated panels clad in WPC (teak outside, light oak inside), sitting on a
    # raised modular deck on adjustable pedestals (no drilling into the slab, water runs underneath), own roof panel.
    # Unbolts and lifts out in a day. Mandir on the east wall, so you face east while praying.
    DK = 0.12; HZ = 2.45
    cu0, cu1, cv0, cv1 = 0.15, 5.6, 26.65, 32.5; T = 0.22
    zb, zt = z2 + DK, z2 + DK + HZ
    wpc_o = M['teak']
    wpc_i = M['oak']
    box_uv('pj_deck', cu0 - 0.15, cu1 + 0.35, cv0 - 0.1, cv1 + 0.1, z2, zb, M['teak'])
    for k in range(int((cv1 - cv0 + 0.2) / 0.5)):
        vv = cv0 - 0.1 + k * 0.5 + 0.48
        box_uv('pj_deckgap', cu1, cu1 + 0.35, vv, vv + 0.02, zb - 0.002, zb + 0.001, M['black'])
    cab_walls = [('pj_s', cu0, cu0 + T, cv0, cv1, None), ('pj_w', cu0, cu1, cv0, cv0 + T, None),
                 ('pj_e', cu0, cu1, cv1 - T, cv1, None),
                 ('pj_n', cu1 - T, cu1, cv0, 27.9, None), ('pj_n', cu1 - T, cu1, 30.4, cv1, None),
                 ('pj_lin', cu1 - T, cu1, 27.9, 30.4, 'lintel')]
    for (nm, a, b, c, d, kind) in cab_walls:
        box_uv(nm, a, b, c, d, (zb + 2.13) if kind else zb, zt, wpc_o)
        PLAN['walls'].append(dict(name=nm, u0=a, u1=b, v0=c, v1=d, fl=2, ops=[], h=None, prefab=True)) if not kind else None
    li = 0.03   # light-oak inner lining
    box_uv('pj_lin_s', cu0 + T, cu0 + T + li, cv0 + T, cv1 - T, zb, zt, wpc_i)
    box_uv('pj_lin_w', cu0 + T, cu1 - T, cv0 + T, cv0 + T + li, zb, zt, wpc_i)
    box_uv('pj_lin_n', cu1 - T - li, cu1 - T, cv0 + T, 27.9, zb, zt, wpc_i)
    box_uv('pj_lin_n', cu1 - T - li, cu1 - T, 30.4, cv1 - T, zb, zt, wpc_i)
    box_uv('pj_lin_n', cu1 - T - li, cu1 - T, 27.9, 30.4, zb + 2.13, zt, wpc_i)
    box_uv('pj_clad', cu0 + T, cu1 - T, cv1 - T - li, cv1 - T, zb, zt, M['walnut'])
    box_uv('pj_ceil', cu0 + T, cu1 - T, cv0 + T, cv1 - T, zt - 0.03, zt, wpc_i)
    # vertical flutes on the outside faces you see from the terrace (north + east)
    for k in range(int((cv1 - cv0) / 0.45)):
        vv = cv0 + 0.1 + k * 0.45
        if 27.75 < vv < 30.45: continue
        box_uv('pj_flute', cu1, cu1 + 0.05, vv, vv + 0.16, zb, zt, wpc_o)
    for k in range(int((cu1 - cu0) / 0.45)):
        uu = cu0 + 0.1 + k * 0.45
        box_uv('pj_flute', uu, uu + 0.16, cv1, cv1 + 0.05, zb, zt, wpc_o)
    # roof: insulated sandwich panel with overhang + teak fascia, slight fall to the north
    rf = box_uv('pj_roof', cu0 - 0.1, cu1 + 0.6, cv0 - 0.05, cv1 + 0.45, zt, zt + 0.09, mat('roof_panel', (0.86, 0.85, 0.82), 0.6))
    box_uv('pj_fascia', cu1 + 0.55, cu1 + 0.65, cv0 - 0.05, cv1 + 0.45, zt - 0.06, zt + 0.1, M['teak'])
    # high louvred vent on the south (parapet) side for diya / agarbatti smoke
    for k in range(4):
        box_uv('pj_louvre', cu0 + T + li, cu0 + T + li + 0.06, 28.6, 30.8, zt - 0.42 + k * 0.08, zt - 0.40 + k * 0.08, M['steel'])
    # glazed door: teak frame, reeded-glass panel, brass bells
    dpiv = door('d_pooja', cu1 - T, cu1, 27.9, 30.4, 2, 'v', open_deg=75, m=wpc_o, casing=False)
    dpiv.location.z += DK
    pr = place('pooja', 0.55, 5.05, 30.95, 32.25, 2, '-v', 'Pooja unit (east wall)', z=DK, build=lambda p, w, d: F.pooja_unit(p, w, d, on=max(on, 0.5)))
    import_model('brass_diya_lantern', W(1.4, 31.4, zb + 0.95), 0, target_h=0.22)
    import_model('brass_diya_lantern', W(4.2, 31.4, zb + 0.95), 0, target_h=0.22)
    import_model('brass_pot_01', W(2.8, 31.5, zb + 0.95), 0, target_h=0.16)
    place('rug', 1.0, 4.6, 27.3, 30.6, 2, '-v', 'Prayer mat', z=DK, build=lambda p, w, d: F.rug(p, w, d, border=M['camel']))
    F.downlight(W(2.8, 29.5, zt - 0.03), energy=40)
    light_area('pj_fill', W(2.8, 29.0, zt - 0.04), size=(0.5, 0.5), energy=45 + 90 * on, color=(1.0, 0.85, 0.65))
    # covered half of the terrace: REMOVABLE shade, no permanent structure (society rule).
    # Free-standing aluminium frame on weighted planter bases (no drilling into slab or parapet),
    # waterproof PVC-coated canvas roof, roll-down outdoor blinds on the open sides to close it in.
    canvas = mat('shade_canvas', (0.88, 0.83, 0.74), 0.85)
    alu = mat('shade_alu', (0.80, 0.79, 0.76), 0.35, metal=0.8)
    blind_m = mat('roll_blind', (0.72, 0.60, 0.44), 0.8)
    pl_m = mat('planter_stone', (0.72, 0.68, 0.62), 0.8)
    zc = z2 + 2.6
    for r in [(9.15, 14.25, 14.8, 31.5), (14.25, 19.55, 20.4, 31.5), (5.85, 9.15, 26.5, 31.5)]:
        box_uv('shade', *r, zc, zc + 0.008, canvas)
    posts = [(6.3, 31.2), (12.6, 31.2), (19.2, 31.2), (19.2, 20.8), (14.0, 15.1), (9.5, 15.1)]
    for (u, v) in posts:
        box_uv('ballast', u - 0.8, u + 0.8, v - 0.8, v + 0.8, z2, z2 + 0.5, pl_m)          # weighted planter base
        import_model('potted_plant_04', W(u + 0.45, v + 0.45, z2 + 0.5), u, target_h=0.32)
        box_uv('sh_post', u - 0.1, u + 0.1, v - 0.1, v + 0.1, z2 + 0.5, zc, alu)
    box_uv('sh_beam', 5.95, 19.55, 31.1, 31.3, zc - 0.1, zc, alu)
    box_uv('sh_beam2', 19.1, 19.3, 20.4, 31.5, zc - 0.1, zc, alu)
    box_uv('sh_beam3', 9.15, 14.25, 15.0, 15.2, zc - 0.1, zc, alu)
    for k in range(6):
        v = 16.0 + k * 2.6
        box_uv('sh_purlin', 9.15, 19.55 if v >= 20.4 else 14.25, v, v + 0.08, zc - 0.06, zc, alu)
    # roll-down blinds on the east (open-terrace) side: cassettes up top, one bay lowered
    for (ua, ub, down) in [(6.4, 12.5, 1.15), (12.7, 19.1, 0.0)]:
        C_ = cyl('blind_box', 0.06, (ub - ua) * FT, W((ua + ub) / 2, 31.35, zc - 0.16), alu, rot=(math.radians(90), 0, 0))
        drop = 2.4 - down if down else 0.25
        box_uv('blind', ua, ub, 31.33, 31.36, zc - 0.16 - drop, zc - 0.16, blind_m)
    # round 8: the free-standing clothes-drying stand is removed from the covered terrace (it read as loose sticks)
    # planters along parapets
    for k, (vv, kind) in enumerate([(32.6, 'potted_plant_02'), (34.6, 'potted_plant_01'), (36.6, 'potted_plant_02')]):
        import_model(kind, W(18.85, vv, z2), k, target_h=0.85)
    for k in range(6):
        box_uv('planter', 9.0 + k * 1.8, 10.5 + k * 1.8, 38.6, 39.6, z2, z2 + 0.45, mat('planter_stone', (0.72, 0.68, 0.62), 0.8))
        box_uv('plant_soil', 9.1 + k * 1.8, 10.4 + k * 1.8, 38.7, 39.5, z2 + 0.45, z2 + 0.46, mat('soil', (0.22, 0.16, 0.11), 0.95))
        if k % 2 == 0: import_model('potted_plant_02', W(9.75 + k * 1.8, 39.1, z2 + 0.40), k, target_h=0.6)
    for k in range(2):
        box_uv('herb', 0.3, 1.5, 33.3 + k * 2.2, 35.1 + k * 2.2, z2, z2 + 0.5, mat('planter_stone', (0.72, 0.68, 0.62), 0.8))
        import_model('potted_plant_04', W(0.9, 34.2 + k * 2.2, z2 + 0.5), k, target_h=0.32)
    # terrace evening lights (string bulbs along pergola)
    if evening:
        for k in range(12):
            sphere('bulb', 0.03, W(6.6 + k * 1.05, 30.8, z2 + 2.5), emit_mat('string_bulb', (1.0, 0.7, 0.4), 40))
    # 2F lobby/terrace downlights
    mirror_ns()
    json.dump(FOOT, open('/tmp/claude-0/s/502535891025/scratchpad/viz/footprints'+SUF+'.json', 'w'))
    json.dump(PLAN, open('/tmp/claude-0/s/502535891025/scratchpad/viz/plan'+SUF+'.json', 'w'))

def bath_mats():
    """Classic ("old money") toilet palette: honed marble-look porcelain, wainscot to 4 ft with a marble dado rail,
    heritage paint above, painted or walnut vanities with marble tops, aged-brass fittings.
    Colours are sRGB hex = the colour schedule on the page. Each wall material exists in two orientations:
    walls at constant v use object axes YZ, walls at constant u use XZ."""
    def both(key, fn):
        return {key + '_YZ': fn('YZ'), key + '_XZ': fn('XZ')}
    T = {}
    C = BATH_COLOURS
    def marble(key, b, v, g, tile=(1.97, 3.94), vw=0.05, ws=0.8, dist=6.0, gloss=0.22):
        T.update(both(key, lambda ax: marble_floor_mat('bt10_' + key + '_' + ax, tile=tile, base=hx(b), vein=hx(v), gloss=gloss, grout=hx(g), axes=ax, vein_w=vw, wave_scale=ws, distortion=dist)))
    marble('carrara', C['gf_marble'], C['gf_vein'], C['gf_mgrout'], vw=0.03, ws=0.9, dist=4.5)
    marble('calacatta', C['mb2_marble'], C['mb2_vein'], C['mb2_mgrout'], vw=0.028, ws=0.5, dist=4.0)
    marble('statuario', C['mb1_marble'], C['mb1_vein'], C['mb1_mgrout'], vw=0.035, ws=0.45, dist=5.0)
    marble('crema', C['t2_marble'], C['t2_vein'], C['t2_mgrout'], vw=0.03, ws=0.7, dist=4.0, gloss=0.3)
    T.update(both('subway_gf', lambda ax: glazed_tile_mat('bt10_subgf_' + ax, hx(C['gf_subway']), tile=(0.98, 0.25), jitter=0.03, rough=0.1, grout=hx(C['gf_sgrout']), axes=ax, brick=True)))
    T.update(both('subway_t2', lambda ax: glazed_tile_mat('bt10_subt2_' + ax, hx(C['t2_subway']), tile=(0.98, 0.25), jitter=0.03, rough=0.1, grout=hx(C['t2_sgrout']), axes=ax, brick=True)))
    # floors: matt (R10) marble-look
    T['floor_gf'] = marble_floor_mat('bf10_gf', tile=(0.98, 0.98), base=hx(C['gf_floor1']), vein=hx(C['gf_vein']), base2=hx(C['gf_floor2']), vein2=hx(C['gf_floor2v']),
                                     grout=hx(C['gf_fgrout']), gloss=0.45, diag=True, vein_w=0.035, wave_scale=1.6, distortion=4.5)
    T['floor_mb2'] = marble_floor_mat('bf10_mb2', tile=(1.31, 1.31), base=hx(C['mb2_floor1']), vein=hx(C['mb2_vein']), base2=hx(C['mb2_floor2']), vein2=hx(C['mb2_floor2v']),
                                      grout=hx(C['mb2_fgrout']), gloss=0.45, vein_w=0.03, wave_scale=1.2, distortion=4.0)
    T['floor_mb1'] = marble_floor_mat('bf10_mb1', tile=(0.98, 0.98), base=hx(C['mb1_marble']), vein=hx(C['mb1_vein']), base2=hx(C['mb1_floor2']), vein2=hx(C['mb1_floor2v']),
                                      grout=hx(C['mb1_fgrout']), gloss=0.45, diag=True, vein_w=0.035, wave_scale=1.4, distortion=4.5)
    T['floor_t2'] = marble_floor_mat('bf10_t2', tile=(0.98, 0.98), base=hx(C['t2_floor1']), vein=hx(C['t2_vein']), base2=hx(C['t2_floor2']), vein2=hx(C['t2_floor2v']),
                                     grout=hx(C['t2_fgrout']), gloss=0.45, diag=True, vein_w=0.035, wave_scale=1.4, distortion=4.0)
    for k in ('gf', 'mb1', 'mb2', 't2'):
        T['paint_' + k + '_YZ'] = T['paint_' + k + '_XZ'] = mat('bt10_paint_' + k, hx(C[k + '_paint']), 0.85)
        T['top_' + k] = marble_floor_mat('bt10_top_' + k, tile=(6.0, 6.0), base=hx(C[k + '_top']), vein=hx(C[k + '_topv']), grout=hx(C[k + '_top']), gloss=0.12, joint_mm=0.0,
                                         vein_w=0.05, wave_scale=0.9, distortion=6.0)
    T['van_gf'] = mat('bt10_van_gf', hx(C['gf_vanity']), 0.4)
    T['van_mb2'] = mat('bt10_van_mb2', hx(C['mb2_vanity']), 0.4)
    return T

# Exact colours (sRGB hex) used in the model and printed in the colour schedule.
BATH_COLOURS = dict(
    # GF: Carrara + bottle green
    gf_marble='#ECEBE7', gf_vein='#B4B5B3', gf_mgrout='#DEDDD9', gf_subway='#EFE9DD', gf_sgrout='#DCD5C8',
    gf_floor1='#E9E8E4', gf_floor2='#2B2A2A', gf_floor2v='#CFCBC4', gf_fgrout='#BEBCB7',
    gf_paint='#E2DACB', gf_vanity='#2F4A3D', gf_top='#ECEBE7', gf_topv='#B4B5B3',
    # MB2: Calacatta + navy
    mb2_marble='#F2EDE4', mb2_vein='#C8B596', mb2_mgrout='#E4DED3',
    mb2_floor1='#F0EBE2', mb2_floor2='#8C9095', mb2_floor2v='#C9CCCE', mb2_fgrout='#C8C3BA',
    mb2_paint='#D8DDDD', mb2_vanity='#27364A', mb2_top='#F2EDE4', mb2_topv='#C8B596',
    # MB1: Statuario + walnut
    mb1_marble='#EEEDEA', mb1_vein='#9C9995', mb1_mgrout='#DFDEDA', mb1_floor2='#3E4A40', mb1_floor2v='#8A978A', mb1_fgrout='#BFC0BA',
    mb1_paint='#B9BDA8', mb1_top='#EEEDEA', mb1_topv='#9C9995',
    # 2F: travertine + crema/emperador + oak
    t2_marble='#E5D8C3', t2_vein='#CCB898', t2_mgrout='#CDBDA2', t2_subway='#EEE5D3', t2_sgrout='#D9CDB8',
    t2_floor1='#E5D8C3', t2_floor2='#6E5444', t2_floor2v='#9A806C', t2_fgrout='#B8A88F',
    t2_paint='#D6D2BC', t2_top='#E9DFCD', t2_topv='#C2AE8E')

# Per-toilet design. accent = the whole shower enclosure, marble floor to ceiling; base = wainscot on the other walls
# (to 4 ft, marble dado rail, paint above); floor = that toilet's floor.
BATH_SCHEMES = {
    'gf':  dict(base='subway_gf', accent='carrara', rail='carrara', van='van_gf', top='top_gf', floor='floor_gf', towel='#F1EEE7'),
    'mb2': dict(base='calacatta', accent='calacatta', rail='calacatta', van='van_mb2', top='top_mb2', floor='floor_mb2', towel='#F1EEE7'),
    'mb1': dict(base='statuario', accent='statuario', rail='statuario', van='walnut', top='top_mb1', floor='floor_mb1', towel='#E9E1D3'),
    't2':  dict(base='subway_t2', accent='crema', rail='crema', van='oak', top='top_t2', floor='floor_t2', towel='#F1EEE7'),
}
WAINSCOT_FT = 4.0

def bath_floor_m(scheme):
    return bath_mats()['floor_' + scheme]

def bathroom_fixtures(u0, u1, v0, v1, fl, wc, basin, shower, bath_wall, vanity=False, heater=None, scheme='mb1', wc_v=None, glass=None, rain=None,
                      niche=None, rail=None, towel_at=None, hooks=None, zone=None, fit=None, openings=(), towel_bar=None):
    """Round 9 toilets. zone = shower enclosure (ua, ub, va, vb) in plan feet: every wall inside it is tiled floor to
    ceiling in the accent tile; the vanity wall gets the feature tile and the rest the base tile to 7 ft (paint above).
    fit = (u, v, facing, niche_w_ft): wall the mixer, hand-shower rail and two-shelf niche go on.
    hooks = (u, v, facing[, 'glass']): towel rail + clothes hooks INSIDE the enclosure on the wall (or fixed glass)
    opposite the shower. openings = [(wall_index, a0, a1, z0_ft, z1_ft)] cut out of the tiling (windows / vents)."""
    M = F.P(); z = FLOOR_Z[fl]; tile_h = WAINSCOT_FT * FT; top_h = CEIL - 0.005
    T = bath_mats(); S = BATH_SCHEMES[scheme]
    t = 0.03
    za, zb_, zva, zvb = zone
    bwall = {'+v': 0, '-v': 1, '+u': 2, '-u': 3}.get(basin[2], 3)

    def in_zone(i, a, b):
        """Is the wall-i interval [a, b] (along its axis) inside the shower enclosure?"""
        if i in (0, 1):
            vw = v0 if i == 0 else v1
            return (zva - 0.01 <= vw <= zvb + 0.01) and a >= za - 0.01 and b <= zb_ + 0.01
        uw = u0 if i == 2 else u1
        return (za - 0.01 <= uw <= zb_ + 0.01) and a >= zva - 0.01 and b <= zvb + 0.01

    def key_of(i, a, b):
        if in_zone(i, a, b): return S['accent']
        return S['base']

    def wm_key(key, i): return T[key + ('_YZ' if i in (0, 1) else '_XZ')]

    def wm(i, pos=None):
        if pos is None:
            pos = ((u0 + u1) / 2) if i in (0, 1) else ((v0 + v1) / 2)
        return wm_key(key_of(i, pos - 0.01, pos + 0.01), i)

    def draw(i, a, b, zlo, zhi, m, off=t, name='btile'):
        if b - a < 0.005 or zhi - zlo < 0.003: return
        holes = [o for o in openings if o[0] == i and o[1] < b and o[2] > a]
        cuts = sorted(set([a, b] + [max(a, min(b, o[1])) for o in holes] + [max(a, min(b, o[2])) for o in holes]))
        for s0, s1 in zip(cuts[:-1], cuts[1:]):
            if s1 - s0 < 0.005: continue
            mid = (s0 + s1) / 2
            spans = [(zlo, zhi)]
            for o in holes:
                if o[1] <= mid <= o[2]:
                    h0, h1 = z + o[3] * FT, z + o[4] * FT
                    spans = [(p, q) for (lo, hi) in spans for (p, q) in ((lo, min(hi, h0)), (max(lo, h1), hi)) if q - p > 0.003]
            for (p, q) in spans:
                if i == 0: box_uv(name, s0, s1, v0, v0 + off, p, q, m)
                elif i == 1: box_uv(name, s0, s1, v1 - off, v1, p, q, m)
                elif i == 2: box_uv(name, u0, u0 + off, s0, s1, p, q, m)
                else: box_uv(name, u1 - off, u1, s0, s1, p, q, m)

    for i in range(4):
        lo, hi = (u0, u1) if i in (0, 1) else (v0, v1)
        zl, zh = ((za, zb_) if i in (0, 1) else (zva, zvb))
        cuts = sorted(set([lo, hi] + [c for c in (zl, zh) if lo < c < hi]))
        for s0, s1 in zip(cuts[:-1], cuts[1:]):
            k = key_of(i, s0, s1)
            full = in_zone(i, s0, s1)
            draw(i, s0, s1, z, z + (top_h if full else tile_h), wm_key(k, i))
            if not full:
                draw(i, s0, s1, z + tile_h, z + CEIL, T['paint_' + scheme + ('_YZ' if i in (0, 1) else '_XZ')], off=0.006, name='bpaint')
                # marble dado rail capping the wainscot
                draw(i, s0, s1, z + tile_h - 0.01, z + tile_h + 0.05, wm_key(S['rail'], i), off=t + 0.018, name='bdado')
                draw(i, s0, s1, z + tile_h + 0.05, z + tile_h + 0.058, wm_key(S['rail'], i), off=t + 0.008, name='bdado2')
    # WC (wall-hung) — wc=(ua, ub, facing)
    ua, ub, fac = wc
    if fac == '+v':
        p = group('wc', (ua + ub) / 2, v0 + 0.1, z, '+v'); wcw = 0; wpos = (ua + ub) / 2
    elif fac == '-v':
        p = group('wc', (ua + ub) / 2, v1 - 0.1, z, '-v'); wcw = 1; wpos = (ua + ub) / 2
    else:
        wv = wc_v if wc_v is not None else ((v0 + v1) / 2 if v1 - v0 < 6 else v0 + 3.8)
        p = group('wc', u1 - 0.1, wv, z, '-u'); wcw = 3; wpos = wv
    F.B(p, 'wc_tank', -0.25, 0.25, -0.05, 0.03, 0.0, 1.1, wm(wcw, wpos))
    F.wc_wallhung(p, y_wall=-0.05)
    F.B(p, 'wc_flush', -0.115, 0.115, -0.058, -0.05, 0.94, 1.08, M['brass'], 0.004, 2)          # dual-flush plate
    F.B(p, 'wc_btn1', -0.095, -0.005, -0.064, -0.058, 0.96, 1.06, M['brass_brushed'], 0.004, 2)
    F.B(p, 'wc_btn2', 0.005, 0.095, -0.064, -0.058, 0.96, 1.06, M['brass_brushed'], 0.004, 2)
    F.geyser(p, length=(0.52 if FULL('geyser') else 0.42), r=(0.17 if FULL('geyser') else 0.15))   # storage geyser above the WC
    F.health_faucet(p, 0.21, -0.05, 0.42)                                                         # bidet spray on the WC side
    o = F.C(p, 'tp_holder', 0.012, 0.13, -0.21, -0.09, 0.70, M['brass'], rot=(0, math.radians(90), 0)); o.location = (-0.21, -0.09, 0.70)
    F.B(p, 'tp_arm', -0.215, -0.205, -0.09, -0.05, 0.695, 0.705, M['brass'])
    F.C(p, 'tp_roll', 0.055, 0.10, -0.21, -0.09, 0.70, mat('paper', (0.95, 0.94, 0.92), 0.8), rot=(0, math.radians(90), 0)).location = (-0.21, -0.105, 0.70)
    if heater:
        hu, hv, hf = heater
        F.bath_heater(group('heater', hu, hv, z + 1.55, hf))
    # wall-hung vanity: drawers, quartz top, vessel basin, tall mixer, round brass mirror
    ba, bb, bf = basin
    if bf == '+v':
        bp = group('basin', (ba + bb) / 2, v0 + 0.03, z, '+v')
    elif bf == '-v':
        bp = group('basin', (ba + bb) / 2, v1 - 0.03, z, '-v')
    else:
        bp = group('basin', u1 - 0.03, (ba + bb) / 2, z, '-u')
    wid = (bb - ba) * FT
    dep = 0.50 if vanity else 0.45
    vb = T[S['van']] if S['van'] in T else M[S['van']]; vt = T[S['top']]
    bx_ = -wid / 4 + 0.05 if vanity else 0.0
    F.B(bp, 'van', -wid / 2, wid / 2, -dep, 0.0, 0.36, 0.80, vb, 0.004, 2)
    F.B(bp, 'van_top', -wid / 2 - 0.01, wid / 2 + 0.01, -dep - 0.02, 0.0, 0.80, 0.83, vt, 0.003, 2)
    nd = 2
    for k in range(nd):
        x0 = -wid / 2 + k * wid / nd + 0.004; x1 = -wid / 2 + (k + 1) * wid / nd - 0.004
        F.B(bp, 'van_drawer', x0, x1, -dep - 0.012, -dep, 0.38, 0.78, vb, 0.003, 2)
        F.B(bp, 'van_pull', (x0 + x1) / 2 - 0.07, (x0 + x1) / 2 + 0.07, -dep - 0.03, -dep - 0.012, 0.72, 0.735, M['brass'], 0.002, 1)
    F.B(bp, 'van_glow', -wid / 2 + 0.03, wid / 2 - 0.03, -dep + 0.04, -0.04, 0.355, 0.36, emit_mat('led_strip', (1.0, 0.80, 0.55), 6))
    F.vessel_basin(bp, bx_, -0.27, 0.83, w=0.48, d=0.36)
    F.basin_mixer(bp, bx_, -0.045, 0.83, tall=True)
    mir = mat('mirror', (0.9, 0.9, 0.9), 0.02, metal=1.0)
    # portrait mirror in a slim aged-brass frame, a linen-shade sconce either side
    mw, mh, mz = 0.50, 0.76, 1.58
    F.B(bp, 'mirror_frame', bx_ - mw / 2 - 0.025, bx_ + mw / 2 + 0.025, -0.035, -0.005, mz - mh / 2 - 0.025, mz + mh / 2 + 0.025, M['brass'], 0.004, 2)
    F.B(bp, 'mirror', bx_ - mw / 2, bx_ + mw / 2, -0.04, -0.03, mz - mh / 2, mz + mh / 2, mir)
    for sx in (-1, 1):
        g = bpy.data.objects.new('sconce_b', None); g.parent = bp; g.location = (bx_ + sx * (mw / 2 + 0.13), 0.0, 1.72); bpy.context.collection.objects.link(g)
        F.sconce(g, on=0.7)
    # hand-towel bar beside the basin (the bath towel hangs inside the shower)
    tb = towel_bar
    if tb:
        tp = group('towelbar', tb[0], tb[1], z, tb[2])
        tm = F.towel_mat('towel10_' + scheme + '_h', hx(S['towel']))
        hem = F.towel_mat('towel10_' + scheme + '_hh', tuple(c * 0.8 for c in hx(S['towel'])))
        for e in (-0.22, 0.22):
            o = F.C(tp, 'tb_post', 0.011, 0.065, e, -0.033, 0.0, M['brass'], verts=16, rot=(math.radians(90), 0, 0)); o.location = (e, -0.033, 1.10)
            F.C(tp, 'tb_rose', 0.022, 0.008, e, 0, 0.0, M['brass'], verts=20, rot=(math.radians(90), 0, 0)).location = (e, -0.004, 1.10)
        F.tube(tp, 'tb_bar', [(-0.23, -0.065, 1.10), (0.23, -0.065, 1.10)], 0.010, M['brass'], seg=16)
        F.C(tp, 'tb_roll', 0.022, 0.30, 0, 0, 0.0, tm, verts=16, rot=(0, math.radians(90), 0)).location = (0, -0.065, 1.105)
        F.B(tp, 'tb_front', -0.15, 0.15, -0.09, -0.066, 0.78, 1.105, tm, 0.01, 3)
        F.B(tp, 'tb_back', -0.15, 0.15, -0.064, -0.042, 0.86, 1.105, tm, 0.01, 3)
        F.B(tp, 'tb_hem', -0.151, 0.151, -0.092, -0.068, 0.81, 0.83, hem, 0.004, 2)
    # shower enclosure: glass, ceiling-mounted rain shower, wall mixer + rail + two-shelf niche, linear drain
    if shower:
        sa, sb, _ = shower
        panels = glass or [(sb - 0.03, sb + 0.01, v0 + 0.1, v0 + (v1 - v0) * 0.62)]
        for (ga, gb, gc, gd) in panels:
            box_uv('shower_glass', ga, gb, gc, gd, z + 0.02, z + 2.05, M['glass'])
            box_uv('shower_fr', ga - 0.01, gb + 0.01, gc, gd, z + 2.05, z + 2.08, M['brass'])
        ru, rv = rain
        hp = group('rain', ru, rv, z, '-u')
        F.C(hp, 'rainhead', 0.15, 0.015, 0, 0, 2.15, M['brass'], verts=48)
        F.C(hp, 'rainarm', 0.011, CEIL - 2.165, 0, 0, 2.165, M['brass'], verts=16)
        F.C(hp, 'rainrose', 0.035, 0.012, 0, 0, CEIL - 0.012, M['brass'], verts=24)
        fu, fv, ff, nw = fit
        np_ = group('niche', fu, fv, z, ff)
        F.niche2(np_, nw * FT, m_box=wm_key(S['accent'], 0 if ff in ('+v', '-v') else 2))
        sp_ = group('shower_set', fu, fv, z, ff)
        F.shower_set(sp_, xr=nw * FT / 2 + 0.09)
        if hooks:
            hk = group('hooks', hooks[0], hooks[1], z, hooks[2])
            F.towel_hooks(hk, towel_col=hx(S['towel']), on_glass=(len(hooks) > 3 and hooks[3] == 'glass'), scheme=scheme)
        # linear drain along the wall under the mixer
        if ff in ('+v', '-v'):
            vv = fv + (0.35 if ff == '+v' else -0.35)
            box_uv('drain', za + 0.3, zb_ - 0.3, vv - 0.08, vv + 0.08, z + 0.001, z + 0.004, M['brass_brushed'])
        else:
            uu = fu + (0.35 if ff == '+u' else -0.35)
            box_uv('drain', uu - 0.08, uu + 0.08, zva + 0.3, zvb - 0.3, z + 0.001, z + 0.004, M['brass_brushed'])
    F.downlight(W((u0 + u1) / 2, (v0 + v1) / 2, z + CEIL), energy=60)
    F.downlight(W((za + zb_) / 2, (zva + zvb) / 2, z + CEIL), energy=35)       # wet-rated downlight over the shower
    light_area('bath_fill', W((u0 + u1) / 2, (v0 + v1) / 2, z + CEIL - 0.01), size=(0.5, 0.5), energy=90, color=(1.0, 0.88, 0.72))
