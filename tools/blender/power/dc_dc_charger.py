"""Victron Orion XS 12/12-50A hero model (item: data/items/power/dc-dc-charger.json).

123 x 137 x 40 mm (W x H x D), shown standing upright as wall-mounted (data sheet 137.3 x 123.1 x 40).
Built from the Victron product photos: slim blue aluminium case with short side fins, white
label print (wordmark, Orion XS, DC-DC battery charger, 12 | 12-50A) with status LEDs, black
terminal strip along the bottom with four large screw clamps (input and output +/-).
Shared parts: victron.wall_case().

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/dc_dc_charger.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, victron as V
for _m in (MAT, S, studio, V):
    importlib.reload(_m)

ITEM = "dc-dc-charger"
W, H, D = 0.123, 0.137, 0.040


def build_model():
    S.clear_product()
    M = V.mats()
    V.wall_case("OrionXS", W, H, D, M, fins=4, fin_depth=0.005, base_h=0.034, base_style="terminals",
                terminals=4, logo_size=0.0085,
                label=[("Orion XS", "seguisb.ttf", 0.0150, 0.009),
                       ("DC-DC battery charger", "segoeuil.ttf", 0.0066, 0.003),
                       ("12 | 12-50A", "segoeuib.ttf", 0.0110, 0.009)],
                leds=[(0.014, 0.020, "led_b"), (0.014, 0.027, "led_off"), (0.014, 0.034, "led_g")])


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    studio.frame_camera((W, D, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
