import json, re, sys, os
D = '/tmp/claude-0/s/502535891025/scratchpad/site/'
MODE = sys.argv[1] if len(sys.argv) > 1 else ''
BUD = MODE == 'b'
FIN = MODE == 'f'
OUT = D[:-1] + '_b/' if BUD else (D[:-1] + '_f/' if FIN else D)
URL_FULL = 'https://claude.ai/artifact/MoBReHDPN3A8jUqP8zn8aP'
URL_BUD = open(D + 'budget_url.txt').read().strip() if os.path.exists(D + 'budget_url.txt') else ''
s = open(D + 'index.src.html').read()
frag = open(D + 'tour_fragment.html').read()
tour = json.load(open(D + 'tour.json'))

CSS = r"""
.tour{background:var(--card);padding:18px max(3vw,14px) 22px;border-bottom:1px solid var(--rule)}
.tourbar{display:flex;flex-wrap:wrap;gap:12px 24px;align-items:end;justify-content:space-between;max-width:1400px;margin:0 auto 14px}
.tourbar h1{font-size:clamp(30px,4vw,44px)}
.tabs{display:flex;gap:6px;flex-wrap:wrap}
.tab,.btn{font:inherit;font-size:15px;min-height:44px;padding:8px 16px;border-radius:22px;border:1px solid var(--rule);background:var(--bg);color:var(--ink);cursor:pointer}
.tab:hover,.btn:hover{border-color:var(--ink)}
.tab:focus-visible,.btn:focus-visible{outline:2px solid var(--brass);outline-offset:2px}
.tab[aria-selected=true],.btn.pri{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.stage{max-width:1400px;margin:0 auto;display:grid;grid-template-columns:minmax(0,1fr);gap:16px}
.pano{width:100%;height:min(68vh,720px);min-height:320px;border-radius:6px;overflow:hidden;background:#2a241e;color:#eee}
.side{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.7fr);gap:14px 32px;align-items:start}
.where{font-family:"Gilda Display",Georgia,serif;font-size:28px;line-height:1.1;display:flex;gap:12px;align-items:baseline;flex-wrap:wrap;margin-bottom:6px}
.where .sm{font-family:Jost,system-ui,sans-serif}
.here p{margin:0 0 10px}
.nav2{display:flex;gap:8px;flex-wrap:wrap}
.map{width:100%;height:auto;display:block}
.map .rm{fill:var(--bg);stroke:var(--soft);stroke-width:.12}
.map .rm.out{fill:color-mix(in srgb,var(--sage) 22%,var(--bg))}
.map .rl{font:1px Jost,system-ui,sans-serif;fill:var(--soft);text-anchor:middle;dominant-baseline:middle}
.map .dot{fill:var(--brass);cursor:pointer}
.map .hit{fill:transparent;cursor:pointer}
.map .cur{fill:var(--ink)}
.map .cone{fill:color-mix(in srgb,var(--brass) 38%,transparent)}
.map .dl{font:600 1.05px Jost,system-ui,sans-serif;fill:var(--ink);text-anchor:middle;paint-order:stroke;stroke:var(--bg);stroke-width:.35px}
.hint{grid-column:1/-1;margin:0}
.rlist{grid-column:1/-1;display:grid;gap:8px}
.rlist div{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.rlist b{font-weight:500;color:var(--soft);font-size:14px;min-width:120px}
.rlist button{font:inherit;font-size:14px;min-height:36px;padding:4px 12px;border-radius:18px;border:1px solid var(--rule);background:var(--bg);color:var(--ink);cursor:pointer}
.rlist button:hover{border-color:var(--ink)}.rlist button[aria-current=true]{background:var(--brass);border-color:var(--brass);color:#fff}
.cuts{display:grid;gap:clamp(18px,2.4vw,32px)}
.cuts img{aspect-ratio:auto;object-fit:contain;background:#efe7d3}
.hs{width:34px;height:34px;border-radius:50%;background:rgba(255,255,255,.93);border:2px solid #9a733a;box-shadow:0 2px 12px rgba(0,0,0,.4);cursor:pointer}
.hs::after{content:"";position:absolute;inset:9px;border-radius:50%;background:#9a733a}
.hsl{position:absolute;left:50%;top:40px;transform:translateX(-50%);white-space:nowrap;background:rgba(25,20,15,.8);color:#fff;font:14px/1.2 Jost,system-ui,sans-serif;padding:6px 10px;border-radius:14px;pointer-events:none}
@media(max-width:760px){.side{grid-template-columns:minmax(0,1fr)}.map .rl{display:none}.pano{height:62vh}}
"""

