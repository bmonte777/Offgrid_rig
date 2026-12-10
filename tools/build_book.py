"""Combine the built catalogue pages into one A4 PDF.

  python tools/build_front.py && python tools/build_pages.py --all && python tools/build_cover.py
  python tools/build_matter.py
  python tools/build_book.py            # -> build/offgrid-rig-catalogue.pdf

Each built page is a standalone A4 HTML file with its own CSS, so the book is
one HTML file that shows every page in an A4-sized iframe with a page break
after it, printed by headless Chrome. Standard library only; no PDF library.
Order: tools/build_matter.py book_order(): cover, contents, how to read,
overview and budgets, then per section its divider and gear pages, then the
packing checklist and maintenance schedule. Pages in build/pages whose item
no longer exists in data/items are left out.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_matter as bm  # noqa: E402
import build_pages as bp  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"


def main():
    order = [BUILD / rel for _, rel in bm.book_order()]
    missing = [p.relative_to(BUILD).as_posix() for p in order if not p.exists()]
    if missing:
        sys.exit(f"Pages not built: {missing}. Run the build scripts in the docstring first.")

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
