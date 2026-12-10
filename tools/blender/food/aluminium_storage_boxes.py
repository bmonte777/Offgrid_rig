"""Zarges K470 60 L aluminium box, hero model (item: data/items/food/aluminium-storage-boxes.json).

Sizes from the item: 600 x 400 x 340 mm outside (inside 550 x 350 x 310), 5.0 kg, 60 L. The item is a set
of four; one box is shown. Shape from the maker's product photos as remembered: plain natural aluminium
sheet with rounded vertical corners, a stepped base that nests into the lid of the box below, an overlapping
lid with a raised centre panel and four stacking-corner pockets, a black rubber seal at the joint, two
lever latches with catch plates on the front, and folding spring-loaded handles with black plastic grips on
both short ends. Rivet positions, bead and lid heights are estimates. No logo.

Built from scripted geometry (tools/blender/shapes.py, materials.py; boxes.py from B16). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/aluminium_storage_boxes.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, boxes as BX
for _m in (MAT, S, studio, BX):
    importlib.reload(_m)

ITEM = "aluminium-storage-boxes"
R = math.radians
W, D, H = 0.600, 0.400, 0.340
LID = 0.052            # lid skirt height
RC = 0.020             # corner radius


def mats():
    return {
        "alu": BX.sheet_alu("ZA_Alu", "#b4b7ba", 0.20, "X", 0.07),
        "alu_lid": BX.sheet_alu("ZA_AluLid", "#b0b3b6", 0.24, "X", 0.07),
        "steel": MAT.metal("ZA_Steel", "#b4b7ba", 0.26),
        "seal": MAT.rubber("ZA_Seal", "#141516", 0.7),
        "grip": MAT.plastic("ZA_Grip", "#18191a", 0.5, 2400, 0.05),
        "dark": MAT.simple("ZA_Dark", "#0b0b0c", 0.8),
    }


def body(M):
    zb = H - LID
    parts = []
    # stepped base (nests in the lid below), then the straight wall
    foot = S.obj("ZA_Foot", S.rbox((W - 0.024, D - 0.024, 0.022), (0, 0, 0.011), RC - 0.012, 2, 10), M["alu"])
    S.soften(foot, 0.004, 3, 35)
    wall = S.obj("ZA_Wall", S.rbox((W, D, zb - 0.018), (0, 0, 0.018 + (zb - 0.018) / 2), RC, 2, 12), M["alu"])
    S.soften(wall, 0.005, 4, 35)
    parts += [foot, wall]
    # horizontal stiffening bead round the wall just under the lid
    for z in (zb - 0.030,):
        parts.append(BX.bead_ring("ZA_Bead", W, D, RC, z, 0.0022, M["alu"]))
    seal = S.obj("ZA_Seal", S.rbox((W + 0.003, D + 0.003, 0.004), (0, 0, zb + 0.001), RC + 0.0015, 2, 12), M["seal"])
    parts.append(seal)
    return parts


def lid(M):
    z0 = H - LID
    parts = []
    sk = S.obj("ZA_Lid", S.rbox((W + 0.006, D + 0.006, LID), (0, 0, z0 + 0.003 + LID / 2), RC + 0.003, 2, 12),
               M["alu_lid"])
    S.soften(sk, 0.006, 4, 35)
    parts.append(sk)
    # raised centre panel and a rolled lip round it
    pan = S.obj("ZA_Panel", S.rbox((W - 0.070, D - 0.070, 0.010), (0, 0, H + 0.002), 0.03, 2, 10), M["alu_lid"])
    S.soften(pan, 0.0045, 4, 30)
    parts.append(pan)
    # stacking-corner pockets (dark recesses with a pressed rim)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (W / 2 - 0.034), sy * (D / 2 - 0.034)
            pk = S.obj(f"ZA_Pocket{sx}{sy}", S.rbox((0.040, 0.040, 0.003), (cx, cy, H + 0.0018), 0.012, 2, 6),
                       M["steel"])
            S.soften(pk, 0.001, 2, 30)
            parts.append(pk)
    return parts


def latches(M):
    parts = []
    yf = -D / 2
    for x in (-0.170, 0.170):
        parts += BX.lever_latch(f"ZA_Latch{x:+.2f}", x, yf, H - LID, M["steel"], M["dark"])
    return parts


def handles(M):
    parts = []
    for sx in (-1, 1):
        parts += BX.fold_handle(f"ZA_Hd{sx}", sx * W / 2, 0.0, H - LID - 0.060, sx, 0.150, M["steel"], M["grip"],
                                M["dark"])
    return parts


def build_model():
    S.clear_product()
    M = mats()
    body(M)
    lid(M)
    latches(M)
    handles(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.0)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
