"""MAXTRAX Hitch 50 receiver recovery point, hero model (item: data/items/recovery/hitch-recovery-point.json).

pick.dimensions_mm is null. Size from one WebSearch (Snowys, AU retailer): 226 x 65 x 63 mm.
Built as CNC 6061 billet aluminium in grey hard anodising: a 50 mm square shank with the cross hole
for the hitch pin, a wider rounded head with a large flared through-hole for a soft shackle, softened
edges, a lightening slot on the shank top and the laser-etched MAXTRAX mark and rating on the side.
Shown without a hitch pin (not part of the product). Shank length and hole sizes are estimates from
product photos.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/hitch_recovery_point.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, lights as LT
for _m in (MAT, S, studio, LT):
    importlib.reload(_m)

ITEM = "hitch-recovery-point"
MM = 0.001
L_SHANK, L_HEAD = 120 * MM, 106 * MM
W_HEAD, H_HEAD = 65 * MM, 63 * MM
SQ = 50 * MM
ZC = H_HEAD / 2
NOSE_R = H_HEAD / 2
HOLE_X = L_HEAD - NOSE_R
PIN_X = -52 * MM


def mats():
    return {
        "alu": MAT.anodised("HP_Anod", "#5d6064", 0.34),
        "etch": MAT.simple("HP_Etch", "#b9bcbf", 0.5),
    }


def extrude_xz(pts, y0, y1):
    """Prism from a closed XZ outline, between y0 and y1."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts]
    b = [bm.verts.new((x, y1, z)) for x, z in pts]
    n = len(pts)
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def y_axis(bm, center):
    """Turn a Z-axis bmesh built at the origin onto the Y axis at center."""
    for v in bm.verts:
        x, y, z = v.co
        v.co = Vector((x + center[0], z + center[1], -y + center[2]))
    return bm


def head(M):
    pts = [(0.0, 0.0), (HOLE_X, 0.0)]
    for i in range(1, 24):
        a = math.radians(-90 + 180 * i / 24)
        pts.append((HOLE_X + NOSE_R * math.cos(a), ZC + NOSE_R * math.sin(a)))
    pts += [(HOLE_X, H_HEAD), (0.0, H_HEAD)]
    h = S.obj("HP_Head", extrude_xz(pts, -W_HEAD / 2, W_HEAD / 2), M["alu"])
    # flared soft-shackle hole across the head
    prof = [(0.0, -0.04), (22 * MM, -0.04), (22 * MM, -W_HEAD / 2 - 0.001), (21 * MM, -W_HEAD / 2 + 0.002),
            (18.5 * MM, -W_HEAD / 2 + 0.007), (17 * MM, -W_HEAD / 2 + 0.014), (17 * MM, W_HEAD / 2 - 0.014),
            (18.5 * MM, W_HEAD / 2 - 0.007), (21 * MM, W_HEAD / 2 - 0.002), (22 * MM, W_HEAD / 2 + 0.001),
            (22 * MM, 0.04), (0.0, 0.04)]
    S.cut(h, y_axis(S.lathe_bm(prof, (0, 0, 0), 64), (HOLE_X, 0, ZC)), "HP_Hole_cut")
    S.soften(h, 0.004, 4, 30)
    return h


def shank(M):
    s = S.obj("HP_Shank", S.box_bm((L_SHANK + 0.004, SQ, SQ), (-L_SHANK / 2 + 0.002, 0, ZC)), M["alu"])
    S.cut(s, S.cyl_bm(8.4 * MM, 0.08, (PIN_X, 0, ZC), "Y", 40), "HP_PinHole_cut")
    # machined lightening slot along the top
    S.cut(s, S.rbox((0.060, 0.022, 0.016), (-0.072 - 0.010, 0, ZC + SQ / 2), 0.011, 2, 10), "HP_Slot_cut")
    S.soften(s, 0.0025, 3, 30)
    # tapered collar from the 50 mm shank to the wider head
    bm = S.box_bm((0.012, 1, 1), (-0.006, 0, ZC))
    for v in bm.verts:
        big = v.co.x > -0.006
        v.co.y = (W_HEAD if big else SQ) / 2 * (1 if v.co.y > 0 else -1)
        v.co.z = ZC + (H_HEAD if big else SQ) / 2 * (1 if v.co.z > ZC else -1)
    c = S.obj("HP_Collar", bm, M["alu"])
    S.soften(c, 0.002, 3, 20)
    return s, c


def etch(M):
    y = -W_HEAD / 2 - 0.00004
    a = S.text("HP_Brand", "MAXTRAX", "bahnschrift.ttf", 0.0085, (0.032, y, ZC + 0.006), M["etch"],
               align="CENTER", extrude=0.00002, spacing=1.05)
    b = S.text("HP_Rate", "HITCH 50  WLL 8,800 KG", "bahnschrift.ttf", 0.0032, (0.032, y, ZC - 0.004), M["etch"],
               align="CENTER", extrude=0.00002)
    return a, b


def build_model():
    S.clear_product()
    M = mats()
    parts = [head(M), *shank(M), *etch(M)]
    # the shank end rests on the floor: tip the part a few degrees about the head's back edge
    tilt = math.atan(((H_HEAD - SQ) / 2) / L_SHANK)
    root = S.group("HP", parts, (-(L_HEAD - L_SHANK) / 2, 0, 0), (0, -tilt * 0.98, math.radians(-8)))
    LT.drop_to_floor(root)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    studio.frame_camera((0.226, 0.09, 0.08))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
