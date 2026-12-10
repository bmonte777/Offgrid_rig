"""Build the catalogue's framing pages: contents, how to read, section dividers,
packing checklist and maintenance schedule.

  python tools/build_matter.py                       # all pages -> build/pages/<page>.html
  python tools/build_matter.py contents --pdf --png

Pages
  contents            front: what is where, with PDF page numbers (book order below)
  how-to-read         front 0.0: page anatomy on a live mini copy of the pilot page, codes, tiers, figures
  section-01 .. 08    one divider per gear category: intro, key points, figures, where it lives, item index
  packing-1, -2, -3   back 9.1: every item by stowage zone with a tick box (outside, camper, loose);
                      fill-up and walk-round lists
  maintenance         back 9.2: tasks by interval from data/maintenance.json, with item codes

Copy lives in catalogue/sections.json (divider intros) and data/maintenance.json;
counts, weights and prices come from the item files. book_order() is the one
place the page order of the PDF is set; tools/build_book.py uses it.
Design system: catalogue/DESIGN.md. Standard library only.
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import budget as bg            # noqa: E402
import build_front as bf       # noqa: E402
import build_pages as bp       # noqa: E402

ROOT = bp.ROOT
E = bp.E
BUILD = ROOT / "build"
FRONT = bf.PAGES                               # 0.1-0.6, built by build_front.py
SECTION_PAGES = [f"section-{i:02d}" for i in range(1, len(bp.CATEGORIES) + 1)]
PACKING = ["packing-1", "packing-2", "packing-3"]
PILOT = "fridge-freezer"                       # the approved pilot page, shown in miniature on how-to-read
OUTSIDE = ["front_bumper", "engine_bay", "roofline_front", "cab_front", "cab_rear", "underbody", "tray_deck",
           "tray_boxes", "tray_rear", "rear_hitch", "camper_roof", "camper_wall_left", "camper_wall_right",
           "awning_side"]
INSIDE = ["camper_body", "camper_cabover", "camper_front", "camper_rear"]


# ---- data ----------------------------------------------------------------------
def load():
    items = {k: v for k, v in bp.load_items().items() if v.get("status") != "cut"}
    return items, bp.item_codes(items)


def by_category(items, codes):
    out = defaultdict(list)
    for d in sorted(items.values(), key=lambda d: codes[d["id"]]):
        out[d["category"]].append(d)
    return out


def book_order(items=None, codes=None):
    """[(page id, path relative to build/)] in PDF order: cover, contents, how to read, overview and
    budgets, then per category its divider and gear pages, then the back matter."""
    if items is None:
        items, codes = load()
    cats = by_category(items, codes)
    order = [("cover", "cover/cover.html"), ("contents", "pages/contents.html"), ("how-to-read", "pages/how-to-read.html")]
    order += [(p, f"pages/{p}.html") for p in FRONT]
    for i, cat in enumerate(bp.CATEGORIES):
        order.append((SECTION_PAGES[i], f"pages/{SECTION_PAGES[i]}.html"))
        order += [(d["id"], f"pages/{d['id']}.html") for d in cats[cat]]
    order += [(p, f"pages/{p}.html") for p in PACKING + ["maintenance"]]
    return order


def sums(ds):
    w = sum(x for x in (bg.line_weight(d) for d in ds) if x is not None)
    p = sum(x for x in (bg.line_price(d) for d in ds) if x is not None)
    return w, p


def tier_counts(ds):
    c = Counter(d["priority"] for d in ds)
    return [c[t] for t in bf.TIERS]


# ---- page shell ------------------------------------------------------------------
def shell(pid, code, section, title, body, css, foot, sub="", cls=""):
    head_title = f'<div class="fm-title"><h1>{E(title)}</h1>{f"<div class=sub>{sub}</div>" if sub else ""}</div>' if title else ""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>{E(code)} {E(title or section)}</title><style>{css}</style></head><body>
<article class="page {cls}">
  <header class="head"><span><span class="code">{code}</span>{E(section)}</span><span class="tags"></span></header>
  {head_title}
  <div class="fm-body">{body}</div>
  <footer class="foot"><span>{E(foot)}</span><span class="mono">{pid}</span></footer>
</article></body></html>"""


