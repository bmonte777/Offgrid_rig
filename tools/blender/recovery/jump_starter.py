"""NOCO Boost X GBX155 lithium jump starter, hero model (item: data/items/recovery/jump-starter.json).

pick.dimensions_mm is null. Size from one WebSearch (several US retailers, e.g. Defender and USP
Motorsports): 12.03 x 6.89 x 2.72 in = 306 x 175 x 69 mm; shown standing with the 306 x 175 face
toward the camera. Built from the NOCO product photos: matt black body with grey rubber
over-moulded corner bumpers, front panel with the NOCO and BOOST X prints, power and 12V boost
buttons and the five-LED charge gauge, rubber flap over the USB-C / 12 V ports, the clamp lead
plugged into the side, and the red and black HD clamps with copper jaws lying in front.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/jump_starter.py").read())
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

ITEM = "jump-starter"
W, H, D = 0.306, 0.175, 0.069
BODY_Y = 0.045          # body sits a little back so the clamps fit in front


def mats():
    return {
        "body": MAT.plastic("JS_Body", "#18191b", 0.46, 2200, 0.08),
        "rubber": MAT.rubber("JS_Rubber", "#3c3f43", 0.78),
        "panel": MAT.plastic("JS_Panel", "#0f1011", 0.32, 2600, 0.04),
        "print": MAT.simple("JS_Print", "#eef0f2", 0.5),
        "accent": MAT.simple("JS_Accent", "#e2541b", 0.45),
        "led_on": MAT.emissive("JS_LedOn", "#ffffff", 6),
        "led_off": MAT.simple("JS_LedOff", "#2a2d30", 0.2),
        "btn": MAT.rubber("JS_Btn", "#202224", 0.6),
        "red": MAT.plastic("JS_Red", "#b5161b", 0.38, 2400, 0.05),
        "black": MAT.plastic("JS_Black", "#151617", 0.4, 2400, 0.05),
        "copper": MAT.metal("JS_Copper", "#c9825a", 0.3),
        "steel": MAT.metal("JS_Steel", "#b9bcbf", 0.3),
        "cable_r": MAT.rubber("JS_CableR", "#a5161a", 0.5),
        "cable_b": MAT.rubber("JS_CableB", "#141516", 0.5),
    }


def group(name, objs, loc, rot):
    e = bpy.data.objects.new(name, None)
    S.prod_coll().objects.link(e)
    for o in objs:
        o.parent = e
    e.location = loc
    e.rotation_euler = rot
    return e


def body(M):
    y0 = BODY_Y
    bm = S.rbox((W - 0.010, D - 0.008, H - 0.010), (0, y0, H / 2), 0.016, 1, 10)
    S.round_edges(bm, 0, 0.010, 6)
    S.soften(S.obj("JS_Body", bm, M["body"]), 0.002, 3, 30)
    # rubber corner bumpers
    for sx in (-1, 1):
        for sz in (0, 1):
            z = 0.026 if sz == 0 else H - 0.026
            bm = S.rbox((0.060, D, 0.052), (sx * (W / 2 - 0.030), y0, z), 0.016, 1, 10)
            S.round_edges(bm, 0, 0.012, 6)
            S.soften(S.obj(f"JS_Bumper_{sx}{sz}", bm, M["rubber"]), 0.002, 3, 30)
    # front panel
    fy = y0 - (D - 0.008) / 2
    S.soften(S.obj("JS_Panel", S.rbox((0.170, 0.004, 0.130), (0, fy - 0.001, H / 2), 0.012, 1, 10), M["panel"]),
             0.0015, 3, 35)
    y = fy - 0.0032
    S.text("JS_Brand", "NOCO", "bahnschrift.ttf", 0.026, (-0.072, y, 0.118), M["print"], spacing=1.12)
    S.text("JS_Model", "BOOST X", "bahnschrift.ttf", 0.016, (-0.072, y, 0.098), M["print"], spacing=1.15)
    S.text("JS_Spec", "4250A  12V  UltraSafe", "segoeuib.ttf", 0.0068, (-0.072, y, 0.086), M["print"])
    S.obj("JS_Stripe", S.box_bm((0.150, 0.0003, 0.0022), (0, y + 0.0002, 0.077)), M["accent"])
    # charge gauge: five LEDs, four lit
    for k in range(5):
        S.obj(f"JS_Led_{k}", S.rbox((0.012, 0.0008, 0.004), (-0.050 + k * 0.016, y + 0.0004, 0.062), 0.0015, 1, 4),
              M["led_on"] if k < 4 else M["led_off"])
    S.text("JS_Gauge", "25    50    75   100", "segoeuib.ttf", 0.0042, (-0.054, y, 0.052), M["print"])
    # buttons: power (right), 12V boost (left)
    for k, (bx, lab) in enumerate(((0.050, "POWER"), (-0.040, "BOOST"))):
        S.soften(S.obj(f"JS_Btn_{k}", S.cyl_bm(0.0095, 0.004, (bx, y - 0.0005, 0.032), "Y", 40), M["btn"]), 0.0015, 2, 35)
        ring = S.obj(f"JS_BtnRing_{k}", S.cyl_bm(0.0060, 0.0004, (bx, y - 0.0027, 0.032), "Y", 40), M["print"])
        S.cut(ring, S.cyl_bm(0.0050, 0.002, (bx, y - 0.0027, 0.032), "Y", 40), f"JS_BtnRingIn_{k}_cut")
        S.text(f"JS_BtnTxt_{k}", lab, "segoeuib.ttf", 0.0042, (bx + 0.016, y, 0.030), M["print"])
    # rubber port flap on the top
    S.soften(S.obj("JS_Flap", S.rbox((0.070, 0.030, 0.004), (0.060, y0, H + 0.001), 0.006, 2, 6), M["rubber"]),
             0.0012, 2, 35)
    # clamp lead socket on the left end
    S.soften(S.obj("JS_Port", S.cyl_bm(0.016, 0.014, (-W / 2 - 0.004, y0, 0.060), "X", 40), M["rubber"]), 0.002, 2, 35)
    S.soften(S.obj("JS_Plug", S.cyl_bm(0.013, 0.040, (-W / 2 - 0.028, y0, 0.060), "X", 40, r2=0.010), M["black"]),
             0.002, 2, 35)


def clamp(prefix, mat, M):
    """HD clamp lying on its side along +X (jaws at +X), on the floor."""
    parts = []
    for k, z in enumerate((0.010, 0.034)):
        bm = S.rbox((0.120, 0.034, 0.016), (-0.010, 0, z), 0.007, 0, 8)
        parts.append(S.soften(S.obj(f"{prefix}_Half_{k}", bm, mat), 0.0015, 3, 30))
        # grip ribs on the handle end
        for r in range(5):
            parts.append(S.soften(S.obj(f"{prefix}_Rib_{k}{r}", S.rbox((0.004, 0.036, 0.0035),
                                                                    (-0.060 + r * 0.008, 0, z + (0.009 if k else -0.009)),
                                                                    0.0015, 1, 4), mat), 0.0006, 2, 35))
        # copper jaw with teeth
        parts.append(S.obj(f"{prefix}_Jaw_{k}", S.box_bm((0.040, 0.030, 0.003), (0.060, 0, z + (-0.007 if k else 0.007))),
                           M["copper"]))
        for t in range(6):
            tz = z + (-0.0095 if k else 0.0095)
            bm = S.box_bm((0.004, 0.030, 0.004), (0.045 + t * 0.0065, 0, tz))
            parts.append(S.obj(f"{prefix}_Tooth_{k}{t}", bm, M["copper"]))
    # pivot and spring
    parts.append(S.obj(f"{prefix}_Pivot", S.cyl_bm(0.004, 0.044, (0.022, 0, 0.022), "Y", 24), M["steel"]))
    parts.append(S.obj(f"{prefix}_Spring", S.cyl_bm(0.008, 0.026, (0.022, 0, 0.022), "Y", 24), M["steel"]))
    return parts


def build_model():
    S.clear_product()
    M = mats()
    body(M)
    # clamps in front of the unit, cables from the lead plug
    group("JS_ClampR", clamp("JS_CR", M["red"], M), (0.075, -0.085, 0), (0, 0, math.radians(-20)))
    group("JS_ClampB", clamp("JS_CB", M["black"], M), (-0.085, -0.140, 0), (0, 0, math.radians(-2)))
    px = -W / 2 - 0.048
    S.tube("JS_LeadR", [(px, BODY_Y, 0.060), (px - 0.030, BODY_Y - 0.010, 0.030), (px - 0.030, -0.040, 0.008),
                        (-0.100, -0.052, 0.008), (-0.040, -0.050, 0.012), (0.009, -0.059, 0.022)], 0.0055, M["cable_r"])
    S.tube("JS_LeadB", [(px, BODY_Y + 0.002, 0.060), (px - 0.040, BODY_Y, 0.020), (px - 0.035, -0.080, 0.006),
                        (-0.205, -0.135, 0.010), (-0.150, -0.137, 0.022)], 0.0055, M["cable_b"])


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.7)
    build_model()
    studio.frame_camera((W + 0.11, D + 0.16, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
