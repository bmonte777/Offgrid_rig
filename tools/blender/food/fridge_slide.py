"""Dometic Slide SLD75U fridge slide, hero model (item: data/items/food/fridge-slide.json).

Sizes from the item: 580 x 920 x 95 mm (W x D x H) closed, 113 kg rating, 24.7 kg, with a removable
bamboo utility board. Shape from maker photos: a black powder-coated steel base frame of side channels
and cross members, full-extension zinc-plated ball-bearing runners in the side channels, and a sliding
tray: a shallow black pan with upturned edges, a pattern of round holes and strap slots in its floor
and a front lip with a pull handle and latch lever; the bamboo board slides out on its own runners
below the tray. Shown with the tray pulled out about 400 mm and the board pulled out further below it. Low and long, so it is framed at the 45 degree kit elevation like the B16 airline rail.
Hole pattern, runner sections, lip height and board thickness are estimates; no logos.

Built from scripted geometry (tools/blender/camp.py from B17 for the perforated tray floor, boxes.py,
shapes.py, materials.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/fridge_slide.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
from mathutils import Vector
import materials as MAT, shapes as S, studio, boxes as BX, camp as CP
for _m in (MAT, S, studio, BX, CP):
    importlib.reload(_m)

ITEM = "fridge-slide"
R = math.radians
W, D, H = 0.580, 0.920, 0.095
ET, EB = 0.400, 0.600         # tray and board extension toward -Y
ZF = 0.048                    # frame height
T = 0.0025                    # steel sheet


def mats():
    return {
        "steel": MAT.powder_coat("SL_Steel", "#18191b", 0.48),
        "zinc": MAT.metal("SL_Zinc", "#aeb2b5", 0.32),
        "bamboo": MAT.wood("SL_Bamboo", "#dcb781", "#c49a62", 0.5, grain=60.0, axis="Y", coat=0.25),
        "rubber": MAT.rubber("SL_Rubber", "#111213", 0.8),
        "hole": MAT.simple("SL_Hole", "#050505", 0.9),
        "red": MAT.plastic("SL_Red", "#b3241c", 0.4, 2400, 0.04),
    }


def frame(M):
    y0, y1 = -D / 2, D / 2
    for s in (-1, 1):
        x = s * (W / 2 - T / 2)
        S.obj(f"SL_FWall{s}", S.box_bm((T, D, ZF), (x, 0, ZF / 2)), M["steel"])
        S.obj(f"SL_FFoot{s}", S.box_bm((0.045, D, T), (s * (W / 2 - 0.0225), 0, T / 2)), M["steel"])
        S.obj(f"SL_FTop{s}", S.box_bm((0.020, D, T), (s * (W / 2 - 0.010), 0, ZF - T / 2)), M["steel"])
        # fixed outer runner inside the channel
        S.obj(f"SL_RunO{s}", S.box_bm((0.006, D - 0.020, 0.035), (s * (W / 2 - 0.0065), 0, ZF / 2)), M["zinc"])
        for k in range(4):
            yy = y0 + 0.08 + k * (D - 0.16) / 3
            S.obj(f"SL_Slot{s}{k}", S.rbox((0.012, 0.030, 0.0006), (s * (W / 2 - 0.0225), yy, T + 0.0002), 0.006, 2, 6), M["hole"])
    for k, y in enumerate((y1 - 0.020, 0.0)):
        S.obj(f"SL_FCross{k}", S.box_bm((W - 0.01, 0.040, T), (0, y, T / 2)), M["steel"])
        S.obj(f"SL_FCrossW{k}", S.box_bm((W - 0.01, T, 0.030), (0, y + 0.019, 0.015)), M["steel"])


def runners(M, s, ext):
    """Middle and inner runner sections on one side, drawn out by ext."""
    x = s * (W / 2 - 0.0125)
    S.obj(f"SL_RunM{s}", S.box_bm((0.005, D - 0.040, 0.026), (x, -ext * 0.5, ZF / 2)), M["zinc"])
    S.obj(f"SL_RunI{s}", S.box_bm((0.005, D - 0.060, 0.018), (s * (W / 2 - 0.0175), -ext, ZF / 2 + 0.002)), M["zinc"])
    for k in range(6):
        y = -ext * 0.5 - D / 2 + 0.05 + k * 0.16
        S.obj(f"SL_Ball{s}{k}", S.cyl_bm(0.0025, 0.004, (x, y, ZF / 2 + 0.010), "X", 12), M["zinc"])


def tray(M):
    tw, td = W - 0.050, D - 0.040
    yc = -ET
    zp = ZF + 0.012
    # perforated floor (camp.board_bm lies in XZ; laid flat by swapping axes)
    outline = [(p[0], p[1]) for p in BX.rrect_path(tw, td, 0.012, 0, 6)]
    holes = []
    for i in range(5):
        for j in range(8):
            x = -0.20 + i * 0.10
            y = -0.35 + j * 0.10
            if (i + j) % 2 == 0:
                holes.append([(x + 0.010 * math.cos(-2 * math.pi * k / 20), y + 0.010 * math.sin(-2 * math.pi * k / 20))
                              for k in range(20)])
    for j in range(3):
        for s in (-1, 1):
            # strap slots: lengthwise ovals near the edges
            holes.append([(s * 0.235 + 0.006 * math.cos(-a), -0.30 + j * 0.30 + 0.025 * math.sin(-a))
                          for a in [2 * math.pi * k / 20 for k in range(20)]])
    bm = CP.board_bm(outline, holes, T, 0.0008)
    for v in bm.verts:
        x, y, z = v.co
        v.co = Vector((x, z, y))
    import bmesh
    bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    fl = S.obj("SL_Floor", bm, M["steel"], smooth=False)
    fl.location = (0, yc, zp)
    # upturned edges with a folded top
    hl = H - zp
    for s in (-1, 1):
        S.obj(f"SL_TSide{s}", S.box_bm((T, td, hl), (s * (tw / 2 - T / 2), yc, zp + hl / 2)), M["steel"])
        S.obj(f"SL_TFold{s}", S.box_bm((0.014, td, T), (s * (tw / 2 - 0.007), yc, H - T / 2)), M["steel"])
    S.obj("SL_TRear", S.box_bm((tw, T, hl), (0, yc + td / 2 - T / 2, zp + hl / 2)), M["steel"])
    yf = yc - td / 2
    front = S.obj("SL_TFront", S.box_bm((tw + 0.010, T, hl + 0.016), (0, yf + T / 2, zp + hl / 2 - 0.008)), M["steel"])
    S.cut(front, S.rbox((0.130, 0.05, 0.022), (0, yf, zp + hl / 2 - 0.004), 0.011, 1, 8), "SL_HandleCut")
    S.obj("SL_TFrontFold", S.box_bm((tw + 0.010, 0.014, T), (0, yf + 0.007, H - T / 2)), M["steel"])
    # latch lever at the front right
    lv = S.obj("SL_Latch", S.rbox((0.050, 0.010, 0.014), (0.170, yf - 0.006, zp + 0.004), 0.006, 1, 6), M["red"])
    S.soften(lv, 0.001, 2, 30)
    runners(M, -1, ET)
    runners(M, 1, ET)


def board(M):
    bw, bd, bt = W - 0.110, D - 0.080, 0.014
    zb = ZF - 0.008
    yc = -EB
    b = S.obj("SL_Board", S.rbox((bw, bd, bt), (0, yc, zb), 0.010, 2, 6), M["bamboo"])
    S.soften(b, 0.0015, 2, 30)
    S.cut(b, S.rbox((0.120, 0.030, 0.05), (0, yc - bd / 2 + 0.040, zb), 0.015, 2, 8), "SL_BoardGrip")
    for s in (-1, 1):
        S.obj(f"SL_BRun{s}", S.box_bm((0.010, bd - 0.04, 0.012), (s * (bw / 2 + 0.006), yc, zb)), M["zinc"])


def build_model():
    S.clear_product()
    M = mats()
    frame(M)
    board(M)
    tray(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.0)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.78, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
