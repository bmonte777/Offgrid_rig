"""Winch power wiring kit for the hybrid, hero model (item: data/items/recovery/winch-power-kit.json).

SDHQ 2022+ Tundra Hybrid under-hood power kit: 1/0 AWG (53 mm2) cable, about 3.2 m per leg from the
rear-seat battery to an engine-bay power mount, 500 A fuse, about 6 kg (item). pick.dimensions_mm is
null. Shown as a kit flat-lay (DESIGN.md kits rule, 45 degree view): the red and the black 1/0 cable each
laid in a flat coil with tinned copper ring lugs and heat shrink on both ends; the black powder-coated
steel power mount bracket with two insulated power posts (red and black covers); the 500 A fuse holder
with its silver fuse under a clear cover; a few cable ties and spare heat-shrink sleeves. The coils
show about 1.7 m of each leg (a full 3.2 m coil would be the same picture, larger). Bracket shape,
post and fuse-holder sizes and colours are estimates; cable outer diameter 15 mm (typical for 1/0
welding-type cable); prints are generic, no logos.

Built from scripted geometry (parts.py coils and cable ties, shapes.py boxes, lathes and text,
materials.py powder coat, rubber, tinned copper, clear plastic). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/winch_power_kit.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
from mathutils import Vector
import materials as MAT, shapes as S, studio, parts as P
for _m in (MAT, S, studio, P):
    importlib.reload(_m)

ITEM = "winch-power-kit"
R = math.radians
CR = 0.0075          # 1/0 cable outer radius


def mats():
    return {
        "red": MAT.rubber("PK_Red", "#b3191d", 0.48),
        "black": MAT.rubber("PK_Black", "#18191a", 0.5),
        "shrink_r": MAT.rubber("PK_ShrinkR", "#a3161a", 0.35),
        "shrink_b": MAT.rubber("PK_ShrinkB", "#141516", 0.35),
        "tin": MAT.metal("PK_Tin", "#c9ccce", 0.26),
        "bracket": MAT.powder_coat("PK_Bracket", "#1b1c1d", 0.48),
        "base": MAT.plastic("PK_Base", "#1a1b1c", 0.45, 2600, 0.05),
        "cap_r": MAT.plastic("PK_CapR", "#b81c20", 0.32, 2600, 0.03),
        "cap_b": MAT.plastic("PK_CapB", "#1e1f21", 0.32, 2600, 0.03),
        "steel": MAT.metal("PK_Steel", "#bcc0c3", 0.28),
        "copper": MAT.metal("PK_Copper", "#c98a5c", 0.28),
        "clear": MAT.clear_plastic("PK_Clear", "#eef1f3", 0.05),
        "print": MAT.simple("PK_Print", MAT.srgb("#202224"), 0.5),
        "tie": MAT.plastic("PK_Tie", "#151617", 0.42, 2600, 0.03),
        "hole": MAT.simple("PK_Hole", (0.01, 0.01, 0.01, 1), 0.8),
    }


def lug(name, M, shrink, loc, ang):
    """Ring lug crimped on a cable end, built along +X from the cable end at the origin, lying flat."""
    parts = []
    hs = S.obj(f"{name}_Shrink", S.cyl_bm(CR * 1.12, 0.040, (0.010, 0, 0), "X", 32), M[shrink])
    S.soften(hs, 0.002, 2, 30)
    barrel = S.obj(f"{name}_Barrel", S.cyl_bm(0.0068, 0.026, (0.040, 0, 0), "X", 32), M["tin"])
    S.soften(barrel, 0.0008, 2, 30)
    tongue = S.obj(f"{name}_Tongue", S.rbox((0.030, 0.022, 0.003), (0.064, 0, -CR + 0.0015 + 0.003), 0.010, 2, 10), M["tin"])
    S.cut(tongue, S.cyl_bm(0.0055, 0.02, (0.068, 0, 0), "Z", 32), f"{name}_Hole_cut")
    S.soften(tongue, 0.0006, 2, 30)
    neck = S.obj(f"{name}_Neck", S.cyl_bm(0.0068, 0.012, (0.051, 0, -0.0035), "X", 24, r2=0.004), M["tin"])
    parts += [hs, barrel, tongue, neck]
    return S.group(name, parts, (loc[0], loc[1], CR), (0, 0, ang))


def cable_coil(name, M, col, shrink, center, r0, turns, start):
    pts = P.coil_pts(center, r0, turns, CR, start_deg=start, gap=0.0008, wobble=0.003)
    # straight tails off both ends, then a lug on each
    p0 = Vector(pts[0])
    d_in = (Vector((center[0], center[1], CR)) - p0).normalized()    # inner end turns into the coil centre
    q0, q1 = Vector(pts[-1]), Vector(pts[-2])
    d_out = (q0 - q1).normalized()
    tail_in = [tuple(p0 + d_in * 0.012)]
    tail_out = [tuple(q0 + d_out * 0.10), tuple(q0 + d_out * 0.20)]
    path = tail_in + pts + tail_out
    S.tube(name, path, CR, M[col], res=6, bevel_res=5)
    e0, e1 = Vector(path[0]), Vector(path[-1])
    lug(f"{name}_LugA", M, shrink, e0, math.atan2(d_in.y, d_in.x))
    lug(f"{name}_LugB", M, shrink, e1, math.atan2(d_out.y, d_out.x))


def power_post(name, M, cap, loc):
    parts = []
    base = S.obj(f"{name}_Base", S.lathe_bm([(0, 0), (0.021, 0), (0.022, 0.003), (0.020, 0.016), (0.016, 0.019), (0, 0.019)],
                                            (0, 0, 0), 48), M["base"])
    S.sharpen(base, 35)
    stud = S.obj(f"{name}_Stud", S.cyl_bm(0.004, 0.016, (0, 0, 0.026), "Z", 24), M["steel"])
    nut = S.obj(f"{name}_Nut", S.hex_bm(0.0078, 0.007, (0, 0, 0.0225)), M["steel"])
    S.soften(nut, 0.0006, 2, 40)
    parts += [base, stud, nut]
    # insulating cover fitted over the stud
    cv = S.obj(f"{name}_Cover", S.lathe_bm([(0, 0.020), (0.012, 0.0195), (0.018, 0.015), (0.0205, 0.008), (0.0205, 0.0),
                                            (0.0185, 0.0), (0.0185, 0.008), (0.016, 0.013), (0, 0.016)], (0, 0, 0), 48,
                                           caps=False), M[cap])
    cv.location = (0.0, 0.0, 0.0175)
    parts.append(cv)
    return S.group(name, parts, loc, (0, 0, 0))


def bracket(M):
    parts = []
    pl = S.obj("PK_Plate", S.box_bm((0.170, 0.075, 0.004), (0, 0, 0.002)), M["bracket"])
    for k, x in enumerate((-0.072, 0.072)):
        S.cut(pl, S.rbox((0.010, 0.020, 0.02), (x, 0.012, 0.002), 0.005, 2, 6), f"PK_Slot{k}_cut")
    S.soften(pl, 0.0012, 2, 30)
    fl = S.obj("PK_Flange", S.box_bm((0.170, 0.004, 0.048), (0, 0.0395, 0.024)), M["bracket"])
    for k, x in enumerate((-0.050, 0.050)):
        S.cut(fl, S.cyl_bm(0.0045, 0.02, (x, 0.0395, 0.030), "Y", 24), f"PK_FlHole{k}_cut")
    S.soften(fl, 0.0012, 2, 30)
    parts += [pl, fl]
    return parts


def fuse_holder(M):
    parts = []
    base = S.obj("PK_FuseBase", S.rbox((0.110, 0.042, 0.018), (0, 0, 0.009), 0.006, 2, 6), M["base"])
    S.soften(base, 0.0015, 3, 30)
    parts.append(base)
    for sx in (-1, 1):
        parts.append(S.obj(f"PK_FuseStud{sx}", S.cyl_bm(0.004, 0.018, (sx * 0.040, 0, 0.025), "Z", 24), M["steel"]))
        nt = S.obj(f"PK_FuseNut{sx}", S.hex_bm(0.0078, 0.006, (sx * 0.040, 0, 0.028)), M["steel"])
        S.soften(nt, 0.0006, 2, 40)
        parts.append(nt)
    fz = 0.0195
    blade = S.obj("PK_FuseBlade", S.rbox((0.098, 0.017, 0.002), (0, 0, fz), 0.006, 2, 6), M["copper"])
    S.cut(blade, S.cyl_bm(0.0045, 0.02, (0.040, 0, fz), "Z", 24), "PK_FuseH1_cut")
    S.cut(blade, S.cyl_bm(0.0045, 0.02, (-0.040, 0, fz), "Z", 24), "PK_FuseH2_cut")
    body = S.obj("PK_FuseBody", S.rbox((0.046, 0.021, 0.009), (0, 0, fz + 0.0035), 0.002, 0, 4), M["steel"])
    S.soften(body, 0.0008, 2, 30)
    parts += [blade, body]
    t = S.text("PK_FuseTxt", "500A", "segoeuib.ttf", 0.0075, (0, -0.0025, fz + 0.0081), M["print"], align="CENTER",
               facing="+Z")
    parts.append(t)
    cover = S.obj("PK_FuseCover", S.rbox((0.108, 0.040, 0.020), (0, 0, 0.028), 0.006, 2, 6), M["clear"])
    S.cut(cover, S.rbox((0.104, 0.036, 0.020), (0, 0, 0.026), 0.005, 2, 6), "PK_FuseCoverIn_cut")
    S.soften(cover, 0.0015, 2, 30)
    parts.append(cover)
    return parts


def build_model():
    S.clear_product()
    M = mats()
    cable_coil("PK_RedCable", M, "red", "shrink_r", (-0.165, 0.060), 0.060, 3.0, 200)
    cable_coil("PK_BlackCable", M, "black", "shrink_b", (0.165, 0.060), 0.060, 3.0, -20)
    S.group("PK_BracketGrp", bracket(M) + [power_post("PK_PostR", M, "cap_r", (-0.035, -0.010, 0.004)),
                                           power_post("PK_PostB", M, "cap_b", (0.035, -0.010, 0.004))],
            (-0.040, -0.215, 0), (0, 0, R(4)))
    S.group("PK_FuseGrp", fuse_holder(M), (0.165, -0.215, 0), (0, 0, R(-8)))
    for k in range(4):
        P.cable_tie(f"PK_Tie{k}", 0.200, 0.0048, (-0.330 + k * 0.004, -0.300 - k * 0.014, 0), M["tie"], rot_z=R(6),
                    curl=0.002 * k)
    for k, (col, x, y) in enumerate((("shrink_r", -0.300, -0.200), ("shrink_b", -0.295, -0.225),
                                     ("shrink_r", -0.290, -0.250))):
        hs = S.obj(f"PK_Sleeve{k}", S.cyl_bm(0.0095, 0.050, (0, 0, 0), "X", 32), M[col])
        S.cut(hs, S.cyl_bm(0.0085, 0.06, (0, 0, 0), "X", 32), f"PK_SleeveIn{k}_cut")
        S.group(f"PK_SleeveG{k}", [hs], (x, y, 0.0095), (0, 0, R(-10 + k * 6)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.9)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
