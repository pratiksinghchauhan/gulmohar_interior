# Gulmohar Villa interior project: state notes (for context compaction)

## Client brief (user, 30, engineer WFH; wife 26; father 57; mother 51; kids planned in ~2 yrs; no pets)
- Villa in Siliguri, east-facing (road east, tea estate north), IGBC project. WHOLE HOUSE IS MIRRORED vs booklet.
- Brickwork done; tiling NOT done: builder waiting for tile selection (urgent). Plumbing/electrical points fixed.
- Want: big, airy, luxurious "old money", not dark, not over the top; lots of storage (clothes + crockery);
  storage beds, wardrobes + lofts; Vastu important (pooja very important); modern-minimal; inverter needed (no backup);
  use under-stair space; glass shower partitions; TV near entrance OK; dining for 6 + crockery storage;
  heavy Indian cooking, kitchen can be open, backyard can extend kitchen; appliances: big fridge, microwave,
  dishwasher, RO, chimney, air fryer, induction; house help only washes utensils.
- Rooms: user+wife = 1F master (NE); parents = 1F SW room; guest = GF SW room (rare guests);
  2F = office (desk) + gatherings (sofa-cum-bed) + gym if possible. Car: Grand Vitara (wants nice parking). No smart home.
- Booklet spec: 2x2 vitrified tiles (living/dining/bed/kitchen), granite kitchen counter, toilet anti-skid floor +
  wall tiles to door height, balcony vitrified + alu sliding door, stairs vitrified/stone, flush doors, alu windows,
  AC + TV points, EV point, parking pavers. Upgrades possible by paying difference.

