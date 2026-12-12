"""'Where to buy' list: the closest real product for everything shown in the renders, with colour/size.
Writes site/shop_fragment.html (full) and site_b/shop_fragment.html (budget).
v = 'fb' both versions, 'f' full only, 'b' budget only."""
import html, os
E = html.escape
S = []
def add(v, grp, item, pick, spec, url, note=''):
    S.append(dict(v=v, grp=grp, item=item, pick=pick, spec=spec, url=url, note=note))

T = 'Tiles (give this list to the builder)'
add('fb', T, 'Main floor, whole house', 'Orientbell Marmo Sierra Ivory (PGVT)', 'Warm ivory marble look, 600x1200 mm. Ask the dealer for the matt/satin version of the same design if available; glossy is listed', 'https://lntsufin.com/product/orientbell-pgvt-600-x-1200-mm-marmo-sierra-ivory-glossy-gvt-tile/17307-3098', 'Kajaria Onyx Ivory 600x1200 is the same look')
add('fb', T, 'Terrace + balcony floor', 'Orientbell DR DGVT Larch Wood Honey', 'Wood-look plank, 200x1200 mm, matt', 'https://www.orientbell.com/dr-dgvt-larch-wood-honey', 'Ask for the anti-skid (R11) version for outdoors')
add('fb', T, 'All four toilets: floor (same everywhere)', 'Orientbell GFT BHF Sand Beige', 'Warm beige stone look, 600x600 mm, matt anti-skid', 'https://www.orientbell.com/gft-bhf-sand-beige')
add('fb', T, 'All four toilets: base walls (same everywhere)', 'Orientbell DGVT Real Travertine Beige', 'Travertine look, matt; ask for 600x1200 (the linked page shows the 600x600 size)', 'https://www.orientbell.com/dgvt-travertine-beige', 'Budget: any beige matt 300x600 wall tile')
add('fb', T, 'Ground-floor toilet: accent (shower) wall, terracotta', 'Orientbell terracotta range, 75x300 mm subway, gloss', 'Deep terracotta, stacked vertically', 'https://www.orientbell.com/tiles/terracotta-tiles', 'No single listed SKU in gloss 75x300: pick the deepest terracotta at the dealer; the Caramel Matte Bamboo Flutes subway is the in-stock alternative')
add('fb', T, 'Master Bedroom 2 toilet: accent (shower) wall, soft blue', 'Orientbell Navy Blue Gloss Cloudy Subway', '75x300 mm gloss, stacked vertically (pick a dusty/light blue from the same Cloudy series if the dealer has it)', 'https://www.orientbell.com/navy-blue-gloss-cloudy-subway')
add('fb', T, 'Master Bedroom 1 toilet: accent (shower) wall, sage fluted', 'Orientbell Light Green Gloss Ridges / Arch Subway', 'Sage green, 75x300 mm, ribbed', 'https://www.orientbell.com/light-green-gloss-arch-subway')
add('fb', T, 'Second-floor toilet: accent (shower) wall, charcoal', 'Orientbell DGVT Sand Charcoal Grey', '600x1200 mm matt', 'https://www.orientbell.com/dgvt-sand-charcoal-grey')
add('fb', T, 'Kitchen backsplash', 'Orientbell White Gloss Cloudy Subway', '75x300 mm', 'https://www.orientbell.com/white-gloss-cloudy-subway')

