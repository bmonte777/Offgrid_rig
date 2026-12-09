"""ARB CKMTA12 twin on-board compressor, hero model (item: data/items/recovery/compressor.json).

pick.dimensions_mm: 102 x 190 x 275 mm; ARB's support sheet gives about 275 wide x 190 deep x
102 mm high for the compressor (one WebSearch), which is how it is laid out here. Built from ARB
product photos: two black motor cans lying end to end along the width with their ARB badges, a
cast aluminium centre crankcase carrying the two finned cylinder heads pointing back, the black
air-filter housings, the manifold with the pressure switch and the brass outlet, all on the black
mounting base with its rubber isolators. Part sizes are estimates within the published envelope.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/compressor.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "compressor"
W, D, H = 0.275, 0.190, 0.102
BASE_T = 0.006
MOTOR_R = 0.040
MOTOR_Y = -0.040
MOTOR_Z = BASE_T + 0.008 + MOTOR_R


def mats():
    return {
        "can": MAT.powder_coat("CP_Can", "#121314", 0.38, 0.15),
        "cast": MAT.metal("CP_Cast", "#a7aaad", 0.42),
        "fins": MAT.anodised("CP_Fins", "#8e9195", 0.36),
        "base": MAT.powder_coat("CP_Base", "#1a1b1c", 0.45),
        "rubber": MAT.rubber("CP_Rubber", "#1c1d1e", 0.85),
        "filter": MAT.plastic("CP_Filter", "#141516", 0.5, 2200, 0.06),
        "brass": MAT.metal("CP_Brass", "#c9a24e", 0.28),
        "steel": MAT.metal("CP_Steel", "#c0c3c6", 0.25),
        "badge": MAT.plastic("CP_Badge", "#e5ddd0", 0.35, 2600, 0.02),
        "red": MAT.simple("CP_Red", "#c4161c", 0.4),
        "black": MAT.simple("CP_BlackPrint", "#111213", 0.45),
        "blue": MAT.plastic("CP_Blue", "#1d4f9c", 0.4, 2400, 0.03),
        "wire": MAT.rubber("CP_Wire", "#121212", 0.5),
        "redwire": MAT.rubber("CP_RedWire", "#a5161a", 0.5),
    }


def base(M):
    b = S.obj("CP_Base", S.rbox((W - 0.010, D - 0.040, BASE_T), (0, -0.005, 0.008 + BASE_T / 2), 0.012, 2, 8),
              M["base"])
    S.soften(b, 0.0015, 2, 30)
    for sx in (-1, 1):
        for sy in (-1, 1):
            S.obj(f"CP_Iso_{sx}{sy}", S.cyl_bm(0.011, 0.008, (sx * 0.112, -0.005 + sy * 0.060, 0.004), "Z", 32),
                  M["rubber"])
            S.obj(f"CP_Bolt_{sx}{sy}", S.hex_bm(0.0065, 0.004, (sx * 0.112, -0.005 + sy * 0.060, 0.016)), M["steel"])


def motor(sx, M):
    """Motor can along X, its end cap toward the outside."""
    x_in, x_out = sx * 0.034, sx * (W / 2 - 0.004)
    L = abs(x_out - x_in)
    cx = (x_in + x_out) / 2
    can = S.obj(f"CP_Motor_{sx}", S.cyl_bm(MOTOR_R, L - 0.012, (cx - sx * 0.004, MOTOR_Y, MOTOR_Z), "X", 64),
                M["can"])
    S.soften(can, 0.003, 3, 30)
    cap = S.obj(f"CP_Cap_{sx}", S.cyl_bm(MOTOR_R - 0.004, 0.012, (x_out - sx * 0.006, MOTOR_Y, MOTOR_Z), "X", 64,
                                          r2=MOTOR_R - 0.010), M["can"])
    S.soften(cap, 0.002, 2, 30)
    # brush caps and through-bolts on the end cap
    for a in (45, 225):
        r = 0.022
        y = MOTOR_Y + r * math.cos(math.radians(a))
        z = MOTOR_Z + r * math.sin(math.radians(a))
        S.obj(f"CP_Brush_{sx}{a}", S.cyl_bm(0.006, 0.006, (x_out + sx * 0.001, y, z), "X", 24), M["filter"])
    # mounting feet under the can
    S.obj(f"CP_MFoot_{sx}", S.rbox((L - 0.030, 0.050, 0.010), (cx, MOTOR_Y, BASE_T + 0.013), 0.003, 0, 4), M["base"])
    # ARB badge wrapped on the front of the can (flat badge facing -Y, slightly curved by a short width)
    y = MOTOR_Y - MOTOR_R - 0.0004
    S.plate(f"CP_Badge_{sx}", 0.050, 0.026, (cx, y, MOTOR_Z), M["badge"], r=0.004)
    S.text(f"CP_ARB_{sx}", "ARB", "arialbd.ttf", 0.016, (cx, y - 0.0003, MOTOR_Z - 0.0055), M["red"],
           align="CENTER", extrude=0.0002)
    # power leads from the motor back toward the relay
    S.tube(f"CP_Lead_{sx}", [(cx, MOTOR_Y + MOTOR_R - 0.004, MOTOR_Z + 0.020), (cx, MOTOR_Y + MOTOR_R + 0.020, MOTOR_Z),
                             (sx * 0.020, 0.080, BASE_T + 0.020)], 0.0035, M["redwire"] if sx > 0 else M["wire"])


def crankcase(M):
    c = S.obj("CP_Crank", S.rbox((0.072, 0.090, 0.064), (0, MOTOR_Y + 0.004, BASE_T + 0.008 + 0.032), 0.012, 0, 8),
              M["cast"])
    S.soften(c, 0.003, 3, 30)
    # twin cylinders pointing back (+Y), finned heads
    for k, x in enumerate((-0.020, 0.020)):
        z = MOTOR_Z + (0.004 if k else -0.004)
        S.obj(f"CP_Cyl_{k}", S.cyl_bm(0.016, 0.040, (x, 0.020, z), "Y", 48), M["cast"])
        for f in range(6):
            fin = S.obj(f"CP_Fin_{k}{f}", S.cyl_bm(0.022, 0.0022, (x, 0.006 + f * 0.0062, z), "Y", 48), M["fins"])
        hd = S.obj(f"CP_HeadC_{k}", S.rbox((0.036, 0.022, 0.040), (x, 0.052, z), 0.006, 1, 6), M["cast"])
        S.soften(hd, 0.0015, 2, 30)
        for bx in (-1, 1):
            for bz in (-1, 1):
                S.obj(f"CP_HBolt_{k}{bx}{bz}", S.cyl_bm(0.0028, 0.004, (x + bx * 0.012, 0.064, z + bz * 0.014), "Y",
                                                        16), M["steel"])
    # manifold across both heads, pressure switch and brass outlet
    m = S.obj("CP_Manifold", S.rbox((0.090, 0.016, 0.018), (0, 0.072, MOTOR_Z), 0.004, 0, 6), M["cast"])
    S.soften(m, 0.0012, 2, 30)
    sw = S.obj("CP_Switch", S.hex_bm(0.012, 0.016, (0.036, 0.074, MOTOR_Z + 0.019)), M["brass"])
    S.obj("CP_SwitchCap", S.cyl_bm(0.011, 0.020, (0.036, 0.074, MOTOR_Z + 0.037), "Z", 32), M["filter"])
    S.obj("CP_Outlet", S.cyl_bm(0.0055, 0.022, (0, 0.090, MOTOR_Z), "Y", 24), M["brass"])
    S.obj("CP_OutletNut", S.hex_bm(0.0085, 0.008, (0, 0.082, MOTOR_Z), "Y"), M["brass"])
    S.obj("CP_Safety", S.cyl_bm(0.006, 0.016, (-0.036, 0.074, MOTOR_Z + 0.017), "Z", 24), M["brass"])
    S.obj("CP_SafetyRing", S.cyl_bm(0.008, 0.002, (-0.036, 0.074, MOTOR_Z + 0.026), "Z", 24), M["steel"])
    # air filters on top of the crankcase
    for k, x in enumerate((-0.022, 0.022)):
        f = S.obj(f"CP_Filter_{k}", S.cyl_bm(0.018, 0.024, (x, MOTOR_Y + 0.004, BASE_T + 0.072 + 0.012), "Z", 48),
                  M["filter"])
        S.soften(f, 0.002, 2, 30)
        for r in range(4):
            S.obj(f"CP_FilterRib_{k}{r}", S.cyl_bm(0.0185, 0.0015, (x, MOTOR_Y + 0.004, BASE_T + 0.076 + r * 0.0055),
                                                   "Z", 48), M["filter"])


def relay(M):
    r = S.obj("CP_Relay", S.rbox((0.034, 0.030, 0.030), (0.085, 0.060, BASE_T + 0.008 + 0.015), 0.004, 2, 6),
              M["filter"])
    S.soften(r, 0.0012, 2, 30)
    S.text("CP_RelayTxt", "12V", "bahnschrift.ttf", 0.007, (0.085, 0.060 - 0.0153, BASE_T + 0.022), M["badge"],
           align="CENTER", extrude=0.0001)


def build_model():
    S.clear_product()
    M = mats()
    base(M)
    motor(-1, M)
    motor(1, M)
    crankcase(M)
    relay(M)
    S.group("CP", [o for o in S.prod_coll().objects if o.parent is None], (0, 0, 0), (0, 0, math.radians(-10)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    studio.frame_camera((W, D, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
