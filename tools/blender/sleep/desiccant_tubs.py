"""Reusable desiccant tubs, hero model (item: data/items/sleep/desiccant-tubs.json).

No product is sourced (item gaps): the pick is a rechargeable 500 g silica-gel tub, quantity three; one
is shown, as the rules ask. Modelled as a moulded white polypropylene tub with draft, a top lip and a
slotted lid, the orange indicator beads (orange when dry, green when spent) showing through the slots,
a front label, and a few beads spilled in front. Sizes are estimates: about 160 x 105 x 66 mm, beads
3.5-4.2 mm. The label is generic ("SILICA GEL DEHUMIDIFIER", "500 g · REUSABLE", "ORANGE = DRY ·
GREEN = DRY IN OVEN"); no logo.

Built from scripted geometry (boxes.py tapered shell, camp.py board with slot holes, the bead material
and packed-bead layer from astro/desiccant.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/desiccant_tubs.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math, random
import bpy, bmesh
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, boxes as BX, camp as CP
for _m in (MAT, S, studio, SF, BX, CP):
    importlib.reload(_m)

ITEM = "desiccant-tubs"
R = math.radians
W, D, H = 0.158, 0.103, 0.062
LID_T = 0.002


def bead_mat(name, hexcol):
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    b.inputs["Roughness"].default_value = 0.18
    b.inputs["Subsurface Weight"].default_value = 0.6
    b.inputs["Subsurface Radius"].default_value = (0.004, 0.002, 0.001)
    b.inputs["Subsurface Scale"].default_value = 0.4
    return m


def mats():
    return {
        "pp": MAT.plastic("DT_PP", "#ecece8", 0.40, 2600, 0.03, 0.06),
        "lid": MAT.plastic("DT_Lid", "#e6e6e2", 0.36, 2600, 0.03, 0.06),
        "orange": bead_mat("DT_Orange", "#e8870f"),
        "shadow": MAT.simple("DT_Inside", (0.20, 0.10, 0.03, 1), 0.8),
        "label": SF.gloss_print("DT_Label", "#f6f6f2", 0.34, 0.25),
        "blue": SF.gloss_print("DT_Blue", "#2a5d9c", 0.32, 0.25),
        "ink": MAT.simple("DT_Ink", MAT.srgb("#1d2733"), 0.5),
        "ink_w": MAT.simple("DT_InkW", MAT.srgb("#f6f6f2"), 0.5),
        "dot_o": MAT.simple("DT_DotO", MAT.srgb("#e8870f"), 0.45),
        "dot_g": MAT.simple("DT_DotG", MAT.srgb("#4f8a3a"), 0.45),
    }


def bead_layer(name, mat, hx, hy, z, r_corner, n, seed=3, rmin=0.00175, rmax=0.0021):
    """Random packed beads in a rounded rectangle, one layer at height z (centres jitter a little).
    One template sphere copied n times into a single mesh with from_pydata (fast)."""
    rnd = random.Random(seed)
    t = bmesh.new()
    bmesh.ops.create_uvsphere(t, u_segments=10, v_segments=7, radius=1.0)
    tv = [v.co.copy() for v in t.verts]
    tf = [[v.index for v in f.verts] for f in t.faces]
    t.free()
    verts, faces = [], []
    k = 0
    while k < n:
        x, y = rnd.uniform(-hx, hx), rnd.uniform(-hy, hy)
        dx, dy = max(abs(x) - (hx - r_corner), 0), max(abs(y) - (hy - r_corner), 0)
        if dx * dx + dy * dy > r_corner ** 2:
            continue
        rr = rnd.uniform(rmin, rmax)
        zc = z + rnd.uniform(-0.0012, 0.0006)
        base = len(verts)
        verts += [(x + c.x * rr, y + c.y * rr, zc + c.z * rr) for c in tv]
        faces += [[base + i for i in f] for f in tf]
        k += 1
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    S.prod_coll().objects.link(ob)
    me.materials.append(mat)
    return ob


def open_loft(stations, cap_start=True, cap_end=True, n_arc=8):
    rings = [BX.rrect_path(w, d_, r, z, n_arc) for z, w, d_, r in stations]
    return S.loft_bm(rings, cap_start, cap_end)


def yw(z):
    """Front wall y at height z (the wall has 1 mm of draft per side)."""
    return -((D - 0.002) / 2 + 0.001 * (z - 0.006) / (H - 0.012))


def tub(M):
    parts = []
    st = [(0.0, W - 0.008, D - 0.008, 0.012), (0.0025, W - 0.004, D - 0.004, 0.013), (0.006, W - 0.002, D - 0.002, 0.014),
          (H - 0.006, W, D, 0.016), (H - 0.006, W + 0.004, D + 0.004, 0.018), (H, W + 0.004, D + 0.004, 0.018)]
    body = S.obj("DT_Body", open_loft(st, cap_end=False), M["pp"])
    S.soften(body, 0.0010, 2, 30)
    parts.append(body)
    # dark gap under the beads so the slots read as openings, then two layers of beads
    parts.append(S.obj("DT_Inside", open_loft([(H - 0.020, W - 0.006, D - 0.006, 0.013),
                                               (H - 0.003, W - 0.004, D - 0.004, 0.014)], cap_end=False), M["shadow"]))
    parts.append(bead_layer("DT_Beads1", M["orange"], W / 2 - 0.004, D / 2 - 0.004, H - 0.0026, 0.012, 1500, 3))
    parts.append(bead_layer("DT_Beads2", M["orange"], W / 2 - 0.004, D / 2 - 0.004, H - 0.0070, 0.012, 1100, 5))
    # slotted lid: a board with stadium slots, laid flat on the lip
    LW, LD = W + 0.006, D + 0.006
    outline = [(x, y) for x, y, _ in BX.rrect_path(LW, LD, 0.019, 0, 10)]
    holes = []
    # slots run front to back, so the beads show through them from the camera's side
    for v in (-0.029, 0.0, 0.029):
        for j in range(14):
            u = -0.0618 + j * 0.0095
            loop = CP.slot_loop(v, u, 0.025, 0.0068, 6)
            holes.append([(b, a) for a, b in reversed(loop)])
    lid_bm = CP.board_bm(outline, holes, thick=LID_T, edge_r=0.0007, res=8)
    lid = S.obj("DT_Lid", lid_bm, M["lid"])
    lid.rotation_euler = (R(90), 0, 0)
    lid.location = (0, 0, H + LID_T / 2)
    parts.append(lid)
    # lid skirt overlapping the lip
    skirt = S.obj("DT_Skirt", open_loft([(H - 0.005, LW, LD, 0.019), (H + 0.0005, LW, LD, 0.019),
                                         (H + 0.0005, LW - 0.003, LD - 0.003, 0.0175),
                                         (H - 0.004, LW - 0.003, LD - 0.003, 0.0175)], cap_start=False, cap_end=False),
                  M["lid"])
    S.soften(skirt, 0.0008, 2, 30)
    parts.append(skirt)
    # front label
    lab = S.plate("DT_Label", 0.104, 0.036, (0, yw(0.030) - 0.0003, 0.030), M["label"], facing="-Y", thick=0.0002,
                  r=0.003)
    band = S.plate("DT_Band", 0.104, 0.011, (0, yw(0.0425) - 0.0006, 0.0425), M["blue"], facing="-Y", thick=0.0002)
    lab.rotation_euler.x += math.atan(0.002 / (H - 0.006))   # follow the draft
    band.rotation_euler.x += math.atan(0.002 / (H - 0.006))
    parts += [lab, band]
    texts = [("SILICA GEL DEHUMIDIFIER", 0.0050, 0.0425, "ink_w", "arialbd.ttf"),
             ("500 g · REUSABLE", 0.0068, 0.0310, "ink", "arialbd.ttf"),
             ("DRY IN OVEN WHEN GREEN", 0.0034, 0.0185, "ink", "arial.ttf")]
    for k, (txt, size, z, mat, font) in enumerate(texts):
        t = S.text(f"DT_T{k}", txt, font, size, (0, yw(z) - 0.0009, z), M[mat], align="CENTER", extrude=0.00005,
                   facing="-Y", valign="CENTER")
        t.rotation_euler.x += math.atan(0.002 / (H - 0.006))
        parts.append(t)
    for k, (x, m) in enumerate(((-0.036, "dot_o"), (0.036, "dot_g"))):
        dot = S.obj(f"DT_Dot{k}", S.cyl_bm(0.0028, 0.0003, (x, yw(0.0185) - 0.0006, 0.0185), "Y", 24), M[m])
        parts.append(dot)
    return S.group("DT_Tub", parts, (0, 0.010, 0), (0, 0, R(8)))


def spill(M):
    rnd = random.Random(11)
    bm = bmesh.new()
    import mathutils
    pts = [(-0.020, -0.075), (0.004, -0.082), (0.022, -0.070), (0.040, -0.088), (-0.006, -0.064), (0.060, -0.074),
           (0.012, -0.096), (-0.034, -0.088), (0.030, -0.058)]
    for x, y in pts:
        rr = rnd.uniform(0.0017, 0.0021)
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=rr,
                                  matrix=mathutils.Matrix.Translation((x, y, rr)))
    S.obj("DT_Spill", bm, M["orange"])


def build_model():
    S.clear_product()
    M = mats()
    tub(M)
    spill(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=30)
    studio.fit_frame(0.66, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
