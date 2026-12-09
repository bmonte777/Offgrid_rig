"""Sea to Summit Kitchen Sink 20 L, hero model (item: data/items/food/rinse-sink.json).

Sizes from the item: 480 x 480 x 280 mm in use; recycled 70D nylon with a spring-steel wire sewn into
the rim binding. Shown open with about 20 L of water (filled to ~170 mm: the wall is taut below the
waterline and gathers under the rim), with a second view of the same sink twisted into its packed coil
in front so the fold-flat form reads. The base diameter (about 300 mm), the packed coil size (about
165 x 50 mm), the colour (slate grey body, black binding and grab loops) and the loop size are
estimates. Same build as wash-basins (the 10 L version). No logo.

Built from scripted geometry (packables.kitchen_sink / sink_coil, added in B14; no fitting free model).
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - terlenka    https://polyhaven.com/a/terlenka     coated nylon weave (box-projected)

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/rinse_sink.py").read())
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

ITEM = "rinse-sink"
GREY = "#5d646b"


def mats():
    return {
        "shell": SG.ph_fabric("RS_Shell", GREY, "terlenka", tile=0.06, coord="Object", rough=(0.62, 0.82), nor=0.6,
                              sheen=0.1, tint_var=0.12, coat=0.0, spec=0.25),
        "rim": SG.webbing_mat("RS_Binding", "#18191b", pitch=0.0010, strength=0.3),
        "web": SG.webbing_mat("RS_Web", "#18191b", pitch=0.0011, strength=0.35),
        "water": PK.water_mat("RS_Water"),
    }


def build_model():
    S.clear_product()
    M = mats()
    open_ = PK.kitchen_sink("RS_Open", 0.48, 0.30, 0.28, M, fill=0.17, seed=11, gathers=32)
    S.group("RS_A", open_, (-0.08, 0.07, 0), (0, 0, math.radians(-25)))
    coil = PK.sink_coil("RS_Packed", 0.165, 0.050, M, loops=3, seed=8)
    S.group("RS_B", coil, (0.26, -0.22, 0), (0, 0, math.radians(10)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    studio.frame_camera((0.7, 0.6, 0.28), elev_deg=20)
    studio.fit_frame(0.70, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
