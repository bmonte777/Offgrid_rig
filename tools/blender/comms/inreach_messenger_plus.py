"""Garmin inReach Messenger Plus satellite messenger, hero model
(item: data/items/comms/inreach-messenger-plus.json).

78 x 64 x 23 mm (pick.dimensions_mm), standing upright with the face toward the camera.
Built from the Garmin product photos: black rounded-rectangle body with a soft-touch face and a
grey rubber edge band, the small monochrome display at the top of the face (about 27 x 15 mm) with a
received message, the round OK key with the up / down keys under it, the SOS key under a protective
cap on the left edge, the power key on the right edge, the GARMIN wordmark, and the lanyard eye at
the top left corner.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/inreach_messenger_plus.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, screens as SC
for _m in (MAT, S, studio, SC):
    importlib.reload(_m)

ITEM = "inreach-messenger-plus"
W, H, D = 0.064, 0.078, 0.023


def build_model():
    S.clear_product()
    M = {
        "band": MAT.rubber("IM_Band", "#3a3d40", 0.7),
        "face": MAT.plastic("IM_Face", "#18191b", 0.5, 2600, 0.05),
        "back": MAT.plastic("IM_Back", "#202224", 0.55, 2600, 0.06),
        "glass": MAT.simple("IM_Glass", "#05070a", 0.22, coat=0.25),
        "scr": SC.lit("IM_Scr", "#0b0d0f", 0.6, coat=0.0),
        "stxt": MAT.emissive("IM_STxt", "#eef2f5", 2.6),
        "key": MAT.rubber("IM_Key", "#2b2d30", 0.6),
        "keytxt": MAT.simple("IM_KeyTxt", "#c9ccd0", 0.5),
        "cap": MAT.rubber("IM_Cap", "#5c5f63", 0.6),
        "red": MAT.rubber("IM_Red", "#c4262b", 0.55),
        "print": MAT.simple("IM_Print", "#d6d9dc", 0.5),
        "metal": MAT.metal("IM_Metal", "#a8abae", 0.3),
    }
    band = S.obj("IM_Band", S.rbox((W, D - 0.004, H), (0, 0, H / 2), 0.016, 1, 14), M["band"])
    S.soften(band, 0.004, 4, 30)
    fy = -(D - 0.004) / 2
    face = S.obj("IM_Face", S.rbox((W - 0.006, 0.004, H - 0.006), (0, fy - 0.0005, H / 2), 0.013, 1, 14), M["face"])
    S.soften(face, 0.0018, 3, 30)
    back = S.obj("IM_Back", S.rbox((W - 0.006, 0.004, H - 0.006), (0, -fy + 0.0005, H / 2), 0.013, 1, 14), M["back"])
    S.soften(back, 0.0018, 3, 30)
    fy -= 0.0025
    # display with a received message
    dz = 0.056
    S.obj("IM_Glass", S.rbox((0.034, 0.0006, 0.020), (0, fy, dz), 0.0025, 1, 6), M["glass"])
    sy = fy - 0.0004
    S.obj("IM_Scr", S.box_bm((0.027, 0.0002, 0.015), (0, sy, dz)), M["scr"], smooth=False)
    ty = sy - 0.0002
    S.text("IM_S1", "From: Home", "segoeuib.ttf", 0.0024, (-0.0125, ty, dz + 0.0040), M["stxt"])
    S.text("IM_S2", "All well here.", "segoeui.ttf", 0.0024, (-0.0125, ty, dz + 0.0008), M["stxt"])
    S.text("IM_S3", "Call Sun 20:00?", "segoeui.ttf", 0.0024, (-0.0125, ty, dz - 0.0024), M["stxt"])
    S.obj("IM_SBar", S.box_bm((0.027, 0.0002, 0.0007), (0, ty, dz - 0.0045)), M["stxt"], smooth=False)
    S.text("IM_S4", "Reply", "segoeuib.ttf", 0.0019, (0, ty, dz - 0.0066), M["stxt"], align="CENTER")
    S.text("IM_Logo", "GARMIN", "bahnschrift.ttf", 0.0042, (0, fy + 0.0002, dz + 0.0145), M["print"],
           align="CENTER", spacing=1.25)
    # OK key with up / down keys
    kz = 0.026
    ok = S.obj("IM_OK", S.cyl_bm(0.0068, 0.0022, (0, fy - 0.0006, kz), "Y", 48), M["key"])
    S.soften(ok, 0.0008, 2, 35)
    S.text("IM_OKT", "✓", "seguisym.ttf", 0.0060, (0, fy - 0.0019, kz - 0.0022), M["keytxt"], align="CENTER")
    for k, (sx, lbl) in enumerate(((-1, "▲"), (1, "▼"))):
        kk = S.obj(f"IM_Arr{k}", S.rbox((0.009, 0.0020, 0.0072), (sx * 0.0145, fy - 0.0005, kz), 0.0028, 1, 8),
                   M["key"])
        S.soften(kk, 0.0007, 2, 35)
        S.text(f"IM_ArrT{k}", lbl, "seguisym.ttf", 0.0032, (sx * 0.0145, fy - 0.0017, kz - 0.0011), M["keytxt"],
               align="CENTER")
    # SOS under a cap on the left edge, power key on the right edge
    cap = S.obj("IM_SOSCap", S.rbox((0.004, 0.012, 0.016), (-W / 2 - 0.0008, 0, 0.050), 0.0025, 0, 8), M["cap"])
    S.soften(cap, 0.0008, 2, 35)
    S.text("IM_SOS", "SOS", "segoeuib.ttf", 0.0026, (-W / 2 - 0.0029, 0.0, 0.048), M["red"], align="CENTER",
           facing="-X")
    pw = S.obj("IM_Power", S.rbox((0.003, 0.008, 0.010), (W / 2 + 0.0004, 0, 0.050), 0.0018, 0, 6), M["key"])
    S.soften(pw, 0.0006, 2, 35)
    # lanyard eye at the top left corner
    eye = S.obj("IM_Eye", S.rbox((0.012, 0.008, 0.008), (-W / 2 + 0.010, 0.002, H - 0.001), 0.0035, 1, 8), M["band"])
    S.cut(eye, S.cyl_bm(0.0022, 0.02, (-W / 2 + 0.010, 0.002, H + 0.0005), "Y", 24), "IM_Eye_cut")
    eye.rotation_euler = (0, 0, 0)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.62, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
