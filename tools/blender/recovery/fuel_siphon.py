"""Jiggle (shaker) siphon hose, hero model (item: data/items/recovery/fuel-siphon.json).

pick.dimensions_mm is null and the make is generic. Typical size (estimate, no WebSearch: generic
item): 1.8 m of clear PVC hose about 16 mm outside and 12 mm inside, a brass jiggle valve about 140 mm
long and 20 mm across (the ball valve inside it shakes fuel up the hose) held by a stainless worm-drive
clip, and a second clip on the free end. Built as a hollow clear hose (a curve skinned and solidified
inward, with a faint straw tint), the brass valve as a solid of revolution with
its inlet notches, and the clips as bands with the screw housing. Shown lying in a loose two-turn coil,
valve to the front.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/fuel_siphon.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector, Matrix
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "fuel-siphon"
RO = 0.008            # hose outside radius
WALL = 0.002


def hose_material():
    """Clear PVC: mostly transmissive with a faint straw tint; shadow and diffuse rays pass straight
    through (as lights.lens_material) so the hose does not lie in its own dark shadow."""
    m = MAT.clear_plastic("FS_Hose", "#f0f1ec", 0.10, 1.42)
    n, l = m.node_tree.nodes, m.node_tree.links
    out, bsdf = n["Material Output"], n["Principled BSDF"]
    lp = n.new("ShaderNodeLightPath")
    mx = n.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    l.new(lp.outputs["Is Shadow Ray"], mx.inputs[0])
    l.new(lp.outputs["Is Diffuse Ray"], mx.inputs[1])
    mul = n.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.8
    l.new(mx.outputs["Value"], mul.inputs[0])
    tr = n.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = MAT.srgb("#f2f2e6")
    mix = n.new("ShaderNodeMixShader")
    l.new(mul.outputs["Value"], mix.inputs["Fac"])
    l.new(bsdf.outputs["BSDF"], mix.inputs[1])
    l.new(tr.outputs["BSDF"], mix.inputs[2])
    l.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def mats():
    return {
        "hose": hose_material(),
        "brass": MAT.metal("FS_Brass", "#c2a15e", 0.28),
        "steel": MAT.metal("FS_Steel", "#c9ccce", 0.25),
        "hole": MAT.simple("FS_Hole", "#141210", 0.8),
        "print": MAT.simple("FS_Print", "#2a5fa8", 0.45),
    }


def path():
    """Hose centreline: from the valve at the front into a loose two-turn coil and out to the free end."""
    pts = [(-0.150, -0.150, RO), (-0.060, -0.140, RO)]
    cx, cy = 0.020, 0.040
    turns = 2.0
    n = 64
    for i in range(n + 1):
        t = i / n
        a = math.radians(-100) + t * turns * 2 * math.pi
        r = 0.175 - 0.040 * t + 0.006 * math.sin(3 * a)
        z = RO + (2 * RO if 0.92 < t or t < 0.06 else 0.0)        # where the coil crosses the lead-in
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    pts += [(0.140, -0.030, RO), (0.215, -0.095, RO)]
    return pts


def hose(M, pts):
    cu = bpy.data.curves.new("FS_Hose", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = RO
    cu.bevel_resolution = 6
    cu.resolution_u = 6
    cu.use_fill_caps = False
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new("FS_Hose", cu)
    S.prod_coll().objects.link(ob)
    cu.materials.append(M["hose"])
    so = ob.modifiers.new("Wall", "SOLIDIFY")
    so.thickness = WALL
    so.offset = -1
    so.use_rim = True
    return ob


def clip(name, M, loc, axis_ang):
    parts = []
    band = S.obj(f"{name}_Band", S.cyl_bm(RO + 0.0010, 0.009, (0, 0, 0), "X", 48), M["steel"])
    parts.append(band)
    hs = S.obj(f"{name}_Housing", S.rbox((0.011, 0.008, 0.006), (0, 0, RO + 0.003), 0.0015, 1, 4), M["steel"])
    S.soften(hs, 0.0006, 2, 40)
    parts.append(hs)
    sc = S.obj(f"{name}_Screw", S.hex_bm(0.0035, 0.004, (0.0075, 0, RO + 0.003), "X"), M["steel"])
    parts.append(sc)
    for o in parts:
        S.sharpen(o, 35)
    return S.group(name, parts, loc, (0, 0, axis_ang))


def valve(M, start, d):
    """Brass jiggle valve continuing the hose backward from its first point along -d."""
    ang = math.atan2(d.y, d.x)
    prof = [(0, -0.140), (0.0085, -0.140), (0.0100, -0.136), (0.0100, -0.020), (0.0080, -0.015), (0.0062, -0.012),
            (0.0062, 0.030), (0.0055, 0.032), (0, 0.032)]
    bm = S.lathe_bm([(r, z) for r, z in prof], (0, 0, 0), 48)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"))
    v = S.obj("FS_Valve", bm, M["brass"])
    S.sharpen(v, 35)
    parts = [v]
    # inlet notches at the open end and the bore
    for k in range(3):
        a = 2 * math.pi * k / 3
        parts.append(S.obj(f"FS_Notch{k}", S.box_bm((0.010, 0.004, 0.004), (-0.136, 0.0096 * math.cos(a),
                                                                             0.0096 * math.sin(a))), M["hole"]))
    parts.append(S.obj("FS_Bore", S.cyl_bm(0.0072, 0.002, (-0.1405, 0, 0), "X", 32), M["hole"]))
    return S.group("FS_ValveG", parts, (start.x, start.y, 0.0100), (0, 0, ang))


def build_model():
    S.clear_product()
    M = mats()
    pts = path()
    hose(M, pts)
    s0, s1 = Vector(pts[0]), Vector(pts[1])
    d = (s1 - s0)
    d.z = 0
    d.normalize()
    # the hose is pushed 30 mm over the valve's barb; the valve lies on the floor so its axis is 2 mm higher
    valve(M, s0, d)
    clip("FS_Clip1", M, (s0.x + d.x * 0.012, s0.y + d.y * 0.012, RO), math.atan2(d.y, d.x))
    e0, e1 = Vector(pts[-1]), Vector(pts[-2])
    de = e0 - e1
    de.z = 0
    de.normalize()
    clip("FS_Clip2", M, (e0.x - de.x * 0.012, e0.y - de.y * 0.012, RO), math.atan2(de.y, de.x))
    return S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    size = build_model()
    studio.frame_camera(size, elev_deg=35)
    studio.fit_frame(0.80, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
