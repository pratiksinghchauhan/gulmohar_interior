# Gulmohar villament: interior design, second cut

Interior design for a three-storey, east-facing villament in Siliguri (both side walls shared with the neighbours), laid out exactly as the builder's booklet draws it: parking, stairs and toilets on the north side, living room front-south, kitchen rear-south. The look is warm ivory, light oak, sage and brass: airy and quiet, with a lot of hidden storage, a Vastu-led layout and an inverter planned in.

## Live pages

- Full version (about Rs 38 lakh): https://claude.ai/artifact/MoBReHDPN3A8jUqP8zn8aP
- Budget version (about Rs 17 lakh): https://claude.ai/artifact/8CTGF1W8fhF5veEn7B26X3

Both have the 360° walkthrough, a 3D model you can rotate and pinch-zoom, zoomable renders and plans, and a room-by-room cost sheet.

## What's here

| Folder | Contents |
|---|---|
| `site/` | The full design page (about Rs 38 lakh), self-contained. Open `site/index.html` through a local web server to use the 360° walkthrough (the panorama viewer cannot load images over `file://`). |
| `site/tour/` | 360° room panoramas (`pano_*.jpg`, equirectangular 3072×1536) and 3D floor cutaways (`cut_0..2.jpg`). |
| `site/img/` | Web-sized renders and furnished floor plans used by the page. |
| `site/model/` | The interactive 3D model (`house.glb`): rotate, pinch-zoom, one floor at a time. The published page loads its own uploaded copy; open the `.glb` in any glTF viewer (e.g. Windows 3D Viewer, gltf-viewer.donmccurdy.com). |
| `budget/` | The same house as a budget version (about Rs 17 lakh all-in): its own page, renders, 360° walkthrough and 3D model. |
| `renders_budget/` | High-quality stills and plans of the budget version. |
| `renders/` | High-quality stills (1440×900) and the furnished, dimensioned floor plans. |
| `costs/` | Room-by-room cost estimate: `costs.csv` (opens in Excel/Sheets) and `costs.json` for the full version, `costs_budget.csv` and `costs_budget.json` for the budget version, with product, quantity, rate, amount and a source link per line. Built by `source/costs.py`. |
| `docs/NOTES.md` | The brief, the design decisions, the builder checklist and open questions. |
| `source/` | The Blender (Cycles) scene and render pipeline that produced everything. |

To view the page locally, run this from the repository root, then open http://localhost:8000/:

```bash
cd site && python3 -m http.server 8000   # or: cd budget
```

## Rebuilding the renders

The scene is generated in Python with Blender's `bpy` module (Blender 5.x, `pip install bpy`).

Required assets:
- Furniture models, textures and HDRIs are CC0 assets from Poly Haven.
- `source/dl.py` downloads them into `assets/`.
- The asset paths are set in `source/viz/lib.py`.

Pipeline:
- `source/viz/house.py` builds the house. Plan units are feet. The model is authored in a mirrored frame (`u` runs real north to real south, `v` rear/west to front/east) and `lib.mirror_ns()` flips the whole scene to the real orientation at the end of the build; `lib.MU(u)` converts a model `u` to the real frame for cameras.
- `source/viz/render.py --view NAME` renders one still.
- `source/viz/tour.py pano NAME` renders one 360° panorama.
- `source/viz/tour.py cut FLOOR` renders one floor cutaway.
- `source/viz/plans.py` draws the 2D plans.
- Set `GBUDGET=1` before any of these commands to build the budget version instead (outputs get a `_b` suffix).
- `source/viz/export_glb.py OUT.glb` exports the light 3D model for the page's viewer.
- `source/viz/gen_tour.py` writes the walkthrough hotspots.
- `source/build_page.py` assembles `site/index.html` (`build_page.py b` assembles the budget page).
- `source/audit.py` checks door swings and windows against the furniture.

Furniture, fabrics and art in the renders are representative stand-ins for look and scale, not specific products.
