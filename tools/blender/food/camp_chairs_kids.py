"""Helinox Chair One Mini, hero model (item: data/items/food/camp-chairs-kids.json).

The item is two chairs; one is shown. Sizes: Helinox's published Chair One Mini size, 39 W x 33.5 D x
43.5 H cm, with a seat about 23 cm high (retailers' figure; the item gives only the weight, about
0.46 kg). The Mini is a scaled-down Chair One: the same two-hub shock-corded frame with splayed legs and
rubber caps, the sling seat hung from four corner pockets, mesh side panels and a bound edge, so it is
built with the same camp.chair_one() as the adult chair, scaled to the Mini's size. Colour shown: black
seat on the light-blue frame (Helinox "Black with Blue Frame"). Joints, hub and seams are estimates; no
logo.

Built from scripted geometry (tools/blender/camp.py from B17, softgoods.py, packables.py for the mesh,
shapes.py, materials.py). Fabric texture: Poly Haven "terlenka" (CC0, https://polyhaven.com/a/terlenka),
downloaded to assets/polyhaven/ as in B12.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/camp_chairs_kids.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, softgoods as SG, packables as PK, camp as CP
for _m in (MAT, S, studio, SG, PK, CP):
    importlib.reload(_m)

ITEM = "camp-chairs-kids"


def mats():
    return {
        "frame": MAT.anodised("CK_Frame", "#3f9fd6", 0.30, 0.05),
        "joint": MAT.simple("CK_Joint", "#0a1a26", 0.6),
        "hub": MAT.plastic("CK_Hub", "#141516", 0.5, 2400, 0.05),
        "foot": MAT.rubber("CK_Foot", "#121314", 0.8),
        "seat": SG.ph_fabric("CK_Seat", "#202123", "terlenka", rough=(0.55, 0.85), nor=1.2, sheen=0.4, tint_var=0.35),
        "mesh": PK.netting("CK_Mesh", "#18191a", cell=0.0020, thread=0.34),
        "binding": SG.webbing_mat("CK_Binding", "#111213"),
        "pocket": SG.ph_fabric("CK_Pocket", "#141516", "rough_linen", coord="Object", rough=(0.6, 0.9), nor=0.8),
    }


def build_model():
    S.clear_product()
    CP.chair_one("CK", mats(), W=0.39, D=0.335, H=0.435, seat_h=0.23, pole_r=0.0042)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.7)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.62, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
