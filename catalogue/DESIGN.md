# Catalogue design system: "Technical datasheet"

Chosen by the user on 2026-12-09 from three samples (technical, editorial, dark). Pages read like an engineering spec sheet: white paper, condensed headings, monospace figures, one orange accent. Ink-friendly for home printing and readable on screen.

Files: `catalogue/css/catalogue.css` (tokens and components), `catalogue/zones.json` (truck locator), `tools/build_pages.py` (builder). Build one page with `python tools/build_pages.py <item-id> --pdf --png`; output goes to `build/pages/` (not tracked).

## Format
- A4 portrait, 12 mm margins on all sides, no bleed, no crop marks. Content area 186 × 273 mm.
- Output: HTML → PDF through the installed Chrome (headless `--print-to-pdf`). No extra installs.

## Tokens
| Token | Value | Use |
|---|---|---|
| `--ink` | `#16181a` | Text, heavy rules (0.6 pt) |
| `--ink-2` | `#26292c` | Body copy |
| `--mute` | `#5d6166` | Labels, captions, footer |
| `--rule` | `#c9ccd0` | Hairlines (0.4 pt) |
| `--tint` | `#f1f2f3` | Locator panel |
| `--acc` | `#e8590c` | Signal orange: code, price, section markers, locator highlight, Essential tag. Nothing else. |

## Type
Windows system fonts, embedded in the PDF by Chrome.
| Role | Font | Size |
|---|---|---|
| Model name (h1) | Bahnschrift Bold, width 75 (`font-variation-settings: "wdth" 75`) | 34 pt; 26 pt when over 22 characters |
| Price | Bahnschrift Bold, width 75, orange | 24 pt |
| Make, running head, section heads, table labels | Bahnschrift, uppercase, tracked 0.08–0.18 em | 6.8–8.5 pt |
| Body | Bahnschrift Regular | 9 pt / 1.42 |
| Figures in the spec table, footer id | Consolas | 8.3 pt |

## Gear page anatomy (top to bottom)
1. **Running head**: item code (`03.02` = category 3, item 2, in orange), category title, priority tag on the right (Essential = filled orange, Recommended = orange outline, Optional = grey outline). 0.6 pt rule below.
2. **Hero**: 186 × 112 mm studio render, edge to edge within the margins. Small mono caption bottom-left: dimensions and weight.
3. **Title block**: make (small caps), model (h1), subtitle; price right-aligned with basis and month. 0.6 pt rule below.
4. **Body grid**: text column + 66 mm side column, 7 mm gap.
   - Text: *What it's for*, *Why this one*, *Install & mounting* (orange square markers), then the **Runner-up** line (ink bar on the left), then **Data notes** (small, grey).
   - Side: spec table (label / mono value / small note), then the truck locator.
5. **Footer**: price source · part number · data confidence; item id right.

Item codes come from category order (power, water, food, sleep, vehicle, recovery, comms, astro) and, within a category, priority → subcategory → name. They shift if items are added; final page numbers are set at PDF assembly.

## Page copy (`page` block in the item JSON)
The research text stays in the item's main fields. What the page prints lives in an optional `page` object (see `data/SCHEMA.md`); the builder falls back to the main fields when it is missing.
- Voice: plain, direct, catalogue English. Metric, `€1,099`, `°C`, en-dash-free ranges (`60-100 Ah`). No shop links, no legal or regulatory topics.
- Lengths that fit the grid: purpose ≤ 300 characters, why ≤ 400, install ≤ 480, runner-up ≤ 200, data note ≤ 220. Spec table ≤ 8 rows.
- Caveats, estimates and conflicting figures go in `data_note`, not in the main copy.

## Truck locator
The traced side view (`line-drawings/tundra_side.svg`) cropped to the truck, with the item's `location.zone` filled in translucent orange. Zone rectangles live in `catalogue/zones.json`. Dashed ghosts show the pop-up flatbed camper (Four Wheel Campers Hawk Flatbed), its tray and the under-tray boxes; a ghost is a rect or a polygon (`{"points": [...]}`). The camper rises about 0.8 m above the cab roof and overhangs the stock tail by about 0.5 m, so the viewBox is wider and taller than the bare truck.

