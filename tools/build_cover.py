"""Catalogue cover (Task 13): the annotated rig drawing. Chosen by the user on 2026-12-09
from five concepts (drawing sheet, contact sheet, key figures, annotated, night).

  python tools/build_cover.py              # -> build/cover/cover.html
  python tools/build_cover.py --pdf --png

The traced Tundra side view with the camper, tray and boxes drawn over it (as on overview page 0.1),
the eight gear sections called out on orange leader lines with their item counts, then the title.
Counts come from data/items at build time. Spec: catalogue/DESIGN.md, "Cover".
Standard library only; PDF/PNG through the installed Chrome.
"""
import argparse, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pages as bp  # noqa: E402

ROOT = bp.ROOT
OUT = ROOT / "build/cover"
E = bp.E
EDITION = "2026 edition"
TITLE = "Offgrid Rig"
SUBTITLE = ("A gear catalogue for a Toyota Tundra TRD Pro carrying a pop-up flatbed camper: "
            "self-sufficient for a family of four for one to three months, set up for astrophotography.")

# category -> anchor on the drawing (side-view units), label row, label x, text-anchor
CALLOUTS = [("water", (262, 640), "top", 110, "start"), ("power", (470, 650), "top", 450, "middle"),
            ("sleep", (624, 500), "top", 760, "middle"), ("comms", (867, 680), "top", 1300, "end"),
            ("astro", (180, 690), "bot", 110, "start"), ("food", (266, 752), "bot", 430, "middle"),
            ("recovery", (675, 700), "bot", 770, "middle"), ("vehicle", (1211, 760), "bot", 1300, "end")]
LABEL = {"power": "Power", "water": "Water & hygiene", "food": "Food & kitchen", "sleep": "Sleep & climate",
         "vehicle": "Vehicle mods", "recovery": "Recovery & tools", "comms": "Comms & safety", "astro": "Astro"}
VIEWBOX = [95, 300, 1212, 690]        # side-view crop with room above and below for the labels
TOP_Y, BOT_Y = 345, 955               # label baselines
KNEE_TOP, KNEE_BOT = 410, 880         # where the leader lines turn


def rig_svg(extra):
    """The traced side view with the camper, tray and boxes drawn opaque over it, plus camper detail lines."""
    z = json.loads((bp.CAT_DIR / "zones.json").read_text(encoding="utf-8"))
    s = bp.side_drawing(VIEWBOX, stroke_mult=2.0, label="Toyota Tundra with pop-up flatbed camper, gear sections marked")
    g = z["ghosts"]
    shapes = bp.ghost_shapes({"camper": g["camper"]}, 'fill="#ffffff" stroke="#16181a" stroke-width="2.6"')
    shapes += bp.ghost_shapes({k: g[k] for k in ("tray", "tray_boxes")}, 'fill="#ffffff" stroke="#16181a" stroke-width="2.21"')
    detail = ('<g fill="none" stroke="#16181a" stroke-width="1.56" stroke-linecap="round">'
              '<line x1="168" y1="470" x2="818" y2="470"/>'           # pop-up roof seam
              '<rect x="204" y="590" width="120" height="70" rx="6"/>'  # side window
              '<rect x="640" y="482" width="130" height="46" rx="6"/>'  # cabover window
              '<line x1="566" y1="553" x2="566" y2="707"/></g>')      # cabover step
    return s.replace("</svg>", shapes + detail + extra + "</svg>")


def callouts(items):
    counts = {c: sum(1 for d in items.values() if d["category"] == c) for c in bp.CATEGORIES}
    out = ""
    for cat, (ax, ay), side, lx, anchor in CALLOUTS:
        n = bp.CATEGORIES.index(cat) + 1
        top = side == "top"
        knee = KNEE_TOP if top else KNEE_BOT
        end = TOP_Y + 14 if top else BOT_Y - 50
        y1 = (TOP_Y if top else BOT_Y) - 22
        out += (f'<polyline points="{ax},{ay} {ax},{knee} {lx},{knee} {lx},{end}" fill="none" stroke="#e8590c" '
                f'stroke-width="2" stroke-linejoin="round"/>'
                f'<circle cx="{ax}" cy="{ay}" r="9" fill="#e8590c"/><circle cx="{ax}" cy="{ay}" r="3.5" fill="#fff"/>'
                f'<text x="{lx}" y="{y1}" text-anchor="{anchor}" font-family="Consolas" font-size="19" fill="#e8590c">'
                f'{n:02d} <tspan fill="#5d6166">· {counts[cat]} items</tspan></text>'
                f'<text x="{lx}" y="{y1 + 30}" text-anchor="{anchor}" font-family="Bahnschrift" font-weight="600" '
                f'font-size="27" letter-spacing="1.5" fill="#16181a">{E(LABEL[cat].upper())}</text>')
    return out


CSS = """
@page { size: A4; margin: 0 }
* { box-sizing: border-box; margin: 0; padding: 0 }
html, body { width: 210mm; height: 297mm; background: #fff }
body { font-family: Bahnschrift, "Segoe UI", sans-serif; color: #16181a; -webkit-print-color-adjust: exact; print-color-adjust: exact }
.cv { width: 210mm; height: 297mm; padding: 12mm; overflow: hidden; display: flex; flex-direction: column }
.kick { font-size: 8pt; letter-spacing: .18em; text-transform: uppercase; color: #5d6166; display: flex; justify-content: space-between;
        padding-bottom: 3mm; border-bottom: .6pt solid #16181a }
.kick b { color: #e8590c; font-weight: 700 }
.art { margin: auto -3mm 0; width: calc(100% + 6mm) }   /* auto above and above h1: the drawing floats mid-page */
.art svg { display: block; width: 100% }
h1 { margin-top: auto; font-weight: 700; font-variation-settings: "wdth" 75; font-stretch: 75%; font-size: 100pt;
     line-height: .86; letter-spacing: -.01em; text-transform: uppercase }
.sub { margin-top: 6mm; font-size: 12pt; line-height: 1.35; color: #26292c; max-width: 150mm }
.foot { margin-top: 10mm; display: flex; justify-content: space-between; font-size: 7.5pt; letter-spacing: .14em;
        text-transform: uppercase; color: #5d6166; padding-top: 3mm; border-top: .6pt solid #16181a }
.mono { font-family: Consolas, monospace }
"""


def cover(items):
    n_items, n_sec = len(items), len(bp.CATEGORIES)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{E(TITLE)}: gear catalogue</title>
<style>{CSS}</style></head><body>
<div class="cv">
  <div class="kick"><span><b>CAT-01</b> &nbsp;Gear catalogue</span><span>{EDITION}</span></div>
  <div class="art">{rig_svg(callouts(items))}</div>
  <h1>{E(TITLE)}</h1>
  <p class="sub">{E(SUBTITLE)}</p>
  <footer class="foot"><span>{n_items} items · {n_sec} sections · {EDITION}</span><span class="mono">OFFGRID-RIG / CAT-01</span></footer>
</div></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--png", action="store_true", help="screenshot at 1.5x (1191 x 1685 px)")
    ap.add_argument("--pdf", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / "cover.html"
    p.write_text(cover(bp.load_items()), encoding="utf-8")
    if a.pdf:
        bp.chrome(["--no-pdf-header-footer", f"--print-to-pdf={p.with_suffix('.pdf')}", p.as_uri()])
    if a.png:
        bp.chrome(["--force-device-scale-factor=1.5", "--window-size=794,1123", f"--screenshot={p.with_suffix('.png')}", p.as_uri()])
    print("cover ->", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
