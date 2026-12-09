"""Shared display helpers for device hero models (added in Task 12 batch B05).

Lit screens read as glass: a dark base colour with emission for the picture and a clear coat
that picks up the studio. `map_material()` is a procedural topo map (terrain tints, contour lines,
water) in the plate's object space, for navigation screens; `lit()` is a flat lit colour with the
same glassy finish; `route()` lays a flat route line on a -Y facing screen.

    import screens as SC
    m = SC.map_material("TB_Map", scale=28.0, strength=1.6)
"""
import bpy
import materials as MAT
import shapes as S


def _glass_out(n, l, b, emit_socket, strength, coat):
    b.inputs["Base Color"].default_value = (0.012, 0.013, 0.015, 1)
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.04
    l.new(emit_socket, b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength


def lit(name, hexcol, strength=1.5, coat=0.6):
    """Flat lit screen colour behind glass."""
    m, n, l, b = MAT.principled(name)
    rgb = n.new("ShaderNodeRGB")
    rgb.outputs[0].default_value = MAT.srgb(hexcol)
    _glass_out(n, l, b, rgb.outputs[0], strength, coat)
    return m


def map_material(name, scale=30.0, strength=1.6, coat=0.6, seed=3.0, contours=16):
    """Topographic map: pale green lowlands to beige and tan uplands, brown contour lines, blue water.
    `scale` is features per metre of the plate's object space (larger = denser map)."""
    m, n, l, b = MAT.principled(name)
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (seed, seed * 0.7, 0)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Roughness"].default_value = 0.45
    l.new(mp.outputs["Vector"], noise.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.34, MAT.srgb("#7fb6dc")      # water
    cr.elements[1].position, cr.elements[1].color = 0.70, MAT.srgb("#c4a77c")      # upland
    for pos, col in ((0.36, "#b5d79f"), (0.50, "#dce2bd"), (0.60, "#e2d0a6")):
        e = cr.elements.new(pos)
        e.color = MAT.srgb(col)
    cr.interpolation = "LINEAR"
    l.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    # contour lines: fract(e * k) near 0 -> line
    mul = n.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = contours
    l.new(noise.outputs["Fac"], mul.inputs[0])
    fr = n.new("ShaderNodeMath")
    fr.operation = "FRACT"
    l.new(mul.outputs[0], fr.inputs[0])
    rng = n.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value = 0.0
    rng.inputs["From Max"].default_value = 0.10
    rng.inputs["To Min"].default_value = 0.55
    rng.inputs["To Max"].default_value = 0.0
    l.new(fr.outputs[0], rng.inputs["Value"])
    # no contours over water
    wet = n.new("ShaderNodeMath")
    wet.operation = "GREATER_THAN"
    wet.inputs[1].default_value = 0.355
    l.new(noise.outputs["Fac"], wet.inputs[0])
    k = n.new("ShaderNodeMath")
    k.operation = "MULTIPLY"
    l.new(rng.outputs["Result"], k.inputs[0])
    l.new(wet.outputs[0], k.inputs[1])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    l.new(k.outputs[0], mix.inputs["Factor"])
    l.new(ramp.outputs["Color"], mix.inputs[6])
    mix.inputs[7].default_value = MAT.srgb("#9a7b55")
    _glass_out(n, l, b, mix.outputs[2], strength, coat)
    return m


def route(name, pts, y, mat, r=0.0007):
    """Flat route line on a -Y facing screen at depth y; pts are (x, z) pairs."""
    ob = S.tube(name, [(x, 0.0, z) for x, z in pts], r, mat)
    ob.location.y = y
    ob.scale = (1, 0.25, 1)
    return ob