B = 'Bathroom fittings'
add('f', B, 'Wall-hung WC + concealed cistern', 'Jaquar Florentine rimless wall-hung WC + JCS slim concealed cistern', 'White', 'https://www.jaquar.com/en/slim-concealed-cistern-2', 'Recommended pairing per Jaquar: FLS-WHT-5953 with JCS-WHT-2400 series')
add('b', B, 'Wall-hung WC + concealed cistern', 'Hindware Pure extended wall-mount WC + Hindware concealed cistern', 'White', 'https://hindware.com/p/bath/pure-extended-wall-mount-toilet')
add('f', B, 'Basin mixer, wall-mounted', 'Jaquar Kubix Prime / Laguna wall-mounted single lever, Gold Matt PVD', 'Brushed gold', 'https://www.jaquar.com/en/exposed-part-kit-of-single-lever-basin-mixer-wall-mounted-gold-matt-pvd', 'Needs the in-wall body fixed before tiling')
add('b', B, 'Basin mixer', 'Builder-supplied CP fittings', 'Chrome (as per builder spec)', '')
add('fb', B, 'Rain shower 200 mm + arm', 'Hindware Italian Collection F160149RGD (brass, rose gold)', '200 mm', 'https://www.amazon.in/Hindware-Collection-F160149RGD-Overhead-Bathroom/dp/B0CP2J779H')
add('f', B, 'Vanity, Master Bedroom 1 (2\'8")', 'Made by your carpenter: oak veneer, 2 drawers, quartz top, countertop basin', 'Oak + white quartz', '')
add('fb', B, 'Wall-hung vanity, 3 toilets + dining hand-wash (2 ft)', 'MONTAGE DMS00049 wall-mounted HDHMR vanity with basin', '58 x 45 cm; oak finish in all three toilets and at the dining hand-wash', 'https://www.flipkart.com/montage-wash-basin-vanity-high-quality-hdhmr-engineered-wood-wall-mounted-cabinet-dms00049-table-top/p/itm738bb60d75025')
add('fb', B, 'Round gold mirror (all 4 toilets + hand-wash)', 'Round metal-frame bathroom mirror, gold', '80 cm diameter (60 cm also fine for the 2 ft vanity)', 'https://www.amazon.in/Mirror-Diameter-Modern-Decorative-Bathroom/dp/B0FBRDCH3W')
add('f', B, 'Towel rail 450 mm', 'Jaquar Continental 450 mm, Gold Bright PVD', 'Gold', 'https://global.jaquar.com/en/towel-rail-gold-bright-pvd-5')
add('b', B, 'Towel rail 450 mm', 'Perk QUBIX 450 mm brass towel bar (gold)', 'Gold', 'https://www.amazon.in/Perk-Towel-450MM-Brass-QUBIX/dp/B0B1B5GJL3')
add('fb', B, 'Grab bars (Master Bedroom 2 toilet)', 'Viking SS304 grab bar, 32 mm x 450 mm', 'Brushed steel; fix into solid backing', 'https://www.amazon.in/Viking-Grab-Bar-Stainless-Brushed/dp/B0CLX6V1H9')
add('fb', B, 'Hand-wash soap dispenser + towel ring', 'Brass-finish towel ring + amber glass soap dispenser', 'Gold / amber', 'https://www.amazon.in/s?k=brass+towel+ring+gold')
add('f', B, 'Geyser 25 L (x4)', 'Racold Omnis RS 25 L 5-star', 'White', 'https://www.vijaysales.com/p/218898/racold-omnis-rs-25-litres-5-star-storage-water-geyser-with-2000-watts-white')
add('b', B, 'Geyser 15 L (x4)', 'Crompton Amica Pro 15 L 5-star (ASWH-5215)', 'White', 'https://www.amazon.in/Crompton-Superior-Glassline-Powerful-Advanced/dp/B0D62M6S8N')
add('fb', B, 'Wall heater', 'WelTherm WM Scorcher 1000/2000 W wall heater', 'White; no IP rating is listed, so mount it high and away from the shower', 'https://amazon.in/WelTherm-Watts-Electric-Heater-SCORCHER/dp/B0B9VBRWBJ', 'Full: 4 toilets. Budget: Master Bedroom 2 toilet only')