# ---- contents --------------------------------------------------------------------
def contents(items, codes, css, foot):
    order = book_order(items, codes)
    pno = {pid: i + 1 for i, (pid, _) in enumerate(order)}
    cats = by_category(items, codes)
    zones = json.loads((bp.CAT_DIR / "zones.json").read_text(encoding="utf-8"))
    ovp = zones["overview"]["pages"]
    titles = {"budget-weight": ("0.4", "Weight and cost"), "budget-power": ("0.5", "Power"),
              "budget-water-food": ("0.6", "Water and food")}
    titles.update({p: (c["code"], c["title"]) for p, c in ovp.items()})

    def row(code, name, page, extra="", cls=""):
        return (f'<div class="toc-row {cls}"><span class="c">{code}</span><span class="n">{name}</span>'
                f'<span class="dots"></span><span class="p">{page}</span></div>{extra}')

    front = row("", "Cover", pno["cover"]) + row("0.0", "How to read this catalogue", pno["how-to-read"])
    front += "".join(row(titles[p][0], E(("Rig overview: " if p.startswith("overview") else "Budget: ") + titles[p][1]), pno[p])
                     for p in FRONT)
    secs = ""
    for i, cat in enumerate(bp.CATEGORIES):
        ds = cats[cat]
        first, last = pno[SECTION_PAGES[i]], pno[ds[-1]["id"]]
        e, r, o = tier_counts(ds)
        subs = sorted({d.get("subcategory") or "" for d in ds} - {""})
        info = (f'<div class="toc-info"><span class="mono">{codes[ds[0]["id"]]}-{codes[ds[-1]["id"]]}</span>'
                f' · {len(ds)} items: {e} essential, {r} recommended, {o} optional'
                f'<div class="toc-subs">{" · ".join(E(s) for s in subs)}</div></div>')
        secs += f'<div class="toc-sec">{row(f"{i + 1:02d}", E(bp.category_title(cat)), f"{first}-{last}", info, "big")}</div>'
    back = row("9.1", "Packing checklist", f'{pno[PACKING[0]]}-{pno[PACKING[-1]]}') + row("9.2", "Maintenance schedule", pno["maintenance"])
    body = (f'<div class="toc"><h2>Front matter</h2>{front}</div>'
            f'<div class="toc"><h2>Gear, by section</h2>{secs}</div>'
            f'<div class="toc"><h2>Back matter</h2>{back}</div>'
            f'<p class="fm-note">Page numbers are PDF page numbers ({len(order)} pages). Every gear page carries its item code in '
            f'orange in the running head: the first two digits are the section, so <span class="mono">03.12</span> is item 12 of '
            f'section 03. Within a section, items run essential first, then recommended, then optional.</p>')
    return shell("contents", "", "Gear catalogue", "Contents", body, css, foot, cls="toc-page")


# ---- how to read ---------------------------------------------------------------------
ANATOMY = [   # (number, x mm, y mm on the full page, label, text)
    (1, 6, 15, "Running head", "Item code in orange, section, and the priority tag on the right."),
    (2, 6, 76, "Hero render", "Studio render of the pick, all on the same grey sweep and lighting. Caption: size and weight per unit."),
    (3, 6, 146, "Title block", "Make, model and a one-line description of the item."),
    (4, 204, 152, "Price", "Per unit in euro, with its basis and month; × 2 or more means the quantity carried."),
    (5, 6, 180, "What it's for, why this one, install", "The job it does, why it beat the others, and how and where it is mounted."),
    (6, 6, 258, "Runner-up and data notes", "The best alternative and when to choose it; caveats and estimates in small grey type."),
    (7, 128.5, 176, "Spec table", "Key figures: weight, size, power draw or capacity, and the item's own specs."),
    (8, 204, 257, "Truck locator", "Where it rides: its zone in orange on the side view, the camper and tray dashed."),
    (9, 6, 283, "Footer", "Price source, part number, data confidence, and the item id used in the data files."),
]


