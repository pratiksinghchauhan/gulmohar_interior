# Final (combined) version: page text. exec'd by build_page.py (needs json, re, D).
_cf = json.load(open('/tmp/claude-0/s/502535891025/scratchpad/costs_final.json'))
_c = 1.10
def _lk(n): return f'Rs {n / 1e5:.1f} lakh'
FIN_TOTAL = _lk(_cf['grand'])
_P = {int(k): _lk(v * _c) for k, v in _cf['phases'].items()}

FIN_NB = {
  'living': 'The 7\'10" sofa on the south wall, a wall-hung laminate TV unit for your TV opposite, ready-made accent chairs and coffee table (upgrade later). False ceiling with a warm cove and downlights.',
  'dining': 'Table for six under the double-height void with the brass cascade chandelier, one 6 ft sideboard on the south wall. The kitchen is behind a solid wall with an open entrance (no doors), and the hand-wash basin sits on that wall.',
  'kitchen': 'BWP plywood kitchen, now closed off from the dining by a solid wall with a 2\'11" open entrance and no doors. Hob and chimney on the south wall, fridge at the end of that run, sink in the corner under the window with a gooseneck mixer, microwave in the lit niche of the tall appliance tower.',
  'backyard': 'The whole yard under a double-layer polycarbonate roof (quiet in heavy rain, cooler), paved. Utensil sink on a granite ledge now; a dishwasher point is left for later.',
  'understair': 'One deep pull-out under the first flight, the inverter bay under the landing, the laundry shelf by the toilet.',
  'gbath': 'Ground-floor toilet: wall-hung WC with a soft-close seat, health faucet beside it, vessel basin with a tall single-lever mixer, shower mixer with a hand shower on a slide rail, a two-shelf niche for shampoo and the rest, and a towel rail with hooks on the dry wall outside the glass. Soft clay-pink accent wall.',
  'guest': 'King storage bed, head east. 7 ft wardrobe with a loft and a full-length mirror door. The window seat now sits IN the window: the window is pushed out into a 15" box-bay, so the seat is 24" deep with nothing below it and nothing on the room floor.',
  'lounge': 'The landing at the glass railing. The picture frame that hung in mid-air at the foot of the top-floor stair is gone.',
  'parents': 'King storage bed, head east, with the built-in window seat (21" deep, drawers below) for morning tea. No dresser in this room.',
  'pdress': 'The wardrobe area of Master Bedroom 2: L-shaped wardrobes with lofts; the old dressing bay is now hanging space, and one shutter carries a full-length mirror on the outside.',
  'pbath': 'Master Bedroom 2 toilet: the same new fittings (wall-hung WC, health faucet, vessel basin, hand shower on a rail, two-shelf niche), grab bars, towel rail and hooks outside the glass. Soft blue accent wall.',
  'master': 'Queen storage bed with the head to the south, now 3 ft clear of the wardrobe so its shutters open fully. Beside the bed: a tall cupboard with a full-length mirror on its shutter, then a clean study desk with cabinets above. One mirror in the room.',
  'mdress': 'The wardrobe by the door of Master Bedroom 1: 6\'8" hinged wardrobe with a loft and plain shutters, with 3 ft clear in front of it to the bedside table.',
  'mbath': 'Master Bedroom 1 toilet: wall-hung WC with health faucet, vessel basin and tall mixer, hand shower on a slide rail, two-shelf niche, towel rail and hooks on the dry wall. Sage accent wall.',
  'balcony': 'Two simple chairs and a tea table, facing east.',
  'office': 'Wall-mounted desk facing north. Beside it, one closed storage unit from floor to ceiling (printer and router behind ventilated shutters, files, loft) with the drawer pedestal tight against it, so there is no gap.',
  'bath2': 'Second-floor toilet: the same new fittings, two-shelf niche, towel rail and hooks outside the glass. Charcoal accent wall.',
  'terrace': 'Half the terrace under the removable canvas shade with roll-down blinds; the open half has plants. The free-standing drying stand is gone.',
  'terrace2': 'Under the removable shade, just outside the pooja cabin door. The drying stand that stood here (the "sticks") is removed, so the floor is clear.',
  'pooja': 'Inside the removable pooja cabin: the custom backlit jaali mandir on the east wall (you face east), now with storage below the platform: 3 drawers over 2 shutters.',
}

