"""PAJ GPS Power Finder 4G vehicle tracker, hero model (item: data/items/comms/gps-tracker.json).

pick.dimensions_mm is null; 110 x 70 x 31 mm from the PAJ manual and a retailer listing (one
WebSearch). Lying flat with the top face up and one long side toward the camera.
Built from the PAJ product photos: black IP65 box with a matt textured top and a slightly glossier
lower shell, the PAJ GPS wordmark and the 4G mark on the top, the status LED window, the rubber
plug over the charging port on the short end, and the four magnet discs in the base (modelled, hidden
under the box in this view).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/gps_tracker.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "gps-tracker"
L, W, H = 0.110, 0.070, 0.031


def build_model():
    S.clear_product()
    M = {
        "shell": MAT.plastic("PJ_Shell", "#18191b", 0.48, 2600, 0.05),
        "top": MAT.plastic("PJ_Top", "#1d1e20", 0.66, 1800, 0.12),
        "seal": MAT.rubber("PJ_Seal", "#2a2b2d", 0.75),
        "print": MAT.simple("PJ_Print", "#e4e7ea", 0.5),
        "red": MAT.simple("PJ_Red", "#d2232a", 0.45),
        "lens": MAT.simple("PJ_Lens", "#0a1a10", 0.08, coat=0.6),
        "led": MAT.emissive("PJ_Led", "#33d36a", 3.0),
        "mag": MAT.metal("PJ_Mag", "#8e9194", 0.35),
        "plug": MAT.rubber("PJ_Plug", "#151617", 0.7),
    }
    lo = S.obj("PJ_Lower", S.rbox((L, W, H * 0.55), (0, 0, H * 0.275 + 0.001), 0.012, 2, 12), M["shell"])
    S.soften(lo, 0.0025, 3, 30)
    S.obj("PJ_Seal", S.rbox((L - 0.003, W - 0.003, 0.0016), (0, 0, H * 0.55 + 0.001), 0.0105, 2, 12), M["seal"])
    up = S.obj("PJ_Upper", S.rbox((L - 0.002, W - 0.002, H * 0.45), (0, 0, H * 0.55 + 0.001 + H * 0.225),
                                  0.011, 2, 12), M["top"])
    S.soften(up, 0.0055, 4, 30)
    tz = H + 0.0012
    # top marking, LED window
    S.text("PJ_Logo", "PAJ", "bahnschrift.ttf", 0.014, (-0.040, -0.006, tz), M["print"], facing="+Z", spacing=1.1)
    S.text("PJ_Gps", "GPS", "bahnschrift.ttf", 0.0090, (-0.0105, -0.006, tz), M["red"], facing="+Z", spacing=1.1)
    S.text("PJ_Model", "POWER Finder 4G", "segoeuib.ttf", 0.0050, (-0.040, -0.018, tz), M["print"], facing="+Z")
    S.obj("PJ_LensWin", S.rbox((0.012, 0.005, 0.0006), (0.036, 0.018, tz - 0.0002), 0.0024, 2, 8), M["lens"])
    S.obj("PJ_Led", S.cyl_bm(0.0010, 0.0004, (0.033, 0.018, tz + 0.0002), "Z", 16), M["led"])
    # charging port plug on the +X end
    pl = S.obj("PJ_Plug", S.rbox((0.003, 0.016, 0.008), (L / 2 + 0.0008, 0, H * 0.5), 0.003, 0, 8), M["plug"])
    S.soften(pl, 0.0008, 2, 30)
    S.obj("PJ_Tab", S.rbox((0.0035, 0.006, 0.004), (L / 2 + 0.0016, 0.010, H * 0.5), 0.0015, 0, 6), M["plug"])
    # magnet discs in the base
    for k, (x, y) in enumerate(((-0.030, -0.016), (0.030, -0.016), (-0.030, 0.016), (0.030, 0.016))):
        S.obj(f"PJ_Mag{k}", S.cyl_bm(0.0095, 0.0018, (x, y, 0.0009), "Z", 48), M["mag"])
    # gently turned so the logo reads
    S.group("PJ_All", [o for o in S.prod_coll().objects], rot=(0, 0, math.radians(-8)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.62, 0.70)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
