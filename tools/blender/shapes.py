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


def group(name, objs, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Empty parent for a sub-assembly built at the origin; place it with loc / rot (radians)."""
    e = bpy.data.objects.new(name, None)
    prod_coll().objects.link(e)
    for o in objs:
        if o.parent is None:
            o.parent = e
    e.location = loc
    e.rotation_euler = rot
    return e


# --- connector ports, opening toward -Y on a face at y (built in place; group to rotate) ---
# M needs keys: nickel, hole, dark (tongue) and usb_blue for USB-A.

def usb_c(prefix, x, y, z, M):
    sw, sh = 0.0090, 0.0034
    s = obj(f"{prefix}_Shell", rbox((sw, 0.005, sh), (x, y + 0.002, z), sh / 2 - 0.00001, 1, 10), M["nickel"])
    cut(s, rbox((sw - 0.0006, 0.01, sh - 0.0006), (x, y, z), sh / 2 - 0.0003, 1, 10), f"{prefix}_In_cut")
    b = obj(f"{prefix}_Back", box_bm((sw, 0.0004, sh), (x, y + 0.004, z)), M["hole"])
    t = obj(f"{prefix}_Tongue", box_bm((0.0066, 0.003, 0.0007), (x, y + 0.0025, z)), M["dark"])
    return [s, b, t]


def usb_a(prefix, x, y, z, M, flip=False):
    s = obj(f"{prefix}_Shell", box_bm((0.0125, 0.006, 0.0050), (x, y + 0.0025, z)), M["nickel"])
    cut(s, box_bm((0.0119, 0.01, 0.0044), (x, y, z)), f"{prefix}_In_cut")
    b = obj(f"{prefix}_Back", box_bm((0.0125, 0.0004, 0.005), (x, y + 0.005, z)), M["hole"])
    t = obj(f"{prefix}_Tongue", box_bm((0.0110, 0.004, 0.0018), (x, y + 0.003, z + (-0.0008 if flip else 0.0008))),
            M["usb_blue"])
    return [s, b, t]


def dc_barrel(prefix, x, y, z, M, r=0.0045):
    """5.5 x 2.1 mm DC socket: round nickel bezel, dark bore, centre pin."""
    s = obj(f"{prefix}_Bezel", cyl_bm(r, 0.003, (x, y + 0.0005, z), "Y", 32), M["nickel"])
    cut(s, cyl_bm(0.00285, 0.01, (x, y, z), "Y", 24), f"{prefix}_In_cut")
    b = obj(f"{prefix}_Back", cyl_bm(0.0029, 0.0005, (x, y + 0.004, z), "Y", 24), M["hole"])
    p = obj(f"{prefix}_Pin", cyl_bm(0.00105, 0.004, (x, y + 0.002, z), "Y", 16), M["nickel"])
    return [s, b, p]


def rca(prefix, x, y, z, M, ring=None):
    """RCA (phono) socket: optional coloured ring, nickel sleeve, dark insulator, centre hole."""
    out = []
    if ring:
        out.append(obj(f"{prefix}_Ring", cyl_bm(0.0055, 0.0015, (x, y - 0.0002, z), "Y", 32), ring))
    s = obj(f"{prefix}_Sleeve", cyl_bm(0.0041, 0.008, (x, y - 0.004, z), "Y", 32), M["nickel"])
    cut(s, cyl_bm(0.0034, 0.02, (x, y - 0.004, z), "Y", 24), f"{prefix}_In_cut")
    out.append(s)
    out.append(obj(f"{prefix}_Ins", cyl_bm(0.0034, 0.004, (x, y - 0.0015, z), "Y", 24), M["dark"]))
    out.append(obj(f"{prefix}_Hole", cyl_bm(0.0009, 0.0004, (x, y - 0.0036, z), "Y", 12), M["hole"]))
    return out


def rj45(prefix, x, y, z, M):
    s = obj(f"{prefix}_Shell", box_bm((0.0160, 0.006, 0.0135), (x, y + 0.0025, z)), M["nickel"])
    cut(s, box_bm((0.0118, 0.01, 0.0080), (x, y, z - 0.0010)), f"{prefix}_In_cut")
    cut(s, box_bm((0.0060, 0.01, 0.0040), (x, y, z + 0.0040)), f"{prefix}_Latch_cut")
    b = obj(f"{prefix}_Back", box_bm((0.0118, 0.0004, 0.012), (x, y + 0.005, z + 0.0005)), M["hole"])
    return [s, b]


def xt60_socket(prefix, x, y, z, M, yellow):
    """Panel XT60 (female): yellow nylon body with the bevelled corner, two gold sockets."""
    bm = box_bm((0.0158, 0.008, 0.0081), (x, y + 0.003, z))
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs((e.verts[1].co - e.verts[0].co).y) > 1e-6
                              and e.verts[0].co.x > x + 0.007 and e.verts[0].co.z > z + 0.003],
                    offset=0.0025, segments=1, affect="EDGES")
    s = obj(f"{prefix}_Body", bm, yellow)
    soften(s, 0.0004, 2, 35)
    out = [s]
    for k, sx in enumerate((-1, 1)):
        h = obj(f"{prefix}_Pin{k}", cyl_bm(0.0022, 0.0006, (x + sx * 0.0036, y - 0.0012, z), "Y", 24), M["hole"])
        g = obj(f"{prefix}_Gold{k}", cyl_bm(0.0017, 0.0008, (x + sx * 0.0036, y - 0.0010, z), "Y", 24), M["gold"])
        out += [h, g]
    return out


def merge_bm(bms):
    """Merge several bmeshes into one (e.g. one cutter for a row of port holes)."""
    out = bmesh.new()
    for b in bms:
        me = bpy.data.meshes.new("_tmp_merge")
        b.to_mesh(me)
        b.free()
        out.from_mesh(me)
        bpy.data.meshes.remove(me)
    return out


def port_mats(prefix):
    """Standard materials for the port helpers."""
    import materials as MAT
    return {
        "nickel": MAT.metal(f"{prefix}_Nickel", "#c3c5c7", 0.25),
        "hole": MAT.simple(f"{prefix}_Hole", (0.003, 0.003, 0.003, 1), 0.7),
        "dark": MAT.plastic(f"{prefix}_PortDark", "#141517", 0.4, 2600, 0.04),
        "usb_blue": MAT.plastic(f"{prefix}_UsbBlue", "#1f5fb4", 0.4, 2400, 0.03),
        "gold": MAT.metal(f"{prefix}_Gold", "#d9b45a", 0.22),
        "yellow": MAT.plastic(f"{prefix}_Xt60", "#e8b71a", 0.42, 2600, 0.04),
    }


def center_layout():
    """Shift the whole product so its XY bounding box is centred on the origin (z untouched).
    Returns the bounding-box size (x, y, z) for studio.frame_camera."""
    bpy.context.view_layer.update()
    lo, hi = [1e9] * 3, [-1e9] * 3
    for o in prod_coll().objects:
        if o.hide_render or o.type not in ("MESH", "CURVE", "FONT"):
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for i in range(3):
                lo[i], hi[i] = min(lo[i], w[i]), max(hi[i], w[i])
    cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    for o in prod_coll().objects:
        if o.parent is None:
            o.location.x -= cx
            o.location.y -= cy
    bpy.context.view_layer.update()
    return (hi[0] - lo[0], hi[1] - lo[1], hi[2] - max(lo[2], 0.0))


def spiral(center, r0, r1, turns, z, start_deg=0.0, pts_per_turn=16, clockwise=False):
    """Flat cable coil points from radius r0 to r1 over `turns` around center (x, y)."""
    out = []
    n = max(2, int(turns * pts_per_turn))
    for i in range(n + 1):
        t = i / n
        a = math.radians(start_deg) + (-1 if clockwise else 1) * t * turns * 2 * math.pi
        r = r0 + (r1 - r0) * t
        out.append((center[0] + r * math.cos(a), center[1] + r * math.sin(a), z))
    return out


def lathe_bm(profile, center=(0, 0, 0), segs=48, caps=True):
    """Solid of revolution about Z from a profile of (r, z) points, bottom to top; r=0 ends close the
    shape (added in B06 for extinguishers, alarms and nozzles). End rings off the axis get flat n-gon
    caps; for a ring-shaped section (a closed loop away from the axis) pass caps=False and the last point
    is joined back to the first instead (B15)."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r <= 1e-6:
            rings.append([bm.verts.new((center[0], center[1], center[2] + z))])
            continue
        rings.append([bm.verts.new((center[0] + r * math.cos(2 * math.pi * i / segs),
                                    center[1] + r * math.sin(2 * math.pi * i / segs), center[2] + z))
                      for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], b[0], a[j]))
            else:
                bm.faces.new((a[i], b[i], b[j], a[j]))
    if caps:
        for ring in (rings[0], rings[-1]):
            if len(ring) > 1:
                bm.faces.new(ring)
    elif len(rings[0]) > 1 and len(rings[-1]) > 1:
        a, b = rings[-1], rings[0]
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def wrap_cyl(ob, r, cx=0.0, cy=0.0, a0_deg=0.0, max_edge=0.003):
    """Bake a flat -Y facing object (text, sticker plate) into a mesh wrapped round a vertical cylinder
    of radius r centred at (cx, cy). x along the face becomes arc length; the face centre ends up at
    angle a0_deg measured from -Y toward +X. Returns the new mesh object (the original is removed)."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    mw = ob.matrix_world.copy()
    if ob.type == "MESH":       # plates: split long edges so the wrap bends instead of cutting chords
        bm = bmesh.new()
        bm.from_mesh(me)
        for _ in range(6):
            long_e = [e for e in bm.edges if e.calc_length() > max_edge]
            if not long_e:
                break
            bmesh.ops.subdivide_edges(bm, edges=long_e, cuts=1, use_grid_fill=True)
        bm.to_mesh(me)
        bm.free()
    a0 = math.radians(a0_deg)
    for v in me.vertices:
        w = mw @ v.co
        out = -(w.y - cy)                 # distance out from the axis (front at -Y)
        a = (w.x - cx) / r + a0
        v.co = Vector((cx + out * math.sin(a), cy - out * math.cos(a), w.z))
    mats = list(ob.data.materials)
    name = ob.name
    bpy.data.objects.remove(ob, do_unlink=True)
    for m in mats:
        if m and m.name not in [x.name for x in me.materials if x]:
            me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = False
    nob = bpy.data.objects.new(name, me)
    prod_coll().objects.link(nob)
    return nob


def loft_bm(rings, cap_start=True, cap_end=True):
    """Skin a list of closed rings (each a list of (x, y, z), all the same length) into a solid; ends
    are capped with n-gons (added in B10 for axe heads, handles and tyre levers)."""
    bm = bmesh.new()
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(vr, vr[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap_start:
        bm.faces.new(list(reversed(vr[0])))
    if cap_end:
        bm.faces.new(vr[-1])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def superellipse(cx, cz, hx, hz, n=32, p=0.5, plane="XZ", y=0.0):
    """Closed ring of n points: |x/hx|^(2/p) + |z/hz|^(2/p) = 1 (p=1 ellipse, p<1 boxier), in the
    given plane at offset y along the third axis. Returned as (x, y, z) tuples."""
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        u = cx + hx * math.copysign(abs(c) ** p, c)
        v = cz + hz * math.copysign(abs(s) ** p, s)
        if plane == "XZ":
            out.append((u, y, v))
        elif plane == "YZ":
            out.append((y, u, v))
        else:  # XY
            out.append((u, v, y))
    return out


def profile_bm(pts, depth, center=0.0, plane="XZ"):
    """Solid from a closed 2D outline (concave is fine) extruded `depth` across it, centred at `center`
    on the third axis. plane "XZ" (outline seen from the front, extruded along Y) or "XY" (seen from
    above, extruded along Z). Soften the result with soften() for rounded edges (added in B10)."""
    bm = bmesh.new()
    if plane == "XZ":
        vs = [bm.verts.new((u, center - depth / 2, v)) for u, v in pts]
        off = Vector((0, depth, 0))
    else:
        vs = [bm.verts.new((u, v, center - depth / 2)) for u, v in pts]
        off = Vector((0, 0, depth))
    f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f], ngon_method="EAR_CLIP")
    ex = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for e in ex["geom"]:
        if isinstance(e, bmesh.types.BMVert):
            e.co += off
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def smooth_outline(pts, n=6, closed=True):
    """Round off a coarse polygon by Chaikin corner cutting (n passes)."""
    p = [tuple(x) for x in pts]
    for _ in range(n):
        q = []
        m = len(p) if closed else len(p) - 1
        for i in range(m):
            a, b = p[i], p[(i + 1) % len(p)]
            q.append(tuple(0.75 * a[k] + 0.25 * b[k] for k in range(len(a))))
            q.append(tuple(0.25 * a[k] + 0.75 * b[k] for k in range(len(a))))
        if not closed:
            q = [p[0]] + q + [p[-1]]
        p = q
    return p


def sharpen(ob, angle=30):
    """Mark edges sharper than `angle` degrees as sharp, so smooth-shaded caps of cylinders and lathed
    parts stay flat instead of shading like a dome (added in B10)."""
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    lim = math.radians(angle)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim:
            e.smooth = False
    bm.to_mesh(me)
    bm.free()
    return ob
