"""Victron SmartSolar MPPT 75/15 hero model (item: data/items/power/mppt-portable-75-15.json).

100 x 113 x 40 mm (W x H x D), shown standing upright as wall-mounted. Built from the Victron
product photos: compact blue case with shallow side fins, white label print (wordmark,
SmartSolar, MPPT 75 | 15) with status LEDs, black terminal strip at the bottom with six
screw clamps (PV, battery, load) looking out of a recess. Shared parts: victron.wall_case().

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/mppt_portable_75_15.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, victron as V
for _m in (MAT, S, studio, V):
    importlib.reload(_m)

ITEM = "mppt-portable-75-15"
W, H, D = 0.100, 0.113, 0.040


def build_model():
    S.clear_product()
    M = V.mats()
    V.wall_case("MPPT", W, H, D, M, fins=5, fin_depth=0.006, base_h=0.032, base_style="terminals",
                terminals=6, logo_size=0.0068,
                label=[("SmartSolar", "seguisb.ttf", 0.0110, 0.007),
                       ("charge controller", "segoeuil.ttf", 0.0055, 0.0025),
                       ("MPPT 75 | 15", "segoeuib.ttf", 0.0088, 0.007)],
                leds=[(0.012, 0.016, "led_off"), (0.012, 0.022, "led_g")])


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.25)
    build_model()
    studio.frame_camera((W, D, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
