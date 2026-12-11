"""Room-by-room interior cost estimate (INR, incl. GST) for Gulmohar Villa.
Outputs: site/costs_fragment.html, costs.csv, costs.json
'seen' = price seen on a retailer/brand listing (Jun-Dec 2026); 'rate' = market rate per sq ft / rft
from published 2026 guides x measured quantity; 'est' = my estimate for a comparable product."""
import csv, json, html

L = {  # sources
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
}

exec(open('/tmp/claude-0/s/502535891025/scratchpad/final_items.py').read())

CONT = 0.10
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
PH = {p: sum(r['amount'] for r in R if r['phase'] == p) for p in (1, 2, 3)}
json.dump(dict(items=R, subtotals=sub, total=total, contingency=cont, grand=total + cont, ac=ac, phases=PH), open(D + 'costs_final.json', 'w'), indent=1)
with open(D + 'costs_final.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Phase', 'Room', 'Item', 'Product / spec', 'Qty', 'Unit', 'Rate (Rs)', 'Amount (Rs)', 'Price basis', 'From', 'Source'])
    for r in R: w.writerow([r['phase'], r['room'], r['item'], r['spec'], r['qty'], r['unit'], r['rate'], r['amount'], r['basis'], r['pick'], r['src'] or ''])
    w.writerow([]); w.writerow(['', '', 'Subtotal', '', '', '', '', total]); w.writerow(['', '', f'Contingency {int(CONT*100)}%', '', '', '', '', cont]); w.writerow(['', '', 'TOTAL', '', '', '', '', total + cont])

E = html.escape
BAS = {'seen': 'listed price', 'rate': 'market rate', 'est': 'estimate'}
o = []
o.append('<section class="band" id="costs"><div class="wrap">')
o.append('<h2>What the final version costs, and when you pay</h2>')
o.append(f'<p class="lede">The budget version with the full-spec items you picked: false ceilings with cove lighting, granite stair treads, proper door frames, the 7\'10" sofa, the brass chandelier, BWP plywood kitchen, the double-layer backyard roof, 8" mattresses, solid-wood window seats, 25 L geysers and the custom pooja unit. All prices in rupees including GST, from Indian retailer listings and 2026 rate guides (checked December 2026), with a 10% contingency. Prices move every week, so use this as a budget, not a quote.</p>')
o.append('<div class="costsum">')
o.append(f'<div><span>Interiors total</span><b>{lakh(total + cont)}</b><small>includes {int(CONT*100)}% contingency ({inr(cont)})</small></div>')
o.append(f'<div><span>Without the 2 ACs</span><b>{lakh(total + cont - ac*(1+CONT))}</b><small>if you add ACs later</small></div>')
big = sorted(rooms, key=lambda k: -sub[k])[:3]
o.append(f'<div><span>Biggest spends</span><b style="font-size:20px">{", ".join(big)}</b><small>{" · ".join(lakh(sub[k]) for k in big)}</small></div>')
o.append('</div>')
PHN = {1: ('Phase 1', 'While the builder is on site', 'Decide now and pay the builder or his subcontractors: these are cheap now and need breaking walls or tiles later.'),
       2: ('Phase 2', 'Before you move in', 'Ceilings, paint, the kitchen, wardrobes, beds, toilets and the essentials to live in the house.'),
       3: ('Phase 3', 'After you move in', 'Upgrades and comfort items you can spread over 6 to 18 months, or skip.')}
o.append('<h3 id="phases" style="margin-top:30px">Pay in three phases</h3>')
o.append('<div class="costsum phases">')
for p_ in (1, 2, 3):
    a_, b_, c_ = PHN[p_]
    o.append(f'<div><span>{a_}: {b_}</span><b>{lakh(PH[p_] * (1 + CONT))}</b><small>{c_} Includes 10% contingency.</small></div>')
o.append('</div>')
for p_ in (1, 2, 3):
    a_, b_, c_ = PHN[p_]
    o.append(f'<details class="croom"{" open" if p_ == 1 else ""}><summary><span>{a_}: {b_}</span><b>{inr(PH[p_])}</b></summary><table class="stack"><thead><tr><th>Room</th><th>Item</th><th class="r">Amount</th></tr></thead><tbody>')
    for r in R:
        if r['phase'] == p_: o.append(f'<tr><td>{E(r["room"])}</td><td>{E(r["item"])}</td><td class="r">{inr(r["amount"])}</td></tr>')
    o.append('</tbody></table></details>')
o.append('<h3 style="margin-top:30px">Room by room</h3>')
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
    o.append('<table class="stack"><thead><tr><th>Item</th><th>Product / spec</th><th class="r">Qty</th><th class="r">Rate</th><th class="r">Amount</th><th>Phase</th><th>Basis</th></tr></thead><tbody>')
    for r in R:
        if r['room'] != k: continue
        bas = BAS[r['basis']]
        bas = f'<a href="{E(r["src"])}" target="_blank" rel="noopener">{bas}</a>' if r['src'] else bas
        q = f'{r["qty"]:g} {r["unit"]}'
        o.append(f'<tr><td>{E(r["item"])}</td><td>{E(r["spec"])}</td><td class="r">{q}</td><td class="r">{inr(r["rate"])}</td><td class="r">{inr(r["amount"])}</td><td>{r["phase"]}</td><td>{bas}</td></tr>')
    o.append('</tbody></table></details>')
o.append('<p style="margin-top:20px;color:var(--soft);font-size:14.5px">Not included: things you already own (fridge, washing machine, TV), civil work (except the pooja room), tiling labour and toilet tiles (builder scope), electrical rewiring beyond the inverter circuit, kitchen utensils and crockery, a car charger and anything you already own. Spreadsheet version: <code>costs/costs_final.csv</code> in the GitHub repo.</p>')
o.append('</div></section>')
open(D + 'site_f/costs_fragment.html', 'w').write('\n'.join(o))
CSS = """.costsum{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin:22px 0}
.costsum div{background:var(--card);border-radius:6px;padding:16px 18px;display:grid;gap:2px}
.costsum span{color:var(--soft);font-size:14px}.costsum b{font-family:"Gilda Display",Georgia,serif;font-size:30px;font-weight:400;line-height:1.2}
.costsum small{color:var(--soft);font-size:13.5px}
td.r,th.r{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.costtab tr.tot td{font-weight:600;border-top:1.5px solid var(--ink)}
.croom{border-bottom:1px solid var(--rule)}.croom summary{display:flex;justify-content:space-between;gap:12px;padding:12px 4px;cursor:pointer;font-size:17px}
.croom summary b{font-weight:600;font-variant-numeric:tabular-nums}.croom[open] summary{color:var(--brass)}.croom table{margin-bottom:16px}
"""
open(D + 'site_f/costs.css', 'w').write(CSS)
for k in rooms: print(f'{k:32s} {inr(sub[k]):>16s}')
print('phases', {k: inr(v) for k, v in PH.items()}); print('subtotal', inr(total), 'cont', inr(cont), 'TOTAL', inr(total + cont), 'AC', inr(ac))
