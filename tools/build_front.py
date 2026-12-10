"""Build the catalogue front matter: rig overview drawings and the budget pages.

  python tools/build_front.py                      # all pages -> build/pages/<page>.html
  python tools/build_front.py budget-power --pdf --png

Pages
  overview-outside   side view: truck, tray, boxes, camper outside; every item by zone
  overview-camper    camper close-up: cabover, dinette half, galley half
  overview-carried   kit stowed loose, by category, with where each item rides
  budget-weight      weight and cost by category and tier; the loaded rig on the road
  budget-power       daily energy budget, monthly solar vs demand, battery autonomy
  budget-water-food  autonomy at a glance; water, grey water, food and gas tables

Everything is computed from data/items, data/plan.json and the category budgets,
reusing tools/budget.py (weights, prices, load-out) and tools/energy_budget.py
(energy rows, solar, battery). Geometry: catalogue/zones.json ("overview").
Design system: catalogue/DESIGN.md. Standard library only.
"""
import argparse
import json
import math
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import budget as bg            # noqa: E402
import build_pages as bp       # noqa: E402
import energy_budget as eb     # noqa: E402

ROOT = bp.ROOT
E = bp.E
TIERS = bg.TIERS
TIER_FILL = {"essential": "#e8590c", "recommended": "#f3a77d", "optional": "#c9ccd0"}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
SUMMER_MONTHS = {"Apr", "May", "Jun", "Jul", "Aug", "Sep"}   # months that use the summer energy row
DERATE = 0.25                  # power budgets: 20-30 % for dirt, shading, parking orientation
CAMPER_ID = "popup-flatbed-camper"

# Planning figures not held in item fields (each cited to its category budget).
WATER_DAY_L = [("Lean, wash at the source", 20), ("Sphere survival minimum", 30),
               ("Comfortable, short showers", 40), ("Sphere standard", 60)]   # water litres_per_day_family_4
WATER_DRUNK_L = 12             # water grey_water: 4 people x 3 L drunk or absorbed in food
GREY_L = 40                    # water grey_water: 2 x 20 L fold-flat containers
CASSETTE_DAYS = (2, 3)         # water black_water: about 2-3 days for four (estimate)
FOOD_L_PER_DAY = 110 / 30      # food food_packed_kg_and_litres: 67 kg, about 110 L per 30 days for four
FOOD_3P_KG_PER_DAY = 54 / 30   # three people: 54 kg per 30 days
KCAL_FAMILY = 8100             # food kcal_per_family_per_day (2 adults, kids 7 and 10)
LPG_CARRIED_KG = 9 + 11.4      # food lpg_kg.carried: 2 x 10 lb camper bottles + Alugas 11 kg fill
HEATER_TANK_L = 10             # sleep/diesel-air-heater: own 10 L tank
HEATER_L_NIGHT = (1.0, 1.5)    # sleep/diesel-air-heater specs.fuel_per_8h_night_l: about 1-1.5 realistic at -10 C
TRUCK_ON_ROAD_KG = 2820        # vehicle truck_baseline scale tickets: 2,803-2,835 kg empty with a full tank
SHORT_CAT = {"camper": "Pop-up camper, dry", "power": "Power & electrical", "water": "Water, hygiene & waste",
             "food": "Food, fridge & kitchen", "sleep": "Sleep & climate, ex camper", "vehicle": "Vehicle modifications",
             "recovery": "Recovery, tools & spares", "comms": "Comms, safety & medical", "astro": "Astrophotography"}
FOOD_ITEM_IDS = {"food-staples-30-day", "food-rations-reserve-30-day", "lpg-gas-30-day"}


# ---- shared bits -------------------------------------------------------------
def short(name):
    """Item name without bracketed make/model detail; short plain notes such as "(adult)" stay."""
    keep = lambda m: m[0] if (len(m[1]) <= 24 and not re.search(r"[A-Z0-9]", m[1])) else ""
    return re.sub(r"\s*\(([^)]*)\)?", keep, name).strip(" ,")


def fmt(v, d=0):
    return f"{v:,.{d}f}"


def page(pid, code, section, title, sub, body, css, foot_note):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>{E(code)} {E(title)}</title><style>{css}</style></head><body>
<article class="page">
  <header class="head"><span><span class="code">{code}</span>{E(section)}</span><span class="tags"></span></header>
  <div class="fm-title"><h1>{E(title)}</h1><div class="sub">{sub}</div></div>
  <div class="fm-body">{body}</div>
  <footer class="foot"><span>{E(foot_note)}</span><span class="mono">{pid}</span></footer>
