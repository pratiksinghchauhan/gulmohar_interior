"""2D furnished plans (north up, east right) from plan.json + footprints.json."""
import json, math, os
SUF = '_f' if os.environ.get('GVAR') == 'f' else ('_b' if os.environ.get('GBUDGET') == '1' else '')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Arc, Polygon, FancyBboxPatch

BASE = '/tmp/claude-0/s/502535891025/scratchpad/'
PL = json.load(open(BASE + f'viz/plan{SUF}.json'))
FP = json.load(open(BASE + f'viz/footprints{SUF}.json'))

INK = '#3b342c'; WALL = '#4a4038'; ACC = '#9c7a4a'; SAGE = '#8d9a7c'
FILL = {
    'sofa': '#d9ccb6', 'armchair': '#c8cfbb', 'bed': '#e6dccb', 'wardrobe': '#d8c8ad', 'crockery': '#d8c8ad',
    'sideboard': '#d8c8ad', 'k_north': '#d8c8ad', 'k_rear': '#d8c8ad', 'k_south_base': '#d8c8ad', 'k_pantry': '#c6cdb7',
    'fridge': '#c9c9c9', 'pooja': '#ead9a8', 'rug': '#efe6d6', 't_rug': '#efe6d6', 'dining_table': '#c9a979',
    'coffee': '#e3d8c6', 'tv_console': '#c9a979', 'desk': '#b89366', 'inverter': '#bfbfbf', 'laundry': '#c9c9c9',
    'ustair': '#d8c8ad', 'wet_kitchen': '#d8c8ad', 'sofabed': '#c8ccd2', 't_sofa': '#d9ccb6',
}
SKIP_LABEL = {'t_rug', 'dchair', 'ns', 'k_wall1', 'k_wall2', 'k_south_wall', 'fridge_loft', 'rug', 'side', 'ochair', 't_chair', 'bal_chair', 'armchair'}
DASHED = {'k_wall1', 'k_wall2', 'k_south_wall', 'fridge_loft'}

