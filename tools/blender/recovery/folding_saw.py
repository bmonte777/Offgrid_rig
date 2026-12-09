"""Silky Bigboy 2000 folding saw, 360 mm XL teeth, hero model (item: data/items/recovery/folding-saw.json).

pick.dimensions_mm is null. One WebSearch (retailer listings: Knifeworks, Varusteleka, Dictum): 765 mm
open, 405 mm closed, 360 mm blade 1.8 mm thick, 6.5 teeth per 30 mm (XL teeth), about 450 g. Blade
width about 38 mm at the pivot tapering to about 24 mm at the tip (estimate). Built as the hard-chromed
blade from an outline with impulse-hardened (dark-tipped) teeth along its lower edge, a straight back
running into the rounded tip and the Silky print; the curved pistol handle lofted from sections with
its black rubber overmould, a dark-grey plastic head where the blade folds in, the pivot bolt, the
lock lever and the lanyard hole. Shown open, lying flat, teeth toward the camera.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/folding_saw.py").read())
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

ITEM = "folding-saw"
BLADE_L = 0.360           # pivot to tip
T_BLADE = 0.0018
PITCH = 0.030 / 6.5
HANDLE_L = 0.385          # pivot to butt (765 - 360 - overlap)
HZ = 0.0128               # handle half thickness; the blade sits at mid-height


def blade_material():
    """Hard chrome with fine lengthwise grinding, darker impulse-hardened tooth tips (object-space y)."""
    m, n, l, b = MAT.principled("SW_Blade")
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sep.inputs["Vector"])
    tip = n.new("ShaderNodeMapRange")
    tip.inputs["From Min"].default_value = -0.0150
    tip.inputs["From Max"].default_value = -0.0170
    l.new(sep.outputs["Y"], tip.inputs["Value"])
    col = n.new("ShaderNodeMix")
    col.data_type = "RGBA"
    l.new(tip.outputs["Result"], col.inputs["Factor"])
    col.inputs["A"].default_value = MAT.srgb("#cfd2d5")
    col.inputs["B"].default_value = MAT.srgb("#3d4048")
    l.new(col.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.2
    b.inputs["Anisotropic"].default_value = 0.6
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 400, 1)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 80
    l.new(mp.outputs["Vector"], nz.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    l.new(nz.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mats():
    return {
        "blade": blade_material(),
        "rubber": MAT.rubber("SW_Rubber", "#1a1b1c", 0.8),
        "head": MAT.plastic("SW_Head", "#3a3d40", 0.45, 2600, 0.05),
        "steel": MAT.metal("SW_Steel", "#c3c6c9", 0.28),
        "print": MAT.simple("SW_Print", "#111213", 0.5),
        "red": MAT.simple("SW_Red", "#b0201c", 0.45),
        "hole": MAT.simple("SW_Hole", "#050505", 0.9),
    }


def blade(M):
    """Outline in XY: back edge on top (+y), teeth along the bottom (-y); pivot at x=0."""
    pts = []
    x_root = -0.030
    # back edge from the root to near the tip, then the rounded tip
    for i in range(41):
        x = x_root + (BLADE_L - 0.020 - x_root) * i / 40
        y = 0.017 - 0.004 * max(0.0, (x - 0.05) / (BLADE_L - 0.07))
        pts.append((x, y))
    cx, cy, r = BLADE_L - 0.020, 0.001, 0.012
    for i in range(1, 16):
        a = math.radians(90 - 135 * i / 15)
        pts.append((cx + 0.020 * math.cos(a) * 1.0, cy + r * math.sin(a) * 1.0 + 0.001 * (1 - i / 15)))
    # teeth from the tip back to the pivot; the tooth line rises slightly toward the tip
    x = pts[-1][0] - 0.003
    teeth = []
    while x > 0.034:
        base = -0.019 + 0.008 * max(0.0, (x - 0.05) / (BLADE_L - 0.07))
        teeth.append((x, base))
        teeth.append((x - PITCH * 0.72, base - 0.0026))     # raked tooth tip pointing to the handle (pull cut)
        x -= PITCH
    pts += teeth
    pts += [(0.012, -0.0165), (x_root, -0.0165)]
    bm = bmesh.new()
    vs = [bm.verts.new((px, py, 0)) for px, py in pts]
    f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f], ngon_method="EAR_CLIP")
    for v in bm.verts:
        v.co.z -= T_BLADE / 2
    ex = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for e in ex["geom"]:
        if isinstance(e, bmesh.types.BMVert):
            e.co.z += T_BLADE
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bl = S.obj("SW_Blade", bm, M["blade"], smooth=False)
    parts = [bl]
    # blade print near the handle: maker and model, black screen print
    z = T_BLADE / 2 + 0.00005
    for name, body, sz, x, y in (("SW_PrintMaker", "SILKY", 0.012, 0.045, 0.0045),
                                 ("SW_PrintModel", "BIGBOY 2000   360mm", 0.0055, 0.045, -0.0065)):
        parts.append(S.text(name, body, "bahnschrift.ttf", sz, (x, y, z), M["print"], align="LEFT",
                            facing="+Z", valign="CENTER", extrude=0.00003))
    parts.append(S.text("SW_PrintJp", "シルキー", "YuGothB.ttc", 0.009, (0.125, 0.0045, z), M["red"],
                        align="LEFT", facing="+Z", valign="CENTER", extrude=0.00003))
    return parts


HANDLE = [  # x, yc, hy (half height across), hz (half thickness)
    (0.024, 0.0000, 0.0200, HZ * 0.92),
    (0.000, 0.0000, 0.0205, HZ),
    (-0.120, -0.0010, 0.0195, HZ),
    (-0.250, -0.0060, 0.0190, HZ),
    (-0.330, -0.0140, 0.0205, HZ),
    (-0.370, -0.0230, 0.0215, HZ * 0.98),
    (-0.385, -0.0280, 0.0185, HZ * 0.9),
]


def interp(table, s, col):
    if s >= table[0][0]:
        return table[0][col]
    for a, b in zip(table, table[1:]):
        if b[0] <= s <= a[0]:
            t = (s - a[0]) / (b[0] - a[0])
            t = t * t * (3 - 2 * t)
            return a[col] + (b[col] - a[col]) * t
    return table[-1][col]


def handle(M):
    parts = []
    n = 80
    x0, x1 = HANDLE[0][0], HANDLE[-1][0]
    rings = []
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        yc, hy, hz = interp(HANDLE, x, 1), interp(HANDLE, x, 2), interp(HANDLE, x, 3)
        rings.append([(x, p[0], p[2]) for p in S.superellipse(yc, 0, hy, hz, 40, 0.6, "XZ")])
    hd = S.obj("SW_Handle", S.loft_bm(rings), M["rubber"])
    S.soften(hd, 0.002, 2, 40)
    parts.append(hd)
    # dark-grey plastic head where the blade folds in: the same sections, a touch proud of the rubber
    rings = []
    for k in range(21):
        x = 0.026 - 0.074 * k / 20
        yc, hy, hz = interp(HANDLE, x, 1), interp(HANDLE, x, 2), interp(HANDLE, x, 3)
        rings.append([(x, p[0], p[2]) for p in S.superellipse(yc, 0, hy + 0.0007, hz + 0.0007, 40, 0.6, "XZ")])
    head = S.obj("SW_HeadL", S.loft_bm(rings), M["head"])
    S.soften(head, 0.002, 2, 40)
    parts.append(head)
    # blade slot along the tooth side, seen as a dark groove in the head and handle edge
    parts.append(S.obj("SW_Slot", S.box_bm((0.050, 0.004, 0.0034), (0.0, -0.0198, 0)), M["hole"]))
    # pivot bolt both faces, lock lever on the spine
    for sz_ in (1, -1):
        parts.append(S.obj(f"SW_Pivot{sz_}", S.cyl_bm(0.0068, 0.0012, (0.006, 0.002, sz_ * (HZ + 0.0012)), "Z", 40),
                           M["steel"]))
        parts.append(S.obj(f"SW_PivotSlot{sz_}", S.box_bm((0.008, 0.0012, 0.0004),
                                                         (0.006, 0.002, sz_ * (HZ + 0.0019))), M["hole"]))
    lever = S.obj("SW_Lever", S.rbox((0.026, 0.0060, 0.012), (-0.018, 0.0222, 0), 0.0025, 1, 6), M["steel"])
    S.soften(lever, 0.001, 2, 40)
    parts.append(lever)
    for k in range(5):
        parts.append(S.obj(f"SW_LeverRib{k}", S.box_bm((0.0012, 0.0012, 0.0118), (-0.028 + 0.005 * k, 0.0254, 0)),
                           M["head"]))
    # lanyard hole at the butt
    parts.append(S.obj("SW_Lanyard", S.cyl_bm(0.0042, 2 * HZ + 0.004, (-0.368, -0.026, 0), "Z", 32), M["hole"]))
    # maker's mark moulded on the handle side
    parts.append(S.text("SW_HLogo", "Silky", "segoeuib.ttf", 0.010, (-0.205, -0.0045, HZ + 0.0008), M["head"],
                        align="CENTER", facing="+Z", valign="CENTER", extrude=0.0003))
    return parts


def build_model():
    S.clear_product()
    M = mats()
    parts = blade(M) + handle(M)
    # handle on the left, teeth toward the camera
    root = S.group("SW", parts, (0, 0, HZ + 0.0012), (0, 0, math.radians(-12)))
    return S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.7)
    size = build_model()
    studio.frame_camera(size, elev_deg=30)
    studio.fit_frame(0.82, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
