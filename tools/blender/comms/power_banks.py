"""Nitecore NB20000 Gen3 USB-C power bank, hero model (item: data/items/comms/power-banks.json).

118 x 69 x 21.5 mm (pick.dimensions_mm). One of the two banks is shown, standing on its end with
the ports on top. Built from the Nitecore product photos: carbon-fibre composite shell with
rounded long edges, matt black end caps, small power display and button on the face, NITECORE
wordmark and NB20000 print, two USB-C and one USB-A port in the top cap.
Shared parts: materials.carbon().

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/power_banks.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "power-banks"
W, H, D = 0.069, 0.118, 0.0215     # standing: width, height, thickness
CAP = 0.012                        # end-cap height


def build_model():
    S.clear_product()
    carbon = MAT.carbon("NB_Carbon", 0.0022, coat=0.45, rough=0.40)
    cap = MAT.plastic("NB_Cap", "#141516", 0.55, 2600, 0.07)
    nickel = MAT.metal("NB_Nickel", "#c3c5c7", 0.25)
    hole = MAT.simple("NB_Hole", (0.003, 0.003, 0.003, 1), 0.7)
    prt = MAT.simple("NB_Print", "#e9ebed", 0.5)
    glass = MAT.simple("NB_Glass", "#060708", 0.12, coat=0.4)
    lcd = MAT.emissive("NB_Lcd", "#f2f6ff", 2.5)
    blue = MAT.plastic("NB_UsbBlue", "#1f5fb4", 0.4, 2400, 0.03)
    rubber = MAT.rubber("NB_Btn", "#1a1b1c", 0.7)

    r = D / 2 - 0.0005
    body = S.obj("NB_Body", S.rbox((W, D, H - 2 * CAP + 0.002), (0, 0, H / 2), r, 2, 12), carbon)
    S.soften(body, 0.0006, 2, 30)
    for k, z in enumerate((CAP / 2, H - CAP / 2)):
        bm = S.rbox((W, D, CAP), (0, 0, z), r, 2, 12)
        S.round_edges(bm, 0, 0.002, 3, pick=lambda e, z=z: (e.verts[0].co.z > H - 0.001) if z > H / 2 else (e.verts[0].co.z < 0.001))
        S.round_edges(bm, 1, 0.002, 3, pick=lambda e, z=z: (e.verts[0].co.z > H - 0.001) if z > H / 2 else (e.verts[0].co.z < 0.001))
        S.soften(S.obj(f"NB_Cap_{k}", bm, cap), 0.0006, 2, 30)
    # ports on the top cap
    zt = H
    for k, x in enumerate((-0.018, 0.0)):
        sw, sh = 0.0090, 0.0034
        s = S.obj(f"NB_UC{k}", S.rbox((sw, sh, 0.005), (x, 0, zt - 0.002), sh / 2 - 0.00001, 2, 10), nickel)
        S.cut(s, S.rbox((sw - 0.0006, sh - 0.0006, 0.01), (x, 0, zt), sh / 2 - 0.0003, 2, 10), f"NB_UC{k}_cut")
        S.obj(f"NB_UC{k}_Back", S.box_bm((sw, sh, 0.0004), (x, 0, zt - 0.004)), hole)
        S.obj(f"NB_UC{k}_Tongue", S.box_bm((0.0066, 0.0007, 0.003), (x, 0, zt - 0.0025)), cap)
    s = S.obj("NB_UA", S.box_bm((0.0125, 0.0050, 0.006), (0.020, 0, zt - 0.0025)), nickel)
    S.cut(s, S.box_bm((0.0119, 0.0044, 0.01), (0.020, 0, zt)), "NB_UA_cut")
    S.obj("NB_UA_Back", S.box_bm((0.0125, 0.005, 0.0004), (0.020, 0, zt - 0.005)), hole)
    S.obj("NB_UA_Tongue", S.box_bm((0.011, 0.0018, 0.004), (0.020, 0.0008, zt - 0.003)), blue)
    # face: display, button, prints
    fy = -D / 2
    S.obj("NB_Display", S.rbox((0.022, 0.0008, 0.010), (0, fy - 0.0002, H - CAP - 0.016), 0.0015, 1, 6), glass)
    S.text("NB_Pct", "100", "segoeuib.ttf", 0.0068, (0, fy - 0.0008, H - CAP - 0.0185), lcd, align="CENTER")
    S.soften(S.obj("NB_Button", S.cyl_bm(0.0030, 0.0012, (0.024, fy - 0.0003, H - CAP - 0.016), "Y", 32), rubber),
             0.0004, 2, 35)
    S.text("NB_Logo", "NITECORE", "bahnschrift.ttf", 0.0060, (0, fy - 0.0002, 0.040), prt, align="CENTER", spacing=1.25)
    S.text("NB_Model", "NB20000", "bahnschrift.ttf", 0.0042, (0, fy - 0.0002, 0.032), prt, align="CENTER", spacing=1.2)
    S.text("NB_Spec", "20000mAh  |  45W", "segoeui.ttf", 0.0026, (0, fy - 0.0002, 0.026), prt, align="CENTER")


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.2)
    build_model()
    studio.frame_camera((W, D, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