L = 'Lights, fans, power'
add('fb', L, 'Ceiling fans (x5)', 'atomberg Renesa+ 1200 mm BLDC, Metallic Gold or Golden Oakwood', 'Gold/wood (as in the renders)', 'https://www.amazon.in/Gorilla-Renesa-Ceiling-control-Supported/dp/B07QKKCBS2')
add('fb', L, 'Downlights', 'Wipro Garnet 7 W round downlight, 2700 K warm white', '3" cut-out', 'https://www.amazon.in/Downlight-Junction-Glare-Free-Recessed-Ceiling/dp/B0CNCZW1GT')
add('f', L, 'Bedside wall sconces (Master Bedroom 1)', 'Fos Lighting 11" swing-arm brass wall sconce', 'Antique brass, fabric shade', 'https://www.amazon.in/Fos-Lighting-Classy-Antique-Bedside/dp/B082W9826R')
add('f', L, 'Dining chandelier (through the void)', 'Glass-globe cascade, brass: pick from Pepperfry globe chandeliers', '20+ globes, adjustable drop ~4-5 m', 'https://www.pepperfry.com/category/globe-chandeliers.html', 'Choose one whose drop cables are adjustable to at least 4.5 m')
add('b', L, 'Dining pendants (x3)', 'HDC 10-light glass staircase chandelier (or 3 single globes)', 'Warm white', 'https://www.amazon.in/HDC-Staircase-Chandelier-Hanging-Ceiling/dp/B0GLYNN6FN')
add('f', L, 'Inverter', 'Luminous Optimus 3500', '3 kVA pure sine', 'https://www.luminousindia.com/home-inverters/optimus-3500')
add('b', L, 'Inverter', 'Luminous Zelio+ 1700', '1.5 kVA pure sine', 'https://www.luminousindia.com/product/zelio-1700')
add('f', L, 'AC (x5, optional)', 'Daikin MTKM50 1.5 T 5-star inverter', '', 'https://www.smartprix.com/air_conditioners/daikin-mtkm50xv16-1-5-ton-5-star-2026-inverter-ppd1r3bcczes')
add('b', L, 'AC (x2)', 'Lloyd 1.5 T 3-star inverter', '', 'https://www.reliancedigital.in/collection/lloyd-1-5-ton-3-star-ac')

