"""Solid rubber wheel chock, hero model (item: data/items/recovery/wheel-chocks.json).

The item is a generic pair (make and size not set); one unit is shown (DESIGN.md: several units).
Size is an estimate for a light-truck rubber chock of about 0.5 kg-class weight class: 250 x 150 x
120 mm. Built as moulded black rubber: a concave ramp toward the tyre with cross ribs, a flat top,
a near-vertical back with a moulded grab slot, a studded anti-slip foot and a moulded size mark.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/wheel_chocks.py").read())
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

ITEM = "wheel-chocks"
L, W, H = 0.250, 0.150, 0.120
TOE = 0.008


def mats():
    return {
        "rubber": MAT.rubber("WC_Rubber", "#1c1d1e", 0.82),
        "rib": MAT.rubber("WC_Rib", "#202122", 0.7),
        "mark": MAT.rubber("WC_Mark", "#2a2b2c", 0.75),
    }


def ramp_z(x):
    """Concave ramp height at x (0 = toe, front of the chock toward -X)."""
    t = x / (L - 0.062)
    return TOE + (H - TOE) * (t ** 1.45)


def prism(pts, y0, y1):
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts]
    b = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def body(M):
    pts = [(0.0, 0.0), (L, 0.0), (L - 0.006, H - 0.010), (L - 0.018, H)]
    x_top = L - 0.062
    n = 24
    for i in range(n + 1):
        x = x_top * (1 - i / n)
        pts.append((x, ramp_z(x)))
    pts = [(x - L / 2, z) for x, z in pts]
    b = S.obj("WC_Body", prism(pts, -W / 2, W / 2), M["rubber"])
    # moulded grab slot through the upper back
    S.cut(b, S.rbox((0.034, W + 0.02, 0.020), (L / 2 - 0.040, 0, H - 0.030), 0.009, 1, 10), "WC_Slot_cut")
    # shallow side pocket (moulding recess) on each face
    for sy in (-1, 1):
        S.cut(b, S.rbox((0.090, 0.010, 0.040), (0.040, sy * W / 2, 0.030), 0.012, 1, 10), f"WC_Pocket_{sy}_cut")
    S.soften(b, 0.004, 3, 25)
    return b


def ribs(M):
    """Cross ribs on the ramp, following its slope."""
    out = []
    x_top = L - 0.062
    for k in range(7):
        x = 0.030 + k * 0.026
        if x > x_top - 0.012:
            break
        dz = (ramp_z(x + 0.002) - ramp_z(x - 0.002)) / 0.004
        ang = math.atan(dz)
        r = S.obj(f"WC_Rib_{k}", S.rbox((0.007, W - 0.016, 0.010), (0, 0, 0), 0.0028, 1, 6), M["rib"])
        S.soften(r, 0.0012, 2, 30)
        r.location = (x - L / 2, 0, ramp_z(x) + 0.0015)
        r.rotation_euler = (0, -ang, 0)
        out.append(r)
    # grip pad studs on the flat top
    for i in range(3):
        for j in range(5):
            s = S.obj(f"WC_Stud_{i}{j}", S.cyl_bm(0.0035, 0.004, (L / 2 - 0.054 + i * 0.012, -0.052 + j * 0.026,
                                                                    H + 0.0015), "Z", 20), M["rib"])
            S.soften(s, 0.0008, 2, 30)
            out.append(s)
    return out


def marks(M):
    y = W / 2 - 0.005 + 0.0003          # raised from the floor of the side pocket on the +Y face
    return [S.text("WC_Mark", "MAX 3.5 T", "bahnschrift.ttf", 0.010, (0.040, y, 0.026), M["mark"],
                   align="CENTER", extrude=0.0006, facing=(math.radians(90), 0, math.radians(180)))]


def build_model():
    S.clear_product()
    M = mats()
    parts = [body(M), *ribs(M), *marks(M)]
    S.group("WC", parts, (0, 0, 0), (0, 0, math.radians(168)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.4)
    build_model()
    studio.frame_camera((0.250, 0.200, 0.120))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
