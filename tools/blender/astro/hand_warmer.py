"""Celestron FireCel rechargeable hand warmer, hero model (item: data/items/astro/hand-warmer.json).

From the item: 2,500 mAh, 3 h at 43 C, a 5 V / 500 mA USB output, 148 g. The item gives no size; the
model is about 60 x 25 x 90 mm, an estimate from maker photos (it fits in a palm). Shape from maker
photos: a rounded pebble-shaped body in an olive-green soft-touch shell, a black face panel on the front,
a frosted clear torch lens across the top end, a push button on the side and a USB port in the base.
Shown standing on its base, face to the camera. Button and port positions are estimates; the printed
logos are left off.

Built from scripted geometry (shapes.py, materials.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/hand_warmer.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "hand-warmer"
R = math.radians
W, D, H = 0.060, 0.025, 0.090
ZC = H / 2


def mats():
    return {
        "shell": MAT.rubber("HW_Shell", "#56603f", 0.62),
        "face": MAT.plastic("HW_Face", "#141516", 0.34, 2600, 0.03),
        "lens": MAT.clear_plastic("HW_Lens", "#eef0f0", 0.62),
        "led": MAT.emissive("HW_Led", "#fff6e0", 0.0),
        "reflector": MAT.plastic("HW_Refl", "#e4e5e3", 0.4, 2600, 0.02),
        "btn": MAT.rubber("HW_Btn", "#3e4630", 0.55),
        "hole": MAT.simple("HW_Hole", "#050505", 0.9),
        "print": MAT.simple("HW_Print", "#c9ccc4", 0.5),
    }


def pebble_bm(w, h, d, zc, p=0.62, n=64):
    """Rounded pebble: superellipse outlines (front view) lofted through the thickness with a rounded
    edge profile."""
    rings = []
    k = 8
    for i in range(k + 1):
        t = -1 + 2 * i / k
        y = t * d / 2
        s = math.sqrt(max(0.0, 1 - abs(t) ** 2.6)) ** 0.55
        s = 0.80 + 0.20 * s
        rings.append(S.superellipse(0, zc, w / 2 * s, h / 2 * (0.94 + 0.06 * s), n, p, "XZ", y))
    return S.loft_bm(rings)


def build_model():
    S.clear_product()
    M = mats()
    body = S.obj("HW_Body", pebble_bm(W, H, D, ZC), M["shell"])
    # black face panel, slightly proud of the front, toward the lower part
    face = S.obj("HW_Face", S.loft_bm([S.superellipse(0, ZC - 0.006, 0.0240, 0.0315, 64, 0.62, "XZ", -D / 2 + 0.0016),
                                       S.superellipse(0, ZC - 0.006, 0.0235, 0.0310, 64, 0.62, "XZ", -D / 2 - 0.0006)]), M["face"])
    S.sharpen(face, 50)
    # torch lens across the top end: a frosted half-capsule set into the shell
    zl = H - 0.007
    S.cut(body, S.cyl_bm(0.0112, 0.036, (0, 0, zl), "X", 64), "HW_LensSeat")
    lens = S.obj("HW_Lens", S.cyl_bm(0.0110, 0.0355, (0, 0, zl), "X", 64), M["lens"])
    S.soften(lens, 0.005, 5, 30)
    S.obj("HW_Refl", S.cyl_bm(0.0060, 0.024, (0, 0, zl - 0.002), "X", 32), M["reflector"])
    for k, x in enumerate((-0.007, 0.0, 0.007)):
        S.obj(f"HW_LedChip{k}", S.box_bm((0.0035, 0.0035, 0.0012), (x, 0, zl + 0.0042)), M["led"])
    # side button and base USB port
    btn = S.obj("HW_Button", S.rbox((0.004, 0.010, 0.016), (W / 2 * 0.97, 0, ZC + 0.012), 0.004, 0, 6), M["btn"])
    S.soften(btn, 0.0012, 2, 30)
    S.obj("HW_Usb", S.rbox((0.009, 0.0035, 0.003), (0, 0, 0.0012), 0.0015, 2, 6), M["hole"])
    # four-dot charge gauge on the face
    for k in range(4):
        S.obj(f"HW_Dot{k}", S.cyl_bm(0.0011, 0.0003, (-0.0075 + k * 0.005, -D / 2 - 0.0008, ZC + 0.016), "Y", 16), M["print"])
    # lift so the pebble's lowest point is on the floor
    import bpy
    bpy.context.view_layer.update()
    zmin = min((body.matrix_world @ v.co).z for v in body.data.vertices)
    for o in S.prod_coll().objects:
        if o.parent is None:
            o.location.z -= zmin


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.40, 0.78)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