</article></body></html>"""


def kpis(rows):
    """rows: (label, value, unit, note, accent)."""
    return '<div class="kpis">' + "".join(
        f'<div class="kpi{" acc" if a else ""}"><div class="l">{E(l)}</div>'
        f'<div class="v">{v}<small>{E(u)}</small></div><div class="n">{n}</div></div>'
        for l, v, u, n, a in rows) + "</div>"


def table(head, rows, cls=""):
    """rows: list of (cells, row_class). First column is text, the rest figures."""
    th = "".join(f"<th>{h}</th>" for h in head)
    tr = "".join(f'<tr class="{rc}">' + "".join(f"<td>{c}</td>" for c in cells) + "</tr>" for cells, rc in rows)
    return f'<table class="data {cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'


def sec(title, inner):
    return f'<div class="fm-sec"><h2>{title}</h2>{inner}</div>'


def svg(w, h, inner):
    return f'<div class="chart"><svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">{inner}</svg></div>'


def nice_step(top, n=5):
    raw = top / n
    mag = 10 ** math.floor(math.log10(raw))
    return next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)


# ---- rig overview pages ----------------------------------------------------------
def zone_items(items, codes):
    by = defaultdict(list)
    for d in items.values():
        by[d["location"]["zone"]].append(d)
    for z in by:
        by[z].sort(key=lambda d: codes[d["id"]])
    return by


def drawing(cfg, zones, numbers, fill, far):
    ov = zones["overview"]
    s = bp.side_drawing(cfg["viewBox"], stroke_mult=2.0 if cfg["viewBox"][2] > 1000 else 1.5, label="Rig overview")
    g = zones["ghosts"]
    # The camper, tray and boxes are the rig on these pages: drawn opaque over the traced truck,
    # so the stock bed (which the tray replaces) disappears under them.
    sw = 2.6 if cfg["viewBox"][2] > 1000 else 2.0
    shapes = bp.ghost_shapes({"camper": g["camper"]}, f'fill="#ffffff" stroke="#16181a" stroke-width="{sw}"')
    shapes += bp.ghost_shapes({k: g[k] for k in ("tray", "tray_boxes")}, f'fill="#ffffff" stroke="#16181a" stroke-width="{sw * .85:.2f}"')
    for zid in fill:
        x, y, w, h = zones["zones"][zid]["rect"]
        shapes += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#e8590c" fill-opacity=".13" '
                   f'stroke="#e8590c" stroke-width="2" stroke-dasharray="6 4"/>')
    r = 15 if cfg["viewBox"][2] > 1000 else 10.5
    marks = ""
    for zid, n in numbers.items():
        if zid not in ov["markers"]:
            continue
        x, y = ov["markers"][zid]
        hollow = zid in far
        marks += (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{"#fff" if hollow else "#e8590c"}" stroke="#e8590c" stroke-width="{r * .18:.1f}"/>'
                  f'<text x="{x}" y="{y + r * .38:.1f}" text-anchor="middle" font-family="Bahnschrift" font-weight="700" '
                  f'font-size="{r * 1.08:.1f}" fill="{"#e8590c" if hollow else "#fff"}">{n}</text>')
    return s.replace("</svg>", shapes + marks + "</svg>")


def zone_card(n, label, ds, codes, far=False, notes=False):
    """A numbered zone (n) or an unnumbered group (n=None) with its items; notes adds each item's location note."""
    cnt = defaultdict(int)
    for d in ds:
        cnt[d["priority"]] += 1
    ct = " · ".join(f"{cnt[t]} {t[:3]}" for t in TIERS if cnt[t])
    lis = "".join(f'<li><span class="t {d["priority"]}"></span><span class="c">{codes[d["id"]]}</span>'
                  f'<span>{E(short(d["name"]))}'
                  + (f'<small>{E(d["location"]["notes"])}</small>' if notes and d["location"].get("notes") else "")
                  + '</span></li>' for d in ds)
    mk = f'<span class="mk{" far" if far else ""}">{n}</span>' if n else ""
    cls = "zc long" if len(ds) > 14 else "zc"
    return f'<div class="{cls}"><div class="zh">{mk}<b>{E(label)}</b><span class="ct">{ct}</span></div><ul>{lis}</ul></div>'


def tier_key():
    return ('<span class="key"><span class="t essential"></span>essential</span>'
            '<span class="key"><span class="t recommended"></span>recommended</span>'
            '<span class="key"><span class="t optional"></span>optional</span>')


def overview_pages(items, codes, zones, css, foot):
    ov = zones["overview"]
    by = zone_items(items, codes)
    out, n0 = {}, 0
    for pid, cfg in ov["pages"].items():
        numbers = {zid: n0 + i + 1 for i, zid in enumerate(cfg["zones"])}
        n0 += len(cfg["zones"])
        far = set(ov["far_side"])
        listed = sum(len(by[z]) for z in cfg["zones"])
        cap = ('<span class="key"><span class="mk">1</span>zone, near (left) side</span>'
               '<span class="key"><span class="mk far">1</span>far (right) side: entry door and awning</span>' + tier_key()
               + '<span>Codes match the gear pages.</span>')
        if cfg.get("viewBox"):
            svg_s = drawing(cfg, zones, numbers, cfg.get("fill", []), far)
            cards = "".join(zone_card(numbers[z], zones["zones"][z]["label"], by[z], codes, z in far) for z in cfg["zones"])
            body = f'<div class="draw">{svg_s}<div class="cap">{cap}</div></div><div class="zones">{cards}</div>'
        else:   # loose kit: no drawing, grouped by category, with where each item is stowed
            z = cfg["zones"][0]
            groups = defaultdict(list)
            for d in by[z]:
                groups[d["category"]].append(d)
            cards = "".join(zone_card(None, bp.category_title(c), groups[c], codes, notes=True)
                            for c in bp.CATEGORIES if groups[c])
            body = (f'<div class="draw" style="background:none;padding:0"><div class="cap" style="margin:0">'
                    f'<span class="key"><span class="mk none">{numbers[z]}</span>{E(zones["zones"][z]["label"])}: no marker on the drawings</span>'
                    f'{tier_key()}<span>Codes match the gear pages.</span></div></div>'
                    f'<div class="zones notes">{cards}</div>')
        title, code = cfg["title"], cfg["code"]
        sub = cfg["sub"].format(listed=listed, total=len(items))
        out[pid] = page(pid, code, "Rig overview", title, E(sub), body, css, foot)
    return out