JS = r"""
<script src="https://cdnjs.cloudflare.com/ajax/libs/pannellum/2.5.6/pannellum.js"></script>
<script>
{
const T = __TOUR__;
const ORDER = ['living','dining','kitchen','backyard','understair','gbath','guest','lounge','parents','pdress','pbath','master','mdress','mbath','balcony','office','bath2','terrace','terrace2','pooja'];
const NOTE = {
  living: 'Sofa on the south wall, your TV on the travertine wall opposite, a console and tall plant in the window corner.',
  dining: 'Table for six under the double-height void, a 6 ft sideboard and a lit glass unit on the south wall. Behind you, in the corner by the kitchen, the hand-wash basin where you face east.',
  kitchen: 'Hob and chimney on the south wall (where the booklet puts the gas point), your fridge at the end of that run. On the opposite counter the sink is in the corner under the window, leaving the rest free to work on; the microwave is in the tall pantry.',
  backyard: 'The whole yard is under one clear polycarbonate roof and paved: wet kitchen with sink and dishwasher, potted plants in the raised planter. No seating out here.',
  gbath: 'Ground-floor toilet: the house kit (travertine-look walls, matt floor, oak vanity, round gold mirror) with a terracotta accent wall in the shower, 25 L geyser and a wall heater.',
  pdress: 'The dressing area of Master Bedroom 2: L-shaped wardrobes with lofts and a dressing bay built into the wardrobe (drawers, quartz top, lit mirror, stool), and the toilet door.',
  pbath: 'Master Bedroom 2 toilet: the house kit with a soft blue accent wall in the shower, grab bars, a rain shower behind glass, a 25 L geyser and a wall heater.',
  mdress: 'The wardrobe wall by the door of Master Bedroom 1: a 6\'8" sliding wardrobe with one full-length mirror shutter. The dressing bay is built into the tall wardrobe beside the bed.',
  bath2: 'Second-floor toilet: the house kit with a charcoal accent wall in the shower, oak vanity, round gold mirror, rain shower, 25 L geyser and a wall heater.',
  terrace2: 'Under the removable canvas shade, just outside the pooja cabin door: roll-down blind lowered on the open side, clothes-drying stand. Nothing here is fixed to the building.',
  understair: 'Pull-outs under the first flight, louvered inverter cabinet under the landing, laundry tower by the toilet. The stair rail is one continuous teak handrail on brass-finish balusters.',
  guest: 'King storage bed with the head to the east, 7 ft wardrobe with loft and a full-length mirror door, and a cushioned seat built into the window reveal itself (nothing on the floor).',
  lounge: 'The landing at the glass railing, kept clear. The upper flight now opens straight onto it, with a guard rail along the open edge of the stair well.',
  parents: 'King storage bed with the head to the east (not against the toilet wall), a cushioned seat built into the window reveal, and the dressing area (with the dressing bay in the wardrobe) through the side opening.',
  master: 'Queen storage bed with the head to the south, away from the toilet and balcony. Two wardrobes, the tall one with a dressing bay built in, and a fold-down desk by the east window. No separate sitting area, no TV for now.',
  mbath: 'The house kit with a sage fluted accent wall in the shower and a lit niche, oak vanity with quartz top and a round gold mirror, 25 L geyser and a wall heater.',
  balcony: 'Wood-look tiles, two simple chairs and a tea table (no sofa), facing east.',
  office: 'One desk, fixed to the north wall: you face north with the window on your left. Sofa-cum-bed, the middle free for the yoga mat. Four downlights and a brighter cove make it as bright as the other rooms.',
  terrace: 'Half the terrace under a removable canvas shade on a free-standing frame (no permanent structure), with roll-down blinds to close it in and a clothes-drying stand. The open half has only plants.',
  pooja: 'Inside the removable pooja cabin in the north-east corner of the terrace. Light-oak lining, the mandir on the east wall, so you face east while praying; a louvred vent up high lets diya smoke out.'
};
const NB = __NB__; if (NB) Object.assign(NOTE, NB);
const S = T.scenes;
const tip = (div, text) => { const b = document.createElement('span'); b.className = 'hsl'; b.textContent = text; div.appendChild(b); };
const scenes = {};
for (const k of ORDER) {
  const s = S[k];
  scenes[k] = { title: s.title, type: 'equirectangular', panorama: 'tour/pano_' + k + '.jpg', yaw: s.yaw, pitch: -4, hfov: 105,
    hotSpots: s.hs.map(h => ({ pitch: h.pitch, yaw: h.yaw, type: 'scene', sceneId: h.to, cssClass: 'hs', createTooltipFunc: tip, createTooltipArgs: h.text })) };
}
const el = id => document.getElementById(id);
let viewer = null;
try {
  viewer = pannellum.viewer('pano', { default: { firstScene: 'living', sceneFadeDuration: 600, autoLoad: true, showFullscreenCtrl: false, compass: false, hfov: 105, minHfov: 45, maxHfov: 120 }, scenes });
} catch (e) { el('pano').textContent = 'The 3D viewer could not load. Check your connection and reload the page.'; }

const NS = 'http://www.w3.org/2000/svg';
const map = el('map');
let mapFl = -1, cone = null, cur = '';
function mk(tag, attrs, parent) { const n = document.createElementNS(NS, tag); for (const a in attrs) n.setAttribute(a, attrs[a]); parent.appendChild(n); return n; }
function drawMap(fl) {
  mapFl = fl; map.textContent = '';
  const x0 = fl === 0 ? -10 : -1.5, x1 = 42, Y = u => 20.6 - u;
  map.setAttribute('viewBox', `${x0} -1 ${x1 - x0} 23`);
  for (const [u0, u1, v0, v1, name] of T.rooms[fl]) {
    const outside = /backyard|terrace|balcony|parking/i.test(name);
    mk('rect', { x: v0, y: Y(u1), width: v1 - v0, height: u1 - u0, class: 'rm' + (outside ? ' out' : '') }, map);
    if (!/void|stair|passage|lobby/i.test(name) && (v1 - v0) > 5) {
      const t = mk('text', { x: (v0 + v1) / 2, y: Y(u0) - 1.1, class: 'rl' }, map); t.textContent = name;
    }
  }
  cone = mk('path', { class: 'cone', d: '' }, map);
  for (const k of ORDER) {
    const s = S[k]; if (s.fl !== fl) continue;
    const g = mk('g', { 'data-k': k, tabindex: '0', role: 'button', 'aria-label': 'Go to ' + s.title }, map);
    mk('circle', { cx: s.v, cy: Y(s.u), r: 2.4, class: 'hit' }, g);
    mk('circle', { cx: s.v, cy: Y(s.u), r: 0.75, class: 'dot', id: 'dot-' + k }, g);
    const t = mk('text', { x: s.v, y: Y(s.u) + 2.2, class: 'dl' }, g); t.textContent = s.title.replace(' bedroom', '').replace('First-floor ', '').replace(' storage', '');
    g.addEventListener('click', () => go(k));
    g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(k); } });
  }
}
function go(k) { if (viewer && k !== cur) viewer.loadScene(k); }
const RL = el('roomlist');
if (RL) {
  const FLN = ['Ground floor', 'First floor', 'Second floor + terrace'];
  for (const fl of [0, 1, 2]) {
    const row = document.createElement('div'); const h = document.createElement('b'); h.textContent = FLN[fl]; row.appendChild(h);
    for (const k of ORDER) if (S[k].fl === fl) {
      const b = document.createElement('button'); b.type = 'button'; b.dataset.k = k; b.textContent = S[k].title;
      b.addEventListener('click', () => go(k)); row.appendChild(b);
    }
    RL.appendChild(row);
  }
}
function setUI(k) {
  cur = k; const s = S[k], i = ORDER.indexOf(k);
  el('roomname').textContent = s.title;
  el('roomstep').textContent = `${i + 1} of ${ORDER.length}`;
  el('roomnote').textContent = NOTE[k] || '';
  if (s.fl !== mapFl) drawMap(s.fl);
  for (const n of map.querySelectorAll('.dot')) n.classList.toggle('cur', n.id === 'dot-' + k);
  for (const b of document.querySelectorAll('.tab[data-fl]')) b.setAttribute('aria-selected', String(+b.dataset.fl === s.fl));
  for (const b of document.querySelectorAll('#roomlist button')) b.setAttribute('aria-current', String(b.dataset.k === k));
}
function tick() {
  if (viewer && !document.hidden) {
    const k = viewer.getScene();
    if (k && k !== cur) setUI(k);
    const s = S[cur];
    if (s && cone) {
      const yaw = viewer.getYaw() * Math.PI / 180, hf = viewer.getHfov() * Math.PI / 360, r = 7, cx = s.v, cy = 20.6 - s.u;
      const p = a => `${(cx + r * Math.cos(a)).toFixed(2)} ${(cy + r * Math.sin(a)).toFixed(2)}`;
      cone.setAttribute('d', `M${cx} ${cy}L${p(yaw - hf)}A${r} ${r} 0 0 1 ${p(yaw + hf)}Z`);
    }
  }
}
setUI('living');
setInterval(tick, 90);
el('next').addEventListener('click', () => go(ORDER[(ORDER.indexOf(cur) + 1) % ORDER.length]));
el('prev').addEventListener('click', () => go(ORDER[(ORDER.indexOf(cur) - 1 + ORDER.length) % ORDER.length]));
for (const b of document.querySelectorAll('.tab[data-fl]')) b.addEventListener('click', () => {
  const fl = +b.dataset.fl; const k = ORDER.find(x => S[x].fl === fl); if (S[cur].fl !== fl) go(k);
});
}
</script>
"""

