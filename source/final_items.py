"""Final (combined) version: the budget list with the full-spec items the owner chose (round 7), the round-7 design
changes, and a PHASE for every line so the money goes out in three smaller tranches.
Phases: 1 = while the builder is still on site (civil / plumbing / electrical / tiling decisions; cheap now, costly later)
        2 = before moving in (joinery, ceilings, paint, kitchen, beds, toilets, essentials)
        3 = after moving in (furniture upgrades, decor, outdoor and comfort items; spread over 6-18 months)
Items are copied from costs.json (F) or costs_budget.json (B) by name, so prices and sources stay in one place."""
import json
D = '/tmp/claude-0/s/502535891025/scratchpad/'
_F = json.load(open(D + 'costs.json'))['items']
_B = json.load(open(D + 'costs_budget.json'))['items']
R = []

def take(src, room, item_, phase, **over):
    item = item_
    L = _F if src == 'F' else _B
    m = [r for r in L if r['room'] == room and r['item'] == item]
    assert len(m) == 1, (src, room, item, len(m))
    r = dict(m[0]); r['phase'] = phase; r['pick'] = 'full' if src == 'F' else 'budget'
    r.update(over)
    if 'qty' in over or 'rate' in over: r['amount'] = round(r['qty'] * r['rate'])
    R.append(r)

def new(room, item, spec, qty, unit, rate, basis, phase, src=None):
    R.append(dict(room=room, item=item, spec=spec, qty=qty, unit=unit, rate=rate, amount=round(qty * rate), basis=basis, src=src, phase=phase, pick='new'))

W = 'Whole house'
CP = 'Jaquar single-lever set in brushed gold: concealed diverter + shower mixer, hand shower on a slide rail, overhead shower, tall basin mixer, health faucet. The concealed body goes into the wall while the builder is on site'
take('B', W, 'Floor tile upgrade', 1)
take('F', W, 'Granite stair treads upgrade', 1)
take('B', W, 'Anti-skid toilet floor tiles', 1)
take('B', W, 'Accent wall tiles (toilets)', 1, spec='One accent wall per toilet, the shower wall: soft clay-pink (GF), soft blue (MB2), sage (MB1), charcoal (2F); extra over the builder tile')
take('B', W, 'Stone-look base wall tiles (toilets)', 1, spec='The SAME light warm greige 300x600 matt on the other walls of all four toilets (lighter than the earlier beige); small extra over the builder tile')
take('B', W, 'Stair railing + stair-well guards', 1)
take('F', W, 'Door frames + architraves', 1)
new(W, 'Electrical points during construction', 'Light-point layout for the false ceilings, inverter circuit, AC points + copper pre-piping for the 3 later ACs, geyser 16 A points, dishwasher point in the backyard, hand-wash plumbing', 1, 'lot', 22000, 'est', 1)
take('B', W, 'Inverter wiring + trolley', 1)
new(W, 'Two-shelf shower niches', 'Built by the tiler in all four showers: 2 ft wide, two quartz shelves (shampoo, conditioner, body wash; soap and loofah above), LED strip, brass edge', 4, 'no', 4000, 'est', 1)
new(W, 'Towel rails + robe hooks by every shower', 'On the dry wall just outside the shower glass: 60 cm brushed-gold towel rail at 4 ft + 3 robe hooks at 5\'5", in all four toilets', 4, 'set', 3500, 'est', 2)
new(W, 'False ceilings with cove lighting', 'Gypsum peripheral drop + warm LED cove: living, guest room, both master bedrooms, office (prices from the full list)', 1, 'lot', 19180 + 17220 + 18760 + 28000 + 17920, 'rate', 2,
    'https://aecord.com/blog/gypsum-false-ceiling-cost-per-sq-ft-india-2026')
take('F', W, 'COB downlights', 2)
take('F', W, 'Electrician labour (lights, fans, coves)', 2)
new(W, 'Wall moulding panels', 'Painted MDF/PU beading panels on the bed walls (guest, both master bedrooms) and the office desk wall', 4, 'wall', 6000, 'est', 2)
take('B', W, 'Paint', 2)
take('B', W, 'Inverter', 2)
take('B', W, 'Inverter batteries', 2)
take('B', W, 'BLDC ceiling fans', 2)
take('B', W, 'Split ACs (Master Bedrooms 1 + 2)', 2)
take('B', W, 'AC installation + copper', 2)
take('B', W, 'Curtain rods + tracks', 2)
take('B', W, 'Transport, carpenter misc, hardware top-ups', 2)
take('B', W, 'Decor allowance', 3)

LV = 'Living'
take('F', LV, '3-seater sofa 7\'10"', 2)
take('B', LV, 'Wall-hung TV unit', 2)
take('B', LV, 'Shoe cabinet', 2)
take('B', LV, 'Curtains', 2)
take('B', LV, 'Accent chairs', 3)
take('B', LV, 'Coffee table', 3)
take('B', LV, 'Rug 5x7 ft', 3)
take('B', LV, 'Plant + pot', 3)

