"""Room-by-room interior cost estimate (INR, incl. GST) for Gulmohar Villa.
Outputs: site/costs_fragment.html, costs.csv, costs.json
'seen' = price seen on a retailer/brand listing (Jun-Dec 2026); 'rate' = market rate per sq ft / rft
from published 2026 guides x measured quantity; 'est' = my estimate for a comparable product."""
import csv, json, html

L = {  # sources
 'van': 'https://www.flipkart.com/montage-wash-basin-vanity-high-quality-hdhmr-engineered-wood-wall-mounted-cabinet-dms00049-table-top/p/itm738bb60d75025',
 'grab': 'https://www.amazon.in/Viking-Grab-Bar-Stainless-Brushed/dp/B0CLX6V1H9',
 'ledm': 'https://www.amazon.in/STARLEAD-Bathroom-Mirror-LED-Lights-Bathroom-LED-Mirror-Waterproof/dp/B08Y6PS99C',
 'lam': 'https://www.merinolaminates.com/en/design/14172-light-drift-oak/',
 'gey25': 'https://www.vijaysales.com/p/218898/racold-omnis-rs-25-litres-5-star-storage-water-geyser-with-2000-watts-white',
 'gey15': 'https://www.smartprix.com/geysers/crompton-brand/price-5000_to_7000',
 'heat': 'https://www.bajajfinserv.in/wall-mounted-room-heaters',
 'kit': 'https://www.designcafe.com/blog/modular-kitchen-interiors/modular-kitchen-cost-in-kolkata/',
 'ward': 'https://www.nobroker.in/interiors/design-guides/modular-wardrobe-price/',
 'ward2': 'https://plywood.royaletouche.com/blogs/plywood-wardrobe-cost',
 'tile': 'https://m.indiamart.com/impcat/glazed-vitrified-tiles.html',
 'bed_k': 'https://www.flipkart.com/wakefit-leo-engineered-wood-king-hydraulic-bed/p/itmfb7ef2ab27ac6',
 'bed_sw': 'https://www.flipkart.com/wakefit-andromeda-solid-wood-king-hydraulic-bed/p/itm1a5a61271fb15',
 'bed_q': 'https://www.flipkart.com/wakefit-andromeda-solid-wood-queen-hydraulic-bed/p/itm6570afffffec7',
 'matt': 'https://bestbuysindia.com/product/wakefit-shapesense-orthopedic-classic-memory-foam-mattress-10-years-warranty-mattress-king-bed-8-inch-bed-mattress-king-size-78x72x8-inches-medium-firm',
 'sofa': 'https://www.pepperfry.com/category/3-seater-sofas.html',
 'fab': 'https://www.woodenstreet.com/fabric-sofas',
 'dine': 'https://www.woodenstreet.com/product/janet-cushioned-6-seater-dining-set-honey-finish',
 'tv65': 'https://www.smartprix.com/tvs/best-65-inch-smart-tv-list',
 'tv55': 'https://www.91mobiles.com/reviews/best-tvs-in-india-across-price-ranges-2026/amp/',
 'ac': 'https://www.smartprix.com/air_conditioners/daikin-mtkm50xv16-1-5-ton-5-star-2026-inverter-ppd1r3bcczes',
 'fan': 'https://zoutons.com/news/vijay-sales-fan-price-october-2026',
 'cob': 'https://m.indiamart.com/impcat/wipro-led-light.html',
 'ceil': 'https://aecord.com/blog/gypsum-false-ceiling-cost-per-sq-ft-india-2026',
 'paint': 'https://www.asianpaints.com/blogs/painting-cost-per-sq-ft-india.html',
 'glass': 'https://www.studiomatrx.org/guides/shower-cost-india',
 'jaq': 'https://m.indiamart.com/impcat/jaquar-wall-mixer.html',
 'curt': 'https://www.studiomatrx.org/guides/curtain-cost-per-window-india',
 'inv': 'https://www.luminousindia.com/home-inverters/optimus-3500',
 'fridge': 'https://www.smartprix.com/refrigerators/lg-brand/price-50000_to_70000',
 'mw': 'https://www.reliancedigital.in/lg-32-l-convection-microwave-oven-with-motorized-rotisserie-mc3286blu/p/494227028',
 'af': 'https://www.domesticappliances.philips.co.in/philips-6-2-litre-large-airfryer-na130-00',
 'ind': 'https://www.pricebefore.com/prestige-pic-6-1-v3-2000-watt-induction-cooktop-black-p373824.html',
 'chim': 'https://www.smartprix.com/chimneys/faber-brand',
 'hob': 'https://www.vijaysales.com/p/227643/faber-bella-ht754-br-ai-glass-hobtop-with-4-full-brass-burners-premium-metal-knobs-cast-iron-pan-support-black',
 'dw': 'https://www.flipkart.com/bosch-sms66gw01i-free-standing-13-place-settings-dishwasher/p/itmfdzsgahybprgb',
 'ro': 'https://www.smartprix.com/water_purifiers/?asc=1',
 'wm': 'https://www.mysmartprice.com/appliance/lg-9-kg-fully-automatic-front-load-washing-machinefhb1209z4w-msf1001878',
 'chair': 'https://www.pricebefore.com/green-soul-jupiter-superb-2026-edition-b0dst8jhb6-m1030672',
 'db': 'https://www.ubuy.co.in/product/R48312SM0-handbode-hex-dumbbell-sets-with-rack-150-400-lb-rubber-encased-dumbbells-for-strength-training-exercise-fitness-home-gym',
 'osofa': 'https://m.indiamart.com/sitoro/outdoor-sofa.html',
 'swing': 'https://www.pepperfry.com/discover/wicker-swings.html',
 'perg': 'https://alukraft.pages.dev/products/pergolas/',
 'wpc': 'https://m.indiamart.com/impcat/wpc-pergola.html',
 'wdesk': 'https://www.pepperfry.com/category/wall-mounted-tables.html',
 'shade': 'https://m.indiamart.com/impcat/waterproof-canopies.html',
 'blind': 'https://m.indiamart.com/impcat/roll-up-blind.html',
 'cabin': 'https://m.indiamart.com/impcat/portable-log-cabins.html',
}

