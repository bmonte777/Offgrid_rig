"""Sea to Summit Reactor Fleeceweight liner, Regular, hero model
(item: data/items/sleep/sleeping-bag-liner.json).

Mummy liner with hood; 0.40 kg and packed about 150 x 250 mm from the item. Shown folded as asked for
soft goods: the liner (about 2.1 m long, flattened about 0.76 m wide at the shoulders) folded in half
lengthwise, then Z-folded in 320 mm panels into a soft stack, with the hood end lying off the stack so
its drawcord and cord lock show; the small stuff sack stands beside it. Charcoal grid fleece (colour an
estimate from memory of the product photos; no search used). No logo.

Built from scripted geometry (no fitting free model): softgoods.fold_strip for the folded fleece (the
four plies of the folded liner as one 15 mm layer), sleepbag.fleece (grid fleece), sleepbag.stuff_sack.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - bi_stretch  https://polyhaven.com/a/bi_stretch   fleece face and cord
  - terlenka    https://polyhaven.com/a/terlenka     stuff sack nylon

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/sleeping_bag_liner.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math, random
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF, sleepbag as SB
for _m in (MAT, S, studio, SG, SF, SB):
    importlib.reload(_m)

ITEM = "sleeping-bag-liner"
W, T = 0.38, 0.015         # strip width (liner folded lengthwise), ply-stack thickness
P = 0.32                   # Z-fold panel length
NP = 5
TAIL = 0.42
L = NP * P + TAIL


def folds():
    rnd = random.Random(7)
    out = []
    for k in range(1, NP):
        out.append({"u": k * P + rnd.uniform(-0.01, 0.01), "side": 1, "r": T * 0.7, "ang": rnd.uniform(-3, 3)})
    top = (NP + 0.5) * T * 1.2
    out.append({"u": NP * P, "side": 1, "r": T * 0.7, "ang": 4.0, "drop": (top - T * 0.5, P * 0.55, 0.16)})
    return out


def build_model():
    S.clear_product()
    M = {
        "fleece": SB.fleece("LI_Fleece", "#2e3034", grid=0.007),
        "sack": SG.ripstop_mat("LI_Sack", "#2a2c30", cell=0.005, rough=0.7, coat=0.03, sheen=0.15, spec=0.25),
        "cord": SG.ph_fabric("LI_Cord", "#8d9096", "bi_stretch", tile=0.01, rough=(0.6, 0.8), nor=0.8),
        "lock": MAT.plastic("LI_Lock", "#1a1b1d", 0.5, 2000, 0.1),
    }
    liner = SG.fold_strip("LI_Liner", L, W, folds(), M["fleece"], T, du=0.005, dv=0.01, bevel=T * 0.48)
    parts = [liner]
    bpy.context.view_layer.update()
    SG.z_wrinkle(liner, 0.005, 0.06, seed=4)
    SF.wrinkle(liner, 0.002, 0.03)
    # hood drawcord at the end of the tail: cord loop with a lock lying on the floor
    c = SG.flat_to_world(liner, L - 0.004, -W * 0.15, L, W, 0.005, 0.01)
    c2 = SG.flat_to_world(liner, L - 0.06, -W * 0.15, L, W, 0.005, 0.01)
    d = Vector((c.x - c2.x, c.y - c2.y, 0)).normalized()
    s = Vector((-d.y, d.x, 0))
    z0 = T * 0.5
    cord = [Vector((c.x, c.y, z0 + 0.004)), c + d * 0.03 + Vector((0, 0, -c.z + 0.003)),
            c + d * 0.06 - s * 0.03 + Vector((0, 0, -c.z + 0.002)), c + d * 0.07 - s * 0.07 + Vector((0, 0, -c.z + 0.002))]
    parts.append(S.tube("LI_Cord", [tuple(p) for p in cord], 0.0015, M["cord"]))
    lk = c + d * 0.072 - s * 0.085
    parts += SB.cord_lock("LI_Lock", (lk.x, lk.y, 0.009), M["lock"], M["lock"],
                          rot=(math.pi / 2, 0, math.atan2(-s.y, -s.x) + math.pi / 2), size=0.02)
    tail = [lk - s * 0.012, lk - s * 0.03 + d * 0.01, lk - s * 0.05 + d * 0.005]
    parts.append(S.tube("LI_CordTail", [(p.x, p.y, 0.0016) for p in tail], 0.0015, M["cord"]))
    S.group("LI", parts, (0, 0, 0), (0, 0, math.radians(150)))
    # stuff sack (150 mm dia x 250 mm) standing behind the stack
    SB.stuff_sack("LI_SackBody", 0.15, 0.22, M["sack"], (-0.40, 0.02, 0.0), rot_z=0.3, seed=8, neck_r=0.013,
                  collar=0.022, wr=0.003, pleat_amp=0.13, pleats=10)
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    studio.frame_camera((0.7, 0.6, 0.25), elev_deg=26)
    studio.fit_frame(0.72, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