F = 'Furniture + soft furnishings'
add('f', F, 'Living sofa 3-seater', 'Wooden Street Albus 3-seater, cotton, Jade Ivory', 'Ivory, sheesham legs', 'https://www.woodenstreet.com/product/albus-3-seater-fabric-sofa-cotton-jade-ivory')
add('b', F, 'Living sofa 3-seater', 'Wakefit Napper 3-seater fabric', 'Ivory/grey', 'https://www.flipkart.com/wakefit-napper-mini-sofa-fabric-3-seater/p/itmc063c1bf8a73a')
add('fb', F, 'Armchairs (sage, x2)', 'Vimal Enterprises velvet accent chair, sage green', 'Sage, wooden legs', 'https://www.amazon.in/Enterprises-Velvet-Accent-Curved-Colour/dp/B0DJ7W6WKT')
add('f', F, 'Oval coffee table', 'Oval coffee table, travertine or beige marble top', 'About 120 x 60 cm; real travertine tops are often made to order by local marble shops', 'https://www.amazon.in/travertine-coffee-table/s?k=travertine+coffee+table')
add('b', F, 'Oval coffee table', 'Funshelf oval coffee table, marble-finish top, gold frame', '120 x 60 cm', 'https://www.amazon.in/Funshelf-Coffee-Table-Cocktail-Elegant/dp/B0HL6BH88G')
add('f', F, 'Living rug', 'Jaipur Rugs hand-tufted wool, sage + ivory (Imara / Hacienda)', '8 x 10 ft', 'https://www.jaipurrugs.com/us/rugs/tra-13506-sage-green-natural-white-rug', 'Jaipur Rugs also sells in India; ask for the same design code')
add('b', F, 'Living rug', 'Machine-made sage green + beige rug', '8 x 10 ft (or 5 x 8 ft)', 'https://www.amazon.in/sage-green-rug/s?k=sage+green+rug+8x10')
add('fb', F, '6-seater dining set', 'Wooden Street Janet cushioned 6-seater, honey finish', '6 x 3 ft table', 'https://www.woodenstreet.com/product/janet-cushioned-6-seater-dining-set-honey-finish')
add('f', F, 'Beds (guest king)', 'Wakefit Leo engineered wood king hydraulic', '', 'https://www.flipkart.com/wakefit-leo-engineered-wood-king-hydraulic-bed/p/itmfb7ef2ab27ac6')
add('f', F, 'Bed (Master Bedroom 2, king)', 'Wakefit Andromeda solid wood king hydraulic', '', 'https://www.flipkart.com/wakefit-andromeda-solid-wood-king-hydraulic-bed/p/itm1a5a61271fb15')
add('f', F, 'Bed (Master Bedroom 1, queen)', 'Wakefit Andromeda solid wood queen hydraulic', '', 'https://www.flipkart.com/wakefit-andromeda-solid-wood-queen-hydraulic-bed/p/itm6570afffffec7')
add('b', F, 'Beds (guest + Master Bedroom 2, king)', 'Wakefit Leo engineered wood king box bed', '', 'https://flipkart.com/wakefit-leo-engineered-wood-king-box-bed/p/itm015c885647b40')
add('b', F, 'Bed (Master Bedroom 1, queen)', 'Wakefit Orion engineered wood queen hydraulic', '', 'https://www.flipkart.com/wakefit-orion-engineered-wood-queen-hydraulic-bed/p/itm53135c2f0bc5f')
add('fb', F, 'Mattresses', 'Wakefit ShapeSense Orthopedic Classic', 'King 78x72, queen 78x60', 'https://bestbuysindia.com/product/wakefit-shapesense-orthopedic-classic-memory-foam-mattress-10-years-warranty-mattress-king-bed-8-inch-bed-mattress-king-size-78x72x8-inches-medium-firm')
add('fb', F, 'Nightstands', 'Wooden Street Venice sheesham bedside table, honey finish', 'Honey wood, drawer + shelf', 'https://www.woodenstreet.com/product/venice-sheesham-wood-bedside-table-with-storage-honey-finish')
add('fb', F, 'Dressing stools (x2)', 'AMAN ARTICLE velvet round pouffe, gold base', 'Cream', 'https://www.amazon.in/AMAN-Luxurious-Ottoman-Footrest-Dressing/dp/B0F5NSZPPF')
add('fb', F, 'Window-reveal seat cushions + bolsters', 'Made-to-measure 3" foam cushion in linen-look fabric + 2 round bolsters (any local upholsterer)', 'Guest: about 6\'10" x 9"; Master Bedroom 2: about 5\'8" x 9" (measure your reveal)', 'https://www.amazon.in/s?k=custom+size+seat+cushion+foam', 'The seat board itself is carpentry (solid wood or laminated ply)')
add('fb', L, 'Dressing-bay mirror light', 'Warm-white 3000 K aluminium LED profile + diffuser around the mirror', 'Warm white', 'https://www.amazon.in/s?k=led+aluminium+profile+warm+white+3000k')
add('fb', F, 'Office chair', 'Green Soul Jupiter Superb', '', 'https://www.pricebefore.com/green-soul-jupiter-superb-2026-edition-b0dst8jhb6-m1030672')
add('f', F, 'Sofa-cum-bed (office)', 'Wooden Street Bastion fabric sofa cum bed, beige', 'Check: needs about 6\'5" free in front when open', 'https://www.woodenstreet.com/product/bastion-premium-upholstery-fabric-sofa-cum-bed-beige')
add('b', F, 'Sofa-cum-bed (office)', 'Wakefit sofa cum bed (fabric, beige)', '', 'https://www.wakefit.co/sofa-set/sofa-cum-bed')
add('fb', F, 'Curtains: sheer', 'KALIYO linen-look sheer pleated, 9 ft', 'Ivory', 'https://www.amazon.in/KALIYO-Linen-Curtains-Filtering-9FT/dp/B0H6SGYQVK')
add('fb', F, 'Curtains: blackout', 'Story@Home true blackout, 9 ft, beige', 'Beige', 'https://www.amazon.in/curtains-9-feet-long-beige-colour/s?k=curtains+9+feet+long+beige+colour')
add('fb', F, 'Wall paint', 'Asian Paints Pure Ivory (L124)', 'Warm off-white, walls + ceilings', 'https://www.asianpaints.com/colour-catalogue/off-white-wall-colours/pure-ivory.html', 'Royale (full) or Apcolite/Tractor (budget) in the same shade')

