"""Task 12 render progress, from data/render_plan.json and renders/.

  python tools/render_status.py          # one line per batch
  python tools/render_status.py B03      # items in one batch, with status

An item counts as done when renders/<id>.jpg exists at the full hero size (2200 x 1324).
A render at another size (a thumbnail) is reported as "draft". Standard library only.
"""
import json, struct, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FULL = (2200, 1324)


def jpeg_size(path):
    with open(path, "rb") as f:
        data = f.read()
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return None


def status(iid):
    f = ROOT / "renders" / f"{iid}.jpg"
    if not f.exists():
        return "pending"
    return "done" if jpeg_size(f) == FULL else "draft"


def main():
    plan = json.loads((ROOT / "data/render_plan.json").read_text(encoding="utf-8"))
    want = sys.argv[1].upper() if len(sys.argv) > 1 else None
    total = done = 0
    for b in plan["batches"]:
        st = [(i, status(i)) for i in b["items"]]
        n = sum(s == "done" for _, s in st)
        total += len(st)
        done += n
        if want and b["id"] != want:
            continue
        if want:
            print(f'{b["id"]}  {b["title"]}  [{b["method"]}]')
            for i, s in st:
                print(f"  {s:8s} {i}")
        else:
            print(f'{b["id"]}  {n:2d}/{len(st):2d}  {b["title"]}')
    if not want:
        print(f"\n{done}/{total} batch renders done; pilot done: {', '.join(plan['done'])}; "
              f"{len(plan['shared'])} shared, {len(plan['no_render'])} not pictured")


if __name__ == "__main__":
    main()
