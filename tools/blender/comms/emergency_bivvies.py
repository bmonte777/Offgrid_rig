"""SOL Escape Lite Bivvy, hero model (item: data/items/comms/emergency-bivvies.json).

Size from one WebSearch (retailers): 208 x 81 cm (82 x 32 in) unfolded; packs to about 140 mm long by
80 mm dia (soda-can size); 155 g from the item. Bright orange breathable shell with a metallised
reflective inside. Shown partly unrolled beside its stuff sack, as for the other bags: the open head
end lies flat with its drawcord opening showing the reflective lining, the foot rolled up loosely;
the orange drawcord stuff sack stands in front. Crinkle and taper are estimates. No logo.

Built from scripted geometry (no fitting free model): sleepbag.Bag (a thin flattened sack with a
lined opening and a spiral-rolled foot), sleepbag.lined with a metallic blend for the reflective
inside, sleepbag.stuff_sack.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - terlenka    https://polyhaven.com/a/terlenka     nonwoven shell and sack fabric

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/emergency_bivvies.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF, sleepbag as SB
for _m in (MAT, S, studio, SG, SF, SB):
    importlib.reload(_m)

ITEM = "emergency-bivvies"
L = 2.08
ORANGE = "#a02a04"


def build_model():
    S.clear_product()
    M = {
        "shell": SB.lined(SG.ph_fabric("EB_Shell", ORANGE, "terlenka", tile=0.12, rough=(0.55, 0.75), nor=0.35,
                                       sheen=0.1, tint_var=0.08, spec=0.22), "#a3a6a9", metallic=1.0, rough=0.42),
        "sack": SG.ph_fabric("EB_Sack", ORANGE, "terlenka", tile=0.06, rough=(0.55, 0.75), nor=0.5, sheen=0.15,
                             tint_var=0.08, spec=0.3),
        "cord": SG.ph_fabric("EB_Cord", "#1d1e20", "bi_stretch", tile=0.01, rough=(0.6, 0.8), nor=0.8),
        "lock": MAT.plastic("EB_Lock", "#1a1b1d", 0.5, 2000, 0.1),
    }
    B = SB.Bag(L, width=[(0, 0.80), (0.6, 0.81), (1.4, 0.72), (L, 0.60)],
               height=[(0, 0.030), (0.5, 0.045), (L, 0.035)], end_r=(0.012, 0.04), baffles=None,
               hood=(0.0, 0.17, 0.34, 0.006), roll_at=0.95, roll_h=0.016, r0=0.022, p_side=1.8, p_top=1.4,
               p_bot=6.0, sway=0.03, lip=0.007, lip_pleats=16, lumpy=0.18, squash=0.92,
               creases=(0.26, 0.20, 0.006))
    bag = B.build("EB_Bivvy", M["shell"], du=0.006, nv=112)
    SB.puckers(bag, 0.007, 0.05, seed=3)
    SB.puckers(bag, 0.014, 0.16, seed=5)
    parts = [bag]
    # turn the bag so the open, lined head end faces the camera and the roll lies behind
    S.group("EB", parts, (0, 0, 0), (0, 0, math.radians(165)))
    # stuff sack, 80 mm dia x 140 mm, standing in front of the flat part
    SB.stuff_sack("EB_StuffSack", 0.08, 0.125, M["sack"], (-0.42, -0.52, 0.0), rot_z=0.3, seed=13, neck_r=0.008,
                  collar=0.015, wr=0.0015, pleat_amp=0.07, pleats=9, segs=64)
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.1)
    build_model()
    studio.frame_camera((1.1, 1.0, 0.15), elev_deg=24)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
