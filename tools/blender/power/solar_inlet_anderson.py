"""Scanstrut Ventura Anderson 50 A solar connection SC-V-S1 hero model
(item: data/items/power/solar-inlet-anderson.json).

60.3 x 68 x 55 mm (W x H x D, pick.dimensions_mm). Built from the Scanstrut product photos:
shared Scanstrut family bezel with the cover flipped open, grey Anderson SB50 housing with two
contact cavities and flat copper contacts, threaded body, panel nut, red and black leads.
Shared parts: scanstrut.py.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/solar_inlet_anderson.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, scanstrut as SS
for _m in (MAT, S, studio, SS):
    importlib.reload(_m)

ITEM = "solar-inlet-anderson"
DEPTH = 0.055


def build_model():
    S.clear_product()
    SS.socket("SockAnd", "anderson", DEPTH)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.25)
    build_model()
    studio.frame_camera((SS.W, DEPTH * 0.6, 0.112))   # tall enough for the open cover
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
