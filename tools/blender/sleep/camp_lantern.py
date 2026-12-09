"""Fenix CL28R rechargeable lantern hero model (item: data/items/sleep/camp-lantern.json).

Size: 100 x 97 x 41 mm (H x W x D) and 376 g, from the Fenix CL28R user manual (one WebSearch,
2026-12-09; pick.dimensions_mm was null). Built from the maker's product photos, simplified: a
rounded-square body with a black front shell and a grey rubber back and bumper, the large round
frosted flood diffuser with its satin trim ring, the small spot window above it, the power and
red-light buttons on top, the fold-flat stainless hanging hook, the rubber cover over the USB-C
charge and power-bank ports on the side, and the FENIX print. Shown standing upright.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/camp_lantern.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, lights as L
for _m in (MAT, S, studio, L):
    importlib.reload(_m)

ITEM = "camp-lantern"
W, D, H = 0.097, 0.041, 0.100
YF = -D / 2


def build_model():
    S.clear_product()
    M = L.mats("CL28")
    M["grey"] = MAT.rubber("CL28_Grey", "#3a3c3e", 0.78)
    M["frost"] = MAT.plastic("CL28_Frost", "#efefec", 0.38, 2600, 0.03)
    M["red"] = MAT.plastic("CL28_RedBtn", "#8a1410", 0.5, 2000, 0.03)
    p = []
    # rubber back half with the bumper lip, black front shell
    back = S.obj("CL28_Back", S.rbox((W, 0.024, H), (0, 0.0085, H / 2), 0.019, axis=1, segs=10), M["grey"])
    S.soften(back, 0.004, 4)
    p.append(back)
    front = S.obj("CL28_Front", S.rbox((W - 0.004, 0.019, H - 0.004), (0, YF + 0.0105, H / 2), 0.017, axis=1,
                                       segs=10), M["cast"])
    S.soften(front, 0.0035, 4)
    p.append(front)
    # flood diffuser: domed frosted disc with satin trim ring
    zc = 0.050
    trim = S.obj("CL28_Trim", L.ring_bm([(0.0315, 0), (0.0350, 0), (0.0350, 0.0015), (0.0334, 0.0026),
                                          (0.0315, 0.0026)], segs=128), M["satin"])
    dome = S.obj("CL28_Diffuser", S.lathe_bm([(0, 0), (0.0316, 0), (0.0316, 0.0016), (0.026, 0.0040),
                                               (0.015, 0.0052), (0, 0.0055)], segs=128), M["frost"])
    for o in (trim, dome):
        o.rotation_euler = (math.radians(90), 0, 0)
        o.location = (0, YF + 0.0005, zc)
        p.append(o)
    # spot window above the diffuser
    spot = S.obj("CL28_Spot", S.rbox((0.026, 0.002, 0.0075), (0, YF - 0.0003, 0.0885), 0.0035, axis=1), M["dark"])
    p.append(spot)
    p += [S.obj("CL28_SpotLens", S.rbox((0.023, 0.0012, 0.005), (0, YF - 0.0012, 0.0885), 0.0024, axis=1),
                M["lens"])]
    p.append(S.text("CL28_Brand", "FENIX", "ariblk.ttf", 0.0052, (0, YF - 0.0002, 0.0062), M["print"],
                    align="CENTER", spacing=1.15, extrude=0.00005))
    # top buttons: power (black rubber) and red light
    for nm, x, mat in (("CL28_BtnPower", -0.012, M["rub"]), ("CL28_BtnRed", 0.004, M["red"])):
        p.append(S.obj(nm, S.lathe_bm([(0, 0), (0.0052, 0), (0.0052, 0.0012), (0.0040, 0.0022), (0, 0.0024)],
                                      (x, -0.004, H - 0.0006), 40), mat))
    # fold-flat hanging hook lying in a recess on top, hinge at the back
    p.append(S.obj("CL28_HookSeat", S.rbox((0.050, 0.010, 0.0016), (0, 0.009, H - 0.0002), 0.004, axis=2),
                   M["dark"]))
    hk = [(-0.020, 0.012, H + 0.0018), (-0.020, 0.003, H + 0.0018), (-0.012, -0.006, H + 0.0018),
          (0.012, -0.006, H + 0.0018), (0.020, 0.003, H + 0.0018), (0.020, 0.012, H + 0.0018)]
    p.append(S.tube("CL28_Hook", hk, 0.0016, M["steel"]))
    for x in (-0.020, 0.020):
        p.append(S.obj(f"CL28_Hinge{x}", S.cyl_bm(0.0028, 0.006, (x, 0.0135, H + 0.0012), "X", 24), M["cast"]))
    # rubber port cover on the right side (+X)
    cov = S.obj("CL28_PortCover", S.rbox((0.003, 0.014, 0.034), (W / 2 + 0.0004, 0.004, 0.050), 0.0025, axis=0),
                M["grey"])
    S.soften(cov, 0.0008, 2)
    p.append(cov)
    for k in range(3):
        p.append(S.obj(f"CL28_Grip{k}", S.rbox((0.0012, 0.009, 0.0016), (W / 2 + 0.0021, 0.004, 0.0435 + k * 0.0065),
                                               0.0006, axis=0), M["grey"]))
    # small feet
    for x in (-0.030, 0.030):
        p.append(S.obj(f"CL28_Foot{x}", S.rbox((0.016, 0.026, 0.0016), (x, 0.002, 0.0006), 0.003, axis=2), M["rub"]))
    root = S.group("CL28", p, rot=(0, 0, math.radians(-12)))
    L.drop_to_floor(root)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.60, 0.78)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
