"""Celestron flexible dew shield (6/8 in SCT), hero model (item: data/items/astro/dew-shield.json).

The item gives no size and one WebSearch found none for Celestron's shield (third-party 8 in shields
are about 300 mm long), so: about 300 mm tall, wrapped to about 245 mm across to slip over a C8 tube
(about 230 mm outside), 2 mm black flexible sheet with a pebbled outside and a flocked matt-black
inside. Shown wrapped on the front of an 8 in SCT tube (a generic black C8-size tube on its dovetail,
only there to show the fit), with the overlap closed by its hook-and-loop strips: the grey loop strip
shows past the flap edge. Length, overlap, strip widths and the tube details are estimates. No logo.

Built from scripted geometry (a spiral-wrapped sheet, lathed tube parts; no fitting free model).
No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/dew_shield.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF
for _m in (MAT, S, studio, SG, SF):
    importlib.reload(_m)

ITEM = "dew-shield"
R, H, T = 0.1225, 0.30, 0.002
OVER = math.radians(34)       # overlap of the wrap
SEAM = 1.75                    # turns the wrap so the flap edge faces the camera


def wrap_bm(a0, a1, r_fn, h0, h1, nseg=200, nz=30):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rows = []
    for i in range(nseg + 1):
        a = a0 + (a1 - a0) * i / nseg
        r = r_fn(a)
        rows.append([bm.verts.new((r * math.cos(a), r * math.sin(a), h0 + (h1 - h0) * j / nz)) for j in range(nz + 1)])
    for i in range(nseg):
        for j in range(nz):
            f = bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
            for lp, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                a = a0 + (a1 - a0) * ii / nseg
                lp[uvl].uv = (a * R, (h1 - h0) * jj / nz)
    return bm


def build_model():
    S.clear_product()
    outer = MAT.plastic("DS_Outer", "#18191a", 0.72, 1400, 0.35, rough_var=0.06)
    flock = MAT.fabric("DS_Flock", "#0b0b0c", rough=0.98, weave=3000, strength=0.15, sheen=0.25)
    loop = MAT.fabric("DS_Loop", "#34363a", rough=0.98, weave=2500, strength=0.9, sheen=0.15)
    parts = []

    def r_fn(a):
        # spiral: the outer ply sits one thickness out; a slight oval from lying stored flat
        return (R + T * 1.1 * max(0.0, (a - 0.0) / (2 * math.pi))) * (1 + 0.012 * math.cos(2 * a))

    a0, a1 = 0.0, 2 * math.pi + OVER
    sh = S.obj("DS_Sheet", wrap_bm(a0, a1, r_fn, 0.0, H), outer)
    sh.data.materials.append(flock)
    so = sh.modifiers.new("Thick", "SOLIDIFY")
    so.thickness = T
    so.offset = 1.0
    so.material_offset = 1        # inner face flocked
    so.use_rim = True
    bv = sh.modifiers.new("Bevel", "BEVEL"); bv.width = 0.0008; bv.segments = 2; bv.limit_method = "ANGLE"
    SF.wrinkle(sh, 0.0008, 0.12, 2)
    parts.append(sh)
    # loop strip on the outside of the under-ply, showing 12 mm past the flap edge
    lp = S.obj("DS_LoopStrip", wrap_bm(OVER - 0.004 / R, OVER + 0.026 / R, lambda a: r_fn(a) + T + 0.0004,
                                       0.004, H - 0.004, 24, 30), loop)
    so2 = lp.modifiers.new("Thick", "SOLIDIFY"); so2.thickness = 0.0012; so2.offset = 1.0
    parts.append(lp)
    # the shield slips 50 mm over the tube's front cell; build the tube along -Z below it
    so.offset = 1.0
    tube = MAT.plastic("DS_Tube", "#0e0f10", 0.22, 3000, 0.05, rough_var=0.03)
    tube.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.6
    cell = MAT.powder_coat("DS_Cell", "#151617", 0.45)
    glass = MAT.clear_plastic("DS_Glass", "#e9f0ee", 0.03, 1.52)
    alu = MAT.anodised("DS_Dovetail", "#1b1c1e", 0.35)
    otl = []
    TL, TR = 0.43, 0.1145
    otl.append(S.obj("DS_OTA", S.cyl_bm(TR, TL - 0.08, (0, 0, -(TL - 0.08) / 2 + 0.0), "Z", 96), tube))
    otl.append(S.obj("DS_FrontCell", S.cyl_bm(TR + 0.0025, 0.045, (0, 0, 0.0225 - 0.005), "Z", 96), cell))
    otl.append(S.obj("DS_Corrector", S.cyl_bm(TR - 0.008, 0.003, (0, 0, 0.036), "Z", 96), glass))
    otl.append(S.obj("DS_Secondary", S.cyl_bm(0.042, 0.016, (0, 0, 0.042), "Z", 64), cell))
    otl.append(S.obj("DS_RetainRing", S.lathe_bm([(TR - 0.008, 0.036), (TR + 0.0025, 0.036), (TR + 0.0025, 0.041),
                                                  (TR - 0.004, 0.041), (TR - 0.008, 0.039)], (0, 0, 0), 96), cell))
    otl.append(S.obj("DS_RearCell", S.cyl_bm(TR + 0.004, 0.06, (0, 0, -(TL - 0.08) - 0.03), "Z", 96), cell))
    otl.append(S.obj("DS_VisualBack", S.cyl_bm(0.032, 0.045, (0, 0, -(TL - 0.08) - 0.08), "Z", 48), cell))
    dt = S.obj("DS_Dovetail", S.rbox((0.044, 0.016, 0.36), (0, -TR - 0.009, -0.19), 0.002, 1, 3), alu)
    otl.append(dt)
    for o in otl:
        S.soften(o, 0.0012, 2, 30)
    for o in parts:
        o.location.z -= 0.05
        o.rotation_euler.z = SEAM
    S.group("DS", parts + otl, (0, 0, TR + 0.017), (math.radians(90), 0, math.radians(75)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.7)
    build_model()
    studio.frame_camera((0.7, 0.3, 0.25), elev_deg=20)
    studio.fit_frame(0.72, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
