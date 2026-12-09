"""ARB Jack Base, hero model (item: data/items/recovery/jack-base.json).

pick.dimensions_mm: 350 x 310 x 60 mm, high-density polyethylene. Built as a black moulded HDPE
plate: a broad base with chamfered, rounded edges, a raised centre platform with a shallow pocket
that locates the jack foot, stiffening ribs radiating to the rim, two carry slots and the moulded
ARB mark. The rib layout and heights are estimates from product photos.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/jack_base.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "jack-base"
L, W, H = 0.350, 0.310, 0.060
T = 0.018            # base plate thickness


def mats():
    return {
        "hdpe": MAT.plastic("JB_HDPE", "#161718", 0.55, 900, 0.10, rough_var=0.10),
        "mark": MAT.plastic("JB_Mark", "#1d1e1f", 0.45, 900, 0.05),
    }


def tapered(name, w0, d0, w1, d1, z0, z1, r, mat):
    """Rounded-rectangle frustum: w0 x d0 at z0 tapering to w1 x d1 at z1, corner radius r."""
    bm = S.rbox((w0, d0, z1 - z0), (0, 0, (z0 + z1) / 2), r, 2, 8)
    for v in bm.verts:
        if v.co.z > (z0 + z1) / 2:
            v.co.x *= w1 / w0
            v.co.y *= d1 / d0
    o = S.obj(name, bm, mat)
    return o


def build_model():
    S.clear_product()
    M = mats()
    base = tapered("JB_Base", L, W, L - 0.016, W - 0.016, 0, T, 0.030, M["hdpe"])
    S.soften(base, 0.004, 3, 25)
    # carry slots near the two short ends
    for sx in (-1, 1):
        S.cut(base, S.rbox((0.026, 0.110, 0.06), (sx * (L / 2 - 0.034), 0, T / 2), 0.012, 2, 10), f"JB_Slot_{sx}_cut")
    plat = tapered("JB_Platform", 0.200, 0.170, 0.170, 0.140, T - 0.001, H, 0.022, M["hdpe"])
    S.cut(plat, S.rbox((0.130, 0.100, 0.03), (0, 0, H), 0.016, 2, 10), "JB_Pocket_cut")
    S.soften(plat, 0.003, 3, 25)
    # radiating stiffening ribs from the platform to the rim (tapered blades)
    k = 0
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        # distance from centre to the platform edge and to the rim along this direction
        r0 = min(0.085 / max(abs(ca), 1e-3), 0.070 / max(abs(sa), 1e-3))
        r1 = min((L / 2 - 0.022) / max(abs(ca), 1e-3), (W / 2 - 0.022) / max(abs(sa), 1e-3))
        if abs(ca) > 0.95:          # leave the carry slots clear
            r1 = min(r1, L / 2 - 0.060)
        length = r1 - r0
        bm = S.box_bm((length, 0.008, 0.026), (r0 + length / 2, 0, T + 0.013))
        for v in bm.verts:     # slope the top down toward the rim
            if v.co.z > T + 0.01:
                t = (v.co.x - r0) / length
                v.co.z = T + 0.026 * (1 - t) + 0.004 * t
        rib = S.obj(f"JB_Rib_{k}", bm, M["hdpe"])
        rib.rotation_euler = (0, 0, a)
        S.soften(rib, 0.0025, 3, 25)
        k += 1
    # moulded mark on the platform front slope
    S.text("JB_Mark", "ARB", "arialbd.ttf", 0.020, (0, -0.0806, 0.031), M["mark"], align="CENTER",
           extrude=0.0008, facing=(math.radians(70.4), 0, 0))
    S.text("JB_Mark2", "JACK BASE", "bahnschrift.ttf", 0.0075, (0, -W / 2 + 0.030, T + 0.0004), M["mark"],
           align="CENTER", extrude=0.0005, facing="+Z")


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.55)
    build_model()
    S.group("JB", [o for o in S.prod_coll().objects if o.parent is None], (0, 0, 0), (0, 0, math.radians(12)))
    studio.frame_camera((L, W, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
