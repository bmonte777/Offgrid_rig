"""Wheel hardware spares, flat-lay hero (item: data/items/recovery/spares-wheel-hardware.json).

Kit shown as an overhead-angle flat-lay (catalogue/DESIGN.md, "Kits and assemblies") of what the
pick lists: five wheel nuts (M14 x 1.5 flat-seat with captive washer, closed chrome cap, 21 mm hex),
three wheel studs with knurled shanks, two bolt-in metal valve stems with nut, grommet and cap, and
four valve cores. Generic parts (Toyota numbers by VIN). Sizes are estimates (no WebSearch): nut
21 mm A/F x 34 mm, stud 14 mm x 70 mm, valve stem 42 mm, valve core 20 mm. No outside assets:
scripted with tools/blender/parts.py; nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/spares_wheel_hardware.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, parts as P
for _m in (MAT, S, studio, SF, P):
    importlib.reload(_m)

ITEM = "spares-wheel-hardware"
R = math.radians


def mats():
    return {
        "chrome": MAT.metal("WH_Chrome", "#e3e5e7", 0.10),
        "washer": MAT.metal("WH_Washer", "#b4b7ba", 0.3),
        "zinc": MAT.metal("WH_Zinc", "#bdbab0", 0.32),
        "thread": MAT.threaded("WH_Thread", "#bdbab0", 0.3, 0.0015, "X"),
        "knurl": MAT.threaded("WH_Knurl", "#a9a69c", 0.35, 0.0007, "Y"),
        "hole": MAT.simple("WH_Hole", "#0b0b0b", 0.8),
        "nickel": MAT.metal("WH_Nickel", "#c9ccce", 0.2),
        "vthread": MAT.threaded("WH_VThread", "#c9ccce", 0.25, 0.0009, "X"),
        "rubber": MAT.rubber("WH_Grommet", "#18191a", 0.6),
        "cap": MAT.plastic("WH_Cap", "#141516", 0.4, 2600, 0.03),
        "brass": MAT.metal("WH_Brass", "#c8a35c", 0.28),
        "seal": MAT.rubber("WH_Seal", "#b3241f", 0.55),
    }


def lug_nut(name, M, loc, rot=(0, 0, 0)):
    """Closed-end chrome lug nut standing on its washer (built upright)."""
    af, hh = 0.021, 0.020
    rc = af / 2 / math.cos(R(30))
    w = S.obj(f"{name}_W", P.ring_bm(0.0160, 0.0075, 0.0035, (0, 0, 0), 64), M["washer"])
    S.soften(w, 0.0004, 2, 30)
    hx = S.obj(f"{name}_Hex", S.cyl_bm(rc, hh, (0, 0, 0.0035 + hh / 2), "Z", 6), M["chrome"])
    S.cut(hx, S.lathe_bm([(0, 0.0030), (rc * 1.3, 0.0030), (rc * 1.3, 0.0035 + hh - 0.004), (af / 2 * 0.95, 0.0035 + hh),
                          (0, 0.0035 + hh)], (0, 0, 0), 48), f"{name}_HexCh", op="INTERSECT")
    S.soften(hx, 0.0005, 2, 25)
    cap = S.obj(f"{name}_Cap", S.lathe_bm([(0, 0.0235), (0.0098, 0.0235), (0.0098, 0.0285), (0.0090, 0.0315),
                                            (0.0060, 0.0337), (0, 0.0342)], (0, 0, 0), 48), M["chrome"])
    S.sharpen(cap, 40)
    return S.group(name, [w, hx, cap], loc, rot)


def stud(name, M, loc, rot_z):
    """Wheel stud lying along +X: flat head, knurled shank, threaded length with a lead-in tip."""
    parts = [S.obj(f"{name}_Head", S.cyl_bm(0.0125, 0.0045, (-0.00225, 0, 0), "X", 48), M["zinc"]),
             S.obj(f"{name}_Knurl", S.cyl_bm(0.0080, 0.012, (0.006, 0, 0), "X", 48), M["knurl"]),
             S.obj(f"{name}_Thr", S.cyl_bm(0.0069, 0.050, (0.037, 0, 0), "X", 40), M["thread"]),
             S.obj(f"{name}_Tip", S.cyl_bm(0.0069, 0.003, (0.0635, 0, 0), "X", 40, r2=0.0050), M["zinc"])]
    for o in parts:
        S.sharpen(o, 40)
    return S.group(name, parts, (loc[0], loc[1], 0.0125), (0, 0, rot_z))


def valve_stem(name, M, loc, rot_z):
    """Bolt-in metal valve stem lying along +X: base flange, grommet, threaded body with its hex nut,
    stem and cap."""
    parts = [S.obj(f"{name}_Base", S.cyl_bm(0.0080, 0.003, (0.0015, 0, 0), "X", 40), M["nickel"]),
             S.obj(f"{name}_Grom", S.cyl_bm(0.0068, 0.004, (0.005, 0, 0), "X", 40, r2=0.0058), M["rubber"]),
             S.obj(f"{name}_Body", S.cyl_bm(0.0042, 0.016, (0.015, 0, 0), "X", 32), M["vthread"]),
             S.obj(f"{name}_Stem", S.cyl_bm(0.0032, 0.016, (0.031, 0, 0), "X", 32), M["nickel"]),
             S.obj(f"{name}_Cap", S.cyl_bm(0.0040, 0.010, (0.042, 0, 0), "X", 24), M["cap"])]
    n = P.nut(f"{name}_Nut", 0.011, 0.005, (0, 0, 0), M["nickel"])
    n.rotation_euler = (0, R(90), 0)
    n.location = (0.011, 0, 0)
    for o in parts:
        S.sharpen(o, 40)
    return S.group(name, parts + [n], (loc[0], loc[1], 0.0080), (0, 0, rot_z))


def valve_core(name, M, loc, rot_z):
    parts = [S.obj(f"{name}_B", S.cyl_bm(0.0024, 0.007, (0.0035, 0, 0), "X", 20), M["brass"]),
             S.obj(f"{name}_S", S.cyl_bm(0.0018, 0.003, (0.0085, 0, 0), "X", 20), M["seal"]),
             S.obj(f"{name}_P", S.cyl_bm(0.0005, 0.011, (0.0150, 0, 0), "X", 8), M["brass"]),
             S.obj(f"{name}_Sp", S.cyl_bm(0.0013, 0.004, (0.012, 0, 0), "X", 12), M["nickel"])]
    return S.group(name, parts, (loc[0], loc[1], 0.0024), (0, 0, rot_z))


def build_model():
    S.clear_product()
    M = mats()
    # nuts: three standing in a row, two lying on their sides
    for i in range(3):
        lug_nut(f"LN{i}", M, (-0.070 + i * 0.038, 0.050 + (i % 2) * 0.006, 0), (0, 0, R(12 * i)))
    for i in range(2):
        g = lug_nut(f"LS{i}", M, (0, 0, 0), (R(90), 0, R(20 + 35 * i)))
        g.location = (0.060 + i * 0.040, 0.050 - i * 0.010, 0.0160)
    for i in range(3):
        stud(f"ST{i}", M, (-0.100 + i * 0.006, -0.010 - i * 0.032, 0), R(-8 + 6 * i))
    for i in range(2):
        valve_stem(f"VS{i}", M, (0.020 + i * 0.010, -0.030 - i * 0.032, 0), R(14 - 10 * i))
    for i in range(4):
        valve_core(f"VC{i}", M, (0.095 + i * 0.012, -0.050 - (i % 2) * 0.012, 0), R(70 + 12 * i))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.76, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
