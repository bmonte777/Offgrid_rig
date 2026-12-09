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

## Hero renders
- File: `renders/<item-id>.jpg`, 2200 × 1324 px (186 × 112 mm at 300 dpi), sRGB, JPEG quality 92.
- Blender 5.3, Cycles (OptiX), AgX view transform, one `.blend` per item in `blender/` (shared studio in `blender/studio.blend`).
- Studio: seamless light-grey sweep, large soft key from upper left, fill from the right, rim from behind; soft contact shadow. Same camera height and lighting for every item; only the framing distance changes.
- Camera: three-quarter front view, about 20° above, long lens (about 85 mm equivalent) so shapes are not distorted; the object fills about 70 % of the frame width, centred, with room under it for the caption.
- Photoreal only: real materials (textured plastics, brushed or anodised metal, rubber), bevelled edges, no cartoon or plastic-toy look. Thumbnails while iterating; full size for finals only.
