"""Primus Tupike Stove II, hero model (item: data/items/food/main-stove.json).

Sizes from the item: 475 x 295 x 82 mm packed, 4.3 kg, two piezo burners. One WebSearch (REI, Altitude
Sports, Cotswold, reviews): black and silver, stainless steel with oak and brass accents, oak slats on the
lid and an oak-trimmed carry handle that locks the lid, two lockable side windscreens hung from the lid,
removable stainless pot supports, a removable drip tray and folding legs. Shown open and ready: lid up as
the back windshield with the side screens swung forward, two brass-and-black burners under stainless pot
supports, a knob per burner on the front, the oak handle folded down in front and the gas inlet on the
right. Lid angle, burner and pot-support shapes, slat count and knob style are estimates from maker
photos. No logo.

Built from scripted geometry (tools/blender/cookware.py, shapes.py; B15). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/main_stove.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, cookware as CW
for _m in (MAT, S, studio, CW):
    importlib.reload(_m)

ITEM = "main-stove"
R = math.radians
W, D, H = 0.475, 0.295, 0.058       # body (lid open)
LIFT = 0.012                         # folding feet


def mats():
    return {
        "body": MAT.powder_coat("TS_Body", "#1b1c1e", 0.5),
        "ss": MAT.brushed_aluminium("TS_SS", (0.58, 0.59, 0.60, 1), 0.26, "X"),
        "ssl": MAT.brushed_aluminium("TS_SSLid", (0.50, 0.51, 0.52, 1), 0.38, "X"),
        "grate": CW.steel("TS_Grate", "satin", "#a6a8aa"),
        "oak": MAT.wood("TS_Oak", "#c39a68", "#8e6a42", 0.48, 60.0, "X", 0.1),
        "oakz": MAT.wood("TS_OakZ", "#c39a68", "#8e6a42", 0.48, 60.0, "Z", 0.1),
        "brass": MAT.metal("TS_Brass", "#b08d4f", 0.3),
        "cast": MAT.powder_coat("TS_Cast", "#232425", 0.6),
        "port": MAT.simple("TS_Port", "#060606", 0.8),
        "knob": MAT.plastic("TS_Knob", "#141516", 0.4, 2200, 0.04),
        "rubber": MAT.rubber("TS_Rubber", "#111213", 0.8),
    }


def body(M):
    parts = []
    bx = S.obj("TS_Box", S.rbox((W, D, H), (0, 0, LIFT + H / 2), 0.012, 2, 8), M["body"])
    S.cut(bx, S.rbox((W - 0.016, D - 0.016, H), (0, 0, LIFT + H / 2 + 0.014), 0.007, 2, 6), "TS_Recess")
    S.soften(bx, 0.0015, 3, 35)
    parts.append(bx)
    # stainless drip tray in the recess
    tray = S.obj("TS_Tray", S.rbox((W - 0.020, D - 0.020, 0.003), (0, 0, LIFT + 0.024), 0.006, 2, 6), M["ss"])
    S.soften(tray, 0.0008, 2, 35)
    parts.append(tray)
    # feet
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = S.obj(f"TS_Foot{sx}{sy}", S.cyl_bm(0.008, LIFT + 0.002, (sx * (W / 2 - 0.035), sy * (D / 2 - 0.030),
                                                                        (LIFT + 0.002) / 2), "Z", 24), M["rubber"])
            S.soften(f, 0.001, 2, 30)
            parts.append(f)
    return parts


def burner(prefix, x, y, M):
    z0 = LIFT + 0.026
    parts = []
    cup = S.obj(f"{prefix}_Cup", S.lathe_bm([(0, 0), (0.042, 0), (0.044, 0.004), (0.040, 0.008), (0.030, 0.010),
                                             (0, 0.010)], (x, y, z0), 64), M["cast"])
    S.sharpen(cup, 40)
    crown = S.obj(f"{prefix}_Crown", S.lathe_bm([(0.020, 0), (0.034, 0), (0.0345, 0.012), (0.033, 0.014),
                                                 (0.020, 0.014)], (x, y, z0 + 0.009), 96), M["brass"])
    S.sharpen(crown, 40)
    cap = S.obj(f"{prefix}_Cap", S.lathe_bm([(0, 0), (0.0365, 0), (0.0370, 0.002), (0.034, 0.005), (0, 0.006)],
                                            (x, y, z0 + 0.022), 96), M["cast"])
    S.sharpen(cap, 40)
    parts += [cup, crown, cap]
    for k in range(28):                 # flame ports round the crown
        a = 2 * math.pi * k / 28
        p = S.obj(f"{prefix}_P{k}", S.rbox((0.0006, 0.0034, 0.0045), (0, 0, 0), 0.0005, 0, 2), M["port"])
        p.location = (x + 0.0347 * math.cos(a), y + 0.0347 * math.sin(a), z0 + 0.0175)
        p.rotation_euler = (0, 0, a)
        parts.append(p)
    # pot support: stainless ring with four raised arms
    zs = LIFT + H - 0.002
    ring = []
    for i in range(65):
        a = 2 * math.pi * i / 64
        ring.append((x + 0.074 * math.cos(a), y + 0.074 * math.sin(a), zs - 0.012))
    parts.append(CW.wire(f"{prefix}_Ring", ring, 0.0028, M["grate"]))
    for k in range(4):
        a = R(45 + 90 * k)
        c, s = math.cos(a), math.sin(a)
        pts = [(x + 0.105 * c, y + 0.105 * s, zs - 0.012), (x + 0.074 * c, y + 0.074 * s, zs - 0.012),
               (x + 0.060 * c, y + 0.060 * s, zs + 0.010), (x + 0.042 * c, y + 0.042 * s, zs + 0.012)]
        parts.append(CW.wire(f"{prefix}_Arm{k}", pts, 0.0032, M["grate"]))
    return parts


def lid(M):
    """Lid hinged at the back edge, standing up ~100 deg as the back windshield, with side screens."""
    parts = []
    t = 0.014
    lid_h = D - 0.010
    pnl = S.obj("TS_Lid", S.rbox((W, t, lid_h), (0, 0, lid_h / 2), 0.010, 1, 8), M["body"])
    S.soften(pnl, 0.0015, 3, 35)
    inner = S.obj("TS_LidIn", S.rbox((W - 0.030, 0.002, lid_h - 0.030), (0, -t / 2 - 0.0008, lid_h / 2), 0.006, 1, 6),
                  M["ssl"])
    parts += [pnl, inner]
    # oak slats on the outer (back) face
    for k in range(6):
        z = 0.030 + k * (lid_h - 0.060) / 5
        sl = S.obj(f"TS_Slat{k}", S.rbox((W - 0.040, 0.008, 0.026), (0, t / 2 + 0.004, z), 0.003, 0, 6), M["oak"])
        S.soften(sl, 0.0015, 3, 30)
        parts.append(sl)
    # side windscreens hung from the lid sides, swung forward
    for sx in (-1, 1):
        sw = S.obj(f"TS_Side{sx}", S.profile_bm([(0.0, 0.0), (-(D - 0.070), 0.0), (-(D - 0.070), 0.035),
                                                 (-0.070, 0.115), (0.0, 0.125)], 0.003, 0.0, "XZ"),
                   M["body"], smooth=False)
        S.soften(sw, 0.0012, 2, 30)
        sw.rotation_euler = (0, 0, R(90))
        sw.location = (sx * (W / 2 - 0.004), -t / 2, 0.004)
        parts.append(sw)
    g = S.group("TS_LidG", parts, (0, D / 2 + 0.004, LIFT + H - 0.004), (R(-6), 0, 0))
    return g


def front(M):
    parts = []
    yf = -D / 2
    for x in (-0.110, 0.110):
        bz = S.obj(f"TS_Bezel{x:+.2f}", S.cyl_bm(0.020, 0.003, (x, yf - 0.0015, LIFT + H * 0.5), "Y", 64), M["ss"])
        S.soften(bz, 0.0006, 2, 30)
        kn = S.obj(f"TS_Knob{x:+.2f}", S.lathe_bm([(0, 0), (0.0165, 0), (0.0170, 0.004), (0.0160, 0.016),
                                                   (0.0140, 0.019), (0, 0.020)], (0, 0, 0), 64), M["knob"])
        S.sharpen(kn, 40)
        kn.rotation_euler = (R(90), 0, 0)
        kn.location = (x, yf - 0.003, LIFT + H * 0.5)
        fin = S.obj(f"TS_Fin{x:+.2f}", S.rbox((0.006, 0.016, 0.026), (x, yf - 0.014, LIFT + H * 0.5), 0.0025, 1, 4),
                    M["knob"])
        fin.rotation_euler = (0, R(30), 0)
        S.soften(fin, 0.001, 2, 30)
        parts += [bz, kn, fin]
    # oak carry handle folded down on two stainless arms
    for x in (-0.055, 0.055):
        arm = S.obj(f"TS_HArm{x:+.2f}", S.rbox((0.008, 0.030, 0.004), (x, yf - 0.014, LIFT + 0.012), 0.002, 2, 4),
                    M["ss"])
        S.soften(arm, 0.0008, 2, 30)
        parts.append(arm)
    hb = S.obj("TS_Handle", S.rbox((0.130, 0.022, 0.016), (0, yf - 0.032, LIFT + 0.010), 0.007, 0, 8), M["oak"])
    S.soften(hb, 0.003, 3, 30)
    parts.append(hb)
    # gas inlet on the right side
    inl = S.obj("TS_Inlet", S.lathe_bm([(0, 0), (0.008, 0), (0.008, 0.012), (0.0065, 0.014), (0.0065, 0.030),
                                        (0.0055, 0.032), (0, 0.032)], (0, 0, 0), 32), M["brass"])
    inl.rotation_euler = (0, R(90), 0)
    inl.location = (W / 2, 0.050, LIFT + 0.026)
    parts.append(inl)
    hexn = S.obj("TS_InletHex", S.cyl_bm(0.011, 0.008, (W / 2 + 0.016, 0.050, LIFT + 0.026), "X", 6), M["brass"])
    S.soften(hexn, 0.0006, 2, 25)
    parts.append(hexn)
    return parts


def build_model():
    S.clear_product()
    M = mats()
    body(M)
    burner("TS_B1", -0.110, -0.010, M)
    burner("TS_B2", 0.110, -0.010, M)
    lid(M)
    front(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=24)
    studio.fit_frame(0.76, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
