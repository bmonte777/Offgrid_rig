"""Long-trip wear parts, flat-lay hero (item: data/items/recovery/spares-long-trip-wear.json).

Kit shown as an overhead-angle flat-lay (catalogue/DESIGN.md, "Kits and assemblies") of what the
pick lists: one front and one rear brake-pad set (four pads each, steel backing plates with
anti-squeal shims, two of each set turned over), a front CV boot kit (bellows boot, two band clamps
and a grease sachet) and an outer tie-rod end with its castle nut and jam nut. Generic, unbranded
parts (Toyota part numbers come from a dealer by VIN). Sizes are estimates (no WebSearch): front
pads about 165 x 62 x 18 mm, rear 125 x 50 x 16 mm, boot 130 mm long, 100 mm across the big end,
tie-rod end 190 mm with an M18 shank. No outside assets: scripted with tools/blender/parts.py,
shapes.py and soft.py; nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/spares_long_trip_wear.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, parts as P
for _m in (MAT, S, studio, SF, P):
    importlib.reload(_m)

ITEM = "spares-long-trip-wear"


def friction_mat(name, hexcol="#3a3735"):
    """Sintered/organic pad compound: coarse speckled grit, matt."""
    m, n, l, b = MAT.principled(name)
    tc = n.new("ShaderNodeTexCoord")
    v = n.new("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = 2200
    l.new(tc.outputs["Object"], v.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[1].position = 0.15, 0.9
    e[0].color, e[1].color = MAT._col("#24211f"), MAT._col(hexcol)
    l.new(v.outputs["Distance"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92
    MAT._noise_bump(n, l, b, 3000, 0.35, 0.0003)
    return m


def mats():
    return {
        "back": MAT.powder_coat("LW_Back", "#26282b", 0.5),
        "shim": MAT.metal("LW_Shim", "#a9adb1", 0.5),
        "fric": friction_mat("LW_Fric"),
        "chamf": MAT.simple("LW_Chamf", "#2c2a28", 0.9),
        "rubber": MAT.rubber("LW_Boot", "#141415", 0.55),
        "clamp": MAT.metal("LW_Clamp", "#c3c6c9", 0.25),
        "forged": MAT.metal("LW_Forged", "#4d5054", 0.45),
        "thread": MAT.threaded("LW_Thread", "#9a9ea2", 0.3, 0.0015, "X"),
        "threadz": MAT.threaded("LW_ThreadZ", "#9a9ea2", 0.3, 0.0015, "Z"),
        "zinc": MAT.metal("LW_Zinc", "#c9c4a8", 0.3),
        "grease": SF.gloss_print("LW_Grease", "#2f2f33", 0.35, 0.3),
        "seal": SF.crimp("LW_Seal", "#2a2a2d", 0.0012, 0.4),
        "ink": MAT.simple("LW_Ink", "#f0f0ec", 0.5),
        "pin": MAT.metal("LW_Pin", "#b0b3b6", 0.3),
    }


def pad_outline(length, height, curve_r, ear=0.012):
    """Pad plate outline seen from the face (XY): an arc band with ears on the ends."""
    a = length / 2 / curve_r
    pts = []
    for i in range(13):          # outer edge (top), left to right
        t = -a + 2 * a * i / 12
        pts.append((curve_r * math.sin(t), curve_r * math.cos(t) - curve_r + height / 2))
    ri = curve_r - height
    pts.append((length / 2 + ear * 0.4, height * 0.15))
    pts.append((length / 2 + ear * 0.4, -height * 0.25))
    for i in range(13):          # inner edge, right to left
        t = a * 0.92 - 2 * a * 0.92 * i / 12
        pts.append((ri * math.sin(t), ri * math.cos(t) - curve_r + height / 2))
    pts.append((-length / 2 - ear * 0.4, -height * 0.25))
    pts.append((-length / 2 - ear * 0.4, height * 0.15))
    return S.smooth_outline(pts, 2)


def pad(name, M, length, height, loc, rot_z, flip=False):
    """Brake pad lying flat: backing plate, friction block (smaller, chamfered ends, centre slot)
    and a shim on the back. flip shows the back (shim) face up."""
    bp = S.obj(f"{name}_Plate", S.profile_bm(pad_outline(length, height, 0.20), 0.0055, 0.00275, "XY"), M["back"], smooth=False)
    S.soften(bp, 0.0006, 2, 30)
    fo = pad_outline(length * 0.86, height * 0.84, 0.20, ear=0.0)
    fr = S.obj(f"{name}_Fric", S.profile_bm([(x, y - height * 0.03) for x, y in fo], 0.011, 0.0055 + 0.0055, "XY"),
               M["fric"], smooth=False)
    S.soften(fr, 0.0012, 2, 30)
    S.cut(fr, S.box_bm((0.0025, height * 1.2, 0.010), (0, 0, 0.0165)), f"{name}_Slot")
    so = pad_outline(length * 0.8, height * 0.8, 0.20, ear=0.0)
    sh = S.obj(f"{name}_Shim", S.profile_bm(so, 0.0006, -0.0003, "XY"), M["shim"], smooth=False)
    parts = [bp, fr, sh]
    # shim on the floor (z 0.0006) or, flipped, the friction face down (top of block at 0.0165)
    g = S.group(name, parts, (0, 0, 0.0165 if flip else 0.0006), (math.pi if flip else 0, 0, 0))
    return S.group(name + "_R", [g], (loc[0], loc[1], 0), (0, 0, rot_z))


def pad_set(prefix, M, length, height, loc, rot_z):
    items = [pad(f"{prefix}0", M, length, height, (0.0, 0.0, 0), 0.0),
             pad(f"{prefix}1", M, length, height, (0.0, -height * 1.15, 0), math.pi),
             pad(f"{prefix}2", M, length, height, (length * 1.05, 0.0, 0), 0.0, flip=True),
             pad(f"{prefix}3", M, length, height, (length * 1.05, -height * 1.15, 0), math.pi, flip=True)]
    S.group(prefix, items, loc, (0, 0, rot_z))


def cv_boot(M, loc, rot_z):
    """Bellows boot lying on its side (axis along X): lathe with sinusoid convolutions."""
    prof = [(0.0, 0.0), (0.050, 0.0), (0.050, 0.020)]
    n = 7
    for i in range(n * 8 + 1):
        t = i / (n * 8)
        base = 0.050 + (0.014 - 0.050) * t
        r = base + 0.0075 * (0.5 + 0.5 * math.cos(t * n * 2 * math.pi)) * (1 - 0.6 * t)
        prof.append((r, 0.020 + 0.090 * t))
    prof += [(0.014, 0.125), (0.0135, 0.125), (0.0, 0.125)]
    bm = S.lathe_bm(prof, (0, 0, 0), 64)
    boot = S.obj("CV_Boot", bm, M["rubber"])
    # hollow ends: dark discs to read as openings
    o1 = S.obj("CV_Open1", S.cyl_bm(0.046, 0.0006, (0, 0, -0.0002), "Z", 64), MAT.simple("LW_Hole", "#050505", 0.9))
    o2 = S.obj("CV_Open2", S.cyl_bm(0.0115, 0.0006, (0, 0, 0.1253), "Z", 32), o1.data.materials[0])
    g = S.group("CV", [boot, o1, o2], (0, 0, 0), (0, math.radians(90), 0))
    g.location.z = 0.0515
    S.group("CV_R", [g], loc, (0, 0, rot_z))
    # band clamps beside it
    P.ring("CV_ClampL", 0.052, 0.0505, 0.009, (loc[0] - 0.035, loc[1] - 0.085, 0), M["clamp"])
    P.ring("CV_ClampS", 0.017, 0.0155, 0.007, (loc[0] + 0.050, loc[1] - 0.085, 0), M["clamp"])
    for (cx, r) in ((loc[0] - 0.035, 0.052), (loc[0] + 0.050, 0.017)):
        ear = S.obj(f"CV_Ear{int(r * 1000)}", S.rbox((0.009, 0.005, 0.0055), (cx, loc[1] - 0.085 - r - 0.002, 0.0045),
                                                     0.0015, 0, 3), M["clamp"])
        S.soften(ear, 0.0005, 2, 30)
    sb = SF.sachet("CV_Grease", 0.055, 0.085, 0.006, (loc[0] + 0.150, loc[1] - 0.075, 0), M["grease"], M["seal"],
                   seal=0.006, rot_z=math.radians(-12))
    t = SF.ttext("CV_GT", "CV GREASE", 0.0055, (0, 0.012, 0.0068), M["ink"])
    t.parent = sb.parent
    t2 = SF.ttext("CV_GT2", "90 g", 0.0050, (0, 0.002, 0.0068), M["ink"], font="arial.ttf")
    t2.parent = sb.parent
    for tt in (t, t2):
        tt.location.z = 0.010
        SF.stick(tt, sb, 0.0003)


def tie_rod_end(M, loc, rot_z):
    """Outer tie-rod end lying on the floor: ball housing standing up with its boot and tapered
    stud, the forged arm along +X and the threaded shank with a jam nut."""
    parts = []
    hs = S.obj("TR_House", S.lathe_bm([(0, 0), (0.021, 0), (0.023, 0.004), (0.023, 0.026), (0.020, 0.030), (0, 0.030)],
                                       (0, 0, 0), 48), M["forged"])
    S.sharpen(hs, 40)
    parts.append(hs)
    bt = S.obj("TR_Boot", S.lathe_bm([(0, 0.030), (0.019, 0.030), (0.022, 0.036), (0.021, 0.042), (0.016, 0.047),
                                       (0.010, 0.050), (0, 0.050)], (0, 0, 0), 48), M["rubber"])
    parts.append(bt)
    st = S.obj("TR_Stud", S.cyl_bm(0.0095, 0.022, (0, 0, 0.060), "Z", 32, r2=0.0075), M["forged"])
    th = S.obj("TR_StudThr", S.cyl_bm(0.0068, 0.018, (0, 0, 0.080), "Z", 32), M["threadz"])
    parts += [st, th]
    cn = P.nut("TR_Castle", 0.022, 0.012, (0, 0, 0.0835), M["zinc"])
    for i in range(3):
        sl = S.box_bm((0.026, 0.0030, 0.006), (0, 0, 0))
        P._place(sl, (0, 0, math.radians(60 * i)), (0, 0, 0.012 + 0.0835 - 0.0025))
        S.cut([c for c in cn.children if c.name.endswith("_Hex")][0], sl, f"TR_CSlot{i}")
    parts.append(cn)
    pin = S.obj("TR_Pin", S.cyl_bm(0.0013, 0.030, (0, 0, 0.0920), "X", 12), M["pin"])
    parts.append(pin)
    # forged arm from the housing to the shank
    rings = []
    for k, (x, hy, hz) in enumerate(((0.012, 0.016, 0.011), (0.040, 0.013, 0.010), (0.070, 0.0115, 0.0105),
                                     (0.085, 0.0115, 0.0115))):
        rings.append(S.superellipse(0, 0.015, hy, hz, 32, 0.6, "YZ", x))
    arm = S.obj("TR_Arm", S.loft_bm(rings), M["forged"])
    parts.append(arm)
    sh = S.obj("TR_Shank", S.cyl_bm(0.0090, 0.105, (0.085 + 0.0525, 0, 0.015), "X", 40), M["thread"])
    tip = S.obj("TR_Tip", S.cyl_bm(0.0090, 0.0015, (0.1907, 0, 0.015), "X", 40, r2=0.0075), M["forged"])
    parts += [sh, tip]
    jn = P.nut("TR_Jam", 0.027, 0.010, (0, 0, 0), M["zinc"])
    jn.rotation_euler = (0, math.radians(90), 0)
    jn.location = (0.100, 0, 0.015)
    parts.append(jn)
    S.group("TRE", parts, loc, (0, 0, rot_z))


def build_model():
    S.clear_product()
    M = mats()
    pad_set("FP", M, 0.165, 0.062, (-0.250, 0.090, 0), math.radians(-4))
    pad_set("RP", M, 0.125, 0.050, (-0.215, -0.085, 0), math.radians(3))
    cv_boot(M, (0.130, 0.090, 0), math.radians(-14))
    tie_rod_end(M, (0.080, -0.120, 0), math.radians(12))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.7)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.78, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