## Cover
Chosen by the user on 2026-12-09 from five concepts (drawing sheet, render contact sheet, key figures, annotated, night sky). Built by `tools/build_cover.py` (`--pdf --png`) into `build/cover/`.
- **Layout:** kicker line (`CAT-01` in orange, "Gear catalogue", edition right) over a 0.6 pt rule; the rig drawing floats mid-page; title `OFFGRID RIG` (Bahnschrift Bold, width 75, 100 pt, uppercase) and a one-sentence subtitle (12 pt) at the bottom; footer with item and section counts.
- **Drawing:** the traced side view with the camper, tray and boxes drawn opaque over it (as on page 0.1), plus four camper detail lines (roof seam, side and cabover windows, cabover step).
- **Callouts:** one per gear section: orange anchor disc on the zone where that section mostly lives, a squared orange leader line (2 units) to a label above or below the drawing, section number and item count in Consolas, a short section name in Bahnschrift SemiBold uppercase. Counts come from the item files at build time.
- No running head, no page number.

## Front matter: rig overview and budget pages
Built by `tools/build_front.py` (`python tools/build_front.py [page ...] --pdf --png`) into `build/pages/`. Six pages, coded `0.1`-`0.6` in the running head; final page numbers are set at PDF assembly.

| Code | Page id | Content |
|---|---|---|
| 0.1 | `overview-outside` | Side view with the camper, tray and under-tray boxes drawn solid; numbered zones 1-14 on the truck, tray and camper shell; every item in those zones |
| 0.2 | `overview-camper` | Camper close-up with the cabover, dinette half and galley half as tinted areas; zones 15-18 |
| 0.3 | `overview-carried` | Zone 19, kit stowed loose: no drawing, items by category with each item's location note |
| 0.4 | `budget-weight` | Key figures, weight by category and tier (camper split out), weight and price table, the loaded rig as one stacked bar against the GVWR line |
| 0.5 | `budget-power` | Key figures, monthly solar (derated) against base and astro day demand, daily energy rows, battery autonomy, optional loads |
| 0.6 | `budget-water-food` | Key figures, autonomy at a glance (days per resource, log scale), water days per fill, food and gas by trip length, hygiene consumables |

- **Anatomy:** running head, a title block (h1 30 pt, subtitle), then the body. Budget pages open with a four-tile key-figure strip (the orange figure is the one to remember).
- **Overview drawings:** the traced side view with the camper, tray and boxes painted opaque white over it, so the stock bed disappears. Markers are orange discs with white numbers; hollow discs are on the camper's far (right, entry-door and awning) side, which the left-side view hides. Marker positions, page crops and zone order live in `catalogue/zones.json` under `overview`.
- **Zone legend:** cards in three columns, one per zone: number, zone name, tier counts, then each item as tier square, item code (mono) and short name. Tier squares follow the page tags: essential filled orange, recommended orange outline, optional grey outline. Short names drop bracketed make and model text but keep short plain notes such as "(adult)".
- **Charts:** inline SVG drawn in millimetre units, Bahnschrift labels, Consolas figures, legends in HTML under the chart. Tier colours: essential `--acc`, recommended `#f3a77d`, optional `--rule`. Non-tier series use the greys (`--ink`, `--mute`, `#8a8f95`, `#c9ccd0`); orange marks demand or the key series.
- **Data tables:** labels left in Bahnschrift, figures right in Consolas, 0.6 pt rule under the head and over the total row.
- Every figure is computed from the item files, `data/plan.json` and the category budgets at build time; planning constants not held in item fields are listed and cited at the top of `tools/build_front.py`.

## Framing pages: contents, how to read, dividers, checklists
Built by `tools/build_matter.py` (`python tools/build_matter.py [page ...] --pdf --png`) into `build/pages/`. `book_order()` in the same script sets the page order of the PDF, and `tools/build_book.py` uses it: cover, contents, how to read, 0.1-0.6, then per section its divider and gear pages, then 9.1 and 9.2.

