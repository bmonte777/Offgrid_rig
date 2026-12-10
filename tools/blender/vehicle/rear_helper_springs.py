"""Rear air helper springs, hero model (item: data/items/vehicle/rear-helper-springs.json).

Air Lift LoadLifter 5000 Ultimate with internal jounce bumpers (88383), rated 5,000 lb (2,268 kg) per
pair, about 12 kg (item). pick.dimensions_mm is null; every size here is an estimate for a
double-convoluted bellows kit of this class: two black rubber bellows about 170 mm across the
convolutions and 165 mm tall between crimped steel end plates (130 mm), with a steel girdle ring
between the two convolutions and a 90 degree push-to-connect air fitting on top; a black powder-coated
upper bracket (190 x 120 mm plate with a 60 mm frame flange and slotted holes) and lower axle bracket
(200 x 110 mm) on each; two coils of 1/4 in (6 mm) black nylon air line; two inflation valves (brass
Schrader stems with nuts, washers and black caps) and a few bolts and nuts. The internal jounce bumper
sits inside the bellows and is not seen. Shown as a kit flat-lay (45 degree view), the two springs
standing on their lower brackets. No logos or prints.

Built from scripted geometry (shapes.py lathes, boxes and booleans, parts.py rings, nuts, bolts and coil
points, softgoods.py plain_tube for the air line, materials.py rubber, powder coat and metals). No
outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/vehicle/rear_helper_springs.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
from mathutils import Vector
import materials as MAT, shapes as S, studio, parts as P, softgoods as SG
for _m in (MAT, S, studio, P, SG):
    importlib.reload(_m)

ITEM = "rear-helper-springs"
R = math.radians


def mats():
    return {
        "bag": MAT.rubber("AH_Bag", "#151617", 0.55),
        "plate": MAT.metal("AH_Plate", "#b9b8ae", 0.30),
        "girdle": MAT.metal("AH_Girdle", "#a9aaab", 0.26),
        "bracket": MAT.powder_coat("AH_Bracket", "#1b1c1d", 0.46),
        "line": MAT.plastic("AH_Line", "#141516", 0.30, 2200, 0.02),
        "brass": MAT.metal("AH_Brass", "#c9a45c", 0.26),
        "zinc": MAT.metal("AH_Zinc", "#c4c2b6", 0.28),
        "thread": MAT.threaded("AH_Thread", "#c4c2b6", 0.3, 0.0015, "X"),
        "cap": MAT.plastic("AH_Cap", "#121314", 0.4, 2400, 0.03),
        "fit": MAT.plastic("AH_Fit", "#1d1e20", 0.35, 2400, 0.03),
        "dark": MAT.simple("AH_Dark", (0.01, 0.01, 0.01, 1), 0.8),
    }


def bellows_profile(z0, z1, r_neck=0.062, bulge=0.024, gap=0.009):
    """(r, z) profile of the two rubber convolutions from z0 to z1 with a girdle gap in the middle."""
    zm = (z0 + z1) / 2
    pts = []
    for a0, a1 in ((z0, zm - gap / 2), (zm + gap / 2, z1)):
        c, h = (a0 + a1) / 2, (a1 - a0) / 2
        for i in range(17):
            t = -math.pi / 2 + math.pi * i / 16
            pts.append((r_neck + bulge * math.cos(t) ** 0.8, c + h * math.sin(t)))
    return pts


def end_plate(name, z, M, flip=False):
    """Crimped steel end plate: a disc with a rolled bead round its rim gripping the rubber."""
    s = -1 if flip else 1
    prof = [(0, 0), (0.060, 0), (0.065, 0.002 * s), (0.066, 0.006 * s), (0.063, 0.010 * s), (0.056, 0.011 * s), (0, 0.011 * s)]
    if flip:
        prof = list(reversed(prof))
    ob = S.obj(name, S.lathe_bm(prof, (0, 0, z), 72), M["plate"])
    S.sharpen(ob, 35)
    return ob


def bracket_plate(name, size, center, holes, M, slot=False):
    pl = S.obj(name, S.box_bm(size, center), M["bracket"])
    for k, (hx, hy) in enumerate(holes):
        if slot:
            S.cut(pl, S.rbox((0.026, 0.010, 0.05), (hx, hy, center[2]), 0.0049, 2, 8), f"{name}_Slot{k}")
        else:
            S.cut(pl, S.cyl_bm(0.0062, 0.05, (hx, hy, center[2]), "Z", 28), f"{name}_Hole{k}")
    S.soften(pl, 0.0016, 2, 30)
    return pl


def spring_unit(prefix, M):
    """One helper spring standing on its lower bracket, built at the origin."""
    parts = []
    T = 0.006
    # lower axle bracket with U-bolt holes and its centre stud nut
    parts.append(bracket_plate(f"{prefix}Lower", (0.200, 0.110, T), (0, 0, T / 2),
                               [(-0.082, -0.036), (-0.082, 0.036), (0.082, -0.036), (0.082, 0.036)], M))
    parts.append(S.obj(f"{prefix}LowerRib", S.box_bm((0.200, T, 0.022), (0, 0.052, T + 0.011)), M["bracket"]))
    S.soften(parts[-1], 0.0015, 2, 30)
    z0 = T
    parts.append(end_plate(f"{prefix}PlateLo", z0, M))
    zb0, zb1 = z0 + 0.008, z0 + 0.008 + 0.165
    bag = S.obj(f"{prefix}Bag", S.lathe_bm([(0.056, zb0)] + bellows_profile(zb0 + 0.004, zb1 - 0.004) + [(0.056, zb1)],
                                           (0, 0, 0), 96), M["bag"])
    parts.append(bag)
    zm = (zb0 + zb1) / 2
    gird = S.obj(f"{prefix}Girdle", S.lathe_bm([(0.060, zm - 0.007), (0.0665, zm - 0.006), (0.068, zm), (0.0665, zm + 0.006),
                                                 (0.060, zm + 0.007)], (0, 0, 0), 96, caps=False), M["girdle"])
    parts.append(gird)
    top = zb1 + 0.003
    parts.append(end_plate(f"{prefix}PlateHi", top + 0.011, M, flip=True))
    # upper bracket: plate on the spring with a frame flange along the back, slotted holes
    zt = top + 0.011
    parts.append(bracket_plate(f"{prefix}Upper", (0.190, 0.120, T), (0, 0, zt + T / 2),
                               [(-0.068, -0.030), (0.068, -0.030)], M, slot=True))
    fl = S.obj(f"{prefix}Flange", S.box_bm((0.190, T, 0.060), (0, 0.057, zt + 0.030)), M["bracket"])
    for k, hx in enumerate((-0.055, 0.055)):
        S.cut(fl, S.rbox((0.024, 0.05, 0.010), (hx, 0.057, zt + 0.036), 0.0049, 1, 8), f"{prefix}FlSlot{k}")
    S.soften(fl, 0.0016, 2, 30)
    parts.append(fl)
    # 90 degree push-to-connect fitting through the upper bracket, short air line stub
    zf = zt + T
    parts.append(S.obj(f"{prefix}FitHex", S.hex_bm(0.0085, 0.006, (0.030, 0.000, zf + 0.003)), M["brass"]))
    parts.append(S.obj(f"{prefix}FitBody", S.cyl_bm(0.0068, 0.016, (0.030, 0.000, zf + 0.014)), M["fit"]))
    parts.append(S.obj(f"{prefix}FitArm", S.cyl_bm(0.0062, 0.020, (0.030, -0.010, zf + 0.018), "Y", 28), M["fit"]))
    parts.append(S.obj(f"{prefix}FitCollet", S.cyl_bm(0.0055, 0.004, (0.030, -0.022, zf + 0.018), "Y", 28), M["zinc"]))
    for o in parts[-4:]:
        S.soften(o, 0.0006, 2, 35)
    # centre bolt and nut on the upper bracket
    P.nut(f"{prefix}TopNut", 0.013, 0.008, (-0.020, 0.0, zf), M["zinc"], M["dark"])
    return parts


def valve(prefix, M):
    """Schrader inflation valve lying along +X: threaded brass stem, two nuts, washers, black cap."""
    parts = [S.obj(f"{prefix}Stem", S.cyl_bm(0.0040, 0.040, (0.020, 0, 0), "X", 28), M["thread"])]
    parts.append(S.obj(f"{prefix}Barb", S.cyl_bm(0.0025, 0.012, (-0.006, 0, 0), "X", 20), M["brass"]))
    for k, x in enumerate((0.008, 0.022)):
        parts.append(S.obj(f"{prefix}Nut{k}", S.hex_bm(0.0070, 0.005, (x, 0, 0), "X"), M["brass"]))
        S.soften(parts[-1], 0.0004, 2, 40)
        parts.append(S.obj(f"{prefix}Wash{k}", P._place(P.ring_bm(0.0080, 0.0042, 0.0012, segs=32), (0, R(90), 0),
                                                         (x + 0.0032, 0, 0)), M["zinc"]))
    parts.append(S.obj(f"{prefix}Cap", S.lathe_bm([(0, 0), (0.0048, 0), (0.0050, 0.009), (0.0044, 0.011), (0, 0.011)],
                                                  (0, 0, 0), 32), M["cap"]))
    parts[-1].rotation_euler = (0, R(90), 0)
    parts[-1].location = (0.038, 0, 0)
    return parts


def build_model():
    S.clear_product()
    M = mats()
    S.group("AH_UnitA", spring_unit("AH_A", M), (-0.135, 0.06, 0), (0, 0, R(-8)))
    S.group("AH_UnitB", spring_unit("AH_B", M), (0.140, 0.10, 0), (0, 0, R(12)))
    lr = 0.003
    for k, (cx, cy, r0) in enumerate(((-0.200, -0.205, 0.050), (-0.040, -0.215, 0.052))):
        pts = P.coil_pts((cx, cy), r0, 6.0, lr, start_deg=40 + 70 * k, gap=0.0003, wobble=0.0010)
        q0, q1 = Vector(pts[-1]), Vector(pts[-2])
        d = (q0 - q1).normalized()
        pts += [tuple(q0 + d * 0.04), tuple(q0 + d * 0.08 + Vector((0.01, 0, 0)))]
        SG.plain_tube(f"AH_Line{k}", pts, lr, M["line"], ring=16, step=0.002)
    for k in range(2):
        S.group(f"AH_ValveG{k}", valve(f"AH_V{k}", M), (0.090 + 0.012 * k, -0.170 - 0.040 * k, 0.0080), (0, 0, R(18 + 10 * k)))
    for k in range(3):
        P.bolt(f"AH_Bolt{k}", 0.010, 0.040, (0.180 + 0.008 * k, -0.150 - 0.030 * k, 0), M["zinc"], M["thread"],
               rot=(0, 0, R(-20 + 6 * k)), thread_len=0.028)
    for k in range(3):
        P.nut(f"AH_Nut{k}", 0.016, 0.008, (0.250 + 0.022 * k, -0.215 + 0.010 * k, 0), M["zinc"], M["dark"])


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
