"""Sea-Fire AVD 1 L portable extinguisher (aqueous vermiculite dispersion, for lithium battery fires),
hero model (item: data/items/comms/avd-extinguisher.json).

Size: ESTIMATE, about 82 mm diameter x 300 mm high. pick.dimensions_mm is null and no bare size is
published; the Sea-Fire AVD sales sheet gives the packed 1 L unit as 102 x 104 x 360 mm, so the
canister was sized to sit inside that box.
Built from the AVD product photos: red stored-pressure canister with a domed shoulder, white label
with the maker name, a large AVD mark, 1 L, an A fire-class box and a battery pictogram, black
moulded squeeze head with carry handle and lever, yellow safety pin, short black nozzle, small
pressure gauge. The label is simplified; the fine print is drawn as grey lines.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/avd_extinguisher.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "avd-extinguisher"
R = 0.041
A0 = 30.0


def wtext(name, body, font, size, z, mat, x=0.0, spacing=1.0, out=0.0007):
    t = S.text(name, body, font, size, (x, -R - out, z), mat, align="CENTER", spacing=spacing)
    return S.wrap_cyl(t, R, 0, 0, A0)


def wplate(name, w, h, x, z, mat, out=0.0005):
    return S.wrap_cyl(S.plate(name, w, h, (x, -R - out, z), mat, thick=0.0004), R, 0, 0, A0)


def build_model():
    S.clear_product()
    M = {
        "red": MAT.powder_coat("AV_Red", "#760c07", 0.40, 0.25),
        "label": MAT.plastic("AV_Label", "#eeede8", 0.42, 3000, 0.02),
        "navy": MAT.simple("AV_Navy", "#14284f", 0.5),
        "lred": MAT.simple("AV_LRed", "#8e0f09", 0.5),
        "ink": MAT.simple("AV_Ink", "#141414", 0.5),
        "grey": MAT.simple("AV_Grey", "#7a7a7a", 0.5),
        "zinc": MAT.metal("AV_Zinc", "#b9bcc0", 0.3),
        "black": MAT.plastic("AV_Black", "#0d0d0e", 0.7, 2600, 0.06),
        "rub": MAT.rubber("AV_Rub", "#1a1b1c", 0.7),
        "yellow": MAT.plastic("AV_Yellow", "#d49c00", 0.5, 2400, 0.03),
        "dial": MAT.simple("AV_Dial", "#f1f1ee", 0.45),
        "green": MAT.simple("AV_Green", "#1f8a3a", 0.5),
        "lens": MAT.clear_plastic("AV_Lens", "#f4f6f7", 0.05),
    }
    prof = [(0, 0.001), (0.034, 0.001), (0.039, 0.003), (0.0408, 0.007), (0.041, 0.013), (0.041, 0.212),
            (0.0398, 0.224), (0.036, 0.236), (0.029, 0.246), (0.020, 0.252), (0.016, 0.254), (0, 0.254)]
    S.obj("AV_Body", S.lathe_bm(prof, segs=96), M["red"])
    # label and print
    S.obj("AV_Label", S.cyl_bm(R + 0.0003, 0.148, (0, 0, 0.122), "Z", 96), M["label"])
    wtext("AV_Brand", "SEA-FIRE", "ariblk.ttf", 0.0088, 0.181, M["navy"], spacing=1.05)
    wtext("AV_AVD", "AVD", "ariblk.ttf", 0.0240, 0.150, M["lred"], spacing=1.02)
    wtext("AV_Kind", "LITHIUM-ION FIRE EXTINGUISHER", "arialbd.ttf", 0.0033, 0.143, M["ink"])
    wtext("AV_Size", "1 L", "arialbd.ttf", 0.0100, 0.126, M["ink"])
    # A class box and battery pictogram
    wplate("AV_ClsA", 0.0135, 0.0135, -0.010, 0.106, M["lred"])
    wplate("AV_ClsAw", 0.0108, 0.0108, -0.010, 0.106, M["label"], out=0.0010)
    wtext("AV_ClsAt", "A", "arialbd.ttf", 0.0092, 0.1027, M["ink"], x=-0.010, out=0.0016)
    wplate("AV_Bat", 0.0135, 0.0135, 0.010, 0.106, M["lred"])
    wplate("AV_Batw", 0.0108, 0.0108, 0.010, 0.106, M["label"], out=0.0010)
    wplate("AV_BatBody", 0.0050, 0.0080, 0.010, 0.1055, M["ink"], out=0.0015)
    wplate("AV_BatTip", 0.0022, 0.0012, 0.010, 0.1104, M["ink"], out=0.0015)
    for i in range(6):
        w = 0.046 if i % 3 else 0.032
        wplate(f"AV_Fine{i}", w, 0.0010, 0, 0.089 - i * 0.0040, M["grey"])
    wtext("AV_Note", "for Li-ion battery fires", "arialbd.ttf", 0.0036, 0.060, M["navy"])

    # black moulded squeeze head
    S.obj("AV_Collar", S.lathe_bm([(0, 0.252), (0.0185, 0.252), (0.0190, 0.256), (0.0185, 0.270),
                                   (0.0165, 0.274), (0, 0.274)], segs=64), M["black"])
    hd = S.obj("AV_Head", S.rbox((0.026, 0.034, 0.026), (0, 0.002, 0.286), 0.007, 2, 8), M["black"])
    S.soften(hd, 0.0016, 3, 30)
    h = S.obj("AV_Handle", S.rbox((0.020, 0.072, 0.008), (0, 0.040, 0.289), 0.004, 1, 8), M["black"])
    S.soften(h, 0.0018, 3, 30)
    lev = S.obj("AV_Lever", S.rbox((0.019, 0.070, 0.006), (0, 0.033, 0.0), 0.003, 1, 8), M["black"])
    lev.location = (0, -0.002, 0.303)
    lev.rotation_euler = (math.radians(6), 0, 0)
    S.soften(lev, 0.0015, 3, 30)
    S.obj("AV_Pivot", S.cyl_bm(0.0030, 0.028, (0, -0.006, 0.300), "X", 24), M["zinc"])
    # nozzle forward and slightly down
    noz = S.obj("AV_Nozzle", S.cyl_bm(0.0062, 0.020, (0, -0.024, 0.283), "Y", 32, r2=0.0046), M["rub"])
    S.soften(noz, 0.0008, 2, 30)
    S.obj("AV_Bore", S.cyl_bm(0.0028, 0.002, (0, -0.0342, 0.283), "Y", 24), M["ink"])
    # small gauge on the +X side
    S.obj("AV_GaugeCase", S.cyl_bm(0.0100, 0.006, (0.015, -0.002, 0.284), "X", 40), M["zinc"])
    S.obj("AV_GaugeDial", S.cyl_bm(0.0086, 0.0005, (0.0182, -0.002, 0.284), "X", 40), M["dial"])
    S.obj("AV_GaugeGreen", S.rbox((0.0004, 0.0075, 0.0024), (0.0186, -0.002, 0.2888), 0.0010, 0, 4), M["green"])
    nd = S.obj("AV_Needle", S.box_bm((0.0004, 0.0007, 0.0065), (0, 0, 0.0027)), M["ink"])
    nd.location = (0.0188, -0.002, 0.284)
    nd.rotation_euler = (math.radians(-20), 0, 0)
    S.obj("AV_GaugeLens", S.cyl_bm(0.0086, 0.0016, (0.0192, -0.002, 0.284), "X", 40, r2=0.0080), M["lens"])
    # yellow safety pin through the head, ring on +X
    S.obj("AV_Pin", S.cyl_bm(0.0012, 0.034, (0.004, 0.014, 0.297), "X", 16), M["zinc"])
    S.tube("AV_PinRing", [(0.021, 0.014 + 0.0075 * math.sin(t * math.pi / 12),
                           0.297 - 0.0075 + 0.0075 * math.cos(t * math.pi / 12) + 0.015) for t in range(25)],
           0.0016, M["yellow"], smooth_pts=False)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.40, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
