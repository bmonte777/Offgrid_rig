"""Alu-Cab 270 Shadow side wall kit, hero model (item: data/items/sleep/awning-side-walls.json).

From the item: 3 windows, 1 entrance door and 2 extra awning legs; 190 gsm Ripblock fabric with a PVC
ground flap; 15.2 kg. Shown as a kit flat-lay so the packable form reads: one wall panel partly unfolded
(its far end still folded back), showing a mesh window with its zipped cover rolled up and tied, and the
black PVC ground flap along the bottom edge; the other walls folded in a stack behind; the two
telescopic awning legs in front. Panel sizes as folded, window size, the grey colour and the leg details
are estimates. No logo.

Built from scripted geometry (softgoods.fold_strip / ripstop_mat for the panel, soft.pillow folded
stacks, packables.netting for the window mesh, shapes for the legs). No fitting free model.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - terlenka    https://polyhaven.com/a/terlenka     ripstop weave (UV, metres / box-projected)

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/awning_side_walls.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF, packables as PK
for _m in (MAT, S, studio, SG, SF, PK):
    importlib.reload(_m)

ITEM = "awning-side-walls"
GREY = "#3f423f"
L, W, T = 1.5, 0.95, 0.0012        # the opened panel (flat), fabric thickness
OPEN = 0.95                        # flat length lying open before the first fold


def build_model():
    S.clear_product()
    M = {
        "wall": SG.ripstop_mat("SW_Wall", GREY, cell=0.006, rough=0.84, coat=0.0, sheen=0.08, grid=0.3, spec=0.2),
        "stack": SG.ph_fabric("SW_Stack", GREY, "terlenka", tile=0.05, coord="Object", rough=(0.78, 0.9), nor=0.45,
                              sheen=0.08, tint_var=0.07, coat=0.0, spec=0.2),
        "pvc": MAT.plastic("SW_PVC", "#1c1d1e", 0.82, 1500, 0.15),
        "net": PK.netting("SW_Net", "#141516", cell=0.0016, thread=0.26, sheen=0.0, rough=0.92),
        "zip": MAT.plastic("SW_Zip", "#121314", 0.4, 3000, 0.08),
        "tape": SG.webbing_mat("SW_Tape", "#1a1b1c", pitch=0.0010, strength=0.3, sheen=0.05),
        "leg": MAT.anodised("SW_Leg", "#1f2022", 0.35),
        "legin": MAT.brushed_aluminium("SW_LegIn", (0.72, 0.73, 0.75, 1), 0.3, "Z"),
        "foot": MAT.plastic("SW_Foot", "#141516", 0.5, 2000, 0.1),
    }
    parts = []
    folds = [{"u": OPEN, "side": 1, "r": 0.004, "ang": 1.5},
             {"u": OPEN + 0.30, "side": 1, "r": 0.006, "ang": -1.0}]
    panel = SG.fold_strip("SW_Panel", L, W, folds, M["wall"], T, du=0.008, dv=0.02, bevel=T * 0.4)
    SF.wrinkle(panel, 0.002, 0.22, 2)
    parts.append(panel)
    z0 = T + 0.0025
    # PVC ground flap along the bottom edge (v = -W/2) of the open part
    flap = S.obj("SW_Flap", S.rbox((OPEN - 0.01, 0.13, 0.0012), (OPEN / 2, -W / 2 + 0.065, z0), 0.003, 2, 2), M["pvc"])
    parts.append(flap)
    parts.append(SG.plain_tube("SW_FlapSeam", [(0.0, -W / 2 + 0.13, z0 + 0.0008), (OPEN - 0.01, -W / 2 + 0.13, z0 + 0.0008)],
                               0.0012, M["tape"], ring=6, smooth=False))
    # mesh window: net panel, zip frame, cover rolled up at the top and tied
    u0, u1, v0, v1 = 0.20, 0.72, -0.10, 0.26
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new((x, y, z0 + 0.0004)) for x, y in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    f = bm.faces.new(vs)
    for lp, v in zip(f.loops, vs):
        lp[uvl].uv = (v.co.x, v.co.y)
    parts.append(S.obj("SW_WinNet", bm, M["net"]))
    # dark backing behind the mesh (the shadowed far side seen through the window when hung)
    back = S.obj("SW_WinBack", S.box_bm((u1 - u0, v1 - v0, 0.0003), ((u0 + u1) / 2, (v0 + v1) / 2, z0 - 0.0001)),
                 MAT.simple("SW_WinShade", MAT.srgb("#2a2c2a"), 0.95))
    parts.append(back)
    fr = SF.rrect_pts((u1 - u0) / 2 + 0.008, (v1 - v0) / 2 + 0.008, 0.03, z0 + 0.0015, 6, cx=(u0 + u1) / 2, cy=(v0 + v1) / 2)
    parts.append(SG.plain_tube("SW_WinZip", fr, 0.0028, M["zip"], ring=8, smooth=False))
    parts.append(SG.plain_tube("SW_WinTape", fr, 0.0045, M["tape"], ring=8, smooth=False, flat=0.25))
    roll = S.obj("SW_WinRoll", S.cyl_bm(0.022, u1 - u0 + 0.02, ((u0 + u1) / 2, v1 + 0.03, 0.021 + z0), "X", 32), M["stack"])
    S.soften(roll, 0.004, 3, 30)
    SF.wrinkle(roll, 0.0015, 0.03, 5)
    parts.append(roll)
    for uu in (u0 + 0.12, u1 - 0.12):
        tie = [(uu, v1 + 0.08, z0 + 0.001), (uu, v1 + 0.055, 0.046), (uu, v1 + 0.0, 0.03), (uu, v1 - 0.03, z0 + 0.002)]
        parts.append(SG.webbing(f"SW_Tie{uu:.2f}", tie, 0.02, 0.0014, M["tape"], side=(1, 0, 0)))
    # binding tape along the top edge of the panel (open part)
    parts.append(SG.plain_tube("SW_TopTape", [(0.0, W / 2 - 0.006, z0), (OPEN - 0.01, W / 2 - 0.006, z0)], 0.006,
                               M["tape"], ring=8, smooth=False, flat=0.3))
    S.group("SW_PanelG", parts, (-0.55, -0.05, 0.0012), (0, 0, math.radians(-6)))
    # folded walls stacked behind
    stack = []
    z = 0.0
    for k, (hh, sx) in enumerate(((0.05, 0.0), (0.045, 0.012), (0.04, -0.01))):
        p = SF.pillow(f"SW_Folded{k}", (0.55, 0.40, hh), (sx, 0.0, z + hh / 2), 0.02, M["stack"], bulge=0.008,
                      bulge_sides=0.006, cuts=60, sag=0.004, wr=0.004, wr_scale=0.045)
        stack.append(p)
        # PVC flap edge showing along one long side of each folded wall
        e = S.obj(f"SW_FoldedFlap{k}", S.rbox((0.5, 0.012, hh * 0.35), (sx, -0.203, z + hh * 0.3), 0.004, 0, 3), M["pvc"])
        stack.append(e)
        z += hh
    S.group("SW_Stack", stack, (0.62, 0.42, 0), (0, 0, math.radians(8)))
    # two telescopic legs lying in front
    legs = []
    for k in range(2):
        y = -0.64 - 0.07 * k
        outer = S.obj(f"SW_LegOut{k}", S.cyl_bm(0.0135, 0.95, (0, 0, 0), "X", 24), M["leg"])
        outer.location = (-0.2 + 0.03 * k, y, 0.0135)
        inner = S.obj(f"SW_LegIn{k}", S.cyl_bm(0.0115, 0.30, (0, 0, 0), "X", 24), M["legin"])
        inner.location = (-0.2 + 0.03 * k + 0.62, y, 0.0135)
        clamp = S.obj(f"SW_LegClamp{k}", S.rbox((0.04, 0.034, 0.032), (0, 0, 0), 0.006, 0, 4), M["foot"])
        clamp.location = (-0.2 + 0.03 * k + 0.47, y, 0.016)
        foot = S.obj(f"SW_LegFoot{k}", S.cyl_bm(0.03, 0.012, (0, 0, 0), "X", 32), M["foot"])
        foot.location = (-0.2 + 0.03 * k - 0.48, y, 0.03)
        pin = S.obj(f"SW_LegPin{k}", S.cyl_bm(0.005, 0.04, (0, 0, 0), "X", 12), M["legin"])
        pin.location = (-0.2 + 0.03 * k + 0.79, y, 0.0135)
        legs += [outer, inner, clamp, foot, pin]
    for o in legs:
        S.soften(o, 0.0008, 2, 30)
    S.group("SW_Legs", legs, (0, 0, 0), (0, 0, math.radians(-3)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.0)
    build_model()
    studio.frame_camera((1.6, 1.5, 0.2), elev_deg=45)
    studio.fit_frame(0.80, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
