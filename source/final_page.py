# Final version: page text. exec'd by build_page.py (needs json, re, D). Describes the design as it is: no history.
_cf = json.load(open('/tmp/claude-0/s/502535891025/scratchpad/costs_final.json'))
_c = 1.10
def _lk(n): return f'Rs {n / 1e5:.1f} lakh'
FIN_TOTAL = _lk(_cf['grand'])
_P = {int(k): _lk(v * _c) for k, v in _cf['phases'].items()}
def _e(x): return x.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

FIN_NB = {
  'living': 'The 7\'10" sofa on the south wall, a wall-hung TV unit for your TV opposite, accent chairs and a coffee table. False ceiling with a warm cove and downlights.',
  'dining': 'Table for six under the double-height void with the brass cascade chandelier, a 6 ft sideboard on the south wall. The kitchen is behind a solid wall with an open 2\'7" entrance; the hand-wash basin is on that wall.',
  'kitchen': 'Two parallel counters. Hob and chimney on the south wall with the fridge at the end. Opposite, one continuous counter runs from the window to the kitchen wall: sink in the corner under the window, microwave at the far end, base units below and wall units with a loft above.',
  'backyard': 'The whole yard under a double-layer polycarbonate roof, paved. Utensil sink on a granite ledge; a dishwasher point for later.',
  'understair': 'A deep pull-out under the first flight, the inverter bay under the landing, the laundry shelf by the toilet.',
  'gbath': 'Ground-floor toilet in Carrara and bottle green: Carrara-look marble floor to ceiling in the shower, ivory bevelled subway to 4 ft with a marble dado rail and warm putty paint above, a black-and-white marble chequerboard floor laid on the diagonal. Bottle-green painted vanity with a marble top, brass-framed mirror between two sconces, a towel bar beside the basin; towel rail and hooks inside the shower, opposite the mixer.',
  'guest': 'King storage bed, head east. 6\'10" wardrobe with a loft and a full-length mirror door. The window seat sits in a 15" box-bay: 24" deep, nothing below it, nothing on the room floor.',
  'lounge': 'The landing at the glass railing over the dining void; kept clear as a passage.',
  'parents': 'King storage bed, head east. The window seat is in a 15" box-bay, the same as the guest room: 24" deep, nothing below it.',
  'pdress': 'The wardrobe area of Master Bedroom 2: L-shaped wardrobes with lofts; one shutter carries a full-length mirror on the outside.',
  'pbath': 'Master Bedroom 2 toilet in Calacatta and navy: warm-veined Calacatta-look marble floor to ceiling in the shower and as a 4 ft wainscot, pale blue-grey paint above, a Calacatta and grey chequerboard floor. Navy painted vanity, framed mirror and sconces, a towel bar on the wall beside the basin; towel rail and hooks on the inside of the glass, opposite the mixer. Grab bars.',
  'master': 'Queen storage bed, head south, 3 ft clear of the hinged wardrobe. Beside the bed: a tall cupboard with a full-length mirror on its shutter, then the wall-hung study desk with cabinets above. One mirror in the room.',
  'mdress': 'The 6\'8" hinged wardrobe by the door of Master Bedroom 1, with a loft; 3 ft clear in front of it.',
  'mbath': 'Master Bedroom 1 toilet in Statuario, green and walnut: Statuario-look marble floor to ceiling in the shower and as a 4 ft wainscot, muted sage paint above, a Statuario and Verde green chequerboard floor on the diagonal, walnut vanity with a marble top, framed mirror and sconces. Mixer and niche on one end wall of the shower, towel rail and hooks on the other; a towel bar beside the basin.',
  'balcony': 'Two chairs and a tea table, facing east.',
  'office': 'Wall-mounted desk facing north. Beside it one closed storage unit from floor to ceiling (printer and router behind ventilated shutters, files, loft) with the drawer pedestal against it.',
  'bath2': 'Second-floor toilet in Crema and oak: Crema marble-look floor to ceiling in the shower, ivory subway to 4 ft with a marble dado rail and soft olive-stone paint above, a Crema and Emperador brown chequerboard floor on the diagonal, light-oak vanity, framed mirror and sconces. Towel rail and hooks on the inside of the glass; a towel bar beside the basin.',
  'terrace': 'Half the terrace under the removable canvas shade with roll-down blinds; the open half has plants.',
  'terrace2': 'Under the removable shade, just outside the pooja cabin door; the floor is kept clear.',
  'pooja': 'Inside the removable pooja cabin: the backlit jaali mandir on the east wall (you face east), 3 drawers over 2 shutters below the platform.',
}

