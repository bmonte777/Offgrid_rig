"""Sea to Summit Aeros Down Travel Pillow, hero model (item: data/items/sleep/pillow.json).

350 x 270 x 130 mm inflated and packs to 70 x 110 mm, 80 g, from the item. Shown inflated as asked for
soft goods: a contoured air cell with raised side wings and a dip for the head, a thin down layer under
a brushed polyester top quilted in channels, a welt seam round the edge and the flat one-way valve
on the side; the small stuff sack stands beside it. Grey top over a darker grey base (colours
estimates). No logo.

Built from scripted geometry (no fitting free model): soft.pillow_bm deformed into the contour,
softgoods.plain_tube welt, sleepbag.fleece top and softgoods.ripstop_mat base, sleepbag.stuff_sack.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - bi_stretch  https://polyhaven.com/a/bi_stretch   brushed top
  - terlenka    https://polyhaven.com/a/terlenka     base fabric and stuff sack

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/pillow.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF, sleepbag as SB
for _m in (MAT, S, studio, SG, SF, SB):
    importlib.reload(_m)

ITEM = "pillow"
PX, PY, PZ = 0.35, 0.27, 0.13     # inflated size
SEAM = 0.05                      # welt height


def contour(bm):
    """Dip the top between raised wings (along X), quilt channels across it, and round the bottom."""
    hx, hy = PX / 2, PY / 2
    uv = bm.loops.layers.uv.new("UVMap")
    for v in bm.verts:
        x, y, z = v.co
        ux, uy = x / hx, y / hy
        if z > SEAM:
            k = (z - SEAM) / (PZ - SEAM)
            dip = 0.05 * max(0.0, 1 - ux * ux) ** 1.4 * max(0.0, 1 - (uy * 0.9) ** 2)
            # quilting channels across the top every 55 mm
            ch = 0.006 * math.exp(-((((x + hx) % 0.058) - 0.029) / 0.006) ** 2) * max(0.0, 1 - abs(ux) ** 6)
            v.co.z -= (dip + ch * (1 - abs(uy) ** 4)) * k ** 0.6
            # the front edge (toward -Y, the neck) a little lower than the back
            v.co.z -= 0.012 * k * max(0.0, -uy)
    for f in bm.faces:
        for lp in f.loops:
            p = lp.vert.co
            lp[uv].uv = (p.x + p.z * 0.5, p.y + p.z * 0.5)


def build_model():
    S.clear_product()
    M = {
        "top": SB.fleece("PI_Top", "#646a71", rough=0.9, sheen=0.25, fuzz=0.18, tile=0.04),
        "base": SG.ripstop_mat("PI_Base", "#45494f", cell=0.005, rough=0.6, coat=0.08, sheen=0.15, spec=0.28),
        "welt": SG.ph_fabric("PI_Welt", "#3d4046", "terlenka", tile=0.05, rough=(0.55, 0.8), nor=0.5),
        "valve": MAT.plastic("PI_Valve", "#2a2c30", 0.4, 2500, 0.08),
        "sack": SG.ripstop_mat("PI_Sack", "#45494f", cell=0.005, rough=0.6, coat=0.06, sheen=0.15, spec=0.28),
        "cord": SG.ph_fabric("PI_Cord", "#26282b", "bi_stretch", tile=0.01, rough=(0.6, 0.8), nor=0.8),
    }
    bm = SF.pillow_bm((PX, PY, PZ), (0, 0, PZ / 2 - 0.006), 0.06, bulge=0.018, bulge_sides=0.016, cuts=56)
    contour(bm)
    top = S.obj("PI_Body", bm, M["base"])
    top.data.materials.append(M["top"])
    for p in top.data.polygons:
        if p.center.z > SEAM + 0.004:
            p.material_index = 1
    SF.wrinkle(top, 0.002, 0.03)
    parts = [top]
    # welt seam round the edge at the join of top and base
    # follow the body's own outline at the seam height (the sides bulge unevenly)
    rim = [v.co.copy() for v in top.data.vertices if abs(v.co.z - SEAM) < 0.0035]
    rim.sort(key=lambda q: math.atan2(q.y / PY, q.x / PX))
    ring, k = [], 48
    for i in range(k):
        a0 = -math.pi + 2 * math.pi * i / k
        sel = [q for q in rim if abs(((math.atan2(q.y / PY, q.x / PX) - a0 + math.pi) % (2 * math.pi)) - math.pi)
               < math.pi / k * 1.5]
        q = max(sel, key=lambda q: q.x * q.x + q.y * q.y)
        ring.append((q.x * 1.004, q.y * 1.004, SEAM))
    ring = SG.smooth_path(ring, 0.004, closed=True)
    parts.append(SG.plain_tube("PI_Weld", ring, 0.0028, M["welt"], ring=10, closed=True, smooth=False))
    # flat valve on the right side wall, toward the back
    vx = PX / 2 + 0.012
    v1 = S.obj("PI_ValveBase", S.cyl_bm(0.014, 0.004, (vx, 0.05, 0.04), "X", 32), M["valve"])
    v2 = S.obj("PI_ValveCap", S.cyl_bm(0.009, 0.006, (vx + 0.004, 0.05, 0.04), "X", 28), M["valve"])
    for o in (v1, v2):
        S.soften(o, 0.0012, 2, 30)
    parts += [v1, v2]
    S.group("PI", parts, (0, 0, 0), (0, 0, math.radians(-8)))
    # stuff sack (70 mm dia x 110 mm) standing behind-left
    SB.stuff_sack("PI_SackBody", 0.07, 0.095, M["sack"], (-0.27, -0.06, 0.0), rot_z=0.3, seed=11, neck_r=0.007,
                  collar=0.014, wr=0.0015, pleat_amp=0.06, pleats=8, segs=64)
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    studio.frame_camera((0.45, 0.3, 0.13), elev_deg=22)
    studio.fit_frame(0.70, 0.78)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
