"""Tyre levers and bead tools, flat-lay hero (item: data/items/recovery/bead-breaking-kit.json).

pick.dimensions_mm is null and the make is generic ("2 x 500-600 mm tyre levers and bead lube"). Shown
as a kit flat-lay (catalogue/DESIGN.md, "Kits and assemblies"): two forged steel tyre levers 550 mm long
(a spoon-end and a duckbill-end lever, 26 x 9 mm bar; estimate inside the item's 500-600 mm), a 1 kg tub
of tyre mounting paste (about 110 mm across and 95 mm tall, estimate) and its round paste brush. No
WebSearch: generic items. Levers lofted from sections along their length, black powder coat with the
ground steel working ends; tub turned as a solid of revolution with a wrapped label (shapes.wrap_cyl).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/bead_breaking_kit.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, soft as SF
for _m in (MAT, S, studio, SF):
    importlib.reload(_m)

ITEM = "bead-breaking-kit"
L = 0.550


def lever_material():
    """Black powder coat along the bar, ground bright steel on both working ends (object-space x)."""
    m, n, l, b = MAT.principled("BB_Lever")
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sep.inputs["Vector"])
    ab = n.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    l.new(sep.outputs["X"], ab.inputs[0])
    wob = n.new("ShaderNodeTexNoise")
    wob.inputs["Scale"].default_value = 90
    l.new(tc.outputs["Object"], wob.inputs["Vector"])
    add = n.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = 0.006
    l.new(wob.outputs["Fac"], add.inputs[0])
    l.new(ab.outputs["Value"], add.inputs[2])
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = L / 2 - 0.072
    mr.inputs["From Max"].default_value = L / 2 - 0.068
    l.new(add.outputs["Value"], mr.inputs["Value"])
    col = n.new("ShaderNodeMix")
    col.data_type = "RGBA"
    l.new(mr.outputs["Result"], col.inputs["Factor"])
    col.inputs["A"].default_value = MAT.srgb("#121314")
    col.inputs["B"].default_value = MAT.srgb("#b9bcc0")
    l.new(col.outputs["Result"], b.inputs["Base Color"])
    l.new(mr.outputs["Result"], b.inputs["Metallic"])
    rg = n.new("ShaderNodeMapRange")
    rg.inputs["To Min"].default_value = 0.45
    rg.inputs["To Max"].default_value = 0.30
    l.new(mr.outputs["Result"], rg.inputs["Value"])
    l.new(rg.outputs["Result"], b.inputs["Roughness"])
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 700
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.1
    bump.inputs["Distance"].default_value = 0.0005
    l.new(nz.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.25
    return m


def mats():
    return {
        "lever": lever_material(),
        "tub": MAT.plastic("BB_Tub", "#eceeec", 0.38, 2600, 0.04),
        "lid": MAT.plastic("BB_Lid", "#1f5aa6", 0.36, 2600, 0.05),
        "label": SF.gloss_print("BB_Label", "#f4f3ee", 0.35, 0.1),
        "band": SF.gloss_print("BB_Band", "#1f5aa6", 0.35, 0.1),
        "print": MAT.simple("BB_Print", "#141516", 0.5),
        "white": MAT.simple("BB_White", "#f4f4f0", 0.45),
        "wood": MAT.wood("BB_Wood", "#d6b58a", "#a98258", 0.5, grain=150, axis="Z", coat=0.05),
        "bristle": MAT.fabric("BB_Bristle", "#e6dccb", 0.75, weave=9000, strength=0.4, sheen=0.2),
        "ferrule": MAT.metal("BB_Ferrule", "#bfc2c5", 0.3),
    }


def lever(name, M, end="spoon"):
    """Bar along X centred on the origin, lying on its flat; the +X end is the working tip that rises
    off the floor (spoon: wide and thin, bent up 18 deg; duckbill: narrow curved hook)."""
    rings = []
    n = 120
    for k in range(n + 1):
        x = -L / 2 + L * k / n
        u = (x + L / 2) / L
        w, t = 0.013, 0.0045                      # half width, half thickness of the bar
        z = 0.0
        # far end: rounded, slightly narrower butt
        if u < 0.06:
            f = u / 0.06
            w = 0.011 + 0.002 * f
        e = (x - (L / 2 - 0.085)) / 0.085          # 0..1 over the last 85 mm
        if e > 0:
            if end == "spoon":
                w = 0.013 + 0.006 * math.sin(min(1, e) * math.pi / 2)
                t = 0.0045 - 0.0028 * e
                z = 0.022 * e ** 2
            else:
                w = 0.013 - 0.004 * e
                t = 0.0045 - 0.0015 * e
                z = 0.030 * e ** 2.4
        rings.append([(x, p[0], p[2] + z) for p in S.superellipse(0, 0, w, t, 32, 0.35, "XZ")])
    ob = S.obj(name, S.loft_bm(rings), M["lever"])
    S.soften(ob, 0.0008, 2, 40)
    return ob


def tub(M, loc):
    parts = []
    R, H = 0.055, 0.082
    body = S.obj("BB_TubBody", S.lathe_bm([(0, 0), (R * 0.93, 0), (R * 0.95, 0.003), (R, H)], (0, 0, 0), 96),
                 M["tub"])
    S.sharpen(body, 30)
    parts.append(body)
    lid = S.obj("BB_TubLid", S.lathe_bm([(0, H - 0.004), (R + 0.0035, H - 0.004), (R + 0.0040, H + 0.012),
                                         (R + 0.002, H + 0.0145), (0, H + 0.0145)], (0, 0, 0), 96), M["lid"])
    S.sharpen(lid, 30)
    S.soften(lid, 0.0012, 2, 25)
    parts.append(lid)
    # grip ribs round the lid skirt
    for k in range(60):
        a = 2 * math.pi * k / 60
        rr = R + 0.0042
        parts.append(S.obj(f"BB_LidRib{k}", S.box_bm((0.0012, 0.0012, 0.012), (rr * math.cos(a), rr * math.sin(a), H + 0.004)),
                           M["lid"]))
    # wrapped label: white field with a blue band and the print
    Rl = R * 0.985 + 0.0004
    zl = 0.040
    lab = S.plate("BB_LabelField", 0.200, 0.052, (0, -Rl, zl), M["label"])
    parts.append(S.wrap_cyl(lab, Rl, a0_deg=35))
    band = S.plate("BB_LabelBand", 0.200, 0.010, (0, -Rl - 0.0002, zl + 0.021), M["band"])
    parts.append(S.wrap_cyl(band, Rl + 0.0002, a0_deg=35))
    for nm, body_, sz, z in (("BB_T1", "TYRE MOUNTING", 0.0085, zl + 0.004), ("BB_T2", "PASTE", 0.0130, zl - 0.011),
                             ("BB_T3", "1 kg", 0.0060, zl - 0.020)):
        t = S.text(nm, body_, "arialbd.ttf", sz, (0, -Rl - 0.0004, z), M["print"], align="CENTER",
                   valign="CENTER", extrude=0.00004)
        parts.append(S.wrap_cyl(t, Rl + 0.0004, a0_deg=35))
    return S.group("BB_Tub", parts, loc)


def brush(M, loc, rot_z):
    parts = []
    hd = S.obj("BB_BrushHandle", S.lathe_bm([(0, 0), (0.0045, 0.0), (0.0065, 0.010), (0.0072, 0.090),
                                             (0.0085, 0.150), (0.0090, 0.160), (0, 0.160)], (0, 0, 0), 32), M["wood"])
    parts.append(hd)
    parts.append(S.obj("BB_Ferrule", S.lathe_bm([(0, 0.158), (0.0105, 0.158), (0.0115, 0.185), (0, 0.185)],
                                                (0, 0, 0), 48), M["ferrule"]))
    br = S.obj("BB_Bristles", S.lathe_bm([(0, 0.183), (0.0120, 0.183), (0.0135, 0.215), (0.010, 0.225),
                                          (0, 0.227)], (0, 0, 0), 48), M["bristle"])
    parts.append(br)
    g = S.group("BB_Brush", parts, (0, 0, 0), (0, math.radians(90), 0))
    g.location = (0, 0, 0.0135)
    return S.group("BB_BrushG", [g], loc, (0, 0, rot_z))


def build_model():
    S.clear_product()
    M = mats()
    a = lever("BB_LeverSpoon", M, "spoon")
    S.group("BB_LA", [a], (0.0, 0.040, 0.0045), (0, 0, math.radians(8)))
    b = lever("BB_LeverBill", M, "bill")
    S.group("BB_LB", [b], (0.0, -0.005, 0.0045), (0, 0, math.radians(188)))
    tub(M, (0.115, -0.125, 0.0))
    brush(M, (-0.215, -0.120, 0.0), math.radians(-6))
    return S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    size = build_model()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.82, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
