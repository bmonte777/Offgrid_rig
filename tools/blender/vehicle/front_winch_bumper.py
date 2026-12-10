"""Front winch bumper (mount only), hero model (item: data/items/vehicle/front-winch-bumper.json).

Backwoods Adventure Mods Scout front bumper for the 2022+ Tundra (BWTU3F-9800): hybrid build with an
aluminium outer shell (6.8 kg) over a steel winch cradle (18.6 kg), 26.3 kg, rated for winches to
12,000 lb (item). pick.dimensions_mm is null; every size here is an estimate: about 1.95 m wide (the
truck's front end), 0.33 m tall at the centre and 0.26 m deep, the wings angling back from 0.5 m off
centre and wrapping round the corners by about 0.3 m, getting lower toward the ends for approach angle.
The shell is lofted from a faceted folded-sheet section (sloped upper face, vertical centre band,
chin sloping up underneath) along a plan line, softened with a small bevel. It carries the recessed
centre winch opening with the hawse-fairlead mount plate (254 mm bolt pattern) and its slot, two steel
shackle tabs either side, a cube-light pocket in each wing, button-head bolts along the top and the two
steel frame-mount plates of the cradle at the back. Shown without the winch (it is the mount only).
Section, facet angles, tab and pocket sizes are estimates from product photos; textured black powder
coat; no logos.

Built from scripted geometry (shapes.py loft, boxes and booleans, materials.py powder coat). No outside
assets. A 1.95 m subject: the default sweep is replaced by a larger one (as for the shower cubicle).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/vehicle/front_winch_bumper.py").read())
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

ITEM = "front-winch-bumper"
R = math.radians
HW = 0.975                  # half width
X_BREAK, X_WRAP = 0.50, 0.82
# folded-sheet section (y back from the face, z up), closed loop
SECTION = [(0.035, 0.335), (0.0, 0.250), (0.0, 0.140), (0.045, 0.062), (0.110, 0.022), (0.260, 0.022), (0.260, 0.335)]


def yfront(ax):
    if ax <= X_BREAK:
        return 0.0
    y = 0.30 * (min(ax, X_WRAP) - X_BREAK)
    if ax > X_WRAP:
        y += 0.20 * ((ax - X_WRAP) / (HW - X_WRAP)) ** 2
    return y


def wing_scale(ax):
    t = min(max((ax - 0.70) / (HW - 0.70), 0.0), 1.0)
    return 1.0 - 0.33 * t, 0.065 * t       # height scale, bottom raise


def mats():
    return {
        "shell": MAT.powder_coat("FB_Shell", "#1c1d1e", 0.56),
        "steel": MAT.powder_coat("FB_Steel", "#18191a", 0.44, 0.15),
        "dark": MAT.simple("FB_Dark", (0.012, 0.012, 0.013, 1), 0.7),
        "bolt": MAT.metal("FB_Bolt", "#55585b", 0.35),
    }


def shell(M):
    xs = [-HW, -0.96, -0.94, -0.91, -0.88, -0.85, X_WRAP * -1, -0.76, -0.70, -0.62, -0.56, -X_BREAK, -0.30, 0.0]
    xs = xs + [-x for x in reversed(xs[:-1])]
    rings = []
    for x in xs:
        ax = abs(x)
        hs, raise_ = wing_scale(ax)
        yf = yfront(ax)
        rings.append([(x, y + yf, raise_ + z * hs) for y, z in SECTION])
    sh = S.obj("FB_Shell", S.loft_bm(rings), M["shell"], smooth=False)
    # centre winch recess and the cube-light pockets in the wings
    S.cut(sh, S.rbox((0.380, 0.200, 0.112), (0, 0.0, 0.192), 0.018, 1, 8), "FB_Recess_cut")
    for sx in (-1, 1):
        x = sx * 0.66
        a = math.atan(0.30) * sx
        pk = S.rbox((0.095, 0.110, 0.078), (0, 0, 0), 0.010, 1, 6)
        import bmesh
        from mathutils import Matrix, Vector
        bmesh.ops.transform(pk, matrix=Matrix.Translation(Vector((x, yfront(0.66), 0.195))) @ Matrix.Rotation(a, 4, "Z"),
                            verts=list(pk.verts))
        S.cut(sh, pk, f"FB_Pocket{sx}_cut")
    S.soften(sh, 0.004, 3, 20)
    return sh


def details(M):
    parts = []
    # fairlead mount plate at the back of the recess, slot and bolt holes dark
    mp = S.obj("FB_MountPlate", S.box_bm((0.376, 0.010, 0.108), (0, 0.104, 0.192)), M["steel"])
    S.cut(mp, S.rbox((0.170, 0.05, 0.036), (0, 0.104, 0.192), 0.018, 1, 10), "FB_Slot_cut")
    for sx in (-1, 1):
        S.cut(mp, S.cyl_bm(0.007, 0.05, (sx * 0.127, 0.104, 0.192), "Y", 24), f"FB_FairHole{sx}_cut")
    parts.append(mp)
    parts.append(S.obj("FB_Behind", S.box_bm((0.36, 0.010, 0.10), (0, 0.125, 0.192)), M["dark"]))
    # pocket floors (dark) behind the cube-light pockets
    for sx in (-1, 1):
        a = math.atan(0.30) * sx
        fl = S.obj(f"FB_PocketFloor{sx}", S.box_bm((0.090, 0.004, 0.074), (0, 0.054, 0)), M["dark"])
        fl.rotation_euler = (0, 0, a)
        fl.location = (sx * 0.66, yfront(0.66), 0.195)
        parts.append(fl)
    # shackle tabs either side of the recess
    for sx in (-1, 1):
        x = sx * 0.255
        tab = S.obj(f"FB_Tab{sx}", S.rbox((0.025, 0.100, 0.100), (x, -0.020, 0.115), 0.030, 0, 8), M["steel"])
        S.cut(tab, S.cyl_bm(0.0145, 0.05, (x, -0.040, 0.118), "X", 40), f"FB_TabHole{sx}_cut")
        S.soften(tab, 0.002, 3, 30)
        parts.append(tab)
    # button-head bolts along the top
    for k in range(8):
        x = -0.70 + k * 0.20
        if abs(x) < 0.05:
            continue
        ax = abs(x)
        hs, raise_ = wing_scale(ax)
        b = S.obj(f"FB_Bolt{k}", S.lathe_bm([(0, 0), (0.0085, 0), (0.0080, 0.002), (0.0055, 0.0042), (0, 0.0048)],
                                            (x, 0.200 + yfront(ax), raise_ + 0.335 * hs), 32), M["bolt"])
        parts.append(b)
    # frame-mount plates of the steel cradle behind the shell
    for sx in (-1, 1):
        x = sx * 0.43
        pl = S.obj(f"FB_FrameMount{sx}", S.box_bm((0.010, 0.300, 0.150), (x, 0.405, 0.175)), M["steel"])
        for k, (yy, zz) in enumerate(((0.36, 0.14), (0.36, 0.21), (0.48, 0.14), (0.48, 0.21))):
            S.cut(pl, S.cyl_bm(0.008, 0.05, (x, yy, zz), "X", 24), f"FB_FmHole{sx}{k}_cut")
        S.soften(pl, 0.0025, 2, 30)
        gus = S.obj(f"FB_FmGusset{sx}", S.box_bm((0.090, 0.010, 0.150), (x - sx * 0.040, 0.262, 0.175)), M["steel"])
        parts += [pl, gus]
    return parts


def build_model():
    S.clear_product()
    M = mats()
    shell(M)
    details(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.4)
    # a 1.95 m subject needs a bigger sweep than the default (the camera sees past its edges)
    bpy.data.objects.remove(bpy.data.objects["Studio_Sweep"], do_unlink=True)
    studio.build_sweep(width=30.0, depth=20.0, height=14.0, radius=3.0)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=20)
    studio.fit_frame(0.78, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
