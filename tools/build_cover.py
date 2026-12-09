"""Catalogue cover concepts (Task 13). Builds A4 cover pages into build/cover/.

  python tools/build_cover.py              # all concepts -> build/cover/<concept>.html (+ .png with --png)
  python tools/build_cover.py drawing --pdf

Concepts (the user picks one; the rest are dropped):
  drawing   engineering drawing sheet: the rig side view with a drawing title block
  contact   contact sheet: a grid of hero renders under the title
  figures   key figures: the rig in six numbers, small drawing below
  annotated the rig drawing with the eight gear sections called out on leader lines
  night     dark night-sky cover: white line drawing under a star field (astro nod)

Design system: catalogue/DESIGN.md. Standard library only; PNG/PDF through the installed Chrome.
"""
import argparse, json, random, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pages as bp  # noqa: E402

ROOT = bp.ROOT
OUT = ROOT / "build/cover"
E = bp.E
CONCEPTS = ["drawing", "contact", "figures", "annotated", "night"]
EDITION = "2026 edition"
SHORT_CAT = {"power": "Power & electrical", "water": "Water, hygiene & waste", "food": "Food, fridge & kitchen",
             "sleep": "Sleep, shelter & climate", "vehicle": "Vehicle mods", "recovery": "Recovery, tools & spares",
             "comms": "Comms, safety & medical", "astro": "Astrophotography"}


# ---- data ---------------------------------------------------------------------
def facts(items):
    """Cover figures, from the item files where they hold them (BRIEF.md figures otherwise)."""
    bat = items.get("house-battery")
    kwh = (bat["pick"]["power"]["capacity_wh"] * bat.get("quantity", 1) / 1000) if bat else None
    roof = items.get("roof-solar-panels", {}).get("pick", {}).get("power", {}).get("output_w") or 500
    return {
        "items": len(items),
        "sections": len(bp.CATEGORIES),
        "kwh": f"{kwh:.2f}".rstrip("0").rstrip(".") if kwh else "7.68",
        "solar_w": int(roof),
        "crew": "2 + 2",
        "autonomy": "1-3",
        "rig_t": "4.3",     # BRIEF.md task 8 / budget-weight page: loaded rig about 4.3 t
    }


# ---- drawing --------------------------------------------------------------------
def rig_svg(viewbox, stroke="#16181a", fill="#ffffff", mult=2.0, extra=""):
    """The traced Tundra side view with the camper, tray and boxes drawn over it (as on page 0.1)."""
    z = json.loads((bp.CAT_DIR / "zones.json").read_text(encoding="utf-8"))
    s = bp.side_drawing(viewbox, stroke_mult=mult, label="Toyota Tundra with pop-up flatbed camper")
    s = s.replace('stroke="#16181a"', f'stroke="{stroke}"')
    g = z["ghosts"]
    sw = 1.3 * mult
    shapes = bp.ghost_shapes({"camper": g["camper"]}, f'fill="{fill}" stroke="{stroke}" stroke-width="{sw:.2f}"')
    shapes += bp.ghost_shapes({k: g[k] for k in ("tray", "tray_boxes")},
                              f'fill="{fill}" stroke="{stroke}" stroke-width="{sw * .85:.2f}"')
    # camper detail lines: pop-up roof seam, door, window, so the box reads as a camper
    d = (f'<g fill="none" stroke="{stroke}" stroke-width="{sw * .6:.2f}" stroke-linecap="round">'
         f'<line x1="168" y1="470" x2="818" y2="470"/>'
         f'<rect x="204" y="590" width="120" height="70" rx="6"/>'
         f'<rect x="640" y="482" width="130" height="46" rx="6"/>'
         f'<line x1="566" y1="553" x2="566" y2="707"/></g>')
    return s.replace("</svg>", shapes + d + extra + "</svg>")


SHEET_VB = [95, 412, 1212, 484]


