"""Gloria P 2 GM 2 kg ABC powder extinguisher with gauge, hero model
(item: data/items/comms/powder-extinguisher.json).

Size: 322 mm high, 110 mm body diameter, 111 x 145 mm footprint with the valve handle (Gloria
datasheet p-2-gm-p-2-g-p-1-gm.pdf, also Galaxus; pick.dimensions_mm is null).
Built from the Gloria product photos: red painted steel cylinder with a rolled foot ring and domed
shoulder, the white printed label (Gloria name, PULVERLÖSCHER, P 2 GM, A B C fire-class boxes, fine
print), the zinc die-cast valve with the black carry handle and squeeze lever, the pressure gauge
(GM = with manometer) with its green zone, the yellow safety pin with seal, and the short nozzle.
The label details are simplified; the fine print is drawn as grey lines.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/powder_extinguisher.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "powder-extinguisher"
R = 0.055          # body radius
A0 = 30.0          # label centre angle (deg from -Y toward +X), turned toward the camera


def label_text(name, body, font, size, z, mat, x=0.0, spacing=1.0):
    t = S.text(name, body, font, size, (x, -R - 0.0007, z), mat, align="CENTER", spacing=spacing)
    return S.wrap_cyl(t, R, 0, 0, A0)


def build_model():
    S.clear_product()
    M = {
        "red": MAT.powder_coat("PE_Red", "#760c07", 0.40, 0.25),
        "label": MAT.plastic("PE_Label", "#eceae4", 0.42, 3000, 0.02),
        "lred": MAT.simple("PE_LRed", "#8e0f09", 0.5),
        "ink": MAT.simple("PE_Ink", "#141414", 0.5),
        "grey": MAT.simple("PE_Grey", "#7a7a7a", 0.5),
        "zinc": MAT.metal("PE_Zinc", "#b9bcc0", 0.28),
        "black": MAT.plastic("PE_Black", "#0a0a0b", 0.82, 2600, 0.05),
        "rub": MAT.rubber("PE_Rub", "#1a1b1c", 0.7),
        "yellow": MAT.plastic("PE_Yellow", "#d49c00", 0.5, 2400, 0.03),
        "dial": MAT.simple("PE_Dial", "#f1f1ee", 0.45),
        "green": MAT.simple("PE_Green", "#1f8a3a", 0.5),
        "lens": MAT.clear_plastic("PE_Lens", "#f4f6f7", 0.05),
        "seal": MAT.simple("PE_Seal", "#c9c4b8", 0.6),
    }
    # cylinder: rolled foot, straight wall, domed shoulder
    prof = [(0, 0.001), (0.046, 0.001), (0.052, 0.003), (0.0545, 0.007), (0.0550, 0.014), (0.0550, 0.222),
            (0.0538, 0.236), (0.050, 0.248), (0.043, 0.259), (0.033, 0.267), (0.022, 0.272), (0.0175, 0.274),
            (0, 0.274)]
    S.obj("PE_Body", S.lathe_bm(prof, segs=96), M["red"])
    S.obj("PE_Foot", S.lathe_bm([(0, 0.0), (0.050, 0.0), (0.0552, 0.004), (0.0556, 0.010), (0, 0.010)], segs=96),
          M["red"])
    # label band and print
    S.obj("PE_Label", S.cyl_bm(R + 0.0003, 0.150, (0, 0, 0.133), "Z", 96), M["label"])
    label_text("PE_Brand", "GLORIA", "ariblk.ttf", 0.0165, 0.186, M["lred"], spacing=1.05)
    label_text("PE_Kind", "PULVERLÖSCHER", "arialbd.ttf", 0.0082, 0.169, M["ink"])
    label_text("PE_Model", "P 2 GM", "arialbd.ttf", 0.0150, 0.148, M["ink"])
    # A B C fire-class boxes
    for k, ch in enumerate("ABC"):
        x = (k - 1) * 0.0175
        box = S.plate(f"PE_Cls{k}", 0.0145, 0.0145, (x, -R - 0.0005, 0.122), M["lred"], thick=0.0004)
        S.wrap_cyl(box, R, 0, 0, A0)
        inner = S.plate(f"PE_ClsW{k}", 0.0115, 0.0115, (x, -R - 0.0010, 0.122), M["label"], thick=0.0004)
        S.wrap_cyl(inner, R, 0, 0, A0)
        t = S.text(f"PE_ClsT{k}", ch, "arialbd.ttf", 0.0100, (x, -R - 0.0016, 0.1185), M["ink"], align="CENTER")
        S.wrap_cyl(t, R, 0, 0, A0)
    label_text("PE_Rating", "4 LE   ·   2 kg ABC-Pulver", "arial.ttf", 0.0042, 0.103, M["ink"])
    # fine print lines
    for i in range(6):
        w = 0.050 if i % 3 else 0.036
        ln = S.plate(f"PE_Fine{i}", w, 0.0011, (0, -R - 0.0005, 0.094 - i * 0.0042), M["grey"], thick=0.0003)
        S.wrap_cyl(ln, R, 0, 0, A0)
    label_text("PE_Temp", "-30 °C / +60 °C", "arialbd.ttf", 0.0040, 0.066, M["lred"])

    # valve: neck, die-cast body, gauge, nozzle, handle, lever, pin
    S.obj("PE_Neck", S.cyl_bm(0.0165, 0.010, (0, 0, 0.279), "Z", 48), M["zinc"])
    vb = S.obj("PE_Valve", S.rbox((0.030, 0.036, 0.030), (0, 0.002, 0.298), 0.006, 2, 8), M["zinc"])
    S.soften(vb, 0.0015, 2, 30)
    # carry handle (fixed, below) and squeeze lever (above), both toward +Y
    h = S.obj("PE_Handle", S.rbox((0.022, 0.090, 0.007), (0, 0.050, 0.303), 0.003, 1, 6), M["black"])
    S.soften(h, 0.0015, 3, 30)
    lev = S.obj("PE_Lever", S.rbox((0.020, 0.086, 0.006), (0, 0.040, 0.0), 0.003, 1, 6), M["black"])
    lev.location = (0, -0.004, 0.317)
    lev.rotation_euler = (math.radians(5), 0, 0)
    S.soften(lev, 0.0015, 3, 30)
    S.obj("PE_LeverPivot", S.cyl_bm(0.0035, 0.034, (0, -0.006, 0.314), "X", 24), M["zinc"])
    # gauge on the +X side, facing the camera side
    gx = 0.017
    S.obj("PE_GaugeCase", S.cyl_bm(0.0135, 0.008, (gx + 0.004, -0.004, 0.296), "X", 48), M["zinc"])
    S.obj("PE_GaugeDial", S.cyl_bm(0.0118, 0.0006, (gx + 0.0083, -0.004, 0.296), "X", 48), M["dial"])
    arc = S.obj("PE_GaugeGreen", S.rbox((0.0004, 0.010, 0.0030), (gx + 0.0088, -0.004, 0.3025), 0.0012, 0, 4),
                M["green"])
    nd = S.obj("PE_Needle", S.box_bm((0.0004, 0.0008, 0.0085), (0, 0, 0.0035)), M["ink"])
    nd.location = (gx + 0.0090, -0.004, 0.296)
    nd.rotation_euler = (math.radians(-25), 0, 0)
    S.obj("PE_GaugeLens", S.cyl_bm(0.0118, 0.002, (gx + 0.0095, -0.004, 0.296), "X", 48, r2=0.0112), M["lens"])
    # nozzle forward
    S.obj("PE_NozBase", S.cyl_bm(0.0075, 0.010, (0, -0.020, 0.293), "Y", 32), M["zinc"])
    noz = S.obj("PE_Nozzle", S.cyl_bm(0.0068, 0.022, (0, -0.034, 0.293), "Y", 32, r2=0.0050), M["rub"])
    S.soften(noz, 0.0008, 2, 30)
    S.obj("PE_NozBore", S.cyl_bm(0.0030, 0.002, (0, -0.0448, 0.293), "Y", 24), M["ink"])
    # safety pin with ring on +X, lead seal wire
    S.obj("PE_Pin", S.cyl_bm(0.0013, 0.040, (0.004, 0.012, 0.311), "X", 16), M["zinc"])
    S.tube("PE_PinRing", [(0.024, 0.012 + 0.0085 * math.sin(t * math.pi / 12),
                           0.311 - 0.0085 + 0.0085 * math.cos(t * math.pi / 12) + 0.017) for t in range(25)],
           0.0017, M["yellow"], smooth_pts=False)
    S.tube("PE_SealWire", [(0.022, 0.012, 0.302), (0.026, 0.006, 0.296), (0.025, 0.000, 0.300)], 0.0004, M["seal"])
    S.obj("PE_Seal", S.cyl_bm(0.0030, 0.0018, (0.025, 0.000, 0.300), "X", 24), M["seal"])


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
