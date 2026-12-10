"""Caso VC100 vacuum sealer, hero model (item: data/items/food/vacuum-sealer.json).

Sizes from the item: 385 x 90 x 170 mm (read as width x height x depth), 1.8 kg, 230 V, 120 W, double seal up
to 30 cm. Shape from maker photos as remembered: a long, low unit with a black moulded base and a hinged lid
topped by a brushed stainless panel, rounded ends, a dark glossy control strip along the front of the lid
with round buttons (vacuum and seal, seal only, stop) and status LEDs, lid-release buttons on both ends and
a dark parting line round the joint. Button labels are short generic words; panel, button and release
shapes are estimates. No logo.

Built from scripted geometry (tools/blender/boxes.py from B16, shapes.py, materials.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/vacuum_sealer.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, boxes as BX
for _m in (MAT, S, studio, BX):
    importlib.reload(_m)

ITEM = "vacuum-sealer"
R = math.radians
W, H, D = 0.385, 0.090, 0.170
ZJ = 0.052          # lid joint
RP = 0.040          # plan corner radius


def mats():
    return {
        "base": MAT.plastic("VS_Base", "#161718", 0.48, 2200, 0.06),
        "lid": MAT.plastic("VS_Lid", "#1a1b1d", 0.40, 2200, 0.05),
        "ss": MAT.brushed_aluminium("VS_SS", (0.62, 0.63, 0.64, 1), 0.24, "X"),
        "panel": MAT.simple("VS_Panel", "#0c0d0e", 0.12, 0.0, 0.5),
        "btn": MAT.plastic("VS_Btn", "#2a2c2f", 0.32, 2600, 0.03),
        "print": MAT.simple("VS_Print", "#d8dadc", 0.4),
        "led_b": MAT.emissive("VS_LedB", "#4fa3ff", 3.0),
        "led_off": MAT.simple("VS_LedOff", "#3a3c3e", 0.3),
        "gap": MAT.simple("VS_Gap", "#030303", 0.9),
        "rubber": MAT.rubber("VS_Rubber", "#111213", 0.8),
    }


def shell(M):
    parts = []
    base = S.obj("VS_BaseShell", BX.taper_box_bm([(0.004, W - 0.012, D - 0.012, RP - 0.006), (0.010, W - 0.004, D - 0.004, RP - 0.002),
                                                  (ZJ - 0.002, W, D, RP)], RP), M["base"])
    S.sharpen(base, 40)
    S.soften(base, 0.002, 3, 35)
    gap = S.obj("VS_Gap", BX.taper_box_bm([(ZJ - 0.002, W - 0.002, D - 0.002, RP - 0.001), (ZJ + 0.0015, W - 0.002, D - 0.002, RP - 0.001)],
                                         RP), M["gap"])
    lid = S.obj("VS_LidShell", BX.taper_box_bm([(ZJ + 0.0015, W, D, RP), (H - 0.016, W - 0.002, D - 0.002, RP - 0.001),
                                                (H - 0.006, W - 0.012, D - 0.012, RP - 0.006), (H - 0.002, W - 0.026, D - 0.026, RP - 0.013)],
                                               RP), M["lid"])
    S.sharpen(lid, 40)
    S.soften(lid, 0.002, 3, 35)
    parts += [base, gap, lid]
    # brushed stainless top panel (back two thirds of the lid)
    ss = S.obj("VS_TopSS", BX.taper_box_bm([(H - 0.0035, W - 0.050, 0.098, 0.020), (H, W - 0.054, 0.094, 0.018)], 0.02),
               M["ss"])
    ss.location = (0, 0.026, 0)
    S.sharpen(ss, 40)
    parts.append(ss)
    # feet
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = S.obj(f"VS_Foot{sx}{sy}", S.cyl_bm(0.010, 0.005, (sx * (W / 2 - 0.040), sy * (D / 2 - 0.035), 0.0025),
                                                   "Z", 24), M["rubber"])
            parts.append(f)
    # lid-release buttons on both ends
    for sx in (-1, 1):
        rb = S.obj(f"VS_Release{sx}", S.rbox((0.010, 0.050, 0.020), (sx * (W / 2 - 0.002), 0, ZJ - 0.008), 0.008, 0, 8),
                   M["btn"])
        S.soften(rb, 0.0015, 2, 30)
        parts.append(rb)
    return parts


def controls(M):
    parts = []
    zt = H - 0.0015
    yc = -0.048
    pn = S.obj("VS_Panel", S.rbox((0.230, 0.032, 0.0015), (0, yc, zt), 0.010, 2, 6), M["panel"])
    S.soften(pn, 0.0006, 2, 30)
    parts.append(pn)
    labels = (("VAC + SEAL", -0.070), ("SEAL", 0.0), ("STOP", 0.070))
    for txt, x in labels:
        b = S.obj(f"VS_Btn{x:+.2f}", S.lathe_bm([(0, 0), (0.0085, 0), (0.0085, 0.0015), (0.0075, 0.0025), (0, 0.0028)],
                                                 (x - 0.022, yc, zt + 0.0007), 48), M["btn"])
        S.sharpen(b, 40)
        parts.append(b)
        parts.append(S.text(f"VS_L{x:+.2f}", txt, "arialbd.ttf", 0.0062, (x - 0.010, yc - 0.002, zt + 0.0009), M["print"],
                            align="LEFT", extrude=0.00005, facing="+Z"))
    for k, x in enumerate((-0.104, -0.096)):
        led = S.obj(f"VS_Led{k}", S.cyl_bm(0.0018, 0.0006, (x, yc + 0.006, zt + 0.0009), "Z", 16),
                    M["led_b"] if k == 0 else M["led_off"])
        parts.append(led)
    parts.append(S.text("VS_Max", "MAX 30 cm", "arial.ttf", 0.0055, (0.104, yc - 0.002, zt + 0.0009), M["print"],
                        align="RIGHT", extrude=0.00005, facing="+Z"))
    return parts


def build_model():
    S.clear_product()
    M = mats()
    shell(M)
    controls(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.7)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