NB = None
if BUD:
    NB = {
      'living': 'Sofa on the south wall, a wall-hung laminate TV unit for your TV on the wall opposite, plain painted ceiling with LED panels, one plant in the window corner.',
      'dining': 'Table for six under the double-height void, one 6 ft laminate crockery sideboard on the south wall and three simple pendants instead of the chandelier.',
      'kitchen': 'Same layout: hob and chimney on the south wall, your fridge at the end of the run, the sink in the corner under the window, microwave on a shelf in the pantry. Laminate shutters, builder granite top.',
      'guest': 'King box-storage bed with the head to the east, 7 ft laminate wardrobe with a mirror door, a cushioned seat in the window reveal, ready-made curtains.',
      'parents': 'King box-storage bed with the head to the east, a seat in the window reveal, L-shaped wardrobes with lofts and a laminate dressing bay built in. An AC is included here.',
      'pdress': 'The dressing area: L-shaped laminate wardrobes with lofts and a dressing bay with a mirror and LED strip.',
      'mdress': 'The wardrobe wall by the door: a 6\'8" hinged laminate wardrobe with one full-length mirror shutter. The dressing bay is in the tall wardrobe beside the bed.',
      'gbath': 'The house kit in simpler tiles: beige stone-look walls with a terracotta accent wall in the shower, builder fittings, a ready-made oak-finish vanity, a 15 L geyser, one fixed glass panel.',
      'pbath': 'Beige walls with a soft blue accent wall in the shower, a ready-made vanity, grab bars, a 15 L geyser and a wall heater (Master Bedroom 2\'s toilet gets the only heater in this version).',
      'bath2': 'Beige walls with a charcoal accent wall in the shower, a ready-made vanity, a round mirror, a 15 L geyser, one fixed glass shower panel.',
      'backyard': 'The whole yard under an MS-frame polycarbonate roof, paved; utensil sink now, the dishwasher can come later. No seating.',
      'master': 'Queen hydraulic bed with the head to the south, two hinged laminate wardrobes (the tall one with a dressing bay), the fold-down desk. No separate sitting area. An AC is included here.',
      'mbath': 'Beige walls with a sage accent wall in the shower, builder fittings, a ready-made vanity, one fixed glass shower panel, a 15 L geyser above the WC.',
      'office': 'One wall-mounted laminate desk facing north, sofa-cum-bed, gym mirror and yoga corner; no false ceiling, but extra LED panels so it is as bright as the other rooms.',
    }