# (room, item, spec/product, qty, unit, rate, basis, src)
R = []
def add(room, item, spec, qty, unit, rate, basis, src=None):
    R.append(dict(room=room, item=item, spec=spec, qty=qty, unit=unit, rate=rate, amount=round(qty * rate), basis=basis, src=L.get(src)))

W = 'Whole house'
add(W, 'Floor tile upgrade', 'Kajaria/Somany 600x1200 satin marble-look GVT; you pay the difference over the builder\'s basic 2x2 (assumed ~Rs 45/sq ft credit)', 1375, 'sq ft', 45, 'rate', 'tile')
add(W, 'Terrace + balcony wood-look tiles', '200x1200 matt anti-skid, incl. 8% wastage', 350, 'sq ft', 65, 'rate', 'tile')
add(W, 'Granite stair treads upgrade', 'Light granite treads + risers instead of vitrified (difference)', 1, 'lot', 35000, 'est')
add(W, 'Anti-skid toilet floor tiles', '600x600 matt anti-skid (R11) greige in all 4 toilets; the builder spec says anti-skid, insist on R11 matt, not glossy. Upgrade over builder rate, incl. 8% wastage', 170, 'sq ft', 25, 'est', 'tile')
add(W, 'Accent wall tiles (toilets)', 'One accent wall per toilet, the shower wall: terracotta zellige-look (GF), soft blue (MB2), sage fluted (MB1), charcoal (2F); extra over the builder tile', 200, 'sq ft', 150, 'est', 'tile')
add(W, 'Travertine-look base wall tiles (toilets)', 'Same warm 600x1200 matt stone-look on the other walls of all four toilets, instead of plain white; extra over the builder tile', 600, 'sq ft', 55, 'est', 'tile')
add(W, 'Anti-skid floor tiles (toilets)', 'The same matt stone-look floor in all four toilets, extra over the builder tile', 150, 'sq ft', 80, 'est', 'tile')
add(W, 'Brass trim + lit shower niches', 'Brass tile edge at 7 ft in all toilets, one LED-lit niche per shower', 4, 'toilet', 6000, 'est')
add(W, 'Premium paint', 'Asian Paints Royale-class emulsion over builder putty, walls + ceilings', 7000, 'sq ft', 22, 'rate', 'paint')
add(W, 'Inverter', 'Luminous Optimus 3500 (3 kVA pure sine)', 1, 'no', 20899, 'seen', 'inv')
add(W, 'Inverter batteries', '150 Ah tall tubular (Luminous LPTT12150H class); 3 if the inverter is 36 V, 2 if 24 V', 3, 'no', 16000, 'est', 'inv')
add(W, 'Inverter wiring + trolley', 'Separate inverter circuit at the DB (lights, fans, router, fridge)', 1, 'lot', 7000, 'est')
add(W, 'BLDC ceiling fans', 'Atomberg Renesa 1200 mm (living, guest, both master bedrooms, office)', 5, 'no', 3899, 'seen', 'fan')
add(W, 'COB downlights', 'Wipro/Philips 6-9 W COB, 2700 K (all rooms + passages; 4 extra in the top-floor office)', 64, 'no', 740, 'seen', 'cob')
add(W, 'Stair railing upgrade + stair-well guards', 'Teak handrail on brass-finish square balusters (4" gaps), newel posts, plus 1 m guard rails round the open stair well on the 1F and 2F; difference over the builder MS railing', 60, 'rft', 1400, 'est')
add(W, 'Door frames + architraves', 'Moulded casing on both faces of all 9 internal doors, so every leaf sits in a proper frame', 9, 'door', 3500, 'est')
add(W, 'Electrician labour (lights, fans, coves)', 'Fixing + cove drivers + switch changes', 1, 'lot', 30000, 'est')
add(W, 'Split ACs (optional)', 'Daikin 1.5 T 5-star inverter, living + guest + both master bedrooms + office', 5, 'no', 48990, 'seen', 'ac')
add(W, 'AC installation + copper', 'Standard install + extra copper/stand', 5, 'no', 5500, 'est')
add(W, 'Decor allowance', 'Cushions, throws, art prints, vases, indoor plants', 1, 'lot', 60000, 'est')

