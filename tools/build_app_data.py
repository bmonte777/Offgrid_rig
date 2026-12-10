"""Export the catalogue data and images for the Android app (Task 14, step 1).

  python tools/build_app_data.py            # -> app/src/main/assets/ (untracked, like build/)
  python tools/build_app_data.py --force    # re-encode every image, e.g. after changing the WebP quality

Writes
  catalogue.json          everything the five screens need: items, sections, zones, key figures,
                          budget series, packing groups, maintenance schedule
  renders/<src>.webp      hero renders, about 1600 px wide (src = item id, or the shared render's id)
  thumbs/<src>.webp       400 px thumbnails
  drawings/rig_outside.svg, drawings/rig_camper.svg
                          the rig drawings with no markers, no text and no <style>: the app draws
                          zone markers and highlights itself from the fractions in catalogue.json

Every figure comes from the catalogue builders (tools/build_pages.py, build_front.py, build_matter.py,
budget.py, energy_budget.py), so the app and the PDF stay in step. The checks at the end fail the run
(exit 1) if an item lacks a code, a known zone or a picture, or if a key figure differs from the
budget pages that tools/build_front.py prints.
Standard library plus Pillow (images only). Item format: data/SCHEMA.md; app design: app/DESIGN.md.
"""
import argparse
import html
import json
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import budget as bg            # noqa: E402
import build_front as bf       # noqa: E402
import build_matter as bm      # noqa: E402
import build_pages as bp       # noqa: E402
import energy_budget as eb     # noqa: E402

ROOT = bp.ROOT
OUT = ROOT / "app/src/main/assets"
FULL_W, THUMB_W = 1600, 400
FULL_Q, THUMB_Q = 88, 75         # WebP quality: q88 has no visible loss under pinch zoom; the studio renders
                                 # compress well (about 30 KB each), so the assets land near 8 MB, under the
                                 # 25-35 MB first estimate; raising quality further adds bytes, not detail
SCHEMA_VERSION = 1
# The render on each section card (Rig home); falls back to the section's first pictured item.
SECTION_RENDER = {"power": "house-battery", "water": "lifesaver-jerrycan", "food": "fridge-freezer",
                  "sleep": "popup-flatbed-camper", "vehicle": "front-winch-bumper", "recovery": "recovery-boards",
                  "comms": "inreach-messenger-plus", "astro": "astro-power-box"}


def r(v, d=2):
    return None if v is None else round(v, d)


# ---- context -------------------------------------------------------------------
def load_context():
    items, codes = bm.load()
    zones = json.loads((bp.CAT_DIR / "zones.json").read_text(encoding="utf-8"))
    copy = json.loads((bp.CAT_DIR / "sections.json").read_text(encoding="utf-8"))
    plan = json.loads(bg.PLAN.read_text(encoding="utf-8"))
    _, cats = bg.load()
    power_cat = json.loads(eb.CAT.read_text(encoding="utf-8"))
    energy, est, battery = eb.build(items, power_cat)
    pno = {pid: i + 1 for i, (pid, _) in enumerate(bm.book_order(items, codes))}
    return dict(items=items, codes=codes, zones=zones, copy=copy, plan=plan, cats=cats, power_cat=power_cat,
                energy=energy, est=est, battery=battery, pno=pno)


# ---- zones and drawings -----------------------------------------------------------
def zone_numbers(zones):
    """Zone numbers as on the overview pages: 1-14 outside, 15-18 camper, 19 carried."""
    out, n = {}, 0
    for pid, cfg in zones["overview"]["pages"].items():
        for z in cfg["zones"]:
            n += 1
            out[z] = (n, pid)
    return out


def frac_point(pt, vb):
    return [r((pt[0] - vb[0]) / vb[2], 4), r((pt[1] - vb[1]) / vb[3], 4)]


def frac_rect(rect, vb):
    x, y, w, h = rect
    return [r((x - vb[0]) / vb[2], 4), r((y - vb[1]) / vb[3], 4), r(w / vb[2], 4), r(h / vb[3], 4)]


DRAWINGS = {"outside": "overview-outside", "camper": "overview-camper"}


def drawing_svgs(zones):
    """The overview drawings (truck, tray, boxes, camper) with no markers and no fills."""
    out = {}
    for key, pid in DRAWINGS.items():
        cfg = zones["overview"]["pages"][pid]
        s = bf.drawing(cfg, zones, {}, [], set())
        vb = cfg["viewBox"]
        s = re.sub(r"<svg [^>]*>", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, vb))}" '
                                   f'width="{vb[2]}" height="{vb[3]}">', s, count=1)
        out[key] = s
    return out