| Code | Page id | Content |
|---|---|---|
| none | `contents` | Front matter, the eight sections (code range, tier counts, subcategories, page range) and back matter, with PDF page numbers |
| 0.0 | `how-to-read` | A live 45 % copy of the pilot page (`fridge-freezer`, nested iframe) with nine numbered parts, then eight short blocks: what this is, codes, priority, prices, weights, data confidence, zones, not pictured. Counts come from the item files |
| 01-08 | `section-01` ... `section-08` | Divider: 120 pt orange section number, title (27 pt over 26 characters), intro and three key points from `catalogue/sections.json`, four key figures (items, tiers, weight and price of all items), the side view with the section's zones shaded, and the item index (four columns over 30 items) |
| 9.1 | `packing-1`, `-2`, `-3` | Every item with a tick box: by zone outside (zones 1-14), inside the camper (15-18), and the loose kit by section with fill-and-charge and walk-round lists. Optional items in grey |
| 9.2 | `maintenance` | Tasks in six interval groups from `data/maintenance.json`, each with the item codes it covers; `T` marks the owner-compiled Toyota schedule (hybrid not confirmed), the rest is general practice |

- Divider copy is catalogue voice, condensed from each `_category.json` summary; edit `catalogue/sections.json` when a section's picks change. Figures on the dividers are computed.
- Pages do not print page numbers; the contents uses PDF page numbers and the item codes.

## Hero renders
- File: `renders/<item-id>.jpg`, 2200 × 1324 px (186 × 112 mm at 300 dpi), sRGB, JPEG quality 92.
- Blender 5.3, Cycles (OptiX), AgX view transform, one `.blend` per item in `blender/` (shared studio in `blender/studio.blend`).
- Studio: seamless light-grey sweep, large soft key from upper left, fill from the right, rim from behind; soft contact shadow. Same camera height and lighting for every item; only the framing distance changes.
- Camera: three-quarter front view, about 20° above, long lens (about 85 mm equivalent) so shapes are not distorted; the object fills about 70 % of the frame width, centred, with room under it for the caption.
- Photoreal only: real materials (textured plastics, brushed or anodised metal, rubber), bevelled edges, no cartoon or plastic-toy look. Thumbnails while iterating; full size for finals only.

