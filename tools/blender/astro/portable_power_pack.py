"""EcoFlow River 3 portable power station, hero model (item: data/items/astro/portable-power-pack.json).

254 x 211 x 112 mm (pick.dimensions_mm), shown standing with the 254 x 211 port face toward the
camera and 112 mm deep. Built from the EcoFlow product photos: grey textured shell with softly
rounded edges, carry-grip slot moulded through the top, dark front panel with the display
(battery percentage and watts), power, AC and USB buttons, two EU (Schuko) AC outlets,
two USB-A and one USB-C port, the ECOFLOW wordmark, and the DC input / car-charge ports on the
right side.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/portable_power_pack.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, victron as V
for _m in (MAT, S, studio, V):
    importlib.reload(_m)

ITEM = "portable-power-pack"
W, H, D = 0.254, 0.211, 0.112


def usb_c(prefix, x, y, z, M):
    sw, sh = 0.0090, 0.0034
    sh_ = S.obj(f"{prefix}_Shell", S.rbox((sw, 0.005, sh), (x, y + 0.002, z), sh / 2 - 0.00001, 1, 10), M["nickel"])
    S.cut(sh_, S.rbox((sw - 0.0006, 0.01, sh - 0.0006), (x, y, z), sh / 2 - 0.0003, 1, 10), f"{prefix}_In_cut")
    S.obj(f"{prefix}_Back", S.box_bm((sw, 0.0004, sh), (x, y + 0.004, z)), M["hole"])
    S.obj(f"{prefix}_Tongue", S.box_bm((0.0066, 0.003, 0.0007), (x, y + 0.0025, z)), M["dark"])


def usb_a(prefix, x, y, z, M):
    sh_ = S.obj(f"{prefix}_Shell", S.box_bm((0.0125, 0.006, 0.0050), (x, y + 0.0025, z)), M["nickel"])
    S.cut(sh_, S.box_bm((0.0119, 0.01, 0.0044), (x, y, z)), f"{prefix}_In_cut")
    S.obj(f"{prefix}_Back", S.box_bm((0.0125, 0.0004, 0.005), (x, y + 0.005, z)), M["hole"])
    S.obj(f"{prefix}_Tongue", S.box_bm((0.0110, 0.004, 0.0018), (x, y + 0.003, z + 0.0008)), M["usb_blue"])


def schuko(prefix, x, y, z, M):
    """Recessed round EU outlet: dark cup, two pin holes, earth clips top and bottom."""
    cup = S.obj(f"{prefix}_Rim", S.cyl_bm(0.0215, 0.003, (x, y - 0.0005, z), "Y", 64), M["panel"])
    S.cut(cup, S.cyl_bm(0.0190, 0.02, (x, y, z), "Y", 64), f"{prefix}_RimIn_cut")
    S.soften(cup, 0.001, 2, 35)
    S.obj(f"{prefix}_Floor", S.cyl_bm(0.0190, 0.001, (x, y + 0.012, z), "Y", 64), M["outlet"])
    wall = S.obj(f"{prefix}_Wall", S.cyl_bm(0.0192, 0.012, (x, y + 0.006, z), "Y", 64), M["outlet"])
    S.cut(wall, S.cyl_bm(0.0188, 0.03, (x, y + 0.006, z), "Y", 64), f"{prefix}_WallIn_cut")
    for sx in (-1, 1):
        S.obj(f"{prefix}_Pin_{sx}", S.cyl_bm(0.0025, 0.0006, (x + sx * 0.0095, y + 0.0114, z), "Y", 24), M["hole"])
    for sz in (-1, 1):
        S.obj(f"{prefix}_Earth_{sz}", S.box_bm((0.006, 0.010, 0.0012), (x, y + 0.007, z + sz * 0.0180)), M["nickel"])


def build_model():
    S.clear_product()
    M = {
        "shell": MAT.plastic("RV_Shell", "#6f7377", 0.48, 1800, 0.10),
        "panel": MAT.plastic("RV_Panel", "#202225", 0.40, 2600, 0.05),
        "dark": MAT.plastic("RV_Dark", "#141517", 0.4, 2600, 0.04),
        "outlet": MAT.plastic("RV_Outlet", "#2a2c2f", 0.45, 2600, 0.04),
        "glass": MAT.simple("RV_Glass", "#050607", 0.18, coat=0.25),
        "lcd": MAT.emissive("RV_Lcd", "#f2f6ff", 3.0),
        "lcd_g": MAT.emissive("RV_LcdGreen", "#5cff9a", 3.0),
        "nickel": MAT.metal("RV_Nickel", "#c3c5c7", 0.25),
        "hole": MAT.simple("RV_Hole", (0.003, 0.003, 0.003, 1), 0.7),
        "usb_blue": MAT.plastic("RV_UsbBlue", "#1f5fb4", 0.4, 2400, 0.03),
        "print": MAT.simple("RV_Print", "#e9ebed", 0.5),
        "rubber": MAT.rubber("RV_Rubber", "#191a1b", 0.8),
        "ring": MAT.emissive("RV_Ring", "#e8f0ff", 2.0),
    }
    # shell: rounded box with a carry slot through the top
    bm = S.rbox((W, D, H), (0, 0, H / 2), 0.018, 1, 10)
    S.round_edges(bm, 0, 0.012, 6)
    shell = S.obj("RV_Shell", bm, M["shell"])
    S.cut(shell, S.rbox((0.130, 0.030, 0.060), (0, 0.022, H), 0.012, 1, 10), "RV_Grip_cut")
    S.soften(shell, 0.002, 3, 30)
    S.obj("RV_GripFloor", S.rbox((0.128, 0.028, 0.002), (0, 0.022, H - 0.030), 0.011, 1, 10), M["dark"])
    # dark front panel
    fy = -D / 2
    pw, ph = W - 0.030, H - 0.040
    pz = 0.020 + ph / 2
    S.soften(S.obj("RV_Panel", S.rbox((pw, 0.004, ph), (0, fy - 0.0005, pz), 0.012, 1, 10), M["panel"]), 0.0012, 3, 35)
    y = fy - 0.0025
    # display upper left
    S.obj("RV_Display", S.rbox((0.078, 0.0012, 0.046), (-0.060, y - 0.0003, 0.150), 0.004, 1, 6), M["glass"])
    S.text("RV_Pct", "87%", "segoeuib.ttf", 0.020, (-0.094, y - 0.0012, 0.146), M["lcd"])
    S.text("RV_Watts", "IN 0W   OUT 42W", "segoeuib.ttf", 0.0050, (-0.094, y - 0.0012, 0.134), M["lcd"])
    S.obj("RV_Bar", S.box_bm((0.040, 0.0004, 0.0022), (-0.074, y - 0.0012, 0.1305)), M["lcd_g"])
    # wordmark upper right
    S.text("RV_Logo", "ECOFLOW", "bahnschrift.ttf", 0.0130, (0.098, y - 0.0003, 0.163), M["print"], align="RIGHT",
           spacing=1.2)
    S.text("RV_Model", "RIVER 3", "bahnschrift.ttf", 0.0085, (0.098, y - 0.0003, 0.148), M["print"], align="RIGHT",
           spacing=1.2)
    # buttons: main power (lit ring), AC, USB
    for k, (bx, bz, r, lab) in enumerate(((0.020, 0.150, 0.0080, ""), (0.020, 0.062, 0.0055, "AC"),
                                          (-0.098, 0.062, 0.0055, "USB"))):
        S.soften(S.obj(f"RV_Btn_{k}", S.cyl_bm(r, 0.003, (bx, y - 0.0010, bz), "Y", 40), M["dark"]), 0.0009, 2, 35)
        ring = S.obj(f"RV_BtnRing_{k}", S.cyl_bm(r * 0.62, 0.0003, (bx, y - 0.0027, bz), "Y", 40),
                     M["ring"] if k == 0 else M["print"])
        S.cut(ring, S.cyl_bm(r * 0.50, 0.002, (bx, y - 0.0027, bz), "Y", 40), f"RV_BtnRingIn_{k}_cut")
        if lab:
            S.text(f"RV_BtnTxt_{k}", lab, "segoeuib.ttf", 0.0045, (bx, y - 0.0003, bz - 0.0125), M["print"], align="CENTER")
    # two Schuko outlets lower right
    for k, x in enumerate((0.052, 0.098)):
        schuko(f"RV_AC_{k}", x - 0.004, y, 0.062, M)
    # USB ports lower left
    usb_a("RV_UA0", -0.072, y, 0.071, M)
    usb_a("RV_UA1", -0.072, y, 0.052, M)
    usb_c("RV_UC0", -0.046, y, 0.071, M)
    S.text("RV_UsbTxt", "100W", "segoeuib.ttf", 0.0040, (-0.046, y - 0.0003, 0.060), M["print"], align="CENTER")
    # side input ports (right end)
    ex = W / 2
    for k, z in enumerate((0.120, 0.090)):
        S.soften(S.obj(f"RV_Side_{k}", S.rbox((0.003, 0.022, 0.018), (ex + 0.0005, -0.010, z), 0.004, 0, 6),
                       M["panel"]), 0.0008, 2, 35)
        S.obj(f"RV_SideIn_{k}", S.cyl_bm(0.0045, 0.0006, (ex + 0.0022, -0.010, z), "X", 24), M["hole"])
    # feet
    for sx in (-1, 1):
        for sy in (-1, 1):
            S.obj(f"RV_Foot_{sx}{sy}", S.cyl_bm(0.008, 0.002, (sx * 0.095, sy * 0.035, 0.001), "Z", 24), M["rubber"])


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    studio.frame_camera((W, D, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