# ---- weight and cost ----------------------------------------------------------
def weight_data(items):
    rows = defaultdict(lambda: defaultdict(float))
    cost = defaultdict(lambda: defaultdict(float))
    unknown = defaultdict(int)
    for d in items.values():
        key = "camper" if d["id"] == CAMPER_ID else d["category"]
        w = bg.line_weight(d)
        if w is None:
            unknown[key] += 1
        else:
            rows[key][d["priority"]] += w
        p = bg.line_price(d)
        if p is not None:
            cost[key][d["priority"]] += p
    return rows, cost, unknown


def load_out(items, plan):
    """The 14-day (plan) essential + recommended load-out, as stacked segments in kg."""
    er = [d for d in items.values() if d["priority"] in ("essential", "recommended")]
    camper = bg.line_weight(items[CAMPER_ID])
    food_items = sum(bg.line_weight(d) or 0 for d in er if d["id"] in FOOD_ITEM_IDS)
    gear = sum(bg.line_weight(d) or 0 for d in er) - camper - food_items
    days = plan["food_days"]
    segs = [("Truck, full tank", TRUCK_ON_ROAD_KG), ("Camper", camper), ("Gear, essential + recommended", gear),
            ("Crew", plan["occupants_kg"]), (f"Water {plan['water_l']:g} L", plan["water_l"]),
            (f"Petrol {plan['fuel_l']:g} L in cans", plan["fuel_l"] * bg.PETROL_KG_PER_L),
            (f"Food and gas, {days} days", bg.FOOD_KG_PER_DAY * days + bg.LPG_KG_PER_DAY * days)]
    return segs


def weight_chart(rows, order, labels):
    w, lab, top = 186, 40, max(sum(rows[k].values()) for k in order)
    step = nice_step(top, 6)
    top = step * math.ceil(top / step)
    bh, gap = 3.3, 1.3
    h = 5 + len(order) * (bh + gap)
    sx = (w - lab - 14) / top
    out = ""
    for i in range(int(top / step) + 1):
        x = lab + i * step * sx
        out += (f'<line x1="{x:.2f}" y1="3" x2="{x:.2f}" y2="{h:.2f}" stroke="#c9ccd0" stroke-width=".15"/>'
                f'<text class="ax" x="{x:.2f}" y="2.2" text-anchor="middle">{fmt(i * step)}</text>')
    for j, k in enumerate(order):
        y = 4.2 + j * (bh + gap)
        out += f'<text x="0" y="{y + bh * .76:.2f}" font-size="2.4">{E(labels[k])}</text>'
        x = lab
        for t in TIERS:
            v = rows[k][t]
            if v:
                out += f'<rect x="{x:.2f}" y="{y:.2f}" width="{v * sx:.2f}" height="{bh}" fill="{TIER_FILL[t]}"/>'
                x += v * sx
        out += f'<text class="num" x="{x + 1.2:.2f}" y="{y + bh * .76:.2f}">{fmt(sum(rows[k].values()))}</text>'
    return svg(w, h, out) + f'<div class="legend">{tier_key()}<span>kg per category, known weights only</span></div>'


def road_chart(segs, gvwr):
    w, h, y, bh = 186, 13, 5.5, 6.5
    total = sum(v for _, v in segs)
    top = 5000
    sx = w / top
    shades = ["#16181a", "#5d6166", "#e8590c", "#8a8f95", "#a3a7ac", "#c9ccd0", "#f3a77d"]
    out, x = "", 0.0
    for (label, v), c in zip(segs, shades):
        out += f'<rect x="{x:.2f}" y="{y}" width="{v * sx:.2f}" height="{bh}" fill="{c}" stroke="#fff" stroke-width=".25"/>'
        if v * sx > 9:
            tc = "#fff" if c in ("#16181a", "#5d6166", "#e8590c") else "#16181a"
            out += f'<text class="num" x="{x + v * sx / 2:.2f}" y="{y + 4.2}" text-anchor="middle" fill="{tc}" style="fill:{tc}">{fmt(v)}</text>'
        x += v * sx
    gx = gvwr * sx
    out += (f'<line x1="{gx:.2f}" y1="2" x2="{gx:.2f}" y2="{y + bh + 2}" stroke="#16181a" stroke-width=".35" stroke-dasharray="1 .7"/>'
            f'<text class="ax" x="{gx - .8:.2f}" y="3.4" text-anchor="end">Tundra GVWR {fmt(gvwr)} kg</text>'
            f'<text x="{x + 1.5:.2f}" y="{y + 4.6}" font-size="3.4" font-weight="700" style="font-variation-settings:\'wdth\' 75">about {fmt(round(total, -1))} kg</text>')
    legend = "".join(f'<span><span class="sw" style="background:{c}"></span>{E(label)} {fmt(v)} kg</span>' for (label, v), c in zip(segs, shades))
    return svg(w, h, out) + f'<div class="legend">{legend}</div>'


