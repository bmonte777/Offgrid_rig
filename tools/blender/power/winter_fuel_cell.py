"""EFOY 150 methanol fuel cell, hero model (item: data/items/power/winter-fuel-cell.json).

448 x 198 x 275 mm (L x W x H, pick.dimensions_mm). Built from the SFC Energy product photos:
light-grey moulded case with a softly rounded body, anthracite top cap with the recessed carry
grip, front operating panel (dark display window, three buttons, status LED) and the EFOY
wordmark, louvred air vents on the right end with the fuel-cartridge and charge-cable sockets,
rubber feet.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/winter_fuel_cell.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, victron as V
for _m in (MAT, S, studio, V):
    importlib.reload(_m)

ITEM = "winter-fuel-cell"
L, W, H = 0.448, 0.198, 0.275
TOP = 0.050          # height of the anthracite top cap


def build_model():
    S.clear_product()
    grey = MAT.plastic("FC_Grey", "#d5d7d8", 0.38, 2200, 0.05)
    anth = MAT.plastic("FC_Anth", "#33363a", 0.42, 2200, 0.07)
    dark = MAT.plastic("FC_Dark", "#1d1f21", 0.35, 2400, 0.04)
    glass = MAT.simple("FC_Glass", "#0a0c0e", 0.06, coat=1.0)
    lcd = MAT.emissive("FC_Lcd", "#9fd7ff", 0.6)
    rubber = MAT.rubber("FC_Rubber", "#191a1b", 0.8)
    green = MAT.emissive("FC_Led", "#3dff6e", 6)
    prt_d = MAT.simple("FC_PrintDark", "#2b2e31", 0.5)
    prt_w = MAT.simple("FC_PrintWhite", "#eef0f2", 0.5)
    blue = MAT.simple("FC_PrintBlue", "#1d6fb8", 0.45)
    hole = MAT.simple("FC_Hole", (0.004, 0.004, 0.004, 1), 0.7)
    steel = MAT.metal("FC_Steel", "#b9bcbf", 0.3)

    zb = 0.008   # feet height
    # grey body
    bm = S.rbox((L, W, H - TOP - zb + 0.006), (0, 0, zb + (H - TOP - zb + 0.006) / 2), 0.022, 2, 10)
    S.round_edges(bm, 0, 0.010, 4, pick=lambda e: e.verts[0].co.z < zb + 0.001)
    body = S.obj("FC_Body", bm, grey)
    # right-end louvres
    for k in range(7):
        S.cut(body, S.rbox((0.02, W * 0.62, 0.006), (L / 2, 0, zb + 0.040 + k * 0.022), 0.003, 0, 4), f"FC_Louvre_{k}_cut")
    S.soften(body, 0.003, 3, 30)
    S.obj("FC_LouvreBack", S.box_bm((0.002, W * 0.62, 0.150), (L / 2 - 0.006, 0, zb + 0.106)), hole)
    # anthracite top cap with a carry grip recess
    zt = H - TOP
    bm = S.rbox((L + 0.002, W + 0.002, TOP), (0, 0, zt + TOP / 2), 0.023, 2, 10)
    S.round_edges(bm, 0, 0.016, 6, pick=lambda e: e.verts[0].co.z > zt + 0.01)
    cap = S.obj("FC_Cap", bm, anth)
    S.cut(cap, S.rbox((0.200, 0.050, 0.04), (0, 0, H + 0.004), 0.020, 2, 10), "FC_Grip_cut")
    S.soften(cap, 0.003, 3, 30)
    S.obj("FC_GripFloor", S.rbox((0.198, 0.048, 0.002), (0, 0, H - 0.0155), 0.019, 2, 10), dark)
    # parting line groove between body and cap
    S.obj("FC_Groove", S.rbox((L - 0.002, W - 0.002, 0.003), (0, 0, zt + 0.0005), 0.021, 2, 10), dark)
    # front operating panel
    fy = -W / 2
    px, pz = 0.115, 0.150
    S.soften(S.obj("FC_Panel", S.rbox((0.140, 0.004, 0.085), (px, fy - 0.001, pz), 0.010, 1, 8), dark), 0.0015, 3, 35)
    S.obj("FC_Display", S.rbox((0.060, 0.0012, 0.026), (px - 0.028, fy - 0.0034, pz + 0.015), 0.003, 1, 6), glass)
    S.obj("FC_DisplayLit", S.box_bm((0.052, 0.0004, 0.018), (px - 0.028, fy - 0.0037, pz + 0.015)), lcd)
    S.text("FC_DispTxt", "12.8V  0.4A", "consola.ttf", 0.0075, (px - 0.050, fy - 0.0042, pz + 0.012), prt_d)
    for k in range(3):
        S.soften(S.obj(f"FC_Btn_{k}", S.cyl_bm(0.0065, 0.003, (px + 0.030 + (k - 1) * 0.018 + 0.012, fy - 0.004, pz + 0.015),
                                             "Y", 32), rubber), 0.001, 2, 35)
    V.led("FC_Led", (px - 0.050, fy - 0.0032, pz - 0.022), 0.0025, green)
    S.text("FC_PanelTxt", "ON / OFF      MENU      OK", "segoeuib.ttf", 0.0042, (px + 0.042, fy - 0.0034, pz - 0.006),
           prt_w, align="CENTER")
    S.text("FC_PanelTxt2", "Operating", "segoeui.ttf", 0.0042, (px - 0.042, fy - 0.0034, pz - 0.024), prt_w)
    # wordmark and model on the left of the front
    S.text("FC_Logo", "EFOY", "segoeuib.ttf", 0.054, (-0.190, fy - 0.0002, 0.128), blue, spacing=1.04)
    S.text("FC_Model", "150", "segoeuil.ttf", 0.030, (-0.190, fy - 0.0002, 0.090), prt_d)
    S.text("FC_Sub", "FUEL CELL", "segoeuib.ttf", 0.0110, (-0.135, fy - 0.0002, 0.090), prt_d, spacing=1.35)
    # sockets on the right end: fuel cartridge connector and charge cable
    ex = L / 2
    for k, (z, r) in enumerate(((0.215, 0.012), (0.205 - 0.050, 0.009))):
        S.soften(S.obj(f"FC_Sock_{k}", S.cyl_bm(r, 0.008, (ex + 0.002, -0.050, z), "X", 32), dark), 0.0012, 2, 35)
        S.obj(f"FC_SockIn_{k}", S.cyl_bm(r * 0.55, 0.0008, (ex + 0.0062, -0.050, z), "X", 24), steel if k == 0 else hole)
    # rubber feet
    for sx in (-1, 1):
        for sy in (-1, 1):
            S.soften(S.obj(f"FC_Foot_{sx}{sy}", S.cyl_bm(0.014, zb, (sx * (L / 2 - 0.040), sy * (W / 2 - 0.035), zb / 2),
                                                     "Z", 32), rubber), 0.002, 2, 35)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.7)
    build_model()
    studio.frame_camera((L, W, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