FIN_PLATES = r"""const plates = [
  ['living_eve', 'Living room in the evening', 'False ceiling with a warm cove and downlights, the 7\'10" sofa, wall-hung TV unit for your TV.', 1],
  ['living', 'Living room, daylight', 'Sofa on the south wall, ready-made accent chairs and coffee table for now (phase 3 upgrades), one tall plant in the window corner.', 0],
  ['dining', 'Dining under the double-height void', 'Table for six, one 6 ft sideboard, the brass cascade chandelier dropping from the skylight.', 0],
  ['dining_eve', 'Dining with the lights on', 'The chandelier and downlights in the evening.', 0],
  ['handwash', 'Hand-wash on the kitchen wall', 'No stub wall any more: the basin sits on the dining face of the kitchen wall, beside the open kitchen entrance. Vessel basin, tall single-lever mixer, round mirror.', 0],
  ['kitchen', 'Kitchen, looking towards the backyard', 'A solid wall to the dining now, with an open entrance and no doors. Gooseneck mixer at the sink; the microwave in the lit niche of the tall appliance tower.', 0],
  ['backyard', 'Backyard, covered end to end', 'Double-layer polycarbonate roof on a powder-coated frame, paved; utensil sink on a granite ledge, dishwasher point for later.', 0],
  ['guest', 'Guest bedroom (ground floor)', 'King storage bed with the head to the east, 7 ft wardrobe with a loft and a full-length mirror door.', 0],
  ['gseat', 'Guest bedroom: the seat is in the window', 'The window moves out into a 15" box-bay, so the seat sits in the window itself: 24" deep, 18" high, a cantilevered wooden seat with nothing below it, cushion, back cushions and a Roman blind.', 0],
  ['parents', 'Master Bedroom 2 (first floor)', 'King storage bed with the head to the east, built-in window seat with drawers.', 0],
  ['pseat', 'Master Bedroom 2: the window seat', 'The same built-in bench, 5\'8" wide, for morning tea.', 0],
  ['pward', 'Master Bedroom 2: wardrobes and mirror', 'No dresser here: the old dressing bay is wardrobe space, and a full-length mirror is fixed on the outside of one shutter.', 0],
  ['master', 'Master Bedroom 1', 'Queen storage bed with the head to the south, moved so the wardrobe on the left keeps 3 ft clear in front of it. Wall sconces, false ceiling with a cove.', 0],
  ['mstudy', 'Master Bedroom 1: cupboard with mirror, then the desk', 'No dresser. A 2\'6" floor-to-ceiling cupboard with a full-length mirror on its shutter (it faces north and does not reflect the bed or the door), then a clean wall-hung desk with cabinets above and no partition.', 0],
  ['master2', 'Master Bedroom 1, towards the window', 'The cupboard and desk beside the bed, the window end of the room kept open.', 0],
  ['bath', 'Master Bedroom 1 toilet', 'Wall-hung WC with a soft-close seat, vessel basin with a tall mixer, sage accent wall, fixed glass panel, 25 L geyser.', 0],
  ['bathfx', 'Master Bedroom 1 toilet: the new fittings', 'Health faucet by the WC, shower mixer with a hand shower on a slide rail, a two-shelf niche for shampoo, conditioner and body wash, and a towel rail with hooks on the dry wall outside the glass.', 0],
  ['gbath', 'Ground-floor toilet', 'Clay-pink accent wall, the two-shelf niche and hand shower in the shower, towel rail and hooks just outside the glass.', 0],
  ['pbath', 'Master Bedroom 2 toilet', 'Soft blue accent wall, grab bars, the same new fittings.', 0],
  ['bath2', 'Second-floor toilet', 'Charcoal accent wall, the same new fittings.', 0],
  ['stair1', 'The stair from the first-floor landing', 'The picture frame that hung in mid-air at the foot of the top-floor stair is removed; granite treads, wooden handrail, guard rail round the stair well.', 0],
  ['office', 'Second-floor office and gym', 'The storage unit beside the desk is now closed from floor to ceiling, with the drawer pedestal against it: no open gap.', 0],
  ['pooja', 'Pooja cabin (terrace, north-east)', 'The custom backlit jaali mandir on the east wall, now with 3 drawers and 2 shutters below the platform.', 0],
  ['pooja_out', 'The covered area outside the pooja cabin', 'The drying stand that stood here is removed; the floor under the shade is clear.', 0],
  ['terrace', 'Terrace', 'Half under a removable canvas shade with roll-down blinds; the open half for plants.', 0],
  ['understair', 'Under-stair storage', 'One deep pull-out, the inverter bay and a laundry shelf.', 0],
];"""