FIN_PLATES = r"""const plates = [
  ['living_eve', 'Living room in the evening', 'False ceiling with a warm cove and downlights, the 7\'10" sofa, wall-hung TV unit for your TV.', 1],
  ['living', 'Living room, daylight', 'Sofa on the south wall, accent chairs and coffee table, a tall plant in the window corner.', 0],
  ['dining', 'Dining under the double-height void', 'Table for six, a 6 ft sideboard, the brass cascade chandelier dropping from the skylight.', 0],
  ['dining_eve', 'Dining with the lights on', 'The chandelier and downlights in the evening.', 0],
  ['handwash', 'Hand-wash on the kitchen wall', 'The basin on the dining face of the kitchen wall, beside the open kitchen entrance: travertine-look tile behind it, vessel basin, tall single-lever mixer, round mirror.', 0],
  ['kitchen', 'Kitchen, looking towards the backyard', 'Hob run on the left with the fridge at its end. On the right one counter runs from the window to the kitchen wall: sink in the corner, microwave at the end, wall units and a loft above.', 0],
  ['backyard', 'Backyard, covered end to end', 'Double-layer polycarbonate roof on a powder-coated frame, paved; utensil sink on a granite ledge, dishwasher point for later.', 0],
  ['guest', 'Guest bedroom (ground floor)', 'King storage bed with the head to the east, wardrobe with a loft and a full-length mirror door.', 0],
  ['gseat', 'Guest bedroom: the seat in the window', 'The window sits at the outer face of a 15" aluminium box-bay, so the seat is in the window itself: 24" deep, 18" high, nothing below it, cushion, back cushions and a Roman blind.', 0],
  ['parents', 'Master Bedroom 2 (first floor)', 'King storage bed with the head to the east and the bay window seat.', 0],
  ['pseat', 'Master Bedroom 2: the seat in the window', 'The same box-bay seat as the guest room: 5\'8" wide, 24" deep, nothing below it.', 0],
  ['pward', 'Master Bedroom 2: wardrobes and mirror', 'L-shaped wardrobes with lofts; a full-length mirror on the outside of one shutter.', 0],
  ['master', 'Master Bedroom 1', 'Queen storage bed with the head to the south, 3 ft clear in front of the wardrobe. Wall sconces, false ceiling with a cove.', 0],
  ['mstudy', 'Master Bedroom 1: cupboard with mirror, then the desk', 'A 2\'6" floor-to-ceiling cupboard with a full-length mirror on its shutter (facing north, not reflecting the bed or the door), then a wall-hung desk with cabinets above.', 0],
  ['master2', 'Master Bedroom 1, towards the window', 'The cupboard and desk beside the bed; the window end of the room stays open.', 0],
  ['bath', 'Master Bedroom 1 toilet: Statuario, green and walnut', 'Statuario-look marble shower to the ceiling and wainscot to 4 ft, sage paint above, green and white chequerboard floor, walnut vanity, brass-framed mirror between two sconces.', 0],
  ['bathfx', 'Master Bedroom 1 toilet: inside the shower', 'Mixer, hand shower on a slide rail and the two-shelf niche on one end wall; the towel rail and clothes hooks on the wall opposite, at the entry end, away from the overhead shower.', 0],
  ['gbath', 'Ground-floor toilet: the shower', 'Carrara-look marble to the ceiling, the black-and-white chequerboard floor, ivory subway wainscot with a marble dado rail; towel rail and hooks on the end wall opposite the mixer.', 0],
  ['gvan', 'Ground-floor toilet: the vanity', 'Bottle-green painted vanity with a marble top, brass-framed mirror between two linen-shade sconces, the hand-towel bar beside the basin.', 0],
  ['pbath', 'Master Bedroom 2 toilet: Calacatta and navy', 'Calacatta-look marble shower and wainscot, pale blue-grey paint above, Calacatta and grey chequerboard floor, navy vanity; towel rail and hooks on the inside of the glass, opposite the mixer; grab bars.', 0],
  ['bath2', 'Second-floor toilet: Crema and oak', 'Crema marble-look shower to the ceiling, ivory subway wainscot, Crema and Emperador chequerboard floor, oak vanity, framed mirror and sconces.', 0],
  ['stair1', 'The stair from the first-floor landing', 'Granite treads, teak-finish handrail on champagne balusters, guard rail round the stair well.', 0],
  ['office', 'Second-floor office and gym', 'Wall-mounted desk facing north, closed floor-to-ceiling storage beside it with the drawer pedestal against it.', 0],
  ['pooja', 'Pooja cabin (terrace, north-east)', 'The backlit jaali mandir on the east wall, 3 drawers and 2 shutters below the platform.', 0],
  ['pooja_out', 'The covered area outside the pooja cabin', 'Under the removable shade; the floor is kept clear.', 0],
  ['terrace', 'Terrace', 'Half under a removable canvas shade with roll-down blinds; the open half for plants.', 0],
  ['understair', 'Under-stair storage', 'A deep pull-out, the inverter bay and a laundry shelf.', 0],
];"""