K = 'Kitchen appliances'
add('f', K, 'Hob 75 cm', 'Faber Bella HT754 BR AI', '4 brass burners, black glass', 'https://www.vijaysales.com/p/227643/faber-bella-ht754-br-ai-glass-hobtop-with-4-full-brass-burners-premium-metal-knobs-cast-iron-pan-support-black')
add('f', K, 'Chimney 90 cm', 'Faber Iris 90 cm BLDC filterless, black matt', '1500 m3/h', 'https://www.amazon.in/Faber-Autoclean-Chimney-Filterless-Collector/dp/B0DTV1G2PV')
add('b', K, 'Chimney 60 cm', 'Elica WDFL 606 HAC LTW MS NERO', 'Filterless, auto-clean', 'https://www.amazon.in/Elica-AUTO-SENSE-WDFL-NERO/dp/B0CP7KF7GB')
add('f', K, 'Microwave', 'LG MC3286BLU 32 L convection', '', 'https://www.reliancedigital.in/lg-32-l-convection-microwave-oven-with-motorized-rotisserie-mc3286blu/p/494227028')
add('fb', K, 'Air fryer', 'Philips NA130 6.2 L', '', 'https://www.domesticappliances.philips.co.in/philips-6-2-litre-large-airfryer-na130-00')
add('fb', K, 'Induction', 'Prestige PIC 6.1 V3', '', 'https://www.pricebefore.com/prestige-pic-6-1-v3-2000-watt-induction-cooktop-black-p373824.html')
add('f', K, 'RO purifier', 'KENT Ace Plus Neo, 8 L', '', 'https://www.kent.co.in/products/kent-ace-plus-neo')
add('f', K, 'Dishwasher (backyard)', 'Bosch SMS66GW01I 13-place', '', 'https://www.flipkart.com/bosch-sms66gw01i-free-standing-13-place-settings-dishwasher/p/itmfdzsgahybprgb')

C = 'Carpentry materials (for your carpenter / modular firm)'
add('fb', C, 'Oak laminate (TV unit, wardrobes, window seats, vanity)', 'Merino Light Drift Oak (14172)', '1 mm, 8x4 ft sheets', 'https://www.merinolaminates.com/en/design/14172-light-drift-oak/')
add('fb', C, 'Hinges + drawer runners', 'Hettich Sensys soft-close hinges, InnoTech/tandem drawers', '', 'https://www.hettich.com/en-in/home')

