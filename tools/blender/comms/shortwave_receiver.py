"""Tecsun PL-990x shortwave / SSB receiver, hero model (item: data/items/comms/shortwave-receiver.json).

198 x 120 x 38 mm (pick.dimensions_mm), standing upright on its base, front toward the camera.
Built from the Tecsun product photos: black body with a soft-touch finish, the perforated metal
speaker grille over the left half of the front, the large backlit LCD (frequency, band, signal
meter) and the numeric / function keypad on the right, the TECSUN wordmark, the big tuning knob and
the fine-tune and volume wheels on the right end, the chrome telescopic antenna stowed along the
back top edge with its swivel, and the fold-out kickstand closed on the back.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/shortwave_receiver.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, screens as SC, radio as R
for _m in (MAT, S, studio, SC, R):
    importlib.reload(_m)

ITEM = "shortwave-receiver"
W, H, D = 0.198, 0.120, 0.038
KEYS = [["1", "2", "3", "AM"], ["4", "5", "6", "FM"], ["7", "8", "9", "SW"], ["VF", "0", "VM", "SSB"]]


def build_model():
    S.clear_product()
    M = {
        "body": MAT.plastic("TS_Body", "#1b1c1e", 0.6, 2600, 0.06),
        "face": MAT.plastic("TS_Face", "#151618", 0.45, 2600, 0.05),
        "grille": MAT.metal("TS_Grille", "#3a3d40", 0.42),
        "hole": MAT.simple("TS_Hole", (0.004, 0.004, 0.004, 1), 0.7),
        "glass": MAT.simple("TS_Glass", "#05070a", 0.12, coat=0.4),
        "lcd": SC.lit("TS_Lcd", "#b9cfd6", 0.9, coat=0.0),
        "lcdtxt": MAT.simple("TS_LcdTxt", "#0f1a20", 0.5),
        "key": MAT.rubber("TS_Key", "#2b2d30", 0.6),
        "keyred": MAT.rubber("TS_KeyRed", "#a3272b", 0.6),
        "keytxt": MAT.simple("TS_KeyTxt", "#d0d3d6", 0.5),
        "rubber": MAT.rubber("TS_Knob", "#1d1e20", 0.7),
        "cap": MAT.metal("TS_Cap", "#8a8d91", 0.32),
        "chrome": MAT.metal("TS_Chrome", "#d4d7da", 0.12),
        "print": MAT.simple("TS_Print", "#d8dbde", 0.5),
        "gold": MAT.simple("TS_Gold", "#c9a35a", 0.45),
    }
    core = S.obj("TS_Core", S.rbox((W, D, H), (0, 0, H / 2), 0.012, 1, 12), M["body"])
    S.soften(core, 0.004, 3, 30)
    fy = -D / 2
    face = S.obj("TS_Face", S.rbox((W - 0.008, 0.003, H - 0.008), (0, fy, H / 2), 0.009, 1, 12), M["face"])
    S.soften(face, 0.0012, 2, 30)
    fy -= 0.0015
    # speaker grille, left half
    gx, gz = -0.050, 0.057
    gp = S.obj("TS_GrillePlate", S.rbox((0.088, 0.0012, 0.096), (gx, fy - 0.0006, gz), 0.006, 1, 8), M["grille"])
    S.soften(gp, 0.0004, 2, 35)
    R.grille("TS_Spk", gx, gz, fy - 0.0013, 0.080, 0.088, 0.0030, 0.0010, M["hole"], axis="Y")
    S.text("TS_Brand", "TECSUN", "bahnschrift.ttf", 0.0080, (gx, fy - 0.0013, H - 0.0165), M["print"],
           align="CENTER", spacing=1.3)
    # LCD
    dx, dz = 0.046, 0.090
    S.obj("TS_Glass", S.rbox((0.086, 0.0008, 0.036), (dx, fy - 0.0002, dz), 0.003, 1, 6), M["glass"])
    ly = fy - 0.0007
    S.obj("TS_Lcd", S.box_bm((0.078, 0.0002, 0.029), (dx, ly, dz)), M["lcd"], smooth=False)
    S.text("TS_Freq", "9.650", "segoeuib.ttf", 0.0125, (dx + 0.030, ly - 0.0002, dz - 0.0075), M["lcdtxt"],
           align="RIGHT")
    S.text("TS_MHz", "MHz", "segoeuib.ttf", 0.0032, (dx + 0.0365, ly - 0.0002, dz - 0.0075), M["lcdtxt"],
           align="RIGHT")
    S.text("TS_Band", "SW  31m   SSB  USB", "segoeuib.ttf", 0.0028, (dx - 0.035, ly - 0.0002, dz + 0.0090),
           M["lcdtxt"])
    for i in range(7):          # signal meter
        S.obj(f"TS_Sig{i}", S.box_bm((0.0024, 0.0002, 0.0016 + i * 0.0007),
                                     (dx - 0.033 + i * 0.0034, ly - 0.0002, dz - 0.010 + (0.0016 + i * 0.0007) / 2)),
              M["lcdtxt"], smooth=False)
    # keypad 4 x 4
    for r, row in enumerate(KEYS):
        for c, lb in enumerate(row):
            x = dx - 0.0285 + c * 0.019
            z = 0.059 - r * 0.0118
            k = S.obj(f"TS_Key{r}{c}", S.rbox((0.0155, 0.0024, 0.0085), (x, fy - 0.0010, z), 0.0030, 1, 6),
                      M["key"])
            S.soften(k, 0.0007, 2, 35)
            S.text(f"TS_KT{r}{c}", lb, "segoeuib.ttf", 0.0030, (x, fy - 0.0023, z - 0.0011), M["keytxt"],
                   align="CENTER")
    pw = S.obj("TS_Power", S.rbox((0.0155, 0.0024, 0.0070), (dx - 0.0285, fy - 0.0010, 0.0135), 0.0028, 1, 6),
               M["keyred"])
    S.soften(pw, 0.0007, 2, 35)
    S.text("TS_Model", "PL-990x", "bahnschrift.ttf", 0.0042, (dx + 0.020, fy - 0.0002, 0.0120), M["gold"],
           align="CENTER", spacing=1.15)
    # right end: big tuning knob, fine tune and volume wheels
    ex = W / 2
    R.knob("TS_Tune", ex + 0.0060, 0.0, 0.074, 0.016, 0.012, M, axis="X")
    R.knob("TS_Fine", ex + 0.0035, -0.003, 0.038, 0.009, 0.007, M, axis="X")
    R.knob("TS_Vol", ex + 0.0035, 0.008, 0.020, 0.008, 0.007, M, axis="X", cap=False)
    # telescopic antenna stowed along the back top edge, swivel at the right
    ay, az = D / 2 - 0.004, H - 0.008
    S.obj("TS_Ant", S.cyl_bm(0.0036, 0.168, (-0.008, ay + 0.004, az), "X", 24), M["chrome"])
    S.obj("TS_AntTip", S.cyl_bm(0.0048, 0.007, (-0.094, ay + 0.004, az), "X", 24), M["chrome"])
    S.soften(S.obj("TS_Swivel", S.cyl_bm(0.0065, 0.012, (0.082, ay + 0.004, az), "X", 32), M["body"]), 0.0015, 2, 35)
    # kickstand closed on the back
    ks = S.obj("TS_Stand", S.rbox((0.120, 0.003, 0.050), (0, D / 2 + 0.0012, 0.040), 0.006, 1, 8), M["body"])
    S.soften(ks, 0.001, 2, 35)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.72, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
