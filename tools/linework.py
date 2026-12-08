"""Tiny vector line-art toolkit: one shape list -> clean SVG + anti-aliased PNG.

Shapes are given in the source photo's pixel coordinates (1536x1024).

  P(points, w=..., closed=False)  smooth path through the points (Catmull-Rom).
                                  A point written (x, y, 'c') is a sharp corner.
  C(cx, cy, r, w=...)             circle
  E(cx, cy, rx, ry, w=..., rot=0) ellipse
"""
from dataclasses import dataclass, field
from pathlib import Path
import math

from PIL import Image, ImageDraw

W, H = 1536, 1024
HEAVY, MED, LIGHT, FINE = 3.2, 2.2, 1.5, 1.0   # line weights in photo px


@dataclass
class P:
    pts: list
    w: float = MED
    closed: bool = False


@dataclass
class C:
    cx: float
    cy: float
    r: float
    w: float = MED


@dataclass
class E:
    cx: float
    cy: float
    rx: float
    ry: float
    w: float = MED
    rot: float = 0.0


def _beziers(path):
    """Cubic bezier segments [(p0, c1, c2, p1), ...] for a P path."""
    raw = path.pts
    pts = [(p[0], p[1]) for p in raw]
    corner = [len(p) > 2 and p[2] == 'c' for p in raw]
    n = len(pts)
    if path.closed:
        idx = list(range(n)) + [0]
    else:
        idx = list(range(n))
    segs = []
    for k in range(len(idx) - 1):
        i, j = idx[k], idx[k + 1]
        p1, p2 = pts[i], pts[j]
        # neighbours (clamped at corners / open ends)
        if corner[i] or (not path.closed and i == 0):
            p0 = p1
        else:
            p0 = pts[(i - 1) % n]
        if corner[j] or (not path.closed and j == n - 1):
            p3 = p2
        else:
            p3 = pts[(j + 1) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        segs.append((p1, c1, c2, p2))
    return segs


def _sample(seg, steps=24):
    p0, c1, c2, p1 = seg
    out = []
    for s in range(steps + 1):
        t = s / steps
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
        out.append((a * p0[0] + b * c1[0] + c * c2[0] + d * p1[0],
                    a * p0[1] + b * c1[1] + c * c2[1] + d * p1[1]))
    return out


def polyline(shape):
    if isinstance(shape, P):
        pts = []
        for seg in _beziers(shape):
            s = _sample(seg)
            pts.extend(s if not pts else s[1:])
        return pts
    if isinstance(shape, (C, E)):
        rx, ry = (shape.r, shape.r) if isinstance(shape, C) else (shape.rx, shape.ry)
        rot = math.radians(getattr(shape, 'rot', 0.0))
        pts = []
        for s in range(181):
            a = 2 * math.pi * s / 180
            x, y = rx * math.cos(a), ry * math.sin(a)
            pts.append((shape.cx + x * math.cos(rot) - y * math.sin(rot),
                        shape.cy + x * math.sin(rot) + y * math.cos(rot)))
        return pts
    raise TypeError(shape)


def to_svg(shapes, crop, path, scale=2):
    x0, y0, x1, y1 = crop
    w, h = (x1 - x0) * scale, (y1 - y0) * scale
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
           f'viewBox="{x0} {y0} {x1 - x0} {y1 - y0}">',
           f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="white"/>',
           '<g fill="none" stroke="black" stroke-linecap="round" stroke-linejoin="round">']
    for s in shapes:
        if isinstance(s, P):
            segs = _beziers(s)
            d = f'M{segs[0][0][0]:.1f},{segs[0][0][1]:.1f}'
            for _, c1, c2, p in segs:
                d += f' C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p[0]:.1f},{p[1]:.1f}'
            if s.closed:
                d += ' Z'
            out.append(f'<path d="{d}" stroke-width="{s.w}"/>')
        elif isinstance(s, C):
            out.append(f'<circle cx="{s.cx}" cy="{s.cy}" r="{s.r}" stroke-width="{s.w}"/>')
        elif isinstance(s, E):
            out.append(f'<ellipse cx="{s.cx}" cy="{s.cy}" rx="{s.rx}" ry="{s.ry}" '
                       f'transform="rotate({s.rot} {s.cx} {s.cy})" stroke-width="{s.w}"/>')
    out.append('</g></svg>')
    Path(path).write_text('\n'.join(out), encoding='utf-8')


def render(shapes, crop, scale=2, ss=4, color=(0, 0, 0), bg=None):
    """Anti-aliased RGBA render (supersampled ss times, then reduced)."""
    x0, y0, x1, y1 = crop
    k = scale * ss
    big = Image.new('RGBA', ((x1 - x0) * k, (y1 - y0) * k), (255, 255, 255, 0))
    d = ImageDraw.Draw(big)
    for s in shapes:
        pts = [((x - x0) * k, (y - y0) * k) for x, y in polyline(s)]
        wpx = max(1, round(s.w * k))
        d.line(pts, fill=color + (255,), width=wpx, joint='curve')
        r = wpx / 2  # round caps
        for x, y in (pts[0], pts[-1]):
            d.ellipse((x - r, y - r, x + r, y + r), fill=color + (255,))
    img = big.resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.LANCZOS)
    if bg is not None:
        base = bg.convert('RGBA').resize(img.size, Image.LANCZOS)
        base.alpha_composite(img)
        return base
    white = Image.new('RGBA', img.size, (255, 255, 255, 255))
    white.alpha_composite(img)
    return white.convert('L')