# ---------------------------------------------------------------- colour schedule (hex = the colour used in the model)
COLOURS = [
  ('Walls, ceilings, trims', [
    ('All room walls (living, dining, kitchen, bedrooms, office, landing, stair)', 'Matt emulsion, warm off-white', '#E7DFD3'),
    ('All ceilings and false ceilings', 'Matt emulsion, soft white', '#F3F2EF'),
    ('Wall moulding panels, door leaves, skirting-height trims', 'Satin enamel, warm white', '#EFEBE3'),
    ('Door frames and architraves', 'Satin enamel, light warm grey-white', '#E7E3DB'),
    ('Toilet walls above the 4 ft wainscot: GF / Master Bedroom 2 / Master Bedroom 1 / 2F', 'Washable matt emulsion: warm putty / pale blue-grey / muted sage / olive-stone', '#E2DACB / #D8DDDD / #B9BDA8 / #D6D2BC'),
  ]),
  ('Floors and stairs', [
    ('Main floor, whole house (600x1200 GVT, satin)', 'Warm ivory marble look; soft grey-beige veins #CEC8C0', '#F7F3ED'),
    ('Stair treads and risers', 'Light granite, leathered or honed', '#F1EDE7'),
    ('Skirting', 'Cut from the floor tile, 100 mm', '#F7F3ED'),
  ]),
  ('Railings, doors, windows', [
    ('Stair handrail, newel posts, balcony top rail', 'Teak-finish wood (average tone)', '#AC7645'),
    ('Stair balusters and guard-rail balusters', 'MS, painted champagne gold (satin metallic enamel)', '#DFC8A4'),
    ('Landing railing over the void, balcony infill', 'Clear 12 mm toughened glass', 'clear'),
    ('Main door', 'Teak veneer/solid teak, clear PU', '#AC7645'),
    ('Window and sliding-door frames', 'Champagne anodised / powder-coated aluminium', '#CEC5B5'),
    ('Box-bay cladding (guest room and Master Bedroom 2, outside)', 'Powder-coated aluminium, warm grey', '#95908B'),
  ]),
  ('Kitchen and dining', [
    ('Kitchen base units', 'Sage green laminate/acrylic, shaker profile', '#B6BDAD'),
    ('Kitchen wall units, lofts, fridge loft', 'Ivory laminate, shaker profile', '#EBE6DB'),
    ('Kitchen counters (both runs)', 'Light granite (Kashmir White type) or white quartz', '#F3F1EC'),
    ('Kitchen dado (75x300 gloss subway)', 'Light warm grey, grout #CFCAC1', '#DDD8CF'),
    ('Hand-wash wall cladding (300x600)', 'Travertine-look, satin; grout #CBBFAD', '#D6C7AF'),
    ('Cabinet handles, hand-wash mixer, mirror frames', 'Brushed brass / gold PVD', '#DFC8A4'),
  ]),
  ('Wardrobes and joinery', [
    ('All wardrobes, lofts, Master Bedroom 1 cupboard and desk cabinets, crockery sideboard', 'Ivory laminate, shaker profile', '#EBE6DB'),
    ('TV unit, window-seat boards, desk tops, 2F toilet vanity, under-stair fronts', 'Light oak laminate/veneer (Merino Light Drift Oak 14172 class)', '#90755A'),
    ('Master Bedroom 1 toilet vanity', 'Walnut veneer/laminate', '#76604A'),
    ('Ground-floor toilet vanity', 'Bottle green, satin PU paint', '#2F4A3D'),
    ('Master Bedroom 2 toilet vanity', 'Navy, satin PU paint', '#27364A'),
  ]),
  ('Ground-floor toilet: Carrara and bottle green', [
    ('Shower walls floor to ceiling (600x1200 Carrara-look, honed)', 'White with soft grey veins #B4B5B3; grout #DEDDD9', '#ECEBE7'),
    ('Other walls to 4 ft (75x300 bevelled subway, gloss, brick bond)', 'Ivory; grout #DCD5C8', '#EFE9DD'),
    ('Dado rail on the wainscot (60 mm bullnose)', 'Carrara-look, as the shower', '#ECEBE7'),
    ('Floor (300x300, matt R10, chequerboard on the diagonal)', 'Carrara #E9E8E4 + Nero Marquina #2B2A2A (white veins #CFCBC4); grout #BEBCB7', '#E9E8E4 / #2B2A2A'),
  ]),
  ('Master Bedroom 2 toilet: Calacatta and navy', [
    ('Shower walls floor to ceiling + other walls to 4 ft (600x1200 Calacatta-look, honed)', 'Warm white with gold-beige veins #C8B596; grout #E4DED3', '#F2EDE4'),
    ('Dado rail on the wainscot (60 mm bullnose)', 'Calacatta-look', '#F2EDE4'),
    ('Floor (400x400, matt R10, chequerboard straight)', 'Calacatta #F0EBE2 + Bardiglio grey #8C9095 (veins #C9CCCE); grout #C8C3BA', '#F0EBE2 / #8C9095'),
  ]),
  ('Master Bedroom 1 toilet: Statuario, green and walnut', [
    ('Shower walls floor to ceiling + other walls to 4 ft (600x1200 Statuario-look, honed)', 'White with grey veins #9C9995; grout #DFDEDA', '#EEEDEA'),
    ('Dado rail on the wainscot (60 mm bullnose)', 'Statuario-look', '#EEEDEA'),
    ('Floor (300x300, matt R10, chequerboard on the diagonal)', 'Statuario #EEEDEA + Verde green #3E4A40 (veins #8A978A); grout #BFC0BA', '#EEEDEA / #3E4A40'),
  ]),
  ('Second-floor toilet: Crema and oak', [
    ('Shower walls floor to ceiling (600x1200 Crema marble-look, honed)', 'Warm cream with soft beige veins #CCB898; grout #CDBDA2', '#E5D8C3'),
    ('Other walls to 4 ft (75x300 bevelled subway, gloss, brick bond)', 'Ivory; grout #D9CDB8', '#EEE5D3'),
    ('Dado rail on the wainscot (60 mm bullnose)', 'Crema marble-look', '#E5D8C3'),
    ('Floor (300x300, matt R10, chequerboard on the diagonal)', 'Crema #E5D8C3 + Emperador brown #6E5444 (veins #9A806C); grout #B8A88F', '#E5D8C3 / #6E5444'),
  ]),
  ('Toilet fittings, all four', [
    ('Taps, shower set, towel rails and bars, hooks, mirror frames, sconces, niche edge, flush plate', 'Brushed gold PVD (aged-brass look)', '#DFC8A4'),
    ('Vanity tops', 'Marble-look to match each shower: #ECEBE7 (GF), #F2EDE4 (MB2), #EEEDEA (MB1), #E9DFCD (2F)', '#ECEBE7 / #F2EDE4 / #EEEDEA / #E9DFCD'),
    ('Niche shelves', 'White quartz', '#F3F1EC'),
    ('WC, basin', 'White vitreous china', '#F6F6F3'),
  ]),
]

