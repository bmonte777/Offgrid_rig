"""Shared geometry helpers for catalogue hero models (split out of the fridge pilot in B01).

Units are metres; the product sits on the floor at the origin, front face toward -Y.
Objects go in the "Product" collection.

    import sys, importlib
    sys.path.insert(0, "K:/Claude Projects/Offgrid Rig/tools/blender")
    import shapes as S; importlib.reload(S)
"""
import bpy, bmesh, math
from mathutils import Vector

PROD = "Product"
FONTS = "C:/Windows/Fonts/"
FACING = {   # text/plane rotation so the face looks toward the given axis
    "-Y": (math.radians(90), 0, 0),
    "+X": (math.radians(90), 0, math.radians(90)),
    "-X": (math.radians(90), 0, math.radians(-90)),
    "+Z": (0, 0, 0),
}


def prod_coll():
    c = bpy.data.collections.get(PROD)
    if not c:
        c = bpy.data.collections.new(PROD)
        bpy.context.scene.collection.children.link(c)
    return c


def clear_product():
    old = bpy.data.collections.get(PROD)
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)


def obj(name, bm, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    prod_coll().objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def box_bm(size, center):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0] + center[0], v.co.y * size[1] + center[1], v.co.z * size[2] + center[2]))
    return bm


def round_edges(bm, axis, r, segs=10, pick=None):
    """Bevel the box edges that run along `axis` (0=x,1=y,2=z) by radius r."""
    edges = []
    for e in bm.edges:
        d = (e.verts[1].co - e.verts[0].co)
        if abs(d[axis]) > 1e-6 and abs(d[axis]) / d.length > 0.99:
            if pick is None or pick(e):
                edges.append(e)
    bmesh.ops.bevel(bm, geom=edges, offset=r, offset_type="OFFSET", segments=segs,
                    profile=0.5, affect="EDGES", clamp_overlap=True)
    return bm


def rbox(size, center, r, axis=1, segs=8):
    """Box with its edges along `axis` rounded by r (a rounded rectangle extruded along axis)."""
    return round_edges(box_bm(size, center), axis, r, segs)


def chamfer_box_bm(size, center, ch):
    bm = box_bm(size, center)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=ch, offset_type="OFFSET", segments=1, affect="EDGES")
    return bm


def cyl_bm(r, depth, center, axis="Z", segs=40, r2=None):
    """Cylinder (or cone with r2) along axis X, Y or Z."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    for v in bm.verts:
        x, y, z = v.co
        if axis == "X":
            x, y, z = z, x, y
        elif axis == "Y":
            x, y, z = x, z, y
        v.co = Vector((x + center[0], y + center[1], z + center[2]))
    if axis == "Y":   # (x, z, y) is a mirror: flip the faces back so normals point outward
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    return bm


def hex_bm(r, depth, center, axis="Z"):
    """Hex nut / bolt head (r = across corners / 2)."""
    return cyl_bm(r, depth, center, axis, segs=6)


def soften(ob, width=0.0015, segs=3, angle=35):
    m = ob.modifiers.new("Soft edges", "BEVEL")
    m.width = width
    m.segments = segs
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(angle)
    m.harden_normals = True
    m.miter_outer = "MITER_ARC"
    return ob


def cut(ob, cutter_bm, name, op="DIFFERENCE"):
    c = obj(name, cutter_bm, smooth=False)
    c.display_type = "WIRE"
    c.hide_render = True
    c.parent = ob
    c.matrix_parent_inverse = ob.matrix_world.inverted()
    mod = ob.modifiers.new(name, "BOOLEAN")
    mod.operation = op
    mod.solver = "EXACT"
    mod.object = c
    return c


def text(name, body, font, size, loc, mat, align="LEFT", spacing=1.0, extrude=0.0003,
         facing="-Y", valign="TOP_BASELINE"):
    """3D text; `font` is a file name in C:/Windows/Fonts or a full path."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    path = font if ("/" in font or "\\" in font) else FONTS + font
    cu.font = bpy.data.fonts.load(path, check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = valign
    cu.space_character = spacing
    ob = bpy.data.objects.new(name, cu)
    ob.location = loc
    ob.rotation_euler = FACING[facing] if isinstance(facing, str) else facing
    prod_coll().objects.link(ob)
    cu.materials.append(mat)
    return ob


def plate(name, size_w, size_h, loc, mat, facing="-Y", thick=0.0002, r=0.0):
    """Thin flat plate (label, sticker, screen) in its own XY plane, rotated to face `facing`."""
    bm = box_bm((size_w, size_h, thick), (0, 0, thick / 2))
    if r > 0:
        round_edges(bm, 2, r, 6)
    ob = obj(name, bm, mat, smooth=False)
    ob.location = loc
    ob.rotation_euler = FACING[facing] if isinstance(facing, str) else facing
    return ob


def join(name, objs):
    """Join objects (applies nothing; modifiers of the first are kept)."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


def tube(name, pts, r, mat, smooth_pts=True, res=12, bevel_res=6):
    """Round cable / hose along points (x, y, z); a smooth Bezier through them when smooth_pts."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = bevel_res
    cu.resolution_u = res
    cu.use_fill_caps = True
    if smooth_pts:
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(len(pts) - 1)
        for bp, p in zip(sp.bezier_points, pts):
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = "AUTO"
    else:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for pt, p in zip(sp.points, pts):
            pt.co = (*p, 1)
    ob = bpy.data.objects.new(name, cu)
    prod_coll().objects.link(ob)
    cu.materials.append(mat)
    return ob
