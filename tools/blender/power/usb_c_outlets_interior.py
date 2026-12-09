"""texdev convertiger100 EVO-1C USB-C PD 100 W in a Berker frame, hero model
(item: data/items/power/usb-c-outlets-interior.json).

pick.dimensions_mm is null. Size from the standard it fits: Berker S.1 single frame 81 x 81 mm,
about 10 mm proud of the wall, 50 x 50 mm central insert, the module body sized for a 60 mm
flush box (about 52 x 52 x 32 mm). One of the three outlets is shown.
Built from the Tigerexped / Berker product photos: polar-white gloss frame, matt white centre
plate with one USB-C receptacle and a small 100W print, galvanised steel support ring, black
module body with the two lever-clamp terminals (orange levers) and short red/black leads behind.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/usb_c_outlets_interior.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "usb-c-outlets-interior"
FW, FT = 0.081, 0.0095        # frame size, frame thickness
IW = 0.050                    # centre insert
ZC = FW / 2


def build_model():
    S.clear_product()
    white = MAT.plastic("UI_White", "#f3f2ee", 0.22, 2600, 0.02, 0.03)
    white_m = MAT.plastic("UI_WhiteMatt", "#efeeea", 0.45, 2600, 0.04)
    black = MAT.plastic("UI_Black", "#18191a", 0.5, 2600, 0.06)
    nickel = MAT.metal("UI_Nickel", "#c3c5c7", 0.25)
    galv = MAT.metal("UI_Galv", "#a9adb0", 0.38)
    hole = MAT.simple("UI_Hole", (0.003, 0.003, 0.003, 1), 0.7)
    grey = MAT.simple("UI_PrintGrey", "#8a8d90", 0.5)
    orange = MAT.plastic("UI_Orange", "#e8771e", 0.35, 2400, 0.03)
    clear = MAT.clear_plastic("UI_Clear", "#e6e8ea", 0.15)
    red = MAT.plastic("UI_WireRed", "#a3161a", 0.35, 2400, 0.03)
    wblk = MAT.plastic("UI_WireBlack", "#121314", 0.35, 2400, 0.03)

    # Berker S.1 frame: gloss white, softly rounded, square opening
    bm = S.rbox((FW, FT, FW), (0, -FT / 2, ZC), 0.006, 1, 8)
    fr = S.obj("UI_Frame", bm, white)
    S.cut(fr, S.rbox((IW + 0.001, 0.03, IW + 0.001), (0, -FT / 2, ZC), 0.002, 1, 6), "UI_FrameHole_cut")
    S.soften(fr, 0.0025, 4, 30)
    # centre plate, slightly proud, with the port opening
    cp = S.obj("UI_Centre", S.rbox((IW, 0.012, IW), (0, -FT + 0.0045, ZC), 0.002, 1, 6), white_m)
    sw, sh = 0.0090, 0.0034
    pz = ZC + 0.003
    S.cut(cp, S.rbox((sw + 0.0016, 0.02, sh + 0.0016), (0, -FT, pz), (sh + 0.0016) / 2 - 0.00001, 1, 10), "UI_Port_cut")
    S.soften(cp, 0.0008, 3, 35)
    shell = S.obj("UI_Shell", S.rbox((sw, 0.007, sh), (0, -FT + 0.0042, pz), sh / 2 - 0.00001, 1, 10), nickel)
    S.cut(shell, S.rbox((sw - 0.0006, 0.01, sh - 0.0006), (0, -FT + 0.003, pz), sh / 2 - 0.0003, 1, 10), "UI_ShellIn_cut")
    S.obj("UI_PortBack", S.box_bm((sw, 0.0005, sh), (0, -FT + 0.007, pz)), hole)
    S.obj("UI_Tongue", S.box_bm((0.0066, 0.004, 0.0007), (0, -FT + 0.005, pz)), black)
    S.text("UI_Txt", "USB-C  PD  100W", "segoeuib.ttf", 0.0024, (0, -FT - 0.0016, pz - 0.0105), grey, align="CENTER",
           spacing=1.1)
    S.text("UI_Txt2", "convertiger", "segoeui.ttf", 0.0026, (0, -FT - 0.0016, pz + 0.0080), grey, align="CENTER")
    # galvanised support ring (71 x 71) behind the frame
    ring = S.obj("UI_Ring", S.rbox((0.071, 0.0012, 0.071), (0, 0.0006, ZC), 0.004, 1, 6), galv)
    S.cut(ring, S.rbox((0.048, 0.01, 0.048), (0, 0.0006, ZC), 0.002, 1, 6), "UI_RingHole_cut")
    for sx in (-1, 1):
        S.obj(f"UI_Slot_{sx}", S.rbox((0.0035, 0.0003, 0.010), (sx * 0.0305, -0.0001, ZC), 0.0017, 1, 6), hole)
    # module body for the flush box
    body = S.soften(S.obj("UI_Body", S.rbox((0.052, 0.030, 0.052), (0, 0.0012 + 0.015, ZC), 0.004, 1, 6), black),
                    0.0012, 2, 35)
    S.text("UI_BodyTxt", "10-30V DC  IN", "segoeuib.ttf", 0.0026, (0, 0.0313, ZC + 0.012), grey, align="CENTER",
           facing=(1.5708, 0, 3.1416))
    # two lever-clamp terminals on the back
    for k, dx in enumerate((-0.0085, 0.0085)):
        y0 = 0.0312
        S.soften(S.obj(f"UI_Clamp_{k}", S.rbox((0.0125, 0.017, 0.016), (dx, y0 + 0.0085, ZC - 0.004), 0.0015, 1, 4), clear),
                 0.0005, 2, 35)
        S.soften(S.obj(f"UI_Lever_{k}", S.rbox((0.0110, 0.0145, 0.0045), (dx, y0 + 0.008, ZC + 0.0060), 0.0012, 1, 4),
                       orange), 0.0005, 2, 35)
        S.tube(f"UI_Lead_{k}", [(dx, y0 + 0.016, ZC - 0.008), (dx, y0 + 0.028, ZC - 0.010),
                                (dx * 1.4, y0 + 0.040, 0.016), (dx * 1.8 + 0.004 * k, y0 + 0.058, 0.0018),
                                (dx * 2.2 + 0.008 * k, y0 + 0.080, 0.0018)], 0.0018, red if k == 0 else wblk)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.25)
    build_model()
    studio.frame_camera((FW, 0.05, FW))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
