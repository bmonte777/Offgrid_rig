"""Tracing aid: crop a photo region, enlarge it and draw a labelled coordinate grid.

python tools/gridzoom.py PHOTO x0 y0 x1 y1 ZOOM OUT.png [STEP]
"""
import sys

from PIL import Image, ImageDraw, ImageEnhance

photo, x0, y0, x1, y1, zoom, out = sys.argv[1:8]
step = int(sys.argv[8]) if len(sys.argv) > 8 else 10
x0, y0, x1, y1, zoom = int(x0), int(y0), int(x1), int(y1), float(zoom)
im = Image.open(photo).convert('RGB').crop((x0, y0, x1, y1))
im = ImageEnhance.Brightness(im).enhance(1.6)
im = ImageEnhance.Contrast(im).enhance(1.4)
im = im.resize((round((x1 - x0) * zoom), round((y1 - y0) * zoom)), Image.LANCZOS)
d = ImageDraw.Draw(im)
for x in range((x0 // step + 1) * step, x1, step):
    major = x % (step * 5) == 0
    X = (x - x0) * zoom
    d.line([(X, 0), (X, im.height)], fill=(255, 0, 0) if major else (0, 160, 255), width=1)
    if major:
        d.text((X + 2, 2), str(x), fill=(255, 0, 0))
        d.text((X + 2, im.height - 12), str(x), fill=(255, 0, 0))
for y in range((y0 // step + 1) * step, y1, step):
    major = y % (step * 5) == 0
    Y = (y - y0) * zoom
    d.line([(0, Y), (im.width, Y)], fill=(255, 0, 0) if major else (0, 160, 255), width=1)
    if major:
        d.text((2, Y + 2), str(y), fill=(255, 0, 0))
        d.text((im.width - 30, Y + 2), str(y), fill=(255, 0, 0))
im.save(out)
