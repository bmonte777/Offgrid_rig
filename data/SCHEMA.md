# Item data files

There is one JSON file per gear item: `data/items/<category>/<item-id>.json`. These files are the source of truth for the catalogue pages and the weight, power and cost budgets. Use JSON (UTF-8, 2-space indent) because the build uses the Python standard library only.

Category ids are `power`, `water`, `food`, `sleep`, `vehicle`, `recovery`, `comms` and `astro`.

Each category folder also holds `_category.json`, described at the end of this file.

## Item file

```json
{
  "id": "house-battery",
  "category": "power",
  "subcategory": "Storage",
  "name": "House battery",
  "quantity": 1,
  "priority": "essential",
  "purpose": "What it is for, 1-3 sentences, catalogue voice.",
  "why_this_one": "Why this pick over the alternatives, 1-3 sentences.",
  "pick": {
    "make": "Epoch",
    "model": "12V 300Ah Essential (self-heating)",
    "part_number": null,
    "price_eur": 1166.95,
    "price_basis": "incl_vat",
    "price_source": "Epoch EU store, Dec 2026",
    "weight_kg": 26.3,
    "dimensions_mm": "520 x 269 x 220",
    "power": {
      "voltage_v": 12.8,
      "capacity_wh": 3840,
      "output_w": null,
      "draw_w": null,
      "daily_wh": null
    },
    "specs": { "bms_a": 200 },
    "eu_availability": "Epoch EU web store; shipping origin not stated"
  },
  "location": {
    "zone": "bed_front",
    "notes": "Low and forward in the canopy; not under the rear seat (hybrid battery there)."
  },
  "install_notes": "Mounting, wiring, fusing, anything the installer must know.",
  "runner_up": {
    "make": "Victron",
    "model": "Lithium SuperPack NG 12.8V/200Ah x2",
    "price_eur": 2496,
    "weight_kg": 41,
    "why": "One line: when you would choose it instead."
  },
  "confidence": "sourced",
  "gaps": ["What is still unknown or unverified about this item."],
  "sources": ["Short source names or URLs, as given in the notes."]
}
```

## Field rules

- **Unknown values:** use `null`, never a guess. If an estimate is needed, put it in the field and set `confidence` to `"estimate"`, or say which fields are estimates in `gaps`.
- **`priority`:** `"essential"`, `"recommended"` or `"optional"`. This drives payload trade-offs.
- **`price_basis`:** `"incl_vat"`, `"ex_vat"`, or `"converted_usd"` / `"converted_gbp"` (shipping and import not included). Price is per unit.
- **`weight_kg`:** per unit. Totals are `weight_kg * quantity`. For items that replace a stock part (vehicle mods), add `"specs": {"net_weight_change_kg": ...}`.
- **`power`:** keep every key and set the ones that don't apply to `null`.
  - `draw_w`: typical draw while running.
  - `daily_wh`: the item's line in the energy budget.
  - `capacity_wh`: storage.
  - `output_w`: chargers, panels and inverters.
- **`confidence`:**
  - `"sourced"`: price and weight come from cited pages.
  - `"partly_sourced"`: some key figures are from search snippets or are missing.
  - `"estimate"`: mostly background knowledge or calculation.
- **`location.zone`:** use one of the zones below; put detail in `notes`. This becomes the truck locator on the page.

## Location zones

| Zone | Where |
|---|---|
| `engine_bay` | Under the bonnet |
| `front_bumper` | Bumper, winch, front recovery points |
| `roofline_front` | Cab roof or windscreen-line lights and antennas |
| `cab_front` | Dash, centre console, front footwells |
| `cab_rear` | Rear seats and floor. The hybrid battery is under the rear seat, so the space below it is not usable. |
| `underbody` | Skid plates, sliders, spare wheel |
| `bed_front` | Bed floor, front half, inside the canopy |
| `bed_rear` | Bed floor, rear half, drawers and slides, inside the canopy |
| `canopy_wall_left` | Left canopy wall, inside or outside |
| `canopy_wall_right` | Right canopy wall, inside or outside |
| `canopy_roof` | On the canopy roof: rack, solar, tent base |
| `rooftop_tent` | Inside the tent |
| `awning_side` | Under or around the awning |
| `tailgate` | Tailgate and rear opening |
| `rear_hitch` | Receiver and rear bumper |
| `carried` | Portable kit stowed wherever there is space; say where in `notes` |

## `_category.json`

```json
{
  "category": "power",
  "title": "Power & electrical",
  "summary": "3-5 sentences: the system concept and the key decisions.",
  "budgets": { "free-form": "category-level numbers, e.g. energy budget rows, water litres/day, food kg per 30/60/90 days" },
  "key_findings": ["Facts that shape the build (e.g. hybrid 12 V converter limit)."],
  "open_questions": ["Decisions for the user or gaps that block a pick."],
  "excluded": ["Options considered and rejected, one line each with the reason."]
}
```
