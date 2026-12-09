"""iStorage diskAshur M2 1 TB hardware-encrypted SSD, hero model (item: data/items/comms/encrypted-ssd.json).

111 x 45 x 12 mm (pick.dimensions_mm). Built from the iStorage product photos: slim black
anodised aluminium body with rounded corners, black polymer bumpers on both ends (IP68),
epoxy-coated keypad of twelve keys (0-9, shift, key) with the red / green / blue status LEDs,
iStorage and diskAshur M2 prints; USB-C port in the right-hand bumper.
Shared parts: shapes.usb_c.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/encrypted_ssd.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "encrypted-ssd"
L, W, H = 0.111, 0.045, 0.012
BUMP = 0.010           # end bumper length


def build_model():
    S.clear_product()
    M = S.port_mats("DA")
    alu = MAT.anodised("DA_Alu", "#202225", 0.44, 0.06)
    bump = MAT.rubber("DA_Bumper", "#141516", 0.7)
    key = MAT.plastic("DA_Key", "#2b2d30", 0.32, 2400, 0.02)
    prt = MAT.simple("DA_Print", "#e8eaec", 0.5)
    grey = MAT.simple("DA_PrintGrey", "#8d9196", 0.5)
    leds = [MAT.emissive(f"DA_Led{c}", h, 5) for c, h in (("R", "#ff3b30"), ("G", "#38ff6a"), ("B", "#3a8bff"))]
    pocket = MAT.simple("DA_Pocket", (0.008, 0.008, 0.009, 1), 0.6)

    zc = H / 2
    bm = S.rbox((L - 2 * BUMP + 0.002, W - 0.002, H - 0.0016), (0, 0, zc), 0.006, 2, 10)
    S.round_edges(bm, 0, 0.0018, 3)
    body = S.obj("DA_Body", bm, alu)
    S.soften(body, 0.0004, 2, 30)
    for k, sx in enumerate((-1, 1)):
        x0 = sx * (L / 2 - BUMP / 2)
        bm = S.rbox((BUMP, W, H), (x0, 0, zc), 0.0075, 2, 10)
        S.round_edges(bm, 1, 0.0035, 4, pick=lambda e, sx=sx: e.verts[0].co.x * sx > L / 2 - 1e-4)
        S.round_edges(bm, 0, 0.0025, 3)
        b = S.obj(f"DA_Bumper_{k}", bm, bump)
        S.soften(b, 0.0005, 2, 30)
        if sx > 0:
            S.cut(b, S.box_bm((0.012, 0.0094, 0.0038), (L / 2, 0, zc)), "DA_Usb_cut")
    S.group("DA_UsbGrp", S.usb_c("DA_UC", 0, 0, 0, M), (L / 2 + 0.0002, 0, zc), (0, 0, math.radians(90)))
    # keypad: 4 rows x 3 keys on the right half of the top
    zt = H - 0.0008
    S.obj("DA_KeyPocket", S.rbox((0.034, 0.039, 0.0003), (0.020, 0, zt - 0.0001), 0.003, 2, 6), pocket)
    labels = [["1", "2", "3"], ["4", "5", "6"], ["7", "8", "9"], ["\u21e7", "0", "\u26bf"]]
    for r in range(4):
        for c in range(3):
            x = 0.0085 + r * 0.0080
            y = (c - 1) * 0.0115
            kb = S.rbox((0.0066, 0.0098, 0.0012), (x, y, zt + 0.0004), 0.0016, 2, 6)
            S.soften(S.obj(f"DA_Key_{r}{c}", kb, key), 0.0005, 2, 30)
            S.text(f"DA_KeyTxt_{r}{c}", labels[r][c], "segoeuib.ttf", 0.0040, (x + 0.0014, y, zt + 0.00102), prt,
                   align="CENTER", facing=(0, 0, math.radians(90)), extrude=0.00003, valign="CENTER")
    for k, m in enumerate(leds):
        S.obj(f"DA_Led_{k}", S.cyl_bm(0.0011, 0.0003, (0.0425, (k - 1) * 0.006, zt + 0.00005), "Z", 16), m)
    # prints on the left half
    S.text("DA_Brand", "iStorage", "segoeuib.ttf", 0.0062, (-0.036, 0.004, zt + 0.00005), prt, facing="+Z",
           extrude=0.00003)
    S.text("DA_Model", "diskAshur", "segoeuil.ttf", 0.0050, (-0.036, -0.0065, zt + 0.00005), prt, facing="+Z",
           extrude=0.00003)
    S.text("DA_Model2", "M\u00b2", "segoeuib.ttf", 0.0050, (-0.0085, -0.0065, zt + 0.00005), grey, facing="+Z",
           extrude=0.00003)
    S.text("DA_Cap", "1TB", "segoeuib.ttf", 0.0030, (-0.036, -0.0135, zt + 0.00005), grey, facing="+Z",
           extrude=0.00003)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.2)
    build_model()
    studio.frame_camera((L, W, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