LV = 'Living'
add(LV, '3-seater sofa 7\'10"', 'Sheesham frame, ivory linen-look fabric (Pepperfry/Wooden Street)', 1, 'no', 52999, 'seen', 'sofa')
add(LV, 'Armchairs', 'Sage fabric, solid-wood legs', 2, 'no', 18000, 'est', 'fab')
add(LV, 'Coffee table', 'Travertine-look oval', 1, 'no', 22000, 'est')
add(LV, 'Side table + floor lamp', '', 1, 'lot', 14000, 'est')
add(LV, 'Rug 8x7.5 ft', 'Hand-tufted wool, ivory/sage', 1, 'no', 18000, 'est')
add(LV, 'Floating TV console 6\'10"', 'Fluted oak laminate, drawers, BWP ply (for your existing TV)', 1, 'no', 45000, 'est')
add(LV, 'Console + tall plant', 'In the window corner (the pooja is in the terrace cabin)', 1, 'lot', 20000, 'est')
add(LV, 'Shoe console 9"', 'Tilt-out shoe cabinet by the door', 1, 'no', 18000, 'est')
add(LV, 'False ceiling with cove', 'Gypsum peripheral + LED cove', 137, 'sq ft', 140, 'rate', 'ceil')
add(LV, 'Curtains', 'Floor-to-ceiling sheer + lined side panels, ceiling track', 1, 'window', 16000, 'rate', 'curt')

DN = 'Dining'
add(DN, '6-seater dining set', 'Wooden Street Janet sheesham, cushioned chairs (honey)', 1, 'set', 49989, 'seen', 'dine')
add(DN, 'Glass crockery unit', '1 unit 2\'6" x 7\', glass shutters, LED shelves (the other corner is now the hand-wash)', 17.5, 'sq ft', 2200, 'rate', 'ward')
add(DN, 'Crockery sideboard 6 ft', 'Drawers, quartz/oak top', 1, 'no', 60000, 'est')
add(DN, 'Hand-wash corner', 'Short stub wall (brick + plaster, travertine cladding on the dining side) so you face east, wall-hung 2 ft vanity + basin + tap, round mirror, plumbing + drain', 1, 'lot', 38000, 'est', 'van')
add(DN, 'Chandelier', 'Brass cascade for the double-height void', 1, 'no', 45000, 'est')
add(DN, 'Painting / art', 'Large canvas for the void wall', 1, 'no', 15000, 'est')