def _sw(hexes):
    out = []
    for h in re.findall(r'#[0-9A-Fa-f]{6}', hexes):
        r, g, b = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
        out.append(f'<span class="sw" style="background:{h}" title="{h}"></span>')
    return ''.join(out) or '<span class="sw sw-clear" title="clear glass"></span>'

def _rgb(hexes):
    hs = re.findall(r'#[0-9A-Fa-f]{6}', hexes)
    if len(hs) != 1: return ''
    h = hs[0]; return f'RGB {int(h[1:3], 16)}, {int(h[3:5], 16)}, {int(h[5:7], 16)}'

_rows = []
for g, items in COLOURS:
    _rows.append(f'<tr class="cg"><th colspan="4">{_e(g)}</th></tr>')
    for el, fin, hx_ in items:
        _rows.append(f'<tr><td>{_sw(hx_)}</td><td><b>{_e(el)}</b></td><td>{_e(fin)}</td><td class="hx"><code>{_e(hx_)}</code><br><small>{_rgb(hx_)}</small></td></tr>')

FIN_TILES = f'''<section class="band" id="tiles">
  <div class="wrap">
    <h2>Tiles for the builder</h2>
    <p class="lede">One large-format floor tile everywhere you walk barefoot; the toilets are classic: marble-look showers to the ceiling, a 4 ft wainscot with a dado rail, marble chequerboard floors. Colours are in the schedule below.</p>
    <div class="scroll"><table class="stack">
      <thead><tr><th>Area</th><th>Tile</th><th>Size, finish</th><th>Laying</th><th class="n">Net sq ft</th><th class="n">Order (+wastage)</th></tr></thead><tbody>
      <tr><td><b>Living, dining, kitchen, bedrooms, landing, passages, office, walk-in</b></td><td>Glazed vitrified (GVT), warm ivory marble look</td><td>600×1200 mm, satin or matt</td><td>Long side east–west, straight stack, 2 mm joints, epoxy grout matched to the tile, no thresholds between rooms</td><td class="n">≈1,250</td><td class="n">≈1,375</td></tr>
      <tr><td><b>Skirting</b></td><td>Cut from the floor tile</td><td>100 mm high</td><td>Flush, polished edge up</td><td class="n">≈450 rft</td><td class="n">in the above</td></tr>
      <tr><td><b>Stairs</b></td><td>Light granite, leathered or honed</td><td>18 mm single-piece treads with rounded nosing</td><td>Two anti-slip grooves per tread</td><td class="n">28 + 28 risers</td><td class="n">+2 spare</td></tr>
      <tr><td><b>GF toilet</b></td><td>Floor: Carrara + Nero Marquina chequerboard. Shower walls floor to ceiling: Carrara-look. Other walls to 4 ft: ivory bevelled subway</td><td>Floor 300×300 matt R10; 600×1200 honed; 75×300 gloss</td><td>Floor on the diagonal, sloped to a linear drain along the mixer wall; subway in brick bond</td><td class="n">36 floor, ≈140 wall</td><td class="n">≈40 / ≈155</td></tr>
      <tr><td><b>Master Bedroom 2 toilet</b></td><td>Floor: Calacatta + Bardiglio grey chequerboard. Shower walls floor to ceiling and other walls to 4 ft: Calacatta-look</td><td>Floor 400×400 matt R10; 600×1200 honed</td><td>Floor straight, centred on the room; cut round the 5'0" sill window</td><td class="n">35 floor, ≈115 wall</td><td class="n">≈39 / ≈130</td></tr>
      <tr><td><b>Master Bedroom 1 toilet</b></td><td>Floor: Statuario + Verde green chequerboard. Shower walls floor to ceiling and other walls to 4 ft: Statuario-look</td><td>Floor 300×300 matt R10; 600×1200 honed</td><td>Floor on the diagonal; veins book-matched in the shower</td><td class="n">51 floor, ≈175 wall</td><td class="n">≈56 / ≈195</td></tr>
      <tr><td><b>2F toilet</b></td><td>Floor: Crema + Emperador chequerboard. Shower walls floor to ceiling: Crema marble-look. Other walls to 4 ft: ivory bevelled subway</td><td>Floor 300×300 matt R10; 600×1200 honed; 75×300 gloss</td><td>Floor on the diagonal; cut round the 5'0" sill window</td><td class="n">34 floor, ≈120 wall</td><td class="n">≈38 / ≈135</td></tr>
      <tr><td><b>All four toilets</b></td><td>60 mm marble-look bullnose dado rail on top of the 4 ft wainscot; two-shelf niche lined in the shower tile</td><td>≈60 rft</td><td>10–15 mm step-down at the door with a stone threshold</td><td class="n">—</td><td class="n">—</td></tr>
      <tr><td><b>Kitchen dado</b></td><td>Light warm grey gloss subway</td><td>75×300 mm</td><td>Brick bond, counter to wall units on both runs</td><td class="n">≈55</td><td class="n">≈62</td></tr>
      <tr><td><b>Hand-wash wall (dining side)</b></td><td>Travertine-look</td><td>300×600 mm satin</td><td>From floor to 7'3" behind the basin, 2'7" wide</td><td class="n">≈19</td><td class="n">≈22</td></tr>
      <tr><td><b>Backyard</b></td><td>Matt stone-look outdoor pavers</td><td>600×600 mm, anti-skid</td><td>Fall of 1:100 to a drain along the rear wall</td><td class="n">≈150</td><td class="n">≈165</td></tr>
      </tbody></table></div>
    <p class="note">Quantities are measured from the booklet plan; have the builder confirm on site before ordering. Buy each tile from one batch and keep 3–4 spares.</p>
  </div>
</section>

<section class="band sagebar" id="colours">
  <div class="wrap">
    <h2>Colour schedule</h2>
    <p class="lede">The exact colours used in the renders, as hex and RGB codes. Paint shops can tint to a hex code or a printed swatch; for tiles and laminates, take the printout to the dealer and compare under daylight. Put up a paint sample patch on the wall and check it in morning and evening light before painting a whole room.</p>
    <div class="scroll"><table class="stack ctab">
      <thead><tr><th>Colour</th><th>Where</th><th>Finish</th><th>Code</th></tr></thead><tbody>
      {"".join(_rows)}
      </tbody></table></div>
    <p class="note">Screens show colours differently; the code is exact, the swatch on your screen is not. Textured finishes (oak, walnut, teak) list their average tone; marble-look tiles list the base colour and the vein colour.</p>
  </div>
</section>'''

