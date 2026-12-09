"""Sea to Summit Kitchen Sink 10 L (x2), hero model (item: data/items/water/wash-basins.json).

Sizes from the item: 380 mm across x 140 mm deep in use, packs to 135 x 40 mm; 70D nylon with a
spring-steel wire sewn into the rim binding. The set is two basins: one is shown open with a little
water in it (the wall stands taut below the waterline and gathers under the rim), the other twisted
into its packed coil in front, so both forms read. The base diameter (about 300 mm), the colour (slate
grey body, black binding and grab loops) and the loop size are estimates. No logo.

Built from scripted geometry (packables.kitchen_sink / sink_coil, added in B14; no fitting free model).
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - terlenka    https://polyhaven.com/a/terlenka     coated nylon weave (box-projected)

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/wash_basins.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF, packables as PK
for _m in (MAT, S, studio, SG, SF, PK):
    importlib.reload(_m)

ITEM = "wash-basins"
GREY = "#5d646b"


def mats():
    return {
        "shell": SG.ph_fabric("WB_Shell", GREY, "terlenka", tile=0.06, coord="Object", rough=(0.62, 0.82), nor=0.6,
                              sheen=0.1, tint_var=0.12, coat=0.0, spec=0.25),
        "rim": SG.webbing_mat("WB_Binding", "#18191b", pitch=0.0010, strength=0.3),
        "web": SG.webbing_mat("WB_Web", "#18191b", pitch=0.0011, strength=0.35),
        "water": PK.water_mat("WB_Water"),
    }


def build_model():
    S.clear_product()
    M = mats()
    open_ = PK.kitchen_sink("WB_Open", 0.38, 0.30, 0.14, M, fill=0.095, seed=3)
    S.group("WB_A", open_, (-0.07, 0.06, 0), (0, 0, math.radians(15)))
    coil = PK.sink_coil("WB_Packed", 0.135, 0.040, M, loops=3)
    S.group("WB_B", coil, (0.21, -0.17, 0), (0, 0, math.radians(40)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    studio.frame_camera((0.55, 0.45, 0.15), elev_deg=20)
    studio.fit_frame(0.70, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
