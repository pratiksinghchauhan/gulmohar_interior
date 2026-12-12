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
CP = 'Jaquar single-lever set in brushed gold: concealed diverter + shower mixer, hand shower on a slide rail, ceiling-mounted 300 mm overhead shower, tall basin mixer, health faucet. The concealed body and the ceiling shower arm go in while the builder is on site (before tiling)'
take('B', W, 'Floor tile upgrade', 1, spec='Kajaria/Somany 600x1200 satin marble-look GVT, warm ivory (see the colour schedule); you pay the difference over the builder basic 2x2')
take('F', W, 'Granite stair treads upgrade', 1)
new(W, 'Marble-look toilet floors', 'Matt R10 marble-look porcelain: 300x300 Carrara + Nero Marquina chequerboard laid diagonally (GF), 400x400 Calacatta + Bardiglio grey chequerboard laid straight (Master Bedroom 2), 300x300 Statuario + Verde green chequerboard laid diagonally (Master Bedroom 1), 300x300 Crema + Emperador chequerboard laid diagonally (2F); ~172 sq ft incl. wastage, extra over the builder tile and laying', 172, 'sq ft', 120, 'est', 1)
new(W, 'Marble-look shower walls, floor to ceiling', 'Every wall inside the shower in 600x1200 honed marble-look porcelain from floor to ceiling, veins book-matched where two slabs meet: Carrara (GF), Calacatta (Master Bedroom 2), Statuario (Master Bedroom 1), Crema (2F); niche lined in the same tile; ~320 sq ft, extra over the builder tile', 320, 'sq ft', 120, 'est', 1)
take('B', W, 'Stone-look base wall tiles (toilets)', 1, item='Wainscot to 4 ft (toilets)', spec='The walls outside the shower tiled to 4 ft only, paint above: ivory bevelled subway 75x300 in brick bond (GF and 2F), the shower marble in 600x1200 (Master Bedroom 2 and 1); ~230 sq ft, capped by the dado rail below; extra over the builder tile', qty=230, unit='sq ft', rate=60)
new(W, 'Marble-look dado rail (toilets)', '60 mm bullnose moulding in the shower marble, capping the 4 ft wainscot in all four toilets, mitred at corners; ~60 rft', 60, 'rft', 250, 'est', 1)
take('B', W, 'Stair railing + stair-well guards', 1, spec='Teak-finish wooden handrail and newel posts on the builder MS balusters (re-spaced to 4" gaps, painted champagne gold), 1 m guards round the stair well on 1F and 2F; difference over the builder railing')
take('F', W, 'Door frames + architraves', 1)
new(W, 'Electrical points during construction', 'Light-point layout for the false ceilings and coves; AC points + copper pre-piping for the 3 later ACs; geyser 16 A points; exhaust-fan points in all 4 toilets and two sconce points either side of each toilet mirror at 5\'8", with the toilet ventilators ordered with a 150 mm fan cut-out; LED feeds for the shower niches, vanity glow and kitchen under-cabinet strips; kitchen points along the full counter (microwave at the end, RO, chimney with its duct hole through the outer wall); chandelier hook + ceiling box in the void; TV conduit; data point in the office and at the Master Bedroom 1 desk; EV charging point in the parking; weatherproof sockets + light points on the terrace and for the pooja cabin; dishwasher socket in the backyard', 1, 'lot', 28000, 'est', 1)
new(W, 'Plumbing points during construction', 'Concealed cistern frames for the wall-hung WCs; shower mixers at the new positions (GF and Master Bedroom 1 on the short end wall of the shower); health-faucet points; geyser inlet/outlet x4; hand-wash supply + waste on the dining face of the kitchen wall; kitchen sink in the corner; RO inlet; washing machine inlet + drain; wet-kitchen sink + dishwasher in the backyard; down-pipe for the backyard roof', 1, 'lot', 12000, 'est', 1)
new(W, 'Wall-hung WCs + concealed cisterns', 'Wall-hung WC with soft-close seat + in-wall cistern frame and dual-flush plate in all four toilets, extra over the builder floor-mounted WC. The frame goes in before the wall is closed and tiled: decide before tiling (keeping the builder WC saves this line)', 4, 'no', 16000, 'est', 1)
new(W, 'Linear shower drains + floor slope', '600 mm stainless linear drain (brushed-gold grate) along the mixer wall of each shower; the builder slopes the shower floor to it before tiling', 4, 'no', 3500, 'est', 1)
take('B', W, 'Inverter wiring + trolley', 1)
new(W, 'Two-shelf shower niches', 'Built by the tiler on the mixer wall of each shower, lined in the shower tile: 1\'5" (GF), 1\'7" (Master Bedroom 2), 2\'0" (Master Bedroom 1), 1\'6" (2F) wide, two quartz shelves (shampoo, conditioner, body wash; soap and loofah above), LED strip, brass edge', 4, 'no', 4000, 'est', 1)
new(W, 'Towel rails: inside every shower + beside every basin', 'Inside the shower, opposite the mixer: 60 cm aged-brass towel rail at 4 ft + 3 clothes hooks at 5\'5". GF and Master Bedroom 1: on the end wall at the entry end of the shower. Master Bedroom 2 and 2F: through-bolted on the inside of the fixed glass panel (holes drilled before the glass is toughened, so order them with the glass). Beside every basin: a 45 cm towel bar at 3\'7" for the hand towel', 4, 'set', 5500, 'est', 2)
new(W, 'Exhaust fans (toilets)', '150 mm exhaust fan in the ventilator cut-out of each toilet (the cut-out is ordered in phase 1)', 4, 'no', 1800, 'est', 2)
new(W, 'False ceilings with cove lighting', 'Gypsum peripheral drop + warm LED cove: living, guest room, both master bedrooms, office (prices from the full list)', 1, 'lot', 19180 + 17220 + 18760 + 28000 + 17920, 'rate', 2,
    'https://aecord.com/blog/gypsum-false-ceiling-cost-per-sq-ft-india-2026')