KT = 'Kitchen'
add(KT, 'Modular kitchen: base + wall units', 'BWP ply, acrylic/laminate shutters, Hettich-class soft-close, tandem drawers; ~13 rft', 13, 'rft', 13000, 'rate', 'kit')
add(KT, 'Tall pantry 4\'10" x 7\'', '18" deep, pull-out baskets', 34, 'sq ft', 1800, 'rate', 'kit')
add(KT, 'Counter upgrade to quartz (optional)', 'Over builder granite', 26, 'sq ft', 350, 'est')
add(KT, 'Backsplash', '75x300 gloss subway tile', 45, 'sq ft', 120, 'est')
add(KT, 'Built-in hob 75 cm', 'Faber Bella HT754, 4 brass burners', 1, 'no', 33990, 'seen', 'hob')
add(KT, 'Chimney 90 cm', 'Faber filterless auto-clean BLDC', 1, 'no', 18990, 'seen', 'chim')
add(KT, 'Microwave housing in the tall pantry', 'Ventilated shelf at chest height, frees the counter (sink moved to the corner under the window)', 1, 'no', 6000, 'est', 'kit')
add(KT, 'Microwave 32 L convection', 'LG MC3286BLU', 1, 'no', 19440, 'seen', 'mw')
add(KT, 'Air fryer 6.2 L', 'Philips NA130', 1, 'no', 6999, 'seen', 'af')
add(KT, 'Induction cooktop', 'Prestige PIC 6.1 V3', 1, 'no', 4780, 'seen', 'ind')
add(KT, 'RO purifier', 'Kent Ace Plus Neo 8 L RO+UV+UF', 1, 'no', 16999, 'seen', 'ro')
add(KT, 'Roller blind', 'Small window', 1, 'no', 2500, 'est')

BY = 'Backyard wet kitchen'
add(BY, 'Dishwasher', 'Bosch SMS66GW01I 13-place, kadhai programme', 1, 'no', 44000, 'seen', 'dw')
add(BY, 'Outdoor base cabinets', 'Aluminium/WPC carcass (no ply outdoors), ~6\'10"', 7, 'rft', 8000, 'est')
add(BY, 'Utensil sink + tap + granite top', 'Deep SS sink, pull-out tap', 1, 'lot', 17000, 'est')
add(BY, 'Roof over the whole backyard', 'Powder-coated steel frame (ledger on the house wall at 9\'6", 3 posts on the rear wall) + clear 6 mm multiwall polycarbonate with gutter, ~19\'6" x 7\'10"', 155, 'sq ft', 700, 'rate', 'perg')
add(BY, 'Paving the yard', 'Matt stone-look outdoor pavers in place of grass (covered yard)', 150, 'sq ft', 90, 'est')
add(BY, 'Potted plants + 2 lights', 'Plants in the raised planter (daylight through the clear roof), 2 downlights', 1, 'lot', 15000, 'est')

US = 'Under-stair + laundry'
add(US, 'Deep + low pull-outs', '2 full-depth pull-out cabinets on heavy runners', 2, 'no', 27000, 'est')
add(US, 'Louvered inverter cabinet', 'Ventilated, lockable', 1, 'no', 18000, 'est')
add(US, 'Laundry cabinet', 'Over/beside the washer, detergent shelves', 1, 'no', 25000, 'est')

GB = 'Guest bedroom (GF)'
add(GB, 'King bed, hydraulic storage', 'Wakefit Leo king hydraulic', 1, 'no', 27059, 'seen', 'bed_k')
add(GB, 'Mattress king 8"', 'Wakefit ShapeSense Orthopedic Classic 78x72x8', 1, 'no', 16349, 'seen', 'matt')
add(GB, 'Nightstands', 'Pair', 2, 'no', 7500, 'est')
add(GB, 'Wardrobe 6\'10" x 7\'', 'BWR ply + laminate, hinged', 48, 'sq ft', 1500, 'rate', 'ward')
add(GB, 'Loft over wardrobe', '2 ft', 14, 'sq ft', 1100, 'rate', 'ward2')
add(GB, 'Seat in the window reveal', '6\'10" wide: window frame re-fixed at the outer face, solid-wood seat board on the 18" sill with a 4" nosing, 3" cushion + 2 bolsters; nothing on the floor', 1, 'no', 15000, 'est')
add(GB, 'Mirror shutter on the wardrobe', 'One full-length mirror door', 1, 'no', 6000, 'est')
add(GB, 'False ceiling with cove', '', 123, 'sq ft', 140, 'rate', 'ceil')
add(GB, 'Curtains', 'Sheer + blackout, 6\'10" window', 1, 'window', 12000, 'rate', 'curt')

