"""Accumulator (pressure vessel), hero model (item: data/items/water/accumulator.json).

Fiamma A20 expansion vessel, 234 x 154 x 98 mm overall (item); precharge 0.9 bar, 3 bar max,
10-12 mm hose. Shape as remembered from shop photos, with the details estimated: a light-grey
moulded vessel of two shells clamped at a seam flange, an oval section (flatter front to back),
a straight connection boss on one end ending in a T-piece with two barbed hose tails, the air valve
under a black dust cap on top, and two moulded feet with screw slots for mounting. No logo or printing.

Built from scripted geometry (shapes.py, materials.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/accumulator.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)
from mathutils import Vector

ITEM = "accumulator"
R = math.radians
LB = 0.196          # body length along X
RB = 0.068          # body half-height
FLAT = 0.98 / 1.36  # depth / height of the oval section (98 / 136 mm)
ZC = 0.074          # body axis height
X0 = -0.117         # body start (overall 234 mm from X0)


def mats():
    return {
        "body": MAT.plastic("AC_Body", "#a4a8ab", 0.40, 1800, 0.05, 0.06, 0.0004),
        "dark": MAT.plastic("AC_Dark", "#8c9093", 0.42, 2600, 0.04),
        "black": MAT.plastic("AC_Black", "#161719", 0.40, 2600, 0.03),
        "brass": MAT.metal("AC_Brass", "#b89a5c", 0.32),
        "hole": MAT.simple("AC_Hole", (0.01, 0.01, 0.01, 1), 0.8),
    }


def capsule_prof(L, Rr, p=3.2, n=48):
    out = [(0, 0)]
    for i in range(1, n):
        z = L * i / n
        u = abs(2 * z / L - 1)
        out.append((Rr * (1 - u ** p) ** (1 / p), z))
    out.append((0, L))
    return out


def along_x(ob, x0, flat=True):
    ob.rotation_euler = (0, R(90), 0)
    ob.location = (x0, 0, ZC)
    if flat:
        ob.scale = (1, FLAT, 1)
    return ob


def body(M):
    parts = []
    for k, (a, b) in enumerate(((0, LB / 2), (LB / 2, LB))):
        prof = [(r, z - a) for r, z in capsule_prof(LB, RB) if a <= z <= b]
        r_mid = capsule_prof(LB, RB)[24][0]
        if a == 0:
            prof = prof + [(r_mid, b - a), (0, b - a)]
        else:
            prof = [(0, 0), (r_mid, 0)] + prof
        sh = S.obj(f"AC_Shell{k}", S.lathe_bm(prof, (0, 0, 0), 128), M["body"])
        along_x(sh, X0 + a)
        parts.append(sh)
    # seam flange: two clamped rims with a dark band between
    for dx, mat, w, rr in ((-0.004, "body", 0.006, RB + 0.004), (0.004, "body", 0.006, RB + 0.004),
                           (0.0, "dark", 0.0024, RB + 0.0032)):
        fl = S.obj(f"AC_Flange{dx}{mat}", S.lathe_bm([(RB - 0.004, -w / 2), (rr - 0.0015, -w / 2), (rr, -w / 2 + 0.0012),
                                                       (rr, w / 2 - 0.0012), (rr - 0.0015, w / 2), (RB - 0.004, w / 2)],
                                                      (0, 0, 0), 128, caps=False), M[mat])
        along_x(fl, X0 + LB / 2 + dx)
        parts.append(fl)
    # moulded stiffening ribs around each shell
    for x in (0.040, LB - 0.040):
        u = abs(2 * x / LB - 1)
        r = RB * (1 - u ** 3.2) ** (1 / 3.2)
        rb = S.obj(f"AC_Rib{x:.2f}", S.lathe_bm([(r - 0.003, -0.002), (r + 0.0012, -0.0015), (r + 0.0015, 0.0),
                                                  (r + 0.0012, 0.0015), (r - 0.003, 0.002)], (0, 0, 0), 128, caps=False),
                   M["body"])
        along_x(rb, X0 + x)
        parts.append(rb)
    return parts


def connection(M):
    """Boss on the +X end, a hex coupling, then a T-piece with barbed tails front and back."""
    parts = []
    xe = X0 + LB
    boss = S.obj("AC_Boss", S.lathe_bm([(0, -0.006), (0.016, -0.006), (0.016, 0.004), (0.013, 0.008), (0, 0.008)],
                                       (0, 0, 0), 64), M["body"])
    along_x(boss, xe - 0.002, flat=False)
    S.sharpen(boss, 35)
    hexn = S.obj("AC_Hex", S.hex_bm(0.012, 0.010, (xe + 0.011, 0, ZC), "X"), M["dark"])
    S.soften(hexn, 0.0008, 2, 30)
    neck = S.obj("AC_Neck", S.cyl_bm(0.0075, 0.012, (xe + 0.020, 0, ZC), "X", 40), M["dark"])
    tee = S.obj("AC_Tee", S.cyl_bm(0.0085, 0.034, (xe + 0.030, 0, ZC), "Y", 48), M["dark"])
    S.soften(tee, 0.0012, 2, 30)
    parts += [boss, hexn, neck, tee]
    for side in (-1, 1):
        prof = [(0, 0), (0.0080, 0)]
        rb, z = 0.0052, 0.002
        for i in range(3):
            prof += [(rb * 1.04, z), (rb * 1.24, z + 0.0016), (rb * 0.96, z + 0.0055)]
            z += 0.0058
        prof += [(rb * 0.96, z + 0.002), (0.0032, z + 0.002)]
        b = S.obj(f"AC_Barb{side}", S.lathe_bm(prof, (0, 0, 0), 40), M["dark"])
        h = S.obj(f"AC_BarbHole{side}", S.cyl_bm(0.0032, 0.0006, (0, 0, z + 0.0018), "Z", 24), M["hole"])
        for o in (b, h):
            o.rotation_euler = (R(-90 * side), 0, 0)
            o.location = (xe + 0.030, side * 0.016, ZC)
        parts += [b, h]
    return parts


def valve(M):
    parts = []
    x = X0 + 0.050
    u = abs(2 * 0.050 / LB - 1)
    ztop = ZC + RB * (1 - u ** 3.2) ** (1 / 3.2) - 0.003
    pad = S.obj("AC_ValvePad", S.cyl_bm(0.011, 0.006, (x, 0, ztop + 0.002), "Z", 48), M["body"])
    S.soften(pad, 0.0015, 2, 30)
    stem = S.obj("AC_ValveStem", S.cyl_bm(0.0042, 0.006, (x, 0, ztop + 0.007), "Z", 32), M["brass"])
    cap = S.obj("AC_ValveCap", S.lathe_bm([(0, 0), (0.0056, 0), (0.0056, 0.0085), (0.0048, 0.0105), (0, 0.0108)],
                                          (x, 0, ztop + 0.0075), 48), M["black"])
    S.sharpen(cap, 35)
    parts += [pad, stem, cap]
    for k in range(12):
        a = 2 * math.pi * k / 12
        g = S.obj(f"AC_CapGrip{k}", S.rbox((0.0012, 0.0014, 0.007), (0, 0, 0), 0.0005, 2, 2), M["black"])
        g.location = (x + 0.0057 * math.cos(a), 0.0057 * math.sin(a), ztop + 0.0115)
        g.rotation_euler = (0, 0, a)
        parts.append(g)
    return parts


def feet(M):
    parts = []
    for x in (X0 + 0.045, X0 + LB - 0.045):
        f = S.obj(f"AC_Foot{x:.2f}", S.rbox((0.030, 0.082, 0.020), (x, 0, 0.010), 0.006, 0, 6), M["body"])
        S.soften(f, 0.0015, 2, 30)
        parts.append(f)
        for sy in (-1, 1):
            sl = S.obj(f"AC_Slot{x:.2f}{sy}", S.rbox((0.009, 0.014, 0.0006), (x, sy * 0.030, 0.0201), 0.0045, 2, 6),
                       M["hole"])
            parts.append(sl)
    return parts


def build_model():
    S.clear_product()
    M = mats()
    body(M)
    connection(M)
    valve(M)
    feet(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.70, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
