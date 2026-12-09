# Offgrid Rig — Project Brief

Locked in Task 1 (2026-12-08). Every later task builds on this.

## Goal
Equip a Toyota Tundra as an overland rig that can keep a family self-sufficient for a long time (emergency), and that also works for fun trips and astrophotography.

## Deliverable
An A4 PDF laid out like a catalogue: one gear item per page with a **photorealistic** 3D render (no cartoon or AI-looking images) plus text on what it's for. The rig overview pages use the line drawings in `line-drawings/`, edited to show where each piece of gear goes.

## Vehicle
| | |
|---|---|
| Model | Toyota Tundra, 3rd gen (2022+), **TRD Pro** |
| Engine | i-FORCE MAX hybrid (3.4 twin-turbo V6 + motor) |
| Cab / bed | Crew cab, 5.5 ft bed |
| Payload (door sticker) | **Under 680 kg**, the main limit on the whole build |
| Use | Dedicated rig: permanent mounts and wiring are fine |
| Truck mods | In scope: suspension for the load, tyres, armour, bumpers + winch, lights |
| Origin | Imported (Tundras can be imported into Portugal) |

> **Scope rule (from the user):** the task is to build the rig, and that's it. Leave out road laws, IPO inspections, homologation, registration and other legal or regulatory topics, in research and in the catalogue.

## Mission
| | |
|---|---|
| Crew | 2 adults + kids (3–4 people), no pets |
| Autonomy target | **1–3 months** without resupply |
| Region | Portugal / Europe: 230 V, buy from EU/PT shops |
| Climate | All of them: hot/dry, cold/snow (Serra da Estrela), temperate/mountain, humid/coastal |
| Sleeping | Aluminium bed canopy + 3–4 person rooftop tent on top |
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
1. Brief (done)
2. Vehicle constraints + weight budget + design system + **pilot page** (done 2026-12-09: "Technical datasheet" style, fridge pilot approved; see `catalogue/DESIGN.md`)
3. Power & electrical
4. Water, hygiene & waste
5. Food, fridge & kitchen
6. Sleep, shelter & climate
7. Recovery & vehicle mods
8. Comms, navigation, safety, medical & tools
9. Astro
10. Rig layout drawings + budgets
11. Render batches
12. Final PDF assembly

## Open risk to settle in Task 2
- **Payload vs. family and 1–3 months:** canopy + RTT + drawers + water + fuel + 4 people quickly approaches 680 kg. Treat this as an engineering limit: a strict weight budget, plus suspension that handles the load.