DN = 'Dining'
take('B', DN, 'Hand-wash corner', 1, item='Hand-wash on the kitchen wall', spec='No stub wall: the basin sits on the dining face of the kitchen wall, beside the open kitchen entrance (plumbing from the kitchen side). Ready-made 2 ft wall-hung vanity, vessel basin + tall single-lever mixer, round mirror')
new(DN, 'Kitchen wall + open entrance', 'Builder closes the kitchen with a solid wall (replacing the glass partition and sliding door idea), leaving a 2\'11" open entrance with no door; oak jamb lining', 1, 'lot', 12000, 'est', 1)
take('F', DN, 'Chandelier', 2, spec='Brass cascade pendant for the double-height void; the hook and a ceiling box go in during construction')
take('B', DN, '6-seater dining set', 2)
take('B', DN, 'Crockery sideboard 6 ft', 3)
take('B', DN, 'Art print', 3)

KT = 'Kitchen'
take('F', KT, 'Modular kitchen: base + wall units', 2)
take('F', KT, 'Tall pantry 4\'10" x 7\'', 2, item='Tall pantry + appliance tower 4\'10" x 7\'', spec='BWP ply, 18" deep: 2-door larder + an appliance tower with an OPEN, lit microwave niche at chest height (doors below and above)')
take('B', KT, 'Counter + backsplash', 2)
take('B', KT, 'Hob 3-burner glass top', 2)
take('B', KT, 'Chimney 60 cm', 2)
take('B', KT, 'Microwave 25-28 L convection', 2)
take('B', KT, 'RO purifier', 2)
take('B', KT, 'Roller blind', 2)
take('B', KT, 'Induction cooktop', 3)

BY = 'Backyard wet kitchen'
take('F', BY, 'Paving the yard', 1)
take('B', BY, 'Utensil sink + tap + granite ledge', 2)
take('F', BY, 'Roof over the whole backyard', 2)
take('B', BY, 'Plants', 3)

US = 'Under-stair + laundry'
take('B', US, 'Pull-out + inverter shelf', 3)
take('B', US, 'Laundry shelf', 2)

GB = 'Guest bedroom (GF)'
new(GB, 'Box-bay window for the seat', 'The rear window is pushed out 15" into the covered backyard in a powder-coated aluminium box (sides, roof, soffit) with the sliding window at its outer face. With the 9" wall the seat is 24" deep and sits IN the window', 1, 'window', 38000, 'est', 1)
take('B', GB, 'King box-storage bed', 2)
take('F', GB, 'Mattress king 8"', 2)
take('B', GB, 'Bedside tables', 2)
take('B', GB, 'Wardrobe 6\'10" x 7\'', 2, spec='HDHMR/BWR ply + laminate, hinged')
new(GB, 'Loft over the wardrobe', '2 ft loft to the ceiling (suitcases, quilts)', 14, 'sq ft', 800, 'rate', 3, 'https://plywood.royaletouche.com/blogs/plywood-wardrobe-cost')
take('B', GB, 'Mirror shutter on the wardrobe', 2)
new(GB, 'Window seat in the bay', '6\'10" wide, 24" deep, 18" high: cantilevered solid-wood seat board with a 2" nosing, nothing below it and nothing on the room floor, 4" cushion, back cushions + bolsters', 1, 'no', 9000, 'est', 3)
new(GB, 'Roman blind', 'Inside the window reveal (no curtains over the seat)', 1, 'window', 5000, 'est', 2)

T0 = 'Guest toilet (GF)'
take('B', T0, 'Fixed glass shower panel', 2)
take('B', T0, 'Wall-hung vanity 2 ft + basin', 2)
take('B', T0, 'Mirror + accessories', 2)
take('F', T0, 'Storage geyser 25 L', 2)
take('F', T0, 'CP fitting upgrade', 1, spec=CP)

PB = 'Master Bedroom 2 (1F)'
new(PB, 'Window frame at the outer face', 'Builder fixes the window frame at the OUTER face of the wall so the 9" reveal becomes part of the seat', 1, 'window', 2500, 'est', 1)
take('B', PB, 'King box-storage bed', 2)
take('F', PB, 'Mattress king 8"', 2)
take('B', PB, 'Bedside tables', 2)
take('B', PB, 'L-shaped dressing wardrobes', 2, item='L-shaped wardrobes', spec='4\'10" + 4\'1" x 7\', HDHMR/BWR ply + laminate; no dresser (the old dressing bay is now hanging space)')
take('B', PB, 'Lofts', 2)
new(PB, 'Full-length mirror on a wardrobe shutter', 'Mirror fixed on the outside of one shutter of the 4\'1" wardrobe', 1, 'no', 3500, 'est', 2)
new(PB, 'Built-in window seat', '5\'8" wide, 21" deep, 18" high: solid-wood seat board, 2 drawers below, 4" cushion, back cushions + bolsters', 1, 'no', 16000, 'est', 3)
new(PB, 'Roman blind', 'Inside the window reveal', 1, 'window', 5000, 'est', 2)

