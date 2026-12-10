"""Build catalogue gear pages (HTML, optional PDF/PNG) from data/items.

Design system: catalogue/DESIGN.md, catalogue/css/catalogue.css, catalogue/zones.json.
Renders: renders/<item-id>.jpg (or .png); a labelled placeholder is used when missing.

  python tools/build_pages.py fridge-freezer            # -> build/pages/fridge-freezer.html
  python tools/build_pages.py fridge-freezer --pdf --png
  python tools/build_pages.py --all

Standard library only. PDF/PNG use the installed Chrome in headless mode.
"""
import argparse, html, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ITEMS = ROOT / "data/items"
CAT_DIR = ROOT / "catalogue"
OUT = ROOT / "build/pages"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")

# Category order = catalogue section order (and the first half of the item code).
CATEGORIES = ["power", "water", "food", "sleep", "vehicle", "recovery", "comms", "astro"]
PRIORITY_RANK = {"essential": 0, "recommended": 1, "optional": 2}
CONFIDENCE = {"sourced": "sourced", "partly_sourced": "partly sourced", "estimate": "estimate"}
E = html.escape


def load_items():
    items = {}
    for f in sorted(ITEMS.glob("*/*.json")):
        if f.name.startswith("_"):
            continue
        d = json.loads(f.read_text(encoding="utf-8"))
        items[d["id"]] = d
    return items


def item_codes(items):
    """03.07 style codes: category index + position by priority, subcategory, name."""
    codes = {}
    for ci, cat in enumerate(CATEGORIES, 1):
        group = [d for d in items.values() if d["category"] == cat and d.get("status") != "cut"]
        group.sort(key=lambda d: (PRIORITY_RANK.get(d["priority"], 9), d.get("subcategory") or "", d["name"]))
        for ii, d in enumerate(group, 1):
            codes[d["id"]] = f"{ci:02d}.{ii:02d}"
    return codes


def category_title(cat):
    f = ITEMS / cat / "_category.json"
    return json.loads(f.read_text(encoding="utf-8"))["title"] if f.exists() else cat.title()


def eur(v):
    return f"\u20ac{v:,.0f}" if v is not None else "price tbc"


def num(v, unit, digits=1):
    return f"{v:,.{digits}f} {unit}" if v is not None else None


# ---- truck locator ----------------------------------------------------------
def side_drawing(viewbox, stroke_mult=2.4, label="Truck locator"):
    """The traced side view as an inline SVG string, cropped to viewbox [x, y, w, h]."""
    svg = (ROOT / "line-drawings/tundra_side.svg").read_text(encoding="utf-8")
    svg = re.sub(r'<rect[^>]*fill="white"/>', "", svg)
    # thicken strokes: the drawing is shown well below its native size
    svg = re.sub(r'stroke-width="([\d.]+)"', lambda m: f'stroke-width="{float(m[1]) * stroke_mult:.2f}"', svg)
    svg = svg.replace('stroke="black"', 'stroke="#16181a"')
    vb = " ".join(map(str, viewbox))
    return re.sub(r'<svg [^>]*>', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="{label}">', svg, count=1)


def ghost_shapes(ghosts, style):
    """A ghost is a rect [x, y, w, h] or a polygon {"points": [[x, y], ...]}."""
    return "".join(
        f'<polygon points="{" ".join(f"{px},{py}" for px, py in g["points"])}" stroke-linejoin="round" {style}/>'
        if isinstance(g, dict) else
        f'<rect x="{g[0]}" y="{g[1]}" width="{g[2]}" height="{g[3]}" rx="4" {style}/>'
        for g in ghosts.values())


def locator(zone_id):
    z = json.loads((CAT_DIR / "zones.json").read_text(encoding="utf-8"))
    svg = side_drawing(z["viewBox"])
    ghosts = ghost_shapes(z["ghosts"], 'fill="none" stroke="#8a8f95" stroke-width="2" stroke-dasharray="7 6"')
    zone = z["zones"].get(zone_id, {"label": zone_id, "rect": None})
    hl = ""
    if zone["rect"]:
        x, y, w, h = zone["rect"]
        hl = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#e8590c" fill-opacity=".22" '
              f'stroke="#e8590c" stroke-width="3.5"/>')
    svg = svg.replace("<g ", ghosts + hl + "<g ", 1)
    return svg, zone["label"]