exec(open(D + 'final_page.py').read())
if FIN: NB = FIN_NB
JS = JS.replace('__NB__', json.dumps(NB))

def budget(s):
    s = s.replace('<title>Villament Interior Design</title>', '<title>Villament Interiors, Budget</title>')
    s = re.sub(r'<meta name="claude:search" content="[^"]*">', '<meta name="claude:search" content="The budget version of a villament interior design folio: a 360-degree room-by-room walkthrough, a rotatable 3D model of each floor, photoreal renders, furnished plans and a complete room-by-room cost sheet for about 19.5 lakh rupees. Laminate joinery, plain ceilings, ready-made furniture. Also called a budget fit-out plan or virtual tour.">', s, 1)
    a = s.index('<section class="band">'); b = s.index('</section>', a) + len('</section>')
    s = s[:a] + BUD_INTRO + s[b:]
    s = s.replace('<a href="#tiles">Tiles for the builder</a>', '<a href="#diff">What changes</a><a href="#tiles">Tiles for the builder</a>', 1)
    s = s.replace('<section class="band" id="rooms" style="padding-top:0">', '<section class="band" id="rooms" style="padding-top:0"><div class="wrap"><p class="note">These room notes describe the full version. In this budget version the layout, beds, wardrobes and Vastu choices stay the same; the <a href="#diff">What changes</a> table lists every finish that is simpler.</p></div>', 1)
    i = s.index('const plates = ['); j = s.index('];', i) + 2
    s = s[:i] + BUD_PLATES + s[j:]
    return s

