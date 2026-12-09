"""Combine the built catalogue pages into one A4 PDF.

  python tools/build_front.py && python tools/build_pages.py --all && python tools/build_cover.py
  python tools/build_book.py            # -> build/offgrid-rig-catalogue.pdf

Each built page is a standalone A4 HTML file with its own CSS, so the book is
one HTML file that shows every page in an A4-sized iframe with a page break
after it, printed by headless Chrome. Standard library only; no PDF library.
Order: cover, front matter (0.x titles), then gear pages by their section
number in the <title> (e.g. "03.28"). Pages in build/pages whose item no
longer exists in data/items are left out.
"""
import glob
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_pages as bp  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
FRONT = ["overview-outside", "overview-camper", "overview-carried",
         "budget-weight", "budget-power", "budget-water-food"]


def title_key(path):
    m = re.search(r"<title>(\d+)\.(\d+)", path.read_text(encoding="utf-8"))
    return (int(m.group(1)), int(m.group(2))) if m else (99, 99)


def main():
    ids = {json.load(open(f, encoding="utf-8"))["id"]
           for f in glob.glob(str(ROOT / "data/items/*/*.json"))
           if not f.endswith("_category.json")}
    pages = BUILD / "pages"
    missing = sorted(i for i in ids if not (pages / f"{i}.html").exists())
    if missing:
        sys.exit(f"Gear pages not built: {missing}. Run build_pages.py --all first.")
    gear = sorted((pages / f"{i}.html" for i in ids), key=lambda p: (title_key(p), p.stem))
    order = [BUILD / "cover" / "cover.html"] + [pages / f"{n}.html" for n in FRONT] + gear
    for p in order:
        if not p.exists():
            sys.exit(f"Missing page: {p}")

    frames = "\n".join(f'<iframe src="{p.relative_to(BUILD).as_posix()}"></iframe>' for p in order)
    book = BUILD / "book.html"
    book.write_text(f"""<!doctype html><html><head><meta charset="utf-8">
<title>Offgrid Rig: gear catalogue</title><style>
@page {{ size: A4; margin: 0 }}
* {{ margin: 0; padding: 0 }}
iframe {{ display: block; width: 210mm; height: 297mm; border: 0; break-after: page; overflow: hidden }}
iframe:last-child {{ break-after: auto }}
</style></head><body>
{frames}
</body></html>""", encoding="utf-8")

    out = BUILD / "offgrid-rig-catalogue.pdf"
    bp.chrome(["--no-pdf-header-footer", "--virtual-time-budget=60000",
               "--run-all-compositor-stages-before-draw",
               f"--print-to-pdf={out}", book.as_uri()])
    print(f"{len(order)} pages -> {out} ({out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
