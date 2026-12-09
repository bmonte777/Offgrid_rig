"""HeartSine samaritan PAD 350P semi-automatic defibrillator (AED), hero model
(item: data/items/comms/aed.json).

Size: 200 x 184 x 48 mm (H x W x D; pick.dimensions_mm).
Built from the HeartSine photos: rounded charcoal case with the light-grey front panel, the
samaritan PAD name, the ON/OFF key at the top left, the status indicator, the pad-placement picture
(torso with two pads) in the middle, the orange heart shock key with the lightning bolt, the speaker
holes, and the teal Pad-Pak electrode and battery cartridge in the bottom with its green PULL tab.
The panel print is simplified. Standing on its base, face toward the camera.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/aed.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, radio as RD
for _m in (MAT, S, studio, RD):
    importlib.reload(_m)

ITEM = "aed"
W, D, H = 0.184, 0.048, 0.200
FY = -D / 2


def build_model():
    S.clear_product()
    M = {
        "case": MAT.plastic("AE_Case", "#222427", 0.62, 2600, 0.06),
        "panel": MAT.plastic("AE_Panel", "#b8bbbe", 0.5, 2800, 0.03),
        "white": MAT.simple("AE_White", "#eeeeec", 0.5),
        "ink": MAT.simple("AE_Ink", "#1c1d1f", 0.5),
        "grey": MAT.simple("AE_Grey", "#6d7074", 0.5),
        "teal": MAT.plastic("AE_Teal", "#0e6a62", 0.52, 2600, 0.04),
        "green": MAT.plastic("AE_Green", "#2d8a2e", 0.5, 2400, 0.03),
        "orange": MAT.plastic("AE_Orange", "#c2440a", 0.5, 2400, 0.03),
        "pad": MAT.simple("AE_Pad", "#5d6064", 0.5),
        "skin": MAT.simple("AE_Skin", "#d9d6cf", 0.5),
        "dark": MAT.simple("AE_Dark", "#111213", 0.6),
        "led": MAT.emissive("AE_Led", "#35ff6a", 2.0),
        "key": MAT.rubber("AE_Key", "#2b2d30", 0.55),
        "red": MAT.simple("AE_Red", "#9b140c", 0.5),
    }
    body = S.obj("AE_Body", S.rbox((W, D, H), (0, 0, H / 2), 0.034, 1, 16), M["case"])
    S.soften(body, 0.006, 4, 30)
    # light-grey front panel
    pnl = S.obj("AE_Panel", S.rbox((W - 0.016, 0.004, 0.140), (0, FY - 0.001, 0.123), 0.026, 1, 14), M["panel"])
    S.soften(pnl, 0.0015, 3, 30)
    py = FY - 0.0032
    S.text("AE_Name", "samaritan® PAD", "segoeuib.ttf", 0.0105, (-0.060, py, 0.172), M["ink"])
    S.text("AE_Model", "350P", "segoeuib.ttf", 0.0080, (0.050, py, 0.172), M["ink"])
    S.text("AE_Brand", "HeartSine", "segoeui.ttf", 0.0060, (-0.060, py, 0.162), M["grey"])
    # ON/OFF key top left with the power symbol, status indicator top right
    on = S.obj("AE_On", S.cyl_bm(0.0095, 0.004, (-0.064, FY - 0.004, 0.140), "Y", 48), M["green"])
    S.soften(on, 0.0012, 2, 30)
    S.text("AE_OnSym", "⏻", "seguisym.ttf", 0.0110, (-0.064, FY - 0.0062, 0.1365), M["white"], align="CENTER")
    S.text("AE_OnT", "ON / OFF", "segoeuib.ttf", 0.0040, (-0.064, py, 0.1245), M["ink"], align="CENTER")
    S.obj("AE_Status", S.cyl_bm(0.0030, 0.0012, (0.064, FY - 0.0036, 0.145), "Y", 24), M["led"])
    S.text("AE_StatT", "STATUS", "segoeuib.ttf", 0.0034, (0.064, py, 0.135), M["ink"], align="CENTER")
    # pad-placement picture: white card, torso, two pads
    S.plate("AE_Card", 0.074, 0.060, (0, py, 0.132), M["white"], r=0.006)
    cy = py - 0.0003
    tor = S.obj("AE_Torso", S.cyl_bm(0.022, 0.0004, (0, 0, 0), "Y", 48), M["skin"])
    tor.scale = (0.80, 1, 1.18)
    tor.location = (0, cy, 0.128)
    S.obj("AE_Head", S.cyl_bm(0.0068, 0.0004, (0, cy, 0.1595), "Y", 32), M["skin"])
    for k, (x, z, rz) in enumerate(((-0.009, 0.141, 0.0), (0.011, 0.118, 0.5))):
        p = S.obj(f"AE_Pad{k}", S.rbox((0.012, 0.0005, 0.016), (0, 0, 0), 0.002, 1, 6), M["pad"])
        p.location = (x, cy - 0.0004, z)
        p.rotation_euler = (0, rz, 0)
    S.tube("AE_Lead0", [(-0.009, cy - 0.0006, 0.149), (-0.024, cy - 0.0006, 0.150), (-0.030, cy - 0.0006, 0.136)],
           0.0006, M["ink"])
    S.tube("AE_Lead1", [(0.016, cy - 0.0006, 0.112), (0.027, cy - 0.0006, 0.110), (0.031, cy - 0.0006, 0.124)],
           0.0006, M["ink"])
    S.text("AE_Step", "1   2   3", "segoeuib.ttf", 0.0040, (0, cy, 0.104), M["grey"], align="CENTER")
    # orange heart shock key with the lightning bolt
    S.obj("AE_ShockRim", S.rbox((0.040, 0.0016, 0.036), (0, FY - 0.0040, 0.078), 0.012, 1, 10), M["case"])
    heart = S.text("AE_Heart", "♥", "seguisym.ttf", 0.066, (0, FY - 0.0060, 0.0610), M["orange"], align="CENTER",
                   extrude=0.0012)
    heart.data.bevel_depth = 0.0006
    S.text("AE_Bolt", "⚡", "seguisym.ttf", 0.022, (0, FY - 0.0078, 0.0690), M["white"], align="CENTER")
    S.text("AE_ShockT", "SHOCK", "segoeuib.ttf", 0.0040, (0, py, 0.0565), M["ink"], align="CENTER")
    # speaker holes either side of the shock key
    for sx in (-1, 1):
        RD.grille(f"AE_Spk{sx}", sx * 0.058, 0.078, py + 0.0001, 0.022, 0.022, 0.0034, 0.0008, M["dark"],
                  round_=True)
    # teal Pad-Pak cartridge in the bottom with the green pull tab
    pk = S.obj("AE_PadPak", S.rbox((W - 0.014, D + 0.002, 0.046), (0, 0, 0.026), 0.022, 1, 14), M["teal"])
    S.soften(pk, 0.004, 3, 30)
    S.obj("AE_PakSeam", S.box_bm((W - 0.020, D + 0.0026, 0.0012), (0, 0, 0.0495)), M["dark"])
    tab = S.obj("AE_Tab", S.rbox((0.052, 0.008, 0.026), (0, FY - 0.004, 0.026), 0.006, 1, 8), M["green"])
    S.soften(tab, 0.0015, 3, 30)
    S.text("AE_Pull", "PULL", "segoeuib.ttf", 0.0070, (0, FY - 0.0082, 0.0235), M["white"], align="CENTER")
    S.text("AE_Pak", "Pad-Pak", "segoeuib.ttf", 0.0058, (0.060, FY - 0.0011, 0.020), M["white"], align="CENTER")
    S.text("AE_Adult", "ADULT", "segoeuib.ttf", 0.0040, (-0.060, FY - 0.0011, 0.021), M["white"], align="CENTER")


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.60, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
