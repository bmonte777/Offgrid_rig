"""Gloria GLD 1 fire blanket 1.2 x 1.8 m in its hardbox, hero model
(item: data/items/comms/fire-blanket.json).

Size: box 175 x 205 x 48 mm (W x H x D) and 1200 x 1800 mm blanket, about 1 kg (Gloria Löschdecken
catalogue and datasheet; Galaxus gives the same box). pick.dimensions_mm only gives the blanket.
Built from the Gloria photos: the red moulded hardbox with its rounded corners and wall-hanging slot,
the white front print (Gloria, LÖSCHDECKE, GLD 1, size, a three-step use pictogram drawn as simple
panels, the pull instruction), the two black woven pull tapes that leave the bottom edge and fall
forward onto the floor, and a sliver of the folded silicone-coated glass-fibre blanket at the slot.
No outside assets: the tapes and blanket are scripted with the shared woven fabric material (soft
goods rule: scripted model, nothing bought or downloaded).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/fire_blanket.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
import bpy, bmesh
from mathutils import Vector
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "fire-blanket"
W, H, D = 0.175, 0.205, 0.048
FY = -D / 2


def ribbon(name, pts, width, thick, mat, twist=0.0):
    """Flat woven tape: a strip of `width` along X through the (y, z) path pts at x offset, thickened."""
    bm = bmesh.new()
    rows = []
    n = len(pts)
    for i, (x, y, z) in enumerate(pts):
        a = twist * i / max(1, n - 1)
        dx, dz = math.cos(a) * width / 2, math.sin(a) * width / 2
        rows.append((bm.verts.new((x - dx, y, z - dz)), bm.verts.new((x + dx, y, z + dz))))
    for (a0, a1), (b0, b1) in zip(rows, rows[1:]):
        bm.faces.new((a0, a1, b1, b0))
    ob = S.obj(name, bm, mat)
    sm = ob.modifiers.new("Thick", "SOLIDIFY")
    sm.thickness = thick
    sm.offset = 0
    return ob


def tape_path(x, wob):
    """Out of the bottom front slot, bend down, then lie forward on the floor with a slight wander."""
    pts = [(x, FY + 0.006, 0.010), (x, FY - 0.004, 0.0075), (x, FY - 0.012, 0.0035), (x, FY - 0.020, 0.0012)]
    for k in range(1, 12):
        t = k / 11
        pts.append((x + wob * math.sin(t * 2.6), FY - 0.020 - t * 0.105, 0.0010 + 0.0016 * math.sin(t * 7.0) ** 2))
    return pts


def build_model():
    S.clear_product()
    M = {
        "red": MAT.plastic("FB_Red", "#650804", 0.52, 2600, 0.05),
        "white": MAT.simple("FB_White", "#ecebe6", 0.5),
        "ink": MAT.simple("FB_Ink", "#141414", 0.5),
        "lred": MAT.simple("FB_LRed", "#8e0f09", 0.5),
        "grey": MAT.simple("FB_Grey", "#7c7c7c", 0.5),
        "tape": MAT.fabric("FB_Tape", "#141415", 0.85, weave=2600, strength=0.25, sheen=0.35),
        "glass": MAT.fabric("FB_Glass", "#d9d3c4", 0.7, weave=3200, strength=0.3, sheen=0.5),
        "dark": MAT.simple("FB_Dark", "#0c0c0c", 0.7),
    }
    box = S.obj("FB_Box", S.rbox((W, D, H), (0, 0, H / 2), 0.012, 1, 12), M["red"])
    S.soften(box, 0.003, 3, 30)
    # bottom front slot the tapes and blanket come out of
    S.cut(box, S.rbox((W - 0.030, 0.014, 0.010), (0, FY + 0.006, 0.0035), 0.003, 1, 6), "FB_Slot")
    S.obj("FB_SlotDark", S.box_bm((W - 0.032, 0.010, 0.004), (0, FY + 0.009, 0.0072)), M["dark"])
    blank = S.obj("FB_Blanket", S.rbox((W - 0.036, 0.009, 0.0060), (0, FY + 0.0072, 0.0036), 0.0025, 0, 6),
                  M["glass"])
    S.soften(blank, 0.0012, 2, 30)
    # moulded rim round the front face
    rim = S.obj("FB_Rim", S.rbox((W - 0.010, 0.002, H - 0.010), (0, FY - 0.0002, H / 2 + 0.002), 0.008, 1, 10),
                M["red"])
    S.cut(rim, S.rbox((W - 0.020, 0.010, H - 0.022), (0, FY, H / 2 + 0.002), 0.005, 1, 10), "FB_RimCut")
    # white printed front
    fy = FY - 0.0002
    S.plate("FB_Print", W - 0.024, H - 0.030, (0, fy, H / 2 + 0.002), M["white"], r=0.004)
    py = fy - 0.0003
    S.plate("FB_Head", W - 0.024, 0.030, (0, py, H - 0.032), M["lred"], r=0.0)
    S.text("FB_Name", "LÖSCHDECKE", "ariblk.ttf", 0.0150, (0, py - 0.0003, H - 0.0375), M["white"], align="CENTER")
    S.text("FB_Brand", "GLORIA", "ariblk.ttf", 0.0120, (-0.064, py, H - 0.064), M["lred"])
    S.text("FB_Model", "GLD 1", "ariblk.ttf", 0.0120, (0.064, py, H - 0.064), M["ink"], align="RIGHT")
    S.text("FB_Size", "1,2 x 1,8 m   ·   DIN EN 1869", "arialbd.ttf", 0.0058, (0, py, H - 0.078), M["ink"],
           align="CENTER")
    # three-step pictogram panels: pull tapes, open blanket, cover the fire
    for k in range(3):
        x = (k - 1) * 0.048
        S.plate(f"FB_Pan{k}", 0.042, 0.050, (x, py, 0.090), M["lred"], thick=0.0002)
        S.plate(f"FB_PanW{k}", 0.038, 0.046, (x, py - 0.0002, 0.090), M["white"], thick=0.0002)
        S.text(f"FB_PanN{k}", str(k + 1), "arialbd.ttf", 0.0060, (x - 0.016, py - 0.0004, 0.105), M["lred"])
    pz = py - 0.0005
    # 1: box with two tapes and a hand pulling down
    S.plate("FB_P1Box", 0.016, 0.012, (-0.048, pz, 0.100), M["ink"], thick=0.0002)
    for dx in (-0.004, 0.004):
        S.plate(f"FB_P1T{dx}", 0.0018, 0.016, (-0.048 + dx, pz, 0.086), M["ink"], thick=0.0002)
    S.plate("FB_P1Arrow", 0.006, 0.006, (-0.048, pz, 0.074), M["lred"], thick=0.0002)
    # 2: open blanket held up
    S.plate("FB_P2Bl", 0.026, 0.020, (0, pz, 0.093), M["ink"], thick=0.0002)
    S.plate("FB_P2Bw", 0.022, 0.016, (0, pz - 0.0002, 0.093), M["white"], thick=0.0002)
    S.plate("FB_P2Man", 0.006, 0.014, (0, pz, 0.077), M["ink"], thick=0.0002)
    # 3: blanket over a pan with a flame
    S.plate("FB_P3Pan", 0.024, 0.005, (0.048, pz, 0.078), M["ink"], thick=0.0002)
    S.plate("FB_P3Bl", 0.030, 0.004, (0.048, pz, 0.085), M["grey"], thick=0.0002)
    fl = S.plate("FB_P3Fl", 0.008, 0.008, (0.048, pz, 0.096), M["lred"], thick=0.0002)
    fl.rotation_euler = (math.radians(90), math.radians(45), 0)
    S.text("FB_Inst", "Bänder kräftig nach unten ziehen", "arialbd.ttf", 0.0050, (0, py, 0.050), M["ink"],
           align="CENTER")
    for i in range(3):
        S.plate(f"FB_Fine{i}", 0.110 if i < 2 else 0.070, 0.0012, (0, py, 0.040 - i * 0.0045), M["grey"],
                thick=0.0002)
    S.text("FB_Pull", "▼  ZIEHEN  ▼", "seguisym.ttf", 0.0060, (0, py, 0.020), M["lred"], align="CENTER")
    # hanging slot on the top edge
    S.cut(box, S.rbox((0.030, 0.012, 0.008), (0, D / 2 - 0.004, H - 0.006), 0.003, 1, 6), "FB_Hang")
    # two black pull tapes with stitched end loops
    for k, (x, wob, tw) in enumerate(((-0.045, 0.004, 0.10), (0.045, -0.006, -0.14))):
        pts = tape_path(x, wob)
        ribbon(f"FB_Tape{k}", pts, 0.020, 0.0011, M["tape"], twist=tw)
        ex, ey, ez = pts[-1]
        tab = S.obj(f"FB_Tab{k}", S.rbox((0.024, 0.026, 0.0030), (ex, ey - 0.010, 0.0016), 0.004, 2, 6), M["tape"])
        S.soften(tab, 0.0010, 2, 30)
        S.obj(f"FB_Stitch{k}", S.box_bm((0.018, 0.0008, 0.0004), (ex, ey - 0.002, 0.0033)), M["grey"])


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.56, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
