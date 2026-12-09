"""RAM Mounts tablet mount: RAM-VB-148 no-drill vehicle base with the RAM-101-225B2-SAM52CP-V7CU
powered dock bundle for the Galaxy Tab Active5 Pro, hero model (item: data/items/comms/tablet-mount.json).

pick.dimensions_mm is null and one WebSearch found no published size, so the sizes are estimates from
RAM's photos and the standard RAM C-size (1.5-inch, 38 mm) ball system: steel no-drill bracket about
180 x 70 mm with a 100 mm riser, round ball base 64 mm, double-socket arm about 225 mm between ball
centres, dock about 255 x 175 mm to take the 242.9 x 170.2 mm tablet in its RAM skin.
The dock is shown empty (the tablet is its own page), tilted back 15 degrees and facing the camera;
the arm runs back and to the right to the bracket so all three parts read.
Built from the RAM photos: black powder-coated steel bracket with slots, black rubber balls, black
aluminium arm halves with the wing knob, black composite cradle with the bottom cup, pogo-pin pad
and the spring-loaded top jaw, USB-C lead out of the cup.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/tablet_mount.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
import bmesh
from mathutils import Vector, Matrix
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "tablet-mount"
BALL_R = 0.019
TILT = math.radians(-15)
DOCK_C = Vector((0.0, -0.02, 0.215))
B1 = Vector((0.175, 0.085, 0.130))


def mats():
    return {
        "steel": MAT.powder_coat("RM_Steel", "#1a1b1c", 0.55),
        "rubber": MAT.rubber("RM_Ball", "#1c1d1e", 0.7),
        "arm": MAT.powder_coat("RM_Arm", "#161718", 0.48),
        "dock": MAT.plastic("RM_Dock", "#17181a", 0.62, 2600, 0.07),
        "knob": MAT.plastic("RM_Knob", "#141516", 0.55, 2600, 0.06),
        "screw": MAT.metal("RM_Screw", "#9a9da0", 0.3),
        "gold": MAT.metal("RM_Gold", "#d9b45a", 0.22),
        "pad": MAT.rubber("RM_Pad", "#232426", 0.85),
        "logo": MAT.simple("RM_Logo", "#8d9095", 0.45),
        "hole": MAT.simple("RM_Hole", (0.004, 0.004, 0.004, 1), 0.7),
        "cable": MAT.rubber("RM_Cable", "#121314", 0.55),
    }


def ball(name, c, M):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=BALL_R)
    o = S.obj(name, bm, M["rubber"])
    o.location = c
    return o


def bracket(M):
    x0, y0 = B1.x, B1.y
    parts = []
    fp = S.obj("RM_Floor", S.rbox((0.180, 0.070, 0.004), (x0, y0 - 0.010, 0.002), 0.006, 2, 6), M["steel"])
    S.soften(fp, 0.0008, 2, 35)
    S.cut(fp, S.merge_bm([S.rbox((0.026, 0.010, 0.02), (x0 + sx * 0.062, y0 - 0.010, 0.002), 0.0049, 2, 8)
                          for sx in (-1, 1)]), "RM_Slots_cut")
    parts.append(fp)
    rs = S.obj("RM_Riser", S.rbox((0.064, 0.004, 0.104), (x0, y0 + 0.023, 0.054), 0.004, 1, 6), M["steel"])
    S.soften(rs, 0.0008, 2, 35)
    S.cut(rs, S.rbox((0.030, 0.02, 0.040), (x0, y0 + 0.023, 0.052), 0.008, 1, 8), "RM_Light_cut")
    parts.append(rs)
    tf = S.obj("RM_Top", S.rbox((0.064, 0.062, 0.004), (x0, y0 - 0.006, 0.104), 0.006, 2, 6), M["steel"])
    S.soften(tf, 0.0008, 2, 35)
    parts.append(tf)
    # bolts in the floor slots
    for k, sx in enumerate((-1, 1)):
        parts.append(S.obj(f"RM_Bolt{k}", S.hex_bm(0.0075, 0.005, (x0 + sx * 0.062, y0 - 0.010, 0.0065)), M["screw"]))
        parts.append(S.obj(f"RM_Washer{k}", S.cyl_bm(0.010, 0.0012, (x0 + sx * 0.062, y0 - 0.010, 0.0046), "Z", 32),
                           M["screw"]))
    # round ball base with four screws, neck and ball
    bz = 0.106
    base = S.obj("RM_Base", S.cyl_bm(0.032, 0.006, (x0, y0 - 0.006, bz + 0.003), "Z", 64, r2=0.030), M["arm"])
    S.soften(base, 0.0012, 2, 35)
    parts.append(base)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        parts.append(S.obj(f"RM_BScrew{k}", S.cyl_bm(0.0032, 0.0016, (x0 + 0.022 * math.cos(a),
                                                                         y0 - 0.006 + 0.022 * math.sin(a), bz + 0.0066),
                                                      "Z", 24), M["screw"]))
    parts.append(S.obj("RM_Neck", S.cyl_bm(0.011, 0.012, (x0, y0 - 0.006, bz + 0.012), "Z", 40, r2=0.009), M["arm"]))
    return parts


def arm(M, p0, p1):
    d = p1 - p0
    L = d.length
    parts = []
    w = 0.030
    for k, sx in enumerate((-1, 1)):
        h = S.obj(f"RM_ArmHalf{k}", S.rbox((0.009, w, L + w), (sx * 0.0135, 0, L / 2), w / 2 - 0.0002, 0, 12),
                  M["arm"])
        S.soften(h, 0.0018, 3, 30)
        parts.append(h)
    # socket bulges around the balls
    for k, z in enumerate((0.0, L)):
        for j, sx in enumerate((-1, 1)):
            parts.append(S.obj(f"RM_Cup{k}{j}", S.cyl_bm(0.017, 0.006, (sx * 0.0195, 0, z), "X", 40, r2=0.012),
                               M["arm"]))
    # wing knob and bolt in the middle
    m = L / 2
    parts.append(S.obj("RM_Bolt", S.cyl_bm(0.004, 0.044, (0, 0, m), "X", 24), M["screw"]))
    kb = S.obj("RM_KnobHub", S.cyl_bm(0.013, 0.010, (0.025, 0, m), "X", 40), M["knob"])
    S.soften(kb, 0.0015, 2, 35)
    wing = S.obj("RM_Wing", S.rbox((0.012, 0.010, 0.050), (0.033, 0, m), 0.0048, 0, 8), M["knob"])
    S.soften(wing, 0.002, 3, 30)
    parts += [kb, wing]
    parts.append(S.obj("RM_Nut", S.hex_bm(0.0065, 0.004, (-0.0205, 0, m), "X"), M["screw"]))
    g = S.group("RM_Arm", parts, loc=p0)
    g.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return g


def dock(M):
    parts = []
    DW, DH = 0.255, 0.175
    back = S.obj("RM_DockBack", S.rbox((DW - 0.020, 0.008, DH - 0.030), (0, 0.010, 0.004), 0.016, 1, 10), M["dock"])
    S.soften(back, 0.0015, 2, 35)
    S.cut(back, S.merge_bm([S.rbox((0.060, 0.03, 0.050), (sx * 0.068, 0.010, 0.006), 0.012, 1, 8)
                            for sx in (-1, 1)]), "RM_Win_cut")
    parts.append(back)
    # vertical spine behind with the ball plate
    sp = S.obj("RM_Spine", S.rbox((0.050, 0.010, DH - 0.040), (0, 0.018, 0.004), 0.010, 1, 8), M["dock"])
    S.soften(sp, 0.0015, 2, 35)
    parts.append(sp)
    dp = S.obj("RM_Diamond", S.rbox((0.052, 0.006, 0.052), (0, 0.026, 0.004), 0.010, 1, 8), M["arm"])
    dp.rotation_euler = (0, math.radians(45), 0)
    parts.append(dp)
    # bottom cup: full-width tray with a front lip, pogo pad and USB-C lead
    zb = -DH / 2 + 0.010
    cup = S.obj("RM_Cup", S.rbox((DW, 0.040, 0.022), (0, -0.004, zb), 0.008, 1, 8), M["dock"])
    S.soften(cup, 0.0015, 2, 35)
    S.cut(cup, S.rbox((DW - 0.016, 0.026, 0.03), (0, -0.007, zb + 0.016), 0.006, 2, 8), "RM_CupIn_cut")
    parts.append(cup)
    pad = S.obj("RM_Pogo", S.rbox((0.040, 0.012, 0.004), (0, -0.002, zb + 0.0005), 0.003, 2, 6), M["pad"])
    parts.append(pad)
    for k in range(5):
        parts.append(S.obj(f"RM_Pin{k}", S.cyl_bm(0.0012, 0.0014, (-0.010 + k * 0.005, -0.002, zb + 0.0028), "Z", 16),
                           M["gold"]))
    for k, sx in enumerate((-1, 1)):    # side guides
        gd = S.obj(f"RM_Guide{k}", S.rbox((0.012, 0.030, 0.050), (sx * (DW / 2 - 0.006), -0.002, zb + 0.030),
                                          0.004, 1, 6), M["dock"])
        S.soften(gd, 0.0012, 2, 35)
        parts.append(gd)
    # spring-loaded top jaw
    zt = DH / 2 - 0.004
    jaw = S.obj("RM_Jaw", S.rbox((0.100, 0.034, 0.016), (0, -0.004, zt), 0.006, 1, 8), M["dock"])
    S.soften(jaw, 0.0015, 2, 35)
    S.cut(jaw, S.rbox((0.090, 0.022, 0.012), (0, -0.008, zt - 0.009), 0.004, 1, 6), "RM_JawIn_cut")
    parts.append(jaw)
    slide = S.obj("RM_Slide", S.rbox((0.060, 0.010, 0.040), (0, 0.014, zt - 0.020), 0.005, 1, 6), M["dock"])
    parts.append(slide)
    grip = S.obj("RM_Grip", S.rbox((0.036, 0.008, 0.006), (0, -0.004, zt + 0.010), 0.003, 1, 6), M["pad"])
    parts.append(grip)
    for k, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):   # rubber back pads
        parts.append(S.obj(f"RM_BackPad{k}", S.rbox((0.030, 0.003, 0.012), (sx * 0.068, 0.0050, 0.006 + sz * 0.043),
                                                     0.004, 1, 6), M["pad"]))
    parts.append(S.text("RM_LogoTxt", "RAM", "bahnschrift.ttf", 0.010, (0, 0.0055, -0.050), M["logo"],
                        align="CENTER", spacing=1.2))
    return parts


def build_model():
    S.clear_product()
    M = mats()
    bracket(M)
    ball("RM_Ball1", B1, M)
    dk = S.group("RM_Dock", dock(M), loc=DOCK_C, rot=(TILT, 0, 0))
    bpy_ball_local = Vector((0, 0.034 + BALL_R * 0.6, 0.004))
    B2 = DOCK_C + Matrix.Rotation(TILT, 3, "X") @ bpy_ball_local
    ball("RM_Ball2", B2, M)
    arm(M, B1, B2)
    # USB-C lead from the back of the cup down to the floor
    p = DOCK_C + Matrix.Rotation(TILT, 3, "X") @ Vector((0.030, 0.012, -0.080))
    pts = [tuple(p), (p.x + 0.004, p.y + 0.010, p.z - 0.040), (p.x + 0.020, p.y + 0.030, 0.050),
           (p.x + 0.040, p.y + 0.050, 0.010), (p.x + 0.075, p.y + 0.050, 0.004), (p.x + 0.100, p.y + 0.020, 0.004)]
    S.tube("RM_Lead", pts, 0.0022, M["cable"])
    S.obj("RM_Plug", S.rbox((0.010, 0.018, 0.006), (0, 0, 0), 0.0025, 1, 6), M["dock"]).location = (p.x, p.y - 0.004,
                                                                                                    p.z + 0.004)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.72, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