# room rectangles (u0,u1,v0,v1,name)
ROOMS = {
    0: [(8.65, 19.55, 22.0, 34.6, 'LIVING'), (10.4, 19.55, 10.4, 22.0, 'DINING  (double-height void)'),
        (12.7, 19.55, 0, 10.0, 'KITCHEN'), (0, 12.3, 0, 10.0, 'GUEST BEDROOM'), (0, 8.25, 19.8, 24.2, 'TOILET'),
        (0, 8.25, 24.6, 41.0, 'CAR PARKING\nGrand Vitara 15\'x5.9\''), (0, 9.05, 10.4, 19.4, ''), (8.65, 10.4, 10.4, 22.0, ''), (9.05, 12.3, 10.4, 10.4, ''),
        (0, 19.55, -9.0, -0.75, 'BACKYARD\nfully covered\n+ wet kitchen')],
    1: [(0, 12.95, 0, 10.3, 'MASTER BEDROOM 2'), (13.25, 19.55, 0, 5.6, 'TOILET'), (13.25, 19.55, 6.0, 10.8, 'WARDROBES'),
        (9.15, 14.55, 11.2, 20.0, 'LANDING'), (9.15, 19.55, 20.4, 39.7, 'MASTER BEDROOM 1'), (0, 8.75, 26.6, 32.4, 'MASTER 1 TOILET'),
        (0, 8.75, 32.9, 39.7, 'BALCONY'), (0, 8.75, 19.4, 26.1, 'PASSAGE'), (14.55, 19.55, 11.2, 20.0, 'VOID\n(open to dining)')],
    2: [(0, 12.35, 0, 10.4, 'OFFICE + GYM'), (12.75, 19.55, 0, 5.0, 'TOILET'), (12.75, 19.55, 5.4, 10.4, 'WALK-IN STORE'),
        (14.65, 19.55, 10.8, 20.0, 'VOID + SKYLIGHT'), (0, 19.55, 26.5, 40.0, 'TERRACE'), (0.15, 5.6, 26.65, 32.5, 'POOJA CABIN'), (9.15, 14.25, 10.8, 26.0, 'LOBBY'), (14.25, 19.55, 20.4, 26.5, ''), (0, 8.95, 10.8, 26.1, 'STAIR')],
}
# door swing side: +1 = opens toward +v (or +u for along v), -1 toward -v
DOOR_SIDE = {'d_gbed': -1, 'd_gtoil': 1, 'd_kback': -1, 'd_main': -1, 'd_par': -1, 'd_mas': 1, 'd_mtoil': -1, 'd_off': -1}
FIXTURES = {  # (kind, u, v) or ('shower', u0,u1,v0,v1) / ('vanity', u0,u1,v0,v1)
    0: [('wc', 4.15, 23.5), ('vanity', 6.25, 8.15, 22.72, 24.2), ('shower', 0, 2.35, 19.8, 22.5),
        ('sink', 13.6, 2.6), ('hob', 18.55, 4.75), ('sink', 15.8, -7.5)],
    1: [('wc', 18.9, 4.2), ('vanity', 13.35, 15.3, 0, 1.48), ('shower', 16.45, 19.55, 0, 3.3),
        ('wc', 4.45, 27.3), ('vanity', 5.9, 8.6, 26.6, 28.2), ('shower', 0, 3.35, 26.6, 30.2)],
    2: [('wc', 18.9, 3.95), ('vanity', 12.85, 14.65, 0, 1.48), ('shower', 16.3, 19.55, 0, 2.9)],
}
LABEL_AT = {'LIVING': (27.0, 11.2), 'DINING  (double-height void)': (16.0, 10.95), 'GUEST BEDROOM': (5.0, 9.45),
            'KITCHEN': (6.0, 16.3), 'MASTER BEDROOM 2': (5.0, 9.4), 'MASTER BEDROOM 1': (32.8, 11.6), 'MASTER 1 TOILET': (31.0, 5.0), 'BALCONY': (38.3, 4.4), 'WARDROBES': (7.2, 15.6), 'TOILET': (1.9, 16.6), 'BACKYARD\nfully covered\n+ wet kitchen': (-4.9, 6.5), 'TERRACE': (36.0, 4.0)}
SHORT = {'Deep pull-out: dinner sets / big vessels': 'Deep pull-outs', 'Low pull-out: festive/ occasional items': 'Low pull-outs',
         'Laundry: front-load W/M + detergent cabinet': 'Washer +\ncabinet', 'Inverter + batteries (louvered)': 'Inverter\n(louvered)',
         'Appliance counter (microwave, air fryer)': 'Appliance counter', 'Tall pantry 18" deep': 'Tall pantry 18"',
         'Crockery display (glass)': 'Glass crockery', 'Crockery sideboard (drawers)': 'Crockery sideboard',
         'Wet kitchen: utensil sink + dishwasher + drying': 'Wet kitchen: sink + dishwasher',
         'Floating TV console (fluted oak)': 'TV console (your TV)', 'Slim shoe console 9"': 'Shoe console',
         'Hob counter 7\'6" (drawers)': 'Hob counter 7\'6"', 'Fridge (end of run)': 'Fridge',
         'Walk-in: hanging + shelves': 'Hanging + shelves', 'Walk-in: seasonal storage': 'Seasonal storage',
         'Gym mirror + yoga zone': '', 'Hand-wash on kitchen wall': 'Hand-\nwash', 'Tall cupboard + full-length mirror shutter': 'Cupboard\n+ mirror', 'Wall-hung study desk + overhead cabinets': 'Study desk', 'Swivel chair': 'Chair', 'Counter runs to the wall: sink in the corner, microwave at the end': 'Counter to the wall, wall units over', 'Bay window seat 24" deep (in the window)': '', 'Sliding wardrobe 6\'8" (21" deep)': 'Sliding wardrobe 6\'8"'}
