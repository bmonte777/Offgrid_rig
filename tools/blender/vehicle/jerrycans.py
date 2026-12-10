"""Front Runner 20 L steel fuel jerry can, black (JCFU001), hero model (item: data/items/vehicle/jerrycans.json).

Sizes from the item: 350 x 165 x 460 mm, 3.82 kg, 0.8 mm steel, 20 L. The item is a pair; one can is shown.
Shape: the NATO pattern Front Runner sells: two pressed steel halves welded round the edge (seam flange
along the narrow sides), the pressed X and border channels on both big faces, three tubular carry handles
across the top and a bayonet spout cap with lever and locking pin on the top corner chamfer. Satin black
paint. Panel, handle and spout sizes are estimates from photos of NATO-pattern cans. No logo or embossing.

Built from scripted geometry (boxes.jerrycan in tools/blender/boxes.py from B16, shapes.py, materials.py).
No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/vehicle/jerrycans.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, boxes as BX
for _m in (MAT, S, studio, BX):
    importlib.reload(_m)

ITEM = "jerrycans"
R = math.radians


def mats():
    return {
        "body": BX.painted_steel("JC_Body", "#0b0c0d", 0.30, 0.0, 0.10),
        "cap": BX.painted_steel("JC_Cap", "#0b0c0d", 0.30, 0.0, 0.08),
        "steel": MAT.metal("JC_Steel", "#a7abaf", 0.3),
    }


def build_model():
    S.clear_product()
    M = mats()
    BX.jerrycan("JC", M, 0.345, 0.165, 0.460)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.9)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.70, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
