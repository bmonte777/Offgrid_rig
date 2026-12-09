"""Soft shackles (MAXTRAX Core x2 plus one Fuse), hero model (item: data/items/recovery/soft-shackles.json).

From the item and one WebSearch: MAXTRAX Core Shackle, 14,000 kg MBS, 550 mm long, about 180 g;
retailers list it in orange (some in white). Rope diameter not published: estimated 11 mm legs with a
32 mm diamond-knot stopper. The Fuse shackle (the deliberate weak link sold for the kinetic rope) is
shown in charcoal with an orange tracer, same layout (colour not confirmed).
The set is the product here, so all three are shown: one Core lying open, one Core closed (knot
through the eye) in a ring, and the Fuse closed.

Built from scripted geometry (no fitting free model): softgoods.soft_shackle (two braided legs, eye,
knot ball from softgoods.knot_ball_pts), braid as real geometry from softgoods.braid_rope.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - bi_stretch  https://polyhaven.com/a/bi_stretch   fibre normal on the rope yarns

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/soft_shackles.py").read())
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

ITEM = "soft-shackles"
R = 0.0055         # 11 mm legs (estimate)
KNOT = 0.016       # stopper knot radius


def build_model():
    S.clear_product()
    core = {"rope": SG.rope_mat("SS_Core", "#dd5a17", rough=0.5, sheen=0.35)}
    fuse = {"rope": SG.rope_mat("SS_Fuse", "#2c2e31", tracer="#dd5a17", rough=0.5, sheen=0.4, crevice=0.5)}
    # open Core: knot at front left, legs in a gentle S to the eye at the back right
    C = [Vector((-0.20, -0.13, 0)), Vector((-0.08, -0.09, 0)), Vector((0.05, -0.10, 0)), Vector((0.18, -0.05, 0)),
         Vector((0.27, 0.03, 0))]
    a = SG.soft_shackle("SS_A", C, R, core, KNOT, eye_len=0.065, eye_w=0.032, knot_rot=0.3)
    b = SG.soft_shackle("SS_B", None, R, core, KNOT, closed_ring=((-0.12, 0.10), 0.075), knot_rot=1.1)
    c = SG.soft_shackle("SS_C", None, R, fuse, KNOT, closed_ring=((0.10, 0.17), 0.072), knot_rot=2.0,
                        tracer_every=6)
    S.group("SS_A", a)
    S.group("SS_B", b)
    S.group("SS_C", c)
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    studio.frame_camera((0.55, 0.45, 0.04), elev_deg=38)
    studio.fit_frame(0.72, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
