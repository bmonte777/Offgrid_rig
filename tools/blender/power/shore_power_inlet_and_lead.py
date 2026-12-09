"""Victron Power Inlet 16 A (polyamide, with cover) + Shore Power Cord 15 m 16 A, hero model
(item: data/items/power/shore-power-inlet-and-lead.json).

pick.dimensions_mm is null. Size: one WebSearch gave an 87 mm outer size for the Victron 16 A inlet
(stainless version; the polyamide one shares the CEE 60309 housing); the model uses an 88 x 88 mm
flange, a 60 mm deep body, and standard IEC 60309 16 A 3-pin connectors (about 62 mm across the
collar, 200 mm long). The 15 m cord is shown as a loose flat coil of about 340 mm, H07RN-F
3G2.5 (about 11 mm across); the CEE/Schuko adapter in the kit is not shown.
Built from the Victron product photos: dark-grey glass-filled polyamide flange with the round
spring cover flipped up, blue CEE inlet shroud with three brass pins (earth pin at 6 o'clock),
black rubber cord with the blue CEE connector at the front and the blue CEE plug at the back.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/shore_power_inlet_and_lead.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math, random
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "shore-power-inlet-and-lead"
CR = 0.0055                 # cord radius
FL = 0.088                  # inlet flange size
INLET = (-0.200, 0.035)     # inlet position (x, y)
COIL_C = (0.045, -0.005)    # coil centre
COIL_R = 0.150


def mats():
    return {
        "poly": MAT.plastic("SH_Polyamide", "#3a3d40", 0.48, 2600, 0.07),
        "blue": MAT.plastic("SH_Blue", "#1f5fb4", 0.38, 2600, 0.05),
        "blue_dk": MAT.plastic("SH_BlueDark", "#174b8f", 0.45, 2600, 0.06),
        "brass": MAT.metal("SH_Brass", "#cdaa66", 0.28),
        "cord": MAT.rubber("SH_Cord", "#1a1b1c", 0.62),
        "hole": MAT.simple("SH_Hole", (0.003, 0.003, 0.003, 1), 0.7),
        "print": MAT.simple("SH_Print", "#e9ebed", 0.5),
        "steel": MAT.metal("SH_Steel", "#b9bcbf", 0.3),
    }


def group(name, objs, loc, rot):
    e = bpy.data.objects.new(name, None)
    S.prod_coll().objects.link(e)
    for o in objs:
        o.parent = e
    e.location = loc
    e.rotation_euler = rot
    return e


def inlet(M):
    """Built facing -Y with the flange front at y = 0, flange bottom on the floor."""
    zc = FL / 2
    parts = []
    fl = S.obj("SH_Flange", S.rbox((FL, 0.007, FL), (0, 0.0035, zc), 0.011, 1, 10), M["poly"])
    S.cut(fl, S.cyl_bm(0.0305, 0.03, (0, 0, zc), "Y", 64), "SH_FlangeHole_cut")
    S.soften(fl, 0.0015, 3, 35)
    parts.append(fl)
    for sx in (-1, 1):   # mounting screws in the corners
        for sz in (-1, 1):
            o = S.soften(S.obj(f"SH_Screw_{sx}{sz}", S.cyl_bm(0.0028, 0.0014, (sx * 0.032, -0.0006, zc + sz * 0.032), "Y", 24),
                               M["steel"]), 0.0008, 2, 35)
            parts.append(o)
    # raised round boss and blue shroud with the pins
    boss = S.obj("SH_Boss", S.cyl_bm(0.0345, 0.010, (0, -0.004, zc), "Y", 64), M["poly"])
    S.cut(boss, S.cyl_bm(0.0255, 0.03, (0, -0.004, zc), "Y", 64), "SH_BossHole_cut")
    S.soften(boss, 0.0012, 3, 35)
    parts.append(boss)
    sh = S.obj("SH_Shroud", S.cyl_bm(0.0255, 0.030, (0, 0.006, zc), "Y", 64), M["blue"])
    S.cut(sh, S.cyl_bm(0.0215, 0.03, (0, -0.006, zc), "Y", 64), "SH_ShroudIn_cut")
    S.soften(sh, 0.0006, 2, 35)
    parts.append(sh)
    parts.append(S.obj("SH_PinBase", S.cyl_bm(0.0216, 0.002, (0, 0.009, zc), "Y", 64), M["blue_dk"]))
    # key notch rib at 12 o'clock inside the shroud
    parts.append(S.obj("SH_Key", S.box_bm((0.004, 0.022, 0.003), (0, -0.002, zc + 0.0205)), M["blue"]))
    pins = [(0, -0.0145, 0.0034), (-0.0125, 0.0072, 0.0025), (0.0125, 0.0072, 0.0025)]   # earth at 6 o'clock
    for i, (px, pz, r) in enumerate(pins):
        o = S.soften(S.obj(f"SH_Pin_{i}", S.cyl_bm(r, 0.018, (px, -0.0005, zc + pz), "Y", 24), M["brass"]), r * 0.4, 2, 35)
        parts.append(o)
    # body behind the flange
    parts.append(S.obj("SH_Body", S.cyl_bm(0.031, 0.055, (0, 0.007 + 0.0275, zc), "Y", 64), M["poly"]))
    # round spring cover, hinged at the top of the boss and flipped up
    hz = zc + 0.0375
    cov_parts = []
    c = S.obj("SH_Cover", S.cyl_bm(0.0355, 0.006, (0, -0.003, -0.0355), "Y", 64), M["poly"])
    S.soften(c, 0.0015, 3, 35)
    cov_parts.append(c)
    cov_parts.append(S.obj("SH_CoverSeal", S.cyl_bm(0.029, 0.0015, (0, 0.0006, -0.0355), "Y", 64),
                           MAT.rubber("SH_Seal", "#2a2c2e", 0.8)))
    cov_parts.append(S.soften(S.obj("SH_CoverTab", S.rbox((0.014, 0.008, 0.006), (0, -0.004, -0.071), 0.002, 1, 6),
                                    M["poly"]), 0.0008, 2, 35))
    for o in cov_parts:
        o.location = (0, -0.009, hz)
        o.rotation_euler = (-math.radians(160), 0, 0)
        parts.append(o)
    parts.append(S.obj("SH_Hinge", S.cyl_bm(0.003, 0.026, (0, -0.009, hz), "X", 24), M["poly"]))
    S.text("SH_Rating", "16A  230V", "segoeuib.ttf", 0.0040, (0, -0.0003, 0.0085), M["print"], align="CENTER")
    parts.append(bpy.data.objects["SH_Rating"])
    return parts


def cee(prefix, M, male):
    """IEC 60309 16 A plug (male) or connector (female) along +X, front face at x = 0, axis at z = 0."""
    parts = []
    # front collar with the coupling ring
    col = S.obj(f"{prefix}_Collar", S.cyl_bm(0.031, 0.034, (-0.017, 0, 0), "X", 64), M["blue"])
    S.cut(col, S.cyl_bm(0.0245 if not male else 0.022, 0.03, (-0.006 + 0.0, 0, 0), "X", 64), f"{prefix}_Mouth_cut")
    S.soften(col, 0.0015, 3, 35)
    parts.append(col)
    face = S.obj(f"{prefix}_Face", S.cyl_bm(0.025, 0.002, (-0.020, 0, 0), "X", 64), M["blue_dk"])
    parts.append(face)
    if male:
        for i, (py, pz, r) in enumerate([(0, -0.0145, 0.0034), (-0.0125, 0.0072, 0.0025), (0.0125, 0.0072, 0.0025)]):
            parts.append(S.obj(f"{prefix}_Pin_{i}", S.cyl_bm(r, 0.016, (-0.012, py, pz), "X", 24), M["brass"]))
    else:
        for i, (py, pz, r) in enumerate([(0, -0.0145, 0.0042), (-0.0125, 0.0072, 0.0032), (0.0125, 0.0072, 0.0032)]):
            parts.append(S.obj(f"{prefix}_Socket_{i}", S.cyl_bm(r, 0.0006, (-0.0187, py, pz), "X", 24), M["hole"]))
    # grip body with ribs, tapering to the gland
    body = S.obj(f"{prefix}_Body", S.cyl_bm(0.0255, 0.090, (-0.034 - 0.045, 0, 0), "X", 64, r2=0.0225), M["blue"])
    S.soften(body, 0.001, 2, 35)
    parts.append(body)
    for k in range(10):
        a = 2 * math.pi * k / 10
        bm = S.rbox((0.060, 0.004, 0.006), (-0.080, 0, 0), 0.0015, 0, 4)
        rib = S.obj(f"{prefix}_Rib_{k}", bm, M["blue"])
        rib.location = (0, -math.sin(a) * 0.0245, math.cos(a) * 0.0245)
        rib.rotation_euler = (a, 0, 0)
        parts.append(rib)
    parts.append(S.soften(S.obj(f"{prefix}_Gland", S.cyl_bm(0.018, 0.040, (-0.144, 0, 0), "X", 48, r2=0.010),
                                M["blue_dk"]), 0.001, 2, 35))
    parts.append(S.obj(f"{prefix}_Nut", S.cyl_bm(0.0195, 0.012, (-0.128, 0, 0), "X", 10), M["blue_dk"]))
    return parts


def place(grp_parts, name, gland, ang_deg):
    """Put a CEE part so its gland end sits at `gland` (x, y) and its front points along ang_deg."""
    a = math.radians(ang_deg)
    front = (gland[0] + 0.164 * math.cos(a), gland[1] + 0.164 * math.sin(a), 0.031)
    group(name, grp_parts, front, (0, 0, a))
    return a


def coil(M, con_gland, con_ang, plug_gland, plug_ang):
    random.seed(7)
    pts = []
    per = 14
    cx, cy = COIL_C
    n = int(6.5 * per)
    for i in range(n + 1):
        a = 2 * math.pi * i / per + math.pi
        k = i / per
        r = COIL_R + 0.010 * math.sin(3.1 * a + k) + random.uniform(-0.004, 0.004) - 0.004 * k
        z = CR + CR * 1.7 * (0.5 + 0.5 * math.sin(a * 2 + k * 1.7)) + (CR * 1.2 if k > 4 else 0)
        pts.append((cx + r * math.cos(a), cy + r * 0.92 * math.sin(a), z))
    pts = pts[1:-1]
    def lead(g, ang, sgn):
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)
        return [(g[0] - ux * 0.002, g[1] - uy * 0.002, 0.031), (g[0] - ux * 0.030, g[1] - uy * 0.030, 0.020),
                (g[0] - ux * 0.055, g[1] - uy * 0.055, CR)]
    start = lead(con_gland, con_ang, 1)
    end = lead(plug_gland, plug_ang, -1)[::-1]
    S.tube("SH_Cord", start + pts + end, CR, M["cord"], res=6, bevel_res=4)


def build_model():
    S.clear_product()
    M = mats()
    group("SH_Inlet", inlet(M), (INLET[0], INLET[1], 0), (0, 0, math.radians(18)))
    con_g, con_a = (-0.150, -0.150), -35      # connector at the front, face toward the camera
    plg_g, plg_a = (0.235, 0.040), 95         # plug at the back right
    place(cee("SH_Con", M, male=False), "SH_Connector", con_g, con_a)
    place(cee("SH_Plg", M, male=True), "SH_Plug", plg_g, plg_a)
    coil(M, con_g, con_a, plg_g, plg_a)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    studio.frame_camera((0.47, 0.34, 0.10), fill=0.74)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
