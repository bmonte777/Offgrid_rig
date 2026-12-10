"""LifeSaver Jerrycan 20000UF, hero model (item: data/items/water/lifesaver-jerrycan.json).

The item gives no dimensions; 3.9 kg, 18.5 L. One WebSearch (retailer listings): 13.78 x 7.09 x 20.08 in
(350 x 180 x 510 mm), sold in black, dark blue, tan and green; black is shown. Shape from maker photos as
remembered: a moulded HDPE can with deep rounded edges, an integral carry handle bridging the top, the
ultrafiltration cartridge under a large ribbed screw cap on the top with the tap fitted to it pointing
forward, a recessed panel on each face and the hand pump plunger low on the right side. Cap, tap and pump
sizes and positions are estimates. No logo or printing.

Built from scripted geometry (tools/blender/boxes.py from B16: rounded_slab_bm, handwheel; shapes.py,
materials.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/lifesaver_jerrycan.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, boxes as BX
for _m in (MAT, S, studio, BX):
    importlib.reload(_m)

ITEM = "lifesaver-jerrycan"
R = math.radians
W, D, H = 0.350, 0.180, 0.510
ZB = 0.430          # top of the body (handle and cap above)


def mats():
    return {
        "hdpe": MAT.plastic("LS_HDPE", "#141517", 0.46, 1400, 0.08, 0.07, 0.0005),
        "cap": MAT.plastic("LS_Cap", "#1a1b1d", 0.40, 2600, 0.05),
        "grey": MAT.plastic("LS_Grey", "#3c3f43", 0.42, 2600, 0.05),
        "rubber": MAT.rubber("LS_Rubber", "#101112", 0.8),
        "steel": MAT.metal("LS_Steel", "#b5b8bb", 0.25),
    }


def body(M):
    parts = []
    outline = [(-W / 2, 0.0), (W / 2, 0.0), (W / 2, ZB), (-W / 2, ZB)]
    b = S.obj("LS_Body", BX.rounded_slab_bm(outline, [0.035, 0.035, 0.070, 0.070], D, 0.040, 8, 10), M["hdpe"])
    parts.append(b)
    # recessed-look face panels: a thin raised frame on each big face
    for side in (-1, 1):
        fr = BX.rrect_path(W - 0.090, ZB - 0.150, 0.030, 0.0)
        pts = [(x, side * (D / 2 + 0.0004), z + 0.045 + (ZB - 0.150) / 2 + 0.010) for x, z, _ in
               [(p[0], p[1], 0) for p in fr]]
        pts.append(pts[0])
        parts.append(S.tube(f"LS_Frame{side}", pts, 0.0028, M["hdpe"], smooth_pts=False, res=2, bevel_res=3))
    # moulded foot ridges
    for sx in (-1, 1):
        f = S.obj(f"LS_Foot{sx}", S.rbox((0.080, D - 0.050, 0.010), (sx * (W / 2 - 0.070), 0, 0.004), 0.004, 0, 4),
                  M["hdpe"])
        S.soften(f, 0.002, 2, 30)
        parts.append(f)
    return parts


def top(M):
    parts = []
    # carry handle bridging the left half of the top
    hx0, hx1 = -W / 2 + 0.050, 0.010
    for x in (hx0, hx1):
        post = S.obj(f"LS_Post{x:+.2f}", S.rbox((0.030, 0.050, 0.060), (x, 0, ZB + 0.010), 0.012, 1, 8), M["hdpe"])
        S.soften(post, 0.004, 3, 30)
        parts.append(post)
    grip = S.obj("LS_Grip", S.rbox((hx1 - hx0 + 0.030, 0.042, 0.032), ((hx0 + hx1) / 2, 0, ZB + 0.050), 0.015, 0, 10),
                 M["hdpe"])
    S.soften(grip, 0.004, 3, 30)
    parts.append(grip)
    # filter cartridge cap on the right
    cx = W / 2 - 0.085
    neck = S.obj("LS_CapNeck", S.cyl_bm(0.058, 0.020, (cx, 0, ZB - 0.004), "Z", 64), M["hdpe"])
    S.soften(neck, 0.003, 2, 30)
    cap = S.obj("LS_Cap", S.lathe_bm([(0, 0), (0.060, 0), (0.060, 0.034), (0.056, 0.042), (0.020, 0.046), (0, 0.046)],
                                     (cx, 0, ZB + 0.004), 96), M["cap"])
    S.sharpen(cap, 40)
    parts += [neck, cap]
    for k in range(30):
        a = 2 * math.pi * k / 30
        rb = S.obj(f"LS_CapRib{k}", S.rbox((0.004, 0.005, 0.030), (0, 0, 0), 0.0015, 2, 3), M["cap"])
        rb.location = (cx + 0.060 * math.cos(a), 0.060 * math.sin(a), ZB + 0.021)
        rb.rotation_euler = (0, 0, a)
        parts.append(rb)
    ring = S.obj("LS_CapRing", S.lathe_bm([(0.0605, 0.002), (0.0625, 0.003), (0.0625, 0.007), (0.0605, 0.008)],
                                          (cx, 0, ZB + 0.004), 96, caps=False), M["grey"])
    parts.append(ring)
    # tap on the cap, pointing forward
    tz = ZB + 0.024
    tb = S.obj("LS_TapBody", S.cyl_bm(0.013, 0.050, (cx, -0.075, tz), "Y", 32), M["grey"])
    S.soften(tb, 0.0015, 2, 30)
    sp = S.obj("LS_Spout", S.lathe_bm([(0, 0), (0.009, 0), (0.009, 0.026), (0.0075, 0.030), (0, 0.030)], (0, 0, 0), 24),
               M["grey"])
    sp.rotation_euler = (R(180), 0, 0)
    sp.location = (cx, -0.092, tz - 0.004)
    lever = S.obj("LS_TapLever", S.rbox((0.012, 0.050, 0.008), (cx, -0.072, tz + 0.020), 0.004, 1, 4), M["cap"])
    S.soften(lever, 0.0015, 2, 30)
    lever.rotation_euler = (R(-12), 0, 0)
    knob = S.obj("LS_TapKnob", S.cyl_bm(0.010, 0.014, (cx, -0.072, tz + 0.012), "Z", 24), M["grey"])
    parts += [tb, sp, lever, knob]
    return parts


def pump(M):
    """Hand pump low on the right end: housing, plunger and T-handle."""
    parts = []
    x = W / 2
    z = 0.120
    hs = S.obj("LS_PumpHouse", S.cyl_bm(0.030, 0.026, (x + 0.004, 0, z), "X", 48), M["grey"])
    S.soften(hs, 0.002, 2, 30)
    rod = S.obj("LS_PumpRod", S.cyl_bm(0.009, 0.040, (x + 0.036, 0, z), "X", 24), M["steel"])
    th = S.obj("LS_PumpT", S.rbox((0.022, 0.080, 0.020), (x + 0.064, 0, z), 0.009, 0, 8), M["cap"])
    S.soften(th, 0.002, 2, 30)
    parts += [hs, rod, th]
    return parts


def build_model():
    S.clear_product()
    M = mats()
    body(M)
    top(M)
    pump(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.9)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.70, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
