"""Desiccant, flat-lay hero (item: data/items/astro/desiccant.json).

The pick is "silica gel sachets or rechargeable canisters", so both are shown as an overhead-angle
flat-lay (catalogue/DESIGN.md, "Kits and assemblies"): two rechargeable aluminium canisters
(perforated lids, an indicator window of orange beads that turn green when spent; one shown spent),
a few indicator beads spilled beside them, and six white silica-gel sachets in two sizes. Generic,
unbranded. Sizes are estimates (no WebSearch): canister 80 mm across x 22 mm, sachets 50 x 70 and
40 x 50 mm, beads 3-4 mm. No outside assets: scripted with tools/blender/parts.py and soft.py;
nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/desiccant.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math, random
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, parts as P, lights as L
for _m in (MAT, S, studio, SF, P, L):
    importlib.reload(_m)

ITEM = "desiccant"
R = math.radians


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
        "alu": MAT.brushed_aluminium("DS_Alu", (0.70, 0.71, 0.72, 1), 0.28, "Z"),
        "rim": MAT.metal("DS_Rim", "#c4c7ca", 0.25),
        "hole": MAT.simple("DS_Hole", "#2a2620", 0.8),
        "win": L.lens_material("DS_Win", "#f4f6f7", 0.03, 1.5),
        "orange": bead_mat("DS_Orange", "#e8870f"),
        "green": bead_mat("DS_Green", "#4f8a3a"),
        "sachet": MAT.fabric("DS_Sachet", "#f4f3ef", 0.9, weave=5000, strength=0.2, sheen=0.2),
        "seal": SF.crimp("DS_Seal", "#ecebe6", 0.0010, 0.7),
        "ink": MAT.simple("DS_Ink", "#1b4d9a", 0.5),
        "red": MAT.simple("DS_Red", "#b3241f", 0.5),
        "label": SF.gloss_print("DS_Label", "#1b4d9a", 0.35, 0.2),
        "white": MAT.simple("DS_White", "#f4f4f0", 0.45),
    }


def beads_disc(prefix, M, mat, r, z, n=40, seed=3):
    """Packed beads seen through a window: small spheres in a disc."""
    rnd = random.Random(seed)
    import bmesh
    bm = bmesh.new()
    k = 0
    while k < n:
        x, y = rnd.uniform(-r, r), rnd.uniform(-r, r)
        if x * x + y * y > (r * 0.92) ** 2:
            continue
        sb = bmesh.new()
        bmesh.ops.create_uvsphere(sb, u_segments=12, v_segments=8, radius=rnd.uniform(0.0016, 0.0021))
        bmesh.ops.translate(sb, vec=(x, y, z + rnd.uniform(-0.0006, 0.0006)), verts=list(sb.verts))
        tmp = __import__("bpy").data.meshes.new("tmpb")
        sb.to_mesh(tmp)
        sb.free()
        bm.from_mesh(tmp)
        __import__("bpy").data.meshes.remove(tmp)
        k += 1
    return S.obj(f"{prefix}_Beads", bm, mat)


def canister(name, M, loc, rot_z, spent=False):
    r, h = 0.040, 0.022
    body = S.obj(f"{name}_Body", S.lathe_bm([(0, 0), (r * 0.97, 0), (r, 0.002), (r, h - 0.003), (r * 1.01, h - 0.002),
                                              (r * 1.01, h), (0, h)], (0, 0, 0), 96), M["alu"])
    S.sharpen(body, 35)
    parts = [body]
    # perforated top: three rings of holes round a central indicator window
    k = 0
    for ring_r, cnt in ((0.020, 18), (0.027, 24), (0.034, 30)):
        for i in range(cnt):
            a = 2 * math.pi * (i + 0.5 * (ring_r == 0.027)) / cnt
            parts.append(S.obj(f"{name}_H{k}", S.cyl_bm(0.0011, 0.0003, (ring_r * math.cos(a), ring_r * math.sin(a), h),
                                                         "Z", 12), M["hole"]))
            k += 1
    win_r = 0.0130
    S.cut(body, S.cyl_bm(win_r, 0.008, (0, 0, h), "Z", 64), f"{name}_WinCut")
    parts.append(S.obj(f"{name}_WinFloor", S.cyl_bm(win_r, 0.0004, (0, 0, h - 0.0040), "Z", 64), M["hole"]))
    parts.append(S.obj(f"{name}_WinRim", P.ring_bm(win_r + 0.0018, win_r, 0.0010, (0, 0, h - 0.0002), 64), M["rim"]))
    parts.append(beads_disc(name, M, M["green" if spent else "orange"], win_r, h - 0.0018, n=34))
    parts.append(S.obj(f"{name}_Win", S.cyl_bm(win_r, 0.0006, (0, 0, h + 0.0001), "Z", 64), M["win"]))
    # side label band
    lab = P.band_label(f"{name}_Lab", r, 0.010, 0.006, M["label"], arc_deg=150)
    t = S.text(f"{name}_LT", "RECHARGEABLE DESICCANT", "arialbd.ttf", 0.0040, (0, -r - 0.0004, 0.011), M["white"],
               align="CENTER", extrude=0.00003, facing="-Y", valign="CENTER")
    parts += [lab, S.wrap_cyl(t, r + 0.0004)]
    return S.group(name, parts, loc, (0, 0, rot_z))


def sachet(name, M, w, h, loc, rot_z):
    b = SF.sachet(name, w, h, 0.005, (0, 0, 0), M["sachet"], M["seal"], seal=0.005, wr=0.0003)
    s = w / 0.050
    ts = [SF.ttext(f"{name}_T0", "SILICA GEL", 0.0058 * s, (0, h * 0.18, 0.007), M["ink"]),
          SF.ttext(f"{name}_T1", "DESICCANT", 0.0042 * s, (0, h * 0.03, 0.007), M["ink"], font="arial.ttf"),
          SF.ttext(f"{name}_T2", "DO NOT EAT", 0.0042 * s, (0, -h * 0.14, 0.007), M["red"]),
          SF.ttext(f"{name}_T3", "THROW AWAY", 0.0030 * s, (0, -h * 0.27, 0.007), M["ink"], font="arial.ttf")]
    for t in ts:
        SF.stick(t, b, 0.0003)
        t.parent = b.parent
    b.parent.location = loc
    b.parent.rotation_euler = (0, 0, rot_z)


def build_model():
    S.clear_product()
    M = mats()
    canister("CN1", M, (-0.055, 0.030, 0), R(10))
    canister("CN2", M, (0.040, 0.060, 0), R(-20), spent=True)
    rnd = random.Random(7)
    import bmesh
    bm = bmesh.new()
    for i in range(16):
        a, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.0, 0.020)
        rr = rnd.uniform(0.0016, 0.0021)
        sb = bmesh.new()
        bmesh.ops.create_uvsphere(sb, u_segments=12, v_segments=8, radius=rr)
        bmesh.ops.translate(sb, vec=(d * math.cos(a), d * 0.6 * math.sin(a), rr), verts=list(sb.verts))
        import bpy
        tmp = bpy.data.meshes.new("tmp")
        sb.to_mesh(tmp)
        sb.free()
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    sp = S.obj("SPILL", bm, M["orange"])
    sp.location = (-0.020, -0.040, 0)
    for i, (w, h, x, y, r) in enumerate(((0.050, 0.070, 0.105, -0.030, -12), (0.050, 0.070, 0.130, 0.025, 22),
                                         (0.050, 0.070, 0.070, -0.075, 8), (0.040, 0.050, -0.100, -0.065, -18),
                                         (0.040, 0.050, -0.135, -0.010, 30), (0.040, 0.050, -0.060, -0.090, 4))):
        sachet(f"SG{i}", M, w, h, (x, y, 0), R(r))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.4)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.78, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