def how_to_read(items, codes, css, foot):
    n = len(items)
    basis = Counter(d["pick"].get("price_basis") for d in items.values())
    conf = Counter(d["confidence"] for d in items.values())
    tiers = Counter(d["priority"] for d in items.values())
    rp = bp.RENDER_PLAN
    s = 0.45
    marks = "".join(f'<span class="am" style="left:{x * s:.1f}mm;top:{y * s:.1f}mm">{k}</span>' for k, x, y, _, _ in ANATOMY)
    legend = "".join(f'<li><span class="am">{k}</span><div><b>{E(lbl)}</b>{E(t)}</div></li>' for k, _, _, lbl, t in ANATOMY)
    mini = (f'<div class="mini"><iframe src="{PILOT}.html" scrolling="no" tabindex="-1"></iframe>{marks}</div>')
    blocks = [
        ("What this is",
         f"A guide to what is available for an overland Toyota Tundra that can keep a family of four self-sufficient for one to three "
         f"months, and that also suits weekend trips and astrophotography. It is an option set, not one build: {n} items, one top "
         f"pick each with a runner-up, so a real build can take what it needs."),
        ("Item codes",
         f'<span class="mono">05.03</span> is section 05, item 3. Sections run power, water, food, sleep, vehicle, recovery, comms, '
         f"astro; within a section, essential items come first. The overview drawings, budgets and checklists use the same codes."),
        ("Priority",
         f'<span class="tag essential">essential</span> {tiers["essential"]} items the rig should not leave without. '
         f'<span class="tag">recommended</span> {tiers["recommended"]} that make long stays work. '
         f'<span class="tag optional">optional</span> {tiers["optional"]} extras for particular trips or seasons.'),
        ("Prices",
         f"Euro per unit, as listed at the month shown. {basis['incl_vat']} prices include VAT, {basis['ex_vat']} are ex VAT, and "
         f"{basis['converted_usd'] + basis['converted_gbp']} are converted from US dollars or pounds without shipping or import costs. "
         f"Parts that come with the camper read Included."),
        ("Weights",
         "Per unit. Vehicle parts that replace a stock part count only the net change. The budget pages add every line "
         "(weight × quantity) to show the loaded rig."),
        ("Data confidence",
         f"Each footer says how firm the figures are: sourced ({conf['sourced']} items, price and weight from cited pages), partly "
         f"sourced ({conf['partly_sourced']}, some figures from search results) or estimate ({conf['estimate']}, mostly calculated "
         f"or from background knowledge)."),
        ("Zones",
         "Every item has one zone: on the truck, the tray and its under-tray boxes, the camper shell or inside the camper, or "
         "carried loose. The overview pages number the zones; the packing checklist follows them."),
        ("Not pictured",
         f"Software, allowances and supermarket consumables have no render ({len(rp['no_render'])} items); the page says why. "
         f"{len(rp['shared'])} items share a render with the same product on another page."),
    ]
    text = "".join(f'<div class="hb"><h2>{h}</h2><p>{t}</p></div>' for h, t in blocks)
    body = (f'<div class="anat">{mini}<div><h2>Anatomy of a gear page</h2><ol class="alist">{legend}</ol></div></div>'
            f'<div class="hblocks">{text}</div>')
    return shell("how-to-read", "0.0", "Gear catalogue", "How to read this catalogue", body, css, foot,
                 sub="One item per page, with the same layout throughout. Front matter shows the whole rig; each section opens "
                     "with a divider; the checklists close the book.")


# ---- section dividers ---------------------------------------------------------------
def divider(i, cat, ds, codes, copy, zones, css, foot):
    num = f"{i + 1:02d}"
    e, r, o = tier_counts(ds)
    w, p = sums(ds)
    camper = next((d for d in ds if d["id"] == bf.CAMPER_ID), None)
    w_note = "camper included" if camper else "all tiers, × quantity"
    tiles = bf.kpis([
        ("Items", str(len(ds)), "", f'<span class="mono">{codes[ds[0]["id"]]}-{codes[ds[-1]["id"]]}</span>', True),
        ("Essential · rec. · optional", f"{e} · {r} · {o}", "", "by priority tier", False),
        ("Weight, all items", bf.fmt(w), "kg", E(w_note), False),
        ("Price, all items", f"€{bf.fmt(p)}", "", "picks only, × quantity", False),
    ])
    zs = sorted({d["location"]["zone"] for d in ds} - {"carried"})
    if "camper_body" in zs and len([z for z in zs if z.startswith("camper_")]) > 1:
        zs.remove("camper_body")   # the whole-camper zone would hide the camper zones inside it
    loose = sum(d["location"]["zone"] == "carried" for d in ds)
    cfg = zones["overview"]["pages"]["overview-outside"]
    draw = bf.drawing(cfg, zones, {}, zs, set())
    cap = (f"Shaded: the zones where this section's gear is mounted or stowed."
           + (f" {loose} items are carried loose and not shown." if loose else ""))
    pts = "".join(f"<li>{E(t)}</li>" for t in copy["points"])
    idx = "".join(f'<li><span class="t {d["priority"]}"></span><span class="c">{codes[d["id"]]}</span>'
                  f'<span>{E(bf.short(d["name"]))}</span></li>' for d in ds)
    body = (f'<div class="dv-top"><div class="dv-num">{num}</div>'
            f'<div><h1 class="dv-h{" long" if len(bp.category_title(cat)) > 26 else ""}">{E(bp.category_title(cat))}</h1><p class="dv-intro">{E(copy["intro"])}</p>'
            f'<ul class="dv-pts">{pts}</ul></div></div>'
            f'{tiles}'
            f'<div class="draw">{draw}<div class="cap"><span>{E(cap)}</span></div></div>'
            f'<div class="fm-sec dv-idx"><h2>In this section</h2><div class="cap" style="margin-bottom:1.4mm">{bf.tier_key()}</div>'
            f'<ul class="idx{" long" if len(ds) > 30 else ""}">{idx}</ul></div>')
    return shell(SECTION_PAGES[i], num, "Section", "", body, css, foot, cls="divider")


