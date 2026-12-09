"""Garmin GPSMAP H1i Plus handheld GPS with inReach, hero model
(item: data/items/comms/handheld-gps-inreach.json).

179 x 67 x 33 mm (pick.dimensions_mm), standing upright, face toward the camera. The 3.5-inch
282 x 470 hybrid touchscreen (pick.specs) is about 46 x 76 mm.
Built from the Garmin product photos of the GPSMAP handheld family: charcoal body with black rubber
side grips, a domed antenna top with the SOS key under a grey flip cover, the GARMIN wordmark above
the display, three keys below it (back, menu, mark), side keys, the clip spine on the back and the
lanyard bar at the bottom. The screen shows the topo map with the track, a status strip and two
data fields (procedural map from screens.py).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/handheld_gps_inreach.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, screens as SC
for _m in (MAT, S, studio, SC):
    importlib.reload(_m)

ITEM = "handheld-gps-inreach"
W, H, D = 0.067, 0.179, 0.033
SW, SH = 0.0457, 0.0762


def build_model():
    S.clear_product()
    M = {
        "body": MAT.plastic("GH_Body", "#2c2f32", 0.52, 2600, 0.06),
        "grip": MAT.rubber("GH_Grip", "#18191a", 0.78),
        "face": MAT.plastic("GH_Face", "#1c1e20", 0.42, 2600, 0.05),
        "glass": MAT.simple("GH_Glass", "#05070a", 0.05, coat=0.8),
        "map": SC.map_material("GH_Map", scale=70.0, strength=0.95, contours=12, seed=7.0, coat=0.25),
        "track": MAT.emissive("GH_Track", "#c41c8e", 2.0),
        "bar": SC.lit("GH_Bar", "#16191c", 1.0, coat=0.0),
        "field": SC.lit("GH_Field", "#f1f3f4", 1.4, coat=0.0),
        "ftxt": MAT.emissive("GH_FTxt", "#1b1f24", 0.6),
        "white": MAT.emissive("GH_White", "#f2f5f7", 2.4),
        "pos": MAT.emissive("GH_Pos", "#2f7de0", 2.6),
        "key": MAT.rubber("GH_Key", "#2a2c2f", 0.6),
        "keytxt": MAT.simple("GH_KeyTxt", "#c9ccd0", 0.5),
        "grey": MAT.plastic("GH_Grey", "#76797d", 0.45, 2400, 0.05),
        "red": MAT.rubber("GH_Red", "#c4262b", 0.55),
        "print": MAT.simple("GH_Print", "#d6d9dc", 0.5),
        "metal": MAT.metal("GH_Metal", "#a8abae", 0.3),
        "cord": MAT.fabric("GH_Cord", "#1c1d1f", 0.85, 1400.0, 0.3),
    }
    core = S.obj("GH_Core", S.rbox((W - 0.006, D - 0.004, H), (0, 0, H / 2), 0.012, 1, 12), M["body"])
    S.soften(core, 0.0035, 3, 30)
    # rubber side grips
    for k, sx in enumerate((-1, 1)):
        g = S.obj(f"GH_Grip{k}", S.rbox((0.008, D - 0.007, H - 0.030), (sx * (W / 2 - 0.004), 0.0015, 0.083), 0.0038, 2, 8),
                  M["grip"])
        S.soften(g, 0.0025, 3, 30)
    fy = -(D - 0.004) / 2 - 0.0008
    face = S.obj("GH_Face", S.rbox((W - 0.016, 0.0016, H - 0.016), (0, fy + 0.0004, H / 2 - 0.004), 0.009, 1, 10),
                 M["face"])
    S.soften(face, 0.0006, 2, 30)
    fy -= 0.0008
    cz = 0.096
    S.obj("GH_Glass", S.rbox((SW + 0.006, 0.0006, SH + 0.006), (0, fy, cz), 0.003, 1, 6), M["glass"])
    sy = fy - 0.0004
    S.obj("GH_Map", S.box_bm((SW, 0.0002, SH), (0, sy, cz)), M["map"], smooth=False)
    ty = sy - 0.0002
    pts = [(-0.018, -0.030), (-0.010, -0.020), (-0.012, -0.008), (-0.002, 0.000), (0.006, 0.010),
           (0.004, 0.020), (0.014, 0.030)]
    SC.route("GH_Track", [(x, cz + z) for x, z in pts], ty, M["track"], 0.0008)
    S.obj("GH_PosBase", S.cyl_bm(0.0024, 0.0002, (-0.002, ty - 0.0002, cz), "Y", 32), M["white"])
    ar = S.obj("GH_Pos", S.cyl_bm(0.0018, 0.0002, (0, 0, 0), "Y", 3), M["pos"])
    ar.rotation_euler = (0, math.radians(30), 0)
    ar.location = (-0.002, ty - 0.0004, cz)
    S.obj("GH_Status", S.box_bm((SW, 0.0002, 0.0042), (0, ty, cz + SH / 2 - 0.0021)), M["bar"], False)
    S.text("GH_Time", "10:17", "segoeuib.ttf", 0.0026, (-SW / 2 + 0.002, ty - 0.0003, cz + SH / 2 - 0.0031),
           M["white"])
    S.text("GH_Sat", "inReach  ●", "segoeuib.ttf", 0.0022, (SW / 2 - 0.002, ty - 0.0003, cz + SH / 2 - 0.0030),
           M["white"], align="RIGHT")
    for k, (lbl, val) in enumerate((("Speed", "4.2 km/h"), ("Elevation", "1,612 m"))):
        x = (-0.5 + k) * (SW / 2)
        S.obj(f"GH_Field{k}", S.box_bm((SW / 2 - 0.0006, 0.0002, 0.0110), (x, ty, cz - SH / 2 + 0.0055)),
              M["field"], False)
        S.text(f"GH_FL{k}", lbl, "segoeui.ttf", 0.0021, (x, ty - 0.0003, cz - SH / 2 + 0.0078), M["ftxt"],
               align="CENTER")
        S.text(f"GH_FV{k}", val, "segoeuib.ttf", 0.0036, (x, ty - 0.0003, cz - SH / 2 + 0.0025), M["ftxt"],
               align="CENTER")
    # wordmark and keys
    S.text("GH_Logo", "GARMIN", "bahnschrift.ttf", 0.0062, (0, fy - 0.0001, cz + SH / 2 + 0.0105), M["print"],
           align="CENTER", spacing=1.25)
    S.text("GH_Model", "GPSMAP H1i Plus", "segoeui.ttf", 0.0028, (0, fy - 0.0001, cz - SH / 2 - 0.0085),
           M["print"], align="CENTER")
    kz = 0.034
    for k, (x, lbl) in enumerate(((-0.017, "◄"), (0.0, "≡"), (0.017, "⚑"))):
        kk = S.obj(f"GH_Key{k}", S.rbox((0.014, 0.0024, 0.010), (x, fy - 0.0008, kz), 0.0035, 1, 8), M["key"])
        S.soften(kk, 0.0008, 2, 35)
        S.text(f"GH_KT{k}", lbl, "seguisym.ttf", 0.0045, (x, fy - 0.0021, kz - 0.0016), M["keytxt"], align="CENTER")
    # domed top: SOS under a flip cover (left), power key (right)
    S.soften(S.obj("GH_SOSCover", S.rbox((0.018, 0.016, 0.0045), (-0.014, -0.001, H + 0.0012), 0.0035, 2, 6),
                   M["grey"]), 0.0009, 2, 35)
    S.text("GH_SOS", "SOS", "segoeuib.ttf", 0.0034, (-0.014, -0.0055, H + 0.0035), M["red"], align="CENTER",
           facing="+Z")
    S.soften(S.obj("GH_Power", S.rbox((0.010, 0.008, 0.0025), (0.014, -0.002, H + 0.0006), 0.0018, 2, 4), M["key"]),
             0.0006, 2, 35)
    for k, z in enumerate((0.128, 0.112)):     # side keys
        S.soften(S.obj(f"GH_Side{k}", S.rbox((0.0025, 0.010, 0.012), (W / 2 + 0.0006, 0.0, z), 0.002, 0, 6),
                       M["key"]), 0.0006, 2, 35)
    # back clip spine and lanyard loop at the bottom
    sp = S.obj("GH_Spine", S.rbox((0.022, 0.008, 0.090), (0, D / 2 + 0.002, 0.090), 0.006, 1, 8), M["grip"])
    S.soften(sp, 0.002, 3, 30)
    S.obj("GH_LoopBar", S.cyl_bm(0.0018, 0.012, (0, D / 2 - 0.004, 0.006), "X", 16), M["metal"])


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.72, 0.86, drop=0.0)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