FIN_INTRO = f'''<section class="band" id="diff">
  <div class="wrap">
    <h2>Your final version: about {FIN_TOTAL}, paid in three phases</h2>
    <p class="lede">This is the budget version with the full-spec items you picked, plus this round's fixes. From now on, this is the only version we change; the full and budget pages stay as they are for reference.</p>
    <div class="costsum phases">
      <div><span>Phase 1: while the builder is on site</span><b>{_P[1]}</b><small>Tiles, granite stairs, railings, door frames, wiring and plumbing points, concealed shower mixers, shower niches, the guest-room box-bay, the kitchen wall.</small></div>
      <div><span>Phase 2: before you move in</span><b>{_P[2]}</b><small>Ceilings, paint, kitchen, wardrobes, beds, toilets, sofa, dining, 2 ACs, inverter, pooja cabin.</small></div>
      <div><span>Phase 3: after you move in</span><b>{_P[3]}</b><small>Window seats, lofts, the study desk, office storage, decor, terrace and balcony.</small></div>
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
      <li><b>Guest room window seat:</b> the seat is now in the window, not in front of it. The window moves out into a 15" box-bay over the covered backyard, so the seat is 24" deep, with nothing below it and nothing on the floor.</li>
      <li><b>Kitchen and hand-wash:</b> the glass partition and kitchen doors are gone. A solid wall closes the kitchen, with a 2'11" open entrance, and the hand-wash basin sits on the dining side of that wall. The stub wall is gone.</li>
      <li><b>Toilets:</b> realistic fittings everywhere: single-lever mixers, a vessel basin, a wall-hung WC with a soft-close seat, a health faucet, and a hand shower on a slide rail. Each shower has a two-shelf niche for shampoo, conditioner and body wash. A towel rail and hooks sit on the dry wall just outside the glass. The kitchen sink gets a gooseneck mixer.</li>
      <li><b>First-floor landing:</b> the picture frame that hung in mid-air at the foot of the stairs going up is removed.</li>
      <li><b>Master Bedroom 1:</b> no dresser and only one mirror. A floor-to-ceiling cupboard with a full-length mirror on its shutter sits beside the bed (facing north, not reflecting the bed or the door). Next comes a clean desk with cabinets above and no partition. The bed moved so there is 3 ft clear in front of the wardrobe, and the bedside tables are slimmer (16").</li>
      <li><b>Office:</b> the storage beside the desk is closed from floor to ceiling, with no open gap, and the pedestal sits tight against it.</li>
      <li><b>Covered terrace:</b> the drying stand outside the pooja cabin (the "sticks") is removed.</li>
    </ul>
    <p class="note">Last round's fixes are still in: no bathroom heaters, the room picker in the 360 tour, the microwave niche, the stair underside, lighter toilet tiles, the Master Bedroom 2 mirror shutter, office lighting and pooja storage.</p>
  </div>
</section>'''

FIN_CHK = """const chk = [
  ['Guest-room box-bay', 'Guest room rear window: an aluminium box-bay projecting 15" into the backyard, with the sliding window at its outer face and sill at 18"; the seat board spans the bay and the 9" wall. Master Bedroom 2 window: frame at the outer face of the wall.', 'Before frames are fixed'],
  ['Kitchen wall + hand-wash', 'Solid wall between kitchen and dining with a 2\'11" open entrance (no door frame). Hand-wash water and waste on the dining face of that wall, about 2 ft from the north end.', 'Before plaster'],
  ['Shower mixers + niches', 'Concealed diverter bodies for the single-lever shower mixers, a health-faucet point beside every WC, and a 2 ft two-shelf niche in every shower wall.', 'Before tiling'],
  ['Points for later', 'AC points and copper pre-piping in the living room, guest room and office (ACs come later); a dishwasher water/drain point and socket in the backyard; a ceiling box and hook in the void for the chandelier.', 'Before plaster'],
  ['False-ceiling light layout', 'Give the electrician the downlight and cove positions for the living room, guest room, both master bedrooms and office now, so wires come out in the right places.', 'Before plaster'],
  ['Master Bedroom 1 desk wall', 'Two sockets and a data point at desk height at the window end of the wall beside the bed, and a point for the LED strip under the desk cabinets.', 'Before plaster'],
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