T0 = 'Guest toilet (GF)'
add(T0, 'Glass shower enclosure', '10 mm toughened, frameless, ~29 sq ft with hardware', 29, 'sq ft', 950, 'rate', 'glass')
add(T0, 'CP fitting upgrade', 'Jaquar shower mixer + basin mixer + overhead shower', 1, 'set', 12000, 'seen', 'jaq')
add(T0, 'Wall-hung vanity 2 ft + basin', 'oak finish, 2 drawers, LED under-glow, wall-mounted mixer', 1, 'no', 16000, 'est', 'van')
add(T0, 'Mirror + accessories', '80 cm round gold mirror, brass towel rail, paper holder', 1, 'lot', 9000, 'est')
add(T0, 'Storage geyser 25 L', 'Racold Omnis 25 L 5-star, 2 kW, above the WC; own 16 A point, not on the inverter', 1, 'no', 12000, 'seen', 'gey25')
add(T0, 'Wall heater', 'Splash-proof (IPX4) wall-mounted fan heater, 2 kW, away from the shower', 1, 'no', 3500, 'est', 'heat')


PB = "Master Bedroom 2 (1F)"
add(PB, 'King bed, hydraulic storage', 'Solid sheesham (Wakefit Andromeda class), head east', 1, 'no', 42000, 'est', 'bed_sw')
add(PB, 'Mattress king 8"', 'Wakefit ShapeSense Orthopedic Classic', 1, 'no', 16349, 'seen', 'matt')
add(PB, 'Nightstands', 'Pair', 2, 'no', 7500, 'est')
add(PB, 'L-shaped dressing wardrobes', '4\'10" + 4\'1" x 7\', BWR ply + laminate', 62, 'sq ft', 1500, 'rate', 'ward')
add(PB, 'Lofts', '', 18, 'sq ft', 1100, 'rate', 'ward2')
add(PB, 'Dressing bay in the wardrobe', '2\'4" open bay in the 4\'1" wardrobe: 2 drawers + quartz top, full-width mirror with LED surround, cabinet above, stool tucks under', 1, 'no', 22000, 'est')
add(PB, 'Seat in the window reveal', '5\'8" wide: window frame re-fixed at the outer face, solid-wood seat board with a 4" nosing, cushion + bolsters; nothing on the floor', 1, 'no', 14000, 'est')
add(PB, 'Rug', '5 x 8 ft', 1, 'no', 9000, 'est')
add(PB, 'False ceiling with cove', '', 134, 'sq ft', 140, 'rate', 'ceil')
add(PB, 'Curtains', 'Sheer + blackout', 1, 'window', 12000, 'rate', 'curt')

T1 = "Master Bedroom 2 toilet (1F)"
add(T1, 'Glass shower partition', '10 mm, corner, ~26 sq ft', 26, 'sq ft', 950, 'rate', 'glass')
add(T1, 'CP fitting upgrade', 'Jaquar set', 1, 'set', 12000, 'seen', 'jaq')
add(T1, 'Wall-hung vanity 2 ft + basin', 'oak finish (same as every toilet), 2 drawers, LED under-glow, wall-mounted mixer', 1, 'no', 16000, 'est', 'van')
add(T1, 'Grab bars + mirror + accessories', 'Grab bar near the WC and in the shower (Master Bedroom 2), round gold mirror, towel rail', 1, 'lot', 12000, 'est', 'grab')
add(T1, 'Storage geyser 25 L', 'Racold Omnis 25 L 5-star, 2 kW, above the WC; own 16 A point, not on the inverter', 1, 'no', 12000, 'seen', 'gey25')
add(T1, 'Wall heater', 'Splash-proof (IPX4) wall-mounted fan heater, 2 kW, away from the shower', 1, 'no', 3500, 'est', 'heat')

MB = 'Master Bedroom 1 (1F)'
add(MB, 'Queen bed, hydraulic storage', 'Solid sheesham (Wakefit Andromeda queen class), head south', 1, 'no', 38000, 'est', 'bed_q')
add(MB, 'Mattress queen 8"', 'Wakefit ShapeSense Orthopedic Classic 78x60', 1, 'no', 14000, 'est', 'matt')
add(MB, 'Nightstands + wall sconces', '', 1, 'lot', 22000, 'est')
add(MB, 'Sliding wardrobe 6\'8"', '21" deep, sliding hardware, one full-length mirror shutter', 47, 'sq ft', 1800, 'rate', 'ward')
add(MB, 'Wardrobe 7\'9" x 7\' with dressing bay', 'Hinged, BWR ply + laminate; 2\'9" open dressing bay in the middle (drawers, quartz top, lit full-width mirror, stool)', 54, 'sq ft', 1500, 'rate', 'ward')
add(MB, 'Lofts', '', 17, 'sq ft', 1100, 'rate', 'ward2')
add(MB, 'Fold-down wall desk + folding chair', 'Wall-mounted, folds flat when not in use', 1, 'lot', 18000, 'est')
add(MB, 'Dressing bay fittings', 'Mirror, LED surround, quartz top, drawer runners, stool', 1, 'no', 16000, 'est')
add(MB, 'Rug', '5 x 8 ft', 1, 'no', 9000, 'est')
add(MB, 'False ceiling with cove', '', 200, 'sq ft', 140, 'rate', 'ceil')
add(MB, 'Curtains', 'Window + balcony door, sheer + blackout', 2, 'window', 12000, 'rate', 'curt')