### Render batches (Task 12)
- **Plan:** `data/render_plan.json` puts every item in exactly one place: `done`, `shared` (the page uses another item's render: same product), `no_render` (nothing physical to show; the page prints "NOT PICTURED" and the reason), or one of the batches B01-B22. Progress: `python tools/render_status.py [B03]`.
- **One batch per fresh session, in order.** A batch is done when every item has a full-size `renders/<id>.jpg`; then commit and stop. The user starts every batch by hand: never start or queue the next batch session yourself. Do end the finished batch with a start card (button) for the next batch, which the user clicks to start it.
- **Files:** one script per item, `tools/blender/<category>/<item_id>.py`, with a docstring giving the dimensions and what the model is built from (as in the pilot); `.blend` in `blender/<item_id>.blend`. Shared materials (textured plastic, anodised and brushed aluminium, rubber, powder coat, fabric) go in `tools/blender/materials.py`, split out of the pilot script in B01 and reused by every later batch. Geometry helpers (boxes with rounded edges, cylinders, booleans, bevel softening, 3D text, label plates) are in `tools/blender/shapes.py`, and Victron-family parts (enclosure blue, wordmark, screws, studs, LEDs, the finned wall-mount case) in `tools/blender/victron.py`. Radio parts (curly cords, knurled knobs, SMA connectors, hole grilles, whips) are in `tools/blender/radio.py`. Lit device screens (glassy lit colour, procedural topo map, flat route line) are in `tools/blender/screens.py`. Ei smoke and CO alarm models are in `tools/blender/alarms.py`; `shapes.lathe_bm` (solids of revolution from an (r, z) profile) and `shapes.wrap_cyl` (text or stickers wrapped round a cylinder) were added in B06. Lamp and filter parts (open reflector cups, LED packages, lens discs with a lens material that lets shadow rays through, open bezel rings `ring_bm`, standing headband loops, a gel shader for coloured film and tinted acrylic, `drop_to_floor`) are in `tools/blender/lights.py` (B07). Soft goods and medical consumables (pillowed fabric cases with wrinkles, zips and pulls, webbing, prints projected onto a soft surface with `stick`/`decal`/`cross_decal`, sealed sachets with crimped edges, clear ziplock bags, blister packs, bottles, squeeze tubes, rolled SAM-type splints, booklets, and paper, foil, film, crimp, page-edge and retroreflective materials) are in `tools/blender/soft.py` (B08). B10 added `MAT.wood` and `MAT.leather`; `shapes.loft_bm` (skin rings into a solid: axe heads, handles, levers), `shapes.superellipse` (boxy-to-round section rings), `shapes.profile_bm` (extrude a concave 2D outline), `shapes.smooth_outline` (corner-cut a coarse outline) and `shapes.sharpen` (mark sharp edges so smooth-shaded cylinder caps stay flat instead of shading like a dome); Milwaukee M18 parts (the XC 5.0 pack, red/black tool plastics) in `tools/blender/m18.py`; round pressure-gauge dial faces in `tools/blender/gauges.py`. B11 added `tools/blender/parts.py` for spares and fittings (generic HDPE fluid jugs with offset necks and handles, front and wrap-round labels, aerosol cans, spin-on oil filters, pleated panel filters, hex nuts, bolts, washers and flat rings, tape rolls, hollow hoses and flat hose coils, worm-drive clamps, cable ties, wire coils and spools, compartment organisers, and ribbed-rubber and tinted translucent plastic materials). B12 added `tools/blender/softgoods.py` for ropes, webbing and fabric sheets, reused by B13-B14: Poly Haven CC0 fabric scans as materials (`ph_fabric`, with box projection for meshes without UVs; `vinyl`, `ripstop_mat`), `woven_pe`, `webbing_mat`, `rope_mat`; braided rope as real over/under geometry (`braid_rope`), rope paths (`smooth_path`, `hank` coils, `settle` to drop rope onto the floor and onto itself), spliced-eye ropes (`eye_rope`), soft shackles with knot balls (`soft_shackle`, `knot_ball_pts`), straps (`webbing`, `webbing_roll`), sheets bent along a turtle profile (`fold_profile`, `sheet`, `accordion`), `fold_strip` (folds a flat strip or sheet along creases at any angle, stacking plies upward, with eye tails that drop back down; `flat_to_world` places stitching and labels on it), `z_wrinkle`, `cloth_settle` and `grommet`. B13 added `tools/blender/sleepbag.py` for sleeping bags and other bagged or rolled soft goods: `Bag` (a bag or bivvy lying flat as a flattened tube with width and loft profiles, baffle dents, a lined hood opening, packing creases and a spiral-rolled foot; `Bag.pos`/`Bag.path` place zips and cords on it), `Roll` (roll up the far end of any flat item so it rests on its own ply), `rolled_sheet` (ground mats), `stuff_sack` with `sack_pt` (stuffed drawcord sacks with a pleated neck) and `cord_lock`, `lined` (blend a lining colour, and optionally metallic or gloss, into a fabric material by a point attribute so edges stay soft), `fleece` (brushed fleece and microfibre, optional grid fleece) and `puckers`. B14 added `tools/blender/packables.py` for packable soft goods: `kitchen_sink` (a collapsible fabric basin standing open on a spring-wire rim, with gathers under the binding, hanging grab loops and optional water that follows the wall) and `sink_coil` (the same basin twisted into its packed coil), `pouch` + `flange` (a full welded water bladder lying flat: lens section, flat contact patch, seam puckers and a seam band from a rounded-rectangle outline, `rrect_sdf`), `torus_bm` (oval-section rings), `netting` (see-through insect mesh, an alpha-masked thread grid) and `water_mat`. B15 added `tools/blender/cookware.py` for cookware and stoves: `steel` (18/8 stainless with spinning lines that follow the lathe meridian, so they run round walls and in rings on bases; brushed, satin or polished), `titanium`, `hard_anodised`, `silicone` and `glass_ceramic` materials; `vessel_bm` (hollow pots, pans, mugs and bowls with real wall thickness and a round or rolled rim, `bead_bm`), `dome_lid_bm` (drop-rim lids), `accordion_bm` (collapsible silicone walls, open or squashed flat), `wire` (bails and wire handles), `strap_handle_bm` (pressed folding handles), `hole_dots` (colander and vent holes), `utensil_bm` with `round_end` (flatware and knife handles lofted from width, thickness and dip stations, smooth through every station) and `reflector` (a camera-hidden soft card where flat polished faces reflect, so flat-lay steel reads as steel instead of mirroring the dark world). `shapes.lathe_bm` gained `caps=False` for ring-shaped sections away from the axis (pot-stand rings): the default caps put flat discs over the opening. B16 added `tools/blender/boxes.py` for boxes, cans and cylinders: `sheet_alu` (mill-finish aluminium sheet with rolling streaks and blotchy roughness) and `painted_steel` (stove-enamelled steel with orange peel and optional worn spots); moulded box shells lofted from rounded-rectangle stations (`taper_box_bm`, `rrect_path`), pressed beads, rivets, steel lever latches, folding spring handles and moulded clip latches; gas-cylinder shells with elliptical heads (`bottle_body_bm`), foot rings and collars (`ring_wall_bm`) and valve handwheels; `rounded_slab_bm` (a convex outline extruded with truly rounded face edges, lofted from inset outlines, for shapes where a bevel modifier is clamped by short fillet edges) and a complete NATO-pattern `jerrycan` with raised X panels (`x_panels`). B17 added `tools/blender/camp.py` for camp furniture: Helinox-type hub-and-pole frames (`pole` with shock-cord joint rings, `tube_bm`, `end_on_floor` so a leg's rubber `foot_cap` just touches the floor, moulded `hub` with one socket per pole), `sling` (a fabric seat hung between four corners from a side-edge profile with half-width and sag functions, tension wrinkles from the corners, optional see-through mesh panels, UVs in metres) with `sling_edge_pts` for the binding and `pocket` for corner pockets, a complete `chair_one` (Chair One and Chair One Mini by scaling), `plywood` (birch faces with laminated veneer layers on cut edges) and `board_bm` with `slot_loop` (flat boards with through-holes from a filled 2D curve, no booleans: use it where the exact boolean solver rejects an outline and the float solver leaves stray faces). B19 added `tools/blender/hygiene.py` for bottles and hygiene goods: `oval_bottle_bm` with `bottle_stations` (flat oval or round squeeze bottles lofted from superellipse rings, with a rounded foot, waist and a shoulder blending into a round neck) and `liquid_bm` (the contents up to a fill line), `flip_cap`, `pump_sprayer` and `overcap` (fine-mist pump heads with ribbed collars and clear dust caps), `front_plate` + `wrap_print` (subdivided labels and text shrinkwrapped onto a curved body), `hdpe` (translucent squeeze-bottle polyethylene), `liquid` and `coir` (coconut fibre). Note that `boxes.taper_box_bm` caps both ends: where something must show through the top (slotted lids, a seat opening), loft the rings with `shapes.loft_bm(..., cap_end=False)`. Subjects over about 1.5 m (telescope cover, windbreak tent, shower cubicle) replace the default 12 m sweep with a larger `studio.build_sweep` so the camera does not see past its edges; kit flat-lays use the 45 degree elevation as in earlier batches. Item scripts import these and `studio.py` as modules; `studio.thumb()`, `studio.save_blend()` and `studio.final()` handle drafts, the `.blend` and the hero render.
- **Kits and assemblies** (medical modules, spares, fittings, cable kits): an overhead-angle flat-lay of the parts on the same sweep, at the same camera height and elevation, framed by the layout's bounding box.
- **Several units** (chairs, jerrycans, boxes): show one unit unless the set is the product (cutlery, PMR pair).
- **Soft goods:** free assets first (Poly Haven CC0 textures and models, BlenderKit free models), adapted to the item's real shape, colour and size; scripted models with cloth simulation otherwise. Nothing is bought without the user's approval. The item script's docstring names each outside asset, its source and licence. Downloaded asset files go in `assets/` (not tracked: re-download from the docstring).
- **Camper (B22):** one Four Wheel Campers Hawk Flatbed model on the Alublack tray. The camper page gets the full three-quarter render; each factory item (fridge, hob, LPG bottles, tank, Truma heater, cassette toilet, roof solar, awning, thermal pack) is a close crop or cutaway of the same model with the studio lighting. Its own session.