# ---- page shell -----------------------------------------------------------------
CSS = """
@page { size: A4; margin: 0 }
* { box-sizing: border-box; margin: 0; padding: 0 }
html, body { width: 210mm; height: 297mm; background: #fff }
body { font-family: Bahnschrift, "Segoe UI", sans-serif; color: #16181a; -webkit-print-color-adjust: exact; print-color-adjust: exact }
.mono { font-family: Consolas, monospace }
.cv { position: relative; width: 210mm; height: 297mm; padding: 12mm; overflow: hidden; display: flex; flex-direction: column }
.kick { font-size: 8pt; letter-spacing: .18em; text-transform: uppercase; color: #5d6166; display: flex; justify-content: space-between }
.kick b { color: #e8590c; font-weight: 700 }
h1 { font-weight: 700; font-variation-settings: "wdth" 75; font-stretch: 75%; line-height: .86; letter-spacing: -.01em }
.sub { font-size: 12pt; line-height: 1.35; color: #26292c; max-width: 150mm }
.rule { border-top: .6pt solid #16181a }
.hair { border-top: .4pt solid #c9ccd0 }
.acc { color: #e8590c }
.foot { margin-top: auto; display: flex; justify-content: space-between; font-size: 7.5pt; letter-spacing: .14em; text-transform: uppercase; color: #5d6166; padding-top: 3mm; border-top: .6pt solid #16181a }
svg { display: block; width: 100% }
"""


def doc(title, body, extra_css=""):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{E(title)}</title>'
            f'<style>{CSS}{extra_css}</style></head><body>{body}</body></html>')


def foot(f, left=None):
    left = left or f"{f['items']} items · {f['sections']} sections · {EDITION}"
    return f'<footer class="foot"><span>{left}</span><span class="mono">OFFGRID-RIG / CAT-01</span></footer>'


TITLE = "Offgrid Rig"
SUBTITLE = ("A gear catalogue for a Toyota Tundra TRD Pro carrying a pop-up flatbed camper: "
            "self-sufficient for a family of four for one to three months, set up for astrophotography.")


# ---- concept A: engineering drawing sheet ------------------------------------------
def c_drawing(items, f):
    tb = [("Vehicle", "Toyota Tundra TRD Pro, i-FORCE MAX"), ("Living", "Four Wheel Campers Hawk Flatbed, pop-up"),
          ("Tray", "Alublack aluminium flatbed"), ("Crew", "2 adults + 2 kids"),
          ("Autonomy", f"{f['autonomy']} months"), ("House battery", f"{f['kwh']} kWh LiFePO4"),
          ("Items", f"{f['items']}, in {f['sections']} sections"), ("Region", "Portugal / Europe, 230 V")]
    cells = "".join(f'<div class="c"><span>{E(k)}</span><b>{E(v)}</b></div>' for k, v in tb)
    css = """
    h1 { font-size: 104pt; text-transform: uppercase; margin-top: 10mm }
    .sub { margin-top: 6mm }
    .sheet { margin-top: 12mm; border: .6pt solid #16181a; padding: 8mm 6mm 4mm; position: relative }
    .sheet:before, .sheet:after { content: ""; position: absolute; width: 4mm; height: 4mm; border: .6pt solid #e8590c }
    .sheet:before { left: -2mm; top: -2mm; border-right: 0; border-bottom: 0 }
    .sheet:after { right: -2mm; bottom: -2mm; border-left: 0; border-top: 0 }
    .dim { display: flex; justify-content: space-between; font-family: Consolas, monospace; font-size: 7pt; color: #5d6166; margin-top: 2mm; border-top: .4pt solid #c9ccd0; padding-top: 1.5mm }
    .tb { margin-top: 8mm; display: grid; grid-template-columns: 1fr 1fr; border: .6pt solid #16181a }
    .tb .c { padding: 2.2mm 3mm; border-right: .4pt solid #c9ccd0; border-bottom: .4pt solid #c9ccd0; display: flex; flex-direction: column; gap: .6mm }
    .tb .c:nth-child(2n) { border-right: 0 } .tb .c:nth-last-child(-n+2) { border-bottom: 0 }
    .tb span { font-size: 6.8pt; letter-spacing: .16em; text-transform: uppercase; color: #5d6166 }
    .tb b { font-size: 10.5pt; font-weight: 600 }
    .secs { margin-top: auto; display: grid; grid-template-columns: repeat(4, 1fr); gap: 0 4mm; padding-top: 6mm }
    .secs div { border-top: .4pt solid #c9ccd0; padding: 1.6mm 0 2.4mm; font-size: 8.5pt; display: flex; gap: 2mm }
    .secs i { font-style: normal; font-family: Consolas, monospace; color: #e8590c }
    .secs em { font-style: normal; font-family: Consolas, monospace; color: #5d6166; margin-left: auto }
    .foot { margin-top: 0 }
    """
    counts = {c: sum(1 for d in items.values() if d["category"] == c) for c in bp.CATEGORIES}
    secs = "".join(f'<div><i>0{i}</i>{E(SHORT_CAT[c])}<em>{counts[c]}</em></div>' for i, c in enumerate(bp.CATEGORIES, 1))
    body = f"""<div class="cv">
  <div class="kick"><span><b>CAT-01</b> &nbsp;Gear catalogue</span><span>{EDITION}</span></div>
  <div class="rule" style="margin-top:3mm"></div>
  <h1>{TITLE}</h1>
  <p class="sub">{E(SUBTITLE)}</p>
  <div class="sheet">{rig_svg(SHEET_VB, mult=2.2)}
    <div class="dim"><span>SIDE ELEVATION · LEFT</span><span>OVERALL ABOUT 6.4 M · ROOF CLOSED ABOUT 2.6 M</span><span>NOT TO SCALE</span></div></div>
  <div class="tb">{cells}</div>
  <div class="secs">{secs}</div>
  {foot(f)}
</div>"""
    return doc("Cover: drawing sheet", body, css)


