"""Sangean MMR-99 DAB+ crank and solar emergency radio, hero model
(item: data/items/comms/crank-radio.json).

208 x 98 x 140 mm (W x D x H, pick.dimensions_mm), standing on its base, front toward the camera.
Built from the Sangean product photos: dark grey rugged body with black rubber bumpers on both ends,
the round speaker grille on the left of the front, the backlit display with the DAB+ station and
the preset / mode keys on the right, the rotary tuning knob, the solar panel set into the top
behind the folding carry handle, the hand crank folded into the right end with its orange grip,
the LED torch lens in the left end and the telescopic antenna stowed along the back.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/crank_radio.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, screens as SC, radio as R
for _m in (MAT, S, studio, SC, R):
    importlib.reload(_m)

ITEM = "crank-radio"
W, D, H = 0.208, 0.098, 0.140


def build_model():
    S.clear_product()
    M = {
        "body": MAT.plastic("CR_Body", "#3d4145", 0.55, 2400, 0.07),
        "bump": MAT.rubber("CR_Bump", "#1b1c1d", 0.78),
        "face": MAT.plastic("CR_Face", "#25282b", 0.5, 2600, 0.05),
        "grille": MAT.metal("CR_Grille", "#2c2f32", 0.45),
        "hole": MAT.simple("CR_Hole", (0.004, 0.004, 0.004, 1), 0.7),
        "glass": MAT.simple("CR_Glass", "#05070a", 0.12, coat=0.4),
        "lcd": SC.lit("CR_Lcd", "#e0a43a", 1.0, coat=0.0),
        "lcdtxt": MAT.simple("CR_LcdTxt", "#2a1c08", 0.5),
        "key": MAT.rubber("CR_Key", "#2a2c2f", 0.62),
        "keytxt": MAT.simple("CR_KeyTxt", "#d0d3d6", 0.5),
        "rubber": MAT.rubber("CR_Knob", "#1d1e20", 0.7),
        "cap": MAT.metal("CR_Cap", "#7e8286", 0.38),
        "solar": MAT.simple("CR_Solar", "#0b1730", 0.38, coat=0.15),
        "cell": MAT.simple("CR_Cell", "#5d6670", 0.45, metallic=0.5),
        "orange": MAT.plastic("CR_Orange", "#e0561b", 0.48, 2400, 0.04),
        "chrome": MAT.metal("CR_Chrome", "#d4d7da", 0.12),
        "lens": MAT.clear_plastic("CR_Lens", "#f2f4f5", 0.06),
        "reflector": MAT.metal("CR_Reflector", "#e3e5e7", 0.08),
        "print": MAT.simple("CR_Print", "#d8dbde", 0.5),
    }
    core = S.obj("CR_Core", S.rbox((W - 0.024, D, H), (0, 0, H / 2), 0.014, 0, 10), M["body"])
    S.soften(core, 0.003, 3, 30)
    for k, sx in enumerate((-1, 1)):
        b = S.obj(f"CR_Bump{k}", S.rbox((0.024, D + 0.004, H + 0.004), (sx * (W / 2 - 0.012), 0, H / 2), 0.016, 0, 10),
                  M["bump"])
        S.soften(b, 0.004, 3, 30)
    fy = -D / 2
    face = S.obj("CR_Face", S.rbox((W - 0.036, 0.004, H - 0.026), (0, fy, H / 2 - 0.002), 0.010, 1, 10), M["face"])
    S.soften(face, 0.001, 2, 30)
    fy -= 0.002
    # speaker: round grille on the left
    sx0, sz0 = -0.040, 0.064
    sg = S.obj("CR_SpkRing", S.cyl_bm(0.044, 0.003, (sx0, fy - 0.0010, sz0), "Y", 96), M["face"])
    S.soften(sg, 0.0008, 2, 35)
    S.obj("CR_SpkPlate", S.cyl_bm(0.040, 0.0012, (sx0, fy - 0.0028, sz0), "Y", 96), M["grille"])
    R.grille("CR_Spk", sx0, sz0, fy - 0.0035, 0.076, 0.076, 0.0034, 0.0011, M["hole"], round_=True, axis="Y")
    S.text("CR_Brand", "SANGEAN", "bahnschrift.ttf", 0.0075, (sx0, fy - 0.0002, H - 0.020), M["print"], align="CENTER",
           spacing=1.25)
    # display, keys, tuning knob on the right
    dx, dz = 0.050, 0.100
    S.obj("CR_Glass", S.rbox((0.066, 0.0008, 0.030), (dx, fy - 0.0002, dz), 0.003, 1, 6), M["glass"])
    ly = fy - 0.0007
    S.obj("CR_Lcd", S.box_bm((0.058, 0.0002, 0.022), (dx, ly, dz)), M["lcd"], smooth=False)
    S.text("CR_L1", "DAB+   ▮▮▮▮", "seguisym.ttf", 0.0032, (dx - 0.026, ly - 0.0002, dz + 0.0055), M["lcdtxt"])
    S.text("CR_L2", "Antena 1", "segoeuib.ttf", 0.0062, (dx - 0.026, ly - 0.0002, dz - 0.0030), M["lcdtxt"])
    S.text("CR_L3", "12:40   Batt 86 %", "segoeui.ttf", 0.0028, (dx - 0.026, ly - 0.0002, dz - 0.0085),
           M["lcdtxt"])
    labels = ["MODE", "MENU", "INFO", "ALARM", "1", "2", "3", "4"]
    for i, lb in enumerate(labels):
        r, c = i // 4, i % 4
        x = dx - 0.027 + c * 0.018
        z = 0.072 - r * 0.014
        k = S.obj(f"CR_Key{i}", S.rbox((0.014, 0.0025, 0.0085), (x, fy - 0.0010, z), 0.003, 1, 6), M["key"])
        S.soften(k, 0.0007, 2, 35)
        S.text(f"CR_KT{i}", lb, "segoeuib.ttf", 0.0024, (x, fy - 0.0024, z - 0.0009), M["keytxt"], align="CENTER")
    R.knob("CR_Tune", dx + 0.018, fy - 0.0055, 0.032, 0.0115, 0.011, M)
    R.knob("CR_Vol", dx - 0.018, fy - 0.0040, 0.032, 0.0085, 0.008, M)
    S.text("CR_TuneT", "TUNING", "segoeuib.ttf", 0.0022, (dx + 0.018, fy - 0.0002, 0.0145), M["print"], align="CENTER")
    S.text("CR_VolT", "VOLUME", "segoeuib.ttf", 0.0022, (dx - 0.018, fy - 0.0002, 0.0145), M["print"], align="CENTER")
    # top: solar panel and folding carry handle
    tz = H
    sp = S.obj("CR_SolarFrame", S.rbox((0.120, 0.050, 0.003), (0, -0.012, tz + 0.0005), 0.004, 2, 6), M["face"])
    S.obj("CR_Solar", S.rbox((0.112, 0.042, 0.0008), (0, -0.012, tz + 0.0022), 0.003, 2, 6), M["solar"])
    for i in range(1, 6):
        S.obj(f"CR_CellV{i}", S.box_bm((0.0004, 0.042, 0.0003), (-0.056 + i * 0.112 / 6, -0.012, tz + 0.0027)),
              M["cell"], smooth=False)
    S.obj("CR_CellH", S.box_bm((0.112, 0.0004, 0.0003), (0, -0.012, tz + 0.0027)), M["cell"], smooth=False)
    hy = 0.030
    for k, sx in enumerate((-1, 1)):
        S.soften(S.obj(f"CR_HPivot{k}", S.rbox((0.014, 0.018, 0.010), (sx * 0.068, hy, tz + 0.003), 0.004, 0, 6),
                       M["bump"]), 0.0015, 2, 35)
    hd = S.obj("CR_Handle", S.rbox((0.150, 0.016, 0.010), (0, hy, tz + 0.009), 0.0048, 0, 8), M["bump"])
    S.soften(hd, 0.002, 3, 30)
    # telescopic antenna stowed along the back top edge
    S.obj("CR_Ant", S.cyl_bm(0.0035, 0.150, (0.005, D / 2 - 0.004, tz - 0.006), "X", 24), M["chrome"])
    S.obj("CR_AntTip", S.cyl_bm(0.0045, 0.008, (-0.072, D / 2 - 0.004, tz - 0.006), "X", 24), M["bump"])
    # right end: folded crank with orange grip
    ex = W / 2 + 0.002
    arm = S.obj("CR_Crank", S.rbox((0.006, 0.014, 0.060), (ex + 0.003, -0.012, 0.070), 0.005, 0, 8), M["bump"])
    S.soften(arm, 0.0015, 2, 35)
    S.obj("CR_CrankHub", S.cyl_bm(0.012, 0.006, (ex + 0.003, -0.012, 0.095), "X", 40), M["bump"])
    S.soften(S.obj("CR_Grip", S.cyl_bm(0.0065, 0.016, (ex + 0.009, -0.012, 0.048), "X", 32), M["orange"]),
             0.0015, 2, 35)
    S.text("CR_Wind", "WIND", "segoeuib.ttf", 0.0040, (ex + 0.0003, 0.022, 0.110), M["print"], align="CENTER",
           facing="+X")
    # left end: LED torch
    lx = -W / 2 - 0.002
    S.obj("CR_TorchRef", S.cyl_bm(0.012, 0.002, (lx, 0.0, 0.082), "X", 48), M["reflector"])
    S.soften(S.obj("CR_TorchLens", S.cyl_bm(0.0125, 0.003, (lx - 0.0015, 0.0, 0.082), "X", 48), M["lens"]),
             0.0008, 2, 35)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.70, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