def budget_weight(items, plan, cats, css, foot):
    rows, cost, unknown = weight_data(items)
    labels = dict(SHORT_CAT)
    keys = [k for k in ["camper", *bp.CATEGORIES] if rows[k] or unknown[k]]
    order = sorted(keys, key=lambda k: -sum(rows[k].values()))
    tot = {t: sum(rows[k][t] for k in keys) for t in TIERS}
    ctot = {t: sum(cost[k][t] for k in keys) for t in TIERS}
    tb = cats["vehicle"]["budgets"]["truck_baseline"]
    segs = load_out(items, plan)
    rig = sum(v for _, v in segs)
    n_unknown = sum(unknown.values())

    trs = []
    for k in order:
        r = rows[k]
        trs.append(([E(labels[k])] + [fmt(r[t], 1) for t in TIERS] + [fmt(sum(r.values()), 1),
                    fmt(sum(cost[k].values())), str(unknown[k] or "")], ""))
    trs.append((["All items"] + [fmt(tot[t], 1) for t in TIERS] + [fmt(sum(tot.values()), 1), fmt(sum(ctot.values())), str(n_unknown)], "tot"))
    wt = table(["Category", "Essential kg", "Recomm. kg", "Optional kg", "Total kg", "Price €", "No weight"], trs)

    cost_basis = defaultdict(float)
    for d in items.values():
        p = bg.line_price(d)
        if p is not None:
            cost_basis[d["pick"].get("price_basis")] += p
    conv = cost_basis["converted_usd"] + cost_basis["converted_gbp"]
    n_price = sum(1 for d in items.values() if bg.line_price(d) is None)

    k = kpis([
        ("Gear, all tiers", fmt(sum(tot.values())), "kg", f"{len(items)} items; {n_unknown} with no weight yet", False),
        ("Essential + recommended", fmt(tot["essential"] + tot["recommended"]), "kg",
         f"of which the camper {fmt(rows['camper']['essential'])} kg dry", False),
        ("Rig on the road", f"{rig / 1000:.1f}", "t", f"{plan['food_days']}-day load-out, essential + recommended; stock bed not subtracted", True),
        ("Catalogue, all picks", f"€{sum(ctot.values()) / 1000:,.0f}k", "", f"essential €{ctot['essential'] / 1000:,.0f}k; mixed price bases", False),
    ])
    road_note = (f"<b>How the rig adds up.</b> Truck {fmt(TRUCK_ON_ROAD_KG)} kg on the scales with a full tank (stock hybrid CrewMax). "
                 f"Gear is every essential and recommended line except the 30-day food and gas, which are replaced by {plan['food_days']} days "
                 f"of food ({fmt(bg.FOOD_KG_PER_DAY, 2)} kg a day) and gas. Crew {plan['occupants_kg']} kg is a planning figure for two adults and two children. "
                 f"The flatbed tray counts in full ({fmt(items['flatbed-tray']['pick']['weight_kg'])} kg); the stock bed it replaces "
                 f"is not subtracted, so the figure errs high. Reference ratings: GVWR {fmt(tb['gvwr_kg'])} kg, "
                 f"axles {fmt(tb['gawr_front_kg'])} kg front and rear (read the door label). Payload is shown for information only: "
                 f"the catalogue is a guide to what is available, not a build that must fit. Weigh the finished rig axle by axle.")
    table_note = (f"<b>Rules.</b> Weights are per line with quantity applied; vehicle parts that replace stock ones use their net change. "
                  f"Camper factory parts (fridge, hob, tank, shower, solar) count 0 kg because they are in the camper's dry weight. "
                  f"Prices are per line in euros: {fmt(cost_basis['incl_vat'])} incl. VAT, {fmt(cost_basis['ex_vat'])} ex VAT and "
                  f"{fmt(conv)} converted from USD or GBP before import VAT, duty and shipping; {n_price} lines have no price yet.")
    body = (k + sec("Weight by category and tier", weight_chart(rows, order, labels))
            + sec("Weight and price table", wt + f'<p class="fm-note" style="margin-top:1.6mm">{table_note}</p>')
            + sec(f"The loaded rig: {plan['food_days']}-day trip, essential + recommended gear", road_chart(segs, tb["gvwr_kg"])
                  + f'<p class="fm-note" style="margin-top:1.6mm">{road_note}</p>'))
    sub = ("Every item in the catalogue by category and priority tier, and what the loaded rig weighs on the road. "
           "Payload is a reference figure here, not a limit.")
    return page("budget-weight", "0.4", "Budgets", "Weight and cost", E(sub), body, css, foot)


