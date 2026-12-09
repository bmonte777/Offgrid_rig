"""Gransfors Bruk Small Forest Axe, hero model (item: data/items/recovery/axe.json).

pick.dimensions_mm is null. Sizes from the item text and the maker's published figures: overall length
about 500 mm (item: "50 cm long"), head about 0.9 kg, edge about 75-80 mm, head about 140 mm from poll
to edge (estimate). Built as a hand-forged head lofted from cross-sections (boxy poll and eye, a
slimmer neck, the bit flaring into a slight beard and a convex edge), black forge scale on the cheeks
with the bright ground bevel along the edge and the stamped GB mark; a hickory handle lofted along
its length with the slim throat under the head, the swelling grip and the flared knob, the end grain
and wooden wedge showing through the top of the eye. Shown lying flat without its leather sheath.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/axe.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "axe"

# head profile along y (poll -> edge): top x, bottom x, half thickness z
HEAD = [  # y,      xhi,    xlo,     t
    (-0.034, 0.0100, -0.0420, 0.0125),
    (-0.020, 0.0110, -0.0460, 0.0140),
    (0.000, 0.0110, -0.0470, 0.0140),
    (0.018, 0.0095, -0.0445, 0.0128),
    (0.040, 0.0050, -0.0390, 0.0088),
    (0.060, 0.0060, -0.0430, 0.0058),
    (0.080, 0.0110, -0.0520, 0.0034),
    (0.095, 0.0150, -0.0590, 0.0019),
    (0.106, 0.0170, -0.0625, 0.0009),
]
# handle along x (top of eye -> knob): centre y, half width (y), half thickness (z)
HANDLE = [  # x,      yc,      ry,     rz
    (0.0150, -0.0030, 0.0135, 0.0100),
    (0.0000, -0.0030, 0.0138, 0.0104),
    (-0.0480, -0.0030, 0.0136, 0.0104),
    (-0.0700, -0.0025, 0.0122, 0.0098),
    (-0.1500, -0.0010, 0.0126, 0.0100),
    (-0.2600, 0.0010, 0.0134, 0.0105),
    (-0.3700, 0.0018, 0.0145, 0.0112),
    (-0.4350, 0.0020, 0.0150, 0.0116),
    (-0.4650, 0.0045, 0.0172, 0.0120),
    (-0.4800, 0.0060, 0.0185, 0.0118),
    (-0.4880, 0.0062, 0.0178, 0.0110),
    (-0.4920, 0.0060, 0.0150, 0.0092),
]


def interp(table, s, col):
    for a, b in zip(table, table[1:]):
        if a[0] <= s <= b[0] or b[0] <= s <= a[0]:
            t = (s - a[0]) / (b[0] - a[0])
            t = t * t * (3 - 2 * t)          # smoothstep between stations: no kinks
            return a[col] + (b[col] - a[col]) * t
    return table[-1][col] if s > table[-1][0] else table[0][col]


def head_material():
    """Black forge scale on the cheeks, bright ground steel along the edge bevel (object-space y)."""
    m, n, l, b = MAT.principled("AX_Head")
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sep.inputs["Vector"])
    wob = n.new("ShaderNodeTexNoise")
    wob.inputs["Scale"].default_value = 60
    wob.inputs["Detail"].default_value = 4
    l.new(tc.outputs["Object"], wob.inputs["Vector"])
    add = n.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = 0.008
    l.new(wob.outputs["Fac"], add.inputs[0])
    l.new(sep.outputs["Y"], add.inputs[2])
    edge = n.new("ShaderNodeMapRange")
    edge.inputs["From Min"].default_value = 0.0765
    edge.inputs["From Max"].default_value = 0.0785
    l.new(add.outputs["Value"], edge.inputs["Value"])
    # forge scale: near-black, mottled roughness and colour
    mot = n.new("ShaderNodeTexNoise")
    mot.inputs["Scale"].default_value = 180
    mot.inputs["Detail"].default_value = 8
    l.new(tc.outputs["Object"], mot.inputs["Vector"])
    scol = n.new("ShaderNodeValToRGB")
    scol.color_ramp.elements[0].color = MAT.srgb("#0f1011")
    scol.color_ramp.elements[1].color = MAT.srgb("#25262a")
    l.new(mot.outputs["Fac"], scol.inputs["Fac"])
    col = n.new("ShaderNodeMix")
    col.data_type = "RGBA"
    l.new(edge.outputs["Result"], col.inputs["Factor"])
    l.new(scol.outputs["Color"], col.inputs["A"])
    col.inputs["B"].default_value = MAT.srgb("#d3d6d9")
    l.new(col.outputs["Result"], b.inputs["Base Color"])
    met = n.new("ShaderNodeMapRange")
    met.inputs["To Min"].default_value = 0.55
    met.inputs["To Max"].default_value = 1.0
    l.new(edge.outputs["Result"], met.inputs["Value"])
    l.new(met.outputs["Result"], b.inputs["Metallic"])
    rgh = n.new("ShaderNodeMapRange")
    rgh.inputs["To Min"].default_value = 0.55
    rgh.inputs["To Max"].default_value = 0.34
    l.new(edge.outputs["Result"], rgh.inputs["Value"])
    l.new(rgh.outputs["Result"], b.inputs["Roughness"])
    # hammer-dimpled forging bump on the scale, fine grinding lines on the bevel
    vor = n.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 160
    l.new(tc.outputs["Object"], vor.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.0004
    inv = n.new("ShaderNodeMath")
    inv.operation = "MULTIPLY"
    one_minus = n.new("ShaderNodeMath")
    one_minus.operation = "SUBTRACT"
    one_minus.inputs[0].default_value = 1.0
    l.new(edge.outputs["Result"], one_minus.inputs[1])
    l.new(vor.outputs["Distance"], inv.inputs[0])
    l.new(one_minus.outputs["Value"], inv.inputs[1])
    l.new(inv.outputs["Value"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mats():
    return {
        "head": head_material(),
        "wood": MAT.wood("AX_Hickory", "#d4b086", "#a87c50", 0.42, grain=160, axis="X", coat=0.2),
        "end": MAT.wood("AX_EndGrain", "#b48a5e", "#7a5332", 0.6, grain=400, axis="Z", coat=0.0),
        "wedge": MAT.wood("AX_Wedge", "#d8b98e", "#a7835a", 0.55, grain=80, axis="Y", coat=0.0),
        "stamp": MAT.metal("AX_Stamp", "#8d9093", 0.38),
    }


def head(M):
    rings = []
    nu = 60
    y0, y1 = HEAD[0][0], HEAD[-1][0]
    for k in range(nu + 1):
        u = k / nu
        y = y0 + (y1 - y0) * u
        xhi, xlo, t = interp(HEAD, y, 1), interp(HEAD, y, 2), interp(HEAD, y, 3)
        cx, hx = (xhi + xlo) / 2, (xhi - xlo) / 2
        p = 0.30 if y < 0.03 else 0.30 + 0.4 * min(1, (y - 0.03) / 0.07)
        ring = []
        for (x, _, z) in S.superellipse(cx, 0, hx, t, 48, p, "XZ", y):
            # convex edge: the bit bows forward in the middle
            yy = y + 0.006 * u ** 6 * (1 - ((x - cx) / hx) ** 2)
            ring.append((x, yy, z))
        rings.append(ring)
    h = S.obj("AX_Head", S.loft_bm(rings), M["head"])
    S.soften(h, 0.0012, 2, 40)
    # GB stamp on the upper cheek, near the eye
    t = S.text("AX_GB", "GB", "georgiab.ttf", 0.0085, (-0.019, -0.006, 0.0140), M["stamp"],
               align="CENTER", facing="+Z", valign="CENTER", extrude=0.00012)
    t.rotation_euler = (0, 0, math.radians(-90))
    return [h, t]


def handle(M):
    rings = []
    x0, x1 = HANDLE[0][0], HANDLE[-1][0]
    n = 90
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        yc, ry, rz = interp(HANDLE, x, 1), interp(HANDLE, x, 2), interp(HANDLE, x, 3)
        # superellipse in its "XZ" plane returns (u, 0, v): u is y across the handle, v is z
        rings.append([(x, p[0], p[2]) for p in S.superellipse(yc, 0, ry, rz, 40, 0.85, "XZ")])
    hd = S.obj("AX_Handle", S.loft_bm(rings), M["wood"])
    S.soften(hd, 0.0015, 2, 40)
    # end grain and the wooden wedge across the top of the eye
    top = S.obj("AX_EndGrain", S.cyl_bm(1.0, 0.0006, (0, 0, 0), "X", 40), M["end"])
    top.scale = (1, 0.0130, 0.0096)
    top.location = (0.0150, -0.0030, 0)
    wedge = S.obj("AX_Wedge", S.box_bm((0.0008, 0.024, 0.0035), (0.0154, -0.0030, 0)), M["wedge"])
    return [hd, top, wedge]


def build_model():
    S.clear_product()
    M = mats()
    parts = head(M) + handle(M)
    # turned so the bit faces the camera with the head on the left; resting on the head cheek and knob
    root = S.group("AX", parts, (0, 0, 0.0140), (0, math.radians(0.3), math.radians(180 - 12)))
    return S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    size = build_model()
    studio.frame_camera(size, elev_deg=30)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