FIN_CSS = """.sw{display:inline-block;width:44px;height:44px;border-radius:6px;border:1px solid rgba(0,0,0,.15);vertical-align:middle;margin:2px 4px 2px 0}
.sw-clear{background:linear-gradient(135deg,#fff 45%,#cfd8dc 50%,#fff 55%)}
.ctab td.hx code{font-size:15px;white-space:nowrap}.ctab tr.cg th{background:var(--card);text-align:left;font-size:17px;padding-top:16px}
@media print{.sw{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
"""

FIN_INTRO = f'''<section class="band" id="diff">
  <div class="wrap">
    <h2>Your interiors: about {FIN_TOTAL}, paid in three phases</h2>
    <div class="costsum phases">
      <div><span>Phase 1: while the builder is on site</span><b>{_P[1]}</b><small>Tiles, granite stairs, railing, door frames, wiring and plumbing points, wall-hung WC cisterns, concealed shower mixers, shower niches and drains, the two box-bay windows, the kitchen wall and platform.</small></div>
      <div><span>Phase 2: before you move in</span><b>{_P[2]}</b><small>Ceilings, paint, kitchen, wardrobes and lofts, beds, toilet glass and vanities, sofa, dining, 2 ACs, inverter, pooja cabin.</small></div>
      <div><span>Phase 3: after you move in</span><b>{_P[3]}</b><small>Window-seat boards and cushions, the study desk, office storage, decor, terrace and balcony.</small></div>
    </div>
    <p>All three include a 10% contingency; the line-by-line list is in the <a href="#phases">cost section</a>. Phase 1 is what the builder must know before he tiles, plasters or fixes window frames: see the <a href="#builder">builder checklist</a>.</p>
    <h3 style="margin-top:28px">What you get</h3>
    <table class="stack"><thead><tr><th>Item</th><th>What you get</th></tr></thead><tbody>
      <tr><td>Ceilings and lighting</td><td>Gypsum false ceilings with warm cove lighting in 5 rooms, downlights, wall mouldings, sconces</td></tr>
      <tr><td>Floors and stairs</td><td>600×1200 warm ivory floor tile throughout, granite stair treads, door frames on both faces of every door</td></tr>
      <tr><td>Kitchen</td><td>BWP plywood cabinets, a 10 ft sink-side counter running to the wall with wall units and a loft above, light granite counters</td></tr>
      <tr><td>Toilets</td><td>Classic marble-look showers to the ceiling, 4 ft wainscot with a marble dado rail, marble chequerboard floors, painted or walnut vanities with marble tops, framed mirrors with sconces, wall-hung WCs, brushed-gold fittings, towel rail inside every shower and a towel bar by every basin, 25 L geysers</td></tr>
      <tr><td>Bedrooms</td><td>Box-bay window seats in the guest room and Master Bedroom 2, 8" mattresses, wardrobes with lofts, the study desk in Master Bedroom 1</td></tr>
      <tr><td>Living and dining</td><td>7'10" sofa, brass cascade chandelier in the void, 6-seater dining</td></tr>
      <tr><td>Outside</td><td>Backyard under a double-layer polycarbonate roof, removable pooja cabin with a custom backlit jaali mandir, removable terrace shade</td></tr>
    </tbody></table>
  </div>
</section>'''

