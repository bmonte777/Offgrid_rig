"""Scanstrut Ventura 100 W USB-C socket SC-V-USB-02 hero model
(item: data/items/power/usb-c-outlet-exposed.json).

60.3 x 68 x 81.4 mm (W x H x D, pick.dimensions_mm). Built from the Scanstrut product photos:
shared Scanstrut family bezel with the cover flipped open, round port boss with the blue
illuminated ring and a USB-C receptacle, long threaded body, panel nut, red and black leads.
Shared parts: scanstrut.py.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/usb_c_outlet_exposed.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, scanstrut as SS
for _m in (MAT, S, studio, SS):
    importlib.reload(_m)

ITEM = "usb-c-outlet-exposed"
DEPTH = 0.0814


def build_model():
    S.clear_product()
    SS.socket("SockUSB", "usbc", DEPTH)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.25)
    build_model()
    studio.frame_camera((SS.W, DEPTH * 0.6, 0.112))   # tall enough for the open cover
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
