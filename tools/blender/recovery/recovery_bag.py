"""ARB Recovery Bag Large (ARB501A), hero model (item: data/items/recovery/recovery-bag.json).

Size from one WebSearch (ARB US store): 14 in tall, 16 in wide, 10 in deep = 356 x 406 x 254 mm;
1.0 kg from the item. The ARB Large bag is a zipped box bag (the item text said roll-top until B12),
so the model follows the product: black heavy nylon body (packed, bulging a little), zip-around lid
with orange piping, two black webbing straps running up the front and back into carry handles over
the lid, webbing end handles, an orange front band with a reflective strip. No logo.

Built from scripted geometry (no fitting free model): soft.pillow body and lid with wrinkles,
soft.zip_loop / zip_pull, softgoods.webbing straps and handles, softgoods.plain_tube piping.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - rough_linen https://polyhaven.com/a/rough_linen  heavy nylon weave (box-projected)

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/recovery_bag.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF
for _m in (MAT, S, studio, SG, SF):
    importlib.reload(_m)

ITEM = "recovery-bag"
BW, BD, BH = 0.406, 0.254, 0.356
RC = 0.035          # corner radius of the soft box
ZIP_Z = BH - 0.035  # lid zip height


def mats():
    return {
        "body": SG.ph_fabric("RB_Body", "#1b1c1e", "rough_linen", tile=0.10, coord="Object", rough=(0.72, 0.92),
                             nor=0.9, sheen=0.25, spec=0.25),
        "web": SG.webbing_mat("RB_Web", "#151618", pitch=0.0013, strength=0.4),
        "orange": SG.webbing_mat("RB_Orange", "#d4470f", pitch=0.0012, strength=0.35),
        "pipe": SG.ph_fabric("RB_Pipe", "#d4470f", "rough_linen", tile=0.05, rough=(0.6, 0.85), nor=0.6),
        "refl": SF.reflective("RB_Refl", "#b6b9bb"),
        "zip": MAT.plastic("RB_ZipTeeth", "#141516", 0.45, 3000, 0.1),
        "tape": SG.webbing_mat("RB_ZipTape", "#18191b", pitch=0.0008, strength=0.2),
        "metal": MAT.metal("RB_Slider", "#2a2b2d", 0.35),
        "pull": MAT.rubber("RB_Pull", "#1b1c1d", 0.6),
        "thread": MAT.simple("RB_Thread", MAT.srgb("#2b2c2e"), 0.75),
    }


def build_model():
    S.clear_product()
    M = mats()
    parts = []
    body = SF.pillow("RB_Body", (BW, BD, ZIP_Z), (0, 0, ZIP_Z / 2), RC, M["body"], bulge=0.004, bulge_sides=0.012,
                     cuts=48, wr=0.004, wr_scale=0.05)
    lid = SF.pillow("RB_Lid", (BW - 0.004, BD - 0.004, BH - ZIP_Z + 0.02), (0, 0, ZIP_Z + (BH - ZIP_Z) / 2 - 0.01),
                    RC * 0.8, M["body"], bulge=0.012, bulge_sides=0.004, cuts=40, sag=0.004, wr=0.003, wr_scale=0.06)
    parts += [body, lid]
    hx, hy = BW / 2 + 0.0015, BD / 2 + 0.0015
    SF.zip_loop("RB", hx, hy, RC, ZIP_Z, M)
    for nm in ("RB_ZipCoil", "RB_ZipTape"):
        parts.append(bpy.data.objects[nm])
    parts.append(SF.zip_pull("RB_Pull1", (0.07, -hy - 0.003, ZIP_Z), M, rot_z=0.0, hang=-1, length=0.03))
    parts.append(SF.zip_pull("RB_Pull2", (0.11, -hy - 0.003, ZIP_Z), M, rot_z=0.0, hang=-1, length=0.03))
    # orange piping round the top edge of the lid
    top = BH - 0.006
    parts.append(SG.plain_tube("RB_Piping", SF.rrect_pts(BW / 2 - 0.0075, BD / 2 - 0.0075, RC * 0.75, BH - 0.0075, 8),
                               0.0036, M["pipe"], ring=12, closed=True, smooth=False))
    # two straps up the front, over the lid as carry handles, down the back
    for sx in (-1, 1):
        x = sx * 0.105
        y0 = -BD / 2 - 0.012
        front = [(x, y0, 0.02), (x, y0 - 0.002, 0.15), (x, y0 + 0.002, ZIP_Z - 0.03), (x, y0 + 0.012, ZIP_Z + 0.012)]
        loop = [(x, -0.06, BH + 0.01), (x, -0.045, BH + 0.06), (x, 0.0, BH + 0.085), (x, 0.045, BH + 0.06),
                (x, 0.06, BH + 0.01)]
        back = [(x, -y0 - 0.012, ZIP_Z + 0.012), (x, -y0 - 0.002, ZIP_Z - 0.03), (x, -y0 + 0.002, 0.15),
                (x, -y0, 0.02)]
        side = (1, 0, 0)
        parts.append(SG.webbing(f"RB_StrapF{sx}", front + [(x, -BD / 2 + 0.01, BH + 0.004)], 0.038, 0.0025, M["web"],
                                side=side))
        parts.append(SG.webbing(f"RB_Handle{sx}", [(x, -BD / 2 + 0.03, BH + 0.004)] + loop +
                                [(x, BD / 2 - 0.03, BH + 0.004)], 0.030, 0.003, M["web"], side=side))
        parts.append(SG.webbing(f"RB_StrapB{sx}", [(x, BD / 2 - 0.01, BH + 0.004)] + back, 0.038, 0.0025, M["web"],
                                side=side))
        # box stitches where the handle joins the lid
        for yy in (-BD / 2 + 0.045, BD / 2 - 0.045):
            parts.append(SF.stitch_line(f"RB_St{sx}{yy:.2f}", [(x - 0.013, yy - 0.012, BH + 0.0065),
                                                              (x + 0.013, yy - 0.012, BH + 0.0065),
                                                              (x + 0.013, yy + 0.012, BH + 0.0065),
                                                              (x - 0.013, yy + 0.012, BH + 0.0065),
                                                              (x - 0.013, yy - 0.012, BH + 0.0065)], M["thread"]))
    # grip wrap joining the two handles? (no: handles are front-to-back) -> end handles on both sides
    for sx in (-1, 1):
        xh = sx * (BW / 2 + 0.014)
        pts = [(xh - sx * 0.004, -0.07, ZIP_Z - 0.07), (xh + sx * 0.004, -0.05, ZIP_Z - 0.035),
               (xh + sx * 0.010, 0.0, ZIP_Z - 0.03), (xh + sx * 0.004, 0.05, ZIP_Z - 0.035),
               (xh - sx * 0.004, 0.07, ZIP_Z - 0.07)]
        parts.append(SG.webbing(f"RB_EndHandle{sx}", pts, 0.030, 0.003, M["web"], side=(0, 0, 1)))
    # orange front band with a reflective strip
    yb = -BD / 2 - 0.0125
    parts.append(S.obj("RB_Band", S.rbox((0.15, 0.003, 0.05), (0, yb, 0.17), 0.002, 1, 4), M["orange"]))
    parts.append(S.obj("RB_Refl", S.rbox((0.15, 0.001, 0.010), (0, yb - 0.0018, 0.17), 0.0005, 1, 2), M["refl"]))
    for zz in (0.17 - 0.023, 0.17 + 0.023):
        parts.append(SF.stitch_line(f"RB_BandSt{zz:.3f}", [(-0.072, yb - 0.0018, zz), (0.072, yb - 0.0018, zz)],
                                    M["thread"]))
    S.group("RB", parts, (0, 0, 0), (0, 0, 0))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    studio.frame_camera((0.45, 0.30, 0.45), elev_deg=20)
    studio.fit_frame(0.62, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
