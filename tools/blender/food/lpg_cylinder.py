"""Alugas Travelmate 11 kg refillable aluminium LPG cylinder, hero model (item: data/items/food/lpg-cylinder.json).

Sizes: 300 mm diameter, about 575 mm to the top of the shell and 597-600 mm over the collar (one WebSearch:
Carbonzorro listing for the Travelmate; Berger and Fritz Berger give 30 x 59 cm for the plain 11 kg); 25-27.2 L,
5.5 kg empty in the item. Shape: a deep-drawn satin aluminium shell with elliptical heads, a pressed foot
ring with drain notches, a fixed bright aluminium collar with two hand openings, and the Travelmate
multivalve on the neck: brass body with the 80 % fill stop, a black handwheel on top, a side outlet with a
black cap, a filling point with a red dust cap and a level gauge reading in per cent. A plain white hazard
label with "LPG / 11 kg" stands in for the maker's sticker. Valve layout and label are estimates. No logo.

Built from scripted geometry (tools/blender/boxes.py from B16, gauges.py, shapes.py, materials.py). No
outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/lpg_cylinder.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, boxes as BX, gauges as G, parts as P
for _m in (MAT, S, studio, BX, G, P):
    importlib.reload(_m)

ITEM = "lpg-cylinder"
R = math.radians
RAD = 0.150
ZF = 0.040          # foot ring height (shell bottom sits inside it)
ZS = 0.440          # top of the straight wall
ZN = 0.522          # neck
RN = 0.034


def mats():
    return {
        "alu": BX.sheet_alu("AG_Alu", "#b3b6b9", 0.34, "Z", 0.08),
        "bright": BX.sheet_alu("AG_Bright", "#c4c7ca", 0.18, "Z", 0.05),
        "brass": MAT.metal("AG_Brass", "#b8964f", 0.28),
        "black": MAT.plastic("AG_Black", "#151617", 0.42, 2400, 0.05),
        "red": MAT.plastic("AG_Red", "#b0201a", 0.4, 2400, 0.04),
        "label": MAT.simple("AG_Label", "#eeeeea", 0.45),
        "ink": MAT.simple("AG_Ink", "#1b1c1e", 0.5),
        "face": MAT.simple("AG_Face", "#f2f2ee", 0.35),
        "lens": MAT.clear_plastic("AG_Lens", "#f4f6f7", 0.03),
        "orange": MAT.simple("AG_Orange", "#e0641c", 0.45),
    }


def shell(M):
    parts = []
    b = S.obj("AG_Shell", BX.bottle_body_bm(RAD, ZF - 0.030, ZS, ZN, RN, 0.36, 0.016), M["alu"])
    parts.append(b)
    ft = S.obj("AG_Foot", BX.ring_wall_bm(RAD - 0.010, 0.0, ZF + 0.012, 0.003, 0.003), M["alu"])
    for k in range(4):
        a = R(45 + 90 * k)
        S.cut(ft, S.rbox((0.030, 0.040, 0.020), (0, 0, 0), 0.008, 1, 6), f"AG_Notch{k}")
        c = ft.children[-1]
        c.location = ((RAD - 0.010) * math.cos(a), (RAD - 0.010) * math.sin(a), 0.004)
        c.rotation_euler = (0, 0, a + math.pi / 2)
    parts.append(ft)
    # fixed collar with two hand openings (left and right)
    cz0, cz1 = ZN - 0.030, 0.598
    col = S.obj("AG_Collar", BX.ring_wall_bm(0.112, cz0, cz1, 0.004, 0.005), M["bright"])
    S.cut(col, S.rbox((0.30, 0.090, 0.030), (0, 0, cz1 - 0.032), 0.014, 0, 8), "AG_Grips")
    parts.append(col)
    skirt = S.obj("AG_Skirt", S.lathe_bm([(0.070, ZN - 0.030), (0.110, ZN - 0.052), (0.110, ZN - 0.030),
                                          (0.072, ZN - 0.018)], (0, 0, 0), 96, caps=False), M["bright"])
    parts.append(skirt)
    # label
    lb = P.band_label("AG_Label", RAD, 0.130, 0.200, M["label"], arc_deg=62, a0_deg=28)
    parts.append(lb)
    t1 = S.text("AG_T1", "LPG", "arialbd.ttf", 0.050, (0, -RAD - 0.0006, 0.272), M["ink"], align="CENTER")
    t2 = S.text("AG_T2", "PROPANE  11 kg", "arialbd.ttf", 0.0150, (0, -RAD - 0.0006, 0.246), M["ink"], align="CENTER")
    band = S.plate("AG_Band", 0.090, 0.012, (0, -RAD - 0.0004, 0.222), M["orange"], facing="-Y")
    out = []
    for o in (t1, t2, band):
        out.append(S.wrap_cyl(o, RAD + 0.0006, 0, 0, 28))
    parts += out
    return parts


def valve(M):
    parts = []
    z = ZN + 0.016
    hexb = S.obj("AG_VHex", S.cyl_bm(0.026, 0.016, (0, 0, z + 0.008), "Z", 6), M["brass"])
    S.soften(hexb, 0.001, 2, 25)
    body = S.obj("AG_VBody", S.rbox((0.040, 0.034, 0.036), (0, 0, z + 0.034), 0.008, 2, 6), M["brass"])
    S.soften(body, 0.0015, 2, 30)
    stem = S.obj("AG_Stem", S.cyl_bm(0.006, 0.014, (0, 0, z + 0.056), "Z", 20), M["brass"])
    parts += [hexb, body, stem]
    parts.append(BX.handwheel("AG_Wheel", 0.026, 0.016, (0, 0, z + 0.058), M["black"], ribs=16))
    # side outlet with black cap (toward +X)
    ol = S.obj("AG_Outlet", S.cyl_bm(0.009, 0.030, (0.033, 0, z + 0.032), "X", 24), M["brass"])
    oc = S.obj("AG_OutCap", S.cyl_bm(0.0125, 0.018, (0.052, 0, z + 0.032), "X", 32), M["black"])
    S.soften(oc, 0.001, 2, 30)
    # filling point with red dust cap (toward -X)
    fl = S.obj("AG_Fill", S.cyl_bm(0.011, 0.026, (-0.031, 0, z + 0.030), "X", 6), M["brass"])
    S.soften(fl, 0.0008, 2, 25)
    fc = S.obj("AG_FillCap", S.cyl_bm(0.014, 0.014, (-0.050, 0, z + 0.030), "X", 32), M["red"])
    S.soften(fc, 0.001, 2, 30)
    parts += [ol, oc, fl, fc]
    # level gauge on the front, facing up and forward
    gz = z + 0.040
    gh = S.obj("AG_GaugeBody", S.cyl_bm(0.024, 0.014, (0, 0, -0.007), "Z", 48), M["black"])
    S.soften(gh, 0.0012, 2, 30)
    dial = G.dial("AG_G", {"ink": M["ink"], "red": M["red"], "face": M["face"]}, 0.019, 0.0005, (0, 100, 25, 5, "%"),
                  needle_at=62)
    lens = S.obj("AG_GLens", S.cyl_bm(0.020, 0.003, (0, 0, 0.0018), "Z", 48), M["lens"])
    g = S.group("AG_Gauge", [gh, lens] + list(dial), (0, -0.034, gz), (R(-55), 0, 0))
    parts.append(g)
    return parts


def build_model():
    S.clear_product()
    M = mats()
    shell(M)
    valve(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.0)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.70, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