# ---- packing checklist ----------------------------------------------------------------
def check_card(label, ds, codes, n=None, notes=False):
    lis = "".join(
        f'<li class="{"opt" if d["priority"] == "optional" else ""}"><span class="ck"></span><span class="c">{codes[d["id"]]}</span>'
        f'<span>{E(bf.short(d["name"]))}{f" <b>× {d["quantity"]}</b>" if d.get("quantity", 1) > 1 else ""}'
        + (f'<small>{E(d["location"]["notes"])}</small>' if notes and d["location"].get("notes") else "")
        + "</span></li>" for d in ds)
    mk = f'<span class="mk">{n}</span>' if n else ""
    return f'<div class="zc"><div class="zh">{mk}<b>{E(label)}</b><span class="ct">{len(ds)}</span></div><ul>{lis}</ul></div>'


def pre_trip_lists(plan):
    """Fill-and-charge and walk-round lists for the packing checklist."""
    fill = [
        f"Fresh water: {bf.fmt(plan['water_l'], 1)} L (camper tank and jerrycan); bladders filled for dry legs",
        f"Truck fuel tank full; {bf.fmt(plan['fuel_l'])} L in the fuel cans",
        f"Heater tank: {bf.HEATER_TANK_L} L of diesel",
        "Propane: both camper bottles and the 11 kg cylinder",
        f"Food for {plan['food_days']} days, repacked into the boxes",
        "House battery at 100 %; every power bank, light and tool charged",
        "Tyre pressures set for the road, spare included",
        "Cassette and grey water containers empty and rinsed",
    ]
    walk = [
        "Roof down and latched, fabric tucked in",
        "Roof vent, windows and hatches closed",
        "Awning rolled and strapped",
        "Fridge door locked, cupboards latched, loose kit stowed",
        "Gas off at the bottles; heater off",
        "Shore lead and fill hose packed",
        "Under-tray boxes locked; steps and table stowed",
        "Antennas and Starlink down or stowed",
        "Walk round: lights, tyres, nothing left on the ground",
    ]
    return fill, walk


def packing(items, codes, zones, plan, css, foot):
    by = bf.zone_items(items, codes)
    numbers = {z: k + 1 for k, z in enumerate(OUTSIDE + INSIDE + ["carried"])}
    key = ('<span class="key"><span class="ck"></span>tick when loaded or checked</span>'
           '<span class="key"><span class="mk">1</span>zone number, as on the overview pages</span>'
           '<span class="key" style="color:#8a8f95">grey: optional, tick only if fitted</span>')
    head = f'<div class="draw" style="background:none;padding:0"><div class="cap" style="margin:0">{key}</div></div>'
    cards = lambda zs: "".join(check_card(zones["zones"][z]["label"], by[z], codes, numbers[z]) for z in zs if by[z])
    n_out, n_in = (sum(len(by[z]) for z in zs) for zs in (OUTSIDE, INSIDE))
    p1 = shell("packing-1", "9.1", "Back matter", "Packing checklist: truck, tray and camper shell",
               head + f'<div class="zones chk">{cards(OUTSIDE)}</div>', css, foot,
               sub=f"Every item by the zone it rides in, over three pages: here the {n_out} items on the truck, the tray and its "
                   f"boxes and the outside of the camper. Make a copy for each trip.")
    p2 = shell("packing-2", "9.1", "Back matter", "Packing checklist: inside the camper",
               head + f'<div class="zones chk">{cards(INSIDE)}</div>', css, foot,
               sub=f"Zones {numbers[INSIDE[0]]}-{numbers[INSIDE[-1]]}: the {n_in} items fitted to or stowed in the camper, from the "
                   f"cabover bed to the galley cupboards.")

    groups = defaultdict(list)
    for d in by["carried"]:
        groups[d["category"]].append(d)
    c2 = "".join(check_card(bp.category_title(c), groups[c], codes) for c in bp.CATEGORIES if groups[c])
    fill, walk = pre_trip_lists(plan)
    li = lambda xs: "".join(f'<li><span class="ck"></span><span>{E(x)}</span></li>' for x in xs)
    side = (f'<div class="zc"><div class="zh"><b>Fill and charge</b></div><ul class="plain">{li(fill)}</ul></div>'
            f'<div class="zc"><div class="zh"><b>Walk-round before driving off</b></div><ul class="plain">{li(walk)}</ul></div>')
    body = (head + f'<div class="pk2"><div class="zones chk two">{c2}</div><div class="zones chk one">{side}</div></div>')
    p3 = shell("packing-3", "9.1", "Back matter", "Packing checklist: loose kit", body, css, foot,
               sub=f"Zone {numbers['carried']}, carried loose: {len(by['carried'])} items by section (page 0.3 says where each one rides). "
                   f"Fill-up figures are the standard load from the trip plan.")
    return {"packing-1": p1, "packing-2": p2, "packing-3": p3}