# ---- hero -------------------------------------------------------------------
RENDER_PLAN = json.loads((ROOT / "data/render_plan.json").read_text(encoding="utf-8"))


def _hero_text(line1, line2=""):
    sub = (f'<text x="300" y="198" text-anchor="middle" font-family="Consolas" font-size="11" '
           f'fill="#8a8f95">{E(line2)}</text>') if line2 else ""
    return (f'<svg viewBox="0 0 600 340" width="70%"><text x="300" y="175" text-anchor="middle" '
            f'font-family="Consolas" font-size="14" fill="#6d7278">{E(line1)}</text>{sub}</svg>')


def render_source(item):
    """("file", Path) for the item's render or the shared one named in data/render_plan.json,
    ("none", reason) when not pictured, ("pending", None) when the file is missing."""
    iid = item["id"]
    if iid in RENDER_PLAN["no_render"]:
        return "none", RENDER_PLAN["no_render"][iid]
    src = RENDER_PLAN["shared"].get(iid, iid)
    for ext in ("jpg", "png"):
        f = ROOT / "renders" / f"{src}.{ext}"
        if f.exists():
            return "file", f
    return "pending", None


def hero(item):
    """Render file, else the shared render named in data/render_plan.json, else a text panel."""
    kind, src = render_source(item)
    if kind == "none":
        return _hero_text("NOT PICTURED", src)
    if kind == "file":
        return f'<img src="{src.as_uri()}" alt="{E(item["pick"].get("model") or item["name"])}">'
    return _hero_text("RENDER PENDING")


# ---- spec rows ----------------------------------------------------------------
def spec_rows(item):
    page, p = item.get("page", {}), item["pick"]
    if page.get("specs"):
        return [(r["label"], r["value"], r.get("note") or "") for r in page["specs"]]
    pw = p.get("power") or {}
    rows = [
        ("Weight", num(p.get("weight_kg"), "kg"), "each" if item.get("quantity", 1) > 1 else ""),
        ("Size", p.get("dimensions_mm"), "mm"),
        ("Volts", num(pw.get("voltage_v"), "V", 0), ""),
        ("Storage", num(pw.get("capacity_wh"), "Wh", 0), ""),
        ("Output", num(pw.get("output_w"), "W", 0), ""),
        ("Draw", num(pw.get("draw_w"), "W", 0), "typical"),
        ("Energy", num(pw.get("daily_wh"), "Wh/day", 0), ""),
    ]
    if item.get("quantity", 1) > 1:
        rows.append(("Qty", str(item["quantity"]), ""))
    return [r for r in rows if r[1]]


def euro(text):
    """Catalogue voice prints amounts as €1,099; the research text says EUR 1,099."""
    return re.sub(r"\bEUR (?=\d)", "€", text)


def page_text(item):
    """The page copy: the page block where set, else the research fields (data/SCHEMA.md)."""
    page, p = item.get("page", {}), item["pick"]
    ru = item.get("runner_up")
    return {
        "make": p.get("make") or "",
        "model": page.get("model") or p.get("model") or item["name"],
        "subtitle": page.get("subtitle") or item["name"],
        "purpose": page.get("purpose") or item["purpose"],
        "why_this_one": page.get("why_this_one") or item["why_this_one"],
        "install": page.get("install") or " ".join(x for x in (item["location"].get("notes"), item.get("install_notes")) if x),
        "runner_up": page.get("runner_up") or (
            f"{ru.get('make') or ''} {ru.get('model') or ''}: {ru.get('why') or ''}".strip() if ru else ""),
        "data_note": page.get("data_note") or "",
    }


def dims_caption(item):
    """Hero caption: dimensions and unit weight, e.g. '520 × 269 × 220 mm · 26.3 kg'."""
    p = item["pick"]
    return " \u00b7 ".join(x for x in (f"{p['dimensions_mm'].replace(' x ', ' \u00d7 ')} mm" if p.get("dimensions_mm") else None,
                                         num(p.get("weight_kg") or None, "kg")) if x)


