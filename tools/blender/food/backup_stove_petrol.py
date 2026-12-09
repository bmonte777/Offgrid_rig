"""Primus OmniFuel II multi-fuel stove, hero model (item: data/items/food/backup-stove-petrol.json).

The item gives no size (weight 341-375 g; 0.4-0.6 kg with a bottle). Shown set up to run on petrol: the
burner on its three folding stainless legs that end in serrated pot supports, the pre-heating generator
tube arching over the flame spreader, the braided steel fuel line with its control valve, and the pump
in a 0.6 L fuel bottle lying on its side (pump knob up), as it is used. Sizes are estimates from maker
photos, no WebSearch (the stove is about 140 mm across the legs and 85 mm tall; the bottle 73 mm
across, about 190 mm long; hose about 300 mm). Bottle colour (red), pump plastics and the brass valve
wheel are estimates. No logo.

Built from scripted geometry (tools/blender/cookware.py, shapes.py; B15). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/backup_stove_petrol.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, cookware as CW, parts as P
for _m in (MAT, S, studio, CW, P):
    importlib.reload(_m)

ITEM = "backup-stove-petrol"
R = math.radians


def mats():
    return {
        "ss": CW.steel("OF_SS", "satin", "#a4a6a8"),
        "leg": MAT.brushed_aluminium("OF_Leg", (0.60, 0.61, 0.62, 1), 0.28, "Z"),
        "brass": MAT.metal("OF_Brass", "#b5924f", 0.28),
        "braid": MAT.threaded("OF_Braid", "#a7a9ab", 0.35, 0.0012, "X"),
        "bottle": MAT.anodised("OF_Bottle", "#7a1511", 0.48),
        "pump": MAT.plastic("OF_Pump", "#151617", 0.42, 2200, 0.04),
        "grey": MAT.plastic("OF_Grey", "#5a5e62", 0.45, 2200, 0.04),
        "soot": MAT.simple("OF_Soot", "#141312", 0.7, 0.3),
    }


def stove(M):
    parts = []
    # central pedestal and burner bowl
    ped = S.obj("OF_Ped", S.lathe_bm([(0, 0.012), (0.014, 0.012), (0.014, 0.018), (0.010, 0.022), (0.010, 0.040),
                                      (0.016, 0.044), (0.030, 0.050), (0.032, 0.060), (0.029, 0.062),
                                      (0, 0.062)], (0, 0, 0), 64), M["ss"])
    S.sharpen(ped, 40)
    parts.append(ped)
    # flame spreader with slots and a centre cap
    spr = S.obj("OF_Spread", S.lathe_bm([(0, 0.0700), (0.034, 0.0700), (0.035, 0.0715), (0.020, 0.0725),
                                         (0.010, 0.0750), (0, 0.0752)], (0, 0, 0), 64), M["soot"])
    parts.append(spr)
    for k in range(16):
        a = 2 * math.pi * k / 16
        st = S.obj(f"OF_Post{k}", S.cyl_bm(0.0012, 0.008, (0.024 * math.cos(a), 0.024 * math.sin(a), 0.066), "Z", 8),
                   M["ss"])
        parts.append(st)
    # three folding legs: foot on the floor, up to a serrated pot support
    for k in range(3):
        a = R(90 + 120 * k)
        c, s = math.cos(a), math.sin(a)
        strips = []
        for (u0, v0, u1, v1, w) in ((0.012, 0.020, 0.071, 0.004, 0.006), (0.070, 0.004, 0.064, 0.080, 0.006),
                                    (0.066, 0.079, 0.030, 0.081, 0.008)):
            L = math.hypot(u1 - u0, v1 - v0)
            bm = S.rbox((L + w * 0.5, 0.0022, w), (0, 0, 0), 0.0009, 1, 3)
            P._place(bm, (0, -math.atan2(v1 - v0, u1 - u0), 0), ((u0 + u1) / 2, 0, (v0 + v1) / 2))
            strips.append(bm)
        for i in range(7):                      # serrations on the pot-support edge
            bm = S.box_bm((0.0022, 0.0022, 0.003), (0, 0, 0))
            bmesh_rot = R(45)
            P._place(bm, (0, bmesh_rot, 0), (0.062 - 0.0052 * i, 0, 0.0855))
            strips.append(bm)
        leg = S.obj(f"OF_Leg{k}", S.merge_bm(strips), M["leg"], smooth=False)
        leg.rotation_euler = (0, 0, a)
        parts.append(leg)
        hinge = S.obj(f"OF_Hinge{k}", S.cyl_bm(0.0028, 0.010, (0.012 * c, 0.012 * s, 0.020), "Z", 16), M["ss"])
        hinge.rotation_euler = (0, 0, 0)
        parts.append(hinge)
    # generator tube: from the base, up over the spreader and back down the other side
    gen = [(0.010, 0.0, 0.026), (0.028, 0.0, 0.040), (0.036, 0.0, 0.070), (0.028, 0.0, 0.086), (0.0, 0.0, 0.090),
           (-0.028, 0.0, 0.086), (-0.036, 0.0, 0.070), (-0.030, 0.0, 0.040), (-0.012, 0.0, 0.030)]
    g = CW.wire("OF_Gen", gen, 0.0030, M["ss"])
    g.rotation_euler = (0, 0, R(-30))
    parts.append(g)
    # fuel inlet arm out to -X with the fitting
    arm = S.obj("OF_Arm", S.cyl_bm(0.0035, 0.040, (-0.030, 0, 0.018), "X", 16), M["ss"])
    parts.append(arm)
    fit = S.obj("OF_Fit", S.cyl_bm(0.0065, 0.012, (-0.054, 0, 0.018), "X", 6), M["brass"])
    S.soften(fit, 0.0005, 2, 25)
    parts.append(fit)
    return S.group("OF_Stove", parts, (0.175, 0.075, 0), (0, 0, R(-10)))


def bottle_pump(M):
    parts = []
    r, L = 0.0365, 0.170
    prof = [(0, 0), (r * 0.92, 0), (r, 0.006), (r, L - 0.040), (r * 0.80, L - 0.022), (0.016, L - 0.008),
            (0.016, L), (0, L)]
    b = S.obj("OF_Bottle", S.lathe_bm(prof, (0, 0, 0), 96), M["bottle"])
    S.sharpen(b, 50)
    parts.append(b)
    # pump: collar, body, plunger cap, valve knob and fuel line nipple
    col = S.obj("OF_Collar", S.cyl_bm(0.0185, 0.016, (0, 0, L + 0.006), "Z", 48), M["pump"])
    S.soften(col, 0.0008, 2, 30)
    parts.append(col)
    for k in range(18):
        a = 2 * math.pi * k / 18
        rb = S.obj(f"OF_CRib{k}", S.rbox((0.0016, 0.0016, 0.014), (0.0188 * math.cos(a), 0.0188 * math.sin(a),
                                                                   L + 0.006), 0.0006, 2, 2), M["pump"])
        parts.append(rb)
    body = S.obj("OF_PumpBody", S.lathe_bm([(0, L + 0.014), (0.0150, L + 0.014), (0.0150, L + 0.090),
                                             (0.0135, L + 0.094), (0, L + 0.094)], (0, 0, 0), 48), M["grey"])
    S.sharpen(body, 40)
    parts.append(body)
    cap = S.obj("OF_PumpCap", S.lathe_bm([(0, L + 0.093), (0.0170, L + 0.093), (0.0175, L + 0.101),
                                           (0.0150, L + 0.106), (0, L + 0.107)], (0, 0, 0), 48), M["pump"])
    S.sharpen(cap, 40)
    parts.append(cap)
    # valve block on the side (+X, ends up on top when the bottle lies down) with brass wheel
    vb = S.obj("OF_VBlock", S.rbox((0.018, 0.020, 0.024), (0.016, 0, L + 0.030), 0.004, 1, 6), M["pump"])
    S.soften(vb, 0.0012, 3, 30)
    parts.append(vb)
    wh = S.obj("OF_Wheel", S.cyl_bm(0.012, 0.005, (0.028, 0, L + 0.030), "X", 32), M["brass"])
    S.soften(wh, 0.0005, 2, 30)
    parts.append(wh)
    key = CW.wire("OF_Key", [(0.031, 0, L + 0.019), (0.034, 0, L + 0.030), (0.031, 0, L + 0.041)], 0.0011, M["ss"])
    parts.append(key)
    nip = S.obj("OF_Nipple", S.cyl_bm(0.0045, 0.012, (0, -0.016, L + 0.040), "Y", 16), M["brass"])
    parts.append(nip)
    g = S.group("OF_BottleG", parts, (0, 0, r), (0, R(-90), 0))     # lie down: pump toward -X, valve up
    return S.group("OF_BP", [g], (-0.200, -0.040, 0), (0, 0, R(192)))


def hose(M):
    """Braided fuel line from the pump nipple to the stove fitting, sagging on the floor."""
    import bpy
    bpy.context.view_layer.update()
    from mathutils import Vector

    def centre(name):      # parts are built in place: their origin is the group's, not the part's
        o = bpy.data.objects[name]
        return o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)
    a, b = centre("OF_Nipple"), centre("OF_Fit")
    mid1 = a.lerp(b, 0.33)
    mid2 = a.lerp(b, 0.66)
    pts = [tuple(a), (a.x + 0.004, a.y - 0.022, a.z - 0.010), (mid1.x, mid1.y - 0.060, 0.0035),
           (mid2.x, mid2.y - 0.055, 0.0035), (b.x - 0.004, b.y - 0.025, 0.006), tuple(b)]
    return CW.wire("OF_Hose", pts, 0.0032, M["braid"])


def build_model():
    S.clear_product()
    M = mats()
    stove(M)
    bottle_pump(M)
    hose(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=24)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
