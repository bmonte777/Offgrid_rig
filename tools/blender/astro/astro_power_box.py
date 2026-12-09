"""Pegasus Astro Ultimate Powerbox v3, hero model (item: data/items/astro/astro-power-box.json).

127.3 x 116 x 30 mm (pick.dimensions_mm). Built from the Pegasus Astro product photos: black
anodised aluminium case with rounded vertical corners, printed top with the wordmark, model and
port legends, status LED; XT60 12 V input, six USB 3.1 and two USB-C on the front; six switched
and two adjustable 5.5 x 2.1 mm DC outputs and three RCA dew-heater outputs on the right end;
rubber feet.
Shared parts: shapes port helpers (usb_a, usb_c, dc_barrel, rca, xt60_socket).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/astro_power_box.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "astro-power-box"
L, W, H = 0.1273, 0.116, 0.030
ZB = 0.003           # feet


def build_model():
    S.clear_product()
    M = S.port_mats("PB")
    body_m = MAT.anodised("PB_Body", "#1d1e20", 0.42, 0.06)
    prt = MAT.simple("PB_Print", "#e6e8ea", 0.5)
    red = MAT.simple("PB_PrintRed", "#d2302c", 0.45)
    rubber = MAT.rubber("PB_Rubber", "#151617", 0.85)
    led = MAT.emissive("PB_Led", "#3aa8ff", 8)
    ring_r = MAT.plastic("PB_RcaRing", "#1a1b1d", 0.4, 2400, 0.03)

    zc = ZB + H / 2
    bm = S.rbox((L, W, H), (0, 0, zc), 0.006, 2, 8)
    body = S.obj("PB_Case", bm, body_m)
    fy = -W / 2
    # front: XT60 in, six USB-A, two USB-C
    zf = zc
    holes = [S.box_bm((0.0162, 0.01, 0.0085), (-0.050, fy + 0.002, zf))]
    xs_a = [-0.030 + k * 0.0145 for k in range(6)]
    holes += [S.box_bm((0.0127, 0.01, 0.0052), (x, fy + 0.002, zf)) for x in xs_a]
    xs_c = (0.0560, 0.0560)
    holes += [S.box_bm((0.0092, 0.01, 0.0036), (0.0555, fy + 0.002, zf + dz)) for dz in (0.0045, -0.0045)]
    # right end (+X): rows of DC and RCA, built in the local -Y frame then mapped (x_local -> world y)
    ex = L / 2
    ys_dc = [-0.046 + k * 0.0118 for k in range(8)]
    ys_rca = (0.0290, 0.0420)
    for y in ys_dc:
        holes.append(S.cyl_bm(0.0046, 0.01, (ex - 0.002, y, zc), "X", 32))
    S.cut(body, S.merge_bm(holes), "PB_Ports_cut")
    S.soften(body, 0.0008, 2, 35)

    S.xt60_socket("PB_XT", -0.050, fy, zf, M, M["yellow"])
    for k, x in enumerate(xs_a):
        S.usb_a(f"PB_UA{k}", x, fy, zf, M)
    for k, dz in enumerate((0.0045, -0.0045)):
        S.usb_c(f"PB_UC{k}", 0.0555, fy, zf + dz, M)
    side = []
    for k, y in enumerate(ys_dc):
        side += S.dc_barrel(f"PB_DC{k}", y, 0, zc, M)
    # three RCA dew outputs stacked as a row above/beside: two pairs high, one low
    for k, (y, z) in enumerate(((0.0300, zc + 0.006), (0.0430, zc + 0.006), (0.0365, zc - 0.007))):
        side += S.rca(f"PB_RCA{k}", y, 0, z, M, ring=ring_r)
    S.group("PB_SideGrp", side, (ex, 0, 0), (0, 0, math.radians(90)))

    # top prints (text faces +Z, reads along +X)
    zt = ZB + H + 0.0001
    S.text("PB_Logo", "PEGASUS", "segoeuib.ttf", 0.0105, (-0.052, 0.020, zt), prt, spacing=1.12, facing="+Z")
    S.text("PB_Logo2", "ASTRO", "segoeuil.ttf", 0.0105, (0.010, 0.020, zt), red, spacing=1.12, facing="+Z")
    S.text("PB_Model", "ULTIMATE POWERBOX  v3", "bahnschrift.ttf", 0.0062, (-0.052, 0.006, zt), prt,
           spacing=1.18, facing="+Z")
    S.plate("PB_Rule", 0.104, 0.0006, (0, -0.002, zt), prt, facing="+Z")
    for k, (t, x) in enumerate((("12V IN", -0.050), ("USB 3.1", -0.0128), ("USB-C", 0.0555))):
        S.text(f"PB_Leg{k}", t, "segoeuib.ttf", 0.0034, (x, fy + 0.0045, zt), prt, align="CENTER", facing="+Z")
    S.text("PB_LegR", "12V OUT 1-6   ADJ   DEW", "segoeuib.ttf", 0.0030, (ex - 0.0045, -0.046, zt), prt,
           facing=(0, 0, math.radians(90)))
    S.obj("PB_LedLens", S.cyl_bm(0.0018, 0.0006, (0.050, 0.026, zt), "Z", 24), led)
    S.text("PB_LedTxt", "PWR", "segoeuib.ttf", 0.0028, (0.044, 0.025, zt), prt, align="RIGHT", facing="+Z")
    for sx in (-1, 1):
        for sy in (-1, 1):
            S.soften(S.obj(f"PB_Foot_{sx}{sy}", S.cyl_bm(0.006, ZB, (sx * (L / 2 - 0.012), sy * (W / 2 - 0.012), ZB / 2),
                                                     "Z", 32), rubber), 0.0008, 2, 35)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.2)
    build_model()
    studio.frame_camera((L, W, H + ZB))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
