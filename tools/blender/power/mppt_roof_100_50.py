"""Victron SmartSolar MPPT 100/50 hero model (item: data/items/power/mppt-roof-100-50.json).

130 x 186 x 70 mm (W x H x D), shown standing upright as wall-mounted. Built from the Victron
product photos: blue powder-coated aluminium case with vertical cooling fins down both sides,
white label print (wordmark, SmartSolar, MPPT 100 | 50) with status LEDs top right, black
screwed terminal cover with cable slots at the bottom. Shared parts: victron.wall_case().

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/mppt_roof_100_50.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, victron as V
for _m in (MAT, S, studio, V):
    importlib.reload(_m)

ITEM = "mppt-roof-100-50"
W, H, D = 0.130, 0.186, 0.070


def build_model():
    S.clear_product()
    M = V.mats()
    V.wall_case("MPPT", W, H, D, M, fins=7, fin_depth=0.010, base_h=0.046, base_style="cover",
                logo_size=0.0092,
                label=[("SmartSolar", "seguisb.ttf", 0.0150, 0.011),
                       ("charge controller", "segoeuil.ttf", 0.0074, 0.0035),
                       ("MPPT 100 | 50", "segoeuib.ttf", 0.0118, 0.011)],
                leds=[(0.016, 0.022, "led_off"), (0.016, 0.030, "led_off"), (0.016, 0.038, "led_g")])


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    studio.frame_camera((W, D, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