# ---- power ------------------------------------------------------------------
def monthly_supply(items, cat):
    pv = cat["budgets"]["solar_yield_pvgis_lisbon_kwh_per_kwp_per_day"]
    def watts(i):
        d = items.get(i)
        return 0 if not d else d["pick"]["power"]["output_w"] * (d.get("quantity") or 1)
    roof, port = watts("roof-solar-panels"), watts("folding-solar-panel")
    return roof, port, {m: (roof / 1000 * pv["flat_horizontal"][m], port / 1000 * pv["tilt_60_south"][m]) for m in MONTHS}


def power_chart(sup, energy):
    w, h, left, base_y, top = 186, 54, 9, 50, 4.0
    sy = (base_y - 4) / top
    bw = (w - left) / 12
    out = ""
    for v in range(0, int(top) + 1):
        y = base_y - v * sy
        out += (f'<line x1="{left}" y1="{y:.2f}" x2="{w}" y2="{y:.2f}" stroke="#c9ccd0" stroke-width=".15"/>'
                f'<text class="ax" x="{left - 1.5}" y="{y + .8:.2f}" text-anchor="end">{v}</text>')
    out += f'<text class="ax" x="0" y="2" >kWh/day</text>'
    bd, ad = energy["base_total"], energy["astro_day_total"]
    pts_b, pts_a = [], []
    for i, m in enumerate(MONTHS):
        x = left + i * bw + bw * .18
        roof, port = sup[m]
        tot = roof + port
        net = tot * (1 - DERATE)
        # derated yield solid (roof dark, folding panel orange), the derate band pale
        out += (f'<rect x="{x:.2f}" y="{base_y - net * sy:.2f}" width="{bw * .64:.2f}" height="{net * sy:.2f}" fill="#5d6166"/>'
                f'<rect x="{x:.2f}" y="{base_y - net * sy:.2f}" width="{bw * .64:.2f}" height="{port * (1 - DERATE) * sy:.2f}" fill="#8a8f95"/>'
                f'<rect x="{x:.2f}" y="{base_y - tot * sy:.2f}" width="{bw * .64:.2f}" height="{(tot - net) * sy:.2f}" fill="#dfe0e2"/>'
                f'<text class="num" x="{x + bw * .32:.2f}" y="{base_y - tot * sy - 1:.2f}" text-anchor="middle" style="font-size:2px">{tot:.1f}</text>'
                f'<text class="ax" x="{x + bw * .32:.2f}" y="{base_y + 3.2:.2f}" text-anchor="middle">{m}</text>')
        s = "summer" if m in SUMMER_MONTHS else "winter"
        x0, x1 = left + i * bw, left + (i + 1) * bw
        pts_b += [(x0, base_y - bd[s] / 1000 * sy), (x1, base_y - bd[s] / 1000 * sy)]
        pts_a += [(x0, base_y - ad[s] / 1000 * sy), (x1, base_y - ad[s] / 1000 * sy)]
    poly = lambda pts: " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
    out += (f'<polyline points="{poly(pts_a)}" fill="none" stroke="#e8590c" stroke-width=".5" stroke-dasharray="1.4 .9"/>'
            f'<polyline points="{poly(pts_b)}" fill="none" stroke="#e8590c" stroke-width=".7"/>')
    legend = ('<span><span class="sw" style="background:#5d6166"></span>Roof solar, derated</span>'
              '<span><span class="sw" style="background:#8a8f95"></span>Folding panel, derated</span>'
              f'<span><span class="sw" style="background:#dfe0e2"></span>{DERATE:.0%} derate: dirt, shade, parking</span>'
              '<span><span class="ln"></span>Base day</span><span><span class="ln dash"></span>Astro day: base + deep-sky night</span>')
    return svg(w, h, out) + f'<div class="legend">{legend}</div>'