FIN_ROOMS = r"""const rooms = [
  ['Living (front, south-east)', ['7\'10" sofa on the south wall facing the TV, two accent chairs and a coffee table.', 'Wall-hung 6 ft TV unit for your existing TV on the north wall.', 'Shoe cabinet by the main door; a tall plant in the window corner.', 'False ceiling with a warm cove and downlights.']],
  ['Dining (void)', ['6-seater table centred under the skylight, brass cascade chandelier through the double height.', '6 ft crockery sideboard on the south wall.', 'Hand-wash basin on the dining face of the kitchen wall, beside the open kitchen entrance.']],
  ['Kitchen (rear, south-west)', ['Solid wall to the dining with an open 2\'7" entrance between the sink counter and the fridge.', 'Hob counter 7\'6" x 2\'0" on the south wall with the chimney; fridge (70 cm slot) at its end with a loft above.', 'Sink counter 10\'0" x 1\'10" from the window to the kitchen wall: sink in the corner under the window, microwave at the far end, base units below, wall units and a loft above.', '3 ft aisle between the counters.']],
  ['Guest room (rear, north-west, GF)', ['King storage bed, head east, two bedside tables.', '6\'10" wardrobe with a loft on the south wall; one door is a full-length mirror.', 'Window seat in a 15" aluminium box-bay: 6\'10" wide, 24" deep, 18" high, nothing below it; Roman blind.']],
  ['Master Bedroom 2 (rear, north-west, 1F)', ['King storage bed, head east.', 'L-shaped wardrobes (4\'10" + 4\'1") with lofts; a full-length mirror on the outside of one shutter.', 'Window seat in a 15" box-bay: 5\'8" wide, 24" deep, nothing below it.']],
  ['Master Bedroom 1 (front, south-east, 1F)', ['Queen storage bed, head south, 16" bedside tables, brass wall sconces.', '6\'8" hinged wardrobe with a loft by the door, 3 ft clear in front of it.', 'South wall beside the bed: 2\'6" floor-to-ceiling cupboard with the room\'s only mirror on its shutter (faces north), then a 3\'4" wall-hung desk with cabinets above and a swivel chair.']],
  ['Toilets', ['GF: Carrara and bottle green. Master Bedroom 2: Calacatta and navy. Master Bedroom 1: Statuario, Verde green and walnut. 2F: Crema and oak.', 'Every wall inside the shower in marble-look porcelain floor to ceiling; elsewhere a 4 ft wainscot capped by a marble dado rail, heritage paint above.', 'Wall-hung WC with health faucet, vessel basin on a wall-hung vanity with a marble top, tall single-lever mixer, portrait mirror in a slim brass frame between two linen-shade sconces, 25 L geyser above the WC.', 'Shower: concealed mixer, hand shower on a slide rail, 300 mm ceiling-mounted overhead shower, two-shelf lit niche, linear drain.', 'Towel rail and three clothes hooks inside the shower, opposite the mixer (end wall in GF and Master Bedroom 1, inside of the glass in Master Bedroom 2 and 2F), and a 45 cm towel bar beside every basin for the hand towel.']],
  ['Office + gym (rear, north-west, 2F)', ['4.5 ft wall-mounted desk on the north wall, ergonomic chair.', 'Closed storage 1\'6" wide from floor to ceiling beside the desk, drawer pedestal against it.', 'Sofa-cum-bed, gym mirror and yoga mat.']],
  ['Pooja cabin (terrace, north-east)', ['Removable prefab cabin (about 6\'1" x 5\'5") on a raised modular deck, fixed to nothing on the building.', 'Backlit CNC jaali mandir on the east wall, brass bells; 3 drawers over 2 shutters below the platform.']],
  ['Terrace + parking', ['Removable canvas shade over half the terrace on weighted planter bases, roll-down side blinds; plants on the open half.', 'Parking: wall guards and a wheel stop; EV charging point at the inner end of the bay.']],
];"""