# ---- maintenance -------------------------------------------------------------------
MAINT_NOTE = ("Toyota schedule as compiled by owners from the maintenance guide of a 2023 petrol Tundra; "
              "the hybrid figures are not confirmed, and miles are converted and rounded. The rig runs heavy on dirt, so the "
              "severe-use intervals apply. Unmarked tasks are general practice for this kind of gear, from the item data where it "
              "gives one: where a maker's manual differs, the manual wins. Small grey codes are the items each task covers.")


def maintenance(items, codes, css, foot):
    m = json.loads((ROOT / "data/maintenance.json").read_text(encoding="utf-8"))
    missing = sorted({i for t in m["tasks"] for i in t["items"]} - set(items))
    if missing:
        sys.exit(f"data/maintenance.json names unknown items: {missing}")
    cards = ""
    for g in m["groups"]:
        rows = ""
        for t in (t for t in m["tasks"] if t["when"] == g["id"]):
            cs = " ".join(sorted(codes[i] for i in t["items"]))
            mark = '<sup>T</sup>' if t["basis"] == "toyota" else ""
            rows += f'<li><span class="ck"></span><span>{E(t["task"])}{mark}{f"<small>{cs}</small>" if cs else ""}</span></li>'
        cards += f'<div class="zc"><div class="zh"><b>{E(g["title"])}</b></div><ul class="plain">{rows}</ul></div>'
    note = f'<p class="fm-note"><b>T</b> {MAINT_NOTE}</p>'
    body = f'<div class="zones mt">{cards}</div>{note}'
    return shell("maintenance", "9.2", "Back matter", "Maintenance schedule", body, css, foot,
                 sub="What to check and service, from the last evening before a trip to the truck's distance intervals.")


# ---- main ------------------------------------------------------------------------
PAGES = ["contents", "how-to-read"] + SECTION_PAGES + PACKING + ["maintenance"]


def build_all():
    items, codes = load()
    zones = json.loads((bp.CAT_DIR / "zones.json").read_text(encoding="utf-8"))
    plan = json.loads(bg.PLAN.read_text(encoding="utf-8"))
    copy = json.loads((bp.CAT_DIR / "sections.json").read_text(encoding="utf-8"))
    css = (bp.CAT_DIR / "css/catalogue.css").read_text(encoding="utf-8")
    foot = f"Built from the item data by tools/build_matter.py · {date.today():%d %b %Y}"
    cats = by_category(items, codes)
    pages = {"contents": contents(items, codes, css, foot), "how-to-read": how_to_read(items, codes, css, foot)}
    for i, cat in enumerate(bp.CATEGORIES):
        pages[SECTION_PAGES[i]] = divider(i, cat, cats[cat], codes, copy[cat], zones, css, foot)
    pages.update(packing(items, codes, zones, plan, css, foot))
    pages["maintenance"] = maintenance(items, codes, css, foot)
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
            bp.chrome(["--force-device-scale-factor=1.5", "--window-size=794,1123", "--virtual-time-budget=8000",
                       f"--screenshot={f.with_suffix('.png')}", f.as_uri()])
        print(f"{pid} -> {f.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
