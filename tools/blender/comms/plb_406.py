"""Ocean Signal rescueME PLB1 406 MHz personal locator beacon, hero model
(item: data/items/comms/plb-406.json).

77 x 51 x 32.5 mm (pick.dimensions_mm), standing upright with the face toward the camera.
Built from the Ocean Signal product photos: compact black rubberised body, the yellow antenna flap
that wraps over the top and down the upper front (the antenna is folded under it until deployed),
the clear strobe lens at the top, the ON button under a spring-loaded orange guard and the small
TEST key on the lower front, the rescueME / PLB1 marking, and the belt clip on the back.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/plb_406.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "plb-406"
W, H, D = 0.051, 0.077, 0.0325


def build_model():
    S.clear_product()
    M = {
        "body": MAT.plastic("PL_Body", "#1c1d1f", 0.62, 2600, 0.07),
        "rub": MAT.rubber("PL_Rub", "#232426", 0.75),
        "yellow": MAT.plastic("PL_Yellow", "#d49c00", 0.56, 2400, 0.04),
        "orange": MAT.plastic("PL_Orange", "#e0561b", 0.45, 2400, 0.04),
        "lens": MAT.clear_plastic("PL_Lens", "#f4f6f7", 0.08),
        "led": MAT.simple("PL_Led", "#cfd3d6", 0.25, metallic=0.6),
        "key": MAT.rubber("PL_Key", "#2c2e31", 0.6),
        "dark": MAT.simple("PL_Dark", "#121314", 0.5),
        "white": MAT.simple("PL_White", "#e9ecee", 0.5),
        "clip": MAT.plastic("PL_Clip", "#161718", 0.5, 2600, 0.05),
    }
    body = S.obj("PL_Body", S.rbox((W, D, H - 0.006), (0, 0, (H - 0.006) / 2), 0.010, 1, 12), M["body"])
    S.soften(body, 0.0035, 3, 30)
    # rubber side bands
    for k, sx in enumerate((-1, 1)):
        b = S.obj(f"PL_Band{k}", S.rbox((0.003, D - 0.008, 0.034), (sx * (W / 2 - 0.0002), 0, 0.022), 0.0014, 2, 6),
                  M["rub"])
        S.soften(b, 0.0012, 2, 30)
    fy = -D / 2
    # yellow antenna flap: over the top and down the upper front
    top = S.obj("PL_FlapTop", S.rbox((W - 0.004, D - 0.010, 0.006), (0, -0.003, H - 0.006), 0.008, 1, 10), M["yellow"])
    S.soften(top, 0.002, 3, 30)
    front = S.obj("PL_FlapFront", S.rbox((W - 0.006, 0.004, 0.032), (0, fy - 0.0008, H - 0.022), 0.006, 1, 10),
                  M["yellow"])
    S.soften(front, 0.0015, 3, 30)
    S.text("PL_Name", "rescueME", "segoeuib.ttf", 0.0062, (0, fy - 0.0029, H - 0.019), M["dark"], align="CENTER")
    S.text("PL_Model", "PLB1", "bahnschrift.ttf", 0.0042, (0, fy - 0.0029, H - 0.028), M["dark"], align="CENTER",
           spacing=1.2)
    S.text("PL_Lift", "LIFT  ▲", "seguisym.ttf", 0.0024, (0, fy - 0.0029, H - 0.0335), M["dark"], align="CENTER")
    # strobe lens at the top rear
    S.obj("PL_LensBase", S.cyl_bm(0.0078, 0.003, (0.0, 0.0085, H - 0.0045), "Z", 40), M["body"])
    S.obj("PL_LED", S.cyl_bm(0.0030, 0.002, (0.0, 0.0085, H - 0.0025), "Z", 24), M["led"])
    S.soften(S.obj("PL_Lens", S.cyl_bm(0.0072, 0.006, (0.0, 0.0085, H - 0.0005), "Z", 40, r2=0.0050), M["lens"]),
             0.0018, 3, 30)
    # ON button under the orange guard, TEST key
    gz = 0.020
    guard = S.obj("PL_Guard", S.rbox((0.026, 0.006, 0.016), (-0.004, fy - 0.002, gz), 0.004, 1, 8), M["orange"])
    S.soften(guard, 0.0012, 3, 30)
    S.cut(guard, S.rbox((0.018, 0.010, 0.010), (-0.004, fy - 0.004, gz + 0.001), 0.003, 1, 8), "PL_Guard_cut")
    S.obj("PL_OnKey", S.rbox((0.016, 0.003, 0.008), (-0.004, fy - 0.001, gz + 0.001), 0.003, 1, 8), M["key"])
    S.text("PL_ON", "ON", "segoeuib.ttf", 0.0034, (-0.004, fy - 0.0027, gz - 0.0005), M["white"], align="CENTER")
    t = S.obj("PL_Test", S.cyl_bm(0.0034, 0.0016, (0.017, fy - 0.0005, gz + 0.001), "Y", 32), M["key"])
    S.soften(t, 0.0005, 2, 35)
    S.text("PL_TestT", "TEST", "segoeuib.ttf", 0.0018, (0.017, fy - 0.0002, gz - 0.0065), M["white"], align="CENTER")
    S.text("PL_Freq", "406 MHz  PLB", "segoeui.ttf", 0.0024, (0, fy - 0.0002, 0.0055), M["white"], align="CENTER")
    # belt clip on the back
    clip = S.obj("PL_Clip", S.rbox((0.026, 0.004, 0.050), (0, D / 2 + 0.003, 0.034), 0.006, 1, 8), M["clip"])
    S.soften(clip, 0.0012, 2, 30)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.58, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