def zones_json(ctx):
    zones = ctx["zones"]
    ov = zones["overview"]
    nums = zone_numbers(zones)
    by = bf.zone_items(ctx["items"], ctx["codes"])
    far = set(ov["far_side"])
    out = []
    for zid, (n, pid) in sorted(nums.items(), key=lambda kv: kv[1][0]):
        z = zones["zones"].get(zid, {"label": zid, "rect": None})
        on = {}
        for key, dpid in DRAWINGS.items():
            cfg = ov["pages"][dpid]
            vb = cfg["viewBox"]
            entry = {}
            if zid in cfg["zones"] and zid in ov["markers"]:
                entry["marker"] = frac_point(ov["markers"][zid], vb)
            if z.get("rect") and (key == "outside" or zid in cfg["zones"]):
                entry["rect"] = frac_rect(z["rect"], vb)
            if zid in cfg.get("fill", []):
                entry["fill"] = True
            if entry:
                on[key] = entry
        out.append({"id": zid, "number": n, "label": z["label"], "page": {"overview-outside": "outside",
                    "overview-camper": "camper", "overview-carried": "carried"}[pid],
                    "far_side": zid in far, "on": on, "items": [d["id"] for d in by[zid]]})
    return out


# ---- images ----------------------------------------------------------------------
def webp(src, dst, width, quality, force):
    if not force and dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        im = im.convert("RGB")
        if im.width > width:
            im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        im.save(dst, "WEBP", quality=quality, method=6)


def export_images(sources, force):
    """sources: {src name: Path to the jpg/png}. Removes stale WebP files."""
    for sub, w, q in (("renders", FULL_W, FULL_Q), ("thumbs", THUMB_W, THUMB_Q)):
        d = OUT / sub
        for name, path in sorted(sources.items()):
            webp(path, d / f"{name}.webp", w, q, force)
        if d.exists():
            for f in d.glob("*.webp"):
                if f.stem not in sources:
                    f.unlink()


# ---- items -----------------------------------------------------------------------
def item_json(d, ctx, nums):
    codes, zones = ctx["codes"], ctx["zones"]
    p = d["pick"]
    t = bp.page_text(d)
    pr = bp.price_info(d)
    kind, src = bp.render_source(d)
    zid = d["location"]["zone"]
    when = re.search(r"(\w{3}) (20\d\d)", p.get("price_source") or "")
    ru = d.get("runner_up")
    return {
        "id": d["id"], "code": codes[d["id"]], "section": d["category"], "subcategory": d.get("subcategory") or "",
        "name": d["name"], "short_name": bf.short(d["name"]), "quantity": d.get("quantity") or 1, "tier": d["priority"],
        "make": t["make"], "model": t["model"], "model_full": p.get("model") or d["name"], "subtitle": t["subtitle"],
        "purpose": bp.euro(t["purpose"]), "why_this_one": bp.euro(t["why_this_one"]), "install": bp.euro(t["install"]),
        "runner_up": bp.euro(t["runner_up"]),
        "runner_up_pick": {k: ru.get(k) for k in ("make", "model", "price_eur", "weight_kg")} if ru else None,
        "data_note": bp.euro(t["data_note"]),
        "specs": [{"label": k, "value": v, "note": n} for k, v, n in bp.spec_rows(d)],
        "price": {"unit_eur": p.get("price_eur"), "line_eur": r(bg.line_price(d)), "display": pr["value"],
                  "qty_suffix": pr["qty"], "basis": pr["basis"], "basis_code": p.get("price_basis"),
                  "month": f"{when[1]} {when[2]}" if when else None, "source": bp.euro(p.get("price_source") or "")},
        "weight": {"unit_kg": p.get("weight_kg"), "line_kg": r(bg.line_weight(d), 3), "caption": bp.dims_caption(d)},
        "dimensions_mm": p.get("dimensions_mm"),
        "power": p.get("power") or {},
        "zone": zid, "zone_label": zones["zones"].get(zid, {}).get("label", zid), "zone_number": nums.get(zid, (None,))[0],
        "location_note": d["location"].get("notes") or "",
        "part_number": p.get("part_number"), "confidence": bp.CONFIDENCE.get(d["confidence"], d["confidence"]),
        "image": src.stem if kind == "file" else None,
        "not_pictured": src if kind == "none" else None,
        "pdf_page": ctx["pno"].get(d["id"]),
    }