def budget_power(items, css, foot):
    cat = json.loads(eb.CAT.read_text(encoding="utf-8"))
    energy, est, battery = eb.build(items, cat)
    roof, port, sup = monthly_supply(items, cat)
    bd, ad, astro = energy["base_total"], energy["astro_day_total"], energy["astro_night"]
    aut = battery["autonomy_days_no_sun"]
    jul, dec = sum(sup["Jul"]), sum(sup["Dec"])

    trs = [([E(short(r["consumer"])) + ("<small>assumed</small>" if r["item"] is None else ""), fmt(r["summer"]), fmt(r["winter"])], "")
           for r in energy["rows"]]
    trs.append((["Base day", fmt(bd["summer"]), fmt(bd["winter"])], "tot"))
    trs.append((["+ deep-sky astro night <small>100 W, 8 / 11 h</small>", fmt(astro["summer"]), fmt(astro["winter"])], "sub"))
    trs.append((["Astro day", f'<span style="color:#e8590c">{fmt(ad["summer"])}</span>', f'<span style="color:#e8590c">{fmt(ad["winter"])}</span>'], "tot"))
    opt = [([E(short(r["consumer"])), fmt(r["summer"]), fmt(r["winter"])], "") for r in energy["optional_rows"]]
    opt.append((["Induction cooking <small>30 min a day</small>", fmt(energy["optional_induction_cooking"]["summer"]),
                 fmt(energy["optional_induction_cooking"]["winter"])], ""))
    et = table(["Consumer, Wh/day at the battery", "Summer", "Winter"], trs)
    ot = table(["Optional loads, on top", "Summer", "Winter"], opt)

    aut_rows = [(["Base day", f'{aut["base_summer"]}', f'{aut["base_winter"]}'], ""),
                (["Astro day", f'{aut["astro_day_summer"]}', f'{aut["astro_day_winter"]}'], "")]
    at = table(["Days on the battery, no sun", "Summer", "Winter"], aut_rows)
    dc = eb.DCDC_KWH_PER_H
    text = (f"<p><b>Summer:</b> the roof and folding panel give about {jul:.1f} kWh a day in July "
            f"({jul * (1 - DERATE):.1f} after derate) against a {fmt(bd['summer'])} Wh base day: covered, with room for an astro night "
            f"or induction cooking on sunny days.</p>"
            f"<p style='margin-top:1.4mm'><b>Winter:</b> about {dec:.1f} kWh in December ({dec * (1 - DERATE):.1f} after derate) against "
            f"{fmt(bd['winter'])} Wh: close to break-even. Each astro night (+{fmt(astro['winter'])} Wh) draws on the "
            f"{battery['usable_kwh_90pct_dod']} kWh usable reserve. Top up by driving ({dc['30 A']}-{dc['50 A']} kWh per hour through the DC-DC charger), "
            f"with the second folding panel ({est['december total with the second folding panel']} kWh/day in December in total) or from shore power.</p>")
    k = kpis([
        ("Base day", fmt(bd["summer"]), "Wh", f"summer; {fmt(bd['winter'])} Wh winter", False),
        ("Astro day", fmt(ad["winter"]), "Wh", f"winter; {fmt(ad['summer'])} Wh summer", True),
        ("House battery", f"{battery['nominal_kwh']:.2f}", "kWh", f"2 x 300 Ah LiFePO4; {battery['usable_kwh_90pct_dod']} kWh usable at 90 %", False),
        ("Solar, July / Dec", f"{jul:.1f} / {dec:.1f}", "kWh", f"{roof} W roof flat + {port} W folding panel at 60°", False),
    ])
    note = ("<b>Basis.</b> Rows come from each item's daily energy figure (tools/energy_budget.py); rows marked assumed are planning figures "
            "for loads with no item figure. Base day = essential and recommended items; summer rows are used April to September, winter rows "
            "October to March. Solar is PVGIS 5.3 for Lisbon (38.7° N, 14 % system loss), roof flat and folding panel tilted 60° south; "
            "northern Portugal and the mountains in winter will be lower. The inverter left on all day would add "
            f"{fmt(energy['inverter_left_on_24h_avoid']['summer'])} Wh: switch it on only when needed.")
    body = (k + sec("Solar yield and daily demand, month by month", power_chart(sup, energy))
            + f'<div class="fm-cols"><div>{sec("Daily energy budget", et)}</div>'
              f'<div>{sec("Supply and reserve", f"<div class=fm-text>{text}</div>")}'
              f'<div style="margin-top:3mm">{at}</div><div style="margin-top:3mm">{ot}</div>'
              f'<p class="fm-note" style="margin-top:2.4mm">{note}</p></div></div>')
    sub = ("What the camper's house battery feeds every day, what the roof and folding panels put back through the year, "
           "and how long the battery lasts without sun. The camper's 7.68 kWh bank also runs the astro rig overnight.")
    return page("budget-power", "0.5", "Budgets", "Power", E(sub), body, css, foot)


# ---- water and food ----------------------------------------------------------
def autonomy_chart(rows):
    """rows: (label, lo, hi, note). Log axis 1-120 days."""
    w, lab, right, note_x = 186, 40, 58, 186 - 46
    lo_d, hi_d = 1, 120
    bh, gap = 3.6, 2.0
    h = 7 + len(rows) * (bh + gap)
    span = w - lab - right
    X = lambda d: lab + span * (math.log(max(d, lo_d)) - math.log(lo_d)) / (math.log(hi_d) - math.log(lo_d))
    out = ""
    for t in (1, 2, 3, 5, 7, 14, 30, 60, 90):
        x = X(t)
        out += (f'<line x1="{x:.2f}" y1="3.2" x2="{x:.2f}" y2="{h - 1:.2f}" stroke="#c9ccd0" stroke-width=".15"/>'
                f'<text class="ax" x="{x:.2f}" y="2.2" text-anchor="middle">{t}</text>')
    out += f'<text class="ax" x="{lab - 2}" y="2.2" text-anchor="end">days, log scale</text>'
    for j, (label, lo, hi, note) in enumerate(rows):
        y = 4.6 + j * (bh + gap)
        out += f'<text x="0" y="{y + bh * .75:.2f}" font-size="2.45">{E(label)}</text>'
        out += (f'<rect x="{X(lo):.2f}" y="{y:.2f}" width="{max(X(hi) - X(lo), .8):.2f}" height="{bh}" fill="#e8590c" fill-opacity=".85"/>'
                f'<text class="num halo" x="{X(hi) + 1.2:.2f}" y="{y + bh * .75:.2f}">{lo:g}' + (f"-{hi:g}" if hi != lo else "") + "</text>"
                f'<text class="ax" x="{note_x}" y="{y + bh * .75:.2f}">{E(note)}</text>')
    return svg(w, h, out)