# ---- concept B: contact sheet of renders -------------------------------------------
def pick_renders(items, codes, n):
    have = [i for i in sorted(items, key=lambda i: codes[i]) if (ROOT / "renders" / f"{i}.jpg").exists()]
    if len(have) <= n:
        return have
    step = len(have) / n
    return [have[int(k * step)] for k in range(n)]


def c_contact(items, f, codes):
    ids = pick_renders(items, codes, 30)
    tiles = "".join(
        f'<figure><img src="{(ROOT / "renders" / f"{i}.jpg").as_uri()}"><figcaption>'
        f'<span class="acc">{codes[i]}</span> {E(items[i]["name"])}'
        f'</figcaption></figure>' for i in ids)
    css = """
    h1 { font-size: 92pt; text-transform: uppercase; margin-top: 8mm }
    .sub { margin-top: 5mm; font-size: 11pt }
    .grid { margin-top: 9mm; display: grid; grid-template-columns: repeat(5, 1fr); gap: 2.2mm 2mm }
    figure { min-width: 0 }
    figure img { width: 100%; aspect-ratio: 2200 / 1324; object-fit: cover; display: block; background: #eee }
    figcaption { font-size: 5.6pt; line-height: 1.2; color: #5d6166; margin-top: .8mm; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-family: Consolas, monospace }
    """
    body = f"""<div class="cv">
  <div class="kick"><span><b>CAT-01</b> &nbsp;Gear catalogue</span><span>{EDITION}</span></div>
  <div class="rule" style="margin-top:3mm"></div>
  <h1>{TITLE}</h1>
  <p class="sub">{E(SUBTITLE)}</p>
  <div class="grid">{tiles}</div>
  {foot(f)}
</div>"""
    return doc("Cover: contact sheet", body, css)


