"""TS-Optics USB dew heater with control for camera lenses, hero model (item: data/items/astro/lens-dew-strap.json).

pick.dimensions_mm is null; the size comes from the pick: the 70-90 mm lens size, shown closed
at about 86 mm across. Band width (30 mm), the inline controller (about 52 x 24 x 14 mm) and the
lead lengths are estimates from the Teleskop-Express photos, no search. Scripted soft good, no
outside assets: black neoprene band with bound edges, hook-and-loop overlap and label patch
(the strap() builder from dew_straps.py), the lead to the inline controller with its heat-level
button and three LEDs, then on to the USB-A plug.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/lens_dew_strap.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
for _p in (BL, BL + "/astro"):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import materials as MAT, shapes as S, studio, dew_straps as DS
for _m in (MAT, S, studio, DS):
    importlib.reload(_m)

ITEM = "lens-dew-strap"
CR = DS.CR


def controller(p, M):
    """Inline controller along +X, cable in at x=0, out at x=L; base on z=0 (local z = centre)."""
    L, W, H = 0.052, 0.024, 0.014
    out = []
    bm = S.rbox((L, W, H), (L / 2, 0, 0), 0.007, 0, 10)
    S.round_edges(bm, 2, 0.004, 4)
    out.append(S.soften(S.obj(f"{p}_Box", bm, M["over"]), 0.0006, 2, 30))
    for k, x in enumerate((-0.002, L + 0.002)):
        out.append(S.obj(f"{p}_Relief{k}", S.cyl_bm(CR * 1.5, 0.008, (x, 0, 0), "X", 24), M["over"]))
    out.append(S.soften(S.obj(f"{p}_Btn", S.cyl_bm(0.0045, 0.0016, (0.018, 0, H / 2 + 0.0004), "Z", 32), M["btn"]),
                        0.0005, 2, 35))
    for k, (c, t) in enumerate((("led_g", "1"), ("led_y", "2"), ("led_r", "3"))):
        x = 0.031 + k * 0.0055
        out.append(S.obj(f"{p}_Led{k}", S.cyl_bm(0.0011, 0.0004, (x, 0.003, H / 2 + 0.0001), "Z", 16), M[c]))
        out.append(S.text(f"{p}_LedT{k}", t, "segoeuib.ttf", 0.0022, (x, -0.0045, H / 2 + 0.00003), M["prt"],
                          align="CENTER", facing="+Z", extrude=0.00003))
    out.append(S.text(f"{p}_Brand", "TS-OPTICS", "segoeuib.ttf", 0.0025, (0.008, -0.0075, H / 2 + 0.00003), M["prt"],
                      facing="+Z", extrude=0.00003, spacing=1.1))
    return out


def usb_a_plug(p, M):
    """USB-A plug along +X, cable end at x=0."""
    out = [S.obj(f"{p}_Relief", S.cyl_bm(CR * 1.3, 0.008, (0.0, 0, 0), "X", 24, r2=CR * 2.2), M["over"])]
    bm = S.rbox((0.022, 0.016, 0.0080), (0.015, 0, 0), 0.003, 0, 8)
    out.append(S.soften(S.obj(f"{p}_Body", bm, M["over"]), 0.0006, 2, 30))
    sh = S.obj(f"{p}_Shell", S.box_bm((0.012, 0.0120, 0.0045), (0.032, 0, 0)), M["chrome"])
    S.cut(sh, S.box_bm((0.012, 0.0114, 0.0039), (0.034, 0, 0)), f"{p}_Shell_cut")
    out += [sh, S.obj(f"{p}_Tongue", S.box_bm((0.010, 0.0108, 0.0016), (0.033, 0, -0.0008)), M["usb_blue"])]
    out.append(S.text(f"{p}_Sym", "USB", "segoeuib.ttf", 0.0028, (0.015, 0, 0.0040 + 0.00003), M["prt"],
                      align="CENTER", facing="+Z", valign="CENTER", extrude=0.00003))
    return out


def build_model():
    S.clear_product()
    M = DS.strap_mats("LD")
    M.update({"btn": MAT.rubber("LD_Btn", "#2a2b2d", 0.7),
              "led_g": MAT.emissive("LD_LedG", "#3dff6e", 5), "led_y": MAT.emissive("LD_LedY", "#ffc23a", 1.2),
              "led_r": MAT.emissive("LD_LedR", "#ff3b30", 1.2)})
    exit_pt, exit_deg = DS.strap("LD", M, 0.086, 0.030, 0.0035, label=("TS", "OPTICS", "USB HEATER"),
                                 exit_deg=-10, label_deg=-105)
    # lead: strap -> controller (front right) -> USB plug (front left)
    cx0, cy0 = 0.050, -0.085       # controller cable-in end
    ca = math.radians(200)
    path1 = [(0.085, -0.035), (0.095, -0.068), (0.078, -0.088), (cx0 + 0.012, cy0 + 0.004), (cx0, cy0)]
    a = math.radians(exit_deg)
    pts = [exit_pt, (exit_pt[0] + math.cos(a) * 0.010, exit_pt[1] + math.sin(a) * 0.010, exit_pt[2] - 0.002),
           (exit_pt[0] + math.cos(a) * 0.022, exit_pt[1] + math.sin(a) * 0.022, CR + 0.001)]
    pts += [(x, y, CR) for x, y in path1]
    S.tube("LD_Cable1", pts, CR, M["cable"], res=6, bevel_res=4)
    S.group("LD_CtrlGrp", controller("LD_Ctrl", M), (cx0 - 0.004, cy0 + 0.0, 0.007), (0, 0, ca))
    ux, uy = math.cos(ca), math.sin(ca)
    c1 = (cx0 - 0.004 + ux * 0.058, cy0 + uy * 0.058)
    path2 = [c1, (c1[0] + ux * 0.020, c1[1] + uy * 0.020), (c1[0] - 0.040, c1[1] - 0.030), (c1[0] - 0.050, c1[1] - 0.060),
             (c1[0] - 0.030, c1[1] - 0.085), (c1[0] + 0.005, c1[1] - 0.090)]
    S.tube("LD_Cable2", [(x, y, CR) for x, y in path2], CR, M["cable"], res=6, bevel_res=4)
    e, f = path2[-1], path2[-2]
    S.group("LD_UsbGrp", usb_a_plug("LD_Usb", M), (e[0], e[1], 0.0040), (0, 0, math.atan2(e[1] - f[1], e[0] - f[0])))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
