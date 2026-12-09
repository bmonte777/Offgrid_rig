"""PackTowl Personal towel set, Body + Hand, hero model (item: data/items/water/towels.json).

Sizes from the item: Body 640 x 1370 mm (180 g), Hand 420 x 920 mm (80 g); one set per person. Shown
folded as asked for soft goods: the body towel folded in half lengthwise and Z-folded in four, the hand
towel folded the same way and laid on top, slightly turned, its corner hanging loop with snap lying
out. Suede-finish microfibre in a deep teal (colour an estimate). No logo.

Built from scripted geometry (no fitting free model): softgoods.fold_strip for both towels (two loose plies
as one 4.6 mm layer), sleepbag.fleece as a short-pile microfibre, softgoods.webbing for the loop.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - bi_stretch  https://polyhaven.com/a/bi_stretch   microfibre face

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/towels.py").read())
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

ITEM = "towels"
T = 0.0046                       # two plies of microfibre, loosely folded


def zfolds(P, n, seed, last_drop=None):
    rnd = random.Random(seed)
    out = [{"u": k * P + rnd.uniform(-0.006, 0.006), "side": 1, "r": T * 0.9, "ang": rnd.uniform(-2.0, 2.0)}
           for k in range(1, n)]
    if last_drop:
        out[-1]["drop"] = last_drop
    return out


def top_z(ob):
    bpy.context.view_layer.update()
    return max((ob.matrix_world @ v.co).z for v in ob.data.vertices)


def build_model():
    S.clear_product()
    M = {
        "towel": SB.fleece("TW_Micro", "#0f4a52", rough=0.9, sheen=0.3, fuzz=0.12, tile=0.05),
        "loop": SG.webbing_mat("TW_Loop", "#0e3d43", pitch=0.0009, strength=0.3),
        "snap": MAT.metal("TW_Snap", "#2a2c2e", 0.35),
    }
    # body towel: 640 wide folded in half -> 320; 1370 long Z-folded in four -> 342
    Lb, Wb = 1.37, 0.32
    body = SG.fold_strip("TW_Body", Lb, Wb, zfolds(Lb / 4, 4, 3), M["towel"], T, du=0.004, dv=0.008,
                         bevel=T * 0.45)
    SG.z_wrinkle(body, 0.004, 0.06, seed=2)
    SF.wrinkle(body, 0.0014, 0.02)
    zb = top_z(body)
    # hand towel: 420 -> 210 wide; 920 -> four panels of 230, the last end lying back down off the stack
    Lh, Wh = 0.92 + 0.06, 0.21
    hand = SG.fold_strip("TW_Hand", Lh, Wh, zfolds(0.23, 4, 8, last_drop=(0.021, 0.232, 0.04)), M["towel"], T, du=0.004, dv=0.007,
                         bevel=T * 0.45)
    SG.z_wrinkle(hand, 0.0035, 0.05, seed=5)
    SF.wrinkle(hand, 0.0014, 0.02)
    parts_h = [hand]
    bpy.context.view_layer.update()
    # hanging loop with snap at the free corner (end of the strip)
    c = SG.flat_to_world(hand, Lh - 0.006, Wh / 2 - 0.012, Lh, Wh, 0.004, 0.007)
    c2 = SG.flat_to_world(hand, Lh - 0.05, Wh / 2 - 0.012, Lh, Wh, 0.004, 0.007)
    d = Vector((c.x - c2.x, c.y - c2.y, 0)).normalized()
    s = Vector((-d.y, d.x, 0))
    z = c.z + T / 2 + 0.0006
    lp = [c - d * 0.012 + Vector((0, 0, z - c.z)), c + d * 0.01 + Vector((0, 0, z - c.z + 0.0012)),
          c + d * 0.045 + Vector((0, 0, z - c.z - 0.001)), c + d * 0.06 + s * 0.004 + Vector((0, 0, z - c.z - 0.002))]
    parts_h.append(SG.webbing("TW_Loop", lp, 0.012, 0.0012, M["loop"], step=0.002, side=tuple(s)))
    sn = c + d * 0.048 + Vector((0, 0, z - c.z))
    parts_h.append(S.obj("TW_Snap", S.cyl_bm(0.0055, 0.002, (sn.x, sn.y, sn.z + 0.0005), "Z", 32), M["snap"]))
    S.soften(parts_h[-1], 0.0007, 2, 30)
    gh = S.group("TW_HandG", parts_h, (0.232, -0.043, zb - T * 0.2), (0, 0, math.radians(145)))
    S.group("TW", [body, gh], (0, 0, 0), (0, 0, math.radians(-20)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    studio.frame_camera((0.45, 0.4, 0.05), elev_deg=30)
    studio.fit_frame(0.66, 0.78)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
