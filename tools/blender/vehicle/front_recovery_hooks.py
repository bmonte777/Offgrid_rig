"""Front recovery points, hero model (item: data/items/vehicle/front-recovery-hooks.json).

Toyota TRD front recovery hooks (PT974-34240) for the 2022+ Tundra: a pair of red powder-coated forged
open hooks, each bolted to a black steel frame bracket that mounts under the front bumper; 18 kg for
the set (item). pick.dimensions_mm is null; every size here is an estimate from product photos: hook
about 215 mm long, 150 mm tall and 28 mm thick with a C-shaped throat opening upward; bracket side
plate about 320 x 140 x 8 mm with a top flange, frame bolt holes and two lightening holes.
The pair is the product, so both are shown side by side as they sit on the truck (front toward -Y).
Each hook is a smoothed 2D outline extruded and softened; the brackets are flat plates with
boolean holes; zinc-plated flange bolts and washers hold the hooks. Generic, no logos.

Built from scripted geometry (shapes.py outlines, boxes and booleans, materials.py powder coat and
metal). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/vehicle/front_recovery_hooks.py").read())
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

ITEM = "front-recovery-hooks"
R = math.radians
HT = 0.028                 # hook thickness
PT = 0.008                 # bracket plate thickness
BH = 0.140                 # bracket height
GAP = 0.40                 # spacing between the two hooks (for the picture, not the truck)
STAGGER = 0.12             # far hook set forward so it shows beside the near one
TURN = 100                 # turn of the pair about Z: near hook side-on to the camera


def mats():
    return {
        "red": MAT.powder_coat("RH_Red", "#9e1217", 0.32, 0.35),
        "black": MAT.powder_coat("RH_Black", "#1a1b1c", 0.5),
        "zinc": MAT.metal("RH_Zinc", "#b9bdc0", 0.32),
        "hole": MAT.simple("RH_Hole", (0.01, 0.01, 0.01, 1), 0.8),
    }


def arc(c, r, a0, a1, n):
    return [(c[0] + r * math.cos(R(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(R(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def hook_outline():
    """(u forward, z up) outline: a base plate at u 0..0.07, the C-hook ahead of it opening upward."""
    c, ro, ri = (0.142, 0.074), 0.072, 0.038
    pts = [(0.0, 0.0), (0.070, 0.0)]
    ta = 75
    pts += arc(c, ro, 245, 360 + ta, 20)     # outer: from the bottom round to the tip
    tip = arc((c[0] + (ro + ri) / 2 * math.cos(R(ta)), c[1] + (ro + ri) / 2 * math.sin(R(ta))), (ro - ri) / 2, ta, ta + 180, 8)
    pts += tip[1:-1]
    pts += arc(c, ri, 360 + ta, 185, 20)     # inner throat back down and round
    pts += [(0.092, 0.096), (0.074, 0.122), (0.070, 0.140), (0.0, 0.140)]
    return S.smooth_outline(pts, 3)


def outline_solid(name, pts, depth, mat):
    """Concave outline (u, v) extruded `depth` along Z through a filled 2D curve (bmesh ear-clipping
    filled the hook throat), converted to a mesh."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    cu.extrude = depth / 2
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for pt, (u, v) in zip(sp.points, pts):
        pt.co = (u, v, 0, 1)
    sp.use_cyclic_u = True
    tmp = bpy.data.objects.new(name + "_tmp", cu)
    S.prod_coll().objects.link(tmp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.curves.remove(cu)
    ob = bpy.data.objects.new(name, me)
    S.prod_coll().objects.link(ob)
    me.materials.append(mat)
    return ob


def one_hook(M, tag):
    parts = []
    h = outline_solid(f"RH_Hook{tag}", hook_outline(), HT, M["red"])
    S.soften(h, 0.005, 4, 30)
    h.rotation_euler = (R(90), 0, R(-90))      # outline plane upright, u -> -Y, thickness along X
    parts.append(h)
    # bracket side plate beside the hook (inboard, +X side), with top flange and holes
    xp = HT / 2 + PT / 2
    yl0, yl1 = -0.045, 0.290
    sp = S.obj(f"RH_Plate{tag}", S.box_bm((PT, yl1 - yl0, BH), (xp, (yl0 + yl1) / 2, BH / 2)), M["black"])
    for k, y in enumerate((0.110, 0.215)):
        S.cut(sp, S.cyl_bm(0.028, 0.05, (xp, y, BH * 0.45), "X", 48), f"RH_Light{tag}{k}_cut")
    for k, y in enumerate((0.160, 0.265)):
        S.cut(sp, S.cyl_bm(0.008, 0.05, (xp, y, BH * 0.86), "X", 32), f"RH_FrameHole{tag}{k}_cut")
    S.soften(sp, 0.0025, 3, 30)
    fl = S.obj(f"RH_Flange{tag}", S.box_bm((0.060, yl1 - 0.040, PT), (xp + PT / 2 + 0.030, (0.040 + yl1) / 2, BH - PT / 2)),
               M["black"])
    for k, y in enumerate((0.090, 0.180, 0.250)):
        S.cut(fl, S.cyl_bm(0.0075, 0.05, (xp + 0.034, y, BH), "Z", 32), f"RH_TopHole{tag}{k}_cut")
    S.soften(fl, 0.0025, 3, 30)
    # end gusset at the back
    gs = S.obj(f"RH_Gusset{tag}", S.box_bm((0.060, PT, BH - PT), (xp + PT / 2 + 0.030, yl1 - PT / 2, (BH - PT) / 2)),
               M["black"])
    S.soften(gs, 0.0025, 3, 30)
    parts += [sp, fl, gs]
    # two flange bolts through the hook base on the outboard face, nuts on the plate side
    for k, z in enumerate((0.038, 0.104)):
        y = -0.030
        hd = S.obj(f"RH_Bolt{tag}{k}", S.hex_bm(0.0135, 0.012, (-HT / 2 - 0.0085, y, z), "X"), M["zinc"])
        S.soften(hd, 0.0012, 2, 40)
        wa = S.obj(f"RH_Washer{tag}{k}", S.cyl_bm(0.017, 0.003, (-HT / 2 - 0.0015, y, z), "X", 48), M["zinc"])
        S.soften(wa, 0.0006, 2, 40)
        nt = S.obj(f"RH_Nut{tag}{k}", S.hex_bm(0.0135, 0.013, (xp + PT / 2 + 0.0065, y, z), "X"), M["zinc"])
        S.soften(nt, 0.0012, 2, 40)
        tip = S.obj(f"RH_Stud{tag}{k}", S.cyl_bm(0.0075, 0.010, (xp + PT / 2 + 0.017, y, z), "X", 32), M["zinc"])
        parts += [hd, wa, nt, tip]
    return parts


def build_model():
    S.clear_product()
    M = mats()
    # left hook: bracket inboard (+X); right hook mirrored so its bracket is also inboard, set a little
    # forward so it shows past the near one. The pair is turned so the camera sees the near (left) hook
    # side-on, as if standing beside the truck's front corner.
    a = S.group("RH_Left", one_hook(M, "L"), (-GAP / 2, 0, 0))
    b = S.group("RH_Right", one_hook(M, "R"), (GAP / 2, -STAGGER, 0))
    b.scale = (-1, 1, 1)
    S.group("RH_Pair", [a, b], (0, 0, 0), (0, 0, R(TURN)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=20)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