FLOOR_NAMES = {0: 'GROUND FLOOR', 1: 'FIRST FLOOR', 2: 'SECOND FLOOR + TERRACE'}


def R(ax, u0, u1, v0, v1, **kw):
    ax.add_patch(Rectangle((v0, u0), v1 - v0, u1 - u0, **kw))


def ft_in(x):
    f = int(x); i = round((x - f) * 12)
    if i == 12: f, i = f + 1, 0
    return f"{f}'{i}\""


def draw(fl, out):
    fig, ax = plt.subplots(figsize=(16, 8.6), dpi=150)
    ax.set_aspect('equal'); ax.axis('off')
    vmin = -9.5 if fl == 0 else -1.5
    ax.set_xlim(vmin, 42.5); ax.set_ylim(23.5, -3.5)  # inverted: model frame is the N-S mirror of the real house
    # tile floor tint
    for (u0, u1, v0, v1, n) in ROOMS[fl]:
        col = '#f6f1e8'
        if 'TOILET' in n: col = '#eceae6'
        if n.startswith('BALCONY') or n.startswith('TERRACE') or (fl == 2 and n == '' ): col = '#efe4d2'
        if 'PARKING' in n: col = '#e6e6e3'
        if 'BACKYARD' in n: col = '#e3ead8'
        if 'VOID' in n: col = '#ffffff'
        R(ax, u0, u1, v0, v1, fc=col, ec='none', zorder=0)
        if n:
            lx, ly = LABEL_AT.get(n, ((v0 + v1) / 2, (u0 + u1) / 2))
            if not (v0 <= lx <= v1 and u0 <= ly <= u1): lx, ly = (v0 + v1) / 2, (u0 + u1) / 2  # override belongs to another floor's room
            if n.startswith('DINING'): n = 'DINING'
            ax.text(lx, ly, n, ha='center', va='center',
                    fontsize=8, color=ACC, weight='bold', zorder=6, family='serif', alpha=0.9)
            if 'BACKYARD' not in n and 'VOID' not in n and 'PARKING' not in n and n not in ('PASSAGE', 'STAIR'):
                ax.text(lx, ly + 0.7,
                        f"{ft_in(v1 - v0)} x {ft_in(u1 - u0)}", ha='center', va='center', fontsize=6.5, color=ACC, zorder=6)
    # backyard pergola
    if fl == 0:
        R(ax, 0.1, 19.45, -8.9, -0.85, fc='none', ec=ACC, lw=0.8, ls='--', zorder=2)
        ax.text(-4.8, 11.9, ('whole yard under MS frame + polycarbonate roof' if SUF else 'whole yard under steel + polycarbonate roof'), fontsize=5.5, color=ACC, ha='center')
        ax.add_patch(Rectangle((24.8, 0.9), 15.0, 5.9, fc='none', ec='#8a8a8a', lw=0.8, ls=':', zorder=3))
        ax.text(32.3, 7.4, 'keep 2 ft clear on driver side', fontsize=6, color='#666', ha='center')
        ax.text(39.5, 3.8, 'EV\npoint', fontsize=6, color='#666', ha='center')
    # stairs
    st = (0, 9.05, 10.4, 14.0) if fl == 0 else None
    def stair_lines(fl):
        r = 0
        for k in range(8):
            u = 9.05 - k * (9.05 - 3.25) / 7
            ax.plot([10.4, 14.0], [u, u], color='#9a9188', lw=0.7, zorder=3)
        for k in range(8):
            v = 14.2 + k * (19.4 - 14.2) / 7
            ax.plot([v, v], [0, 3.35], color='#9a9188', lw=0.7, zorder=3)
        ax.annotate('', xy=(15.5, 1.6), xytext=(12.2, 8.2), arrowprops=dict(arrowstyle='->', color='#9a9188', lw=0.8,
                    connectionstyle='angle,angleA=0,angleB=90'), zorder=3)
        ax.text(12.2, 6.0, 'UP', fontsize=6, color='#9a9188', ha='center', rotation=90)
    if fl in (0, 1, 2):
        stair_lines(fl)
    # walls
    for w in PL['walls']:
        if w['fl'] != fl: continue
        if w.get('h') == 0.0: continue
        u0, u1, v0, v1 = w['u0'], w['u1'], w['v0'], w['v1']
        low = w.get('h') is not None and w['h'] < 1.5
        along_u = (u1 - u0) >= (v1 - v0)
        a0, a1 = (u0, u1) if along_u else (v0, v1)
        cuts = sorted([(o[0], o[1]) for o in w['ops'] if o[2] < 3.0]) if w['ops'] else []
        cur = a0; segs = []
        for (a, b) in cuts:
            segs.append((cur, a)); cur = b
        segs.append((cur, a1))
        for (a, b) in segs:
            if b - a <= 1e-3: continue
            wc = '#9a7150' if w.get('prefab') else ('#b8afa5' if low else WALL)
            if along_u: R(ax, a, b, v0, v1, fc=wc, ec='none', zorder=4)
            else: R(ax, u0, u1, a, b, fc=wc, ec='none', zorder=4)
        # high windows / openings with sill >= 3ft: thin lines
        for o in w['ops']:
            if o[2] >= 3.0:
                if along_u: R(ax, o[0], o[1], v0, v1, fc='white', ec=INK, lw=0.6, zorder=5)
                else: R(ax, u0, u1, o[0], o[1], fc='white', ec=INK, lw=0.6, zorder=5)
    # windows (full)
    for wd in PL['windows']:
        if wd['fl'] != fl: continue
        u0, u1, v0, v1 = wd['u0'], wd['u1'], wd['v0'], wd['v1']
        R(ax, u0, u1, v0, v1, fc='white', ec=INK, lw=0.6, zorder=5)
        vc = (v0 + v1) / 2
        ax.plot([vc, vc], [u0, u1], color='#6c8fb3', lw=1.2, zorder=6)
        ax.text(vc + (-0.9 if v0 < 1 else 0.9), (u0 + u1) / 2, f"W {ft_in(u1 - u0)}\nsill {ft_in(wd['sill'])}", fontsize=5.2,
                color='#4f6f8f', ha='center', va='center', rotation=90, zorder=7)
    # doors
    for d in PL['doors']:
        if d['fl'] != fl: continue
        u0, u1, v0, v1 = d['u0'], d['u1'], d['v0'], d['v1']
        side = DOOR_SIDE.get(d['name'], 1)
        if d['along'] == 'u':
            L = u1 - u0; hu = u0 if d['hinge'] == 'a0' else u1; vf = v1 if side > 0 else v0
            tip_u = hu
            ax.plot([vf, vf + side * L], [hu, hu], color=INK, lw=1.0, zorder=6)
            th1, th2 = (0, 90) if (side > 0 and d['hinge'] == 'a0') else (270, 360) if (side > 0) else (90, 180) if d['hinge'] == 'a0' else (180, 270)
            ax.add_patch(Arc((vf, hu), 2 * L, 2 * L, theta1=th1, theta2=th2, color=INK, lw=0.5, ls='--', zorder=6))
        else:
            L = v1 - v0; hv = v0 if d['hinge'] == 'a0' else v1; uf = u1 if side > 0 else u0
            ax.plot([hv, hv], [uf, uf + side * L], color=INK, lw=1.0, zorder=6)
            th1, th2 = (0, 90) if (side > 0 and d['hinge'] == 'a0') else (90, 180) if side > 0 else (270, 360) if d['hinge'] == 'a0' else (180, 270)
            ax.add_patch(Arc((hv, uf), 2 * L, 2 * L, theta1=th1, theta2=th2, color=INK, lw=0.5, ls='--', zorder=6))
    # furniture
    for f in FP:
        if f['fl'] != fl: continue
        u0, u1, v0, v1 = f['u0'], f['u1'], f['v0'], f['v1']
        k = f['kind']
        fc = FILL.get(k, '#e9e1d3')
        ls = '--' if k in DASHED else '-'
        if k in DASHED: fc = 'none'
        z = 2 if k in ('rug', 't_rug') else 5
        ax.add_patch(FancyBboxPatch((v0, u0), v1 - v0, u1 - u0, boxstyle='round,pad=0,rounding_size=0.15', fc=fc, ec=INK,
                                    lw=0.55, ls=ls, zorder=z, alpha=0.95))
        if k == 'bed':
            # pillows at head (south, u0)
            w = v1 - v0
            for i in range(2):
                R(ax, u0 + 0.35, u0 + 1.6, v0 + 0.3 + i * (w - 0.6) / 2 + 0.1, v0 + 0.3 + (i + 1) * (w - 0.6) / 2 - 0.1, fc='white', ec=INK, lw=0.4, zorder=6)
            R(ax, u0 + 2.6, u1, v0, v1, fc='#d8cbb3', ec=INK, lw=0.4, zorder=6, alpha=0.6)
        if k == 'dining_table':
            ax.add_patch(plt.Circle(((v0 + v1) / 2, (u0 + u1) / 2), 0.45, fc='none', ec=ACC, lw=0.6, zorder=7))
        if k not in SKIP_LABEL and f['label']:
            lab = SHORT.get(f['label'], f['label'])
            if not lab: continue
            vert = (u1 - u0) > (v1 - v0) * 1.6 and (v1 - v0) < 3
            dv = 1.4 if lab.startswith('Counter to the wall') else (-0.75 if lab.startswith('Bay seat') else 0.0)
            ax.text((v0 + v1) / 2 + dv, (u0 + u1) / 2, lab, fontsize=5.3, color=INK, ha='center', va='center',
                    rotation=90 if vert else 0, zorder=8, wrap=True)
    # fixtures
    for fx in FIXTURES.get(fl, []):
        if fx[0] == 'wc':
            ax.add_patch(matplotlib.patches.Ellipse((fx[2], fx[1]), 1.2, 1.5, fc='white', ec=INK, lw=0.5, zorder=6))
        elif fx[0] == 'basin':
            ax.add_patch(matplotlib.patches.Ellipse((fx[2], fx[1]), 1.4, 1.1, fc='white', ec=INK, lw=0.5, zorder=6))
        elif fx[0] == 'sink':
            R(ax, fx[1] - 0.7, fx[1] + 0.7, fx[2] - 0.9, fx[2] + 0.9, fc='#dcdcdc', ec=INK, lw=0.5, zorder=7)
        elif fx[0] == 'hob':
            for du in (-0.45, 0.45):
                for dv in (-0.6, 0.6):
                    ax.add_patch(plt.Circle((fx[2] + dv, fx[1] + du), 0.3, fc='none', ec=INK, lw=0.5, zorder=7))
        elif fx[0] == 'vanity':
            u0, u1, v0, v1 = fx[1:]
            R(ax, u0, u1, v0, v1, fc='#d8c8ad', ec=INK, lw=0.5, zorder=6)
            ax.add_patch(matplotlib.patches.Ellipse(((v0 + v1) / 2, (u0 + u1) / 2), 0.9, 1.1, fc='white', ec=INK, lw=0.5, zorder=7))
        elif fx[0] == 'shower':
            u0, u1, v0, v1 = fx[1:]
            R(ax, u0, u1, v0, v1, fc='#e4eef4', ec='#6c8fb3', lw=0.6, zorder=3)
            ax.text((v0 + v1) / 2, (u0 + u1) / 2, 'glass\nshower', fontsize=5, color='#4f6f8f', ha='center', va='center', zorder=7)
    # pooja / void markers
    if fl == 0:
        ax.text(18.6, 20.5, 'skylight void above', fontsize=6, color='#6d6258', ha='center', zorder=9, style='italic')
        ax.annotate('MAIN\nENTRY', xy=(35.5, 11.05), xytext=(38.5, 11.05), fontsize=6.5, color=ACC, ha='center', va='center',
                    arrowprops=dict(arrowstyle='->', color=ACC), zorder=9)
        if SUF == '_f':   # round 8: solid kitchen wall, open entrance without doors
            ax.text(10.75, 15.7, 'open, no door', fontsize=5, color='#6d6258', ha='center', va='center', rotation=90, zorder=9, style='italic')
        else:
            R(ax, 12.7, 19.55, 10.05, 10.35, fc='#cfe0ea', ec='#6c8fb3', lw=0.6, zorder=6)
            ax.text(10.75, 13.6, 'fluted-glass slider', fontsize=5, color='#4f6f8f', ha='center', va='center', rotation=90, zorder=9)
    if fl == 2:
        for r in [(9.15, 14.25, 14.8, 31.5), (14.25, 19.55, 20.4, 31.5), (5.85, 9.15, 26.5, 31.5)]:
            R(ax, *r, fc='none', ec=ACC, lw=0.8, ls='--', zorder=2)
        ax.text(23.0, 17.2, 'covered half: removable canvas shade\n+ roll-down blinds (no fixed roof)', fontsize=6, color=ACC, ha='center', zorder=9)
        ax.text(34.5, 8.0, 'open half: plants only\n(no seating, rain)', fontsize=6, color=ACC, ha='center', zorder=9)
    if fl == 1:
        ax.plot([11.2, 20.0], [14.55, 14.55], color='#6c8fb3', lw=1.6, zorder=6)
        ax.text(15.6, 14.0, 'glass railing', fontsize=5.5, color='#4f6f8f', ha='center', zorder=9)
    # overall dims
    def dim(x0, x1, y, txt):
        ax.annotate('', xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle='<->', color='#8c8279', lw=0.6))
        ax.text((x0 + x1) / 2, y + 0.9, txt, fontsize=6.5, color='#6d6258', ha='center')
    front = {0: 34.6, 1: 39.7, 2: 40.0}[fl]
    dim(0, front, 21.6, f"{ft_in(front)} (clear, rear wall to front)")
    ax.annotate('', xy=(vmin + 0.6, 0), xytext=(vmin + 0.6, 19.55), arrowprops=dict(arrowstyle='<->', color='#8c8279', lw=0.6))
    ax.text(vmin + 0.2, 9.8, "19'7\" clear", fontsize=6.5, color='#6d6258', rotation=90, va='center', ha='right')
    # compass
    cx, cy = 41.2, -1.0
    ax.annotate('', xy=(cx, cy - 1.6), xytext=(cx, cy + 0.4), arrowprops=dict(arrowstyle='-|>', color=INK, lw=1))
    ax.text(cx, cy - 1.9, 'N', ha='center', fontsize=9, weight='bold', color=INK)
    ax.text(cx + 1.2, cy + 0.2, 'E = road', fontsize=5.5, color='#6d6258', ha='left')
    ax.text(vmin + 0.2, -2.9, FLOOR_NAMES[fl] + ({'_b': '  ·  BUDGET VERSION', '_f': '  ·  FINAL VERSION'}.get(SUF, '')), fontsize=13, family='serif', color=INK, weight='bold')
    ax.text(vmin + 0.2, -1.8, 'Furnished layout, as built (same as the booklet drawing, road at the bottom of the booklet page). Villament: both side walls shared. Feet-inches, clear inside walls. Rear/backyard = WEST, road = EAST.',
            fontsize=6.5, color='#6d6258')
    fig.savefig(out, bbox_inches='tight', facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    for fl in (0, 1, 2):
        draw(fl, BASE + f'final{SUF}/plan_{fl}.png')
    print('ok')