## Deliverables so far
- Artifact (published, owner-only): https://claude.ai/artifact/MoBReHDPN3A8jUqP8zn8aP
  slug a8696942-e9e5-4b2f-9577-557147b14104, last version 1796754077-2a92. Files: site/index.html + site/img/*.
- Page sections: hero, tile schedule, renders gallery, plans, room cards, storage, inverter/under-stair, Vastu,
  builder checklist, calls I made, open questions.
- Renders in final/*.png (1440x900, 96spp): living, living_eve, dining, dining_eve, kitchen, understair, guest,
  parents, master, master2, bath, lounge, office, terrace, terrace_eve, backyard. Plans final/plan_0..2.png.

## USER FEEDBACK (latest): wants a 3D WALKTHROUGH OF EACH ROOM; the still renders only show part of each room.
- Plan: 360-degree equirectangular panoramas per room (viewer: Pannellum from cdnjs) with hotspots + clickable
  minimap; plus 3D cutaway "dollhouse" render of each floor (geometry clamped at ~2.2 m, upper floors hidden).

## Tech
- Scratch: /tmp/claude-0/s/502535891025/scratchpad ; Blender 5 bpy in venv: ./venv/bin/python
- viz/lib.py (helpers; bx() grows each box by 0.3-1.5 mm random to avoid coplanar black artifacts),
  viz/furn.py (furniture builders, palette P()), viz/house.py (build(day, evening); records FOOT + PLAN json),
  viz/render.py (--view --res --samples --evening --out --exposure; VIEWS dict), viz/plans.py (2D plans),
  viz/probe.py (ray-cast debug), conv.py (final/*.png -> site/img jpg/png).
- Coordinates: u = south->north ft (0..19.55 interior), v = rear(west)->front(east) ft (0..~40).
  Blender X = east = v*FT, Y = north = u*FT. FLOOR_Z = 0, 3.048, 6.096 m. CEIL 2.85 m.
- Render time: ~6 min per 1440x900 @96spp on 4 CPU cores.

## Key design decisions
- One warm-ivory marble-look GVT 600x1200 satin floor throughout (~1,375 sq ft incl. wastage);
  toilets: 600x600 anti-skid greige floor + 600x1200 ivory walls to 7 ft; balcony/terrace wood-look 200x1200;
  parking 600x600 heavy-duty grey; stairs light granite treads; kitchen backsplash 75x300 gloss subway;
  optional travertine-look feature walls (TV wall, dining void wall).
- GF: living NE (sofa north wall, TV south wall, pooja NE corner), dining under double-height void with
  crockery wall (2 glass units + 6 ft sideboard), kitchen NW 6'10" wide (hob north wall, fridge at end of hob run,
  sink at rear window, 18" pantry opposite, fluted-glass slider to dining), backyard wet kitchen (sink + dishwasher)
  under pergola, guest SW (king bed head south), under-stair: pull-outs, louvered inverter cabinet, laundry tower.
- 1F: parents SW (king head south, TV north, L dressing), lounge at void (2 chairs), master NE (QUEEN bed head south
  because king blocks doors; sconces; sliding wardrobe + 8'5" wardrobe; desk at east window; balcony).
- 2F: office SW (desk, user faces north, window on left; sofa-cum-bed; gym mirror; dumbbells), walk-in store,
  terrace (pergola, sofa set, jhoola, planters).
- Builder: inverter circuit at DB; re-hinge parents' door + 2F office door; backyard wet kitchen plumbing;
  chimney duct; toilet step-down + slopes; shower niches; granite stair treads.
- Inverter: 2.5-3 kVA pure sine, tubular 2x150-200Ah or LiFePO4; BLDC fans; no ACs/geysers on inverter.
- Open questions: approve floor tile/budget; quartz vs granite; parents SW vs master SW; society OK for pergola;
  travertine-look vs lime-wash; sofa-cum-bed colour.

## Costs (Dec 2026 request: room-by-room + total with online products)
- costs.py -> costs.csv/json + site/costs_fragment.html/costs.css; build_page.py injects section #costs before #builder.
- Total Rs 42.27 lakh incl. 8% contingency (Rs 39.33 lakh without 5 ACs). Biggest: whole-house items, master, kitchen.
- Goof caught: fridge slot is 70 cm wide -> no side-by-side/French door; ~460 L <=70 cm.
- Inverter Optimus 3500 may be 36 V (3 batteries) — priced 3.

## v2 (user's change list + orientation fix)
- REAL ORIENTATION = booklet as drawn (user confirmed). Old model was mirrored N-S. Implemented as lib.mirror_ns() at end of
  house.build(); all house.py coords are still in OLD frame (old north = real south). Cameras/tour use MU(u)=19.55-u.
- Villament: both side walls shared (boundary walls along backyard; no side windows assumed beyond builder's).
- Real layout: GF living SE, dining centre, kitchen SW (hob on south wall as built, flagged), guest NW. 1F parents NW
  (head east), landing (no lounge), master SE (queen head SOUTH, away from toilet/balcony), fold-down desk in master.
  2F office NW (desk, user faces north), new POOJA ROOM in NE corner off terrace, half-covered terrace (polycarbonate
  roof, drying stand, planters; no seating).
- User owns fridge, washing machine, TV: removed from costs. No bedroom TVs (master later).
- Costs v2: subtotal 36.18 L, +8% contingency = 39.07 L total; ACs extra 2.72 L. Pooja room 1.76 L.
- Open questions: fridge/washer widths, hob to north wall?, society approval for pooja room + terrace roof.

## Round 4 (Dec 9): user list
- Dressing: MB1 wall-hung dressing table (old frame u 9.15-10.45, v 35.3-38.9) between balcony door and window; MB2 low dresser -> 5 ft dressing table;
  mirror shutters: MB1 sliding wardrobe (existing), MB2 dressing wardrobe (mirror_idx=(1,)). F.dressing_table in furn.py.
- New panos: mdress, pdress, gbath, pbath, bath2, terrace2 (covered area outside pooja). Links in gen_tour.py; ORDER in build_page.py.
- Bath floor: matt anti-skid greige (granite_tile tex, rough .92). Geyser above every WC (F.geyser), wall heater F.bath_heater (full: 4 toilets; budget: MB2 toilet only, 15 L geysers).
- Fan blades bug fixed (blades rotated about own centre); export_glb keeps fan_/geyser in floor group f*.
- Backyard bench removed (both). Costs: full 39,52,619; budget 17,73,240. GLB asset urls in site/glb_url*.txt.
- run_r4.sh renders changed stills/panos/cuts (old ones in chk/r4/old*).

## Pooja cabin (Dec 9, user: nothing can be constructed on the terrace; temporary OK)
- Masonry pooja room removed (pj_side now 1.05 m parapet, no roof slab). Prefab removable cabin in house.py terrace section:
  old frame u 0.15-5.6, v 26.65-32.5, raised deck DK=0.12 m, walls teak WPC outside (flutes), oak lining inside, walnut back,
  roof panel + fascia, louvred vent, door d_pooja raised by DK. PLAN walls flagged prefab (brown in plans). Shade rect 3 now u 5.85.
- New still 'pooja_out' (render.py). run_pj.sh (log tour/pjlog.txt) re-renders pooja, pooja_out, panos pooja/terrace/terrace2, cut_2
  for both versions after R4DONE; ends PJDONE.
- Costs: cabin 85k + deck 40 sq ft @450 + door 18k (full) -> 39,96,899; budget cabin 48k + deck @300 + door 9k -> 17,75,440.
- GLBs re-exported + uploaded: full /_blob/c5c35bdabb5f346f21f6889d4c703d59, budget /_blob/bb185320db41a0ba0ab10e4b6079bb00.

## Round 5 (Dec 10): user list
1. Toilets monotonous (white) -> a scheme per toilet (bath_mats/BATH_SCHEMES in house.py, glazed_tile_mat in lib.py): GF terracotta+travertine/cotto floor; MB2 blue+travertine; MB1 sage fluted+statuario/terrazzo floor; 2F charcoal+woodlook+concrete/dark floor. Wall-hung vanities everywhere, round/arch/LED mirrors, towel bars, lit niches, brass trim at 7 ft, rain heads, glass panels.
2. Weird plant growths -> all shrub/fern/pachira removed; potted_plant models only; island trees moved far out; GLB gets simple pot+sphere stand-ins (export_glb step 0).
3. Dimensions audit -> window seats (furn.window_seat) in guest, MB2, MB1 instead of bench/armchair/reading chair; dining table + coffee table + office sofabed moved for clearances.
4. "Parents" -> Master Bedroom 2 in all visible text (internal keys unchanged).
5. Product links -> shop.py writes site*/shop_fragment.html ("Where to buy" section). Costs updated: full ~Rs 41.0 L, budget ~Rs 18.4 L.

