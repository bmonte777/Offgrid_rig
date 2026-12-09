"""Ei Electronics Ei208D carbon monoxide alarm (one per bed), hero model
(item: data/items/sleep/co-alarm.json).

Size: 120 x 105 x 40 mm (Ei208D German datasheet; pick.dimensions_mm is null).
The same Ei208D model as in comms/smoke_co_alarms.py (built in tools/blender/alarms.py): white
case with the LCD ppm read-out, test/hush button, power/alarm/fault LEDs, front and side vent slots.
Shown alone, standing on its base edge (the item is one alarm per bed; one unit is shown).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/co_alarm.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, alarms as AL
for _m in (MAT, S, studio, AL):
    importlib.reload(_m)

ITEM = "co-alarm"


def build_model():
    S.clear_product()
    M = AL.mats("CA")
    AL.ei208d("CA_Ei208", M, rot=(0, 0, math.radians(10)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.4)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.60, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
