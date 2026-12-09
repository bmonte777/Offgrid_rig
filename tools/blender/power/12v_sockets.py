"""Scanstrut Flip Pro 12 V socket hero model (item: data/items/power/12v-sockets.json).

pick.dimensions_mm is null. Size: one WebSearch found only a retailer figure of 92 x 87 x 58 mm
(likely packed) and a 32 mm hole-saw mounting; the model uses the shared Scanstrut family bezel
(60.3 x 68 mm, the Ventura face) with 58 mm overall depth. One of the four sockets is shown.
Built from the Scanstrut product photos: black bezel, cover flipped open, raised collar round a
nickel 12 V sleeve with brass centre contact, threaded body, panel nut, red and black leads.
Shared parts: scanstrut.py.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/12v_sockets.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, scanstrut as SS
for _m in (MAT, S, studio, SS):
    importlib.reload(_m)

ITEM = "12v-sockets"
DEPTH = 0.058


def build_model():
    S.clear_product()
    SS.socket("Sock12", "12v", DEPTH)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.25)
    build_model()
    studio.frame_camera((SS.W, DEPTH * 0.6, 0.112))   # tall enough for the open cover
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
