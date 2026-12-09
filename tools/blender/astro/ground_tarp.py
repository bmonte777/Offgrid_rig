"""Ground tarp, light-coloured, about 2 x 2 m, hero model (item: data/items/astro/ground-tarp.json).

Generic (no make, size from the item's model text). Shown as a light silver-grey woven-polyethylene tarp
with a hemmed edge and aluminium eyelets, folded into a pack about 400 x 330 x 25 mm: the 2 m width
folded lengthwise into a 330 mm strip, Z-folded in 400 mm panels, with the last panel pulled out
flat so the hem and two eyelets show. Colour and material are estimates (light colour so dropped
screws show, per the item).

Built from scripted geometry (no fitting free model): softgoods.fold_strip, softgoods.woven_pe,
softgoods.grommet. No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/ground_tarp.py").read())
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

ITEM = "ground-tarp"
W, T = 0.33, 0.004         # strip width (2 m folded lengthwise in six), ply-stack thickness
P = 0.40                   # panel length
NP = 4                     # folded panels
TAIL = 0.46                # last panel pulled out onto the floor
L = NP * P + TAIL
DU, DV = 0.004, 0.008


def folds():
    rnd = random.Random(5)
    out = [{"u": k * P + rnd.uniform(-0.01, 0.01), "side": 1, "r": T * 0.62, "ang": rnd.uniform(-2.5, 2.5)}
           for k in range(1, NP)]
    top = NP * T * 1.24
    # the last panel folds back over the top and slides off the far edge onto the floor
    out.append({"u": NP * P, "side": 1, "r": T * 0.62, "ang": -3.0, "drop": (top - T * 0.4, P + 0.004, 0.08)})
    return out


def build_model():
    S.clear_product()
    M = {
        "pe": SG.woven_pe("GT_PE", "#7c8483", tape=0.0030, rough=0.55, coat=0.1, strength=0.9),
        "alu": MAT.metal("GT_Alu", "#c4c6c8", 0.3),
        "thread": MAT.simple("GT_Thread", MAT.srgb("#bfc2bd"), 0.6),
    }
    sheet = SG.fold_strip("GT_Tarp", L, W, folds(), M["pe"], T, du=DU, dv=DV, bevel=T * 0.45)
    parts = [sheet]
    bpy.context.view_layer.update()
    at = lambda u, v, lift=0.0: (lambda p: Vector((p.x, p.y, p.z + T / 2 + lift)))(
        SG.flat_to_world(sheet, u, v, L, W, DU, DV))
    # hem stitching 25 mm in from the open end, and eyelets in the hem
    hem = [at(L - 0.025, -W / 2 + 0.01 + (W - 0.02) * k / 40, 0.0003) for k in range(41)]
    parts.append(SF.stitch_line("GT_Hem", hem, M["thread"], r=0.0004))
    a = at(L - 0.03, 0.0)
    b = at(L - 0.06, 0.0)
    nrm = Vector((0, 0, 1))
    for i, v in enumerate((-W / 2 + 0.025, W / 2 - 0.025)):
        p = at(L - 0.0125, v, 0.0)
        parts.append(SG.grommet(f"GT_Eyelet{i}", 0.006, 0.0105, (p.x, p.y, p.z - T / 2), M["alu"], nrm, h=T + 0.0012))
    for o in parts:
        if o.type == "MESH" and not o.name.startswith("GT_Eyelet"):
            SG.z_wrinkle(o, 0.004, 0.06, seed=4)
            SG.z_wrinkle(o, 0.0025, 0.018, seed=6)       # the fine crinkle of poly tarp
    S.group("GT", parts, (0, 0, 0), (0, 0, math.radians(-62)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    studio.frame_camera((0.6, 0.45, 0.03), elev_deg=34)
    studio.fit_frame(0.70, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
