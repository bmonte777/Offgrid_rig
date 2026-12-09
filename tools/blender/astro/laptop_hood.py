"""Geoptik privacy and glare hood 30A091 (15-15.6 in), hero model (item: data/items/astro/laptop-hood.json).

From the item: front window 33 x 26 cm, nylon with a reinforced back. Shown fitted over a generic 15.6 in
laptop (about 360 x 245 mm, only there to show the fit) running the capture software in its red night
mode: the hood's back panel covers the screen back, the roof and side walls run forward over the
keyboard to a bound front edge that frames the 33 x 26 cm window, so the screen glow stays inside.
Hood depth, the slight sag of the soft roof and walls, and the binding are estimates. No logo.

Built from scripted geometry (a parametric soft shell; no fitting free model).
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - terlenka    https://polyhaven.com/a/terlenka     nylon weave (box-projected)

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/laptop_hood.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF
for _m in (MAT, S, studio, SG, SF):
    importlib.reload(_m)

ITEM = "laptop-hood"
LW, LD, LT = 0.358, 0.245, 0.019     # laptop base
SH = 0.232                           # screen height
TILT = math.radians(18)              # screen leans back from vertical
HW, HF, HD = 0.39, 0.27, 0.30        # hood width, front window frame height, depth (back to front)


def _ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def screen_mat():
    """Dim night-mode UI: dark panels with red text bars, emissive."""
    m, n, l, b = MAT.principled("LH_Screen")
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["UV"], sep.inputs["Vector"])
    # bars: thin rows on the left panel, a big dark 'image' area on the right
    w = n.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "Y"
    w.inputs["Scale"].default_value = 11; w.inputs["Distortion"].default_value = 0.0
    l.new(tc.outputs["UV"], w.inputs["Vector"])
    rows = n.new("ShaderNodeMath"); rows.operation = "GREATER_THAN"; rows.inputs[1].default_value = 0.9
    l.new(w.outputs["Fac"], rows.inputs[0])
    left = n.new("ShaderNodeMath"); left.operation = "LESS_THAN"; left.inputs[1].default_value = 0.2
    l.new(sep.outputs["X"], left.inputs[0])
    mask = n.new("ShaderNodeMath"); mask.operation = "MULTIPLY"
    l.new(rows.outputs[0], mask.inputs[0]); l.new(left.outputs[0], mask.inputs[1])
    stars = n.new("ShaderNodeTexVoronoi"); stars.inputs["Scale"].default_value = 140
    l.new(tc.outputs["UV"], stars.inputs["Vector"])
    st = n.new("ShaderNodeMath"); st.operation = "LESS_THAN"; st.inputs[1].default_value = 0.09
    l.new(stars.outputs["Distance"], st.inputs[0])
    right = n.new("ShaderNodeMath"); right.operation = "SUBTRACT"; right.inputs[0].default_value = 1.0
    l.new(left.outputs[0], right.inputs[1])
    st2 = n.new("ShaderNodeMath"); st2.operation = "MULTIPLY"
    l.new(st.outputs[0], st2.inputs[0]); l.new(right.outputs[0], st2.inputs[1])
    tot = n.new("ShaderNodeMath"); tot.operation = "ADD"
    l.new(mask.outputs[0], tot.inputs[0]); l.new(st2.outputs[0], tot.inputs[1])
    base = n.new("ShaderNodeMath"); base.operation = "MULTIPLY_ADD"; base.inputs[1].default_value = 0.9
    base.inputs[2].default_value = 0.06
    l.new(tot.outputs[0], base.inputs[0])
    b.inputs["Base Color"].default_value = (0.005, 0.005, 0.005, 1)
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["Emission Color"].default_value = MAT.srgb("#e01808")
    l.new(base.outputs[0], b.inputs["Emission Strength"])
    return m


def laptop(M):
    parts = []
    base = S.obj("LH_Base", S.rbox((LW, LD, LT), (0, 0, LT / 2), 0.008, 2, 6), M["alu"])
    S.soften(base, 0.001, 2, 30)
    parts.append(base)
    kb = S.obj("LH_Keys", S.rbox((LW - 0.06, 0.105, 0.0012), (0, 0.035, LT + 0.0002), 0.004, 2, 4), M["keys"])
    tp = S.obj("LH_Pad", S.rbox((0.12, 0.075, 0.0006), (0, -0.065, LT + 0.0001), 0.004, 2, 4), M["pad"])
    parts += [kb, tp]
    # lid hinged at the back edge, leaning back by TILT
    lid = S.obj("LH_Lid", S.rbox((LW, 0.007, SH), (0, 0.0035, SH / 2), 0.006, 1, 6), M["alu"])
    S.soften(lid, 0.001, 2, 30)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    sw, shh = LW - 0.022, SH - 0.03
    vs = [bm.verts.new(p) for p in ((-sw / 2, -0.0004, 0.012), (sw / 2, -0.0004, 0.012), (sw / 2, -0.0004, 0.012 + shh),
                                    (-sw / 2, -0.0004, 0.012 + shh))]
    f = bm.faces.new(vs)
    for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uvl].uv = uv
    scr = S.obj("LH_Screen", bm, M["screen"])
    g = S.group("LH_LidG", [lid, scr], (0, LD / 2 - 0.004, LT), (-TILT, 0, 0))
    parts.append(g)
    return parts


def hood_bm(nt=60, ns=140):
    """Soft shell open at the front and bottom: cross-section path runs up the left wall, over the roof
    and down the right wall; t runs from the back (over the screen back) to the front window."""
    yb = LD / 2 + 0.012 + (SH + 0.02) * math.sin(TILT)        # back, behind the lid top
    yf = yb - HD
    zt_b = LT + (SH + 0.025) * math.cos(TILT) + 0.012          # roof height at the back
    zt_f = HF                                                  # roof height at the front frame
    hw = HW / 2
    bm = bmesh.new()
    rows = []
    # cross-section arc lengths: wall, roof, wall
    for i in range(nt + 1):
        t = i / nt
        y = yb + (yf - yb) * t
        zt = zt_b + (zt_f - zt_b) * t
        zb = 0.004
        wall = zt - zb
        per = 2 * wall + 2 * hw
        row = []
        for j in range(ns + 1):
            s = per * j / ns
            if s < wall:                       # left wall, bottom -> top
                x, z = -hw, zb + s
                u = s / wall
                x += 0.026 * math.sin(math.pi * u) * (0.15 + 0.85 * math.sin(math.pi * t) * _ss(0.2, 0.45, t)) + 0.006 * math.sin(7 * t + 3 * u) * u * _ss(0.2, 0.4, t)    # walls sag in
            elif s < wall + 2 * hw:            # roof, left -> right
                x, z = -hw + (s - wall), zt
                u = (s - wall) / (2 * hw)
                z -= 0.03 * math.sin(math.pi * u) * math.sin(math.pi * min(1.0, t * 1.1)) ** 0.7
            else:                              # right wall, top -> bottom
                x, z = hw, zt - (s - wall - 2 * hw)
                u = (s - wall - 2 * hw) / wall
                x -= 0.026 * math.sin(math.pi * u) * (0.15 + 0.85 * math.sin(math.pi * t) * _ss(0.2, 0.45, t)) + 0.006 * math.sin(6 * t + 2 * u + 1) * (1 - u) * _ss(0.2, 0.4, t)
            # round the two roof edges
            row.append([x, y, z])
        rows.append(row)
    # soften the roof corners by averaging neighbours a few times across s
    for _ in range(6):
        for row in rows:
            nr = [row[0]] + [[(row[j - 1][k] + 2 * row[j][k] + row[j + 1][k]) / 4 for k in range(3)]
                             for j in range(1, len(row) - 1)] + [row[-1]]
            row[:] = nr
    vv = [[bm.verts.new(p) for p in row] for row in rows]
    for i in range(nt):
        for j in range(ns):
            bm.faces.new((vv[i][j], vv[i][j + 1], vv[i + 1][j + 1], vv[i + 1][j]))
    # back panel closing the shell behind the screen
    back = [vv[0][j] for j in range(ns + 1)]
    cz = sum(v.co.z for v in back) / len(back)
    c = bm.verts.new((0, yb + 0.004, cz * 0.8))
    for j in range(ns):
        bm.faces.new((back[j + 1], back[j], c))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm, [v.co.copy() for v in vv[-1]]


def build_model():
    S.clear_product()
    M = {
        "hood": SG.ph_fabric("LH_Hood", "#18191b", "terlenka", tile=0.06, coord="Object", rough=(0.72, 0.88), nor=0.55,
                             sheen=0.15, tint_var=0.08, spec=0.22),
        "bind": SG.webbing_mat("LH_Bind", "#111213", pitch=0.0010, strength=0.3, sheen=0.05),
        "alu": MAT.anodised("LH_Alu", "#4a4d52", 0.36),
        "keys": MAT.plastic("LH_Keys", "#141516", 0.5, 2500, 0.05),
        "pad": MAT.plastic("LH_Pad", "#3c3f43", 0.32, 2500, 0.03),
        "screen": screen_mat(),
    }
    parts = laptop(M)
    bm, front = hood_bm()
    hood = S.obj("LH_HoodShell", bm, M["hood"])
    so = hood.modifiers.new("Thick", "SOLIDIFY"); so.thickness = 0.0012; so.offset = 0.0
    SF.wrinkle(hood, 0.004, 0.05, 4)
    parts.append(hood)
    # bound front edge framing the window
    parts.append(SG.plain_tube("LH_FrontBind", [tuple(p) for p in front], 0.0035, M["bind"], ring=12,
                               smooth=False))
    S.group("LH", parts, (0, 0, 0), (0, 0, math.radians(-8)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    studio.frame_camera((0.4, 0.35, 0.3), elev_deg=20)
    studio.fit_frame(0.58, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
