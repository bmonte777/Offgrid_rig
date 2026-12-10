"""Front Runner Wolf Pack Pro, hero model (item: data/items/food/wolf-pack-pro-boxes.json).

Sizes from the item: 510 x 400 x 230 mm outside (inside 445 x 335 x 203), 3.65 kg, 30.3 L. The item is a
pair; one box is shown. One WebSearch (Dometic, retailer listings): black impact-resistant polypropylene,
water- and dust-resistant seal, lid that nests into the base of the box above, four latches (two on each
short end) and integrated grips. Modelled with a slightly drafted body, a moulded lip band, a stacking lid
with a recessed top and raised rim, a grip pocket under the lip in the middle of each short end between its
two latches, and shallow moulded panels on the long sides. Rib, panel and latch shapes are estimates from
maker photos. No logo.

Built from scripted geometry (tools/blender/boxes.py from B16, shapes.py, materials.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/wolf_pack_pro_boxes.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, boxes as BX
for _m in (MAT, S, studio, BX):
    importlib.reload(_m)

ITEM = "wolf-pack-pro-boxes"
R = math.radians
W, D, H = 0.510, 0.400, 0.230
ZL = 0.180            # top of the body lip / lid joint
RC = 0.032


def mats():
    return {
        "pp": MAT.plastic("WP_PP", "#121314", 0.55, 1800, 0.07, 0.07),
        "pp_lid": MAT.plastic("WP_Lid", "#131415", 0.5, 1800, 0.07, 0.07),
        "latch": MAT.plastic("WP_Latch", "#0f1011", 0.42, 2600, 0.05),
        "seal": MAT.rubber("WP_Seal", "#0d0d0e", 0.8),
        "shadow": MAT.simple("WP_Shadow", "#050505", 0.9),
    }


def body(M):
    st = [(0.000, W - 0.034, D - 0.034, RC - 0.017), (0.004, W - 0.026, D - 0.026, RC - 0.013),
          (0.012, W - 0.022, D - 0.022, RC - 0.011), (ZL - 0.030, W - 0.010, D - 0.010, RC - 0.005),
          (ZL - 0.028, W - 0.002, D - 0.002, RC - 0.001), (ZL - 0.004, W, D, RC), (ZL, W - 0.004, D - 0.004, RC - 0.002)]
    b = S.obj("WP_Body", BX.taper_box_bm(st, RC), M["pp"])
    S.sharpen(b, 40)
    S.soften(b, 0.0015, 2, 35)
    # grip pockets under the lip, middle of each short end
    for sx in (-1, 1):
        S.cut(b, S.rbox((0.050, 0.130, 0.030), (sx * (W / 2 + 0.005), 0, ZL - 0.046), 0.012, 0, 8), f"WP_Grip{sx}")
    parts = [b]
    # shallow moulded panels on the long sides
    for sy in (-1, 1):
        pn = S.obj(f"WP_Panel{sy}", S.rbox((W - 0.150, 0.004, ZL - 0.080), (0, 0, 0), 0.020, 1, 8), M["pp"])
        S.soften(pn, 0.0015, 3, 30)
        y = sy * ((D - 0.016) / 2 + 0.0004)
        pn.location = (0, y, 0.016 + (ZL - 0.080) / 2 + 0.012)
        pn.rotation_euler = (R(sy * 1.1), 0, 0)
        parts.append(pn)
    seal = S.obj("WP_Seal", S.rbox((W - 0.002, D - 0.002, 0.003), (0, 0, ZL + 0.0015), RC - 0.001, 2, 10), M["seal"])
    parts.append(seal)
    return parts


def lid(M):
    z0 = ZL + 0.003
    hl = H - z0
    st = [(z0, W - 0.002, D - 0.002, RC - 0.001), (z0 + 0.020, W, D, RC), (z0 + hl - 0.006, W - 0.004, D - 0.004, RC - 0.002),
          (z0 + hl, W - 0.016, D - 0.016, RC - 0.008)]
    lb = S.obj("WP_Lid", BX.taper_box_bm(st, RC), M["pp_lid"])
    S.sharpen(lb, 40)
    S.soften(lb, 0.0025, 3, 35)
    # recessed stacking well in the top
    S.cut(lb, BX.taper_box_bm([(H - 0.010, W - 0.080, D - 0.080, RC - 0.020), (H + 0.01, W - 0.060, D - 0.060, RC - 0.012)],
                              RC), "WP_Well")
    parts = [lb]
    # small moulded ribs across the well floor
    for k in range(-2, 3):
        rb = S.obj(f"WP_Rib{k}", S.rbox((0.006, D - 0.110, 0.004), (k * 0.080, 0, H - 0.0085), 0.002, 1, 3), M["pp_lid"])
        S.soften(rb, 0.001, 2, 30)
        parts.append(rb)
    return parts


def latches(M):
    out = []
    for sx in (-1, 1):
        for y in (-0.120, 0.120):
            x = sx * (W / 2 - 0.0005)
            out.append(BX.plastic_latch(f"WP_L{sx}{y:+.2f}", (x, y, ZL - 0.040), "+X" if sx > 0 else "-X", M["latch"],
                                        w=0.040, h=0.064))
    return out


def build_model():
    S.clear_product()
    M = mats()
    body(M)
    lid(M)
    latches(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.9)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