take('F', W, 'COB downlights', 2)
take('F', W, 'Electrician labour (lights, fans, coves)', 2)
new(W, 'Wall moulding panels', 'Painted MDF/PU beading panels on the bed walls (guest, both master bedrooms) and the office desk wall', 4, 'wall', 6000, 'est', 2)
take('B', W, 'Paint', 2, spec='Asian Paints Apcolite/Tractor Shyne-class emulsion over builder putty, walls + ceilings; colours as in the colour schedule (tint to the hex codes)')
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
new(DN, 'Stone cladding behind the hand-wash', 'Travertine-look cladding on the dining face of the kitchen wall behind the basin, fixed by the tiler (the water and waste points are in the plumbing line)', 1, 'lot', 5000, 'est', 1)
take('B', DN, 'Hand-wash corner', 2, item='Hand-wash vanity, basin + mirror', spec='On the dining face of the kitchen wall, beside the open kitchen entrance. Ready-made 2 ft wall-hung vanity, vessel basin + tall single-lever mixer, round mirror', rate=17000)
new(DN, 'Kitchen wall + open entrance', 'Builder closes the kitchen with a solid wall, leaving a 2\'7" open entrance with no door (between the end of the sink counter and the fridge); oak jamb lining', 1, 'lot', 12000, 'est', 1)
take('F', DN, 'Chandelier', 2, spec='Brass cascade pendant for the double-height void (its hook and ceiling box are in the phase-1 electrical line)')
take('B', DN, '6-seater dining set', 2)
take('B', DN, 'Crockery sideboard 6 ft', 3)
take('B', DN, 'Art print', 3)

