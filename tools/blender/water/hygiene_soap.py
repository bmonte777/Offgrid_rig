"""Multi-purpose biodegradable soap, hero model (item: data/items/water/hygiene-soap.json).

Sea to Summit Wilderness Wash 250 ml, about 80 x 40 x 140 mm (item). Quantity is two bottles; one is
shown, as the rules ask. Modelled as a flat oval squeeze bottle in translucent natural polyethylene
with the pale green soap showing through, a dark flip-top cap, and a wrap-round front label. Bottle
proportions, colours and the cap are estimates. The label is generic, not the maker's artwork
("BIODEGRADABLE WASH", "BODY · HAIR · DISHES · LAUNDRY", "250 ml"); no logo.

Built from scripted geometry (hygiene.py bottle loft, flip cap, wrapped prints; soft.py gloss print).
No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/hygiene_soap.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, hygiene as HY
for _m in (MAT, S, studio, SF, HY):
    importlib.reload(_m)

ITEM = "hygiene-soap"
R = math.radians
W, D, H = 0.074, 0.038, 0.114        # body to the top of the neck; the cap adds 26 mm (140 mm overall)
NECK_R = 0.0125
CAP_H = 0.026


def mats():
    return {
        "hdpe": HY.hdpe("HS_HDPE", "#e9ece4", 0.30, 0.62),
        "soap": HY.liquid("HS_Soap", "#b9d39a"),
        "cap": MAT.plastic("HS_Cap", "#1f3a2c", 0.36, 2600, 0.03),
        "line": MAT.simple("HS_Line", (0.02, 0.03, 0.025, 1), 0.6),
        "label": SF.gloss_print("HS_Label", "#f4f3ec", 0.35, 0.25),
        "band": SF.gloss_print("HS_Band", "#2f6b48", 0.33, 0.25),
        "ink": MAT.simple("HS_Ink", MAT.srgb("#1d2a22"), 0.5),
        "ink_w": MAT.simple("HS_InkW", MAT.srgb("#f4f3ec"), 0.5),
    }


def build_model():
    S.clear_product()
    M = mats()
    st = HY.bottle_stations(W, D, H, NECK_R, neck_h=0.010, base_r=0.005, shoulder=0.24, p=0.78, waist=0.03)
    body = S.obj("HS_Body", HY.oval_bottle_bm(st), M["hdpe"])
    soap = S.obj("HS_Soap", HY.liquid_bm(st, 0.088), M["soap"])
    parts = [body, soap]
    # neck thread ring under the cap
    parts.append(S.obj("HS_NeckRing", S.cyl_bm(NECK_R + 0.0012, 0.002, (0, 0, H - 0.001), "Z", 48), M["hdpe"]))
    parts += HY.flip_cap("HS_Cap", NECK_R + 0.0035, CAP_H, H, M["cap"], M["line"], ry=NECK_R + 0.0035)
    # wrap-round label on the front face
    yf = -D / 2 - 0.004
    lab = HY.front_plate("HS_Label", 0.062, 0.062, (0, yf, 0.046), M["label"], cuts=30, r=0.003)
    band = HY.front_plate("HS_Band", 0.062, 0.016, (0, yf - 0.0003, 0.023), M["band"], cuts=30)
    HY.wrap_print(lab, body, 0.0002)
    HY.wrap_print(band, body, 0.0004)
    parts += [lab, band]
    lines = [("BIODEGRADABLE", 0.0068, 0.067, "ink", "arialbd.ttf"), ("WASH", 0.0125, 0.054, "ink", "arialbd.ttf"),
             ("BODY · HAIR · DISHES · LAUNDRY", 0.0029, 0.043, "ink", "arial.ttf"),
             ("CONCENTRATED · FRAGRANCE FREE", 0.0026, 0.037, "ink", "arial.ttf"),
             ("250 ml", 0.0058, 0.0215, "ink_w", "arialbd.ttf")]
    for k, (txt, size, z, mat, font) in enumerate(lines):
        t = S.text(f"HS_Text{k}", txt, font, size, (0, yf - 0.001, z), M[mat], align="CENTER", extrude=0.0,
                   facing="-Y", valign="CENTER")
        HY.wrap_print(t, body, 0.0006)
        parts.append(t)
    S.group("HS_Bottle", parts, (0, 0, 0), (0, 0, R(-8)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=20)
    studio.fit_frame(0.60, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
