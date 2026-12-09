"""Dometic CFX5 75DZ hero model (item: data/items/food/fridge-freezer.json).

892 x 495 x 472 mm (L x W x H). Built from the Dometic product photos: slate-grey body,
proud end frames with a recessed end panel, folding handles with aluminium pivots,
two textured lids, recessed front panel with the wordmark, display at the top of the
right-hand end.

Run inside Blender after studio.py:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/studio.py").read())
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/fridge_freezer.py").read())
    build_all()
"""
import bpy, bmesh, math
from mathutils import Vector

L, W, H = 0.892, 0.495, 0.472
FRAME_X = 0.075             # end frame thickness along X
LID_Z0, LID_T = 0.408, 0.064
HZ = 0.25                   # handle height
PROD = "Product"


# ---------------------------------------------------------------- materials --
def _principled(name):
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def _srgb(h):
    def c(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (c(int(h[1:3], 16)), c(int(h[3:5], 16)), c(int(h[5:7], 16)), 1)


def plastic(name, hexcol, rough, bump_scale, bump_strength, rough_var=0.08, bump_dist=0.0004):
    m, n, l, b = _principled(name)
    b.inputs["Base Color"].default_value = _srgb(hexcol)
    tc = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = bump_scale
    noise.inputs["Detail"].default_value = 6
    noise.inputs["Roughness"].default_value = 0.6
    l.new(tc.outputs["Object"], noise.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = bump_dist
    l.new(noise.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    # break up roughness a little with a larger noise so reflections are not CG-clean
    big = n.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value = 18
    l.new(tc.outputs["Object"], big.inputs["Vector"])
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = rough - rough_var
    mr.inputs["To Max"].default_value = rough + rough_var
    l.new(big.outputs["Fac"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.45
    return m


def aluminium():
    m, n, l, b = _principled("CFX_Aluminium")
    b.inputs["Base Color"].default_value = (0.80, 0.81, 0.82, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.22
    b.inputs["Anisotropic"].default_value = 0.7
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 1, 400)       # brushing along Z
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 60
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    l.new(mp.outputs["Vector"], noise.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    l.new(noise.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def simple(name, rgba, rough, metallic=0.0, coat=0.0):
    m, n, l, b = _principled(name)
    b.inputs["Base Color"].default_value = rgba
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Coat Weight"].default_value = coat
    return m


def make_materials():
    return {
        "body": plastic("CFX_Body", "#303336", 0.50, 2500, 0.10),
        "frame": plastic("CFX_Frame", "#2e3134", 0.42, 2500, 0.08),
        "lid": plastic("CFX_Lid", "#383b3e", 0.70, 450, 0.9, 0.05, bump_dist=0.0015),
        "rubber": plastic("CFX_Rubber", "#1d1e1f", 0.80, 1800, 0.15, 0.04),
        "alu": aluminium(),
        "print": simple("CFX_Print", _srgb("#c9cacb"), 0.45),
        "glass": simple("CFX_Glass", (0.006, 0.006, 0.007, 1), 0.08),
        "panel": plastic("CFX_PanelBlack", "#141516", 0.45, 2500, 0.05, 0.03),
        "button": simple("CFX_Button", _srgb("#2a2c2e"), 0.35),
    }


# ----------------------------------------------------------------- geometry --
def _coll():
    c = bpy.data.collections.get(PROD)
    if not c:
        c = bpy.data.collections.new(PROD)
        bpy.context.scene.collection.children.link(c)
    return c


def _obj(name, bm, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    _coll().objects.link(ob)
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


def soften(ob, width=0.0015, segs=3, angle=35):
    m = ob.modifiers.new("Soft edges", "BEVEL")
    m.width = width
    m.segments = segs
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(angle)
    m.harden_normals = True
    m.miter_outer = "MITER_ARC"
    return ob


def cut(ob, cutter_bm, name):
    c = _obj(name, cutter_bm, smooth=False)
    c.display_type = "WIRE"
    c.hide_render = True
    c.parent = ob
    c.matrix_parent_inverse = ob.matrix_world.inverted()
    mod = ob.modifiers.new(name, "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = c
    return c


def chamfer_box_bm(size, center, ch):
    bm = box_bm(size, center)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=ch, offset_type="OFFSET", segments=1, affect="EDGES")
    return bm


def text(name, body, font, size, loc, mat, align="LEFT", spacing=1.0, extrude=0.0003):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.space_character = spacing
    ob = bpy.data.objects.new(name, cu)
    ob.location = loc
    ob.rotation_euler = (math.radians(90), 0, 0)   # face -Y
    _coll().objects.link(ob)
    cu.materials.append(mat)
    return ob


def chevron_mark(name, origin, s, mat, facing="-Y"):
    """Two stacked chevrons, a simplified stand-in for the brand mark. origin = centre, s = height (m)."""
    bm = bmesh.new()
    t = s * 0.22                                      # stroke thickness
    def chev(dx, dy):
        pts = [(0, 0), (s * 0.5, s * 0.5), (s * 0.5 + t, s * 0.5), (t, 0), (s * 0.5 + t, -s * 0.5), (s * 0.5, -s * 0.5)]
        vs = [bm.verts.new((-x + dx + s * 0.5, 0, y + dy)) for x, y in pts]  # points right
        bm.faces.new(vs[::-1])
    chev(-s * 0.55, 0)
    chev(-s * 0.05, 0)
    ob = _obj(name, bm, mat, smooth=False)
    sol = ob.modifiers.new("Thickness", "SOLIDIFY")
    sol.thickness = 0.0004
    ob.location = origin
    if facing == "+X":
        ob.rotation_euler = (0, 0, math.radians(90))
    elif facing == "-X":
        ob.rotation_euler = (0, 0, math.radians(-90))
    return ob


def build_model():
    old = bpy.data.collections.get(PROD)
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    M = make_materials()
    parts = {}

    # base skirt (rubber band at floor level)
    bm = round_edges(box_bm((L - 0.03, W - 0.02, 0.026), (0, 0, 0.013)), 0, 0.05)
    parts["skirt"] = soften(_obj("CFX_Skirt", bm, M["rubber"]), 0.003)

    # middle body, with the recessed front panel
    body_lx = L - 2 * FRAME_X + 0.02
    bm = round_edges(box_bm((body_lx, W - 0.02, 0.396), (0, 0, 0.012 + 0.198)), 0, 0.06)
    body = soften(_obj("CFX_Body", bm, M["body"]), 0.002)
    cut(body, chamfer_box_bm((0.70, 0.02, 0.33), (0, -(W - 0.02) / 2 - 0.006, 0.205), 0.0035), "CFX_FrontRecess_cut")
    soften(body, 0.0012, 2, 30).name = "Soft recess"
    parts["body"] = body

    # end frames with recessed end panels
    for side in (-1, 1):
        cx = side * (L / 2 - FRAME_X / 2)
        bm = round_edges(box_bm((FRAME_X, W, 0.402), (cx, 0, 0.004 + 0.201)), 0, 0.072)
        fr = _obj(f"CFX_Frame_{'R' if side > 0 else 'L'}", bm, M["frame"])
        rb = round_edges(box_bm((0.03, 0.40, 0.29), (side * (L / 2), 0, 0.19)), 0, 0.035)
        cut(fr, rb, f"CFX_EndRecess_cut_{side}")
        if side > 0:   # display pocket in the top band of the right-hand frame
            cut(fr, round_edges(box_bm((0.012, 0.15, 0.036), (L / 2, 0, 0.372)), 0, 0.006, 4), "CFX_Display_cut")
        soften(fr, 0.0022)
        parts[fr.name] = fr

        # folding handle: two aluminium pivots + black bar, folded flat against the end panel
        px = side * (L / 2 - 0.015 + 0.016)
        for py in (-0.105, 0.105):
            bm = box_bm((0.032, 0.034, 0.050), (px, py, HZ))
            round_edges(bm, 0, 0.008, 4)
            pv = soften(_obj(f"CFX_Pivot_{side}_{py:+.2f}", bm, M["alu"]), 0.003, 3)
            parts[pv.name] = pv
            # dark axle cap on the pivot face
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.0075, radius2=0.0075, depth=0.004)
            for v in bm.verts:
                v.co = Vector((v.co.z * side + px + side * 0.017, v.co.x + py, v.co.y + HZ))
            parts[f"cap{side}{py}"] = _obj(f"CFX_AxleCap_{side}_{py:+.2f}", bm, M["button"])
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=0.0115, radius2=0.0115, depth=0.180)
        for v in bm.verts:   # cylinder along Y
            v.co = Vector((v.co.x + px + side * 0.004, v.co.z, v.co.y + HZ))
        parts[f"bar{side}"] = soften(_obj(f"CFX_HandleBar_{side}", bm, M["rubber"]), 0.002)

        # brand mark above the handle
        chevron_mark(f"CFX_EndMark_{side}", (side * (L / 2 - 0.0148), 0, 0.305), 0.022, M["print"],
                     "+X" if side > 0 else "-X")

    # control panel in the pocket: matte black plate, glossy screen, USB flap, two soft-touch buttons
    px0 = L / 2 - 0.0035                       # plate face, 3.5 mm below the frame surface
    bm = round_edges(box_bm((0.006, 0.146, 0.032), (px0 - 0.003, 0, 0.372)), 0, 0.005, 4)
    parts["plate"] = _obj("CFX_Panel", bm, M["panel"])
    bm = round_edges(box_bm((0.001, 0.050, 0.020), (px0 + 0.0003, -0.004, 0.372)), 0, 0.002, 3)
    parts["screen"] = _obj("CFX_Screen", bm, M["glass"])
    bm = round_edges(box_bm((0.002, 0.026, 0.022), (px0 + 0.0008, -0.050, 0.372)), 0, 0.003, 3)
    parts["usb"] = soften(_obj("CFX_USBFlap", bm, M["rubber"]), 0.0006, 2)
    for by in (0.040, 0.058):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.0055, radius2=0.0055, depth=0.0016)
        for v in bm.verts:
            v.co = Vector((v.co.z + px0 + 0.0008, v.co.x + by, v.co.y + 0.372))
        parts[f"btn{by}"] = soften(_obj(f"CFX_Button_{by:+.3f}", bm, M["button"]), 0.0005, 2)

    # lids: two slabs, outer ends rounded in plan, textured tops
    gap = 0.006
    lx = (L - 0.012 - gap) / 2
    for side in (-1, 1):
        cx = side * (gap / 2 + lx / 2)
        bm = box_bm((lx, W + 0.002, LID_T), (cx, 0, LID_Z0 + LID_T / 2))
        outer = side * (L / 2 - 0.006)
        round_edges(bm, 2, 0.065, 10, pick=lambda e, o=outer: abs(e.verts[0].co.x - o) < 1e-4)
        lid = soften(_obj(f"CFX_Lid_{'R' if side > 0 else 'L'}", bm, M["lid"]), 0.005, 4, 30)
        parts[lid.name] = lid
        # dark gasket line under each lid
        bm = box_bm((lx - 0.02, W - 0.03, 0.006), (cx, 0, LID_Z0 - 0.002))
        parts[f"gasket{side}"] = _obj(f"CFX_Gasket_{side}", bm, M["rubber"])

    # wordmark and model name on the front panel
    y = -(W - 0.02) / 2 + 0.004 - 0.0001     # printed on the recess floor (recess is 4 mm deep)
    text("CFX_Wordmark", "DOMETIC", "C:/Windows/Fonts/segoeuib.ttf", 0.050, (-0.290, y, 0.312), M["print"], spacing=1.08)
    chevron_mark("CFX_FrontMark", (-0.318, y, 0.3295), 0.034, M["print"])
    text("CFX_Model", "CFX", "C:/Windows/Fonts/segoeuil.ttf", 0.046, (0.330, y, 0.312), M["print"], align="RIGHT", spacing=1.1)
    return parts


def build_all(thumb_path=None):
    clear_scene()
    build_studio(product_scale=1.0, samples=512)
    build_model()
    frame_camera((L, W, H), fill=0.70)
    if thumb_path:
        thumb(thumb_path)


def thumb(path, pct=25, samples=48):
    s = bpy.context.scene
    old = (s.render.resolution_percentage, s.cycles.samples)
    s.render.resolution_percentage, s.cycles.samples = pct, samples
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    s.render.resolution_percentage, s.cycles.samples = old