def sections_json(ctx, items_by_cat):
    out = []
    for i, cat in enumerate(bp.CATEGORIES):
        ds = items_by_cat[cat]
        raw = [ctx["items"][x["id"]] for x in ds]
        e, rc, o = bm.tier_counts(raw)
        w, pr = bm.sums(raw)
        pick = SECTION_RENDER.get(cat)
        img = next((x["image"] for x in ds if x["id"] == pick and x["image"]), None) or \
            next((x["image"] for x in ds if x["image"]), None)
        cp = ctx["copy"][cat]
        out.append({"id": cat, "number": f"{i + 1:02d}", "title": bp.category_title(cat), "short_title": bf.SHORT_CAT[cat],
                    "intro": cp["intro"], "points": cp["points"], "image": img,
                    "item_count": len(ds), "tiers": {"essential": e, "recommended": rc, "optional": o},
                    "weight_kg": r(w, 1), "price_eur": r(pr, 0), "codes": f'{ds[0]["code"]}-{ds[-1]["code"]}',
                    "pdf_page": ctx["pno"].get(bm.SECTION_PAGES[i])})
    return out


# ---- budgets and key figures --------------------------------------------------------
def kpi(label, value, unit, note, accent=False):
    return {"label": label, "value": value, "unit": unit, "note": note, "accent": accent}


def weight_budget(ctx):
    items, plan, cats = ctx["items"], ctx["plan"], ctx["cats"]
    rows, cost, unknown = bf.weight_data(items)
    keys = [k for k in ["camper", *bp.CATEGORIES] if rows[k] or unknown[k]]
    order = sorted(keys, key=lambda k: -sum(rows[k].values()))
    tot = {t: sum(rows[k][t] for k in keys) for t in bg.TIERS}
    ctot = {t: sum(cost[k][t] for k in keys) for t in bg.TIERS}
    segs = bf.load_out(items, plan)
    rig = sum(v for _, v in segs)
    tb = cats["vehicle"]["budgets"]["truck_baseline"]
    n_unknown = sum(unknown.values())
    kpis = [
        kpi("Gear, all tiers", bf.fmt(sum(tot.values())), "kg", f"{len(items)} items; {n_unknown} with no weight yet"),
        kpi("Essential + recommended", bf.fmt(tot["essential"] + tot["recommended"]), "kg",
            f"of which the camper {bf.fmt(rows['camper']['essential'])} kg dry"),
        kpi("Rig on the road", f"{rig / 1000:.1f}", "t",
            f"{plan['food_days']}-day load-out, essential + recommended; stock bed not subtracted", True),
        kpi("Catalogue, all picks", f"€{sum(ctot.values()) / 1000:,.0f}k", "",
            f"essential €{ctot['essential'] / 1000:,.0f}k; mixed price bases"),
    ]
    return {
        "kpis": kpis,
        "loaded_rig": {"food_days": plan["food_days"], "total_kg": r(rig, 1), "gvwr_kg": tb["gvwr_kg"],
                       "gvwr_label": "reference", "segments": [{"label": l, "kg": r(v, 1)} for l, v in segs]},
        "by_section": [{"key": k, "label": bf.SHORT_CAT[k], **{t: r(rows[k][t], 1) for t in bg.TIERS},
                        "total_kg": r(sum(rows[k].values()), 1), "price_eur": r(sum(cost[k].values()), 0),
                        "no_weight": unknown[k]} for k in order],
        "totals": {**{t: r(tot[t], 1) for t in bg.TIERS}, "price_eur": {t: r(ctot[t], 0) for t in bg.TIERS}},
    }, rig, ctot