BUD_PLATES = r"""const plates = [
  ['living_eve', 'Living room in the evening', 'Plain painted ceiling with warm LED panels, laminate TV unit for your TV, ready-made sofa and two accent chairs.', 1],
  ['living', 'Living room, daylight', 'Same layout as the full version: sofa on the south wall, TV on the wall opposite, one tall plant in the window corner, ready-made curtains.', 0],
  ['dining', 'Dining under the double-height void', 'Table for six, one 6 ft laminate crockery sideboard, three simple pendants instead of the cascade chandelier.', 0],
  ['dining_eve', 'Dining with the lights on', 'The pendants and downlights in the evening.', 0],
  ['kitchen', 'Kitchen, looking towards the backyard', 'Same layout, laminate shutters, builder granite top, 3-burner glass hob and 60 cm chimney on the south wall, your fridge at the end of the run.', 0],
  ['backyard', 'Backyard', 'The whole yard under one MS-frame polycarbonate roof, paved; utensil sink now, the dishwasher can come later.', 0],
  ['handwash', 'Hand-wash corner by the dining', 'A short stub wall by the kitchen with a ready-made wall-hung basin, so you face east while washing.', 0],
  ['guest', 'Guest bedroom (ground floor)', 'King box-storage bed with the head to the east, 7 ft laminate wardrobe with a mirror door, no false ceiling.', 0],
  ['gseat', 'Guest bedroom: the seat in the window', 'The window frame moves to the outer face and the deep reveal becomes a cushioned seat; nothing on the floor.', 0],
  ['parents', "Master Bedroom 2 (first floor)", 'King box-storage bed with the head to the east, the dressing bay built into the wardrobe, AC included.', 0],
  ['pseat', 'Master Bedroom 2: the seat in the window', 'The same seat in the window reveal, for morning tea.', 0],
  ['master', 'Master Bedroom 1', 'Queen hydraulic bed with the head to the south, two hinged laminate wardrobes (one mirror shutter, one with a dressing bay), the fold-down desk by the window, AC included.', 0],
  ['bath', 'Master Bedroom 1 toilet', 'Beige stone-look walls with a sage accent wall in the shower, builder fittings, a ready-made vanity, one fixed glass shower panel and a 15 L geyser.', 0],
  ['gbath', 'Ground-floor toilet', 'Beige stone-look walls with a terracotta accent wall in the shower and a ready-made oak-finish vanity: the same kit as the other toilets.', 0],
  ['pbath', 'Master Bedroom 2 toilet', 'Soft blue accent wall in the shower, grab bars, the wall heater.', 0],
  ['bath2', 'Second-floor toilet', 'Charcoal accent wall in the shower, a ready-made vanity and a round mirror.', 0],
  ['office', 'Second-floor office and gym', 'One wall-mounted desk facing north, sofa-cum-bed, gym mirror and yoga corner.', 0],
  ['pooja', 'Pooja cabin (terrace, north-east)', 'A removable steel-and-PUF-panel cabin with a wood-look finish; a simpler laminate mandir with a CNC jaali on the east wall, so you face east while praying.', 0],
  ['pooja_out', 'Pooja cabin from the covered terrace', 'The cabin is bolted together on a raised deck and fixed to nothing, so it can be lifted out in a day.', 0],
  ['terrace', 'Terrace', 'Half under a removable canvas shade with roll-down blinds and a drying stand; the open half for plants.', 0],
  ['stair1', 'The stair from the first-floor landing', 'Open to the landing, a wooden handrail on the builder balusters and a guard rail round the stair well.', 0],
  ['understair', 'Under-stair storage', 'One deep pull-out, the inverter bay and a laundry shelf.', 0],
];"""

