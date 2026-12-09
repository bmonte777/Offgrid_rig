"""Victron Orion-Tr 12/12-18 isolated hero model (item: data/items/astro/regulated-12v-converter.json).

130 x 186 x 70 mm (W x H x D), shown standing upright as wall-mounted. Built from the Victron
product photos: the same finned blue aluminium case family as the MPPT 100/50, white label
print (wordmark, Orion-Tr, DC-DC converter isolated, 12 | 12-18A), status LEDs, black screwed
terminal cover at the bottom. Shared parts: victron.wall_case().

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/regulated_12v_converter.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, victron as V
for _m in (MAT, S, studio, V):
    importlib.reload(_m)

ITEM = "regulated-12v-converter"
W, H, D = 0.130, 0.186, 0.070


def build_model():
    S.clear_product()
    M = V.mats()
    V.wall_case("OrionTr", W, H, D, M, fins=7, fin_depth=0.010, base_h=0.046, base_style="cover",
                logo_size=0.0092,
                label=[("Orion-Tr", "seguisb.ttf", 0.0165, 0.011),
                       ("DC-DC converter  isolated", "segoeuil.ttf", 0.0070, 0.0035),
                       ("12 | 12-18A  220W", "segoeuib.ttf", 0.0105, 0.011)],
                leds=[(0.016, 0.022, "led_off"), (0.016, 0.030, "led_g")])


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    studio.frame_camera((W, D, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
