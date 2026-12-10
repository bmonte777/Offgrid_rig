"""EcoFlow Wave 3 portable air conditioner, hero model (item: data/items/sleep/air-conditioner-12v.json).

Sizes from the item: 519 x 297 x 336 mm (L x W x H), 15.6 kg without the optional battery (not shown).
Shape from maker photos: a rounded light-grey moulded case on a dark base skirt, a dark top deck with
two raised oval duct caps (the hot-air and return hose ports) toward one end and a recessed carry grip
at each end, a tall black vertical-louvre outlet on the front face under a dark band with a small
display and touch keys, and a square black intake grille on the end. Louvre count, port and grip sizes
and the display layout are estimates; the wordmark is left off.

Built from scripted geometry (tools/blender/boxes.py from B16, camp.py from B17 for the open grille frames,
shapes.py, materials.py). No outside
assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/air_conditioner_12v.py").read())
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

ITEM = "air-conditioner-12v"
L, W, H = 0.519, 0.297, 0.336
RV = 0.050          # plan corner radius
ZB = 0.032          # base skirt height


def mats():
    return {
        "shell": MAT.plastic("AC_Shell", "#8e9195", 0.42, 2200, 0.05),
        "deck": MAT.plastic("AC_Deck", "#3b3d40", 0.46, 2400, 0.05),
        "base": MAT.plastic("AC_Base", "#232426", 0.55, 2400, 0.06),
        "grille": MAT.plastic("AC_Grille", "#141516", 0.5, 2600, 0.04),
        "hole": MAT.simple("AC_Hole", "#050505", 0.9),
        "cap": MAT.plastic("AC_Cap", "#2c2e31", 0.4, 2400, 0.04),
        "screen": MAT.simple("AC_Screen", "#07090b", 0.35, 0.0, 0.15),
        "lit": MAT.emissive("AC_Lit", "#e9f2ff", 2.5),
        "foot": MAT.rubber("AC_Foot", "#111213", 0.8),
    }


def case(M):
    shell = S.obj("AC_Case", BX.taper_box_bm([(ZB, L - 0.004, W - 0.004, RV - 0.002), (ZB + 0.004, L, W, RV), (H - 0.030, L, W, RV),
                                              (H - 0.010, L - 0.012, W - 0.012, RV - 0.006), (H - 0.002, L - 0.030, W - 0.030, RV - 0.015)],
                                             RV, 10), M["shell"])
    S.sharpen(shell, 40)
    S.soften(shell, 0.003, 3, 30)
    base = S.obj("AC_Base", BX.taper_box_bm([(0.006, L - 0.022, W - 0.022, RV - 0.011), (0.012, L - 0.008, W - 0.008, RV - 0.004),
                                             (ZB + 0.002, L - 0.006, W - 0.006, RV - 0.003)], RV, 10), M["base"])
    S.soften(base, 0.002, 2, 30)
    for sx in (-1, 1):
        for sy in (-1, 1):
            S.obj(f"AC_Foot{sx}{sy}", S.cyl_bm(0.016, 0.006, (sx * (L / 2 - 0.06), sy * (W / 2 - 0.05), 0.003), "Z", 32), M["foot"])
    # dark top deck, inset into the top
    deck = S.obj("AC_Deck", BX.taper_box_bm([(H - 0.006, L - 0.050, W - 0.050, RV - 0.025), (H + 0.001, L - 0.056, W - 0.056, RV - 0.028)],
                                            RV, 10), M["deck"])
    S.soften(deck, 0.0015, 2, 30)
    # two duct caps toward the -X end
    for k, y in enumerate((-0.058, 0.058)):
        cap = S.obj(f"AC_Port{k}", BX.taper_box_bm([(H, 0.150, 0.098, 0.045), (H + 0.016, 0.146, 0.094, 0.043),
                                                    (H + 0.024, 0.132, 0.080, 0.036)], 0.04, 10), M["cap"])
        cap.location = (-0.115, y, 0)
        S.soften(cap, 0.002, 2, 30)
        ring = S.obj(f"AC_PortRing{k}", BX.taper_box_bm([(H + 0.0235, 0.104, 0.052, 0.024), (H + 0.0245, 0.100, 0.048, 0.022)], 0.02, 10),
                     M["grille"])
        ring.location = (-0.115, y, 0)
    # carry grips: dark recesses at each end of the deck
    for sx in (-1, 1):
        g = S.obj(f"AC_Grip{sx}", S.rbox((0.022, 0.150, 0.004), (sx * (L / 2 - 0.040), 0, H - 0.001), 0.010, 2, 8), M["hole"])
    return shell


def rr_loop(w, h, r, cx, cz, n=6):
    """Closed (u, v) rounded rectangle for camp.board_bm."""
    return [(x, z) for x, _, z in [(p[0] + cx, 0, p[1] + cz) for p in BX.rrect_path(w, h, r, 0, n)]]


def louvres(M):
    """Tall vertical-louvre outlet on the front face (-Y) and a square intake on the +X end."""
    yf = -W / 2
    x0, x1, z0, z1 = -0.190, 0.190, ZB + 0.030, H - 0.105
    frame = S.obj("AC_OutFrame", CP.board_bm(rr_loop(x1 - x0 + 0.020, z1 - z0 + 0.020, 0.012, 0, (z0 + z1) / 2),
                                             [rr_loop(x1 - x0, z1 - z0, 0.004, 0, (z0 + z1) / 2)[::-1]], 0.012, 0.0015), M["grille"])
    frame.location = (0, yf - 0.005, 0)
    S.obj("AC_OutBack", S.box_bm((x1 - x0 + 0.004, 0.003, z1 - z0 + 0.004), (0, yf - 0.0012, (z0 + z1) / 2)), M["hole"])
    n = 30
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        f = S.obj(f"AC_Fin{i:02d}", S.rbox((0.0028, 0.014, z1 - z0 - 0.004), (0, 0, (z0 + z1) / 2), 0.0012, 2, 3), M["grille"])
        f.rotation_euler = (0, 0, math.radians(18))
        f.location = (x, yf - 0.0075, 0)
    # dark band above the outlet with a small display and touch keys
    band = S.obj("AC_Band", S.rbox((0.300, 0.004, 0.052), (0, yf - 0.0005, H - 0.068), 0.012, 1, 8), M["deck"])
    S.soften(band, 0.001, 2, 30)
    scr = S.obj("AC_Screen", S.rbox((0.060, 0.002, 0.026), (0, yf - 0.0028, H - 0.068), 0.004, 1, 6), M["screen"])
    S.text("AC_Temp", "22", "arialbd.ttf", 0.016, (0.0, yf - 0.0040, H - 0.074), M["lit"], align="CENTER", extrude=0.0001)
    for k, x in enumerate((-0.105, -0.075, 0.075, 0.105)):
        S.obj(f"AC_Key{k}", S.cyl_bm(0.0045, 0.0008, (x, yf - 0.0030, H - 0.068), "Y", 24), M["lit"])
    # intake grille on the +X end
    xe = L / 2
    fr = S.obj("AC_InFrame", CP.board_bm(rr_loop(0.200, 0.190, 0.016, 0, ZB + 0.125), [rr_loop(0.184, 0.174, 0.006, 0, ZB + 0.125)[::-1]],
                                          0.010, 0.0015), M["grille"])
    fr.rotation_euler = (0, 0, math.radians(90))
    fr.location = (xe + 0.004, 0, 0)
    S.obj("AC_InBack", S.box_bm((0.003, 0.188, 0.178), (xe + 0.0012, 0, ZB + 0.125)), M["hole"])
    for i in range(16):
        z = ZB + 0.125 - 0.087 + (i + 0.5) * 0.174 / 16
        sl = S.obj(f"AC_InSlat{i:02d}", S.rbox((0.009, 0.184, 0.0032), (0, 0, 0), 0.0014, 1, 3), M["grille"])
        sl.rotation_euler = (0, math.radians(-25), 0)
        sl.location = (xe + 0.0045, 0, z)


def build_model():
    S.clear_product()
    M = mats()
    case(M)
    louvres(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.70, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