T2 = 'Master Bedroom 1 toilet (1F)'
add(T2, 'Glass shower enclosure', '10 mm frameless, ~38 sq ft', 38, 'sq ft', 950, 'rate', 'glass')
add(T2, 'Vanity with quartz top', '2\'8" wide, drawers', 1, 'no', 38000, 'est')
add(T2, 'CP fitting upgrade', 'Jaquar set', 1, 'set', 12000, 'seen', 'jaq')
add(T2, 'Mirror + accessories', '80 cm round gold mirror, brass towel rail + paper holder', 1, 'lot', 10000, 'est')
add(T2, 'Storage geyser 25 L', 'Racold Omnis 25 L 5-star, 2 kW, above the WC; own 16 A point, not on the inverter', 1, 'no', 12000, 'seen', 'gey25')
add(T2, 'Wall heater', 'Splash-proof (IPX4) wall-mounted fan heater, 2 kW, away from the shower', 1, 'no', 3500, 'est', 'heat')

BL = 'Balcony (1F)'
add(BL, 'Two chairs + tea table', 'Teak frame, cane or fabric seat (no sofa)', 1, 'set', 14000, 'est')
add(BL, 'Planters', '', 1, 'lot', 4000, 'est')

OF = 'Office + gym (2F)'
add(OF, 'Wall-mounted desk 4.5 ft', 'Floating oak-veneer top with one drawer, fixed to the north wall, no legs (the only desk in the room)', 1, 'no', 18000, 'est', 'wdesk')
add(OF, 'Ergonomic chair', 'Green Soul Jupiter Superb (2026)', 1, 'no', 10690, 'seen', 'chair')
add(OF, 'Sofa-cum-bed', 'Opens to 4.5 x 6.5 ft', 1, 'no', 38000, 'est')
add(OF, 'Gym mirror', '4\'5" x 6\', 5 mm, wall-fixed facing the yoga mat', 27, 'sq ft', 250, 'est')
add(OF, 'Dumbbells with rack', 'Rubber hex set with rack', 1, 'set', 12000, 'est', 'db')
add(OF, 'Yoga mat / rug', '', 1, 'no', 2500, 'est')
add(OF, 'False ceiling with cove', '', 128, 'sq ft', 140, 'rate', 'ceil')
add(OF, 'Curtains', 'Sheer + blackout (video calls)', 1, 'window', 12000, 'rate', 'curt')

T3 = 'Toilet (2F)'
add(T3, 'Glass shower partition', '10 mm, ~27 sq ft', 27, 'sq ft', 950, 'rate', 'glass')
add(T3, 'Wall-hung vanity 2 ft + basin', 'oak finish (same as every toilet), 2 drawers, LED under-glow, wall-mounted mixer', 1, 'no', 16000, 'est', 'van')
add(T3, 'Mirror + accessories', '80 cm round gold mirror, brass towel rail, paper holder', 1, 'lot', 9000, 'est')
add(T3, 'Storage geyser 25 L', 'Racold Omnis 25 L 5-star, 2 kW, above the WC; own 16 A point, not on the inverter', 1, 'no', 12000, 'seen', 'gey25')
add(T3, 'Wall heater', 'Splash-proof (IPX4) wall-mounted fan heater, 2 kW, away from the shower', 1, 'no', 3500, 'est', 'heat')

WS = 'Walk-in store (2F)'
add(WS, 'Open shelving + hanging', '5 ft + 4\'10", 7 ft high, no shutters', 69, 'sq ft', 900, 'rate', 'ward2')

TR = 'Terrace'