FIN_STORE = r"""const store = [
  ['Master Bedroom 1', '6\'8" hinged wardrobe + loft, 2\'6" tall cupboard, desk cabinets', '≈12½ ft', 'Clothes for two, long hanging, files and books'],
  ['Master Bedroom 2', 'L-shaped wardrobes with lofts', '9 ft', 'Clothes, saris, a locker, bedding in the lofts'],
  ['2F walk-in', 'Hanging + shelves, seasonal storage', '10 ft', 'Winter wear, luggage, extra bedding'],
  ['Guest room', 'Wardrobe with loft', '6\'10"', 'Guest use plus overflow linen'],
  ['3 beds', 'Box / hydraulic storage', '3 beds', 'Quilts, blankets, rarely used items'],
  ['Dining', 'Crockery sideboard', '6 ft', 'Crockery, glassware, cutlery, table linen'],
  ['Kitchen', 'Base units on both runs, wall units + loft over the sink run, fridge loft', '≈17½ ft base', 'Daily crockery, groceries, appliances'],
  ['Under-stair', 'Deep pull-out, laundry shelf, inverter bay', '≈8 ft', 'Big vessels, festive dinner sets, cleaning supplies'],
  ['Living', 'TV unit, shoe cabinet', '≈9 ft', 'Media, everyday shoes'],
  ['Office', 'Floor-to-ceiling unit + drawer pedestal', '1\'6" + pedestal', 'Printer, router, files'],
  ['Pooja cabin', 'Drawers and shutters under the mandir', '4\'7"', 'Pooja items, diyas, incense'],
];"""

FIN_POWER = '''<section class="band" id="power">
  <div class="wrap cols">
    <div>
      <h2>Inverter: under the stairs, wired at the DB</h2>
      <ul class="list">
        <li><b>Unit:</b> Luminous Zelio+ 1700 (1.5 kVA pure sine wave, 24 V) with 2 × 150 Ah tall tubular batteries.</li>
        <li><b>Runs:</b> all lights, all fans (BLDC, about 30 W each), fridge, Wi-Fi, TV, the desks, RO and the pooja cabin light.</li>
        <li><b>Does not run:</b> ACs, geysers, induction, microwave, washing machine. These stay on mains only.</li>
        <li><b>Builder, phase 1:</b> a separate inverter circuit at the distribution board for the loads above, and a 16 A point plus earthing in the under-stair bay.</li>
      </ul>
    </div>
    <div>
      <h2>Under the stairs</h2>
      <ul class="list">
        <li><b>Tallest part (by the landing):</b> louvred cabinet for the inverter and batteries, ventilated top and bottom, lockable.</li>
        <li><b>Laundry:</b> front-load washing machine (66 cm slot) with a shelf above, next to the GF toilet plumbing.</li>
        <li><b>Lower steps:</b> a full-depth pull-out on heavy runners for big vessels and festive dinner sets.</li>
        <li>Fronts in light oak shaker panels.</li>
      </ul>
      <figure class="plate" style="margin-top:14px"><img src="img/understair.jpg" alt="Render of the under-stair storage: pull-out, louvred inverter cabinet and laundry shelf"></figure>
    </div>
  </div>
</section>'''

FIN_VASTU_ADD = "  ['Mirrors', 'One mirror in each bedroom, none facing the bed: in Master Bedroom 1 it is on the cupboard shutter on the south wall and faces north; in Master Bedroom 2 and the guest room it is on a wardrobe shutter beside the bed.'],\n"

FIN_CHK = r"""const chk = [
  ['Approve and order tiles', 'Main floor, stairs, toilets, kitchen dado and hand-wash wall as in the tile schedule and colour schedule. One batch per tile type.', 'Urgent'],
  ['Box-bay windows', 'Guest room (GF) and Master Bedroom 2 (1F) rear windows: a 15" powder-coated aluminium box-bay with the sliding window at its outer face, sill at 18" above the floor, and 2 steel seat bearers built into the wall below each window. Check the society allows the 15" projection.', 'Before window frames'],
  ['Kitchen wall + platform', 'Solid wall between kitchen and dining with a 2\'7" open entrance (no door) between the end of the sink counter and the fridge. Granite platform: sink run 10\'0" x 1\'10" from the window to the kitchen wall with the sink in the corner; hob run 7\'6" x 2\'0". Dado to 2 ft above both counters. Chimney duct along the ceiling to the rear (west) wall.', 'Before plaster and platform'],
  ['Hand-wash', 'Water and waste on the dining face of the kitchen wall, about 2 ft from the north end, basin at 33"; travertine-look tile behind it.', 'Before plaster'],
  ['Wall-hung WCs', 'In-wall concealed cistern frame for a wall-hung WC in all four toilets, with a health-faucet point beside each.', 'Before the wall is closed'],
  ['Showers', 'GF and Master Bedroom 1: the concealed mixer, hand-shower rail and niche go on the short end wall of the shower; the towel rail and hooks on the opposite end wall. Master Bedroom 2 and 2F: mixer and niche on the outer side wall. A ceiling point for the 300 mm overhead shower arm, a two-shelf niche (sizes in the cost list), a linear drain along the mixer wall and the floor sloped to it.', 'Before tiling'],
  ['Geyser and exhaust points', 'In every toilet: a 16 A geyser point above the WC at about 6\'6" with hot lines to the shower mixer and basin; an exhaust-fan point at the ventilator, and the ventilator ordered with a 150 mm fan cut-out in its glass; two sconce points either side of the mirror at 5\'8"; LED feeds for the niche and vanity glow.', 'Before plaster'],
  ['Electrical points', 'False-ceiling light and cove layout (living, guest, both master bedrooms, office); AC points + copper pre-piping for the 3 later ACs; chandelier hook and ceiling box in the void; kitchen sockets along both counters (microwave at the end of the sink run, RO, chimney); TV conduit; data points at the office desk and the Master Bedroom 1 desk; EV point in the parking; weatherproof socket + light near the pooja cabin.', 'Before plaster'],
  ['Inverter wiring', 'Separate inverter circuit at the DB for lights, fans and key sockets, plus a 16 A point and earthing in the under-stair bay.', 'Before plaster'],
  ['Doors', 'Master Bedroom 2 and office doors hinged on the other jamb so they open against the wall. Architrave casing on both faces of every internal door.', 'Before frames are fixed'],
  ['Stairs + railing', 'Single-piece light granite treads with rounded nosing; fixing points for the handrail and the guard rails round the stair well on 1F and 2F; balusters at 4" gaps.', 'With flooring'],
  ['Backyard', 'Water inlet and drain for the utensil sink and dishwasher, a 16 A socket, two light points, paving with a fall to the rear drain, and a gutter + down-pipe for the roof. Confirm the society allows covering the yard.', 'Before paving'],
  ['Toilet levels', 'A 10–15 mm step-down at every toilet door with a stone threshold.', 'With flooring'],
  ['Terrace', 'The covered half sloped to a rainwater outlet; nothing fixed for the cabin or the shade.', 'Before terrace tiling'],
];"""