def price_info(item):
    """Price as printed: value ('€1,167', 'Free', 'Included', 'price tbc'), the basis line under it, the quantity suffix."""
    page, p = item.get("page", {}), item["pick"]
    basis = {"incl_vat": "incl. VAT", "ex_vat": "ex VAT", "converted_usd": "from USD", "converted_gbp": "from GBP"}.get(p.get("price_basis"), "")
    when = re.search(r"(\w{3}) (20\d\d)", p.get("price_source") or "")
    price_b = " \u00b7 ".join(x for x in (basis, f"{when[1]} {when[2]}" if when else None) if x)
    price_v = eur(p.get("price_eur"))
    if p.get("price_eur") == 0:   # no price of its own: free, or priced in the camper or another item
        free = "open source" in (p.get("price_source") or "").lower()
        price_v = "Free" if free else "Included"
        price_b = page.get("price_note") or ("open source" if free else "with the camper")
    qty = f" \u00d7 {item['quantity']}" if item.get("quantity", 1) > 1 else ""
    return {"value": price_v, "basis": price_b, "qty": qty}


def render_page(item, code, css):
    page, p = item.get("page", {}), item["pick"]
    t = page_text(item)
    make, model, subtitle = t["make"], t["model"], t["subtitle"]
    sections = [("What it\u2019s for", t["purpose"]), ("Why this one", t["why_this_one"]), ("Install & mounting", t["install"])]
    runner = t["runner_up"]

    rows = "".join(f'<tr><td class="k">{E(k)}</td><td class="v">{E(v)}{f"<small>{E(n)}</small>" if n else ""}</td></tr>'
                   for k, v, n in spec_rows(item))
    secs = "".join(f'<div class="sec"><h2>{h}</h2><p>{E(euro(t))}</p></div>' for h, t in sections if t)
    loc_svg, loc_label = locator(item["location"]["zone"])
    loc_cap = f"<b>{loc_label}.</b>"

    pri = item["priority"]
    tags = f'<span class="tag {pri}">{pri}</span>'
    dims = dims_caption(item)
    pr = price_info(item)
    price_v, price_b, qty = pr["value"], pr["basis"], pr["qty"]
    note = f'<div class="note"><b>Data notes.</b> {E(euro(page["data_note"]))}</div>' if page.get("data_note") else ""
    foot_l = " \u00b7 ".join(x for x in (p.get("price_source"), f"Part no. {p['part_number']}" if p.get("part_number") else None,
                                          f"Data: {CONFIDENCE.get(item['confidence'], item['confidence'])}") if x)
    h1_cls = ' class="long"' if len(model) > 22 else ""

    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>{E(code)} {E(make)} {E(model)}</title><style>{css}</style></head><body>
<article class="page">
  <header class="head"><span><span class="code">{code}</span>{E(category_title(item['category']))}</span><span class="tags">{tags}</span></header>
  <figure class="hero">{hero(item)}<span class="dim">{E(dims)}</span></figure>
  <div class="title">
    <div><div class="make">{E(make)}</div><h1{h1_cls}>{E(model)}</h1><div class="sub">{E(subtitle)}</div></div>
    <div class="price"><div class="v">{price_v}{qty}</div><div class="b">{E(price_b)}</div></div>
  </div>
  <div class="grid">
    <div>{secs}{f'<div class="ru"><b>Runner-up.</b> {E(euro(runner))}</div>' if runner else ''}{note}</div>
    <aside><table class="spec">{rows}</table><div class="loc">{loc_svg}<div class="cap">{loc_cap}</div></div></aside>
  </div>
  <footer class="foot"><span>{E(euro(foot_l))}</span><span class="mono">{E(item['id'])}</span></footer>
</article></body></html>"""


def chrome(args):
    subprocess.run([str(CHROME), "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--allow-file-access-from-files", *args], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--png", action="store_true", help="screenshot at 1.5x (1191 x 1685 px)")
    a = ap.parse_args()
    items = load_items()
    ids = sorted(items) if a.all else a.ids
    if not ids:
        ap.error("give item ids or --all")
    codes = item_codes(items)
    css = (CAT_DIR / "css/catalogue.css").read_text(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    for i in ids:
        if i not in items:
            sys.exit(f"unknown item id: {i}")
        f = OUT / f"{i}.html"
        f.write_text(render_page(items[i], codes[i], css), encoding="utf-8")
        if a.pdf:
            chrome(["--no-pdf-header-footer", f"--print-to-pdf={f.with_suffix('.pdf')}", f.as_uri()])
        if a.png:
            chrome(["--force-device-scale-factor=1.5", "--window-size=794,1123", f"--screenshot={f.with_suffix('.png')}", f.as_uri()])
        print(f"{codes[i]} {i} -> {f.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
