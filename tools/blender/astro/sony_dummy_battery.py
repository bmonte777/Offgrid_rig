"""ZILR USB-C PD to NP-FZ100 dummy-battery coupler, hero model (item: data/items/astro/sony-dummy-battery.json).

Dummy battery sized as the Sony NP-FZ100 it replaces: 38.7 x 22.7 x 51.7 mm (Sony product page,
sony.ca, NP-FZ100). Built from the ZILR listing photos: black moulded dummy battery with the
contact end (four gold contacts in slots, key ridges), ZILR and rating prints, the cable leaving
through a moulded strain relief, about 1 m of black cable in a loose flat coil, and the USB-C
plug with the overmoulded PD trigger (18 W in, regulated 8.4 V out). Flat-lay at a raised
angle, framed by the layout's bounding box.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/sony_dummy_battery.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "sony-dummy-battery"
BW, BL_, BH = 0.0387, 0.0517, 0.0227    # battery x, y, z (lying flat, contacts toward -Y)
CR = 0.0018                              # cable radius


def usb_c_plug(name, M, length=0.030, body_w=0.0125, body_h=0.0070):
    """USB-C plug with overmould along +X from the origin (cable end at x=0)."""
    parts = []
    bm = S.rbox((length, body_w, body_h), (length / 2 + 0.006, 0, 0), body_h / 2 - 0.0003, 0, 10)
    parts.append(S.soften(S.obj(f"{name}_Body", bm, M["over"]), 0.0006, 2, 30))
    parts.append(S.obj(f"{name}_Relief", S.cyl_bm(CR * 1.6, 0.008, (0.003, 0, 0), "X", 24, r2=CR * 2.6), M["over"]))
    sh = S.obj(f"{name}_Metal", S.rbox((0.0066, 0.0084, 0.0026), (length + 0.006 + 0.0033, 0, 0), 0.0012, 0, 10),
               M["nickel"])
    S.cut(sh, S.rbox((0.004, 0.0078, 0.0020), (length + 0.006 + 0.0066, 0, 0), 0.0009, 0, 10), f"{name}_Metal_cut")
    parts.append(sh)
    parts.append(S.obj(f"{name}_Tongue", S.box_bm((0.004, 0.0066, 0.0007), (length + 0.006 + 0.0045, 0, 0)), M["dark"]))
    parts.append(S.text(f"{name}_Txt", "PD 8.4V", "segoeuib.ttf", 0.0028, (length / 2 + 0.006, 0, body_h / 2 + 0.00002),
                        M["prt"], align="CENTER", facing="+Z", valign="CENTER", extrude=0.00003))
    return parts


def build_model():
    S.clear_product()
    M = S.port_mats("DB")
    M["over"] = MAT.plastic("DB_Over", "#161719", 0.52, 2600, 0.05)
    M["prt"] = MAT.simple("DB_Print", "#dfe2e5", 0.5)
    shell = MAT.plastic("DB_Shell", "#131416", 0.66, 3000, 0.06)
    slot = MAT.simple("DB_Slot", (0.006, 0.006, 0.006, 1), 0.7)
    cable = MAT.rubber("DB_Cable", "#111213", 0.55)
    orange = MAT.simple("DB_PrintOr", "#e3762a", 0.5)

    # dummy battery
    zc = BH / 2
    bm = S.rbox((BW, BL_, BH), (0, 0, zc), 0.0035, 1, 8)
    S.round_edges(bm, 2, 0.0015, 3)
    bat = S.obj("DB_Battery", bm, shell)
    S.soften(bat, 0.0005, 2, 30)
    fy = -BL_ / 2
    # contact end: four slots with gold contacts, two key grooves
    S.obj("DB_Terminal", S.rbox((0.0150, 0.0008, 0.0070), (0.0085, fy - 0.0002, zc + 0.0045), 0.0010, 1, 6), slot)
    for k in range(4):
        x = 0.0034 + k * 0.0034
        S.obj(f"DB_Contact_{k}", S.box_bm((0.0012, 0.0006, 0.0048), (x, fy - 0.00045, zc + 0.0045)), M["gold"])
    for k, x in enumerate((-0.0150, -0.0080)):
        S.obj(f"DB_Key_{k}", S.box_bm((0.0016, 0.0008, BH - 0.008), (x, fy - 0.0003, zc)), slot)
    # top prints
    zt = BH + 0.00002
    S.text("DB_Brand", "ZILR", "segoeuib.ttf", 0.0075, (0, 0.006, zt), M["prt"], align="CENTER", facing="+Z",
           spacing=1.15, extrude=0.00003)
    S.text("DB_Type", "NP-FZ100  DUMMY BATTERY", "segoeuib.ttf", 0.0022, (0, -0.0015, zt), M["prt"], align="CENTER",
           facing="+Z", extrude=0.00003)
    S.text("DB_Rate", "DC 8.4V  3.5A max", "segoeui.ttf", 0.0022, (0, -0.0065, zt), orange, align="CENTER",
           facing="+Z", extrude=0.00003)
    S.plate("DB_Arrow", 0.010, 0.0006, (0, -0.0135, zt), M["prt"], facing="+Z")
    # strain relief on the +X side near the back, cable leaving in +X
    ex, ey = BW / 2, 0.016
    S.obj("DB_Relief", S.cyl_bm(CR * 2.4, 0.007, (ex + 0.0030, ey, CR + 0.0005), "X", 24, r2=CR * 1.5), M["over"])
    # cable: out, into a flat coil, then over the coil to the plug
    cz = CR
    pts = [(ex + 0.006, ey, cz + 0.0005), (ex + 0.020, ey + 0.004, cz)]
    C = (0.078, 0.004)
    coil = S.spiral(C, 0.044, 0.034, 2.0, cz, start_deg=150, pts_per_turn=18, clockwise=True)
    # step each successive point inward on overlap: keep the start on the far ring
    pts += coil
    end = coil[-1]
    pts += [(end[0] + 0.006, end[1] - 0.008, cz + 0.0005), (end[0] + 0.018, end[1] - 0.030, cz + 2.4 * CR),
            (end[0] + 0.030, end[1] - 0.052, cz + 2.4 * CR), (end[0] + 0.040, end[1] - 0.064, cz + 0.0005)]
    S.tube("DB_Cable", pts, CR, cable)
    p0 = pts[-1]
    a = math.atan2(p0[1] - pts[-2][1], p0[0] - pts[-2][0])
    plug = usb_c_plug("DB_Plug", M)
    S.group("DB_PlugGrp", plug, (p0[0], p0[1], 0.0035), (0, 0, a))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.25)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, fill=0.80, elev_deg=30)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
