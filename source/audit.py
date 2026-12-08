import json
PL = json.load(open('viz/plan.json')); FP = json.load(open('viz/footprints.json'))
SIDE = {'d_gbed': -1, 'd_gtoil': 1, 'd_kback': 1, 'd_main': -1, 'd_par': -1, 'd_mas': 1, 'd_mtoil': -1, 'd_off': -1}
TALL = {'wardrobe', 'crockery', 'k_pantry', 'fridge', 'laundry', 'inverter', 'pooja', 'sideboard'}
def ov(a, b):
    return min(a[1], b[1]) - max(a[0], b[0]) > 0.05 and min(a[3], b[3]) - max(a[2], b[2]) > 0.05
for d in PL['doors']:
    s = SIDE[d['name']]
    if d['along'] == 'u':
        L = d['u1'] - d['u0']; zone = (d['u0'], d['u1'], d['v1'], d['v1'] + L) if s > 0 else (d['u0'], d['u1'], d['v0'] - L, d['v0'])
    else:
        L = d['v1'] - d['v0']; zone = (d['u1'], d['u1'] + L, d['v0'], d['v1']) if s > 0 else (d['u0'] - L, d['u0'], d['v0'], d['v1'])
    for f in FP:
        if f['fl'] == d['fl'] and f['kind'] not in ('rug', 't_rug') and ov(zone, (f['u0'], f['u1'], f['v0'], f['v1'])):
            print('DOOR SWING', d['name'], 'hits', f['kind'], f['label'])
for w in PL['windows']:
    zone = (w['u0'], w['u1'], w['v0'] - 1.5, w['v1'] + 1.5)
    for f in FP:
        if f['fl'] == w['fl'] and f['kind'] in TALL and ov(zone, (f['u0'], f['u1'], f['v0'], f['v1'])):
            print('WINDOW BLOCKED', w['name'], 'by', f['kind'], f['label'])
print('audit done')