def power_budget(ctx):
    items, energy, est, battery = ctx["items"], ctx["energy"], ctx["est"], ctx["battery"]
    roof, port, sup = bf.monthly_supply(items, ctx["power_cat"])
    bd, ad, astro = energy["base_total"], energy["astro_day_total"], energy["astro_night"]
    jul, dec = sum(sup["Jul"]), sum(sup["Dec"])
    months = []
    for m in bf.MONTHS:
        ro, po = sup[m]
        s = "summer" if m in bf.SUMMER_MONTHS else "winter"
        months.append({"month": m, "season": s, "roof_kwh": r(ro), "folding_kwh": r(po), "total_kwh": r(ro + po),
                       "roof_derated_kwh": r(ro * (1 - bf.DERATE)), "folding_derated_kwh": r(po * (1 - bf.DERATE)),
                       "derated_kwh": r((ro + po) * (1 - bf.DERATE)),
                       "base_day_kwh": r(bd[s] / 1000, 3), "astro_day_kwh": r(ad[s] / 1000, 3)})
    load = lambda row: {"consumer": bf.short(row["consumer"]), "item": row["item"].split("/")[1] if row["item"] else None,
                        "assumed": row["item"] is None, "tier": row["priority"], "summer_wh": row["summer"],
                        "winter_wh": row["winter"], "basis": row["basis"]}
    loads = sorted((load(x) for x in energy["rows"]), key=lambda x: -max(x["summer_wh"], x["winter_wh"]))
    aut = battery["autonomy_days_no_sun"]
    kpis = [
        kpi("Base day", bf.fmt(bd["summer"]), "Wh", f"summer; {bf.fmt(bd['winter'])} Wh winter"),
        kpi("Astro day", bf.fmt(ad["winter"]), "Wh", f"winter; {bf.fmt(ad['summer'])} Wh summer", True),
        kpi("House battery", f"{battery['nominal_kwh']:.2f}", "kWh",
            f"2 x 300 Ah LiFePO4; {battery['usable_kwh_90pct_dod']} kWh usable at 90 %"),
        kpi("Solar, July / Dec", f"{jul:.1f} / {dec:.1f}", "kWh", f"{roof} W roof flat + {port} W folding panel at 60°"),
    ]
    ind = energy["optional_induction_cooking"]
    return {
        "kpis": kpis,
        "derate": bf.DERATE, "roof_w": roof, "folding_w": port,
        "summer_months": sorted(bf.SUMMER_MONTHS, key=bf.MONTHS.index),
        "months": months,
        "base_day_wh": {k: bd[k] for k in ("summer", "winter")},
        "astro_night_wh": {k: astro[k] for k in ("summer", "winter")},
        "astro_day_wh": {k: ad[k] for k in ("summer", "winter")},
        "loads": loads,
        "optional_loads": [load(x) for x in energy["optional_rows"]]
                          + [{"consumer": "Induction cooking", "item": None, "assumed": True, "tier": "optional",
                              "summer_wh": ind["summer"], "winter_wh": ind["winter"], "basis": ind["basis"]}],
        "battery": {"nominal_kwh": battery["nominal_kwh"], "usable_kwh": battery["usable_kwh_90pct_dod"],
                    "autonomy_days_no_sun": [
                        {"label": "Base day", "summer": aut["base_summer"], "winter": aut["base_winter"]},
                        {"label": "Astro day", "summer": aut["astro_day_summer"], "winter": aut["astro_day_winter"]}]},
        "solar_jul_kwh": r(jul), "solar_dec_kwh": r(dec),
    }


def water_food_budget(ctx):
    items, plan, battery = ctx["items"], ctx["plan"], ctx["battery"]
    water = plan["water_l"]
    tank, boxes, box_l, lpg_lo, lpg_hi = bf.water_food_basis(items, plan)
    kpis = [
        kpi("Water carried", f"{water:g}", "L", f"{tank:g} L tank + 18.5 L jerrycan; {bg.WATER_L_DRY:g} L on dry legs"),
        kpi("Days per fill", f"{water / 40:.1f}-{water / 20:.1f}", "d",
            "40 L to 20 L a day; storage is short, purifying makes it last", True),
        kpi("Food", f"{bf.fmt(bf.KCAL_FAMILY)}", "kcal/d", f"family of four; {bf.fmt(bg.FOOD_KG_PER_DAY, 2)} kg packed a day"),
        kpi("Cooking gas", f"{round(lpg_hi)}", "d",
            f"{bf.LPG_CARRIED_KG:.1f} kg LPG at {bg.LPG_KG_PER_DAY * 1000:.0f} g a day; {round(lpg_lo)} d in winter"),
    ]
    rows = bf.autonomy_rows(items, plan, battery)
    return {"kpis": kpis,
            "autonomy": [{"label": l, "min_days": lo, "max_days": hi, "note": n} for l, lo, hi, n in rows],
            "autonomy_axis": {"scale": "log", "min_days": 1, "max_days": 120, "ticks": [1, 2, 3, 5, 7, 14, 30, 60, 90]},
            "water_l": water, "water_dry_leg_l": bg.WATER_L_DRY}