CONSUMABLES = [   # water budgets.consumables_30_day_baseline_and_90_day: (key, label)
    ("toilet_paper", "Toilet paper"), ("toilet_solids_bags", "Dry-toilet solids bags"), ("toilet_litter", "Dry-toilet litter"),
    ("soap", "Biodegradable soap"), ("cassette_additive", "Cassette toilet additive"), ("other_hygiene", "Other hygiene"),
    ("micropur_forte", "Purification tablets"), ("spares", "Purifier spares")]


def consumables(cats):
    """Two-column list of the water category's 30- and 90-day consumables (planning text as written there)."""
    src = cats["water"]["budgets"]["consumables_30_day_baseline_and_90_day"]
    rows = [(label, src[k]) for k, label in CONSUMABLES if k in src]
    half = (len(rows) + 1) // 2
    eur = lambda t: re.sub(r"(\d[\d.,]*) EUR", lambda m: "€" + m[1], t[0].upper() + t[1:])
    col = lambda rs: "".join(f'<tr><td class="k">{E(l)}</td><td>{E(eur(t))}</td></tr>' for l, t in rs)
    return (f'<div class="fm-cols"><table class="spec cons">{col(rows[:half])}</table>'
            f'<table class="spec cons">{col(rows[half:])}</table></div>')


def water_food_basis(items, plan):
    """Shared figures for the water and food page: tank, under-tray box litres, LPG days (winter, normal)."""
    tank = items["fresh-water-tank"]["pick"]["specs"].get("capacity_l", 76) if "fresh-water-tank" in items else 76
    boxes = items["aluminium-storage-boxes"]
    box_l = boxes["pick"]["specs"]["volume_l"] * boxes["quantity"]
    lpg_lo, lpg_hi = LPG_CARRIED_KG / (bg.LPG_KG_PER_DAY * 1.5), LPG_CARRIED_KG / bg.LPG_KG_PER_DAY
    return tank, boxes, box_l, lpg_lo, lpg_hi


def autonomy_rows(items, plan, battery):
    """Autonomy at a glance: (label, careful days, easy days, note) per resource."""
    aut = battery["autonomy_days_no_sun"]
    water, dry = plan["water_l"], bg.WATER_L_DRY
    _, boxes, box_l, lpg_lo, lpg_hi = water_food_basis(items, plan)
    r1 = lambda v: round(v, 1)
    days = plan["food_days"]
    return [
        (f"Fresh water, {water:g} L", r1(water / 40), r1(water / 20), "comfortable to lean; refill every 2-4 days"),
        (f"Fresh water, {dry:g} L dry leg", r1(dry / 40), r1(dry / 20), "with 4 x 10 L bladders"),
        (f"Grey water, {GREY_L} L", r1(GREY_L / (40 - WATER_DRUNK_L)), r1(GREY_L / (20 - WATER_DRUNK_L)), "2 x 20 L containers"),
        ("Cassette toilet", *CASSETTE_DAYS, "estimate; Trelino dry toilet as option"),
        ("House power, no sun", aut["astro_day_winter"], aut["base_winter"], "astro day to base day, winter"),
        (f"Heater diesel, {HEATER_TANK_L} L", round(HEATER_TANK_L / HEATER_L_NIGHT[1]), round(HEATER_TANK_L / HEATER_L_NIGHT[0]), "cold nights at about -10 °C"),
        (f"Food, {days} days packed", days, days, f"plan; the boxes hold about {round(box_l / FOOD_L_PER_DAY)} days"),
        (f"Food boxes full, {box_l} L", round(box_l / FOOD_L_PER_DAY), round(box_l / FOOD_L_PER_DAY), f"{boxes['quantity']} x {boxes['pick']['specs']['volume_l']} L under the tray"),
        (f"Cooking gas, {LPG_CARRIED_KG:.0f} kg LPG", round(lpg_lo), round(lpg_hi), "winter +50 % to normal use"),
    ]


