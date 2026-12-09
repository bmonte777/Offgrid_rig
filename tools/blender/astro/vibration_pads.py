"""Celestron Vibration Suppression Pads (set of 3), hero model (item: data/items/astro/vibration-pads.json).

pick.dimensions_mm is null. One WebSearch found no pad diameter; listings give the boxed set as
about 274 x 112 x 56 mm (aio.lv, Celestron 93503), which fits three pads of about 90 mm in a
row, so the model uses 90 mm across and 30 mm high (estimate). The set is the product, so all
three pads are shown, in a loose triangle. Built from the Celestron product photos: black
moulded outer shell with a flared skirt, the grey damping-polymer insert in the top with
a concentric-ringed cup for the tripod foot, and the white CELESTRON print on the skirt.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/vibration_pads.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
import bpy
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "vibration-pads"
D, H = 0.090, 0.030


def lathe(name, profile, mat, segs=96):
    """Solid of revolution around Z from (r, z) profile points (outer outline, bottom to top)."""
    import bmesh
    from mathutils import Matrix
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in profile]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=segs,
                   use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return S.obj(name, bm, mat)


def pad(p, M, loc, rot_z):
    parts = []
    r = D / 2
    shell = [(0.0, 0.0), (r - 0.002, 0.0), (r, 0.002), (r, 0.006), (r - 0.006, 0.020), (r - 0.010, 0.026),
             (r - 0.011, H - 0.002), (r - 0.013, H), (0.031, H), (0.0305, H - 0.001), (0.0, H - 0.001)]
    sh = lathe(f"{p}_Shell", shell, M["shell"])
    S.soften(sh, 0.0006, 2, 30)
    parts.append(sh)
    # damping insert with a ringed cup
    ins = [(0.0, H - 0.0015), (0.012, H - 0.0045), (0.016, H - 0.0040), (0.020, H - 0.0030), (0.024, H - 0.0018),
           (0.0290, H + 0.0008), (0.0305, H + 0.0006), (0.0310, H - 0.002)]
    insert = lathe(f"{p}_Insert", ins, M["insert"])
    S.soften(insert, 0.0004, 2, 25)
    parts.append(insert)
    for k, rr in enumerate((0.0135, 0.0175, 0.0215, 0.0255)):
        z = H - 0.0045 + (rr - 0.012) * 0.17
        t = S.tube(f"{p}_Ring{k}", [(rr * math.cos(a), rr * math.sin(a), z)
                                    for a in [2 * math.pi * i / 48 for i in range(49)]], 0.0007, M["insert"],
                   smooth_pts=False, res=2, bevel_res=3)
        t.data.splines[0].use_cyclic_u = True
        parts.append(t)
    # print on the skirt facing the camera (azimuth -55 deg), on a plane tangent at the skirt
    la = math.radians(-55) - rot_z
    rr = r - 0.0028 + 0.0005
    lx, ly = rr * math.cos(la), rr * math.sin(la)
    tx = S.text(f"{p}_Logo", "CELESTRON", "segoeuib.ttf", 0.0038, (lx, ly, 0.0125), M["prt"], align="CENTER",
                facing=(math.radians(90 - 23), 0, la + math.radians(90)), valign="CENTER", extrude=0.00004,
                spacing=1.15)
    parts.append(tx)
    S.group(f"{p}_Grp", parts, loc, (0, 0, rot_z))
    return parts


def build_model():
    S.clear_product()
    M = {"shell": MAT.plastic("VP_Shell", "#151617", 0.62, 2800, 0.08),
         "insert": MAT.plastic("VP_Insert", "#4b4e53", 0.6, 1800, 0.05),
         "prt": MAT.simple("VP_Print", "#e6e8ea", 0.5)}
    pad("VP_A", M, (-0.055, 0.040, 0), math.radians(10))
    pad("VP_B", M, (0.058, 0.045, 0), math.radians(70))
    pad("VP_C", M, (0.000, -0.052, 0), math.radians(-30))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.4)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.76, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
