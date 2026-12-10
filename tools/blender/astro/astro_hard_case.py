"""Peli 1615 Air with foam, hero model (item: data/items/astro/astro-hard-case.json).

Sizes from the item: 828 x 467 x 280 mm outside (interior 752 x 394 x 238), 7.98 kg with foam, IP67, two
wheels; yellow (the priced colour). Shown closed and lying flat, lid up. Shape from maker photos as
remembered: a lid and base in HPX2 polymer that meet at a thick tongue-and-groove lip, four press-and-pull
latches on the front between rib pairs, a black overmoulded fold-down handle in the middle, metal-reinforced
padlock hasps near the ends, a grey pressure-purge valve, a stepped Air-series lid (raised frame round a
ribbed recess), two wheels in recesses at the right end and the retracted telescopic handle grip at the left
end, vertical ribs on the end walls and small feet underneath. Rib layout, latch and wheel sizes are
estimates. No logo.

Built from scripted geometry (tools/blender/boxes.py from B16, shapes.py, materials.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/astro_hard_case.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, boxes as BX
for _m in (MAT, S, studio, BX):
    importlib.reload(_m)

ITEM = "astro-hard-case"
R = math.radians
L, Wd, H = 0.828, 0.467, 0.280
ZS = 0.168          # seam height
FOOT = 0.008
RC = 0.040


def mats():
    return {
        "shell": MAT.plastic("PC_Shell", "#ecb000", 0.40, 900, 0.10, 0.06, 0.0006),
        "shell2": MAT.plastic("PC_Shell2", "#e9ad00", 0.44, 900, 0.10, 0.06, 0.0006),
        "black": MAT.rubber("PC_Black", "#141516", 0.6),
        "tyre": MAT.rubber("PC_Tyre", "#121213", 0.8),
        "hub": MAT.plastic("PC_Hub", "#202123", 0.4, 2400, 0.04),
        "steel": MAT.metal("PC_Steel", "#b7babd", 0.24),
        "grey": MAT.plastic("PC_Grey", "#5d6064", 0.45, 2400, 0.05),
        "dark": MAT.simple("PC_Dark", "#060606", 0.9),
    }


def shell(M):
    parts = []
    base = [(FOOT, L - 0.030, Wd - 0.030, RC - 0.015), (FOOT + 0.010, L - 0.012, Wd - 0.012, RC - 0.006),
            (ZS - 0.024, L - 0.004, Wd - 0.004, RC - 0.002), (ZS - 0.022, L + 0.012, Wd + 0.012, RC + 0.006),
            (ZS, L + 0.012, Wd + 0.012, RC + 0.006)]
    b = S.obj("PC_Base", BX.taper_box_bm(base, RC), M["shell"])
    S.sharpen(b, 40)
    S.soften(b, 0.002, 3, 35)
    # wheel recesses at the right end
    for y in (-Wd / 2 + 0.055, Wd / 2 - 0.055):
        S.cut(b, S.cyl_bm(0.052, 0.062, (L / 2 - 0.040, y, 0.045), "Y", 48), f"PC_WCut{y:+.2f}")
    parts.append(b)
    lid = [(ZS + 0.002, L + 0.012, Wd + 0.012, RC + 0.006), (ZS + 0.024, L + 0.012, Wd + 0.012, RC + 0.006),
           (ZS + 0.026, L - 0.004, Wd - 0.004, RC - 0.002), (H - 0.016, L - 0.012, Wd - 0.012, RC - 0.006),
           (H - 0.004, L - 0.030, Wd - 0.030, RC - 0.015), (H, L - 0.046, Wd - 0.046, RC - 0.023)]
    lb = S.obj("PC_Lid", BX.taper_box_bm(lid, RC), M["shell2"])
    S.sharpen(lb, 40)
    S.soften(lb, 0.002, 3, 35)
    # Air-series lid: recess inside a raised frame
    S.cut(lb, BX.taper_box_bm([(H - 0.008, L - 0.150, Wd - 0.130, 0.030), (H + 0.01, L - 0.126, Wd - 0.106, 0.042)], 0.03),
          "PC_LidWell")
    parts.append(lb)
    for k in range(-5, 6):      # ribs across the recess
        rb = S.obj(f"PC_LRib{k}", S.rbox((0.010, Wd - 0.140, 0.006), (k * 0.055, 0, H - 0.006), 0.003, 1, 4), M["shell2"])
        S.soften(rb, 0.0015, 2, 30)
        parts.append(rb)
    gap = S.obj("PC_Gap", S.rbox((L + 0.008, Wd + 0.008, 0.003), (0, 0, ZS + 0.001), RC + 0.004, 2, 10), M["dark"])
    parts.append(gap)
    # feet
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = S.obj(f"PC_Foot{sx}{sy}", S.rbox((0.060, 0.030, FOOT + 0.004), (sx * (L / 2 - 0.10), sy * (Wd / 2 - 0.05),
                                                                            (FOOT + 0.004) / 2), 0.006, 2, 4), M["shell"])
            S.soften(f, 0.0015, 2, 30)
            parts.append(f)
    # vertical ribs on both end walls
    for sx in (-1, 1):
        for y in (-0.115, 0.115):
            rb = S.obj(f"PC_ERib{sx}{y:+.2f}", S.rbox((0.012, 0.014, ZS - 0.040), (sx * (L / 2 - 0.002), y, FOOT + 0.012 +
                                                                                 (ZS - 0.040) / 2), 0.004, 2, 4), M["shell"])
            S.soften(rb, 0.0015, 2, 30)
            parts.append(rb)
    return parts


def latch(prefix, x, M):
    """Press-and-pull latch across the seam on the front lip, between two ribs."""
    yf = -(Wd + 0.012) / 2
    parts = []
    for sx in (-1, 1):
        rb = S.obj(f"{prefix}_Rib{sx}", S.rbox((0.010, 0.026, ZS - 0.050), (x + sx * 0.040, yf + 0.008, FOOT + 0.040 +
                                                                           (ZS - 0.050) / 2 - 0.010), 0.004, 2, 4), M["shell"])
        S.soften(rb, 0.0015, 2, 30)
        parts.append(rb)
    body = S.obj(f"{prefix}_Body", S.rbox((0.066, 0.020, 0.088), (x, yf - 0.009, ZS - 0.008), 0.010, 1, 8), M["shell"])
    S.soften(body, 0.0025, 3, 30)
    face = S.obj(f"{prefix}_Face", S.rbox((0.050, 0.004, 0.058), (x, yf - 0.0195, ZS - 0.018), 0.008, 1, 8), M["shell2"])
    S.soften(face, 0.0012, 2, 30)
    ring = S.obj(f"{prefix}_BtnRim", S.rbox((0.040, 0.002, 0.020), (x, yf - 0.0192, ZS + 0.024), 0.006, 1, 6), M["dark"])
    btn = S.obj(f"{prefix}_Btn", S.rbox((0.034, 0.004, 0.014), (x, yf - 0.0200, ZS + 0.024), 0.004, 1, 6), M["shell2"])
    S.soften(btn, 0.0008, 2, 30)
    pin = S.obj(f"{prefix}_Pin", S.cyl_bm(0.0035, 0.076, (x, yf - 0.008, ZS - 0.048), "X", 20), M["steel"])
    parts += [body, face, ring, btn, pin]
    return parts


def front(M):
    parts = []
    for x in (-0.300, -0.130, 0.130, 0.300):
        parts += latch(f"PC_Lt{x:+.2f}", x, M)
    yf = -(Wd + 0.012) / 2
    # fold-down carry handle in the middle
    pts = [(-0.065, yf - 0.004, ZS - 0.016), (-0.068, yf - 0.020, ZS - 0.050), (-0.040, yf - 0.026, ZS - 0.070),
           (0.040, yf - 0.026, ZS - 0.070), (0.068, yf - 0.020, ZS - 0.050), (0.065, yf - 0.004, ZS - 0.016)]
    parts.append(S.tube("PC_Handle", pts, 0.0105, M["black"], res=14, bevel_res=6))
    for sx in (-1, 1):
        mnt = S.obj(f"PC_HMount{sx}", S.rbox((0.026, 0.014, 0.026), (sx * 0.065, yf - 0.004, ZS - 0.016), 0.006, 0, 6),
                    M["shell"])
        S.soften(mnt, 0.0015, 2, 30)
        parts.append(mnt)
    # padlock hasps near the ends (steel sleeves in the lips)
    for x in (-0.215, 0.215):
        for dz, nm in ((-0.010, "B"), (0.012, "T")):
            hp = S.obj(f"PC_Hasp{nm}{x:+.2f}", S.rbox((0.020, 0.012, 0.012), (x, yf - 0.007, ZS + dz), 0.003, 1, 4),
                       M["shell"])
            S.soften(hp, 0.0012, 2, 30)
            parts.append(hp)
        sl = S.obj(f"PC_Sleeve{x:+.2f}", S.cyl_bm(0.0055, 0.034, (x, yf - 0.009, ZS + 0.001), "Z", 24), M["steel"])
        hole = S.obj(f"PC_Hole{x:+.2f}", S.cyl_bm(0.0034, 0.036, (x, yf - 0.009, ZS + 0.001), "Z", 20), M["dark"])
        parts += [sl, hole]
    # purge valve on the lid front
    pv = S.obj("PC_Purge", S.lathe_bm([(0, 0), (0.018, 0), (0.018, 0.004), (0.015, 0.009), (0, 0.010)], (0, 0, 0), 48),
               M["grey"])
    pv.rotation_euler = (R(90), 0, 0)
    pv.location = (0.0, -(Wd - 0.004) / 2 + 0.001, ZS + 0.062)
    S.sharpen(pv, 40)
    parts.append(pv)
    for k in range(12):
        a = 2 * math.pi * k / 12
        n = S.obj(f"PC_PurgeN{k}", S.box_bm((0.002, 0.003, 0.004), (0, 0, 0)), M["grey"])
        n.location = (0.0186 * math.cos(a), -(Wd - 0.004) / 2 - 0.002, ZS + 0.062 + 0.0186 * math.sin(a))
        n.rotation_euler = (0, -a, 0)
        parts.append(n)
    return parts


def ends(M):
    parts = []
    xr = L / 2 - 0.040
    for y in (-Wd / 2 + 0.055, Wd / 2 - 0.055):
        ty = S.obj(f"PC_Tyre{y:+.2f}", S.lathe_bm([(0.022, -0.020), (0.040, -0.020), (0.0445, -0.016), (0.0455, 0.0),
                                                   (0.0445, 0.016), (0.040, 0.020), (0.022, 0.020)], (0, 0, 0), 64),
                   M["tyre"])
        hub = S.obj(f"PC_Hub{y:+.2f}", S.lathe_bm([(0, -0.019), (0.023, -0.019), (0.023, 0.019), (0, 0.019)], (0, 0, 0), 48),
                    M["hub"])
        for o in (ty, hub):
            S.sharpen(o, 40)
        g = S.group(f"PC_Wheel{y:+.2f}", [ty, hub], (xr, y, 0.0456), (R(90), 0, 0))
        parts.append(g)
    # retracted telescopic handle grip at the left end
    xl = -L / 2
    grip = S.obj("PC_TGrip", S.rbox((0.024, 0.200, 0.026), (xl - 0.006, 0, ZS - 0.040), 0.010, 1, 8), M["black"])
    S.soften(grip, 0.002, 3, 30)
    parts.append(grip)
    for y in (-0.090, 0.090):
        post = S.obj(f"PC_TPost{y:+.2f}", S.rbox((0.016, 0.020, 0.040), (xl - 0.004, y, ZS - 0.068), 0.005, 2, 4),
                     M["black"])
        parts.append(post)
    # side handle on the right end, folded down
    pts = [(L / 2 + 0.004, -0.060, ZS - 0.012), (L / 2 + 0.018, -0.062, ZS - 0.045), (L / 2 + 0.022, -0.035, ZS - 0.062),
           (L / 2 + 0.022, 0.035, ZS - 0.062), (L / 2 + 0.018, 0.062, ZS - 0.045), (L / 2 + 0.004, 0.060, ZS - 0.012)]
    parts.append(S.tube("PC_SideHandle", pts, 0.0095, M["black"], res=14, bevel_res=6))
    return parts


def build_model():
    S.clear_product()
    M = mats()
    shell(M)
    front(M)
    ends(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.2)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.76, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