## Round 6 (user feedback + kitchen follow-up)
1. Guest mirror: wardrobe mirror_idx=(2,). Seats: window(seat=dict) puts the frame at the outer face and makes the reveal the seat (board + 4" nosing, cushion, bolsters); guest + MB2; loose window_seat boxes removed; side_curtains() stacks curtains clear.
2. Stairs: railing rewritten (nosing-line handrail via rail_seg quaternion, balusters per tread, newels); lounge_stair wall removed; guard() rails on the 1F pocket edge and the 2F stair well; 2F deck over the hole removed; 2F opening moved to v 14.3-17.3 (d_terr glass door).
3. Backyard fully covered: steel ledger at 2.90 m, 3 posts on the rear wall, rafters, polycarb roof slope (rot -sl), paved; drying rack dropped.
4. Doors: mas_lintel above d_mas (was a gap); doors d_t1, d_t3 added; casing/jamb on every door (casing=False for glass/pooja).
5. MB1: no window seat, no dressing table; dressing moved into wardrobe_dresser (furn.py) in MB1 7'9" (centre) and MB2 4'1" (left) wardrobes.
6. Toilets: one kit (travertine base walls, bath_floor, oak vanity, round mirror) + one accent wall (shower) each: terracotta/blue/sage/charcoal.
7. Office: 4 downlights + fill area + cove max(on,0.8); exposure still 1.4, pano 1.5.
8. Kitchen: sink_at=w/2-0.37 (corner under the window), microwave in the pantry. Dining: wash_stub wall u17.3-19.55 v13.3-13.65, handwash basin facing east; crockery unit 10.6-13.1 removed, sideboard 13.75-19.1.
- New stills: gseat, pseat, stair1, handwash. run_r6.sh / x/r6log.txt / x/r6.stamp.
- NB export_glb.py needs the OUT path as last arg (running it without one overwrites the script).
- Costs: full 42,15,447; budget 19,49,405.

## Round 8 (Dec 11, final version only; GVAR=f)
- Guest seat: window(seat=dict(bay=1.25)) = 15" aluminium box-bay outside the rear wall, seat 24" deep IN the window, no base.
- Kitchen: glass partition + slider gone; wall('kit_din') solid with open 14.25-17.15 (no door); hand-wash on its dining face
  (group handwash 18.3,10.43 '+v'); wash_stub removed. plans.py: 'open, no door' for SUF _f.
- Toilets: furn.wc_wallhung, vessel_basin, basin_mixer(tall), health_faucet, shower_set (rail), niche2 (projecting 2-shelf),
  towel_hooks (hooks= param per bath, dry wall outside glass); kitchen_mixer at sinks. tube()/lathe()/tapered_block helpers.
- Lounge: floating hanging_picture_frame at (9.2,12.9) removed; guest picture -> fancy_picture_frame_01.
- MB1: dresser/fin gone. mcup wardrobe 33.75-36.25 (mirror_idx=(1,)), F.study_desk 36.3-39.65; bed 26.9-31.9, 16" nightstands
  -> 3'0" clear in front of the hinged rear wardrobe.
- Office: office_tower closed floor-to-ceiling; pedestal 3.57.  Terrace drying stand removed.
- New still 'bathfx'. Colab: kernel can hang after upload -> `colab restart-kernel -s S` fixes it. x/colab/boot.sh, r8loop.sh.
- Costs: 27,01,893 incl 10% (P1 3.74 L, P2 17.40 L, P3 3.43 L before contingency).
- NB: round-8 scene edits are NOT gated by variant; full/budget pages were not re-rendered. viz/*_r7.py reproduce round 7 for them.

## Round 9 (final page only, version 1797072690-9a4a)
- Towel rail + hooks inside every shower, opposite the mixer (end wall in GF / MB1; on the glass in MB2 / 2F, glass ordered with 5 holes).
- Kitchen: sink-side counter runs to the kitchen wall (10'0"), base units + wall units + loft, microwave at the end; no tall pantry; entrance 2'7".
- Toilet palettes (BATH_COLOURS in viz/house.py, sRGB hex via hx()): GF terracotta/sand + hex floor, MB2 indigo/white + encaustic floor, MB1 sage fluted + statuario + terrazzo floor, 2F charcoal + oak-look + hex floor. Showers tiled to the ceiling.
- MB2 window seat in a 15" box-bay like the guest room (bearers P1, seat P3).
- Page: tile schedule + colour schedule with hex/RGB; no round-history text. Phase audit: WC cisterns, drains, plumbing, platform layout, ventilator fan cut-outs in P1; lofts P2.
- GPU: Colab T4 (free), run_r9.sh via x/colab/r9loop.sh; runtime stopped after.
- Total ~Rs 29.2 L incl. 10% contingency (P1 5.9 / P2 19.8 / P3 3.4).

## Round 10 (final page only)
- Classic ("old money") toilets: marble-look porcelain showers floor to ceiling, 4 ft wainscot + 60 mm marble dado rail, heritage paint above,
  marble chequerboard floors (marble_floor_mat base2/vein2/diag), painted (GF bottle green, MB2 navy) / walnut / oak vanities with marble tops,
  portrait brass-framed mirror + 2 sconces. Palettes in BATH_COLOURS (house.py).
- Towel bar (45 cm) beside every basin (towel_bar=(u,v,facing)); shower rail + hooks kept opposite the mixer.
- 2F pano camera moved to (14.5, 3.4); GLB glass alpha 0.12 (was 0.35, looked like a white slab in the 3D viewer).
- New still 'gvan' (GF vanity side). run_r10.sh / x/colab/r10loop.sh. Colab kernel hangs after uploads: restart-kernel, then exec.
