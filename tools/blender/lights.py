"""Shared parts for lamps and torches (added in B07): open reflector cups, LED emitters, lens discs,
TIR optics and a common lamp material set.

Lamp parts are built "face up": the light shines along +Z and +Y is the lamp's top. Group the parts
and rotate the group by (90 deg, 0, 0) so the lamp faces -Y (the camera side) with its top up +Z.

    import lights as L; importlib.reload(L)
"""
import math
import bmesh
import materials as MAT, shapes as S

FACE_FRONT = (math.radians(90), 0, 0)    # group rotation: lamp +Z (beam) -> world -Y, lamp +Y -> world +Z


def mats(prefix="L", housing="#0b0c0d"):
    M = {
        "house": MAT.plastic(f"{prefix}_Housing", housing, 0.55, 900, 0.08),
        "cast": MAT.plastic(f"{prefix}_Cast", housing, 0.42, 700, 0.06),
        "chrome": MAT.metal(f"{prefix}_Chrome", "#e9eaec", 0.10),
        "satin": MAT.metal(f"{prefix}_Satin", "#cfd1d4", 0.16),
        "lens": lens_material(f"{prefix}_Lens"),
        "led": MAT.simple(f"{prefix}_LED", (0.95, 0.80, 0.30, 1), 0.25),
        "ledbase": MAT.simple(f"{prefix}_LEDBase", (0.90, 0.90, 0.88, 1), 0.35),
        "steel": MAT.metal(f"{prefix}_Steel", "#c3c6c9", 0.22),
        "rub": MAT.rubber(f"{prefix}_Rub", "#161718", 0.82),
        "print": MAT.simple(f"{prefix}_Print", (0.93, 0.93, 0.92, 1), 0.5),
        "dark": MAT.simple(f"{prefix}_Dark", (0.012, 0.012, 0.013, 1), 0.6),
    }
    # satin black die-cast: keep the white sweep from washing the housing out to grey
    M["cast"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.22
    return M


def lens_material(name, tint="#f4f6f7", rough=0.02, ior=1.586):
    """Clear polycarbonate lens that lets shadow and diffuse rays straight through, so the reflector and
    LEDs behind it are lit by the studio instead of sitting in the dark (no caustics needed)."""
    m = MAT.clear_plastic(name, tint, rough, ior)
    n, l = m.node_tree.nodes, m.node_tree.links
    out = n["Material Output"]
    bsdf = n["Principled BSDF"]
    lp = n.new("ShaderNodeLightPath")
    mx = n.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    l.new(lp.outputs["Is Shadow Ray"], mx.inputs[0])
    l.new(lp.outputs["Is Diffuse Ray"], mx.inputs[1])
    tr = n.new("ShaderNodeBsdfTransparent")
    mix = n.new("ShaderNodeMixShader")
    l.new(mx.outputs["Value"], mix.inputs["Fac"])
    l.new(bsdf.outputs["BSDF"], mix.inputs[1])
    l.new(tr.outputs["BSDF"], mix.inputs[2])
    l.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def cup_bm(r_top, depth, center=(0, 0, 0), r_bot=None, segs=48, steps=8):
    """Open parabolic reflector cup, opening up +Z (bottom at center z, rim at z + depth)."""
    r_bot = r_top * 0.18 if r_bot is None else r_bot
    prof = [(0.0, 0.0)]
    for i in range(steps + 1):
        t = i / steps
        prof.append((r_bot + (r_top - r_bot) * math.sqrt(t), depth * t))
    bm = S.lathe_bm(prof, center, segs)
    top = center[2] + depth
    for f in [f for f in bm.faces if all(abs(v.co.z - top) < 1e-7 for v in f.verts)]:
        bm.faces.remove(f)
    return bm


def cup(name, r_top, depth, loc, M, mat="chrome", r_bot=None, segs=48):
    return S.obj(name, cup_bm(r_top, depth, loc, r_bot, segs), M[mat])


def led(name, loc, M, size=0.0035, mat="led"):
    """LED package lying in the XY plane at loc (z = top of its base), facing +Z."""
    x, y, z = loc
    base = S.obj(name + "_Base", S.box_bm((size, size, 0.0008), (x, y, z - 0.0004)), M["ledbase"], smooth=False)
    die = S.obj(name, S.cyl_bm(size * 0.42, 0.0005, (x, y, z + 0.0002), "Z", 24), M[mat])
    return [base, die]


def tir_bm(r_top, depth, center=(0, 0, 0), segs=40):
    """Solid TIR optic (cone with a dished top) for flood/spot lenses: opens up +Z."""
    prof = [(0.0, 0.0), (r_top * 0.25, 0.0), (r_top, depth), (r_top * 0.95, depth),
            (r_top * 0.3, depth * 0.92), (0.0, depth * 0.92)]
    return S.lathe_bm(prof, center, segs)


def disc(name, r, thick, z, M, mat="lens", segs=96, cx=0.0, cy=0.0):
    ob = S.obj(name, S.cyl_bm(r, thick, (cx, cy, z + thick / 2), "Z", segs), M[mat])
    return S.soften(ob, min(0.0006, thick / 3), 2)      # flat faces: smooth n-gon caps would act as a lens


def ring_bm(profile, center=(0, 0, 0), segs=96):
    """Ring (bezel, gasket, trim) of revolution about Z from an (r, z) profile whose ends both have r > 0:
    like shapes.lathe_bm but the two end loops are joined to each other instead of capped with discs."""
    bm = S.lathe_bm(profile, center, segs)
    for f in [f for f in bm.faces if len(f.verts) == segs]:
        bm.faces.remove(f)
    bmesh.ops.bridge_loops(bm, edges=[e for e in bm.edges if e.is_boundary])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def drop_to_floor(root, clearance=0.0):
    """Move the group `root` up or down so the lowest point of its child meshes sits on the floor."""
    import bpy
    from mathutils import Vector
    bpy.context.view_layer.update()
    lo = 1e9
    dg = bpy.context.evaluated_depsgraph_get()
    for o in root.children_recursive:
        if o.hide_render or o.type not in ("MESH", "CURVE", "FONT"):
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        for v in me.vertices:
            lo = min(lo, (o.matrix_world @ v.co).z)
        ev.to_mesh_clear()
    root.location.z += clearance - lo
    bpy.context.view_layer.update()
    return root


def headband(name, a, b, width, mat, thick=0.0016, z0=0.0, n=96, squash=0.0):
    """Elastic headband standing on its edge in an oval loop on the floor: half-widths a (x) and b (y),
    the front of the loop at (0, 0) (where the lamp's back plate sits) and the back at (0, 2b).
    `squash` flattens the front so it runs straight behind the lamp."""
    import bpy
    bm = bmesh.new()
    lo, hi = [], []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = a * math.sin(t), b - b * math.cos(t)
        if squash:      # ease the front flat with a smooth falloff (no kink)
            f = max(0.0, 1.0 - y / (b * 0.6))
            y *= 1 - squash * f * f * (3 - 2 * f)
        lo.append(bm.verts.new((x, y, z0)))
        hi.append(bm.verts.new((x, y, z0 + width)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    ob = S.obj(name, bm, mat)
    so = ob.modifiers.new("Thickness", "SOLIDIFY")
    so.thickness = thick
    so.offset = 0.0
    sub = ob.modifiers.new("Soft", "BEVEL")
    sub.width = thick * 0.35
    sub.segments = 2
    return ob


def band_fabric(name, hexcol, rough=0.8):
    """Woven elastic headband: fine fabric weave."""
    return MAT.fabric(name, hexcol, rough, weave=2600.0, strength=0.35, sheen=0.35)


def gel_material(name, tint_rgb, gloss_rough=0.04, ior=1.6, gloss=1.0):
    """Thin coloured filter (lighting gel, tinted acrylic): straight-through coloured transparency for
    every ray (no refraction, so the white sweep shows through as the filter colour and its shadow is
    tinted), with a Fresnel-weighted gloss coat for the sheen. tint_rgb is linear transmission per surface."""
    import bpy
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    for x in list(n):
        n.remove(x)
    out = n.new("ShaderNodeOutputMaterial")
    tr = n.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (*tint_rgb, 1)
    gl = n.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = gloss_rough
    # Schlick Fresnel from the two-sided facing term (the Fresnel node flips IOR on back faces and goes
    # mirror-like at grazing angles, which turns single-surface film black)
    lw = n.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    pw = n.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 5.0
    f0 = ((ior - 1) / (ior + 1)) ** 2
    ma = n.new("ShaderNodeMath")
    ma.operation = "MULTIPLY_ADD"
    ma.inputs[1].default_value = (1 - f0) * gloss
    ma.inputs[2].default_value = f0 * gloss
    l.new(lw.outputs["Facing"], pw.inputs[0])
    l.new(pw.outputs["Value"], ma.inputs[0])
    mix = n.new("ShaderNodeMixShader")
    l.new(ma.outputs["Value"], mix.inputs["Fac"])
    l.new(tr.outputs["BSDF"], mix.inputs[1])
    l.new(gl.outputs["BSDF"], mix.inputs[2])
    l.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m