BUD_INTRO = '''<section class="band" id="diff">
  <div class="wrap">
    <h2>The same house for about Rs 19.5 lakh</h2>
    <p class="lede">The layout, room sizes, storage beds, wardrobes, removable pooja cabin, half-covered terrace and Vastu choices stay exactly as in the full version. The savings come from finishes: laminate instead of veneer, plain painted ceilings instead of false ceilings with coves, ready-made furniture, two ACs instead of five, and no decorative extras. Everything you need to move in is in the cost sheet below, with a 10% contingency.</p>
    <table class="stack"><thead><tr><th>Item</th><th>Full version (Rs 42.2 lakh)</th><th>Budget version (Rs 19.5 lakh)</th></tr></thead><tbody>
      <tr><td>Ceilings</td><td>Gypsum false ceilings with warm LED coves in 5 rooms</td><td>Plain painted ceilings with LED panel lights</td></tr>
      <tr><td>Joinery</td><td>BWP ply, oak veneer and acrylic, Hettich-class hardware</td><td>HDHMR or BWR ply with laminate, basic soft-close hinges</td></tr>
      <tr><td>Kitchen</td><td>Quartz top, subway backsplash, 4-burner built-in hob, 90 cm chimney, air fryer</td><td>Builder granite and dado, 3-burner glass hob, 60 cm filterless chimney</td></tr>
      <tr><td>Living</td><td>Travertine TV wall, fluted floating console, side table and lamp, console in the window corner</td><td>Painted TV wall, wall-hung laminate TV unit, one plant in the corner</td></tr>
      <tr><td>Dining</td><td>Lit glass crockery unit + 6 ft sideboard, travertine void wall, cascade chandelier, hand-wash corner</td><td>One 6 ft laminate sideboard, three simple pendants, hand-wash corner</td></tr>
      <tr><td>Bedrooms</td><td>Solid sheesham storage beds, wall mouldings, sconces, solid-wood seats in the window reveals, sliding wardrobe</td><td>Engineered-wood storage beds, plain walls, bedside lamps, laminated seat boards in the window reveals, hinged wardrobes</td></tr>
      <tr><td>Toilets</td><td>Frameless 10 mm glass enclosures, Jaquar fitting upgrade, wall-mounted gold mixers, oak/quartz vanity</td><td>One fixed 8 mm glass panel each, builder fittings, ready-made wall-hung vanities</td></tr>
      <tr><td>Toilet heating</td><td>25 L geyser and a splash-proof wall heater in all 4 toilets</td><td>15 L geyser in all 4 toilets, wall heater in the Master Bedroom 2 toilet only (add the others later on the same sockets)</td></tr>
      <tr><td>Dressing</td><td>Dressing bays built into the wardrobes of both master bedrooms: oak veneer, quartz top, lit full-width mirror</td><td>Laminate dressing bays in the wardrobes, plain mirror with an LED strip</td></tr>
      <tr><td>ACs</td><td>5 Daikin 5-star</td><td>2 Lloyd 3-star (Master Bedrooms 1 and 2); add the rest later on the same points</td></tr>
      <tr><td>Inverter</td><td>3 kVA with 3 batteries</td><td>1.5 kVA with 2 batteries (lights, fans, router, fridge)</td></tr>
      <tr><td>Backyard and terrace</td><td>Whole backyard under a steel + multiwall polycarbonate roof, paved, dishwasher, plants (no seating); removable canvas terrace shade with blinds</td><td>Whole backyard under an MS-frame polycarbonate roof, paved, utensil sink only (dishwasher later); lighter removable terrace shade</td></tr>
      <tr><td>Kept the same</td><td colspan="2">Marble-look 600×1200 floor tile, one toilet kit with a different accent wall in each toilet, seats built into the window reveals of the guest room and Master Bedroom 2, the hand-wash corner, corner sink in the kitchen, matt anti-skid toilet floors, full-length mirror shutters, pooja cabin on the terrace, fold-down desk, under-stair storage, BLDC fans, curtains in every room</td></tr>
    </tbody></table>
  </div>
</section>'''


# 1. head: pannellum css
s = s.replace('<link rel="preconnect" href="https://fonts.googleapis.com">',
              '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/pannellum/2.5.6/pannellum.css">', 1)
# 2. css
s = s.replace('@media(max-width:820px)', CSS.strip() + '\n@media(max-width:820px)', 1)
# 3. replace hero with tour
a = s.index('<figure class="hero">'); b = s.index('</figure>', a) + len('</figure>')
s = s[:a] + frag + s[b:]
# 4. nav links
s = s.replace('<a href="#tiles">Tiles for the builder</a>', '<a href="#walk">Walkthrough</a><a href="#cutaways">Floors in 3D</a><a href="#tiles">Tiles for the builder</a>', 1)
# 5. script before final </body>
i = s.rindex('</body>')
s = s[:i] + JS.replace('__TOUR__', json.dumps(tour, separators=(',', ':'))) + s[i:]
# 6. search meta
s = re.sub(r'<meta name="claude:search" content="[^"]*">',
           '<meta name="claude:search" content="An interior design folio for a three-storey villament with a 360-degree room-by-room virtual walkthrough, a floor map showing where you stand, 3D cutaways of each floor, photoreal renders, furnished floor plans, a tile schedule and a builder checklist. Warm ivory, light oak, sage and brass styling. Also called a virtual tour, lookbook or design proposal.">', s, 1)
