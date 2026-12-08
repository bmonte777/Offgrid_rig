"""Validate item data files and print per-category totals.

Usage: python tools/check_items.py [category ...]
Standard library only. See data/SCHEMA.md for the format.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "data" / "items"
ZONES = {
    "engine_bay", "front_bumper", "roofline_front", "cab_front", "cab_rear",
    "underbody", "bed_front", "bed_rear", "canopy_wall_left", "canopy_wall_right",
    "canopy_roof", "rooftop_tent", "awning_side", "tailgate", "rear_hitch", "carried",
}
REQUIRED = ["id", "category", "subcategory", "name", "quantity", "priority", "purpose",
            "why_this_one", "pick", "location", "install_notes", "runner_up",
            "confidence", "gaps", "sources"]
ENUMS = {
    "priority": {"essential", "recommended", "optional"},
    "confidence": {"sourced", "partly_sourced", "estimate"},
}
OPTIONAL_ENUMS = {
    "status": {"candidate", "locked", "cut"},
    "carry": {"truck", "trailer"},
}
PRICE_BASIS = {"incl_vat", "ex_vat", "converted_usd", "converted_gbp", None}
POWER_KEYS = {"voltage_v", "capacity_wh", "output_w", "draw_w", "daily_wh"}


def check(path):
    errs = []
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        return None, [f"invalid JSON: {e}"]
    for k in REQUIRED:
        if k not in d:
            errs.append(f"missing '{k}'")
    for k, allowed in ENUMS.items():
        if k in d and d[k] not in allowed:
            errs.append(f"{k}={d[k]!r} not in {sorted(allowed)}")
    for k, allowed in OPTIONAL_ENUMS.items():
        if k in d and d[k] not in allowed:
            errs.append(f"{k}={d[k]!r} not in {sorted(allowed)}")
    if d.get("id") != path.stem:
        errs.append(f"id {d.get('id')!r} != filename {path.stem!r}")
    if d.get("category") != path.parent.name:
        errs.append(f"category {d.get('category')!r} != folder {path.parent.name!r}")
    pick = d.get("pick") or {}
    if pick.get("price_basis") not in PRICE_BASIS:
        errs.append(f"price_basis {pick.get('price_basis')!r} invalid")
    power = pick.get("power")
    if not isinstance(power, dict) or set(power) != POWER_KEYS:
        errs.append(f"pick.power must have exactly keys {sorted(POWER_KEYS)}")
    zone = (d.get("location") or {}).get("zone")
    if zone not in ZONES:
        errs.append(f"location.zone {zone!r} not a known zone")
    if not isinstance(d.get("quantity"), (int, float)):
        errs.append("quantity must be a number")
    return d, errs


def main(cats):
    folders = sorted(p for p in ROOT.iterdir() if p.is_dir()) if ROOT.exists() else []
    if cats:
        folders = [f for f in folders if f.name in cats]
    grand_w = grand_p = 0.0
    bad = 0
    for folder in folders:
        items = sorted(p for p in folder.glob("*.json") if not p.name.startswith("_"))
        if not (folder / "_category.json").exists():
            print(f"[{folder.name}] WARNING: no _category.json")
        w = p = 0.0
        no_w, no_p = [], []
        print(f"\n== {folder.name} ({len(items)} items) ==")
        for path in items:
            d, errs = check(path)
            if errs:
                bad += 1
                print(f"  ERROR {path.name}: " + "; ".join(errs))
            if not d:
                continue
            q = d.get("quantity") or 1
            pick = d.get("pick") or {}
            wk, pe = pick.get("weight_kg"), pick.get("price_eur")
            w += (wk or 0) * q
            p += (pe or 0) * q
            if wk is None:
                no_w.append(d["id"])
            if pe is None:
                no_p.append(d["id"])
            flag = ("CUT " if d.get("status") == "cut" else "") + ("T " if d.get("carry") == "trailer" else "")
            print(f"  {flag}{d.get('priority','?')[:3]:3} {d.get('confidence','?')[:6]:6} "
                  f"{q:>3}x {str(wk):>7} kg  {str(pe):>9} EUR  {d['id']}")
        print(f"  -- weight {w:.1f} kg (known only), cost {p:,.0f} EUR (known only)")
        if no_w:
            print(f"  -- no weight: {', '.join(no_w)}")
        if no_p:
            print(f"  -- no price: {', '.join(no_p)}")
        grand_w += w
        grand_p += p
    print(f"\nTOTAL known weight {grand_w:.1f} kg, known cost {grand_p:,.0f} EUR, files with errors: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