# ---- concept C: key figures -------------------------------------------------------
def c_figures(items, f):
    figs = [(f["autonomy"], "months", "without resupply", True), (f["crew"], "crew", "adults + kids", False),
            (f["kwh"], "kWh", "house battery", False), (f["solar_w"], "W", "roof solar", False),
            (f["items"], "items", f"in {f['sections']} sections", False), (f["rig_t"], "t", "loaded rig, about", False)]
    cells = "".join(f'<div class="f{" hot" if hot else ""}"><div class="n">{E(str(n))}<small>{E(u)}</small></div>'
                    f'<div class="l">{E(l)}</div></div>' for n, u, l, hot in figs)
    css = """
    h1 { font-size: 64pt; text-transform: uppercase; margin-top: 8mm }
    .sub { margin-top: 4mm; font-size: 11pt }
    .figs { margin-top: 10mm; display: grid; grid-template-columns: 1fr 1fr; border-top: .6pt solid #16181a }
    .f { padding: 5mm 0 4mm; border-bottom: .4pt solid #c9ccd0 }
    .f:nth-child(2n) { padding-left: 6mm; border-left: .4pt solid #c9ccd0 }
    .n { font-weight: 700; font-variation-settings: "wdth" 75; font-stretch: 75%; font-size: 76pt; line-height: .9 }
    .n small { font-size: 18pt; font-weight: 400; margin-left: 2mm; color: #5d6166; font-variation-settings: "wdth" 100; letter-spacing: .04em }
    .hot .n { color: #e8590c }
    .l { font-size: 8pt; letter-spacing: .16em; text-transform: uppercase; color: #5d6166; margin-top: 1.5mm }
    .art { margin-top: 8mm }
    """
    body = f"""<div class="cv">
  <div class="kick"><span><b>CAT-01</b> &nbsp;Gear catalogue</span><span>{EDITION}</span></div>
  <div class="rule" style="margin-top:3mm"></div>
  <h1>{TITLE}</h1>
  <p class="sub">{E(SUBTITLE)}</p>
  <div class="figs">{cells}</div>
  <div class="art">{rig_svg(SHEET_VB, mult=2.4)}</div>
  {foot(f)}
</div>"""
    return doc("Cover: key figures", body, css)


# ---- concept D: annotated sections --------------------------------------------------
# category -> anchor on the drawing (side-view units), label row, label x, text-anchor
CALLOUTS = [("water", (262, 640), "top", 110, "start"), ("power", (470, 650), "top", 450, "middle"),
            ("sleep", (624, 500), "top", 760, "middle"), ("comms", (867, 680), "top", 1300, "end"),
            ("astro", (180, 690), "bot", 110, "start"), ("food", (266, 752), "bot", 430, "middle"),
            ("recovery", (675, 700), "bot", 770, "middle"), ("vehicle", (1211, 760), "bot", 1300, "end")]
TINY_CAT = {"power": "Power", "water": "Water & hygiene", "food": "Food & kitchen", "sleep": "Sleep & climate",
            "vehicle": "Vehicle mods", "recovery": "Recovery & tools", "comms": "Comms & safety", "astro": "Astro"}


def c_annotated(items, f, codes):
    vb = [95, 300, 1212, 690]
    top_y, bot_y = 345, 955
    counts = {c: sum(1 for d in items.values() if d["category"] == c) for c in bp.CATEGORIES}
    marks = ""
    for cat, (ax, ay), side, lx, anchor in CALLOUTS:
        n = bp.CATEGORIES.index(cat) + 1
        knee = 410 if side == "top" else 880
        end = top_y + 14 if side == "top" else bot_y - 50
        marks += (f'<polyline points="{ax},{ay} {ax},{knee} {lx},{knee} {lx},{end}" fill="none" stroke="#e8590c" '
                  f'stroke-width="2" stroke-linejoin="round"/>'
                  f'<circle cx="{ax}" cy="{ay}" r="9" fill="#e8590c"/><circle cx="{ax}" cy="{ay}" r="3.5" fill="#fff"/>')
        y1 = top_y - 22 if side == "top" else bot_y - 22
        marks += (f'<text x="{lx}" y="{y1}" text-anchor="{anchor}" font-family="Consolas" font-size="19" fill="#e8590c">'
                  f'0{n} <tspan fill="#5d6166">· {counts[cat]} items</tspan></text>'
                  f'<text x="{lx}" y="{y1 + 30}" text-anchor="{anchor}" font-family="Bahnschrift" font-weight="600" '
                  f'font-size="27" letter-spacing="1.5" fill="#16181a">{E(TINY_CAT[cat].upper())}</text>')
    css = """
    h1 { font-size: 100pt; text-transform: uppercase; line-height: .86; margin-top: auto }
    .sub { margin-top: 6mm }
    .art { margin-top: 10mm; margin-left: -3mm; margin-right: -3mm; width: calc(100% + 6mm) }
    .foot { margin-top: 10mm }
    """
    body = f"""<div class="cv">
  <div class="kick"><span><b>CAT-01</b> &nbsp;Gear catalogue</span><span>{EDITION}</span></div>
  <div class="rule" style="margin-top:3mm"></div>
  <div class="art">{rig_svg(vb, mult=2.0, extra=marks)}</div>
  <h1>{TITLE}</h1><p class="sub">{E(SUBTITLE)}</p>
  {foot(f)}
</div>"""
    return doc("Cover: annotated sections", body, css)