# 7. costs section
cfrag = open(OUT + 'costs_fragment.html').read(); ccss = open(OUT + 'costs.css').read()
s = s.replace('@media(max-width:820px)', ccss.strip() + '\n@media(max-width:820px)', 1)
s = s.replace('<section class="band" id="builder">', cfrag + '\n\n<section class="band" id="builder">', 1)
s = s.replace('<section class="band" id="builder">', open(OUT + 'shop_fragment.html').read() + '\n\n<section class="band" id="builder">', 1)
s = s.replace('<a href="#builder">', '<a href="#costs">Costs</a><a href="#shop">Where to buy</a><a href="#builder">', 1)

# 8. interactive 3D model + picture zoom
mfrag = open(D + 'model3d.html').read()
glb = 'house_b.glb' if BUD else ('house_f.glb' if FIN else 'house.glb')
nbytes = os.path.getsize('/tmp/claude-0/s/502535891025/scratchpad/glb/' + glb)
glb_url = open(D + ('glb_url_b.txt' if BUD else ('glb_url_f.txt' if FIN else 'glb_url.txt'))).read().strip()
mfrag = mfrag.replace('__GLB__', glb_url).replace('__BYTES__', str(nbytes)).replace('__MB__', f'{nbytes / 1048576:.0f}')
a = s.index('<section class="band" id="cutaways">'); b = s.index('</section>', a) + len('</section>')
s = s[:b] + '\n' + mfrag + s[b:]
s = s.replace('<a href="#cutaways">Floors in 3D</a>', '<a href="#cutaways">Floors in 3D</a><a href="#model3d">3D model</a>', 1)
CSS3 = '''.m3{display:grid;gap:12px}.m3bar{display:flex;flex-wrap:wrap;gap:8px}
.m3bar .tab[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.m3stage{position:relative;height:min(74vh,760px);min-height:360px;border-radius:6px;overflow:hidden;background:#e9e2d4;touch-action:none}
.m3stage canvas{display:block;width:100%;height:100%}
.m3load{position:absolute;inset:0;display:grid;place-content:center;gap:12px;text-align:center;padding:20px;color:#3b342c}
.m3prog{width:min(320px,70vw);height:8px;border-radius:4px;background:#d6ccba;overflow:hidden}.m3prog div{height:100%;width:0;background:#9a733a}
.m3n{position:absolute;left:12px;bottom:10px;font-size:13px;color:#3b342c;background:rgba(255,255,255,.75);padding:3px 9px;border-radius:12px;pointer-events:none}
.zbox{position:fixed;inset:0;z-index:50;background:rgba(20,16,12,.94);display:grid;place-items:center;overflow:hidden;touch-action:none}
.zbox[hidden]{display:none}.zbox img{max-width:100vw;max-height:100vh;transform-origin:center;user-select:none;-webkit-user-drag:none}
.zclose{position:absolute;top:max(12px,env(safe-area-inset-top));right:12px}
.zhint{position:absolute;bottom:8px;left:0;right:0;text-align:center;color:#d8d0c4;font-size:13px;margin:0;pointer-events:none}
.ver{display:inline-flex;align-items:center;gap:10px;flex-wrap:wrap;font-size:15px}
.ver b{background:var(--ink);color:var(--bg);border-radius:14px;padding:3px 12px;font-weight:500}
'''
s = s.replace('@media(max-width:820px)', CSS3 + '@media(max-width:820px)', 1)
i = s.rindex('</body>'); s = s[:i] + open(D + 'zoom.html').read() + s[i:]
# 9. version switch line under the walkthrough title
other = URL_FULL if BUD else URL_BUD
lab = ('Budget version (about Rs 19.5 lakh)', 'See the full version (about Rs 42.2 lakh)') if BUD else ('Full version (about Rs 42.2 lakh)', 'See the budget version (about Rs 19.5 lakh)')
sw = f'<p class="ver"><b>{lab[0]}</b>' + (f'<a href="{other}">{lab[1]}</a>' if other else '') + '</p>'
if FIN:
    sw = f'<p class="ver"><b>Final version (about {FIN_TOTAL})</b><a href="{URL_FULL}">Full version</a><a href="{URL_BUD}">Budget version</a></p>'
