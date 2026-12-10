"""List gear pages whose printed text is over the catalogue/DESIGN.md limits.

Usage: python tools/check_copy.py [-v]
Measures the text tools/build_pages.py prints (the `page` block, else the
research fields it falls back to). -v also prints the over-limit text.
Standard library only.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_pages as bp  # noqa: E402

LIMITS = {"purpose": 300, "why": 400, "install": 480, "runner_up": 200, "data_note": 220, "specs": 8}


def printed(item):
    """The texts render_page() prints, keyed like LIMITS."""
    page = item.get("page", {})
    ru = item.get("runner_up")
    return {
        "purpose": page.get("purpose") or item["purpose"],
        "why": page.get("why_this_one") or item["why_this_one"],
        "install": page.get("install") or " ".join(
            x for x in (item["location"].get("notes"), item.get("install_notes")) if x),
        "runner_up": page.get("runner_up") or (
            f"{ru.get('make') or ''} {ru.get('model') or ''}: {ru.get('why') or ''}".strip() if ru else ""),
        "data_note": page.get("data_note") or "",
        "specs": len(bp.spec_rows(item)),
    }


def main():
    verbose = "-v" in sys.argv
    items = bp.load_items()
    over = 0
    for iid in sorted(items):
        txt = printed(items[iid])
        bad = []
        for k, lim in LIMITS.items():
            n = txt[k] if k == "specs" else len(txt[k])
            if n > lim:
                bad.append((k, n, lim))
        if bad:
            over += 1
            print(f"{items[iid]['category']}/{iid}: " + ", ".join(f"{k} {n}/{lim}" for k, n, lim in bad))
            if verbose:
                for k, _, _ in bad:
                    if k != "specs":
                        print(f"    [{k}] {txt[k]}")
    print(f"{over} of {len(items)} pages over the limits")
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
