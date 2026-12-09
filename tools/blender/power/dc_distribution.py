"""Victron Lynx Distributor kit hero model (item: data/items/power/dc-distribution.json).

The kit: Lynx Distributor (290 x 170 x 80 mm, W x H x D, from the data sheet's 170 x 290 x 80)
standing upright as wall-mounted, with the 275 A battery switch (about 90 x 90 mm face, size
estimated) in front left and one MEGA fuse holder with its fuse (about 80 x 30 x 32 mm, estimated)
in front right. Built from the Victron product photos: black base with tinned-copper bus bars
leaving both ends on M10 bolts, blue cover with the label print and four fuse-status LEDs,
four M8 cable studs along the bottom ledge; black switch with the red rotary knob; black fuse
holder carrying a MEGA fuse. Shared parts: victron.py.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/dc_distribution.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, victron as V
for _m in (MAT, S, studio, V):
    importlib.reload(_m)

ITEM = "dc-distribution"
W, H, D = 0.290, 0.170, 0.080
CW = 0.226                       # blue cover width
LYNX_Y = 0.07                    # the Lynx stands behind the loose parts


def lynx(M):
    y0 = LYNX_Y
    front = y0 - D / 2
    # black base: full width, 45 mm deep; end blocks around the bus bars
    bm = S.box_bm((W, 0.046, H), (0, y0 + D / 2 - 0.023, H / 2))
    S.round_edges(bm, 1, 0.008, 6)
    S.soften(S.obj("Lynx_Base", bm, M["black"]), 0.0012)
    for side in (-1, 1):
        bm = S.box_bm(((W - CW) / 2 - 0.004, D - 0.006, 0.100), (side * (CW / 2 + (W - CW) / 4 + 0.001), y0 + 0.003, H / 2 + 0.010))
        S.round_edges(bm, 1, 0.006, 6)
        S.soften(S.obj(f"Lynx_End_{side}", bm, M["black"]), 0.0012)
        # bus bar face with the M10 bolt, toward the front
        bx = side * (W / 2 - 0.018)
        S.soften(S.obj(f"Lynx_Bar_{side}", S.box_bm((0.030, 0.006, 0.034), (bx, front + 0.004, H / 2 + 0.010)), M["tinned"]), 0.0006, 2)
        V.stud_y(f"Lynx_Bolt_{side}", (bx, front + 0.001, H / 2 + 0.010), 0.005, 0.014, M)
        S.text(f"Lynx_EndTxt_{side}", "BUSBAR", "segoeuib.ttf", 0.0042, (bx, front + 0.0027, H / 2 + 0.038), M["print"], align="CENTER", spacing=1.1)
    # blue cover
    bm = S.box_bm((CW, D - 0.010, H - 0.040), (0, y0 - 0.005, 0.040 + (H - 0.040) / 2))
    S.round_edges(bm, 2, 0.006, 6)
    S.round_edges(bm, 0, 0.009, 6, pick=lambda e: abs(e.verts[0].co.y - (y0 - D / 2)) < 0.001)
    S.soften(S.obj("Lynx_Cover", bm, M["blue_pl"]), 0.0012, 2, 30)
    # bottom ledge with four M8 cable studs
    bm = S.box_bm((CW, D - 0.016, 0.038), (0, y0 - 0.002, 0.019))
    S.round_edges(bm, 0, 0.004, 4)
    S.soften(S.obj("Lynx_Ledge", bm, M["black"]), 0.001)
    for k in range(4):
        x = -CW / 2 + CW / 8 + k * CW / 4
        S.obj(f"Lynx_Lug_{k}", S.box_bm((0.020, 0.003, 0.022), (x, front + 0.0065, 0.020)), M["tinned"])
        V.stud_y(f"Lynx_Stud_{k}", (x, front + 0.005, 0.020), 0.004, 0.012, M)
        S.text(f"Lynx_No_{k}", str(k + 1), "segoeuib.ttf", 0.0060, (x, front + 0.0047, 0.034), M["print"], align="CENTER")
    # label print and fuse LEDs on the cover
    fy = front - 0.0003 + 0.000
    lx = -CW / 2 + 0.014
    V.logo("Lynx_Logo", lx, fy, H - 0.026, 0.0115, M["print"])
    S.text("Lynx_Name", "Lynx Distributor", "seguisb.ttf", 0.0175, (lx, fy, H - 0.068), M["print"])
    S.text("Lynx_Sub", "4 x MEGA fuse  |  1000A busbar", "segoeuil.ttf", 0.0068, (lx, fy, H - 0.084), M["print"])
    for k in range(4):
        x = -CW / 2 + CW / 8 + k * CW / 4
        V.led(f"Lynx_Led_{k}", (x, fy - 0.0001, 0.058), 0.0019, M["led_g"])
        S.text(f"Lynx_LedTxt_{k}", f"fuse {k + 1}", "segoeui.ttf", 0.0042, (x, fy, 0.069), M["print"], align="CENTER")


def battery_switch(M, at):
    """275 A rotary battery switch standing on its edge, knob toward the camera."""
    x, y = at
    s = 0.088
    bm = S.box_bm((s, 0.040, s), (x, y + 0.020, s / 2))
    S.round_edges(bm, 1, 0.014, 8)
    S.soften(S.obj("Switch_Base", bm, M["black"]), 0.0015)
    # dial ring with the OFF/ON print
    S.soften(S.obj("Switch_Ring", S.cyl_bm(0.034, 0.003, (x, y - 0.0015, s / 2), "Y", 64), M["black_gloss"]), 0.0006, 2)
    S.text("Switch_Off", "OFF", "segoeuib.ttf", 0.0075, (x - 0.026, y - 0.0032, s / 2 + 0.024), M["print"], align="CENTER", facing=(1.5708, 0, 0.0))
    S.text("Switch_On", "ON", "segoeuib.ttf", 0.0075, (x + 0.026, y - 0.0032, s / 2 + 0.024), M["red"], align="CENTER")
    # red knob: hub plus lever
    S.soften(S.obj("Switch_Hub", S.cyl_bm(0.020, 0.012, (x, y - 0.009, s / 2), "Y", 48), M["red"]), 0.002, 3)
    bm = S.box_bm((0.016, 0.020, 0.062), (x, y - 0.020, s / 2))
    S.round_edges(bm, 1, 0.0075, 6)
    S.soften(S.obj("Switch_Lever", bm, M["red"]), 0.003, 3)
    S.text("Switch_Rating", "275A", "segoeuib.ttf", 0.0070, (x, y - 0.0002, 0.008), M["print"], align="CENTER")
    # rear studs (seen from the side)
    for dx in (-0.022, 0.022):
        S.obj(f"Switch_Stud_{dx}", S.cyl_bm(0.005, 0.018, (x + dx, y + 0.049, s / 2), "Y", 24), M["thread"])


def fuse_holder(M, at):
    """MEGA fuse holder lying flat with its fuse and two M8 nuts."""
    x, y = at
    bm = S.box_bm((0.082, 0.032, 0.020), (x, y, 0.010))
    S.round_edges(bm, 2, 0.005, 6)
    S.soften(S.obj("Holder_Base", bm, M["black"]), 0.0012)
    # MEGA fuse: tinned tabs with a translucent body in the middle
    for side in (-1, 1):
        S.obj(f"Fuse_Tab_{side}", S.box_bm((0.022, 0.018, 0.0016), (x + side * 0.027, y, 0.0208)), M["tinned"])
        V.stud(f"Holder_Stud_{side}", (x + side * 0.030, y, 0.0216), 0.004, 0.010, M)
    bm = S.box_bm((0.032, 0.020, 0.010), (x, y, 0.025))
    S.round_edges(bm, 0, 0.003, 4)
    S.soften(S.obj("Fuse_Body", bm, M["red"]), 0.001)
    S.text("Fuse_Amp", "250A", "segoeuib.ttf", 0.0060, (x, y - 0.002, 0.0301), M["print"], align="CENTER", facing="+Z")


def build_model():
    S.clear_product()
    M = V.mats()
    lynx(M)
    battery_switch(M, (-0.120, -0.090))
    fuse_holder(M, (0.115, -0.085))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    studio.frame_camera((W + 0.02, 0.30, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
