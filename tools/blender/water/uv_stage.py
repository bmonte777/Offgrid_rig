"""Tap-side UV-C purification stage, hero model (item: data/items/water/uv-stage.json).

WM Aquatec UV-C LED drinking-water disinfection unit, 113 x 159 x 105 mm (item), 12-18 V DC, 14 W max,
9/10 and 12/13 mm hose connectors. Shape as remembered from shop photos, details estimated: an upright
white housing with rounded edges and a grey top cap, a light-grey front panel with a round blue status
ring, the inlet low on the left side and the outlet high on the right side as union nuts with barbed
hose tails, a cable gland under the right side with the 2-core supply lead, and a mounting flange with
two screw slots at the back. No logo or printing.

Built from scripted geometry (shapes.py, materials.py, boxes.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/uv_stage.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, boxes as BX
for _m in (MAT, S, studio, BX):
    importlib.reload(_m)
from mathutils import Vector

ITEM = "uv-stage"
R = math.radians
W, D, H = 0.086, 0.080, 0.150     # housing (connectors bring the width to 113 mm, flange the depth to 105)


def mats():
    return {
        "white": MAT.plastic("UV_White", "#d9dad6", 0.36, 2600, 0.03, 0.05),
        "grey": MAT.plastic("UV_Grey", "#7f8488", 0.40, 2600, 0.03),
        "panel": MAT.plastic("UV_Panel", "#b9bcbd", 0.30, 2600, 0.02),
        "nylon": MAT.plastic("UV_Nylon", "#4d5155", 0.40, 2600, 0.03),
        "blue": MAT.emissive("UV_Blue", "#2f8cff", 5.0),
        "black": MAT.plastic("UV_Black", "#141516", 0.38, 2600, 0.02),
        "steel": MAT.metal("UV_Steel", "#bfc2c5", 0.25),
        "hole": MAT.simple("UV_Hole", (0.01, 0.01, 0.01, 1), 0.8),
    }


def housing(M):
    parts = []
    body = S.obj("UV_Body", BX.rounded_slab_bm([(-W / 2, 0), (W / 2, 0), (W / 2, H - 0.012), (-W / 2, H - 0.012)],
                                                [0.010, 0.010, 0.004, 0.004], D, 0.010, 6, 8), M["white"])
    cap = S.obj("UV_Cap", S.rbox((W - 0.002, D - 0.002, 0.016), (0, 0, H - 0.008), 0.016, 2, 10), M["grey"])
    S.soften(cap, 0.004, 4, 30)
    seam = S.obj("UV_Seam", S.rbox((W - 0.004, D - 0.004, 0.0014), (0, 0, H - 0.0165), 0.015, 2, 10), M["black"])
    parts += [body, cap, seam]
    # front panel and status ring
    pnl = S.obj("UV_Panel", S.rbox((0.058, 0.002, 0.092), (0, -D / 2 - 0.0005, 0.072), 0.008, 1, 8), M["panel"])
    S.soften(pnl, 0.0008, 2, 30)
    ring = S.obj("UV_Ring", S.lathe_bm([(0.0090, 0), (0.0120, 0), (0.0120, 0.0012), (0.0090, 0.0012)], (0, 0, 0), 64,
                                       caps=False), M["blue"])
    ring.rotation_euler = (R(90), 0, 0)
    ring.location = (0, -D / 2 - 0.0012, 0.094)
    dot = S.obj("UV_RingCentre", S.cyl_bm(0.0090, 0.0012, (0, -D / 2 - 0.0012, 0.094), "Y", 48), M["panel"])
    parts += [pnl, ring, dot]
    # mounting flange at the back
    fl = S.obj("UV_Flange", S.rbox((W + 0.000, 0.006, H - 0.030), (0, D / 2 + 0.003 + 0.010, (H - 0.030) / 2 + 0.006),
                                   0.006, 1, 6), M["grey"])
    S.soften(fl, 0.0012, 2, 30)
    web = S.obj("UV_FlangeWeb", S.rbox((W - 0.030, 0.012, H - 0.050), (0, D / 2 + 0.006, (H - 0.050) / 2 + 0.016),
                                       0.004, 1, 6), M["grey"])
    parts += [fl, web]
    return parts


def connector(prefix, M, side, z):
    """Union nut on a boss, then a barbed tail, along +X (side=1) or -X (side=-1)."""
    prof = [(0, 0), (0.0110, 0), (0.0110, 0.003), (0.0130, 0.004), (0.0130, 0.013), (0.0115, 0.015), (0.0072, 0.016)]
    rb, zz = 0.0058, 0.016
    for i in range(3):
        prof += [(rb * 1.05, zz), (rb * 1.24, zz + 0.0016), (rb * 0.95, zz + 0.0055)]
        zz += 0.0058
    prof += [(rb * 0.95, zz + 0.002), (0.0034, zz + 0.002)]
    ob = S.obj(prefix, S.lathe_bm(prof, (0, 0, 0), 48), M["nylon"])
    S.sharpen(ob, 40)
    hole = S.obj(prefix + "Hole", S.cyl_bm(0.0034, 0.0006, (0, 0, zz + 0.0018), "Z", 24), M["hole"])
    out = [ob, hole]
    for k in range(8):
        a = 2 * math.pi * k / 8
        rbx = S.obj(f"{prefix}Rib{k}", S.rbox((0.0016, 0.0020, 0.008), (0, 0, 0), 0.0006, 2, 2), M["nylon"])
        rbx.location = (0.0131 * math.cos(a), 0.0131 * math.sin(a), 0.0085)
        rbx.rotation_euler = (0, 0, a)
        out.append(rbx)
    S.group(prefix + "G", out, (side * (W / 2 - 0.001), -0.006, z), (0, R(90 * side), 0))
    return out


def lead(M):
    gx, gy = 0.022, -0.010
    gland = S.obj("UV_Gland", S.lathe_bm([(0, 0), (0.0075, 0), (0.0075, 0.006), (0.0060, 0.012), (0.0040, 0.016),
                                          (0, 0.016)], (0, 0, 0), 32), M["black"])
    # the gland is on the right side, low (under the housing it would hold the unit off the floor)
    gland.rotation_euler = (0, R(90), 0)
    gland.location = (W / 2 - 0.001, 0.022, 0.016)
    rc = 0.0024
    pts = [(W / 2 + 0.014, 0.022, 0.016), (W / 2 + 0.030, 0.026, 0.010), (W / 2 + 0.045, 0.010, rc),
           (W / 2 + 0.050, -0.040, rc), (W / 2 + 0.030, -0.080, rc), (W / 2 - 0.020, -0.095, rc),
           (-0.030, -0.085, rc)]
    cab = S.tube("UV_Lead", pts, rc, M["black"], res=24)
    # 2-pin plug on the end of the lead
    plug = S.obj("UV_Plug", S.rbox((0.026, 0.014, 0.010), (0, 0, 0), 0.003, 0, 6), M["black"])
    S.soften(plug, 0.001, 2, 30)
    boot = S.obj("UV_PlugBoot", S.cyl_bm(0.0042, 0.012, (0.018, 0, 0), "X", 24, r2=0.0028), M["black"])
    d = (Vector(pts[-2]) - Vector(pts[-1])).normalized()
    g = S.group("UV_PlugG", [plug, boot], tuple(Vector(pts[-1]) - d * 0.024 + Vector((0, 0, 0.005 - rc))),
                (0, 0, math.atan2(d.y, d.x)))
    return [gland, cab, g]


def feet(M):
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = S.obj(f"UV_Foot{sx}{sy}", S.cyl_bm(0.0055, 0.0016, (sx * (W / 2 - 0.012), sy * (D / 2 - 0.012), 0.0008),
                                                   "Z", 24), M["black"])
            out.append(f)
    return out


def build_model():
    S.clear_product()
    M = mats()
    parts = housing(M)
    for o in parts:
        o.location.z += 0.0016
    connector("UV_In", M, -1, 0.034)
    connector("UV_Out", M, 1, H - 0.040)
    lead(M)
    feet(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.66, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
