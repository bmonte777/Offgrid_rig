"""Render the hand-traced truck views to line-drawings/ (SVG + PNG).

python tools/build_drawings.py [view ...] [--check]
  --check  also writes <view>_check.png: red tracing over the faded photo (scratch use)
"""
import importlib
import sys
from pathlib import Path

from PIL import Image, ImageEnhance

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / "views"))
import linework as lw  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "line-drawings"
VIEWS = ["side", "front", "wheel"]
SCALE = 3


def build(name, check, check_dir):
    v = importlib.import_module(name)
    OUT.mkdir(exist_ok=True)
    lw.render(v.SHAPES, v.CROP, scale=SCALE).save(OUT / f"tundra_{name}.png")
    lw.to_svg(v.SHAPES, v.CROP, OUT / f"tundra_{name}.svg", scale=SCALE)
    if check:
        photo = Image.open(ROOT / v.PHOTO).convert("RGB").crop(v.CROP)
        photo = ImageEnhance.Brightness(ImageEnhance.Contrast(photo).enhance(0.6)).enhance(1.5)
        lw.render(v.SHAPES, v.CROP, scale=2, color=(230, 0, 0), bg=photo).convert("RGB").save(
            Path(check_dir) / f"{name}_check.png")
    print("built", name)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = "--check" in sys.argv
    check_dir = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--checkdir=")), str(OUT))
    for n in args or VIEWS:
        build(n, check, check_dir)
