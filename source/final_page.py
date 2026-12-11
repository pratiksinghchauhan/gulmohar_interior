# Final (combined) version: page text. exec'd by build_page.py (needs json, re, D).
_cf = json.load(open('/tmp/claude-0/s/502535891025/scratchpad/costs_final.json'))
_c = 1.10
def _lk(n): return f'Rs {n / 1e5:.1f} lakh'
FIN_TOTAL = _lk(_cf['grand'])
_P = {int(k): _lk(v * _c) for k, v in _cf['phases'].items()}

FIN_NB = {
  'living': 'The 7\'10" sofa on the south wall, a wall-hung laminate TV unit for your TV opposite, ready-made accent chairs and coffee table (upgrade later). False ceiling with a warm cove and downlights.',
  'dining': 'Table for six under the double-height void with the brass cascade chandelier, one 6 ft sideboard on the south wall. Behind you, by the kitchen, the hand-wash basin where you face east.',
  'kitchen': 'BWP plywood kitchen. Hob and chimney on the south wall, fridge at the end of that run, sink in the corner under the window. The microwave now sits in an open, lit niche in the tall appliance tower, with doors below and above it.',
  'backyard': 'The whole yard under a double-layer polycarbonate roof (quiet in heavy rain, cooler), paved. Utensil sink on a granite ledge now; a dishwasher point is left for later.',
  'understair': 'One deep pull-out under the first flight, the inverter bay under the landing, the laundry shelf by the toilet.',
  'gbath': 'Ground-floor toilet: the house kit, now in a lighter warm-greige stone-look tile, with a soft clay-pink accent wall in the shower, wall-hung vanity, round gold mirror and a 25 L geyser. No heater.',
  'guest': 'King storage bed, head east. 7 ft wardrobe with a loft and a full-length mirror door. The window seat is now a proper built-in bench: 21" deep, 18" high, drawers below, cushions and bolsters, a Roman blind in the window.',
  'lounge': 'The landing at the glass railing. The underside of the stair now follows the flight cleanly to the floor (the bulge at the foot of the first-floor flight is gone).',
  'parents': 'King storage bed, head east, with the built-in window seat (21" deep, drawers below) for morning tea. No dresser in this room.',
  'pdress': 'The wardrobe area of Master Bedroom 2: L-shaped wardrobes with lofts; the old dressing bay is now hanging space, and one shutter carries a full-length mirror on the outside.',
  'pbath': 'Master Bedroom 2 toilet: lighter greige walls with a soft blue accent wall in the shower, grab bars, a 25 L geyser. No heater.',
  'master': 'Queen storage bed with the head to the south. Beside it, one wall that does two jobs: a full-length mirror and a dresser with a lit mirror, an oak partition, then a desk with drawers. One swivel chair serves both. Cabinets above the whole run.',
  'mdress': 'The wardrobe by the door of Master Bedroom 1: 6\'8" hinged wardrobe with a loft, plain shutters (the only mirrors in this room are at the dresser).',
  'mbath': 'Master Bedroom 1 toilet: lighter greige walls with a sage accent wall in the shower, a ready-made vanity, 25 L geyser. No heater.',
  'balcony': 'Two simple chairs and a tea table, facing east.',
  'office': 'Wall-mounted desk facing north with a tall storage unit (files, printer shelf) on one side and a 3-drawer pedestal under the desk. Lit like the other rooms now.',
  'bath2': 'Second-floor toilet: lighter greige walls with a charcoal accent wall in the shower, ready-made vanity, 25 L geyser. No heater.',
  'terrace': 'Half the terrace under the removable canvas shade with roll-down blinds and a drying stand; the open half has plants.',
  'terrace2': 'Under the removable shade, just outside the pooja cabin door.',
  'pooja': 'Inside the removable pooja cabin: the custom backlit jaali mandir on the east wall (you face east), now with storage below the platform: 3 drawers over 2 shutters.',
}

