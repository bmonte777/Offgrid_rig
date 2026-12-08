"""Whole-rig weight, power and cost budgets from the item data files.

Usage:
  python tools/budget.py [--days N] [--occupants KG] [--water-l L] [--fuel-l L]
                         [--consumables truck|trailer] [--tongue-pct P]
                         [--trailer-tare KG] [--include-cut] [--section NAME ...]

Defaults come from data/plan.json (the user's load-out decisions).

Sections: weight, payload, power, cost, gaps (default: all).
Standard library only. Item format: data/SCHEMA.md.

Rules
- Items with "status": "cut" are left out unless --include-cut is given.
- Vehicle mods: specs.net_weight_change_kg is the LINE total (it already
  covers quantity, e.g. driving-lights 2 x 2.5 kg = 5.0) and replaces
  weight_kg * quantity, because those parts replace stock ones.
- The food items already hold 30 days of food (staples + reserve) and
  30 days of LPG (6 x 1 kg). Other trip lengths add or remove the
  difference, scaled linearly.
- Items with "carry": "trailer" go on the trailer in layout B; the
  camper-trailer item's own weight is the trailer tare.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "data" / "items"
PLAN = ROOT.parent / "plan.json"
TIERS = ["essential", "recommended", "optional"]
TIER_LABELS = ["essential only", "essential + recommended", "all tiers"]
TRAILER_ID = "camper-trailer"   # its weight is the trailer tare

# Planning figures taken from the _category.json budgets (cited per line).
# Defaults below are overridden by data/plan.json, then by command-line flags.
OCCUPANTS_KG = 230      # sleep budgets.roof_load.static_load_sleeping_kg.people_about (4 people)
WATER_L = 60.5          # water budgets.carried_volume_options.standard (42 L tank + 18.5 L jerrycan)
WATER_L_DRY = 100.5     # water budgets: dry_leg_mode
FOOD_KG_PER_DAY = 67 / 30   # food budgets.food_packed_kg_and_litres.four_people (67/134/200 kg at 30/60/90 d)
LPG_KG_PER_DAY = 0.2        # food budgets.lpg_kg: 200 g/day for four (6/12/18 kg at 30/60/90 d)
FOOD_IN_ITEMS_KG = 67   # food-staples-30-day 60.3 + food-rations-reserve-30-day 6.7
LPG_IN_ITEMS_KG = 6     # lpg-gas-30-day 6 x 1 kg
FUEL_L = 40             # 2 x 20 L jerrycans (vehicle budgets)
PETROL_KG_PER_L = 0.745  # vehicle budgets: 41.74 kg full - 11.94 kg empty = 29.8 kg for 40 L


def load(include_cut=False):
    items, cats = [], {}
    for folder in sorted(p for p in ROOT.iterdir() if p.is_dir()):
        cf = folder / "_category.json"
        if cf.exists():
            cats[folder.name] = json.loads(cf.read_text(encoding="utf-8"))
        for path in sorted(folder.glob("*.json")):
            if path.name.startswith("_"):
                continue
            d = json.loads(path.read_text(encoding="utf-8"))
            if d.get("status") == "cut" and not include_cut:
                continue
            items.append(d)
    return items, cats


def line_weight(d):
    """Weight this line adds to the truck, or None if unknown."""
    pick = d.get("pick") or {}
    net = (pick.get("specs") or {}).get("net_weight_change_kg")
    if net is not None:
        return float(net)
    w = pick.get("weight_kg")
    return None if w is None else w * (d.get("quantity") or 1)


def line_price(d):
    p = (d.get("pick") or {}).get("price_eur")
    return None if p is None else p * (d.get("quantity") or 1)


def rule(title):
    print(f"\n{'=' * 4} {title} {'=' * max(4, 66 - len(title))}")


def weight_section(items):
    rule("WEIGHT by category and tier (kg, known weights; n? = lines with no weight)")
    tab = defaultdict(lambda: defaultdict(float))
    unknown = defaultdict(int)
    for d in items:
        w = line_weight(d)
        if w is None:
            unknown[d["category"]] += 1
        else:
            tab[d["category"]][d["priority"]] += w
    print(f"{'category':10} {'essential':>10} {'recommend':>10} {'optional':>10} {'total':>9} {'n?':>4}")
    tot = defaultdict(float)
    for c in sorted(tab.keys() | unknown.keys()):
        row = [tab[c][t] for t in TIERS]
        for t, v in zip(TIERS, row):
            tot[t] += v
        print(f"{c:10} " + " ".join(f"{v:10.1f}" for v in row) + f" {sum(row):9.1f} {unknown[c]:4}")
    print(f"{'TOTAL':10} " + " ".join(f"{tot[t]:10.1f}" for t in TIERS)
          + f" {sum(tot.values()):9.1f} {sum(unknown.values()):4}")
    return tot


def payload_section(items, cats, args, tot):
    v = cats.get("vehicle", {}).get("budgets", {}).get("truck_baseline", {})
    payload = v.get("planning_payload_kg", 615)
    days = args.days
    food_extra = FOOD_KG_PER_DAY * days - FOOD_IN_ITEMS_KG
    lpg_extra = LPG_KG_PER_DAY * days - LPG_IN_ITEMS_KG
    cons_where = args.consumables
    consumables = [
        (f"Water carried ({args.water_l:g} L at 1 kg/L)", args.water_l),
        (f"Fuel in jerrycans ({args.fuel_l:g} L petrol)", args.fuel_l * PETROL_KG_PER_L),
        (f"Food: {days} days vs 30 in items", food_extra),
        (f"LPG: {days} days vs 30 in items", lpg_extra),
    ]
    cons_kg = sum(kg for _, kg in consumables)
    rule(f"PAYLOAD: {days}-day load-out vs planning payload {payload} kg")
    print(f"  {'Occupants (2 adults + 2 kids), truck':48} {args.occupants:7.1f}")
    for label, kg in consumables:
        print(f"  {label + ', ' + cons_where:48} {kg:+7.1f}")

    # Gear by tier and vehicle; the trailer item itself is tare, not cargo.
    gear = {c: defaultdict(float) for c in ("truck", "trailer")}
    tare = None
    for d in items:
        w = line_weight(d)
        if d["id"] == TRAILER_ID:
            tare = w
            continue
        gear[d.get("carry", "truck")][d["priority"]] += w or 0
    if tare is None:
        tare = args.trailer_tare
    pct = args.tongue_pct / 100

    print("\n  A. Everything on the truck (no trailer)")
    print(f"  {'Gear tiers included':30} {'gear':>7} {'+ load':>8} {'margin':>8}")
    run = 0.0
    for t, label in zip(TIERS, TIER_LABELS):
        run += tot[t]
        total = run + args.occupants + cons_kg
        print(f"  {label:30} {run:7.1f} {total:8.1f} {payload - total:+8.1f}")

    print(f"\n  B. Camper-trailer layout (items with carry='trailer'; tongue {args.tongue_pct:g} % of trailer gross)")
    print(f"  {'Gear tiers included':30} {'truck':>7} {'trailer':>8} {'tongue':>7} {'max gross':>9} "
          f"{'max tare':>8}" + (f" {'margin':>7}" if tare is not None else ""))
    rt = rl = 0.0
    for t, label in zip(TIERS, TIER_LABELS):
        rt += gear["truck"][t]
        rl += gear["trailer"][t]
        truck = rt + args.occupants + (cons_kg if cons_where == "truck" else 0)
        cargo = rl + (cons_kg if cons_where == "trailer" else 0)
        room = payload - truck
        line = (f"  {label:30} {truck:7.1f} {cargo:8.1f} {room:7.1f} {room / pct:9.0f} "
                f"{room / pct - cargo:8.0f}")
        if tare is not None:
            line += f" {room - pct * (cargo + tare):+7.1f}"
        print(line)
    print("  truck = truck gear + occupants (+ consumables if carried on the truck); trailer = cargo")
    print("  tongue = payload left for tongue weight; max gross/tare = what the trailer may weigh to fit")
    print(f"  Trailer tare: {'unknown (no trailer picked yet)' if tare is None else f'{tare:.0f} kg'}")
    print("  (gear excludes lines with unknown weight; see GAPS)")
    print(f"\n  Days of water at {args.water_l:g} L: lean 20 L/day = {args.water_l / 20:.1f} d, "
          f"Sphere minimum 30 L/day = {args.water_l / 30:.1f} d")


def power_section(items, cats):
    pb = cats.get("power", {}).get("budgets", {}).get("energy_budget_wh_per_day", {})
    rule("POWER daily energy budget (Wh/day at the battery, power category rows)")
    print(f"  {'consumer':52} {'summer':>7} {'winter':>7}")
    for r in pb.get("rows", []):
        print(f"  {r['consumer'][:52]:52} {r['summer']:7} {r['winter']:7}")
    base = pb.get("base_total", {})
    astro = pb.get("astro_night", {})
    ind = pb.get("optional_induction_cooking", {})
    print(f"  {'BASE DAY':52} {base.get('summer', 0):7} {base.get('winter', 0):7}")
    print(f"  {'+ astro night (100 W design, power budget)':52} {astro.get('summer', 0):7} {astro.get('winter', 0):7}")
    print(f"  {'= ASTRO DAY':52} {base.get('summer', 0) + astro.get('summer', 0):7} "
          f"{base.get('winter', 0) + astro.get('winter', 0):7}")
    print(f"  {'+ optional induction cooking':52} {ind.get('summer', 0):7} {ind.get('winter', 0):7}")
    ab = cats.get("astro", {}).get("budgets", {}).get("energy_wh_10h_winter_night", {})
    if ab.get("overall_planning_range"):
        print(f"  Astro category planning range: {ab['overall_planning_range']}")
    cap = sum((d["pick"]["power"].get("capacity_wh") or 0) * d["quantity"]
              for d in items if d["category"] == "power")
    print(f"\n  Storage (power items): {cap:.0f} Wh nominal, {cap * 0.9:.0f} Wh usable at 90 % DoD")
    se = cats.get("power", {}).get("budgets", {}).get("solar_yield_pvgis_lisbon_kwh_per_kwp_per_day", {})
    est = se.get("rig_estimates_kwh_per_day", {})
    if est:
        print(f"  Solar (Lisbon PVGIS): summer total {est.get('summer total with portable out')} kWh/day; "
              f"December {est.get('december total (380 W flat + 220 W portable)')} kWh/day")
    # Item-level cross-check: daily_wh fields set on items.
    rows = [(d["category"], d["id"], d["pick"]["power"]["daily_wh"] * d["quantity"])
            for d in items if d["pick"]["power"].get("daily_wh")]
    print(f"\n  Item daily_wh cross-check ({len(rows)} items, may overlap the rows above):")
    for c, i, wh in sorted(rows, key=lambda r: -r[2]):
        print(f"    {c:9} {i:28} {wh:6.0f}")
    print(f"    {'sum':38} {sum(r[2] for r in rows):6.0f}")


def cost_section(items):
    rule("COST by price basis (EUR, quantity applied; shipping/import excluded)")
    tab = defaultdict(lambda: defaultdict(float))
    count = defaultdict(int)
    for d in items:
        p = line_price(d)
        if p is None:
            continue
        b = d["pick"].get("price_basis") or "unstated"
        tab[b][d["priority"]] += p
        count[b] += 1
    print(f"  {'basis':14} {'n':>4} {'essential':>11} {'recommend':>11} {'optional':>11} {'total':>11}")
    grand = defaultdict(float)
    for b in sorted(tab):
        row = [tab[b][t] for t in TIERS]
        for t, v in zip(TIERS, row):
            grand[t] += v
        print(f"  {b:14} {count[b]:4} " + " ".join(f"{v:11,.0f}" for v in row) + f" {sum(row):11,.0f}")
    print(f"  {'ALL (mixed)':14} {sum(count.values()):4} " + " ".join(f"{grand[t]:11,.0f}" for t in TIERS)
          + f" {sum(grand.values()):11,.0f}")
    exv = sum(tab["ex_vat"].values())
    conv = sum(sum(tab[b].values()) for b in tab if b.startswith("converted"))
    print(f"  Indicative incl. VAT: ex_vat x 1.23 = {exv * 1.23:,.0f}; converted lines x 1.23 "
          f"(import VAT, before duty/shipping) = {conv * 1.23:,.0f}")


def gaps_section(items):
    rule("GAPS")
    now = [d for d in items if line_weight(d) is None]
    nop = [d for d in items if line_price(d) is None]
    for title, lst in (("No weight", now), ("No price", nop)):
        print(f"  {title} ({len(lst)}):")
        by = defaultdict(list)
        for d in lst:
            by[d["category"]].append(f"{d['id']}[{d['priority'][:3]}]")
        for c in sorted(by):
            print(f"    {c:9} " + ", ".join(by[c]))


def main():
    plan = json.loads(PLAN.read_text(encoding="utf-8")) if PLAN.exists() else {}
    trailer = plan.get("trailer") or {}
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--days", type=int, default=plan.get("food_days", 30))
    ap.add_argument("--occupants", type=float, default=plan.get("occupants_kg", OCCUPANTS_KG))
    ap.add_argument("--water-l", type=float, default=plan.get("water_l", WATER_L))
    ap.add_argument("--fuel-l", type=float, default=plan.get("fuel_l", FUEL_L))
    ap.add_argument("--consumables", choices=["truck", "trailer"],
                    default=plan.get("consumables_carry", "truck"),
                    help="which vehicle carries water, fuel and food")
    ap.add_argument("--tongue-pct", type=float, default=trailer.get("tongue_pct", 10))
    ap.add_argument("--trailer-tare", type=float, default=trailer.get("tare_kg"))
    ap.add_argument("--include-cut", action="store_true")
    ap.add_argument("--section", nargs="*", default=["weight", "payload", "power", "cost", "gaps"])
    args = ap.parse_args()
    items, cats = load(args.include_cut)
    status = defaultdict(int)
    for d in items:
        status[d.get("status", "candidate")] += 1
    print(f"{len(items)} items loaded ({', '.join(f'{k} {v}' for k, v in sorted(status.items()))})")
    tot = weight_section(items) if "weight" in args.section or "payload" in args.section else None
    if "payload" in args.section:
        payload_section(items, cats, args, tot)
    if "power" in args.section:
        power_section(items, cats)
    if "cost" in args.section:
        cost_section(items)
    if "gaps" in args.section:
        gaps_section(items)


if __name__ == "__main__":
    main()