# ---- lists ----------------------------------------------------------------------
def packing_json(ctx, nums):
    items, codes, zones = ctx["items"], ctx["codes"], ctx["zones"]
    by = bf.zone_items(items, codes)
    groups = []
    for title, zs in (("Truck, tray and camper shell", bm.OUTSIDE), ("Inside the camper", bm.INSIDE)):
        groups.append({"title": title, "zones": [{"zone": z, "number": nums[z][0], "label": zones["zones"][z]["label"],
                                                  "items": [d["id"] for d in by[z]]} for z in zs if by[z]]})
    loose = defaultdict(list)
    for d in by["carried"]:
        loose[d["category"]].append(d["id"])
    groups.append({"title": "Loose kit", "zone": "carried", "number": nums["carried"][0],
                   "sections": [{"section": c, "label": bp.category_title(c), "items": loose[c]}
                                for c in bp.CATEGORIES if loose[c]]})
    fill, walk = bm.pre_trip_lists(ctx["plan"])
    return {"groups": groups, "fill_and_charge": fill, "walk_round": walk,
            "optional_note": "Optional items: tick only if fitted."}


def maintenance_json(ctx):
    m = json.loads((ROOT / "data/maintenance.json").read_text(encoding="utf-8"))
    codes = ctx["codes"]
    return {"groups": [{"id": g["id"], "title": g["title"],
                        "tasks": [{"task": t["task"], "basis": t["basis"], "items": sorted(t["items"], key=codes.get),
                                   "codes": sorted(codes[i] for i in t["items"])}
                                  for t in m["tasks"] if t["when"] == g["id"]]} for g in m["groups"]],
            "toyota_note": bm.MAINT_NOTE}


# ---- checks -----------------------------------------------------------------------
def page_kpis(page_html):
    rx = (r'<div class="kpi(?: acc)?"><div class="l">(.*?)</div><div class="v">(.*?)<small>(.*?)</small></div>'
          r'<div class="n">(.*?)</div></div>')
    return [tuple(html.unescape(x) for x in m) for m in re.findall(rx, page_html)]


def checks(cat, ctx, svgs):
    errs = []
    zone_ids = set(ctx["zones"]["zones"]) | {"carried"}
    for it in cat["items"]:
        if not re.fullmatch(r"\d\d\.\d\d", it["code"] or ""):
            errs.append(f"{it['id']}: no code")
        if it["zone"] not in zone_ids:
            errs.append(f"{it['id']}: zone {it['zone']} not in catalogue/zones.json")
        if it["image"]:
            for sub in ("renders", "thumbs"):
                if not (OUT / sub / f"{it['image']}.webp").exists():
                    errs.append(f"{it['id']}: {sub}/{it['image']}.webp missing")
        elif not it["not_pictured"]:
            errs.append(f"{it['id']}: neither a render nor a not-pictured reason")
    if len({it["code"] for it in cat["items"]}) != len(cat["items"]):
        errs.append("item codes are not unique")
    packed = [i for g in cat["packing"]["groups"] for z in g.get("zones", []) + g.get("sections", []) for i in z["items"]]
    if sorted(packed) != sorted(it["id"] for it in cat["items"]):
        errs.append("packing groups do not list every item exactly once")
    for key, s in svgs.items():
        if re.search(r"<(style|text)\b", s):
            errs.append(f"drawing {key} contains <style> or <text>")
    # Key figures against the budget pages as tools/build_front.py prints them.
    pages = bf.build_all()
    for name, pid in (("weight", "budget-weight"), ("power", "budget-power"), ("water_food", "budget-water-food")):
        mine = [(k["label"], k["value"], k["unit"], k["note"]) for k in cat["budgets"][name]["kpis"]]
        theirs = page_kpis(pages[pid])
        if mine != theirs:
            errs.append(f"{name} key figures differ from {pid}: {mine} vs {theirs}")
    m = re.search(r"about ([\d,]+) kg</text>", pages["budget-weight"])
    if not m or m[1] != cat["key_figures"]["loaded_rig"]["value"]:
        errs.append(f"loaded rig {cat['key_figures']['loaded_rig']['value']} kg vs budget page {m and m[1]}")
    kf = cat["key_figures"]
    wk = {k["label"]: k for k in cat["budgets"]["water_food"]["kpis"]}
    pk = {k["label"]: k for k in cat["budgets"]["power"]["kpis"]}
    if kf["battery"]["value"] != pk["House battery"]["value"]:
        errs.append("battery key figure differs from the power page")
    if kf["water_days"]["value"] != wk["Days per fill"]["value"].split("-")[1]:
        errs.append("water days key figure differs from the water and food page")
    wkk = {k["label"]: k for k in cat["budgets"]["weight"]["kpis"]}
    if kf["catalogue_cost"]["value"] != wkk["Catalogue, all picks"]["value"]:
        errs.append("catalogue cost key figure differs from the weight page")
    return errs