P = 'Pooja, terrace, plants'
add('fb', P, 'Prefab pooja cabin', 'Local prefab-cabin maker (steel + PUF panels, WPC finish)', '6\'1" x 5\'5" outside', 'https://m.indiamart.com/impcat/portable-log-cabins.html', 'Get 3 quotes; ask for bolted, no-foundation design')
add('fb', P, 'Hanging diya + bells', 'Kartique brass peacock hanging diya with bells', 'Brass', 'https://www.amazon.in/Kartique-Peacock-Hanging-Brass-Bells/dp/B078KTMH4V')
add('fb', P, 'Temple bells (pair)', 'Kartique brass hanging bell with chain, 20"', 'Brass', 'https://www.amazon.in/Kartique-Brass-Hanging-Pooja-Mandir/dp/B01MZ3UFDG')
add('fb', P, 'Terrace roll-down blinds', 'SVK PVC bamboo outdoor roll-up blind', 'Bamboo/brown, measure each bay', 'https://www.amazon.in/Outdoor-Curtains-Premium-Weatherproof-Protects/dp/B0F1LKQ2F5')
add('fb', P, 'Removable shade over half the terrace', 'Free-standing canopy (local fabricator)', 'Aluminium frame + PVC canvas', 'https://m.indiamart.com/impcat/waterproof-canopies.html')
add('fb', P, 'Backyard roof (whole yard)', 'Clear multiwall polycarbonate sheet, 6 mm, UV-protected, on a powder-coated steel frame (local fabricator)', 'Clear/opal, about 19\'6" x 7\'10" with gutter', 'https://www.amazon.in/s?k=multiwall+polycarbonate+sheet+6mm', 'Get the frame and fixing quoted locally with the sheets; ask for UV coating on the top face')
add('fb', P, 'Stair handrail + stair-well guards', 'Teak handrail on brass-finish square balusters (full); wooden handrail on the builder MS balusters (budget)', 'Teak + champagne brass', '', 'Local carpenter/fabricator; balusters no more than 4" apart')
add('fb', P, 'Large planters (terrace, backyard, living)', 'Large fibreglass/fibrestone planter', 'Beige or grey, 16-20 inch', 'https://www.amazon.in/fiberglass-planters-large/s?k=fiberglass+planters+large+outdoor')
add('fb', P, 'Terracotta pots', 'Ugaoo gardening pots, terracotta colour', '', 'https://www.ugaoo.com/products/gardening-pots-terracotta')
add('fb', P, 'Plants in the renders', 'Ugaoo rubber plant (large) + golden money plant', 'Large rubber plant = the tall leafy plant in the living room', 'https://www.ugaoo.com/rubber-plant-with-self-watering-pot-with-7-5-inch-self-watering-pot.html')

FIN_FULL = ('Geyser 25 L (x4)', 'Living sofa 3-seater', 'Dining chandelier (through the void)', 'Bedside wall sconces (Master Bedroom 1)')
add('x', 'Furniture', 'Swivel chair (Master Bedroom 1 desk)', 'Upholstered tub chair on a swivel base, camel/beige fabric', 'About 60 cm wide, seat 45 cm', 'https://www.pepperfry.com/category/accent-chairs.html')
add('x', 'Furniture', 'Mirror shutter (Master Bedroom 1 cupboard)', 'Made by your carpenter: 5 mm mirror bonded to one shutter of the 2\'6" cupboard, slim oak edge', '15 x 78 in', '')
add('x', B, 'Single-lever CP set, all 4 toilets (final pick)', 'Jaquar Kubix Prime range in Gold Matt PVD: tall basin mixer, concealed diverter with single-lever shower mixer, hand shower on a slide rail, health faucet', 'Brushed gold; the concealed diverter bodies must go in before tiling', 'https://www.jaquar.com/')
add('x', B, 'Robe hooks (3 per toilet)', 'Brushed-gold single robe hooks, matching the towel rail', 'Fix at 5\'5" on the dry wall outside the shower', '')
add('x', K, 'Kitchen sink mixer', 'Gooseneck single-lever sink mixer with a pull-down spray, brushed gold or steel', 'Deck-mounted, about 40 cm tall', '')
def _x(grp, item, pick, spec, url='', note=''):
    return dict(v='x', grp=grp, item=item, pick=pick, spec=spec, url=url, note=note)
