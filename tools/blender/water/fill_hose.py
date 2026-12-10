"""Food-grade fill hose with tap adapters, flat-lay hero (item: data/items/water/fill-hose.json).

Alb Filter drinking-water hose set: 10 m of hose with GEKA quick couplings, a connector, three GEKA
tap adapters, a spray nozzle and a storage bag (item). Shown as an overhead-angle kit flat-lay
(catalogue/DESIGN.md, "Kits and assemblies"). Sizes are estimates: 13 mm ID / 19 mm OD hose (the
item's weight note), shown as a flat coil (fewer turns than 10 m would need, so the fittings stay
readable); brass GEKA claw couplings about 34 mm across; tap adapters for 1/2, 3/4 and 1 in taps; a
brass spray nozzle; a grey drawcord bag. The light-blue hose colour is an estimate. No logo or printing.

Built from scripted geometry (parts.py hose and coil, soft.py pillow, shapes.py, materials.py).
No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/fill_hose.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, parts as P, soft as SF
for _m in (MAT, S, studio, P, SF):
    importlib.reload(_m)
from mathutils import Vector

ITEM = "fill-hose"
R = math.radians
RH = 0.0095         # hose outer radius
RI = 0.0065


def mats():
    return {
        "hose": MAT.plastic("FH_Hose", "#2f72b2", 0.32, 1600, 0.02, 0.04),
        "brass": MAT.metal("FH_Brass", "#c7a157", 0.30),
        "brass_d": MAT.metal("FH_BrassDark", "#a8843f", 0.36),
        "rubber": MAT.rubber("FH_Seal", "#141516", 0.7),
        "bag": MAT.fabric("FH_Bag", "#5d6266", 0.85, 900, 0.25, 0.3),
        "cord": MAT.fabric("FH_Cord", "#202224", 0.8, 1400, 0.3, 0.2),
        "black": MAT.plastic("FH_Black", "#18191b", 0.42, 2600, 0.03),
        "hole": MAT.simple("FH_Hole", (0.01, 0.01, 0.01, 1), 0.8),
    }


def ribs(prefix, r, z0, h, n, mat, w=0.0014):
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        rb = S.obj(f"{prefix}{k}", S.rbox((w, w * 1.2, h), (0, 0, 0), w * 0.35, 2, 2), mat)
        rb.location = (r * math.cos(a), r * math.sin(a), z0 + h / 2)
        rb.rotation_euler = (0, 0, a)
        out.append(rb)
    return out


def geka_face(prefix, M, z0, flip=False):
    """GEKA claw face from z0 upward (or downward if flip): disc, two claws, seal ring. Built along Z."""
    s = -1 if flip else 1
    out = []
    disc = S.obj(prefix + "Disc", S.lathe_bm([(0, 0), (0.0150, 0), (0.0160, 0.001), (0.0160, 0.005), (0.0150, 0.006),
                                              (0, 0.006)], (0, 0, 0), 64), M["brass"])
    seal = S.obj(prefix + "Seal", S.lathe_bm([(0.0055, 0), (0.0095, 0), (0.0095, 0.0016), (0.0055, 0.0016)],
                                             (0, 0, 0.006), 48, caps=False), M["rubber"])
    hole = S.obj(prefix + "Hole", S.cyl_bm(0.0055, 0.0004, (0, 0, 0.0062), "Z", 32), M["hole"])
    for o in (disc, seal, hole):
        S.sharpen(o, 35)
    parts = [disc, seal, hole]
    for k in range(2):
        a = math.pi * k
        cl = S.obj(f"{prefix}Claw{k}", S.rbox((0.006, 0.012, 0.007), (0.0128, 0, 0.0095), 0.0015, 2, 3), M["brass"])
        lip = S.obj(f"{prefix}Lip{k}", S.rbox((0.0045, 0.012, 0.0022), (0.0105, 0, 0.0125), 0.0008, 2, 2), M["brass"])
        for o in (cl, lip):
            S.soften(o, 0.0006, 2, 30)
            o.rotation_euler = (0, 0, a)
        parts += [cl, lip]
    for o in parts:
        o.location.z = o.location.z * s + z0 if o.location.z else z0
        if flip:
            o.scale.z = -1
    return parts


def lying(name, objs, x, y, ang, r):
    """Group a part built along +Z and lay it on the floor: axis along angle ang, resting at radius r."""
    return S.group(name, objs, (x, y, r), (0, R(90), ang))


def hose_coupling(prefix, M):
    """Hose-end coupling: GEKA face, brass body with a knurled clamp nut over a hose tail (built along Z,
    hose leaving toward -Z)."""
    parts = geka_face(prefix, M, 0.0)
    body = S.obj(prefix + "Body", S.lathe_bm([(0, -0.012), (0.0120, -0.012), (0.0120, 0.0), (0, 0.0)], (0, 0, 0), 48),
                 M["brass"])
    nut = S.obj(prefix + "Nut", S.lathe_bm([(0, -0.030), (0.0130, -0.030), (0.0136, -0.028), (0.0136, -0.014),
                                            (0.0125, -0.012), (0, -0.012)], (0, 0, 0), 48), M["brass_d"])
    S.sharpen(body, 35)
    S.sharpen(nut, 35)
    return parts + [body, nut] + ribs(prefix + "Knurl", 0.0136, -0.0275, 0.012, 28, M["brass_d"])


def tap_adapter(prefix, M, rt):
    """GEKA face plus a female threaded tap socket of outer radius rt."""
    parts = geka_face(prefix, M, 0.0)
    L = 0.018 + rt * 0.3
    body = S.obj(prefix + "Body", S.lathe_bm([(0, -L), (rt - 0.0015, -L), (rt, -L + 0.0015), (rt, -0.004),
                                              (0.0125, -0.002), (0.0125, 0.0), (0, 0.0)], (0, 0, 0), 64), M["brass"])
    S.sharpen(body, 35)
    hole = S.obj(prefix + "Bore", S.cyl_bm(rt - 0.0035, 0.0004, (0, 0, -L - 0.0001), "Z", 48), M["hole"])
    return parts + [body, hole] + ribs(prefix + "Knurl", rt, -L + 0.003, L - 0.009, int(rt * 2400), M["brass"])


def connector(prefix, M):
    a = geka_face(prefix + "A", M, 0.0)
    b = geka_face(prefix + "B", M, -0.004, flip=True)
    mid = S.obj(prefix + "Mid", S.lathe_bm([(0, -0.004), (0.0125, -0.004), (0.0125, 0.0), (0, 0.0)], (0, 0, 0), 48),
                M["brass_d"])
    return a + b + [mid]


def nozzle(prefix, M):
    parts = geka_face(prefix, M, 0.0)
    body = S.obj(prefix + "Body", S.lathe_bm([(0, -0.070), (0.0035, -0.070), (0.0065, -0.066), (0.0085, -0.050),
                                              (0.0120, -0.030), (0.0125, -0.004), (0.0125, 0.0), (0, 0.0)],
                                             (0, 0, 0), 64), M["brass"])
    grip = S.obj(prefix + "Grip", S.lathe_bm([(0.0105, -0.046), (0.0145, -0.046), (0.0150, -0.044), (0.0150, -0.022),
                                              (0.0140, -0.020), (0.0125, -0.020)], (0, 0, 0), 64, caps=False),
                 M["black"])
    tip = S.obj(prefix + "Tip", S.cyl_bm(0.0015, 0.0004, (0, 0, -0.0702), "Z", 16), M["hole"])
    return parts + [body, grip, tip] + ribs(prefix + "GripRib", 0.0150, -0.044, 0.022, 20, M["black"], 0.0016)


def hose_coil(M):
    pts = P.coil_pts((0, 0), 0.085, 4.6, RH, start_deg=54, lead_out=0.14, wobble=0.004)
    h = P.hose("FH_Hose", pts, RH, RI, M["hose"], res=8)
    # couplings on both ends, pointing along the hose ends
    p0, p1 = Vector(pts[0]), Vector(pts[1])
    q0, q1 = Vector(pts[-1]), Vector(pts[-2])
    out = []
    for nm, a, b in (("FH_CplIn", p0, p1), ("FH_CplOut", q0, q1)):
        d = (a - b).normalized()
        c = hose_coupling(nm, M)
        ang = math.atan2(d.y, d.x)
        g = lying(nm + "G", c, a.x + d.x * 0.030, a.y + d.y * 0.030, ang, 0.0162)
        out.append(g)
    return [h] + out


def bag(M):
    b = SF.pillow("FH_Bag", (0.300, 0.200, 0.018), (0.0, 0.0, 0.009), 0.016, M["bag"], bulge=0.010, sag=0.004,
                  wr=0.0045, wr_scale=0.06)
    cord = S.tube("FH_BagCord", [(-0.140, 0.093, 0.013), (-0.060, 0.098, 0.014), (0.040, 0.096, 0.014),
                                 (0.120, 0.094, 0.013), (0.160, 0.080, 0.006), (0.185, 0.045, 0.0025),
                                 (0.190, 0.010, 0.0025)], 0.0022, M["cord"], res=16)
    lock = S.obj("FH_CordLock", S.rbox((0.014, 0.020, 0.011), (0.190, 0.004, 0.0055), 0.004, 2, 6), M["black"])
    S.soften(lock, 0.001, 2, 30)
    seam = S.obj("FH_BagHem", S.rbox((0.300, 0.016, 0.003), (0, 0.092, 0.0135), 0.002, 0, 3), M["bag"])
    return S.group("FH_BagG", [b, cord, lock, seam], (-0.15, 0.27, 0), (0, 0, R(-8)))


def fittings(M):
    out = []
    y = -0.285
    items = [("FH_Tap1", tap_adapter("FH_Tap1", M, 0.0150), 0.0160),
             ("FH_Tap2", tap_adapter("FH_Tap2", M, 0.0175), 0.0175),
             ("FH_Tap3", tap_adapter("FH_Tap3", M, 0.0205), 0.0205),
             ("FH_Conn", connector("FH_Conn", M), 0.0160),
             ("FH_Nozzle", nozzle("FH_Nozzle", M), 0.0160)]
    xs = [-0.170, -0.095, -0.015, 0.060, 0.145]
    for (nm, objs, r), x in zip(items, xs):
        out.append(lying(nm + "G", objs, x, y, R(90), r))
    return out


def build_model():
    S.clear_product()
    M = mats()
    hose_coil(M)
    bag(M)
    fittings(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.78, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