# ---- main --------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--force", action="store_true", help="re-encode every image")
    a = ap.parse_args()
    ctx = load_context()
    items, codes = ctx["items"], ctx["codes"]
    nums = zone_numbers(ctx["zones"])

    item_list = [item_json(d, ctx, nums) for d in sorted(items.values(), key=lambda d: codes[d["id"]])]
    sources = {}
    for d in items.values():
        kind, src = bp.render_source(d)
        if kind == "file":
            sources[src.stem] = src
    by_cat = defaultdict(list)
    for it in item_list:
        by_cat[it["section"]].append(it)

    weight, rig, ctot = weight_budget(ctx)
    power = power_budget(ctx)
    wf = water_food_budget(ctx)
    plan = ctx["plan"]
    key_figures = {
        "loaded_rig": {"label": "Loaded rig", "value": bf.fmt(round(rig, -1)), "unit": "kg",
                       "note": f"{plan['food_days']}-day trip, essential + recommended", "accent": True},
        "battery": {"label": "House battery", "value": f"{ctx['battery']['nominal_kwh']:.2f}", "unit": "kWh",
                    "note": f"{ctx['battery']['usable_kwh_90pct_dod']} kWh usable", "accent": False},
        "water_days": {"label": "Water", "value": f"{plan['water_l'] / 20:.1f}", "unit": "days",
                       "note": f"{plan['water_l']:g} L at a lean 20 L a day", "accent": False},
        "catalogue_cost": {"label": "All items", "value": f"€{sum(ctot.values()) / 1000:,.0f}k", "unit": "",
                           "note": f"{len(items)} picks, mixed price bases", "accent": False},
    }
    svgs = drawing_svgs(ctx["zones"])
    drawings = {k: {"file": f"drawings/rig_{k}.svg", "viewBox": ctx["zones"]["overview"]["pages"][pid]["viewBox"],
                    "aspect": r(ctx["zones"]["overview"]["pages"][pid]["viewBox"][2]
                                / ctx["zones"]["overview"]["pages"][pid]["viewBox"][3], 4)}
                for k, pid in DRAWINGS.items()}

    cat = {
        "schema": SCHEMA_VERSION, "built": f"{date.today():%Y-%m-%d}",
        "about": "Generated by tools/build_app_data.py from data/items and the catalogue builders. Do not edit.",
        "plan": {k: plan[k] for k in ("occupants_kg", "food_days", "water_l", "fuel_l")},
        "tiers": bg.TIERS,
        "sections": sections_json(ctx, by_cat),
        "items": item_list,
        "drawings": drawings,
        "zones": zones_json(ctx),
        "key_figures": key_figures,
        "budgets": {"weight": weight, "power": power, "water_food": wf},
        "packing": packing_json(ctx, nums),
        "maintenance": maintenance_json(ctx),
    }

    OUT.mkdir(parents=True, exist_ok=True)
    export_images(sources, a.force)
    (OUT / "drawings").mkdir(exist_ok=True)
    for k, s in svgs.items():
        (OUT / f"drawings/rig_{k}.svg").write_text(s, encoding="utf-8")
    (OUT / "catalogue.json").write_text(json.dumps(cat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    errs = checks(cat, ctx, svgs)
    size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
    sz = lambda sub: sum(f.stat().st_size for f in (OUT / sub).glob("*")) / 1e6
    n_pic = sum(1 for it in item_list if it["image"])
    print(f"{len(item_list)} items: {n_pic} rendered ({len(sources)} render files), "
          f"{sum(1 for it in item_list if it['not_pictured'])} not pictured")
    print(f"assets {size / 1e6:.1f} MB in {OUT.relative_to(ROOT)}: renders {sz('renders'):.1f}, thumbs {sz('thumbs'):.1f}, "
          f"catalogue.json {(OUT / 'catalogue.json').stat().st_size / 1e6:.2f}, drawings {sz('drawings'):.2f}")
    if errs:
        print(f"CHECKS FAILED ({len(errs)}):")
        for e in errs:
            print("  " + e)
        sys.exit(1)
    print("checks passed: codes, zones, pictures, packing coverage, drawings, key figures match the budget pages")


if __name__ == "__main__":
    main()