add(TR, 'Removable shade over half the terrace', 'Free-standing aluminium frame, waterproof PVC-coated canvas, ~160 sq ft; nothing drilled into the slab or parapet', 160, 'sq ft', 400, 'rate', 'shade')
add(TR, 'Weighted planter bases', 'Six heavy planters that hold the frame down (no civil work)', 6, 'no', 3500, 'est')
add(TR, 'Roll-down side blinds', 'Outdoor PVC, bamboo-look, on the open side: 2 bays, ~95 sq ft', 95, 'sq ft', 130, 'rate', 'blind')
add(TR, 'Clothes-drying stand', 'Steel, under the covered half', 1, 'no', 6000, 'est')
add(TR, 'Planters + herb boxes', 'Open half: plants only', 1, 'lot', 15000, 'est')
add(TR, 'Outdoor lights', 'Wall lights under the cover', 1, 'lot', 6000, 'est')

PR = 'Pooja cabin (terrace, north-east)'
add(PR, 'Prefab pooja cabin (removable)', 'Light steel frame + insulated panels, WPC cladding (teak outside, light oak inside), insulated roof panel with overhang, louvred vent; ~6\'1" x 5\'5" outside. Bolted together, nothing fixed to the building; lifts out in a day', 1, 'lot', 85000, 'est', 'cabin')
add(PR, 'Raised modular deck', 'Adjustable pedestals + WPC deck boards under the cabin, ~40 sq ft; rainwater runs underneath, no drilling into the slab', 40, 'sq ft', 450, 'rate', 'cabin')
add(PR, 'Cabin door', 'WPC-framed door with reeded glass + brass bells (supplied with the cabin)', 1, 'no', 18000, 'est')
add(PR, 'Pooja unit', 'Custom: backlit CNC jaali, drawers, brass bells, platform; 4\'7" wide', 1, 'no', 75000, 'est')
add(PR, 'Floor, light, paint', 'Marble-look tile, downlight + backlight, paint', 1, 'lot', 15000, 'est')
add(PR, 'Prayer mat + brass diyas', '', 1, 'lot', 6000, 'est')

PK = 'Parking'
add(PK, 'Wall guards + wheel stop', 'Rubber, for the Grand Vitara bay', 1, 'lot', 4000, 'est')

CONT = 0.08
rooms = []
for r in R:
    if r['room'] not in rooms: rooms.append(r['room'])
sub = {k: sum(r['amount'] for r in R if r['room'] == k) for k in rooms}
total = sum(sub.values()); cont = round(total * CONT)
ac = sum(r['amount'] for r in R if 'AC' in r['item'])

def inr(n):
    s = str(int(round(n))); h, t = s[:-3], s[-3:]
    out = ''
    while len(h) > 2: out = ',' + h[-2:] + out; h = h[:-2]
    return 'Rs ' + (h + out + ',' + t if h else t)

def lakh(n): return f'Rs {n/1e5:.2f} lakh'

D = '/tmp/claude-0/s/502535891025/scratchpad/'
json.dump(dict(items=R, subtotals=sub, total=total, contingency=cont, grand=total + cont, ac=ac), open(D + 'costs.json', 'w'), indent=1)
with open(D + 'costs.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Room', 'Item', 'Product / spec', 'Qty', 'Unit', 'Rate (Rs)', 'Amount (Rs)', 'Price basis', 'Source'])
    for r in R: w.writerow([r['room'], r['item'], r['spec'], r['qty'], r['unit'], r['rate'], r['amount'], r['basis'], r['src'] or ''])
    w.writerow([]); w.writerow(['', 'Subtotal', '', '', '', '', total]); w.writerow(['', f'Contingency {int(CONT*100)}%', '', '', '', '', cont]); w.writerow(['', 'TOTAL', '', '', '', '', total + cont])

E = html.escape
BAS = {'seen': 'listed price', 'rate': 'market rate', 'est': 'estimate'}
o = []
o.append('<section class="band" id="costs"><div class="wrap">')
o.append('<h2>What it costs, room by room</h2>')
o.append(f'<p class="lede">All prices in rupees including GST, from Indian retailer listings and 2026 rate guides (checked December 2026). Carpentry is priced at Siliguri/Kolkata rates for BWR/BWP plywood with laminate and soft-close hardware. Prices move every week, so use this as a budget, not a quote.</p>')
o.append('<div class="costsum">')
o.append(f'<div><span>Interiors total</span><b>{lakh(total + cont)}</b><small>includes {int(CONT*100)}% contingency ({inr(cont)})</small></div>')
o.append(f'<div><span>Without the 5 ACs</span><b>{lakh(total + cont - ac*(1+CONT))}</b><small>if you add ACs later</small></div>')
big = sorted(rooms, key=lambda k: -sub[k])[:3]
o.append(f'<div><span>Biggest spends</span><b style="font-size:20px">{", ".join(big)}</b><small>{" · ".join(lakh(sub[k]) for k in big)}</small></div>')
o.append('</div>')
o.append('<table class="stack costtab"><thead><tr><th>Room</th><th class="r">Items</th><th class="r">Cost</th><th class="r">Share</th></tr></thead><tbody>')
for k in rooms:
    n = sum(1 for r in R if r['room'] == k)
    o.append(f'<tr><td><a href="#c-{k.lower().replace(" ", "-").replace("(", "").replace(")", "").replace("\'", "").replace("+", "")}">{E(k)}</a></td><td class="r">{n}</td><td class="r">{inr(sub[k])}</td><td class="r">{sub[k]/total*100:.1f}%</td></tr>')