s = s.replace('<h1>Walk through your house</h1>', '<div><h1>Walk through your house</h1>' + sw + '</div>', 1)

# 10. full-screen buttons for the 360 view and the 3D model
FSCSS = """.fsw{position:relative}
.fsbtn{position:absolute;top:10px;right:10px;z-index:20;display:inline-flex;align-items:center;gap:8px;font:15px Jost,system-ui,sans-serif;min-height:44px;padding:8px 14px;border-radius:22px;border:0;background:rgba(25,20,15,.78);color:#fff;cursor:pointer}
.fsbtn:hover{background:rgba(25,20,15,.92)}.fsbtn:focus-visible{outline:2px solid #fff;outline-offset:2px}
.fsbtn svg{width:18px;height:18px;flex:none}
.fs{position:fixed!important;inset:0;z-index:100;width:100vw!important;height:100vh!important;height:100dvh!important;max-width:none!important;margin:0!important;border-radius:0!important;background:#1d1915}
.fsw.fs .pano{height:100%!important;border-radius:0}
.m3.fs{display:flex;flex-direction:column;gap:8px;padding:8px;background:var(--bg)}
.m3.fs .m3stage{flex:1;height:auto;min-height:0}
:fullscreen{width:100%;height:100%}
"""
s = s.replace('@media(max-width:820px)', FSCSS + '@media(max-width:820px)', 1)
ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>'
FSB = lambda t: f'<button type="button" class="fsbtn" data-fs="{t}" aria-pressed="false">{ICON}<span>Full screen</span></button>'
old = s[s.index('<div id="pano"'):]; old = old[:old.index('</div>') + 6]
s = s.replace(old, '<div class="fsw" id="panofs">' + old + FSB('panofs') + '</div>', 1)
s = s.replace('<div class="m3">', '<div class="m3" id="m3fs">', 1)
s = s.replace('<div class="m3stage" id="m3stage">', '<div class="m3stage" id="m3stage">' + FSB('m3fs'), 1)
FSJS = """<script>
(() => {
  const btns = document.querySelectorAll('.fsbtn');
  let cur = null;
  const kick = () => { try { if (typeof viewer !== 'undefined' && viewer) viewer.resize(); } catch (e) {} window.dispatchEvent(new Event('resize')); };
  function mark(el, on) {
    el.classList.toggle('fs', on);
    document.documentElement.style.overflow = on ? 'hidden' : '';
    const b = el.querySelector('.fsbtn');
    b.setAttribute('aria-pressed', String(on));
    b.querySelector('span').textContent = on ? 'Exit full screen' : 'Full screen';
    cur = on ? el : null;
    requestAnimationFrame(kick); setTimeout(kick, 250);
  }
  function exit() {
    if (!cur) return;
    const el = cur;
    if (document.fullscreenElement || document.webkitFullscreenElement) (document.exitFullscreen || document.webkitExitFullscreen).call(document).catch?.(() => {});
    mark(el, false);
  }
  async function enter(el) {
    mark(el, true);
    const req = el.requestFullscreen || el.webkitRequestFullscreen;
    if (req && (document.fullscreenEnabled || document.webkitFullscreenEnabled)) {
      try { await req.call(el); } catch (e) { /* not allowed here: the page-filling view stays on */ }
    }
  }
  for (const b of btns) b.addEventListener('click', () => { const el = document.getElementById(b.dataset.fs); if (cur === el) exit(); else { if (cur) exit(); enter(el); } });
  const onchange = () => { if (cur && !(document.fullscreenElement || document.webkitFullscreenElement)) mark(cur, false); };
  let wasNative = false;
  for (const ev of ['fullscreenchange', 'webkitfullscreenchange']) document.addEventListener(ev, () => {
    const n = !!(document.fullscreenElement || document.webkitFullscreenElement);
    if (n) wasNative = true; else if (wasNative) { wasNative = false; onchange(); }
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && cur) exit(); });
})();
</script>
"""
i = s.rindex('</body>'); s = s[:i] + FSJS + s[i:]
if BUD: s = budget(s)
if FIN: s = final(s)
os.makedirs(OUT, exist_ok=True)
open(OUT + 'index.html', 'w').write(s)
print('ok', len(s))
