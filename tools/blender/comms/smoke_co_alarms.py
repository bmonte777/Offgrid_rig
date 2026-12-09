"""Ei Electronics Ei650 smoke alarm + Ei208D CO alarm (the pair is the product), hero model
(item: data/items/comms/smoke-co-alarms.json).

Sizes: Ei650 115 mm diameter x 50 mm (Aico product page; Rapid Online and Safelincs give 45 mm high);
Ei208D 120 x 105 x 40 mm (Ei208D German datasheet). pick.dimensions_mm is null.
Built from the Ei photos (models in tools/blender/alarms.py): the round white Ei650 with its finned
smoke-chamber skirt, domed face, centre test button with the Ei mark and red LED; the Ei208D with
its LCD ppm read-out, test/hush button, power/alarm/fault LEDs and vent slots. The Ei650 stands on
its rim, leaned back a little, beside the Ei208D standing on its base edge.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/smoke_co_alarms.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, alarms as AL
for _m in (MAT, S, studio, AL):
    importlib.reload(_m)

ITEM = "smoke-co-alarms"


def build_model():
    S.clear_product()
    M = AL.mats("SC")
    tilt = math.radians(80)
    AL.ei650("SC_Ei650", M, loc=(-0.068, 0.018, 0.0575 * math.sin(tilt) + 0.0012),
             rot=(tilt, 0, math.radians(14)))
    AL.ei208d("SC_Ei208", M, loc=(0.072, -0.020, 0.0), rot=(0, 0, math.radians(8)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.68, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