T1 = 'Master Bedroom 2 toilet (1F)'
take('B', T1, 'Fixed glass shower panel', 2)
take('B', T1, 'Wall-hung vanity 2 ft + basin', 2)
take('B', T1, 'Grab bars + mirror + accessories', 2)
take('F', T1, 'Storage geyser 25 L', 2)
take('F', T1, 'CP fitting upgrade', 1, spec=CP)

MB = 'Master Bedroom 1 (1F)'
take('B', MB, 'Queen hydraulic storage bed', 2)
take('F', MB, 'Mattress queen 8"', 2)
take('B', MB, 'Bedside tables + 2 lamps', 2, item='Bedside tables 16" + 2 wall sconces', spec='Slim 16" bedside tables so the bed sits 3 ft clear of the hinged wardrobe')
take('B', MB, 'Wardrobe 6\'8" (hinged)', 2, spec='HDHMR/BWR ply + laminate, plain shutters; 3\'0" clear in front of it to the bedside table')
new(MB, 'Loft over the 6\'8" wardrobe', '2 ft loft to the ceiling', 13, 'sq ft', 800, 'rate', 3, 'https://plywood.royaletouche.com/blogs/plywood-wardrobe-cost')
new(MB, 'Tall cupboard + full-length mirror shutter', '2\'6" x 2\' deep, floor to ceiling with a loft, beside the bed on the south wall; 15" x 6\'6" mirror on the outer face of one shutter (faces north, does not reflect the bed or the door). Replaces the dresser and its second mirror', 1, 'no', 26000, 'est', 2)
new(MB, 'Wall-hung study desk 3\'4"', 'Oak-look top with a 2-drawer band, open wall above (no partition or shelf), cabinets from 5\'9" to the ceiling with an LED strip', 1, 'no', 22000, 'est', 3)
new(MB, 'Swivel chair', 'Upholstered tub chair on a swivel base for the desk', 1, 'no', 9000, 'est', 3)
take('B', MB, 'Curtains', 2)

T2 = 'Master Bedroom 1 toilet (1F)'
take('B', T2, 'Fixed glass shower panel', 2)
take('B', T2, 'Vanity', 2)
take('B', T2, 'Mirror + accessories', 2)
take('F', T2, 'Storage geyser 25 L', 2)
take('F', T2, 'CP fitting upgrade', 1, spec=CP)

BL = 'Balcony (1F)'
take('B', BL, 'Two chairs + small table', 3)
take('B', BL, 'Planters', 3)

OF = 'Office + gym (2F)'
take('B', OF, 'Wall-mounted desk 4.5 ft', 2)
new(OF, 'Storage beside the desk', 'Closed unit 1\'6" wide from floor to ceiling, no open gap: printer + router behind ventilated lower shutters, files in the middle, loft on top; 3-drawer pedestal tight against it under the desk', 1, 'lot', 21000, 'est', 3)
take('F', OF, 'Ergonomic chair', 2)
take('B', OF, 'Curtains', 2)
take('B', OF, 'Sofa-cum-bed', 3)
take('B', OF, 'Gym mirror', 3)
take('B', OF, 'Yoga mat', 3)

T3 = 'Toilet (2F)'
take('B', T3, 'Fixed glass shower panel', 2)
take('B', T3, 'Wall-hung vanity 2 ft + basin', 2)
take('B', T3, 'Mirror + accessories', 2)
take('F', T3, 'Storage geyser 25 L', 2)
new(T3, 'CP fitting upgrade', CP, 1, 'set', 12000, 'est', 1)

WS = 'Walk-in store (2F)'
take('B', WS, 'Shelving + hanging rod', 3)

PR = 'Pooja cabin (terrace, north-east)'
take('B', PR, 'Prefab pooja cabin (removable)', 2)
take('B', PR, 'Raised modular deck', 2)
take('B', PR, 'Cabin door', 2)
take('F', PR, 'Pooja unit', 2, spec='Custom: backlit CNC jaali, platform, brass bells, 4\'7" wide; storage base to the floor: 3 drawers over 2 shutters')
new(PR, 'Storage under the pooja platform', 'Base cabinet to the floor in place of the open space: 3 drawers + 2 shutters (extra over the unit)', 1, 'no', 8000, 'est', 2)
take('B', PR, 'Floor, light, paint', 2)
take('B', PR, 'Prayer mat + diyas', 2)

TR = 'Terrace'
take('B', TR, 'Removable shade over half the terrace', 3)
take('B', TR, 'Weighted planter bases', 3)
take('B', TR, 'Roll-down side blinds', 3)
take('B', TR, 'Planters', 3)
take('B', TR, 'Outdoor lights', 3)

PK = 'Parking'
take('B', PK, 'Wall guards + wheel stop', 3)
