"""Yaesu FT-5DE dual-band handheld transceiver, hero model (item: data/items/comms/ham-handheld.json).

pick.dimensions_mm is null. Yaesu UK (one WebSearch) gives 62 x 100 x 34 mm (W x H x D) with the
SBR-14LI battery, without knob, antenna and belt clip; 282 g. Antenna estimated at 170 mm.
Shown standing, front toward the camera, antenna up; framed on the body, so the antenna tip runs
out of the top of the frame.
Built from the Yaesu product photos: black polycarbonate case with a rubber-armoured edge, a
1.7-inch colour display in the upper front (two bands in white on dark blue), a row of keys
and a small joystick under it, a speaker grille with the YAESU wordmark in the lower half,
DIAL and VOL knobs and the SMA antenna on top, PTT and side keys on the left, battery pack and
belt clip at the back.
Shared parts: radio.knob / grille.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/ham_handheld.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
import materials as MAT, shapes as S, studio, radio as R
for _m in (MAT, S, studio, R):
    importlib.reload(_m)

ITEM = "ham-handheld"
W, H, D = 0.062, 0.100, 0.034
ANT = 0.170


def build_model():
    S.clear_product()
    M = {
        "body": MAT.plastic("HT_Body", "#17181a", 0.42, 2600, 0.06),
        "armour": MAT.rubber("HT_Armour", "#1c1d1f", 0.72),
        "batt": MAT.plastic("HT_Batt", "#202224", 0.5, 2600, 0.07),
        "glass": MAT.simple("HT_Glass", "#05070a", 0.08, coat=0.5),
        "scr_bg": MAT.emissive("HT_ScrBg", "#0b1d3a", 0.8),
        "scr_txt": MAT.emissive("HT_ScrTxt", "#f4f7ff", 3.5),
        "scr_or": MAT.emissive("HT_ScrOr", "#ffae3b", 3.0),
        "rubber": MAT.rubber("HT_Rubber", "#1a1b1c", 0.7),
        "cap": MAT.metal("HT_KnobCap", "#7d8186", 0.35),
        "hole": MAT.simple("HT_Hole", (0.004, 0.004, 0.004, 1), 0.7),
        "print": MAT.simple("HT_Print", "#dde0e3", 0.5),
        "ant": MAT.rubber("HT_Ant", "#141516", 0.6),
        "nickel": MAT.metal("HT_Nickel", "#c3c5c7", 0.25),
    }
    # case: front shell, rubber armour band, battery at the back
    front = S.obj("HT_Front", S.rbox((W - 0.002, 0.020, H), (0, -D / 2 + 0.010, H / 2), 0.008, 1, 8), M["body"])
    S.soften(front, 0.0025, 3, 30)
    band = S.obj("HT_Band", S.rbox((W, 0.008, H - 0.002), (0, -D / 2 + 0.023, H / 2), 0.009, 1, 8), M["armour"])
    S.soften(band, 0.0015, 2, 30)
    batt = S.obj("HT_Batt", S.rbox((W - 0.004, 0.009, H - 0.008), (0, D / 2 - 0.0045, H / 2 - 0.002), 0.007, 1, 8),
                 M["batt"])
    S.soften(batt, 0.002, 3, 30)
    clip = S.obj("HT_Clip", S.rbox((0.034, 0.004, 0.070), (0, D / 2 + 0.003, 0.058), 0.004, 1, 6), M["body"])
    S.soften(clip, 0.0012, 2, 30)
    fy = -D / 2 - 0.0002
    # display
    S.obj("HT_Glass", S.rbox((0.046, 0.0008, 0.036), (0, fy, 0.074), 0.003, 1, 6), M["glass"])
    ys = fy - 0.0005
    S.obj("HT_ScrBg", S.box_bm((0.036, 0.0002, 0.027), (0, ys, 0.075)), M["scr_bg"])
    for k, (freq, zz) in enumerate((("145.500", 0.080), ("433.500", 0.068))):
        S.text(f"HT_Freq{k}", freq, "bahnschrift.ttf", 0.0068, (0.003, ys - 0.0003, zz), M["scr_txt"], align="CENTER")
        S.text(f"HT_Band{k}", "AB"[k], "segoeuib.ttf", 0.0032, (-0.0155, ys - 0.0003, zz + 0.0004), M["scr_or"])
    # keys and joystick
    for k, x in enumerate((-0.020, -0.008, 0.008, 0.020)):
        S.soften(S.obj(f"HT_Key{k}", S.rbox((0.009, 0.002, 0.0045), (x, fy - 0.0006, 0.050), 0.0015, 1, 4),
                       M["rubber"]), 0.0005, 2, 35)
    S.soften(S.obj("HT_Joy", S.cyl_bm(0.0042, 0.004, (0, fy - 0.0015, 0.050), "Y", 32), M["rubber"]), 0.0008, 2, 35)
    # speaker grille and wordmark
    R.grille("HT_Spk", 0, 0.025, fy - 0.0001, 0.040, 0.020, 0.0030, 0.0007, M["hole"])
    S.text("HT_Logo", "YAESU", "bahnschrift.ttf", 0.0058, (0, fy - 0.0002, 0.0085), M["print"], align="CENTER",
           spacing=1.35)
    S.text("HT_Model", "FT5D", "bahnschrift.ttf", 0.0030, (0.019, fy - 0.0002, 0.0905), M["print"], align="CENTER")
    # top: antenna (left), DIAL (centre-right) and VOL (right)
    S.obj("HT_SMA", R.knurl_bm(0.0050, 0.006, (-0.017, 0.002, H + 0.003), "Z", 24, 0.0003), M["nickel"])
    S.soften(S.obj("HT_AntBase", S.cyl_bm(0.0062, 0.020, (-0.017, 0.002, H + 0.016), "Z", 32, r2=0.0050), M["ant"]),
             0.0012, 2, 35)
    R.whip("HT_Ant", H + 0.026, H + ANT - 0.004, 0.0045, 0.0032, M["ant"], -0.017, 0.002)
    S.soften(S.obj("HT_AntTip", S.cyl_bm(0.0032, 0.006, (-0.017, 0.002, H + ANT - 0.001), "Z", 24, r2=0.0015),
                   M["ant"]), 0.0008, 2, 35)
    R.knob("HT_Dial", 0.004, -0.002, H + 0.004, 0.0095, 0.008, M, axis="Z")
    R.knob("HT_Vol", 0.021, 0.002, H + 0.005, 0.0070, 0.010, M, axis="Z")
    # left side: PTT and two keys
    sx = -W / 2 - 0.0012
    S.soften(S.obj("HT_PTT", S.rbox((0.003, 0.014, 0.026), (sx, -0.004, 0.062), 0.0025, 0, 6), M["rubber"]),
             0.0008, 2, 35)
    for k, z in enumerate((0.040, 0.030)):
        S.soften(S.obj(f"HT_Side{k}", S.rbox((0.0025, 0.010, 0.007), (sx, -0.004, z), 0.002, 0, 6), M["rubber"]),
                 0.0006, 2, 35)
    # right side: jack cover
    S.soften(S.obj("HT_Jack", S.rbox((0.002, 0.012, 0.020), (W / 2 + 0.0008, -0.004, 0.070), 0.002, 0, 6),
                   M["rubber"]), 0.0006, 2, 35)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    # fit on the body with the antenna hidden, so the radio reads large; the antenna tip runs out of the top
    ant = [bpy.data.objects[n] for n in ("HT_Ant", "HT_AntTip")]
    for o in ant:
        o.hide_render = True
    studio.fit_frame(0.72, 0.62, drop=0.05)
    for o in ant:
        o.hide_render = False
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