FIN_PLATES = r"""const plates = [
  ['living_eve', 'Living room in the evening', 'False ceiling with a warm cove and downlights, the 7\'10" sofa, wall-hung TV unit for your TV.', 1],
  ['living', 'Living room, daylight', 'Sofa on the south wall, ready-made accent chairs and coffee table for now (phase 3 upgrades), one tall plant in the window corner.', 0],
  ['dining', 'Dining under the double-height void', 'Table for six, one 6 ft sideboard, the brass cascade chandelier dropping from the skylight.', 0],
  ['dining_eve', 'Dining with the lights on', 'The chandelier and downlights in the evening.', 0],
  ['handwash', 'Hand-wash corner by the dining', 'A short stub wall by the kitchen with a wall-hung basin, so you face east while washing.', 0],
  ['kitchen', 'Kitchen, looking towards the backyard', 'BWP plywood kitchen. On the right, the tall appliance tower with the microwave in an open, lit niche at chest height (doors below and above), so it no longer looks stuck inside a cupboard.', 0],
  ['backyard', 'Backyard, covered end to end', 'Double-layer polycarbonate roof on a powder-coated frame, paved; utensil sink on a granite ledge, dishwasher point for later.', 0],
  ['guest', 'Guest bedroom (ground floor)', 'King storage bed with the head to the east, 7 ft wardrobe with a loft and a full-length mirror door.', 0],
  ['gseat', 'Guest bedroom: the window seat, rebuilt', 'A real built-in bench: the 9" window reveal plus 12" inside the room, 21" deep and 18" high, solid-wood seat, drawers to the floor, a thick cushion, back cushions and bolsters, a Roman blind in the window.', 0],
  ['parents', 'Master Bedroom 2 (first floor)', 'King storage bed with the head to the east, built-in window seat with drawers.', 0],
  ['pseat', 'Master Bedroom 2: the window seat', 'The same built-in bench, 5\'8" wide, for morning tea.', 0],
  ['pward', 'Master Bedroom 2: wardrobes and mirror', 'No dresser here: the old dressing bay is wardrobe space, and a full-length mirror is fixed on the outside of one shutter.', 0],
  ['master', 'Master Bedroom 1', 'Queen storage bed with the head to the south, wall sconces, false ceiling with a cove. The 7\'9" wardrobe and the fold-down desk are gone; the study and dresser wall takes their place.', 0],
  ['mstudy', 'Master Bedroom 1: desk and dresser, one chair', 'Left to right: a full-length mirror, the dresser with a lit mirror and drawers, an oak partition, the desk with a pinboard and 3-drawer pedestal. One swivel chair turns between the two. Cabinets above the whole run.', 0],
  ['master2', 'Master Bedroom 1, towards the window', 'The study and dresser wall beside the bed, the window end of the room kept open.', 0],
  ['bath', 'Master Bedroom 1 toilet', 'Lighter warm-greige stone-look walls with a sage accent wall in the shower, ready-made vanity, fixed glass panel, 25 L geyser.', 0],
  ['gbath', 'Ground-floor toilet', 'The same lighter greige kit with a soft clay-pink accent wall in the shower (the deep terracotta is gone).', 0],
  ['pbath', 'Master Bedroom 2 toilet', 'Soft blue accent wall in the shower, grab bars. No heater in any toilet.', 0],
  ['bath2', 'Second-floor toilet', 'Charcoal accent wall in the shower, ready-made vanity, round mirror.', 0],
  ['stair1', 'The stair from the first-floor landing', 'The underside of each flight now meets the floor cleanly at the first step; granite treads, wooden handrail, guard rail round the stair well.', 0],
  ['office', 'Second-floor office and gym', 'Desk facing north with a tall storage unit (files, printer shelf) on one side and a drawer pedestal underneath; lit like the other rooms.', 0],
  ['pooja', 'Pooja cabin (terrace, north-east)', 'The custom backlit jaali mandir on the east wall, now with 3 drawers and 2 shutters below the platform.', 0],
  ['pooja_out', 'Pooja cabin from the covered terrace', 'Bolted together on a raised deck and fixed to nothing, so it can be lifted out in a day.', 0],
  ['terrace', 'Terrace', 'Half under a removable canvas shade with roll-down blinds and a drying stand; the open half for plants.', 0],
  ['understair', 'Under-stair storage', 'One deep pull-out, the inverter bay and a laundry shelf.', 0],
];"""