_N = 'Take the colour schedule printout to the dealer and match the tile to the hex swatch under daylight'
FIN_TILES = [
    _x(T, 'GF toilet: shower walls floor to ceiling', 'Carrara marble-look porcelain, 600x1200 mm, honed/satin', 'White #ECEBE7 with soft grey veins #B4B5B3, grout #DEDDD9, veins book-matched', '', _N),
    _x(T, 'GF toilet: wainscot to 4 ft', 'Bevelled gloss subway, 75x300 mm', 'Ivory #EFE9DD in brick bond, grout #DCD5C8', 'https://www.orientbell.com/white-gloss-cloudy-subway', 'Ask for the ivory / cream colour of the series. ' + _N),
    _x(T, 'GF toilet: floor', 'Matt R10 marble-look porcelain, 300x300 mm, two colours', 'Carrara #E9E8E4 + Nero Marquina #2B2A2A in a chequerboard on the diagonal, grout #BEBCB7', '', _N),
    _x(T, 'Master Bedroom 2 toilet: shower walls + wainscot to 4 ft', 'Calacatta marble-look porcelain, 600x1200 mm, honed/satin', 'Warm white #F2EDE4 with gold-beige veins #C8B596, grout #E4DED3', '', _N),
    _x(T, 'Master Bedroom 2 toilet: floor', 'Matt R10 marble-look porcelain, 400x400 mm, two colours', 'Calacatta #F0EBE2 + Bardiglio grey #8C9095 in a straight chequerboard, grout #C8C3BA', '', _N),
    _x(T, 'Master Bedroom 1 toilet: shower walls + wainscot to 4 ft', 'Statuario marble-look porcelain, 600x1200 mm, honed/satin', 'White #EEEDEA with grey veins #9C9995, grout #DFDEDA', '', _N),
    _x(T, 'Master Bedroom 1 toilet: floor', 'Matt R10 marble-look porcelain, 300x300 mm, two colours', 'Statuario #EEEDEA + Verde green #3E4A40 in a chequerboard on the diagonal, grout #BFC0BA', '', _N),
    _x(T, '2F toilet: shower walls floor to ceiling', 'Crema marble-look porcelain, 600x1200 mm, honed/satin', 'Warm cream #E5D8C3 with beige veins #CCB898, grout #CDBDA2', '', _N),
    _x(T, '2F toilet: wainscot to 4 ft', 'Bevelled gloss subway, 75x300 mm', 'Ivory #EEE5D3 in brick bond, grout #D9CDB8', 'https://www.orientbell.com/white-gloss-cloudy-subway', 'Ask for the ivory / cream colour of the series. ' + _N),
    _x(T, '2F toilet: floor', 'Matt R10 marble-look porcelain, 300x300 mm, two colours', 'Crema #E5D8C3 + Emperador brown #6E5444 in a chequerboard on the diagonal, grout #B8A88F', '', _N),
    _x(T, 'All toilets: dado rail on the wainscot', '60 mm marble-look porcelain bullnose moulding (chair rail)', 'In the shower marble of each toilet, ~60 rft, mitred at corners', '', _N),
    _x(T, 'Kitchen dado (both counters)', 'Gloss subway, 75x300 mm', 'Light warm grey #DDD8CF in brick bond, grout #CFCAC1', 'https://www.orientbell.com/white-gloss-cloudy-subway', 'Ask for the light grey/greige colour in the same series. ' + _N),
]
FIN_BATH = [
    _x('Bathroom fittings', 'Towel rail inside the shower (x4)', '600 mm brushed-gold towel rail; through-glass version for the Master Bedroom 2 and 2F glass panels', 'Brushed gold, fixed at 4 ft', ''),
    _x('Bathroom fittings', 'Clothes hooks inside the shower (3 per toilet)', 'Brushed-gold single hooks (through-glass in Master Bedroom 2 and 2F)', 'Fixed at 5\'5"', ''),
    _x('Bathroom fittings', 'Overhead shower 300 mm, ceiling arm', 'Round 300 mm overhead shower with a ceiling-mounted arm, Gold Matt PVD (Jaquar Kubix Prime set)', 'Brushed gold', 'https://www.jaquar.com/'),
    _x('Bathroom fittings', 'Hand-towel bar beside the basin (x4)', '450 mm brushed-gold towel bar', 'Fixed at 3\'7"', 'https://global.jaquar.com/en/towel-rail-gold-bright-pvd-5'),
    _x('Bathroom fittings', 'Toilet mirror (x4)', 'Portrait mirror about 50x76 cm in a slim brushed-brass metal frame', 'Centred over the basin, middle at 5\'2"', ''),
    _x('Bathroom fittings', 'Wall sconces beside the mirror (x8)', 'Brass wall sconce with a linen / fabric shade, damp-rated, warm 2700 K', 'Either side of the mirror at 5\'8"', ''),
    _x('Bathroom fittings', 'Linear shower drain (x4)', '600 mm stainless linear drain, brushed-gold grate', 'Brushed gold', ''),
]

