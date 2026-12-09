"""Shared materials for catalogue hero renders (spec: catalogue/DESIGN.md, "Hero renders").

Split out of the fridge pilot in Task 12 batch B01. Every item script imports this module:

    import sys, importlib
    sys.path.insert(0, "K:/Claude Projects/Offgrid Rig/tools/blender")
    import materials as MAT; importlib.reload(MAT)
    body = MAT.plastic("X_Body", "#303336", 0.50, 2500, 0.10)

Every function makes a fresh material (an old one with the same name is removed) and returns it.
Colours are sRGB hex strings; `srgb()` converts to Blender's linear RGBA.
"""
import bpy


def srgb(h):
    """'#rrggbb' -> linear RGBA tuple."""
    def c(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (c(int(h[1:3], 16)), c(int(h[3:5], 16)), c(int(h[5:7], 16)), 1)


def principled(name):
    """Fresh node material: returns (material, nodes, links, principled BSDF)."""
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def _col(c):
    return srgb(c) if isinstance(c, str) else c


def _noise_bump(n, l, b, scale, strength, dist, coord="Object", detail=6):
    tc = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = detail
    noise.inputs["Roughness"].default_value = 0.6
    l.new(tc.outputs[coord], noise.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = dist
    l.new(noise.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return tc


def _rough_var(n, l, b, tc, rough, var, scale=18):
    """Break up roughness with a large noise so reflections are not CG-clean."""
    big = n.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value = scale
    l.new(tc.outputs["Object"], big.inputs["Vector"])
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = rough - var
    mr.inputs["To Max"].default_value = rough + var
    l.new(big.outputs["Fac"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], b.inputs["Roughness"])


def plastic(name, hexcol, rough, bump_scale, bump_strength, rough_var=0.08, bump_dist=0.0004):
    """Textured (moulded) plastic: fine noise bump + varied roughness."""
    m, n, l, b = principled(name)
    b.inputs["Base Color"].default_value = _col(hexcol)
    tc = _noise_bump(n, l, b, bump_scale, bump_strength, bump_dist)
    _rough_var(n, l, b, tc, rough, rough_var)
    b.inputs["Specular IOR Level"].default_value = 0.45
    return m


def brushed_aluminium(name="Alu_Brushed", rgba=(0.80, 0.81, 0.82, 1), rough=0.22, axis="Z"):
    """Brushed aluminium, grain along `axis` (object space)."""
    m, n, l, b = principled(name)
    b.inputs["Base Color"].default_value = _col(rgba)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough
    b.inputs["Anisotropic"].default_value = 0.7
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = {"X": (400, 1, 1), "Y": (1, 400, 1), "Z": (1, 1, 400)}[axis]
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 60
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    l.new(mp.outputs["Vector"], noise.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    l.new(noise.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def anodised(name, hexcol, rough=0.32, rough_var=0.05):
    """Anodised aluminium: tinted metal, satin, very fine grain."""
    m, n, l, b = principled(name)
    b.inputs["Base Color"].default_value = _col(hexcol)
    b.inputs["Metallic"].default_value = 1.0
    tc = _noise_bump(n, l, b, 3000, 0.04, 0.0002)
    _rough_var(n, l, b, tc, rough, rough_var, scale=40)
    return m


def powder_coat(name, hexcol, rough=0.42, gloss_coat=0.0):
    """Powder-coated metal: dielectric paint with an orange-peel bump."""
    m, n, l, b = principled(name)
    b.inputs["Base Color"].default_value = _col(hexcol)
    tc = _noise_bump(n, l, b, 700, 0.12, 0.0006, detail=3)
    _rough_var(n, l, b, tc, rough, 0.04, scale=25)
    b.inputs["Coat Weight"].default_value = gloss_coat
    b.inputs["Coat Roughness"].default_value = 0.15
    return m


def rubber(name, hexcol="#1b1c1d", rough=0.85):
    """Matte rubber or soft-touch elastomer."""
    m, n, l, b = principled(name)
    b.inputs["Base Color"].default_value = _col(hexcol)
    tc = _noise_bump(n, l, b, 1500, 0.2, 0.0003)
    _rough_var(n, l, b, tc, rough, 0.05)
    b.inputs["Specular IOR Level"].default_value = 0.3
    return m


def metal(name, hexcol, rough=0.3):
    """Plain metal (tinned copper, brass, zinc-plated steel, stainless)."""
    m, n, l, b = principled(name)
    b.inputs["Base Color"].default_value = _col(hexcol)
    b.inputs["Metallic"].default_value = 1.0
    tc = _noise_bump(n, l, b, 2000, 0.05, 0.0002)
    _rough_var(n, l, b, tc, rough, 0.06, scale=30)
    return m


def clear_plastic(name, tint="#f2f4f5", rough=0.06, ior=1.58):
    """Clear or smoked polycarbonate (covers, lenses)."""
    m, n, l, b = principled(name)
    b.inputs["Base Color"].default_value = _col(tint)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = ior
    return m


def emissive(name, hexcol, strength=4.0):
    """Lit LED or screen colour."""
    m, n, l, b = principled(name)
    c = _col(hexcol)
    b.inputs["Base Color"].default_value = c
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Roughness"].default_value = 0.3
    return m


def simple(name, rgba, rough, metallic=0.0, coat=0.0):
    """Untextured principled (prints, glass, small parts)."""
    m, n, l, b = principled(name)
    b.inputs["Base Color"].default_value = _col(rgba)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Coat Weight"].default_value = coat
    return m


def threaded(name, hexcol="#b8bbbe", rough=0.3, pitch=0.0015, axis="Z"):
    """Metal with a thread bump (bolts, studs); pitch in metres along `axis` (object space)."""
    m, n, l, b = principled(name)
    b.inputs["Base Color"].default_value = _col(hexcol)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough
    tc = n.new("ShaderNodeTexCoord")
    wave = n.new("ShaderNodeTexWave")
    wave.bands_direction = axis
    wave.wave_profile = "TRI"
    wave.inputs["Scale"].default_value = 0.6283 / pitch      # bands: period = 2*pi/10 / scale
    l.new(tc.outputs["Object"], wave.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    bump.inputs["Distance"].default_value = pitch * 0.3
    l.new(wave.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def fabric(name, hexcol, rough=0.85, weave=900.0, strength=0.25, sheen=0.4):
    """Woven nylon / polyester (Cordura, binding tape): crossed-wave weave bump + sheen."""
    m, n, l, b = principled(name)
    b.inputs["Base Color"].default_value = _col(hexcol)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.3
    try:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Roughness"].default_value = 0.4
    except KeyError:
        pass
    tc = n.new("ShaderNodeTexCoord")
    waves = []
    for d in ("X", "Z"):
        w = n.new("ShaderNodeTexWave")
        w.bands_direction = d
        w.inputs["Scale"].default_value = weave
        w.inputs["Distortion"].default_value = 1.5
        l.new(tc.outputs["Object"], w.inputs["Vector"])
        waves.append(w)
    mx = n.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    l.new(waves[0].outputs["Fac"], mx.inputs[0])
    l.new(waves[1].outputs["Fac"], mx.inputs[1])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = 0.0003
    l.new(mx.outputs["Value"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def carbon(name="Carbon", tow=0.003, coat=1.0, rough=0.32):
    """Twill carbon fibre under clear coat; tow = width of one weave tow in metres (object space).
    The weave runs diagonally on faces that look along Y (front/back)."""
    m, n, l, b = principled(name)
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0.7854, 0)
    mp.inputs["Scale"].default_value = (1 / tow, 1 / tow, 1 / tow)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    chk = n.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 1.0
    chk.inputs["Color1"].default_value = srgb("#16171a")
    chk.inputs["Color2"].default_value = srgb("#050606")
    l.new(mp.outputs["Vector"], chk.inputs["Vector"])
    l.new(chk.outputs["Color"], b.inputs["Base Color"])
    # the tows run at right angles: rough along one, smoother along the other
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = rough - 0.1
    mr.inputs["To Max"].default_value = rough + 0.1
    l.new(chk.outputs["Fac"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = 0.2
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.12
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    bump.inputs["Distance"].default_value = 0.0002
    l.new(chk.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def wood(name, light="#c9a074", dark="#8a6038", rough=0.45, grain=90.0, axis="X", coat=0.15):
    """Oiled or lacquered hardwood (hickory, ash handles; added in B10): long grain lines along `axis`
    (object space), distorted by noise, with darker latewood bands and a fine pore bump."""
    m, n, l, b = principled(name)
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    # stretch the coordinates along the grain so the wave bands run lengthwise
    mp.inputs["Scale"].default_value = {"X": (0.04, 1, 1), "Y": (1, 0.04, 1), "Z": (1, 1, 0.04)}[axis]
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    wave = n.new("ShaderNodeTexWave")
    wave.wave_type = "RINGS"
    wave.rings_direction = {"X": "X", "Y": "Y", "Z": "Z"}[axis]
    wave.inputs["Scale"].default_value = grain
    wave.inputs["Distortion"].default_value = 6.0
    wave.inputs["Detail"].default_value = 3.0
    wave.inputs["Detail Scale"].default_value = 1.5
    l.new(mp.outputs["Vector"], wave.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = srgb(light)
    ramp.color_ramp.elements[1].position = 0.95
    ramp.color_ramp.elements[1].color = srgb(dark)
    l.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    # large blotchy variation so the handle is not uniformly striped
    big = n.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value = 12
    l.new(tc.outputs["Object"], big.inputs["Vector"])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.25
    l.new(ramp.outputs["Color"], mix.inputs["A"])
    l.new(big.outputs["Color"], mix.inputs["B"])
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.25
    pore = n.new("ShaderNodeTexNoise")
    pore.inputs["Scale"].default_value = 1500
    l.new(mp.outputs["Vector"], pore.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.0002
    l.new(pore.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def leather(name, hexcol="#7a4a2a", rough=0.55):
    """Vegetable-tanned leather (sheaths, straps; added in B10): pebbled bump, uneven tone."""
    m, n, l, b = principled(name)
    tc = n.new("ShaderNodeTexCoord")
    big = n.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value = 30
    l.new(tc.outputs["Object"], big.inputs["Vector"])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = 0.0
    mix.inputs["A"].default_value = _col(hexcol)
    c = _col(hexcol)
    mix.inputs["B"].default_value = (c[0] * 0.7, c[1] * 0.7, c[2] * 0.7, 1)
    l.new(big.outputs["Fac"], mix.inputs["Factor"])
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    vor = n.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 900
    l.new(tc.outputs["Object"], vor.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.2
    bump.inputs["Distance"].default_value = 0.0002
    l.new(vor.outputs["Distance"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    _rough_var(n, l, b, tc, rough, 0.08)
    return m
