"""Console Vault 1131-KL centre console safe for the 2022+ Toyota Tundra, hero model
(item: data/items/vehicle/console-safe.json).

Size: ESTIMATE of the outside, about 300 long x 192 wide x 212 mm high with a 6 mm top flange.
Console Vault gives only the inside, 11.42 x 7.09 x 7.76 in (290 x 180 x 197 mm), on its 2022-2027
Tundra page; the outside adds the plate thickness and the lid. pick.dimensions_mm is null.
Built from the Console Vault photos: a black textured powder-coated cold-rolled steel liner that
drops into the console bin, tapered toward the bottom to follow the bin, the flanged top rim, the
hinged steel lid with its rear hinge, the key lock (KL) with its key on the front wall below the lid
lip, and the bolt heads that fix it to the console. The factory armrest lid closes over it and is not
shown.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/vehicle/console_safe.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
import bmesh
from mathutils import Vector
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "console-safe"
W, L, H = 0.192, 0.300, 0.200       # body (lid and flange on top)
WB, LB = 0.160, 0.272                # bottom footprint (tapered)


def tapered_box(name, mat):
    bm = S.box_bm((1, 1, 1), (0, 0, 0.5))
    for v in bm.verts:
        top = v.co.z > 0.5
        v.co = Vector((v.co.x * (W if top else WB), v.co.y * (L if top else LB), v.co.z * H))
    S.round_edges(bm, 2, 0.010, 6)
    ob = S.obj(name, bm, mat)
    S.soften(ob, 0.002, 3, 25)
    return ob


def build_model():
    S.clear_product()
    M = {
        "coat": MAT.powder_coat("CV_Coat", "#121314", 0.62, 0.0),
        "lid": MAT.powder_coat("CV_Lid", "#141517", 0.58, 0.0),
        "gap": MAT.simple("CV_Gap", "#050505", 0.8),
        "chrome": MAT.metal("CV_Chrome", "#d4d7da", 0.16),
        "key": MAT.metal("CV_Key", "#b9bcbf", 0.24),
        "bolt": MAT.metal("CV_Bolt", "#8f9296", 0.35),
        "dark": MAT.simple("CV_Dark", "#0b0b0b", 0.6),
        "ink": MAT.simple("CV_Ink", "#626468", 0.45),
    }
    tapered_box("CV_Body", M["coat"])
    # flanged top rim
    fl = S.obj("CV_Flange", S.rbox((W + 0.012, L + 0.012, 0.004), (0, 0, H + 0.002), 0.012, 2, 8), M["coat"])
    S.soften(fl, 0.0012, 2, 30)
    # lid: steel plate with a turned-down front lip, a shut line, rear hinge
    lid = S.obj("CV_Lid", S.rbox((W + 0.004, L + 0.002, 0.008), (0, 0.0, H + 0.008), 0.010, 2, 8), M["lid"])
    S.soften(lid, 0.0020, 3, 30)
    S.obj("CV_Shut", S.rbox((W + 0.005, L + 0.003, 0.0010), (0, 0.0, H + 0.0042), 0.010, 2, 8), M["gap"])
    lip = S.obj("CV_Lip", S.rbox((0.090, 0.006, 0.024), (0, -L / 2 - 0.003, H - 0.002), 0.004, 1, 8), M["lid"])
    S.soften(lip, 0.0012, 2, 30)
    S.obj("CV_Hinge", S.cyl_bm(0.0045, W - 0.030, (0, L / 2 + 0.002, H + 0.008), "X", 24), M["coat"])
    # embossed name on the lid
    S.text("CV_Name", "CONSOLE VAULT", "ariblk.ttf", 0.0120, (0, -0.030, H + 0.0121), M["ink"], align="CENTER",
           facing=(0, 0, 0), extrude=0.0003, valign="CENTER")
    # key lock in the lip, key in it
    lz = H - 0.003
    fy = -L / 2 - 0.006
    S.obj("CV_LockBezel", S.cyl_bm(0.0095, 0.0030, (0, fy - 0.0012, lz), "Y", 48), M["chrome"])
    S.obj("CV_LockCore", S.cyl_bm(0.0068, 0.0010, (0, fy - 0.0030, lz), "Y", 48), M["chrome"])
    S.obj("CV_KeyWay", S.box_bm((0.0013, 0.0012, 0.0080), (0, fy - 0.0036, lz)), M["dark"])
    S.obj("CV_KeyBlade", S.box_bm((0.0020, 0.010, 0.0062), (0, fy - 0.0080, lz)), M["key"])
    kh = S.obj("CV_KeyHead", S.rbox((0.024, 0.0028, 0.018), (0, 0, 0), 0.007, 1, 10), M["key"])
    kh.location = (0, fy - 0.0150, lz)
    S.cut(kh, S.cyl_bm(0.0026, 0.01, (0.0065, 0, 0), "Y", 24), "CV_KeyHole")
    # fixing bolt heads on the side wall
    sx = (W + WB) / 4 + 0.0004
    for k, y in enumerate((-0.085, 0.085)):
        b = S.obj(f"CV_Bolt{k}", S.hex_bm(0.0060, 0.0040, (0, 0, 0), "X"), M["bolt"])
        b.location = (sx + 0.001, y, H * 0.45)
        b.rotation_euler = (0, math.radians(-4.5), 0)
        S.obj(f"CV_Washer{k}", S.cyl_bm(0.0085, 0.0012, (sx - 0.0006, y, H * 0.45), "X", 32), M["bolt"])


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.62, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
