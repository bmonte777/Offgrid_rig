"""MAXTRAX Kinetic Rope 24 mm x 5 m, hero model (item: data/items/recovery/kinetic-rope.json).

Size from the item and one WebSearch: 24 mm double-braid nylon, 5 m, 2.5 kg, 12 t MBS (retailer
listings for MTXKR2). Colour and eye length are not published in the sources found: shown as an
orange rope with black abrasion sleeves over both spliced eyes (about 280 mm eyes), no printed logo.
Shown as sold: hanked in a loose flat coil (about 3.7 turns of 0.32 m) with both eyes lying out in front.

Built from scripted geometry (no fitting free model): softgoods.braid_rope (12-strand over/under
braid as real geometry), softgoods.eye_rope (splice taper, sleeves, throat whipping).
Outside assets (textures, files in assets/polyhaven/, not tracked; all CC0, Poly Haven):
  - bi_stretch  https://polyhaven.com/a/bi_stretch   fibre normal on the rope yarns
  - rough_linen https://polyhaven.com/a/rough_linen  coarse weave on the Cordura-type sleeves

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/kinetic_rope.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG
for _m in (MAT, S, studio, SG):
    importlib.reload(_m)

ITEM = "kinetic-rope"
R = 0.012          # 24 mm rope


def mats():
    return {
        "rope": SG.rope_mat("KR_Rope", "#d4470f", rough=0.6),
        "sleeve": SG.ph_fabric("KR_Sleeve", "#1d1e20", "rough_linen", tile=0.09, rough=(0.62, 0.85), nor=1.0,
                               sheen=0.25),
        "whip": SG.ph_fabric("KR_Whip", "#24262a", "rough_linen", tile=0.06, rough=(0.55, 0.8), nor=0.9),
    }


def build_model():
    S.clear_product()
    M = mats()
    # CCW coil entered at 315 deg (heading back-right, from the left eye along the front) and left at
    # 210 deg (heading front-right, to the right eye), so neither lead hooks back on itself
    coil = SG.hank(3.71, 0.16, (0.0, 0.02), drift=(0.014, 0.006), wobble=0.06, a0=math.radians(315), seed=5)
    start = [Vector((-0.31, -0.17, 0)), Vector((-0.19, -0.15, 0)), Vector((-0.06, -0.13, 0))]
    end = [Vector((0.03, -0.17, 0)), Vector((0.16, -0.24, 0)), Vector((0.25, -0.29, 0))]
    pts = start + coil[1:] + end
    parts, P = SG.eye_rope("KR", pts, R, M, [
        {"len": 0.28, "width": 0.11},
        {"len": 0.28, "width": 0.11, "turn": 10},
    ], lay=0.15)
    S.group("KR", parts, (0, 0, 0), (0, 0, math.radians(-8)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    studio.frame_camera((0.75, 0.55, 0.08), elev_deg=34)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
