"""Helinox Chair One (re), hero model (item: data/items/food/camp-chairs-adult.json).

The item is two chairs; one is shown. Sizes: Helinox's published Chair One size, 52 W x 50 D x 66 H cm
with a 34 cm seat (the item gives only the weight, 1.02 kg, and the 145 kg load). Shape from maker
photos: a shock-corded aluminium frame on two moulded hubs, front and rear, joined by a short centre
pole; each hub carries two splayed legs with rubber caps and two arms, the front pair to the seat's
front corners and the taller rear pair to the top of the backrest; the sling seat hangs from the four
arm tips by reinforced corner pockets, with mesh side panels in the backrest and a bound edge. Colour
shown: Coyote Tan seat on a black frame. Pole joints, hub shape and seam layout are estimates; no logo.

Built from scripted geometry (tools/blender/camp.py from B17, softgoods.py, packables.py for the mesh,
shapes.py, materials.py). Fabric texture: Poly Haven "terlenka" (CC0, https://polyhaven.com/a/terlenka),
downloaded to assets/polyhaven/ as in B12.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/camp_chairs_adult.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, softgoods as SG, packables as PK, camp as CP
for _m in (MAT, S, studio, SG, PK, CP):
    importlib.reload(_m)

ITEM = "camp-chairs-adult"


def mats(frame="#232527", seat="#9b8a6c"):
    return {
        "frame": MAT.anodised("CH_Frame", frame, 0.34, 0.06),
        "joint": MAT.simple("CH_Joint", "#060606", 0.6),
        "hub": MAT.plastic("CH_Hub", "#141516", 0.5, 2400, 0.05),
        "foot": MAT.rubber("CH_Foot", "#121314", 0.8),
        "seat": SG.ph_fabric("CH_Seat", seat, "terlenka", rough=(0.6, 0.9), nor=1.2, sheen=0.35, tint_var=0.35),
        "mesh": PK.netting("CH_Mesh", "#18191a", cell=0.0022, thread=0.34),
        "binding": SG.webbing_mat("CH_Binding", "#111213"),
        "pocket": SG.ph_fabric("CH_Pocket", "#141516", "rough_linen", coord="Object", rough=(0.6, 0.9), nor=0.8),
    }


def build_model():
    S.clear_product()
    CP.chair_one("CH", mats())


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.0)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.62, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
