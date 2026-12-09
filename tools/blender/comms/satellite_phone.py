"""Iridium 9575 Extreme satellite phone, hero model (item: data/items/comms/satellite-phone.json).

140 x 60 x 27 mm (pick.dimensions_mm), standing, front toward the camera, with the antenna
swung up to its working position (about 125 mm above the hinge; estimate from the photos).
Built from the Iridium product photos: dark charcoal rugged case with a rubber-armoured edge,
the thick black antenna hinged at the top right rear, the SOS key under a grey flip cover and
the programmable key on the top, a small colour display with the signal bars, navigation
cluster with soft keys and green/red call keys, 4 x 3 keypad, IRIDIUM wordmark above the
display and the earpiece slot.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/satellite_phone.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, radio as R
for _m in (MAT, S, studio, R):
    importlib.reload(_m)

ITEM = "satellite-phone"
W, H, D = 0.060, 0.140, 0.027
ANT = 0.125
KEYS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#"]


def build_model():
    S.clear_product()
    M = {
        "case": MAT.plastic("IR_Case", "#2a2c2e", 0.48, 2600, 0.07),
        "armour": MAT.rubber("IR_Armour", "#1a1b1c", 0.75),
        "face": MAT.plastic("IR_Face", "#1d1e20", 0.40, 2600, 0.05),
        "glass": MAT.simple("IR_Glass", "#05070a", 0.06, coat=0.6),
        "scr_bg": MAT.emissive("IR_ScrBg", "#dfe8f0", 1.2),
        "scr_txt": MAT.simple("IR_ScrTxt", "#14202c", 0.5),
        "scr_bar": MAT.emissive("IR_ScrBar", "#1f8f3a", 1.2),
        "key": MAT.rubber("IR_Key", "#2e3033", 0.6),
        "keytxt": MAT.simple("IR_KeyTxt", "#e4e7ea", 0.5),
        "green": MAT.rubber("IR_Green", "#2f9a4a", 0.55),
        "red": MAT.rubber("IR_Red", "#c4262b", 0.55),
        "grey": MAT.plastic("IR_Grey", "#77797c", 0.45, 2400, 0.05),
        "ant": MAT.rubber("IR_Ant", "#151617", 0.62),
        "print": MAT.simple("IR_Print", "#d2d5d8", 0.5),
        "hole": MAT.simple("IR_Hole", (0.004, 0.004, 0.004, 1), 0.7),
    }
    # case with armour band and back
    core = S.obj("IR_Core", S.rbox((W, D, H), (0, 0, H / 2), 0.010, 1, 10), M["armour"])
    S.soften(core, 0.003, 3, 30)
    face = S.obj("IR_Face", S.rbox((W - 0.006, 0.006, H - 0.008), (0, -D / 2 + 0.0015, H / 2), 0.008, 1, 10), M["face"])
    S.soften(face, 0.0015, 2, 30)
    back = S.obj("IR_Back", S.rbox((W - 0.004, 0.006, H - 0.010), (0, D / 2 - 0.0015, H / 2 - 0.002), 0.008, 1, 10),
                 M["case"])
    S.soften(back, 0.0015, 2, 30)
    fy = -D / 2 - 0.0016
    # earpiece, wordmark, display
    S.obj("IR_Ear", S.rbox((0.014, 0.0006, 0.0022), (0, fy, H - 0.010), 0.0011, 1, 4), M["hole"])
    S.text("IR_Logo", "IRIDIUM", "bahnschrift.ttf", 0.0045, (0, fy - 0.0001, H - 0.0185), M["print"], align="CENTER",
           spacing=1.4)
    dz = 0.100
    S.obj("IR_Glass", S.rbox((0.040, 0.0008, 0.032), (0, fy, dz), 0.0025, 1, 6), M["glass"])
    ys = fy - 0.0005
    S.obj("IR_Scr", S.box_bm((0.032, 0.0002, 0.024), (0, ys, dz)), M["scr_bg"])
    for i in range(5):
        S.obj(f"IR_Bar{i}", S.box_bm((0.0016, 0.0002, 0.0015 + i * 0.0008),
                                     (-0.0130 + i * 0.0022, ys - 0.0002, dz + 0.0065 + i * 0.0004)), M["scr_bar"])
    S.text("IR_ScrTxt", "Iridium", "segoeuib.ttf", 0.0042, (0, ys - 0.0003, dz - 0.0030), M["scr_txt"], align="CENTER")
    S.text("IR_ScrTime", "12:40", "segoeui.ttf", 0.0028, (0.0135, ys - 0.0003, dz + 0.0070), M["scr_txt"], align="RIGHT")
    S.text("IR_ScrSoft", "Menu        Contacts", "segoeui.ttf", 0.0020, (0, ys - 0.0003, dz - 0.0105), M["scr_txt"],
           align="CENTER")
    # navigation cluster: soft keys, ring with centre select, green / red
    nz = 0.072
    S.soften(S.obj("IR_NavRing", S.cyl_bm(0.0085, 0.0022, (0, fy - 0.0008, nz), "Y", 48), M["key"]), 0.0007, 2, 35)
    S.soften(S.obj("IR_NavOk", S.cyl_bm(0.0038, 0.0030, (0, fy - 0.0012, nz), "Y", 32), M["grey"]), 0.0006, 2, 35)
    for k, (x, zz, mk) in enumerate(((-0.019, nz + 0.005, "key"), (0.019, nz + 0.005, "key"),
                                     (-0.019, nz - 0.006, "green"), (0.019, nz - 0.006, "red"))):
        S.soften(S.obj(f"IR_Soft{k}", S.rbox((0.0105, 0.0022, 0.0060), (x, fy - 0.0008, zz), 0.0022, 1, 6), M[mk]),
                 0.0007, 2, 35)
    # keypad 4 x 3
    for i, ch in enumerate(KEYS):
        r, c = i // 3, i % 3
        x = (c - 1) * 0.0165
        z = 0.052 - r * 0.0115
        S.soften(S.obj(f"IR_Key{i}", S.rbox((0.0140, 0.0022, 0.0085), (x, fy - 0.0008, z), 0.0030, 1, 6), M["key"]),
                 0.0007, 2, 35)
        S.text(f"IR_KT{i}", ch, "segoeuib.ttf", 0.0042, (x, fy - 0.0020, z - 0.0015), M["keytxt"], align="CENTER")
    S.obj("IR_Mic", S.cyl_bm(0.0008, 0.0006, (0, fy, 0.0060), "Y", 12), M["hole"])
    # top: SOS key under a flip cover (left), programmable key, antenna hinge (right rear)
    S.soften(S.obj("IR_SOSCover", S.rbox((0.016, 0.012, 0.004), (-0.014, -0.002, H + 0.0015), 0.003, 2, 6), M["grey"]),
             0.0008, 2, 35)
    S.text("IR_SOS", "SOS", "segoeuib.ttf", 0.0032, (-0.014, -0.0045, H + 0.0036), M["red"], align="CENTER",
           facing="+Z")
    S.soften(S.obj("IR_Prog", S.rbox((0.008, 0.006, 0.0025), (0.002, -0.004, H + 0.001), 0.0015, 2, 4), M["key"]),
             0.0006, 2, 35)
    hx, hy, hz = 0.018, 0.006, H + 0.002
    S.soften(S.obj("IR_Hinge", S.cyl_bm(0.0072, 0.020, (hx, hy, hz + 0.003), "X", 40), M["ant"]), 0.0012, 2, 35)
    S.soften(S.obj("IR_AntRoot", S.cyl_bm(0.0095, 0.022, (hx, hy, hz + 0.017), "Z", 40, r2=0.0088), M["ant"]),
             0.0018, 2, 35)
    for i in range(3):
        S.soften(S.obj(f"IR_AntRib{i}", S.cyl_bm(0.0097, 0.0022, (hx, hy, hz + 0.010 + i * 0.006), "Z", 40),
                       M["ant"]), 0.0006, 2, 35)
    S.soften(S.obj("IR_Ant", S.cyl_bm(0.0088, ANT - 0.030, (hx, hy, hz + 0.028 + (ANT - 0.030) / 2), "Z", 40, r2=0.0080),
                   M["ant"]), 0.002, 3, 30)
    S.soften(S.obj("IR_AntTip", S.cyl_bm(0.0080, 0.008, (hx, hy, hz + ANT + 0.002), "Z", 40, r2=0.0045), M["ant"]),
             0.002, 3, 30)
    # side keys: volume left, lanyard loop bottom
    for k, z in enumerate((0.110, 0.095)):
        S.soften(S.obj(f"IR_Vol{k}", S.rbox((0.0025, 0.009, 0.011), (-W / 2 - 0.0008, 0.0, z), 0.002, 0, 6), M["key"]),
                 0.0006, 2, 35)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.72, 0.90, drop=0.0)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
