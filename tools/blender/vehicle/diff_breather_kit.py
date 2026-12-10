"""Rear differential breather relocation kit, hero model (item: data/items/vehicle/diff-breather-kit.json).

Iron Truss Fabrication 2022+ Tundra rear differential breather relocation kit, under 0.5 kg (item
estimate). pick.dimensions_mm is null and the maker's page is no longer reachable, so the contents
and sizes are estimates for a typical kit of this kind: about 2 m of black 3/8 in (16 mm OD, 8 mm
ID) breather hose laid in a flat coil; a black-anodised aluminium breather cap with a vented,
knurled head and a barb; a zinc-plated 90 degree barbed elbow that replaces the stock breather on the
axle; a black powder-coated steel bracket with a bulkhead barb fitting for the high point under the
tray; three stainless worm-drive hose clamps and a few cable ties. Shown as a kit flat-lay (45 degree
view). No logos.

Built from scripted geometry (softgoods.py smooth tube, parts.py coil points, worm clamps and cable ties,
shapes.py lathes and boxes, materials.py anodised aluminium, rubber and metals). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/vehicle/diff_breather_kit.py").read())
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

ITEM = "diff-breather-kit"
R = math.radians
HR, HRI = 0.008, 0.004       # hose outer and inner radius


def mats():
    return {
        "hose": MAT.rubber("DB_Hose", "#111213", 0.52),
        "anod": MAT.anodised("DB_Anod", "#1c1d1f", 0.30),
        "alu": MAT.brushed_aluminium("DB_Alu", (0.78, 0.79, 0.80, 1), 0.24, "Z"),
        "zinc": MAT.metal("DB_Zinc", "#c4c2b4", 0.30),
        "steel": MAT.metal("DB_Steel", "#c9cccf", 0.22),
        "bracket": MAT.powder_coat("DB_Bracket", "#1b1c1d", 0.48),
        "tie": MAT.plastic("DB_Tie", "#151617", 0.42, 2600, 0.03),
        "mesh": MAT.metal("DB_Mesh", "#8d8f91", 0.5),
        "hole": MAT.simple("DB_Hole", (0.01, 0.01, 0.01, 1), 0.8),
    }


def barb_profile(z0, length, r_root=0.0045, r_ridge=0.0058, n=3):
    """(r, z) points for a barbed hose tail of n ridges going up from z0."""
    pts = []
    step = length / n
    for k in range(n):
        z = z0 + k * step
        pts += [(r_root, z), (r_ridge, z + step * 0.15), (r_root * 1.02, z + step * 0.95)]
    return pts


def breather(M):
    """Breather cap standing upright: knurled vented head on a hex, barb below (built lying later)."""
    prof = [(0.0022, 0.0)] + barb_profile(0.0, 0.020) + [(0.0060, 0.020), (0.0060, 0.024)]
    prof += [(0.0105, 0.0245), (0.0105, 0.031), (0.0130, 0.032), (0.0135, 0.034), (0.0135, 0.048), (0.0125, 0.051),
             (0.0085, 0.054), (0.0, 0.055)]
    prof = [(0.0, 0.0)] + prof
    body = S.obj("DB_BreatherBody", S.lathe_bm(prof, (0, 0, 0), 64), M["anod"])
    S.sharpen(body, 35)
    hexn = S.obj("DB_BreatherHex", S.hex_bm(0.0118, 0.007, (0, 0, 0.0275)), M["anod"])
    S.soften(hexn, 0.0006, 2, 40)
    parts = [body, hexn]
    for k in range(24):         # knurl ribs round the head
        a = 2 * math.pi * k / 24
        rb = S.obj(f"DB_Knurl{k}", S.box_bm((0.0012, 0.0010, 0.012), (0.0137 * math.cos(a), 0.0137 * math.sin(a), 0.041)),
                   M["anod"])
        rb.rotation_euler = (0, 0, 0)
        parts.append(rb)
    for k in range(6):          # vent slots under the dome lip
        a = 2 * math.pi * k / 6
        parts.append(S.obj(f"DB_Vent{k}", S.box_bm((0.0012, 0.0050, 0.0030), (0.0128 * math.cos(a), 0.0128 * math.sin(a), 0.0355)),
                           M["hole"]))
        parts[-1].rotation_euler = (0, 0, a)
        parts[-1].location = (0, 0, 0)
    return parts


def elbow(M):
    """Zinc 90 degree barbed elbow: thread down into the axle, barb sideways (+X), lying on its side."""
    parts = []
    th = S.obj("DB_ElbowThread", S.cyl_bm(0.0068, 0.012, (0, 0, 0.006), "Z", 32), M["zinc"])
    hx = S.obj("DB_ElbowHex", S.hex_bm(0.0110, 0.008, (0, 0, 0.016)), M["zinc"])
    S.soften(hx, 0.0006, 2, 40)
    blk = S.obj("DB_ElbowBlock", S.cyl_bm(0.0075, 0.016, (0, 0, 0.028), "Z", 32), M["zinc"])
    S.soften(blk, 0.001, 2, 30)
    barb = S.obj("DB_ElbowBarb", S.lathe_bm([(0.0, 0.0)] + barb_profile(0.0, 0.020) + [(0.0, 0.020)], (0, 0, 0), 48), M["zinc"])
    barb.rotation_euler = (0, R(90), 0)
    barb.location = (0.007, 0, 0.030)
    parts += [th, hx, blk, barb]
    return parts


def bracket(M):
    parts = []
    pl = S.obj("DB_BrPlate", S.box_bm((0.060, 0.040, 0.004), (0, 0, 0.002)), M["bracket"])
    S.cut(pl, S.cyl_bm(0.0045, 0.02, (-0.015, 0, 0.002), "Z", 24), "DB_BrHole_cut")
    S.soften(pl, 0.0012, 2, 30)
    up = S.obj("DB_BrUp", S.box_bm((0.004, 0.040, 0.045), (0.028, 0, 0.0225)), M["bracket"])
    S.soften(up, 0.0012, 2, 30)
    parts += [pl, up]
    # bulkhead barb through the upright: nut both sides, barbs out each way
    for sx in (-1, 1):
        nt = S.obj(f"DB_BhNut{sx}", S.hex_bm(0.0110, 0.006, (0, 0, 0), "X"), M["alu"])
        nt.location = (0.028 + sx * 0.005, 0, 0.026)
        S.soften(nt, 0.0006, 2, 40)
        bb = S.obj(f"DB_BhBarb{sx}", S.lathe_bm([(0.0, 0.0)] + barb_profile(0.0, 0.018) + [(0.0, 0.018)], (0, 0, 0), 48),
                   M["alu"])
        bb.rotation_euler = (0, R(90 * sx), 0)
        bb.location = (0.028 + sx * 0.008, 0, 0.026)
        parts += [nt, bb]
    return parts


def build_model():
    S.clear_product()
    M = mats()
    pts = P.coil_pts((-0.020, 0.040), 0.055, 3.6, HR, start_deg=150, gap=0.0008, wobble=0.0008)
    p0 = Vector(pts[0])
    q0, q1 = Vector(pts[-1]), Vector(pts[-2])
    d = (q0 - q1).normalized()
    path = pts + [tuple(q0 + d * 0.08), tuple(q0 + d * 0.16)]
    SG.plain_tube("DB_Hose", path, HR, M["hose"], ring=32, step=0.003)
    # open inner end: the bore shows as a dark disc
    t0 = (Vector(pts[0]) - Vector(pts[1])).normalized()
    bore = S.obj("DB_Bore", S.cyl_bm(HRI, 0.001, (0, 0, 0), "X", 32), M["hole"])
    S.group("DB_BoreG", [bore], (p0.x + t0.x * 0.0003, p0.y + t0.y * 0.0003, HR), (0, 0, math.atan2(t0.y, t0.x)))
    end = Vector(path[-1])
    # breather cap pushed onto the outer hose end, lying along the hose
    S.group("DB_BreatherG", breather(M), (end.x + d.x * 0.002, end.y + d.y * 0.002, 0.0135),
            (0, R(90), math.atan2(d.y, d.x)))
    S.group("DB_ElbowG", elbow(M), (0.135, -0.115, 0.0075), (R(90), 0, R(200)))
    S.group("DB_BracketG", bracket(M), (0.045, -0.140, 0), (0, 0, R(-25)))
    for k in range(3):
        P.worm_clamp(f"DB_Clamp{k}", 0.0105, 0.009, (-0.150 + k * 0.040, -0.105 - k * 0.010, 0), M["steel"], M["steel"],
                     rot=(0, 0, R(30 + 50 * k)))
    for k in range(3):
        P.cable_tie(f"DB_Tie{k}", 0.140, 0.0036, (-0.135 + k * 0.003, -0.150 - k * 0.012, 0), M["tie"], rot_z=R(4),
                    curl=0.002 * k)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.7)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