o.append(f'<tr class="tot"><td>Subtotal</td><td></td><td class="r">{inr(total)}</td><td></td></tr>')
o.append(f'<tr><td>Contingency {int(CONT*100)}% (transport, breakage, price changes)</td><td></td><td class="r">{inr(cont)}</td><td></td></tr>')
o.append(f'<tr class="tot"><td>Total</td><td></td><td class="r">{inr(total + cont)}</td><td></td></tr></tbody></table>')
o.append('<div class="note act" style="margin-top:22px"><b>Measure what you already own:</b> the fridge slot at the end of the hob run is 2\'4" (70 cm) wide and the laundry slot under the stairs is 2\'2" wide. A side-by-side or French-door fridge (about 91 cm) will not fit; tell me the width of your fridge and washing machine and I will adjust the joinery around them.</div>')
o.append('<h3 style="margin-top:34px">Line items</h3><p>Tap a room to open it. <span class="tag">listed price</span> is a live retailer price, <span class="tag">market rate</span> is a 2026 per-sq-ft rate times your measured quantity, and <span class="tag">estimate</span> is my figure for a comparable product.</p>')
for k in rooms:
    aid = 'c-' + k.lower().replace(' ', '-').replace('(', '').replace(')', '').replace("'", '').replace('+', '')
    o.append(f'<details class="croom" id="{aid}"><summary><span>{E(k)}</span><b>{inr(sub[k])}</b></summary>')
    o.append('<table class="stack"><thead><tr><th>Item</th><th>Product / spec</th><th class="r">Qty</th><th class="r">Rate</th><th class="r">Amount</th><th>Basis</th></tr></thead><tbody>')
    for r in R:
        if r['room'] != k: continue
        bas = BAS[r['basis']]
        bas = f'<a href="{E(r["src"])}" target="_blank" rel="noopener">{bas}</a>' if r['src'] else bas
        q = f'{r["qty"]:g} {r["unit"]}'
        o.append(f'<tr><td>{E(r["item"])}</td><td>{E(r["spec"])}</td><td class="r">{q}</td><td class="r">{inr(r["rate"])}</td><td class="r">{inr(r["amount"])}</td><td>{bas}</td></tr>')
    o.append('</tbody></table></details>')
o.append('<p style="margin-top:20px;color:var(--soft);font-size:14.5px">Not included: things you already own (fridge, washing machine, TV), civil work, tiling labour and toilet tiles (builder scope), electrical rewiring beyond the inverter circuit, kitchen utensils and crockery, a car charger and anything you already own. Spreadsheet version: <code>costs/costs.csv</code> in the GitHub repo.</p>')
o.append('</div></section>')
open(D + 'site/costs_fragment.html', 'w').write('\n'.join(o))
CSS = """.costsum{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin:22px 0}
.costsum div{background:var(--card);border-radius:6px;padding:16px 18px;display:grid;gap:2px}
.costsum span{color:var(--soft);font-size:14px}.costsum b{font-family:"Gilda Display",Georgia,serif;font-size:30px;font-weight:400;line-height:1.2}
.costsum small{color:var(--soft);font-size:13.5px}
td.r,th.r{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.costtab tr.tot td{font-weight:600;border-top:1.5px solid var(--ink)}
.croom{border-bottom:1px solid var(--rule)}.croom summary{display:flex;justify-content:space-between;gap:12px;padding:12px 4px;cursor:pointer;font-size:17px}
.croom summary b{font-weight:600;font-variant-numeric:tabular-nums}.croom[open] summary{color:var(--brass)}.croom table{margin-bottom:16px}
"""
open(D + 'site/costs.css', 'w').write(CSS)
for k in rooms: print(f'{k:32s} {inr(sub[k]):>16s}')
print('subtotal', inr(total), 'cont', inr(cont), 'TOTAL', inr(total + cont), 'AC', inr(ac))