def frag(budget, final=False):
    code = 'b' if budget else 'f'
    rows = [s for s in S if code in s['v']]
    if final:
        rows = []
        for s in S:
            if 'Wall heater' in s['item']: continue
            if s['item'] == 'Basin mixer' and s['v'] == 'b': continue   # final: Jaquar set instead of builder CP
            if s['item'] in FIN_FULL or s['item'] in ('Geyser 15 L (x4)',):
                if s['v'] == 'f': rows.append(s)
                continue
            if s['item'] == 'Living sofa 3-seater' or s['item'] == 'Dining pendants (x3)': continue
            if s['item'].startswith('All four toilets') or 'accent (shower) wall' in s['item'] or s['item'].startswith(('Towel rail 450', 'Robe hooks', 'Kitchen backsplash', 'Rain shower 200')):
                continue
            if 'b' in s['v'] or 'x' in s['v']:
                r = dict(s)
                if 'accent (shower) wall, terracotta' in r['item']:
                    r['item'] = 'Ground-floor toilet: accent (shower) wall, soft clay-pink'; r['spec'] = 'Light dusty clay-pink / blush, 75x300 mm, stacked vertically (not the deep terracotta)'
                if 'base walls (same everywhere)' in r['item']:
                    r['spec'] = 'Light warm greige stone look, matt (pick the lightest beige/greige in the range, not the deep travertine)'
                rows.append(r)
    if final:
        rows = [r for r in rows if r['grp'] != T] + []
        tiles = [r for r in S if r['grp'] == T and r['item'].startswith('Main floor')] + FIN_TILES
        rows = tiles + [r for r in rows if r['grp'] != T] + FIN_BATH
    o = ['<section class="band" id="shop"><div class="wrap">', '<h2>Where to buy it</h2>',
         '<p class="lede">The closest product I could find online for each thing in the renders, with the colour and size to ask for. Tiles are Orientbell because its catalogue is online; Kajaria or Somany equivalents are fine if your dealer stocks them. Take a sample home before ordering any tile, and check prices on the day, since they change weekly.</p>']
    grps = []
    for s in rows:
        if s['grp'] not in grps: grps.append(s['grp'])
    for g in grps:
        o.append(f'<details class="croom" open><summary><span>{E(g)}</span><b>{sum(1 for s in rows if s["grp"] == g)} items</b></summary>')
        o.append('<table class="stack"><thead><tr><th>For</th><th>Product</th><th>Colour / size</th><th>Link</th></tr></thead><tbody>')
        for s in rows:
            if s['grp'] != g: continue
            link = f'<a href="{E(s["url"])}" target="_blank" rel="noopener">buy / see</a>' if s['url'] else 'made to order'
            note = f'<br><small style="color:var(--soft)">{E(s["note"])}</small>' if s['note'] else ''
            o.append(f'<tr><td>{E(s["item"])}</td><td>{E(s["pick"])}{note}</td><td>{E(s["spec"])}</td><td>{link}</td></tr>')
        o.append('</tbody></table></details>')
    o.append('</div></section>')
    return '\n'.join(o)

D = '/tmp/claude-0/s/502535891025/scratchpad/'
open(D + 'site/shop_fragment.html', 'w').write(frag(False))
os.makedirs(D + 'site_b', exist_ok=True)
open(D + 'site_b/shop_fragment.html', 'w').write(frag(True))
os.makedirs(D + 'site_f', exist_ok=True)
open(D + 'site_f/shop_fragment.html', 'w').write(frag(True, final=True))
print('full', sum(1 for s in S if 'f' in s['v']), 'budget', sum(1 for s in S if 'b' in s['v']))