def budget_water_food(items, plan, cats, css, foot):
    cat = json.loads(eb.CAT.read_text(encoding="utf-8"))
    energy, est, battery = eb.build(items, cat)
    water, dry = plan["water_l"], bg.WATER_L_DRY
    tank, boxes, box_l, lpg_lo, lpg_hi = water_food_basis(items, plan)
    days = plan["food_days"]
    rows = autonomy_rows(items, plan, battery)
    wrows = []
    for label, lpd in WATER_DAY_L:
        grey = lpd - WATER_DRUNK_L
        wrows.append(([f"{E(label)} <small>{lpd} L/day</small>", f"{tank / lpd:.1f}", f"{water / lpd:.1f}", f"{dry / lpd:.1f}",
                       f"{GREY_L / grey:.1f}"], ""))
    wt = table(["Family of four", f"{tank:g} L tank", f"{water:g} L", f"{dry:g} L", f"Grey {GREY_L} L"], wrows)

    frows = []
    for d in (days, 30, 60, 90):
        kg, l = bg.FOOD_KG_PER_DAY * d, FOOD_L_PER_DAY * d
        frows.append(([f"{d} days" + (" <small>plan</small>" if d == days else ""), fmt(kg), fmt(FOOD_3P_KG_PER_DAY * d), fmt(l),
                       f"{l / box_l * boxes['quantity']:.1f}", f"{bg.LPG_KG_PER_DAY * d:.1f}"], "sub" if d == days else ""))
    ft = table(["Food, packed", "4 people kg", "3 people kg", "Litres", "60 L boxes", "LPG kg"], frows)

    k = kpis([
        ("Water carried", f"{water:g}", "L", f"{tank:g} L tank + 18.5 L jerrycan; {dry:g} L on dry legs", False),
        ("Days per fill", f"{water / 40:.1f}-{water / 20:.1f}", "d", "40 L to 20 L a day; storage is short, purifying makes it last", True),
        ("Food", f"{fmt(KCAL_FAMILY)}", "kcal/d", f"family of four; {fmt(bg.FOOD_KG_PER_DAY, 2)} kg packed a day", False),
        ("Cooking gas", f"{round(lpg_hi)}", "d", f"{LPG_CARRIED_KG:.1f} kg LPG at {bg.LPG_KG_PER_DAY * 1000:.0f} g a day; {round(lpg_lo)} d in winter", False),
    ])
    w_note = ("<b>Refill and purify.</b> Storage gives 3-7 days; the 1-3 month target comes from purifying. Plan camps around water and "
              "refill every 2-4 days: fill the 18.5 L purifier jerrycan at the source and pump it into the tank (about 75 min for a full tank "
              "at the measured flow), or fill from trusted taps through the food-grade hose. Wash at the source where you can. "
              "90 days use 1,800-3,600 L for four, under a fifth of one purifier cartridge. Grey water = litres used minus about 12 L a day drunk "
              "or eaten; empty it daily with inside showers.")
    f_note = (f"<b>Basis.</b> 2,250 kcal per adult and 1,590-1,985 per child (UK SACN averages for ages 7 and 10); about 4,000 kcal per kg, "
              f"10 % packaging and 0.6 kg per litre once boxed. Gas is {bg.LPG_KG_PER_DAY * 1000:.0f} g a day for cooking only: the camper's "
              "two 10 lb bottles alone last about 45 days, the 11 kg under-tray cylinder brings it to about 100. Add half again in winter, "
              "and much more if an LPG heater or water heater is fitted. The camper fridge and the optional second fridge are in the power budget.")
    body = (k + sec("Autonomy at a glance: days before each resource runs out", autonomy_chart(rows))
            + f'<div class="fm-cols"><div>{sec("Water: days per fill, by daily use", wt)}<p class="fm-note" style="margin-top:1.6mm">{w_note}</p></div>'
              f'<div>{sec("Food and gas for four, by trip length", ft)}<p class="fm-note" style="margin-top:1.6mm">{f_note}</p></div></div>'
            + sec("Hygiene consumables to restock, family of four", consumables(cats)))
    sub = ("How long the rig keeps a family of four going between refills: water, waste, food, gas, heating fuel and power. "
           "Water is the short one, so the rig is built to purify on the way.")
    return page("budget-water-food", "0.6", "Budgets", "Water and food", E(sub), body, css, foot)


# ---- main -------------------------------------------------------------------
PAGES = ["overview-outside", "overview-camper", "overview-carried", "budget-weight", "budget-power", "budget-water-food"]


def build_all():
    items = bp.load_items()
    items = {k: v for k, v in items.items() if v.get("status") != "cut"}
    codes = bp.item_codes(items)
    zones = json.loads((bp.CAT_DIR / "zones.json").read_text(encoding="utf-8"))
    plan = json.loads(bg.PLAN.read_text(encoding="utf-8"))
    _, cats = bg.load()
    css = (bp.CAT_DIR / "css/catalogue.css").read_text(encoding="utf-8")
    foot = f"Built from the item data by tools/build_front.py · {date.today():%d %b %Y} · figures are planning estimates where marked"
    pages = overview_pages(items, codes, zones, css, foot)
    pages["budget-weight"] = budget_weight(items, plan, cats, css, foot)
    pages["budget-power"] = budget_power(items, css, foot)
    pages["budget-water-food"] = budget_water_food(items, plan, cats, css, foot)
    return pages


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pages", nargs="*")
    ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--png", action="store_true", help="screenshot at 1.5x (1191 x 1685 px)")
    a = ap.parse_args()
    want = a.pages or PAGES
    bad = [p for p in want if p not in PAGES]
    if bad:
        ap.error(f"unknown page(s) {bad}; choose from {PAGES}")
    pages = build_all()
    bp.OUT.mkdir(parents=True, exist_ok=True)
    for pid in want:
        f = bp.OUT / f"{pid}.html"
        f.write_text(pages[pid], encoding="utf-8")
        if a.pdf:
            bp.chrome(["--no-pdf-header-footer", f"--print-to-pdf={f.with_suffix('.pdf')}", f.as_uri()])
        if a.png:
            bp.chrome(["--force-device-scale-factor=1.5", "--window-size=794,1123", f"--screenshot={f.with_suffix('.png')}", f.as_uri()])
        print(f"{pid} -> {f.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
