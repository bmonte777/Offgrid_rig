"""Helinox Table One Hard Top L, hero model (item: data/items/food/camp-table.json).

Sizes from the item: 760 x 570 x 500 mm (W x D x H), 1.59 kg. Shape from maker photos: a shock-corded
aluminium frame on two moulded hubs, one toward each end and joined by a long centre pole; each hub
carries two splayed legs with rubber caps and two arms that rise to the corners of the top. The hard
top is a thin rigid panel in a black polyester cover with a bound edge and reinforced pockets under the
corners where the arm tips sit. Colour shown: black top on the light-blue frame (Helinox "Black/Blue").
Hub positions, panel thickness and seam layout are estimates; no logo.

Built from scripted geometry (tools/blender/camp.py from B17, boxes.py, softgoods.py, shapes.py,
materials.py). Fabric texture: Poly Haven "terlenka" (CC0, https://polyhaven.com/a/terlenka), downloaded to
assets/polyhaven/ as in B12.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/camp_table.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, boxes as BX, camp as CP
for _m in (MAT, S, studio, SG, BX, CP):
    importlib.reload(_m)

ITEM = "camp-table"
W, D, H = 0.760, 0.570, 0.500
T = 0.011           # top thickness
RC = 0.035          # top corner radius
PR = 0.0052         # pole radius


def mats():
    return {
        "frame": MAT.anodised("TB_Frame", "#3f9fd6", 0.30, 0.05),
        "joint": MAT.simple("TB_Joint", "#0a1a26", 0.6),
        "hub": MAT.plastic("TB_Hub", "#141516", 0.5, 2400, 0.05),
        "foot": MAT.rubber("TB_Foot", "#121314", 0.8),
        "top": SG.ph_fabric("TB_Top", "#161719", "terlenka", coord="Object", rough=(0.85, 1.0), nor=1.1, sheen=0.04,
                            tint_var=0.3, spec=0.025),
        "binding": SG.webbing_mat("TB_Binding", "#121314"),
        "pocket": SG.ph_fabric("TB_Pocket", "#141516", "rough_linen", coord="Object", rough=(0.6, 0.9), nor=0.8),
    }


def top(M):
    zt = H - T
    slab = S.obj("TB_TopPanel", BX.taper_box_bm([(zt, W - 0.006, D - 0.006, RC - 0.003), (zt + 0.002, W - 0.002, D - 0.002, RC - 0.001),
                                                 (H - 0.002, W - 0.002, D - 0.002, RC - 0.001), (H, W - 0.010, D - 0.010, RC - 0.005)],
                                                RC), M["top"])
    S.sharpen(slab, 40)
    S.soften(slab, 0.0015, 2, 30)
    # bound edge round the top
    edge = BX.rrect_path(W + 0.002, D + 0.002, RC, H - T * 0.5, 12)
    edge = SG.resample(edge + edge[:1], 0.004)[:-1]
    SG.plain_tube("TB_Binding", edge, T * 0.52, M["binding"], closed=True, flat=0.9, smooth=False)
    # stitch line just inside the binding on the top face
    st = BX.rrect_path(W - 0.026, D - 0.026, RC - 0.012, H + 0.0002, 12)
    st = SG.resample(st + st[:1], 0.004)[:-1]
    SG.plain_tube("TB_Stitch", st, 0.0007, M["binding"], closed=True, smooth=False)


def frame(M):
    zh = 0.175
    hubs = [Vector((s * 0.200, 0.0, zh)) for s in (-1, 1)]
    CP.pole("TB_Centre", hubs[0], hubs[1], PR, M["frame"], (0.5,), M_joint=M["joint"])
    cap_r = PR * 1.45
    for hp, sx in zip(hubs, (-1, 1)):
        dirs = [hubs[1] - hubs[0] if sx < 0 else hubs[0] - hubs[1]]
        for k, sy in enumerate((-1, 1)):
            ft = CP.end_on_floor(hp, (sx * 0.345, sy * 0.262), cap_r)
            CP.pole(f"TB_Leg{sx}{k}", hp, ft, PR, M["frame"], (0.5,), M_joint=M["joint"])
            CP.foot_cap(f"TB_Foot{sx}{k}", hp, ft, cap_r, 0.032, M["foot"])
            dirs.append(ft - hp)
            tip = Vector((sx * (W / 2 - 0.040), sy * (D / 2 - 0.036), H - T - 0.010))
            CP.pole(f"TB_Arm{sx}{k}", hp, tip, PR, M["frame"], (0.55,), M_joint=M["joint"])
            dirs.append(tip - hp)
            CP.pocket(f"TB_Pocket{sx}{k}", tip, tip - hp, M["pocket"], r=0.013, length=0.045)
        CP.hub(f"TB_Hub{sx}", hp, dirs, M["hub"], core_r=0.018, sock_r=PR * 1.75, sock_len=0.036)


def build_model():
    S.clear_product()
    M = mats()
    top(M)
    frame(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.0)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.74, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
