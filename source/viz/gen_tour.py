"""Build tour.json: scenes, hotspots, minimap rooms."""
import json, math, sys
sys.path.insert(0, '/tmp/claude-0/s/502535891025/scratchpad/viz')
FT = 0.3048
# keep in sync with tour.py PANOS
PANOS = {
    'living':     (0, 11.6, 29.0, 1.5, 'Living room', (18.0, 33.0)),
    'dining':     (0, 10.9, 17.2, 1.5, 'Dining', (19.5, 16.0)),
    'kitchen':    (0, 15.8, 5.0, 1.5, 'Kitchen', (19.5, 3.0)),
    'understair': (0, 7.6, 16.6, 1.5, 'Under-stair storage', (2.0, 13.0)),
    'guest':      (0, 8.9, 7.8, 1.5, 'Guest bedroom', (4.75, 10.0)),
    'backyard':   (0, 9.0, -3.5, 1.6, 'Backyard', (16.0, -7.5)),
    'lounge':     (1, 11.0, 15.6, 1.5, 'First-floor landing', (17.0, 16.0)),
    'parents':    (1, 9.0, 4.5, 1.5, 'Master Bedroom 2', (4.8, 10.3)),
    'master':     (1, 13.0, 33.6, 1.5, 'Master Bedroom 1', (19.5, 27.3)),
    'mbath':      (1, 6.0, 29.8, 1.5, 'Master Bedroom 1 toilet', (6.5, 26.6)),
    'balcony':    (1, 4.4, 37.6, 1.5, 'Balcony', (4.4, 45.0)),
    'office':     (2, 5.8, 5.5, 1.5, 'Office and gym', (9.0, 4.4)),
    'terrace':    (2, 11.5, 33.0, 1.6, 'Terrace', (12.0, 40.0)),
    'pooja':      (2, 3.0, 28.0, 1.5, 'Pooja cabin (terrace)', (2.8, 32.5)),
    'mdress':     (1, 15.0, 23.3, 1.5, 'Master Bedroom 1: wardrobe', (16.0, 20.4)),
    'pdress':     (1, 15.4, 7.3, 1.5, 'Master Bedroom 2: wardrobes', (15.5, 10.8)),
    'gbath':      (0, 5.2, 22.0, 1.5, 'Ground-floor toilet', (4.2, 24.2)),
    'pbath':      (1, 16.0, 3.2, 1.5, 'Master Bedroom 2 toilet', (19.55, 2.8)),
    'bath2':      (2, 15.6, 2.6, 1.5, 'Second-floor toilet', (19.55, 2.5)),
    'terrace2':   (2, 9.9, 26.9, 1.6, 'Terrace: covered area outside the pooja cabin', (5.8, 29.2)),
}
# links: from -> [(to, target_u, target_v, target_height_m_above_this_floor)]
LINKS = {
    'living': [('dining', 14.0, 20.5, 1.0), ('understair', 8.9, 20.5, 1.0), ('gbath', 8.4, 20.3, 1.2)],
    'dining': [('living', 14.5, 25.5, 1.0), ('kitchen', 16.0, 10.2, 1.0), ('understair', 6.0, 15.6, 0.9), ('lounge', 6.5, 12.2, 2.4), ('guest', 10.75, 10.2, 1.0)],
    'kitchen': [('dining', 15.8, 10.4, 1.0), ('backyard', 16.2, -0.4, 1.0)],
    'backyard': [('kitchen', 16.2, 0.0, 1.0)],
    'understair': [('dining', 12.0, 17.0, 1.0), ('guest', 10.75, 10.2, 1.0), ('lounge', 6.0, 12.2, 2.6), ('gbath', 7.0, 19.6, 1.0)],
    'guest': [('understair', 10.75, 10.2, 1.0)],
    'lounge': [('dining', 16.5, 17.0, -1.5), ('parents', 11.15, 10.55, 1.0), ('master', 10.9, 20.2, 1.0), ('office', 5.0, 12.0, 2.4)],
    'parents': [('lounge', 11.15, 10.55, 1.0), ('pdress', 15.4, 7.3, 1.0)],
    'master': [('lounge', 10.9, 20.2, 1.0), ('mbath', 8.95, 31.35, 1.0), ('balcony', 8.95, 33.9, 1.0), ('mdress', 15.0, 23.3, 1.0)],
    'mbath': [('master', 8.95, 31.35, 1.0)],
    'balcony': [('master', 8.95, 33.9, 1.0)],
    'office': [('lounge', 10.4, 10.6, 0.6), ('terrace', 11.6, 10.6, 1.2), ('bath2', 12.5, 3.8, 1.0)],
    'terrace': [('office', 11.7, 22.0, 1.0), ('pooja', 5.8, 29.2, 1.0), ('terrace2', 9.9, 26.9, 1.0)],
    'pooja': [('terrace2', 5.8, 29.2, 1.0)],
    'mdress': [('master', 13.0, 33.6, 1.0), ('lounge', 10.9, 20.2, 1.0)],
    'pdress': [('parents', 9.0, 4.5, 1.0), ('pbath', 14.75, 5.8, 1.0)],
    'gbath': [('understair', 7.0, 19.6, 1.0)],
    'pbath': [('pdress', 14.75, 5.8, 1.0)],
    'bath2': [('office', 12.5, 3.8, 1.0)],
    'terrace2': [('pooja', 5.8, 29.2, 1.0), ('terrace', 11.5, 33.0, 1.0), ('office', 11.7, 22.0, 1.0)],
}
UPDOWN = {('dining', 'lounge'): 'Up to', ('understair', 'lounge'): 'Up to', ('lounge', 'office'): 'Up to',
          ('lounge', 'dining'): 'Down to', ('office', 'lounge'): 'Down to'}

# authored in the old (mirrored) frame -> real house: u' = 19.55 - u
MU = lambda u: round(19.55 - u, 3)
PANOS = {k: (fl, MU(u), v, eh, t, (MU(lk[0]), lk[1])) for k, (fl, u, v, eh, t, lk) in PANOS.items()}
LINKS = {k: [(to, MU(tu), tv, th) for (to, tu, tv, th) in L] for k, L in LINKS.items()}


def yaw_to(u, v, tu, tv):
    dx = tv - v; dy = tu - u
    return round(math.degrees(math.atan2(-dy, dx)), 1)


scenes = {}
for k, (fl, u, v, eh, title, look) in PANOS.items():
    hs = []
    for (to, tu, tv, th) in LINKS[k]:
        dist = math.hypot(tu - u, tv - v) * FT
        pitch = round(math.degrees(math.atan2(th - eh, max(dist, 0.3))), 1)
        verb = UPDOWN.get((k, to), 'Go to')
        hs.append(dict(to=to, yaw=yaw_to(u, v, tu, tv), pitch=pitch, text=f'{verb} {PANOS[to][4].lower() if verb != "Go to" else PANOS[to][4]}'))
    scenes[k] = dict(title=title, fl=fl, u=u, v=v, yaw=yaw_to(u, v, *look), hs=hs)

# minimap rooms per floor (u0,u1,v0,v1,name)
from plans import ROOMS
rooms = {fl: [[MU(r[1]), MU(r[0]), r[2], r[3], r[4].split('\n')[0].split('  ')[0].capitalize()] for r in ROOMS[fl] if r[4]] for fl in ROOMS}
json.dump(dict(scenes=scenes, rooms=rooms), open('/tmp/claude-0/s/502535891025/scratchpad/site/tour.json', 'w'), indent=0)
print(json.dumps(scenes['dining'], indent=0)[:600])
print({fl: [r[4] for r in rooms[fl]] for fl in rooms})
