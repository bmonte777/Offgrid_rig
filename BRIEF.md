# Offgrid Rig — Project Brief

Locked in Task 1 (2026-12-08), revised 2026-12-09 (flatbed camper, see below). Every later task builds on this.

## Goal
Equip a Toyota Tundra as an overland rig that can keep a family self-sufficient for a long time (emergency), and that also works for fun trips and astrophotography.

The catalogue is a **guide to what is available** for a future project, not a build that must fit one truck. The user does not own the truck yet.

## Direction change (2026-12-09)
- **Living space: a pop-up camper on a flatbed tray** (the bed is replaced by an aluminium tray; the camper uses the full truck width). Pop-up only: no hard-side, no slide-in, no topper. Reference: Four Wheel Campers' truck-camper guide (pop-up flatbed about 590-635 kg dry, Hawk / Grandby Flatbed for full-size trucks).
- **Dropped:** the aluminium canopy, the iKamper rooftop tent and the TPV camper trailer, with their accessories (canopy load bars, tent insulation liner, anti-condensation mat). The trailer layout (`carry` field) is gone from the data and scripts.
- **Payload:** 680 kg is no longer a limit. Weights stay on every page for information; the Tundra stays as the illustration vehicle (line drawings, locators).
- **Makers:** EU-sold first; US makers such as Four Wheel Campers are included with converted prices where they lead.
- **Knock-on effects:** the camper brings its own roof (solar), battery space, heater, water tank and kitchen options, so the gear categories must be checked against what the camper includes. Items still describe canopy, tent and trailer positions until their category task rewrites them.

## Deliverable
An A4 PDF laid out like a catalogue: one gear item per page with a **photorealistic** 3D render (no cartoon or AI-looking images) plus text on what it's for. The rig overview pages use the line drawings in `line-drawings/`, edited to show where each piece of gear goes.

## Vehicle
| | |
|---|---|
| Model | Toyota Tundra, 3rd gen (2022+), **TRD Pro** |
| Engine | i-FORCE MAX hybrid (3.4 twin-turbo V6 + motor) |
| Cab / bed | Crew cab, 5.5 ft bed |
| Payload (door sticker) | Under 680 kg: a reference figure only since 2026-12-09, not a limit |
| Use | Dedicated rig: permanent mounts and wiring are fine |
| Truck mods | In scope: flatbed tray (replaces the bed), suspension for the load, tyres, armour, bumpers + winch, lights |
| Origin | Imported (Tundras can be imported into Portugal) |

> **Scope rule (from the user):** the task is to build the rig, and that's it. Leave out road laws, IPO inspections, homologation, registration and other legal or regulatory topics, in research and in the catalogue.

## Mission
| | |
|---|---|
| Crew | 2 adults + kids (3–4 people), no pets |
| Autonomy target | **1–3 months** without resupply |
| Region | Portugal / Europe: 230 V, buy from EU/PT shops |
| Climate | All of them: hot/dry, cold/snow (Serra da Estrela), temperate/mountain, humid/coastal |
| Sleeping | Pop-up camper on a flatbed tray (was: canopy + rooftop tent, dropped 2026-12-09) |
| Budget | Best gear, price no object: one top pick per item |
| Gear owned | None, new build |

## Astrophotography
- Gear owned: camera + lenses (Sony likely: Imaging Edge is installed), a star tracker, a telescope on a GoTo mount
- Control: a **laptop** running NINA / PHD2, so allow for a high overnight power draw (laptop + mount + dew heaters)
- Needs: red-only lighting, a level and stable place to set up, power that lasts the night

## Catalogue format
- English, metric units
- Each gear page: hero render, name/model, what it's for, why this one, **price (EUR)**, **weight and power specs**, **install / mount notes** with a truck locator. No shop links.
- Front matter: cover, how to read, annotated rig overview, weight / power / water / food budgets
- Back matter: packing checklist, maintenance schedule

## Production setup
| Item | Status |
|---|---|
| GPU | NVIDIA RTX 4070 Ti SUPER 16 GB (Cycles OptiX), Ryzen 7 7800X3D, 64 GB RAM |
| 3D | Blender 5.3 (connected via MCP) |
| Assets | Free (Poly Haven, BlenderKit) + paid models (Sketchfab / CGTrader) for soft goods, each purchase approved by the user first |
| Truck 3D model | Not chosen yet (pilot is approved, so this is now open) |
| PDF | HTML/CSS → PDF via headless Chrome, built by `tools/build_pages.py` from the item files |
| Version control | Git repo in this folder |
| Not wanted for now | Playwright/PDF library installs (ask again when the PDF build starts), phone scanning |

## Model / effort
Updated 2026-12-08 to cut usage: see the usage rules in `CLAUDE.md`, which take precedence. In short: Opus 5.5 at `medium` by default and `high` for the pilot page, design system and hard modelling/lookdev; Sonnet 5.5 for subagents and mechanical batch work, one at a time; no Fable.