FIN_INTRO = f'''<section class="band" id="diff">
  <div class="wrap">
    <h2>Your final version: about {FIN_TOTAL}, paid in three phases</h2>
    <p class="lede">This is the budget version with the full-spec items you picked, plus this round's fixes. From now on, this is the only version we change; the full and budget pages stay as they are for reference.</p>
    <div class="costsum phases">
      <div><span>Phase 1: while the builder is on site</span><b>{_P[1]}</b><small>Tiles, granite stairs, railings, door frames, wiring and plumbing points, window frames for the seats.</small></div>
      <div><span>Phase 2: before you move in</span><b>{_P[2]}</b><small>Ceilings, paint, kitchen, wardrobes, beds, toilets, sofa, dining, 2 ACs, inverter, pooja cabin.</small></div>
      <div><span>Phase 3: after you move in</span><b>{_P[3]}</b><small>Window seats, lofts, the study and dresser wall, office storage, decor, terrace and balcony.</small></div>
    </div>
    <p>The full list of what goes in each phase is in the <a href="#phases">cost section</a>. All three include a 10% contingency.</p>
    <h3 style="margin-top:28px">Full-spec items you kept</h3>
    <table class="stack"><thead><tr><th>Item</th><th>What you get</th><th>Why</th></tr></thead><tbody>
      <tr><td>Ceilings and lighting</td><td>Gypsum false ceilings with warm cove lighting in 5 rooms, downlights, wall mouldings, sconces</td><td>Gives the rooms their warmth; messy to add after moving in</td></tr>
      <tr><td>Stairs</td><td>Granite treads; door frames on both faces of every door</td><td>Can't be changed later without breaking tiles or plaster</td></tr>
      <tr><td>Sofa and chandelier</td><td>7'10" sofa; brass cascade chandelier in the void</td><td>Used daily; a small pendant looks lost in the double height</td></tr>
      <tr><td>Kitchen</td><td>BWP plywood cabinets and tall pantry</td><td>Wet area; lasts much longer</td></tr>
      <tr><td>Backyard roof</td><td>Double-layer polycarbonate on a powder-coated frame, paved</td><td>Quiet in monsoon rain, keeps the heat out</td></tr>
      <tr><td>Bedrooms</td><td>8" mattresses, solid-wood window-seat boards</td><td>Sleep quality; seats used daily</td></tr>
      <tr><td>Toilets and pooja</td><td>25 L geysers; custom backlit jaali pooja unit</td><td>Winter showers back to back; the part you look at every day</td></tr>
    </tbody></table>
    <p>Everything else comes from the budget list: laminate wardrobes, ready-made furniture, builder granite in the kitchen, Apcolite paint, 1.5 kVA inverter, 2 ACs now (points and copper for the other 3 are laid now), fixed glass shower panels.</p>
    <h3 style="margin-top:28px">Changed this round</h3>
    <ul class="list">
      <li><b>360 tour:</b> every room now has a button under the map, so the guest room, the ground-floor toilet and the rest are one tap away.</li>
      <li><b>No heaters</b> in any toilet.</li>
      <li><b>Kitchen:</b> the microwave sits in an open, lit niche in a tall appliance tower, instead of looking stuck inside a closed cupboard.</li>
      <li><b>Stairs:</b> the bulge at the foot of the first-floor flight is gone; the underside follows each flight cleanly to the floor.</li>
      <li><b>Toilets:</b> the base tile is a lighter warm greige and the ground-floor accent is a soft clay-pink instead of deep terracotta.</li>
      <li><b>Master Bedroom 1:</b> the 7'9" wardrobe and the fold-down desk are replaced by one wall: full-length mirror, dresser with a lit mirror, an oak partition, then a desk with drawers. One swivel chair serves both, and cabinets run above. The mirror on the other wardrobe is removed, so the dresser is the only place with mirrors. A loft over the remaining wardrobe makes up storage.</li>
      <li><b>Master Bedroom 2:</b> no dresser; a full-length mirror is fixed on the outside of one wardrobe shutter.</li>
      <li><b>Window seats</b> (guest room, Master Bedroom 2): rebuilt as real built-in benches, 21" deep and 18" high with drawers below, a thick cushion, back cushions and a Roman blind in the window.</li>
      <li><b>Office:</b> lighting matched to the other rooms; a tall storage unit beside the desk and a drawer pedestal under it.</li>
      <li><b>Pooja unit:</b> drawers and shutters below the platform, down to the floor.</li>
    </ul>
  </div>
</section>'''

FIN_CHK = """const chk = [
  ['Window frames for the two seats', 'Guest room and Master Bedroom 2 rear windows: fix the frame at the OUTER face of the wall (sill stays at 18"), so the 9" reveal becomes part of the window seat.', 'Before frames are fixed'],
  ['Points for later', 'AC points and copper pre-piping in the living room, guest room and office (ACs come later); a dishwasher water/drain point and socket in the backyard; a ceiling box and hook in the void for the chandelier.', 'Before plaster'],
  ['False-ceiling light layout', 'Give the electrician the downlight and cove positions for the living room, guest room, both master bedrooms and office now, so wires come out in the right places.', 'Before plaster'],
  ['Master Bedroom 1 desk wall', 'Two sockets and a data point at desk height on the wall beside the bed (window end), and a switched point for the dresser mirror light.', 'Before plaster'],
"""

def final(s):
    s = s.replace('<title>Villament Interior Design</title>', '<title>Villament Interiors, Final</title>')
    s = re.sub(r'<meta name="claude:search" content="[^"]*">', '<meta name="claude:search" content="The final version of a villament interior design: a 360-degree room-by-room walkthrough with a room picker, a rotatable 3D model, photoreal renders, furnished plans and a room-by-room cost sheet split into three payment phases (during construction, before moving in, after moving in). Also called a fit-out plan, final interior proposal or phased budget.">', s, 1)
    a = s.index('<section class="band">'); b = s.index('</section>', a) + len('</section>')
    s = s[:a] + FIN_INTRO + s[b:]
    s = s.replace('<a href="#tiles">Tiles for the builder</a>', '<a href="#diff">Your picks</a><a href="#tiles">Tiles for the builder</a>', 1)
    s = s.replace('<section class="band" id="rooms" style="padding-top:0">', '<section class="band" id="rooms" style="padding-top:0"><div class="wrap"><p class="note">These room notes describe the full version. The final version keeps the same layout, beds and Vastu choices; where the finishes or furniture differ, the list under "Changed this round" and the 360 tour notes describe what you get.</p></div>', 1)
    i = s.index('const plates = ['); j = s.index('];', i) + 2
    s = s[:i] + FIN_PLATES + s[j:]
    s = s.replace('const chk = [\n', FIN_CHK, 1)
    s = s.replace('First cut of the interior design, December 2026.', 'Final version of the interior design, December 2026.', 1)
    return s
