"""Pocket travel router for the private field network, hero model (item: data/items/astro/field-router.json).

No model is picked (pick: "GL.iNet-class travel router"), so this is an unbranded router of that
class, sized after the GL.iNet GL-MT3000 Beryl AX: 120 x 83 x 34 mm, 196 g (GL.iNet spec page,
gl-inet.com/products/gl-mt3000). Dark-grey moulded case with well-rounded edges, a field of
vent holes in the top, status LED and Wi-Fi mark; on the rear end a USB-C power input, a USB-A
port and two RJ45 (WAN / LAN); mode slider and reset on the side; rubber feet.
Shared parts: shapes port helpers.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/field_router.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "field-router"
W, L, H = 0.083, 0.120, 0.034
ZB = 0.002


def build_model():
    S.clear_product()
    M = S.port_mats("RT")
    case = MAT.plastic("RT_Case", "#3a3d41", 0.46, 2400, 0.06)
    inner = MAT.simple("RT_Inner", (0.01, 0.01, 0.011, 1), 0.7)
    prt = MAT.simple("RT_Print", "#d8dbde", 0.5)
    rubber = MAT.rubber("RT_Rubber", "#141516", 0.85)
    led = MAT.emissive("RT_Led", "#f2f6ff", 5)
    btn = MAT.plastic("RT_Btn", "#1b1c1e", 0.45, 2400, 0.03)

    zc = ZB + H / 2
    bm = S.rbox((W, L, H), (0, 0, zc), 0.012, 2, 12)
    S.round_edges(bm, 0, 0.006, 6, pick=lambda e: e.verts[0].co.z > ZB + H - 1e-4)
    S.round_edges(bm, 1, 0.006, 6, pick=lambda e: e.verts[0].co.z > ZB + H - 1e-4)
    S.round_edges(bm, 0, 0.003, 3, pick=lambda e: e.verts[0].co.z < ZB + 1e-4)
    S.round_edges(bm, 1, 0.003, 3, pick=lambda e: e.verts[0].co.z < ZB + 1e-4)
    body = S.obj("RT_Body", bm, case)
    S.soften(body, 0.0006, 2, 30)
    # top vent field
    zt = ZB + H
    vents = []
    nx, ny, p = 15, 11, 0.0034
    for i in range(nx):
        for j in range(ny):
            x = (i - (nx - 1) / 2) * p
            y = 0.012 + (j - (ny - 1) / 2) * p + (p / 2 if i % 2 else 0)
            vents.append(S.cyl_bm(0.0010, 0.006, (x, y, zt), "Z", 12))
    S.cut(body, S.merge_bm(vents), "RT_Vents_cut")
    S.obj("RT_VentFloor", S.box_bm((nx * p, (ny + 1) * p, 0.0004), (0, 0.012, zt - 0.0028)), inner)
    # rear (-Y) ports
    fy = -L / 2
    zp = ZB + 0.013
    holes = [S.box_bm((0.0164, 0.01, 0.0140), (x, fy, zp)) for x in (0.012, 0.030)]
    holes += [S.box_bm((0.0094, 0.01, 0.0038), (-0.030, fy, zp)), S.box_bm((0.0129, 0.01, 0.0054), (-0.012, fy, zp))]
    S.cut(body, S.merge_bm(holes), "RT_Io_cut")
    S.rj45("RT_WAN", 0.012, fy, zp, M)
    S.rj45("RT_LAN", 0.030, fy, zp, M)
    S.usb_c("RT_UC", -0.030, fy, zp, M)
    S.usb_a("RT_UA", -0.012, fy, zp, M)
    for k, (t, x) in enumerate((("5V 3A", -0.030), ("USB", -0.012), ("WAN", 0.012), ("LAN", 0.030))):
        S.text(f"RT_Leg{k}", t, "segoeuib.ttf", 0.0022, (x, fy - 0.0001, zp + 0.0100), prt, align="CENTER")
    # status LED + Wi-Fi mark on the top front
    S.obj("RT_Led", S.rbox((0.006, 0.0016, 0.0004), (0, -0.040, zt), 0.0008, 2, 6), led)
    S.text("RT_Mark", "Wi-Fi 6", "segoeuib.ttf", 0.0042, (0, -0.0475, zt - 0.00005), prt, align="CENTER",
           facing="+Z")
    # side (+X): mode slider and reset hole
    sx = W / 2
    S.obj("RT_SlideSlot", S.rbox((0.0012, 0.012, 0.0036), (sx - 0.0003, -0.020, zc), 0.0012, 0, 6), inner)
    S.soften(S.obj("RT_Slider", S.box_bm((0.0016, 0.0045, 0.0026), (sx + 0.0002, -0.023, zc)), btn), 0.0004, 2, 35)
    S.obj("RT_Reset", S.cyl_bm(0.0010, 0.0006, (sx - 0.0001, -0.004, zc), "X", 16), inner)
    for sxx in (-1, 1):
        for sy in (-1, 1):
            S.obj(f"RT_Foot_{sxx}{sy}", S.cyl_bm(0.005, ZB, (sxx * (W / 2 - 0.014), sy * (L / 2 - 0.016), ZB / 2), "Z", 24),
                  rubber)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.2)
    build_model()
    studio.frame_camera((W, L, H + ZB))
    studio.fit_frame(0.70, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
