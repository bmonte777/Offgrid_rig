"""Milwaukee M18 FUEL 1/2 in mid-torque impact wrench M18 FMTIW2F12, hero model
(item: data/items/recovery/impact-wrench.json).

pick.dimensions_mm is null. One WebSearch (Toolstop UK listing and a Milwaukee datasheet): 152 mm
overall length; height with the 5 Ah pack about 250 mm and handle about 40 mm across (estimates from
photos). Built as the shared M18 XC 5.0 pack (tools/blender/m18.py) fitted under the foot, the red foot
with the mode button and its LEDs and the work light, the black rubber pistol grip lofted from rounded sections with
the trigger and the forward/reverse button, the red motor housing turned as a solid of revolution with
the black rear cap and vent slots, the grey metal hammer case and the 1/2 in square anvil with its
friction ring. Shown standing on its battery, nose to the right.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/impact_wrench.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector, Matrix
import materials as MAT, shapes as S, studio, m18 as M18
for _m in (MAT, S, studio, M18):
    importlib.reload(_m)

ITEM = "impact-wrench"
ZB = 0.218            # body axis height
FOOT_Z = M18.BAT[2]   # top of the pack


def lathe_x(name, profile, mat, x0=0.0, z=ZB, segs=64):
    """Solid of revolution about the X axis: profile of (r, x) from rear to front."""
    bm = S.lathe_bm([(r, x) for r, x in profile], (0, 0, 0), segs)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"))
    for v in bm.verts:
        v.co.x += x0
        v.co.z += z
    return S.obj(name, bm, mat)


def body(M):
    parts = []
    # red motor housing (rear) and black rear cap
    red = lathe_x("IW_Motor", [(0.0, -0.058), (0.026, -0.058), (0.032, -0.054), (0.0345, -0.046),
                               (0.0355, -0.020), (0.0355, 0.012), (0.0340, 0.016), (0.0, 0.016)], M["red"])
    parts.append(red)
    cap = lathe_x("IW_Cap", [(0.0, -0.069), (0.018, -0.069), (0.026, -0.066), (0.0305, -0.060),
                             (0.0322, -0.052), (0.0, -0.052)], M["rubber"])
    parts.append(cap)
    # grey hammer case, tapering to the nose
    gc = lathe_x("IW_Case", [(0.0, 0.014), (0.0335, 0.014), (0.0335, 0.030), (0.0315, 0.046),
                             (0.0255, 0.058), (0.0195, 0.062), (0.0, 0.062)], M["grey"])
    S.soften(gc, 0.0012, 2, 25)
    parts.append(gc)
    # anvil: 1/2 in square with the friction ring groove, and its round shoulder
    parts.append(lathe_x("IW_Shoulder", [(0.0, 0.060), (0.0115, 0.060), (0.0115, 0.067), (0.0, 0.067)],
                         M["dark_steel"]))
    sq = S.obj("IW_Anvil", S.box_bm((0.019, 0.0127, 0.0127), (0.0765, 0, ZB)), M["dark_steel"])
    S.soften(sq, 0.0008, 2, 30)
    parts.append(sq)
    parts.append(S.obj("IW_Ring", S.cyl_bm(0.0078, 0.0028, (0.0795, 0, ZB), "X", 32), M["steel"]))
    # vent slots on the visible side of the motor housing
    for k in range(4):
        x = -0.0485 + k * 0.0042
        parts.append(S.obj(f"IW_Vent{k}", S.rbox((0.0028, 0.006, 0.022), (x, -0.0335, ZB + 0.004), 0.0012, 1, 4),
                           M["hole"]))
    # MILWAUKEE wordmark on the housing side, FUEL badge behind it
    parts.append(S.text("IW_Brand", "MILWAUKEE", "impact.ttf", 0.0074, (-0.010, -0.0357, ZB - 0.010),
                        M["white"], align="CENTER", spacing=1.05))
    fb = S.plate("IW_FuelBadge", 0.022, 0.0085, (-0.010, -0.0356, ZB + 0.008), M["black"], r=0.0015)
    parts.append(fb)
    parts.append(S.text("IW_Fuel", "FUEL", "impact.ttf", 0.0062, (-0.010, -0.0359, ZB + 0.0058),
                        M["print_red"], align="CENTER"))
    # red fin joining the housing to the grip
    fin = S.obj("IW_Fin", S.profile_bm(S.smooth_outline([(-0.044, ZB - 0.010), (0.014, ZB - 0.010),
                                                          (0.016, ZB - 0.042), (-0.050, ZB - 0.042)], 3),
                                       0.044, 0.0, "XZ"), M["red"])
    S.soften(fin, 0.006, 3, 30)
    parts.append(fin)
    return parts


def grip(M):
    parts = []
    # lofted from rounded sections: leaning back a little, fuller at the palm swell
    rings = []
    z0, z1 = FOOT_Z + 0.016, ZB - 0.026
    for k in range(25):
        t = k / 24
        z = z0 + (z1 - z0) * t
        cx = -0.012 - 0.010 * t
        hx = 0.026 + 0.003 * math.sin(math.pi * t) + 0.004 * t
        hy = 0.019 + 0.0015 * math.sin(math.pi * t)
        rings.append([(p[0], p[2], z) for p in S.superellipse(cx, 0, hx, hy, 40, 0.75, "XZ")])
    g = S.obj("IW_Grip", S.loft_bm(rings), M["rubber"])
    S.soften(g, 0.002, 2, 30)
    parts.append(g)
    # trigger and forward/reverse button
    trig = S.smooth_outline([(0.010, ZB - 0.072), (0.026, ZB - 0.068), (0.025, ZB - 0.040), (0.012, ZB - 0.036)], 3)
    t = S.obj("IW_Trigger", S.profile_bm(trig, 0.016, 0.0, "XZ"), M["black"])
    S.soften(t, 0.003, 3, 30)
    parts.append(t)
    parts.append(S.obj("IW_FwdRev", S.rbox((0.009, 0.050, 0.008), (0.012, 0, ZB - 0.031), 0.003, 1, 6), M["red"]))
    return parts


def foot(M):
    parts = []
    z0 = FOOT_Z - 0.002
    out = S.smooth_outline([(-0.060, z0), (0.064, z0), (0.064, z0 + 0.016), (0.036, z0 + 0.030),
                            (-0.050, z0 + 0.030), (-0.062, z0 + 0.020)], 3)
    f = S.obj("IW_Foot", S.profile_bm(out, 0.074, 0.0, "XZ"), M["red"])
    S.soften(f, 0.006, 3, 30)
    parts.append(f)
    # mode button and four LEDs on the sloping top front of the foot, work light in the nose of the foot
    parts.append(S.obj("IW_ModeBtn", S.rbox((0.012, 0.016, 0.004), (0.048, -0.010, z0 + 0.023), 0.003, 2, 6),
                       M["black"]))
    for k in range(4):
        parts.append(S.obj(f"IW_ModeLed{k}", S.box_bm((0.003, 0.003, 0.002), (0.044 + k * 0.004, 0.012, z0 + 0.024)),
                           M["led"]))
    parts.append(S.obj("IW_Light", S.cyl_bm(0.006, 0.002, (0.0645, 0, z0 + 0.010), "X", 32), M["lens"]))
    return parts


def build_model():
    S.clear_product()
    M = M18.mats("IW")
    pack = M18.battery("IW_Bat", M, (0.002, 0, 0))
    parts = [pack] + body(M) + grip(M) + foot(M)
    # nose to the right, side toward the camera, turned a little toward the viewer
    S.group("IW", parts, (0, 0, 0), (0, 0, math.radians(15)))
    return S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    size = build_model()
    studio.frame_camera(size)
    studio.fit_frame(0.70, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