FIN_CALLS = r"""const calls = [
  'Queen bed in Master Bedroom 1, so there is 3 ft in front of the hinged wardrobe and the cupboard and desk fit beside the bed.',
  'One mirror per bedroom, never facing the bed.',
  'Kitchen closed off by a solid wall with an open entrance; the sink-side counter runs the full length, with storage above and below it.',
  'Utensil washing and the dishwasher outside in the covered wet kitchen.',
  'One floor tile for the whole house; classic toilets in marble-look tile, each in its own colours, with the shower tiled to the ceiling.',
  'Bath towels and clothes hang inside the shower, opposite the mixer; the hand towel on a bar beside the basin.',
  'Window seats in box-bays, so they sit in the window and take nothing from the room.',
  'Pooja in a removable prefab cabin in the north-east corner of the terrace, with nothing above it.',
  'No smart-home: plain switches, warm LEDs, a few lamps.',
];"""

FIN_QS = r"""const qs = [
  'Your fridge and washing machine: what are their widths? The fridge slot is 70 cm and the laundry slot about 66 cm.',
  'Wall-hung WCs add about Rs 64,000 over the builder floor-mounted WCs. Keep them? This has to be decided before the toilet walls are tiled.',
  'Does the builder have a light granite (Kashmir White type) for the kitchen platform? If not, white quartz is about Rs 9,000 more.',
  'Does the society allow the two 15" box-bay windows at the rear, the backyard roof, and the removable cabin and shade on the terrace?',
  'Sofa-cum-bed colour in the office: navy or linen?',
];"""

def final(s):
    s = s.replace('<title>Villament Interior Design</title>', '<title>Villament Interiors, Final</title>')
    s = re.sub(r'<meta name="claude:search" content="[^"]*">', '<meta name="claude:search" content="The final interior design of a villament: a 360-degree room-by-room walkthrough, a rotatable 3D model, photoreal renders, furnished plans, a tile schedule, an exact colour schedule with hex codes, a builder checklist and a cost sheet split into three payment phases (during construction, before moving in, after moving in). Also called a fit-out plan or phased interior budget.">', s, 1)
    a = s.index('<section class="band">'); b = s.index('</section>', a) + len('</section>')
    s = s[:a] + FIN_INTRO + s[b:]
    a = s.index('<section class="band" id="tiles">'); b = s.index('</section>', a) + len('</section>')
    s = s[:a] + FIN_TILES + s[b:]
    a = s.index('<section class="band" id="power">'); b = s.index('</section>', a) + len('</section>')
    s = s[:a] + FIN_POWER + s[b:]
    s = s.replace('@media(max-width:820px)', FIN_CSS + '@media(max-width:820px)', 1)
    s = s.replace('<a href="#tiles">Tiles for the builder</a>', '<a href="#diff">Summary</a><a href="#tiles">Tiles</a><a href="#colours">Colours</a>', 1)
    for key, rep in (('const plates = [', FIN_PLATES), ('const rooms = [', FIN_ROOMS), ('const store = [', FIN_STORE),
                     ('const chk = [', FIN_CHK), ('const calls = [', FIN_CALLS), ('const qs = [', FIN_QS)):
        i = s.index(key); j = s.index('\n];', i) + 3
        s = s[:i] + rep + s[j:]
    i = s.index('const vastu = ['); j = s.index('\n];', i)
    s = s[:j + 1] + FIN_VASTU_ADD + s[j + 1:]
    s = s.replace('First cut of the interior design, December 2026.', 'Final interior design, December 2026.', 1)
    return s