## Task plan
Renumbered 2026-12-09: the camper comes first because the power, water, kitchen and sleep systems build on it.
1. Brief (done)
2. Vehicle constraints + weight budget + design system + **pilot page** (done 2026-12-09: "Technical datasheet" style, fridge pilot approved; see `catalogue/DESIGN.md`)
3. **Flatbed tray + pop-up camper** (done 2026-12-09: Four Wheel Campers Hawk Flatbed on an Alublack tray; no factory diesel heater, so heater type is open for Task 7): research EU-sold and imported pop-up flatbed campers and trays, pick one of each with runners-up, record what the camper includes (roof solar space, battery bay, heater, tank, kitchen), and redo the truck locator (camper outline and zones in `catalogue/zones.json` and `data/SCHEMA.md`)
4. Power & electrical (done 2026-12-09: hybrid sourcing, FWC factory 500 W roof solar plus an aftermarket Victron stack in the camper's battery bay; 2 x Epoch 300 Ah heated (7.68 kWh), MPPT 100/50, Orion XS 50 A, MultiPlus-II 3 kVA; energy budget built from item `daily_wh` by `tools/energy_budget.py`)
5. Water, hygiene & waste (done 2026-12-09: hybrid like power: the camper's 76 L tank and pump, factory Truma shower inside and out and cassette toilet as the core; 94.5 L standard, 134.5 L dry legs; purify on fill, UV optional; grey water to 2 x 20 L fold-flat containers; aftermarket pump, plumbing add-ons, portable shower and Trelino kept as spares and options)
6. Food, fridge & kitchen (done 2026-12-09: hybrid again: the camper's galley is the core, with the factory fridge upgraded to 85 L, the 2-burner propane hob and 2 x 10 lb bottles; the Primus Tupike cooks outside under the awning from an Alugas 11 kg in a vented under-tray gas box; the Dometic CFX5 75DZ and its slide are now an optional second fridge/freezer in an under-tray box; bulk food in four Zarges boxes under the tray, daily kit in the camper cupboards)
7. Sleep & climate (done 2026-12-09: the camper is the shelter, adults on the cabover queen and kids on the dinette bed; heat from an aftermarket Webasto Air Top Pro 25 diesel heater with its own 10 L tank under the tray, Truma LPG furnace as runner-up; FWC quilted thermal pack and 8 ft factory side awning with light, Alu-Cab 270 as runner-up; bags, liners, fans, white/red strips and a CO alarm per bed refitted to the camper)
8. Recovery & vehicle mods (done 2026-12-09: loaded camper rig estimated at about 4.3 t plus the tray's net change, rear axle about 2.4 t; Dobinsons MRR with a camper-rated rear coil to be chosen with Dobinsons, Air Lift 88383 air helpers now the pick (Pacbrake runner-up), LT 121/118 tyres stay at 285/65 R18 for load and chain fit; winch double-lined for hard pulls; bed and canopy kit moved to the under-tray boxes with a box plan, fuel cans in a vented box ahead of the rear axle, compressor on the house battery, scene lights moved to the camper on house power; duplicate receiver shackle block removed)
9. Comms, navigation, safety, medical & tools (done 2026-12-09: Starlink Mini and the 7-in-1 antenna move to the camper's pop-up roof, pending FWC's approval of mounting points and a roof-lift cable loop, with the router in the battery bay below; CB and ham antennas move to the winch bumper because the cab roof is under the cabover; cab devices charge from the truck's switched 12 V; extinguishers, fire blanket, gas/CO/smoke alarms, the door alarm (now camper-alarm) and the medical kit are placed in the camper; the comms headlamp set is removed as a duplicate of the sleep headlamps; the cab safe becomes a camper safe, an alternative to the vehicle console safe; hand tools stay with recovery from Task 8)
10. Astro (done 2026-12-09: the camper's 7.68 kWh house battery runs the deep-sky rig through a dedicated fused SB50 outlet low on the camper's rear wall, fed from the battery bay (Orion-Tr isolated converter optional), and a 5-6 m lead to the Pegasus powerbox; mini-PC at the mount, laptop at the dinette on its 100 W USB-C point; tripod 3-5 m away with the camper to the north, Polaris clearing the raised roof from 3 m; mount head and counterweights in an under-tray box, optics in soft bags in the camper; River 3 now optional for the tracker rig away from camp; laptop DC charger, red area lights and field table removed as duplicates of camper, sleep and food items)
11. Rig layout drawings + budgets (done 2026-12-09: six front-matter pages built from the data by `tools/build_front.py`: three rig overview pages (outside with zones 1-14 on the traced side view, inside the camper with zones 15-18, and the 78 loose items with where each rides) and three budget pages (weight and cost with the loaded rig at about 4.3 t; power with monthly solar against base and astro day; water and food with days of autonomy per resource); the hand-written power summary was refreshed to the current 1,473 / 1,306 Wh base day)
12. Render batches (done 2026-12-10: all 224 batch renders committed, last batch B22 at `2bbb553`): 224 renders in 22 batches (B01-B22) by shape family, listed in `data/render_plan.json`; 5 items share another item's render (same product) and 7 are not pictured (software, allowances, supermarket consumables). One batch per fresh session, Opus in the main session; soft goods use free assets first; the camper and its 9 factory items come from one model (B22). Rules in `catalogue/DESIGN.md` under "Render batches"; progress from `tools/render_status.py`
13. Final PDF assembly (done 2026-12-10; decisions 2026-12-09: keep all items including the 62 optional ones, about 250 pages; fill the missing prices and weights first, 88 items, with researched figures or marked estimates; cover chosen: the annotated rig drawing (`tools/build_cover.py`, spec in `catalogue/DESIGN.md`); combined PDF built by `tools/build_book.py`; contents, how-to-read, section dividers, packing checklist and maintenance schedule built 2026-12-10 by `tools/build_matter.py` (258 pages); copy pass done 2026-12-10: 66 over-limit pages fitted with `page` copy, checked by `tools/check_copy.py`, long model names shortened with `page.model`, no page overflows; final book 258 pages, 230 with renders and 7 not pictured)
