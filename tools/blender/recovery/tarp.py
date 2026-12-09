"""Tarp, 3 x 4 m silnylon or PU-coated, hero model (item: data/items/recovery/tarp.json).

Generic (no make); 1.15 kg from the item. Shown folded as packed, about 300 x 200 x 50 mm: the 3 m
width folded lengthwise into a 200 mm strip, then Z-folded in 300 mm panels, with the last panel
lying off the pack so a corner tie-out (reinforced patch, webbing loop) and its coiled guy line show.
Olive ripstop with a light silicone sheen (colour an estimate).

Built from scripted geometry (no fitting free model): softgoods.fold_strip folds the strip (the
lengthwise-folded plies as one 4.6 mm layer) panel by panel, each crease slightly off square, softgoods.ripstop_mat, tie-out from
softgoods.webbing, guy line from softgoods.plain_tube.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - terlenka    https://polyhaven.com/a/terlenka     fine weave under the ripstop grid

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/tarp.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math, random
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF
for _m in (MAT, S, studio, SG, SF):
    importlib.reload(_m)

ITEM = "tarp"
W, T = 0.20, 0.0046        # strip width (3 m folded lengthwise), ply-stack thickness
P = 0.30                   # panel length of the Z-folds
NP = 10                    # folded panels in the pack
TAIL = 0.42                # last run, lying off the pack
L = NP * P + TAIL


def folds():
    """Hand-folded: each crease a little off square and off its mark, so the panel edges stagger."""
    rnd = random.Random(12)
    out = []
    for k in range(1, NP):
        out.append({"u": k * P + rnd.uniform(-0.008, 0.008), "side": 1, "r": T * 0.62, "ang": rnd.uniform(-2.2, 2.2)})
    # last fold: the tail comes back over the top and slides down off the far edge onto the floor
    top = (NP + 0.5) * T * 1.24
    out.append({"u": NP * P, "side": 1, "r": T * 0.62, "drop": (top - T * 0.5, P + 0.004, 0.10)})
    return out


def build_model():
    S.clear_product()
    M = {
        "tarp": SG.ripstop_mat("TA_Nylon", "#2e3424", cell=0.0055, rough=0.68, coat=0.06, sheen=0.1, spec=0.25),
        "web": SG.webbing_mat("TA_Web", "#3d4130", pitch=0.0011),
        "cord": SG.ph_fabric("TA_Cord", "#b9a988", "bi_stretch", tile=0.01, rough=(0.6, 0.8), nor=0.8),
        "thread": MAT.simple("TA_Thread", MAT.srgb("#3a3e2e"), 0.7),
    }
    sheet = SG.fold_strip("TA_Tarp", L, W, folds(), M["tarp"], T, du=0.004, dv=0.008, bevel=T * 0.45)
    parts = [sheet]
    bpy.context.view_layer.update()
    # corner tie-out at the end of the tail: a doubled webbing loop sewn to a patch, and a guy line
    c = SG.flat_to_world(sheet, L - 0.004, W / 2 - 0.004, L, W, 0.004, 0.008)
    c2 = SG.flat_to_world(sheet, L - 0.05, W / 2 - 0.004, L, W, 0.004, 0.008)
    d = Vector((c.x - c2.x, c.y - c2.y, 0)).normalized()
    s = Vector((-d.y, d.x, 0))
    z = c.z + T / 2 + 0.0008
    patch = S.plate("TA_Patch", 0.07, 0.07, (c.x - d.x * 0.03 - s.x * 0.03, c.y - d.y * 0.03 - s.y * 0.03, z - 0.0004),
                    M["tarp"], facing="+Z", thick=0.0006, r=0.004)
    patch.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    parts.append(patch)
    lp = [c - d * 0.03 + Vector((0, 0, 0.0016)) + s * 0.004, c + d * 0.012 + Vector((0, 0, 0.0012)),
          c + d * 0.03 + s * 0.012 + Vector((0, 0, 0.0008)), c + d * 0.012 + s * 0.022 + Vector((0, 0, 0.0012)),
          c - d * 0.02 + s * 0.012 + Vector((0, 0, 0.0016))]
    parts.append(SG.webbing("TA_Loop", lp, 0.016, 0.0015, M["web"], step=0.002))
    # guy line: from the loop, a few loose turns coiled on the floor beside the pack
    g0 = c + d * 0.03 + s * 0.012
    coil = SG.hank(3.2, 0.05, (g0.x + d.x * 0.09 + s.x * 0.04, g0.y + d.y * 0.09 + s.y * 0.04), drift=(0.004, 0.003),
                   wobble=0.08, seed=9)
    gl = [Vector((g0.x, g0.y, 0.003)), g0 + d * 0.04 + Vector((0, 0, -g0.z + 0.0025))] + coil
    gl = SG.settle(SG.smooth_path(gl, 0.003), 0.0016)
    parts.append(SG.plain_tube("TA_Guy", gl, 0.0018, M["cord"], ring=10, smooth=False))
    for o in parts:
        if o.type == "MESH" and o.name != "TA_Guy":
            SG.z_wrinkle(o, 0.004, 0.05, seed=3)
    S.group("TA", parts, (0, 0, 0), (0, 0, math.radians(-22)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    studio.frame_camera((0.5, 0.35, 0.05), elev_deg=34)
    studio.fit_frame(0.70, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