KT = 'Kitchen'
take('B', KT, 'Counter + backsplash', 1, item='Kitchen platform (builder granite) + dado', spec='Give the builder this layout before he lays the platform: sink-side counter 10\'0" x 1\'10" running to the kitchen wall, sink in the corner under the window; hob counter 7\'6" x 2\'0", fridge at its end; 75x300 dado to 2 ft above both counters. Extra for the longer run', rate=5000)
take('F', KT, 'Modular kitchen: base + wall units', 2, spec='BWP ply, acrylic/laminate shutters, Hettich-class soft-close, tandem drawers; hob run 7\'6" + sink run 5\'2" with wall units')
new(KT, 'Sink-side run to the kitchen wall', '4\'10" more of base units (drawers + shutters) under the extended counter, wall units above the whole 8\'0" run with a loft to the ceiling, microwave on the counter at the end with its own socket', 1, 'lot', 76000, 'est', 2)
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
new(GB, 'Box-bay window for the seat', 'The rear window is pushed out 15" into the covered backyard in a powder-coated aluminium box (sides, roof, soffit) with the sliding window at its outer face, plus 2 steel seat bearers built into the wall. With the 9" wall the seat is 24" deep and sits IN the window', 1, 'window', 38000, 'est', 1)
take('B', GB, 'King box-storage bed', 2)
take('F', GB, 'Mattress king 8"', 2)
take('B', GB, 'Bedside tables', 2)
take('B', GB, 'Wardrobe 6\'10" x 7\'', 2, spec='HDHMR/BWR ply + laminate, hinged')
new(GB, 'Loft over the wardrobe', '2 ft loft to the ceiling (suitcases, quilts); made with the wardrobe so the shutters match', 14, 'sq ft', 800, 'rate', 2, 'https://plywood.royaletouche.com/blogs/plywood-wardrobe-cost')
take('B', GB, 'Mirror shutter on the wardrobe', 2)
new(GB, 'Window seat in the bay', '6\'10" wide, 24" deep, 18" high: solid-wood seat board on the phase-1 bearers with a 2" nosing, nothing below it and nothing on the room floor, 4" cushion, back cushions + bolsters', 1, 'no', 9000, 'est', 3)
new(GB, 'Roman blind', 'Inside the window reveal (no curtains over the seat)', 1, 'window', 5000, 'est', 2)

T0 = 'Guest toilet (GF)'
take('B', T0, 'Fixed glass shower panel', 2)
take('B', T0, 'Wall-hung vanity 2 ft + basin', 2, item='Painted vanity 2 ft + marble top + basin', spec='Wall-hung shaker vanity painted bottle green (see the colour schedule), Carrara-look top, vessel basin', rate=14000)
take('B', T0, 'Mirror + accessories', 2, item='Framed mirror + 2 sconces + accessories', spec='Portrait mirror in a slim aged-brass frame, two linen-shade wall sconces either side (points in phase 1), paper holder', rate=9000)
take('F', T0, 'Storage geyser 25 L', 2)
take('F', T0, 'CP fitting upgrade', 1, spec=CP)

PB = 'Master Bedroom 2 (1F)'
new(PB, 'Box-bay window for the seat', 'Same as the guest room: the rear window is pushed out 15" in a powder-coated aluminium box-bay (first floor, above the backyard roof) with the sliding window at its outer face and 2 steel seat bearers in the wall. The seat is 24" deep and sits IN the window', 1, 'window', 34000, 'est', 1)
take('B', PB, 'King box-storage bed', 2)
take('F', PB, 'Mattress king 8"', 2)
take('B', PB, 'Bedside tables', 2)
take('B', PB, 'L-shaped dressing wardrobes', 2, item='L-shaped wardrobes', spec='4\'10" + 4\'1" x 7\', HDHMR/BWR ply + ivory laminate, hanging + shelves, no dresser')
take('B', PB, 'Lofts', 2)
new(PB, 'Full-length mirror on a wardrobe shutter', 'Mirror fixed on the outside of one shutter of the 4\'1" wardrobe', 1, 'no', 3500, 'est', 2)
new(PB, 'Window seat in the bay', '5\'8" wide, 24" deep, 18" high: solid-wood seat board on the phase-1 bearers with a 2" nosing, nothing below it, 4" cushion, back cushions + bolsters', 1, 'no', 8000, 'est', 3)
new(PB, 'Roman blind', 'Inside the window reveal', 1, 'window', 5000, 'est', 2)

