"""Daily energy budget built from the item files' daily_wh values.

Usage:
  python tools/energy_budget.py           # print the budget
  python tools/energy_budget.py --write   # also store it in data/items/power/_category.json

Every item with power.daily_wh set becomes a row (daily_wh x quantity).
Items in SEASON get summer/winter factors; all others count the same in
both seasons. Loads with no item daily_wh yet (lighting, pump, phones,
laptop, standby, astro night) are ASSUMED rows below: replace them when
those items get a daily_wh. Optional-tier items are listed apart from
the base day. Supply uses the PVGIS table and battery/charger items.
Standard library only. Item format: data/SCHEMA.md.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "data" / "items"
CAT = ROOT / "power" / "_category.json"

# (summer factor, winter factor, basis) for items whose daily_wh is seasonal.
SEASON = {
    "camper-fridge": (1.0, 0.5, "daily_wh is an estimated summer figure; winter about half in a cool camper (assumed)"),
    "fridge-freezer": (1.0, 0.5, "daily_wh is the 32 C ambient figure; winter about half in a cool camper (assumed)"),
    "diesel-air-heater": (0.0, 1.0, "winter only"),
    "heated-blanket": (0.0, 1.0, "winter only"),
    "ventilation-fan": (1.0, 0.0, "summer only"),
}

# Loads with no item daily_wh yet. draw_from = item whose draw_w x quantity sets the watts.
ASSUMED = [
    {"consumer": "Camper LED lighting (factory LEDs + white/red strips)", "summer": 45, "winter": 90,
     "basis": "about 15 W of factory LEDs and strips x 3 h summer, 6 h winter (assumed; factory LED draw not published)"},
    {"consumer": "Water pump (camper factory)", "summer": 20, "winter": 20, "basis": "about 60 W x 20 min with short inside showers (assumed)"},
    {"consumer": "Phones x4, tablets x2, camera batteries", "summer": 160, "winter": 160,
     "basis": "about 160 Wh incl. conversion losses (assumed)"},
    {"consumer": "Laptop (general use)", "summer": 120, "winter": 120,
     "basis": "about 1.5-2 charges of a 60-70 Wh pack (assumed)"},
    {"consumer": "DC standby (MPPTs, shunt, Orion idle)", "summer": 40, "winter": 40,
     "basis": "under 2 W continuous (assumed); the Cerbo has its own row"},
]
ASTRO_W, ASTRO_HOURS = 100, (8, 11)   # laptop + GoTo mount + dew heaters design figure
INDUCTION_WH = 700                    # about 1.2 kW average x 30 min/day incl. inverter loss
DOD = 0.9
DCDC_KWH_PER_H = {"50 A": 0.69, "30 A": 0.41}


def load_items():
    items = {}
    for path in sorted(ROOT.glob("*/*.json")):
        if path.name.startswith("_"):
            continue
        d = json.loads(path.read_text(encoding="utf-8"))
        if d.get("status") != "cut":
            items[d["id"]] = d
    return items


def build(items, cat):
    rows, optional = [], []
    for d in items.values():
        wh = d["pick"]["power"].get("daily_wh")
        if not wh:
            continue
        line = wh * (d.get("quantity") or 1)
        fs, fw, basis = SEASON.get(d["id"], (1.0, 1.0, "same all year"))
        q = d.get("quantity") or 1
        row = {"consumer": f"{d['name']}" + (f" x{q}" if q > 1 else ""),
               "item": f"{d['category']}/{d['id']}", "priority": d["priority"],
               "summer": round(line * fs), "winter": round(line * fw),
               "basis": f"item daily_wh {wh}" + (f" x {q}" if q > 1 else "") + f"; {basis}"}
        (optional if d["priority"] == "optional" else rows).append(row)
    rows.sort(key=lambda r: -max(r["summer"], r["winter"]))
    for a in ASSUMED:
        r = {"consumer": a["consumer"], "item": None, "priority": "assumed", "basis": a["basis"]}
        if "draw_from" in a:
            d = items[a["draw_from"]]
            w = d["pick"]["power"]["draw_w"] * (d.get("quantity") or 1)
            r["summer"], r["winter"] = round(w * a["hours"][0]), round(w * a["hours"][1])
            r["item"] = f"{d['category']}/{d['id']}"
            r["basis"] = f"{w:g} W " + a["basis"]
        else:
            r["summer"], r["winter"] = a["summer"], a["winter"]
        rows.append(r)

    base = {s: sum(r[s] for r in rows) for s in ("summer", "winter")}
    astro = {"summer": ASTRO_W * ASTRO_HOURS[0], "winter": ASTRO_W * ASTRO_HOURS[1]}
    inv = items["inverter-charger"]["pick"]["power"]["draw_w"]

    # Supply
    pv = cat["budgets"]["solar_yield_pvgis_lisbon_kwh_per_kwp_per_day"]
    flat, tilt = pv["flat_horizontal"], pv["tilt_60_south"]
    def watts(i):
        d = items.get(i)
        return 0 if not d else d["pick"]["power"]["output_w"] * (d.get("quantity") or 1)
    roof, port, port2 = watts("roof-solar-panels"), watts("folding-solar-panel"), watts("winter-second-folding-panel")
    est = {
        f"{roof} W roof, flat": {m: round(roof / 1000 * flat[m], 2) for m in ("Jul", "Jan", "Dec")},
        f"{port} W folding panel at 60 degrees": {m: round(port / 1000 * tilt[m], 2) for m in ("Jul", "Jan", "Dec")},
        f"second {port2} W folding panel at 60 degrees": {m: round(port2 / 1000 * tilt[m], 2) for m in ("Jan", "Dec")},
    }
    est["summer total (July, roof + folding panel)"] = round(roof / 1000 * flat["Jul"] + port / 1000 * tilt["Jul"], 2)
    est["december total (roof + folding panel)"] = round(roof / 1000 * flat["Dec"] + port / 1000 * tilt["Dec"], 2)
    est["december total with the second folding panel"] = round(est["december total (roof + folding panel)"] + port2 / 1000 * tilt["Dec"], 2)

    cap = sum((d["pick"]["power"].get("capacity_wh") or 0) * (d.get("quantity") or 1)
              for d in items.values() if d["category"] == "power")
    usable = cap * DOD
    energy = {
        "note": "Wh/day at the battery, built by tools/energy_budget.py from item daily_wh values. "
                "Rows with item null are planning assumptions. Base day = essential + recommended items + assumed rows; "
                "optional items are listed separately.",
        "rows": rows,
        "base_total": base,
        "astro_night": {**astro, "basis": f"{ASTRO_W} W design figure (laptop, GoTo mount, dew heaters; astro category range 450-1,000 Wh per winter night); {ASTRO_HOURS[0]} h summer, {ASTRO_HOURS[1]} h winter"},
        "astro_day_total": {s: base[s] + astro[s] for s in base},
        "optional_rows": optional,
        "optional_induction_cooking": {"summer": INDUCTION_WH, "winter": INDUCTION_WH,
                                       "basis": "about 1.2 kW average x 30 min/day incl. inverter loss (the 3 kVA MultiPlus-II runs the 2 kW hob at full power)"},
        "inverter_left_on_24h_avoid": {"summer": inv * 24, "winter": inv * 24, "basis": f"{inv} W zero-load (3 W in search mode)"},
    }
    battery = {
        "nominal_kwh": round(cap / 1000, 2),
        "usable_kwh_90pct_dod": round(usable / 1000, 2),
        "autonomy_days_no_sun": {
            "base_summer": round(usable / base["summer"], 1), "base_winter": round(usable / base["winter"], 1),
            "astro_day_summer": round(usable / energy["astro_day_total"]["summer"], 1),
            "astro_day_winter": round(usable / energy["astro_day_total"]["winter"], 1),
        },
    }
    return energy, est, battery


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    items = load_items()
    cat = json.loads(CAT.read_text(encoding="utf-8"))
    energy, est, battery = build(items, cat)

    print(f"  {'consumer':46} {'item':32} {'summer':>6} {'winter':>6}")
    for r in energy["rows"]:
        print(f"  {r['consumer'][:46]:46} {(r['item'] or 'assumed')[:32]:32} {r['summer']:6} {r['winter']:6}")
    b, s, ad = energy["base_total"], energy["astro_night"], energy["astro_day_total"]
    print(f"  {'BASE DAY':79} {b['summer']:6} {b['winter']:6}")
    print(f"  {'+ astro night':79} {s['summer']:6} {s['winter']:6}")
    print(f"  {'= ASTRO DAY':79} {ad['summer']:6} {ad['winter']:6}")
    print("  Optional (not in the base day):")
    for r in energy["optional_rows"]:
        print(f"    {r['consumer'][:44]:44} {r['item'][:32]:32} {r['summer']:6} {r['winter']:6}")
    for k in ("optional_induction_cooking", "inverter_left_on_24h_avoid"):
        print(f"    {k:76} {energy[k]['summer']:6} {energy[k]['winter']:6}")
    print("\n  Solar estimates (kWh/day, Lisbon PVGIS, before derate):")
    for k, v in est.items():
        print(f"    {k}: {v}")
    print(f"\n  Battery: {battery}")

    if a.write:
        bud = cat["budgets"]
        bud["energy_budget_wh_per_day"] = energy
        bud["solar_yield_pvgis_lisbon_kwh_per_kwp_per_day"]["rig_estimates_kwh_per_day"] = est
        bud["battery_capacity"] = battery
        with open(CAT, "w", encoding="utf-8", newline="\r\n") as f:
            f.write(json.dumps(cat, indent=2, ensure_ascii=False) + "\n")
        print(f"\n  written to {CAT.relative_to(ROOT.parent.parent)}")


if __name__ == "__main__":
    main()
