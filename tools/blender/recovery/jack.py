"""ARB Hydraulic Jack (1060001), hero model (item: data/items/recovery/jack.json).

pick.dimensions_mm: 890 mm compressed height (1,432 mm extended). Built from retailer descriptions
(one WebSearch: rotating foot that pivots to suit the ground, nine hooking points up the body for the
adjustable lifting hook, high-mounted top-pivot pump handle, two-stage release lever) and product
photos: a 6061-T6 aluminium body extrusion in natural anodising with the nine hook slots, black
pump head with the handle socket and red release lever, the black lifting hook (nose) on the body,
the pivoting black foot, and the pump handle stowed along the right side with its foam grip. Body section
(about 72 x 58 mm), head and foot sizes are estimates. Shown standing, compressed.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/jack.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "jack"
H = 0.890
BW, BD = 0.072, 0.058            # body extrusion
FOOT_H = 0.060
HEAD_H = 0.115
Z0, Z1 = FOOT_H, H - HEAD_H      # body extent


def mats():
    return {
        "alu": MAT.anodised("JK_Alu", "#b9bcbf", 0.3),
        "black": MAT.powder_coat("JK_Black", "#141516", 0.42),
        "steel": MAT.metal("JK_Steel", "#a9acaf", 0.3),
        "chrome": MAT.metal("JK_Chrome", "#d6d8da", 0.1),
        "red": MAT.plastic("JK_Red", "#b8141a", 0.38, 2400, 0.04),
        "foam": MAT.rubber("JK_Foam", "#1a1b1c", 0.9),
        "label": MAT.plastic("JK_Label", "#111213", 0.35, 2600, 0.02),
        "white": MAT.simple("JK_White", "#eef0f2", 0.45),
        "redp": MAT.simple("JK_RedPrint", "#c8161d", 0.45),
        "hole": MAT.simple("JK_Hole", (0.01, 0.01, 0.011, 1), 0.7),
    }


def body(M):
    b = S.obj("JK_Body", S.rbox((BW, BD, Z1 - Z0), (0, 0, (Z0 + Z1) / 2), 0.008, 2, 6), M["alu"])
    S.soften(b, 0.0015, 2, 30)
    # nine hook slots up the front face
    cuts = []
    for k in range(9):
        z = Z0 + 0.150 + k * 0.058
        cuts.append(S.rbox((0.034, 0.02, 0.016), (0, -BD / 2, z), 0.006, 1, 6))
    S.cut(b, S.merge_bm(cuts), "JK_Slots_cut")
    S.obj("JK_SlotBack", S.box_bm((0.036, 0.002, Z1 - Z0 - 0.1), (0, -BD / 2 + 0.008, (Z0 + Z1) / 2)), M["hole"])
    # side grooves of the extrusion
    for sx in (-1, 1):
        for dy in (-0.014, 0.014):
            S.obj(f"JK_Groove_{sx}{dy}", S.box_bm((0.0012, 0.0035, Z1 - Z0 - 0.012),
                                                  (sx * BW / 2, dy, (Z0 + Z1) / 2)), M["hole"])


def head(M):
    z = Z1 + HEAD_H / 2
    h = S.obj("JK_Head", S.rbox((0.100, 0.088, HEAD_H), (0, 0.004, z), 0.014, 2, 8), M["black"])
    S.soften(h, 0.003, 3, 30)
    # top ram cap and pivot ears for the handle
    cap = S.obj("JK_Cap", S.cyl_bm(0.030, 0.014, (0, 0.004, H - 0.004), "Z", 48), M["chrome"])
    S.soften(cap, 0.0015, 2, 30)
    for sx in (-1, 1):
        e = S.obj(f"JK_Ear_{sx}", S.rbox((0.008, 0.050, 0.050), (sx * 0.030, 0.040, H - 0.020), 0.012, 0, 8),
                  M["black"])
        S.soften(e, 0.0015, 2, 30)
    S.obj("JK_Pivot", S.cyl_bm(0.0065, 0.078, (0, 0.050, H - 0.020), "X", 24), M["steel"])
    # handle socket sleeve pointing back
    S.obj("JK_Socket", S.cyl_bm(0.017, 0.060, (0, 0.078, H - 0.020), "Y", 40), M["black"])
    # release lever (red) on the right side of the head
    lv = S.obj("JK_Lever", S.rbox((0.008, 0.016, 0.062), (0, 0, -0.026), 0.006, 0, 6), M["red"])
    lv.location = (BW / 2 + 0.018, -0.010, Z1 + 0.066)      # hangs from its hub, swung forward
    lv.rotation_euler = (math.radians(-20), 0, 0)
    S.soften(lv, 0.0015, 2, 30)
    S.obj("JK_LeverHub", S.cyl_bm(0.010, 0.012, (BW / 2 + 0.008, -0.010, Z1 + 0.066), "X", 32), M["steel"])
    # label on the head front
    y = -0.040 - 0.0003
    S.text("JK_Brand", "ARB", "arialbd.ttf", 0.030, (0, y, Z1 + 0.050), M["redp"], align="CENTER",
           extrude=0.0002, spacing=1.05)


def foot(M):
    f = S.obj("JK_Foot", S.rbox((0.170, 0.125, 0.020), (0, 0.004, 0.010), 0.030, 2, 10), M["black"])
    S.soften(f, 0.004, 3, 30)
    # tread grooves on the foot top
    for k in range(5):
        S.obj(f"JK_FootRib_{k}", S.rbox((0.150, 0.006, 0.004), (0, -0.040 + k * 0.020, 0.0215), 0.002, 0, 4),
              M["black"])
    # pivot knuckle joining foot and body
    kn = S.obj("JK_Knuckle", S.rbox((0.060, 0.070, 0.044), (0, 0.004, 0.040), 0.010, 0, 8), M["black"])
    S.soften(kn, 0.002, 2, 30)
    S.obj("JK_KnPin", S.cyl_bm(0.008, 0.078, (0, 0.004, 0.036), "Y", 24), M["steel"])


def hook(M):
    """Adjustable lifting hook (nose) on the body, engaged in the third slot."""
    z = Z0 + 0.150 + 2 * 0.058
    c = S.obj("JK_HookCollar", S.rbox((BW + 0.018, BD + 0.018, 0.080), (0, 0, z), 0.010, 2, 8), M["black"])
    S.cut(c, S.rbox((BW + 0.001, BD + 0.001, 0.2), (0, 0, z), 0.008, 2, 6), "JK_HookIn_cut")
    S.soften(c, 0.002, 2, 30)
    n = S.obj("JK_Nose", S.rbox((0.056, 0.080, 0.022), (0, -BD / 2 - 0.045, z - 0.025), 0.008, 2, 8), M["black"])
    S.soften(n, 0.002, 2, 30)
    lip = S.obj("JK_Lip", S.rbox((0.056, 0.014, 0.034), (0, -BD / 2 - 0.079, z - 0.006), 0.006, 0, 6), M["black"])
    S.soften(lip, 0.002, 2, 30)
    # gusset under the nose
    g = S.obj("JK_Gusset", S.box_bm((0.012, 0.050, 0.040), (0, -BD / 2 - 0.030, z - 0.054)), M["black"])
    for v in g.data.vertices:
        if v.co.z < z - 0.054 and v.co.y < -BD / 2 - 0.030:
            v.co.y = -BD / 2 - 0.006
    S.soften(g, 0.0015, 2, 30)


def handle(M):
    """Pump handle stowed along the right side of the body, foam grip down."""
    x = BW / 2 + 0.020
    S.obj("JK_Handle", S.cyl_bm(0.0125, 0.560, (x, 0.012, 0.380), "Z", 40), M["steel"])
    gr = S.obj("JK_Grip", S.cyl_bm(0.018, 0.200, (x, 0.012, 0.190), "Z", 40), M["foam"])
    S.soften(gr, 0.004, 3, 30)
    S.obj("JK_GripEnd", S.cyl_bm(0.016, 0.010, (x, 0.012, 0.087), "Z", 32), M["black"])
    for z in (0.250, 0.610):      # stow clips
        cl = S.obj(f"JK_Clip_{z}", S.rbox((0.034, 0.024, 0.018), (x - 0.010, 0.012, z), 0.006, 2, 6), M["black"])
        S.soften(cl, 0.0015, 2, 30)


def label(M):
    y = -BD / 2 - 0.0002
    z = Z0 + 0.150 + 9 * 0.058 + 0.008
    S.plate("JK_Label", 0.050, 0.030, (0, y, z + 0.015), M["label"], r=0.003)
    S.text("JK_LabelTxt", "2000 KG", "bahnschrift.ttf", 0.0075, (0, y - 0.0003, z + 0.012), M["white"],
           align="CENTER")
    S.text("JK_LabelTxt2", "HYDRAULIC JACK", "bahnschrift.ttf", 0.0042, (0, y - 0.0003, z + 0.022), M["white"],
           align="CENTER")


def build_model():
    S.clear_product()
    M = mats()
    body(M)
    head(M)
    foot(M)
    hook(M)
    handle(M)
    label(M)
    S.group("JK", [o for o in S.prod_coll().objects if o.parent is None], (0, 0, 0), (0, 0, math.radians(-18)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    build_model()
    studio.frame_camera((0.20, 0.20, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