# ---- concept E: night sky -----------------------------------------------------------
def c_night(items, f):
    rnd = random.Random(7)
    stars = "".join(f'<circle cx="{rnd.uniform(0, 210):.2f}" cy="{rnd.uniform(0, 150):.2f}" '
                    f'r="{rnd.choice([.12, .15, .18, .22, .3, .42]):.2f}" fill="#fff" fill-opacity="{rnd.uniform(.35, 1):.2f}"/>'
                    for _ in range(420))
    # a faint Milky Way band: denser small stars along a diagonal
    band = "".join(f'<circle cx="{(x := rnd.uniform(0, 210)):.2f}" cy="{(30 + x * .45 + rnd.gauss(0, 9)):.2f}" '
                   f'r="{rnd.choice([.08, .1, .12, .15]):.2f}" fill="#fff" fill-opacity="{rnd.uniform(.2, .6):.2f}"/>'
                   for _ in range(900))
    sky = (f'<svg class="sky" viewBox="0 0 210 297" preserveAspectRatio="none">'
           f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0d10"/>'
           f'<stop offset=".62" stop-color="#14171b"/><stop offset="1" stop-color="#1d2024"/></linearGradient></defs>'
           f'<rect width="210" height="297" fill="url(#g)"/>{band}{stars}</svg>')
    css = """
    html, body { background: #0b0d10 }
    .sky { position: absolute; inset: 0; width: 210mm; height: 297mm }
    .cv > *:not(.sky) { position: relative }
    .kick, .foot { color: #9aa0a6 } .foot { border-top-color: #e8e9ea }
    .rule { border-top-color: #e8e9ea }
    h1 { color: #fff; font-size: 104pt; text-transform: uppercase; margin-top: 10mm }
    .sub { color: #c9ccd0; margin-top: 6mm }
    .art { margin-top: auto; margin-bottom: 6mm }
    .ground { height: .6pt; background: #e8590c; margin-top: -1mm }
    """
    body = f"""<div class="cv">{sky}
  <div class="kick"><span><b>CAT-01</b> &nbsp;Gear catalogue</span><span>{EDITION}</span></div>
  <div class="rule" style="margin-top:3mm"></div>
  <h1>{TITLE}</h1>
  <p class="sub">{E(SUBTITLE)}</p>
  <div class="art">{rig_svg(SHEET_VB, stroke="#e8e9ea", fill="#14171b", mult=2.0)}<div class="ground"></div></div>
  {foot(f)}
</div>"""
    return doc("Cover: night", body, css)


# ---- build ------------------------------------------------------------------------
def build(name, items, codes):
    f = facts(items)
    html = {"drawing": lambda: c_drawing(items, f), "contact": lambda: c_contact(items, f, codes),
            "figures": lambda: c_figures(items, f), "annotated": lambda: c_annotated(items, f, codes),
            "night": lambda: c_night(items, f)}[name]()
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.html"
    p.write_text(html, encoding="utf-8")
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("concepts", nargs="*", help=", ".join(CONCEPTS))
    ap.add_argument("--png", action="store_true")
    ap.add_argument("--pdf", action="store_true")
    a = ap.parse_args()
    bad = [c for c in a.concepts if c not in CONCEPTS]
    if bad:
        ap.error(f"unknown concept {bad}; choose from {CONCEPTS}")
    items = bp.load_items()
    codes = bp.item_codes(items)
    for name in a.concepts or CONCEPTS:
        p = build(name, items, codes)
        if a.pdf:
            bp.chrome(["--no-pdf-header-footer", f"--print-to-pdf={p.with_suffix('.pdf')}", p.as_uri()])
        if a.png:
            bp.chrome(["--force-device-scale-factor=1", "--window-size=794,1123", f"--screenshot={p.with_suffix('.png')}", p.as_uri()])
        print(name, "->", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
