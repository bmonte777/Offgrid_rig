"""Epoch 12V 300Ah Essential LiFePO4 hero model (item: data/items/power/house-battery.json).

Body 349 x 194 x 254 mm (L x W x H); 394 mm long over the end handles, 267 mm high over the
terminal bolts. Built from the Epoch product photos: black textured case with rounded corners
and a separate lid line, moulded end handles, two M8 terminal posts on the lid with red and
black collars, a power button with a ring LED, and a dark label panel on the front with the
white wordmark, capacity and feature line. Shared parts: victron.py (materials, studs, screws).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/house_battery.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, victron as V
for _m in (MAT, S, studio, V):
    importlib.reload(_m)

ITEM = "house-battery"
L, W, H = 0.349, 0.194, 0.254
LID_T = 0.028
HANDLE_OUT = (0.394 - L) / 2       # 22.5 mm each end
BOLT_TOP = 0.267


def build_model():
    S.clear_product()
    M = V.mats()
    case = MAT.plastic("EP_Case", "#121314", 0.55, 1400, 0.25, 0.06)
    lid_m = MAT.plastic("EP_Lid", "#151617", 0.5, 1400, 0.2, 0.05)
    label = MAT.plastic("EP_Label", "#2a2d31", 0.38, 3000, 0.03, 0.03)
    accent = MAT.simple("EP_Accent", "#1f86d6", 0.4)
    # main case, slightly tapered look via a small chamfer band at the bottom
    bm = S.box_bm((L, W, H - LID_T + 0.002), (0, 0, (H - LID_T + 0.002) / 2))
    S.round_edges(bm, 2, 0.014, 8)
    body = S.obj("EP_Case", bm, case)
    # recessed label panel on the front, and recessed handle pockets at the ends
    S.cut(body, S.rbox((0.300, 0.006, 0.160), (0, -W / 2, 0.118), 0.008, 1, 6), "EP_LabelRecess_cut")
    for side in (-1, 1):
        S.cut(body, S.rbox((0.012, 0.130, 0.060), (side * L / 2, 0, H - LID_T - 0.050), 0.010, 0, 6), f"EP_HandlePocket_cut_{side}")
    S.soften(body, 0.0018, 3, 30)
    # lid: slight overhang, softer top edges
    bm = S.box_bm((L + 0.003, W + 0.003, LID_T), (0, 0, H - LID_T / 2))
    S.round_edges(bm, 2, 0.015, 8)
    S.round_edges(bm, 0, 0.006, 4, pick=lambda e: e.verts[0].co.z > H - 0.004)
    S.soften(S.obj("EP_Lid", bm, lid_m), 0.0018, 3, 30)
    # end handles: two posts and a grip bar standing out of each pocket
    for side in (-1, 1):
        x_out = side * (L / 2 + HANDLE_OUT - 0.008)
        for py in (-0.052, 0.052):
            bm = S.rbox((HANDLE_OUT + 0.010, 0.016, 0.020), (side * (L / 2 + HANDLE_OUT / 2 - 0.004), py, H - LID_T - 0.050), 0.006, 1, 4)
            S.soften(S.obj(f"EP_HandlePost_{side}_{py}", bm, case), 0.002)
        bm = S.cyl_bm(0.0095, 0.112, (x_out, 0, H - LID_T - 0.050), "Y", 32)
        S.soften(S.obj(f"EP_Grip_{side}", bm, MAT.rubber(f"EP_Grip_{side}", "#151617")), 0.002)
    # terminals: collars, tinned inserts, M8 bolts with washers
    for side, key in ((-1, "black"), (1, "red")):
        x, y = side * 0.125, -0.050
        S.soften(S.obj(f"EP_Collar_{side}", S.cyl_bm(0.017, 0.006, (x, y, H + 0.003), "Z", 48), M[key]), 0.0015, 3)
        S.obj(f"EP_Insert_{side}", S.cyl_bm(0.010, 0.002, (x, y, H + 0.007), "Z", 40), M["tinned"])
        S.soften(S.obj(f"EP_BoltHead_{side}", S.hex_bm(0.0075, 0.0055, (x, y, BOLT_TOP - 0.00275)), M["screw"]), 0.0006, 2, 25)
        S.obj(f"EP_Washer_{side}", S.cyl_bm(0.0085, 0.0015, (x, y, H + 0.00875), "Z", 40), M["screw"])
        S.text(f"EP_Pol_{side}", "+" if side > 0 else "−", "segoeuib.ttf", 0.016, (x, y - 0.030, H + 0.0001),
               M["print"], align="CENTER", facing="+Z")
    # power button with ring LED, between the terminals at the back
    S.soften(S.obj("EP_BtnRing", S.cyl_bm(0.011, 0.003, (0, 0.040, H + 0.0015), "Z", 48), MAT.emissive("EP_RingLed", "#3fa9ff", 3)), 0.0005, 2)
    S.soften(S.obj("EP_Btn", S.cyl_bm(0.0085, 0.0045, (0, 0.040, H + 0.00225), "Z", 48), M["black_gloss"]), 0.0012, 3)
    S.text("EP_BtnTxt", "PUSH  SOC", "segoeuib.ttf", 0.0042, (0, 0.024, H + 0.0001), M["print"], align="CENTER", facing="+Z", spacing=1.2)
    # front label panel and print (recess is 3 mm deep)
    fy = -W / 2 + 0.003
    S.plate("EP_LabelPanel", 0.296, 0.156, (0, fy - 0.0002, 0.118), label, thick=0.0002, r=0.007)
    py = fy - 0.0006
    S.text("EP_Brand", "EPOCH", "bahnschrift.ttf", 0.046, (-0.128, py, 0.162), M["print"], spacing=1.25)
    S.plate("EP_Accent", 0.256, 0.0028, (0, py + 0.0002, 0.142), accent, thick=0.0002)
    S.text("EP_Cap", "12V  300Ah", "segoeuib.ttf", 0.032, (-0.128, py, 0.110), M["print"])
    S.text("EP_Line", "ESSENTIAL  |  LiFePO4  |  HEATED  |  BLUETOOTH", "segoeuib.ttf", 0.0072, (-0.128, py, 0.084), M["print"], spacing=1.1)
    S.text("EP_Spec", "12.8V  3840Wh  |  200A continuous  |  IP54", "segoeuil.ttf", 0.0070, (-0.128, py, 0.066), M["print"], spacing=1.05)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.55)
    build_model()
    studio.frame_camera((0.394, W, BOLT_TOP))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
