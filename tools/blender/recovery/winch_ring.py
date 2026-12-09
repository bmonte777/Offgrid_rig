"""MAXTRAX Winch Ring 120, hero model (item: data/items/recovery/winch-ring.json).

pick.dimensions_mm gives the 120 mm ring diameter. Thickness (about 38 mm), the bore (about 50 mm)
and the rope groove (about 18 mm wide, 9 mm deep) are estimates from product photos. Built as a
CNC 6061 billet ring in grey hard anodising: a rounded bore for the soft shackle, a deep
U-groove round the rim for the winch line, a turned recess on each face with the laser-etched
MAXTRAX mark and rating. Shown standing on its rim, face turned toward the camera.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/winch_ring.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
import materials as MAT, shapes as S, studio, lights as LT
for _m in (MAT, S, studio, LT):
    importlib.reload(_m)

ITEM = "winch-ring"
MM = 0.001
R_OUT = 60 * MM
HALF = 19 * MM


def mats():
    return {
        "alu": MAT.anodised("WR_Anod", "#5d6064", 0.34),
        "groove": MAT.anodised("WR_Groove", "#55585c", 0.26),
        "etch": MAT.simple("WR_Etch", "#b9bcbf", 0.5),
    }


def fillet(c, r, a0, a1, n=5):
    """Points on a quarter-ish arc (r, z) centred at c from angle a0 to a1 (degrees)."""
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def profile():
    m = MM
    p = []
    p += fillet((29 * m, 15 * m), 4 * m, 180, 90)                 # bore top edge
    p += [(34 * m, HALF), (35.5 * m, 17.5 * m), (45 * m, 17.5 * m), (46.5 * m, HALF)]
    p += fillet((56 * m, 15 * m), 4 * m, 90, 0)                   # outer top edge
    p += [(R_OUT, 10.5 * m)]
    for i in range(1, 16):                                        # rope groove
        a = math.radians(90 - 180 * i / 16)
        p.append((R_OUT - 9 * m * math.cos(a) - 0.6 * m * (1 - abs(math.sin(a))), 10.5 * m * math.sin(a)))
    p += [(R_OUT, -10.5 * m)]
    p += fillet((56 * m, -15 * m), 4 * m, 0, -90)
    p += [(46.5 * m, -HALF), (45 * m, -17.5 * m), (35.5 * m, -17.5 * m), (34 * m, -HALF)]
    p += fillet((29 * m, -15 * m), 4 * m, -90, -180)
    return p


def build_model():
    S.clear_product()
    M = mats()
    ring = S.obj("WR_Ring", LT.ring_bm(profile(), (0, 0, 0), 160), M["alu"])
    S.soften(ring, 0.0006, 2, 25)
    parts = [ring]
    # laser-etched marks in the face recess (front face is +Z before the group turns it to -Y)
    z = 17.5 * MM + 0.00004
    t1 = S.text("WR_Brand", "MAXTRAX", "bahnschrift.ttf", 0.0062, (0, -0.0436, z), M["etch"], align="CENTER",
                extrude=0.00002, facing="+Z", spacing=1.05)
    t2 = S.text("WR_Rate", "WLL 12,500 KG", "bahnschrift.ttf", 0.0034, (0, 0.0385, z), M["etch"],
                align="CENTER", extrude=0.00002, facing="+Z")
    t3 = S.text("WR_Model", "WINCH RING 120", "bahnschrift.ttf", 0.0030, (0, -0.0362, z), M["etch"],
                align="CENTER", extrude=0.00002, facing="+Z")
    parts += [t1, t2, t3]
    S.group("WR", parts, (0, 0, R_OUT), (math.radians(90), 0, math.radians(22)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.25)
    build_model()
    studio.frame_camera((0.125, 0.07, 0.120))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