T1 = 'Master Bedroom 2 toilet (1F)'
take('B', T1, 'Fixed glass shower panel', 2, spec='8 mm toughened, ~15 sq ft, ordered with 5 holes for the towel rail and hooks inside the shower')
take('B', T1, 'Wall-hung vanity 2 ft + basin', 2, item='Painted vanity 2 ft + marble top + basin', spec='Wall-hung shaker vanity painted navy (see the colour schedule), Calacatta-look top, vessel basin', rate=14000)
take('B', T1, 'Grab bars + mirror + accessories', 2, item='Grab bars + framed mirror + 2 sconces', spec='Grab bar beside the WC and in the shower, portrait mirror in a slim aged-brass frame, two linen-shade sconces (points in phase 1), paper holder', rate=11000)
take('F', T1, 'Storage geyser 25 L', 2)
take('F', T1, 'CP fitting upgrade', 1, spec=CP)

MB = 'Master Bedroom 1 (1F)'
take('B', MB, 'Queen hydraulic storage bed', 2)
take('F', MB, 'Mattress queen 8"', 2)
take('B', MB, 'Bedside tables + 2 lamps', 2, item='Bedside tables 16" + 2 wall sconces', spec='Slim 16" bedside tables so the bed sits 3 ft clear of the hinged wardrobe')
take('B', MB, 'Wardrobe 6\'8" (hinged)', 2, spec='HDHMR/BWR ply + laminate, plain shutters; 3\'0" clear in front of it to the bedside table')
new(MB, 'Loft over the 6\'8" wardrobe', '2 ft loft to the ceiling; made with the wardrobe so the shutters match', 13, 'sq ft', 800, 'rate', 2, 'https://plywood.royaletouche.com/blogs/plywood-wardrobe-cost')
new(MB, 'Tall cupboard + full-length mirror shutter', '2\'6" x 2\' deep, floor to ceiling with a loft, beside the bed on the south wall; 15" x 6\'6" mirror on the outer face of one shutter (faces north, does not reflect the bed or the door). Replaces the dresser and its second mirror', 1, 'no', 26000, 'est', 2)
new(MB, 'Wall-hung study desk 3\'4"', 'Oak-look top with a 2-drawer band, open wall above (no partition or shelf), cabinets from 5\'9" to the ceiling with an LED strip', 1, 'no', 22000, 'est', 3)
new(MB, 'Swivel chair', 'Upholstered tub chair on a swivel base for the desk', 1, 'no', 9000, 'est', 3)
take('B', MB, 'Curtains', 2)

T2 = 'Master Bedroom 1 toilet (1F)'
take('B', T2, 'Fixed glass shower panel', 2)
take('B', T2, 'Vanity', 2, spec='Wall-hung 2\'8" walnut vanity, Statuario-look top, vessel basin')
take('B', T2, 'Mirror + accessories', 2, item='Framed mirror + 2 sconces + accessories', spec='Portrait mirror in a slim aged-brass frame, two linen-shade wall sconces either side (points in phase 1), paper holder', rate=9000)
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
take('B', T3, 'Fixed glass shower panel', 2, spec='8 mm toughened, ~15 sq ft, ordered with 5 holes for the towel rail and hooks inside the shower')
take('B', T3, 'Wall-hung vanity 2 ft + basin', 2, spec='Wall-hung light-oak vanity, Crema marble-look top, vessel basin', rate=11000)
take('B', T3, 'Mirror + accessories', 2, item='Framed mirror + 2 sconces + accessories', spec='Portrait mirror in a slim aged-brass frame, two linen-shade wall sconces either side (points in phase 1), paper holder', rate=9000)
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
