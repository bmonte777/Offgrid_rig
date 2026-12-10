"""Spare 12 V diaphragm water pump, hero model (item: data/items/water/water-pump.json).

Shurflo Aqua King II Junior 2.0 bar, 208 x 124 x 104 mm (item). Shape from maker photos as remembered:
a black 12 V motor can lying along X, its domed end cap with the red and black leads, a round grey
three-chamber pump head on the front end with five face screws and the pressure switch on top under a
black cap, inlet and outlet ports pointing out to each side with barbed 1/2 in hose tails, and a
moulded black base with four rubber grommet feet. Port angles, switch cap and base shape are
estimates. No logo or printing.

Built from scripted geometry (shapes.py, materials.py, parts.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/water_pump.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, parts as P
for _m in (MAT, S, studio, P):
    importlib.reload(_m)
from mathutils import Vector

ITEM = "water-pump"
R = math.radians
ZA = 0.054          # pump axis height
XM0, XM1 = -0.104, -0.006   # motor can
XH0, XH1 = -0.006, 0.090    # pump head


def mats():
    return {
        "motor": MAT.powder_coat("WP_Motor", "#141516", 0.36, 0.25),
        "head": MAT.plastic("WP_Head", "#5d6166", 0.44, 2600, 0.04),
        "black": MAT.plastic("WP_Black", "#17181a", 0.42, 2600, 0.04),
        "rubber": MAT.rubber("WP_Rubber", "#0f1011", 0.8),
        "steel": MAT.metal("WP_Steel", "#b8bbbe", 0.28),
        "nylon": MAT.plastic("WP_Nylon", "#2a2c2f", 0.40, 2600, 0.03),
        "red": MAT.plastic("WP_Red", "#a3201c", 0.35, 2600, 0.02),
        "wire": MAT.plastic("WP_Wire", "#111214", 0.35, 2600, 0.02),
        "copper": MAT.metal("WP_Cu", "#c27a4a", 0.3),
        "hole": MAT.simple("WP_Hole", (0.01, 0.01, 0.01, 1), 0.8),
    }


def along_x(ob, x0):
    """A lathe built about +Z from z=0 turned to run along +X from x0 at the pump axis."""
    ob.rotation_euler = (0, R(90), 0)
    ob.location = (x0, 0, ZA)
    return ob


def motor(M):
    parts = []
    L = XM1 - XM0
    can = S.obj("WP_Can", S.lathe_bm([(0, 0), (0.030, 0), (0.0345, 0.003), (0.036, 0.008), (0.036, L - 0.004),
                                      (0.0375, L - 0.002), (0.0375, L), (0, L)], (0, 0, 0), 96), M["motor"])
    along_x(can, XM0)
    S.sharpen(can, 30)
    cap = S.obj("WP_EndCap", S.lathe_bm([(0, -0.012), (0.012, -0.0115), (0.024, -0.008), (0.031, -0.003),
                                          (0.033, 0.0), (0.033, 0.004), (0, 0.004)], (0, 0, 0), 96), M["black"])
    along_x(cap, XM0)
    S.sharpen(cap, 35)
    parts += [can, cap]
    # two tie-rod screws along the can
    for a in (R(140), R(-140)):
        y, z = 0.0372 * math.cos(a + R(90)), 0.0372 * math.sin(a + R(90))
        rod = S.obj(f"WP_Rod{a:.1f}", S.cyl_bm(0.0018, L - 0.010, (XM0 + L / 2 + 0.002, y, ZA + z), "X", 16),
                    M["steel"])
        parts.append(rod)
    # leads out of the end cap
    for k, (col, dy) in enumerate((("red", 0.006), ("wire", -0.006))):
        pts = [(XM0 - 0.008, dy, ZA + 0.008), (XM0 - 0.030, dy * 1.6, ZA + 0.004), (XM0 - 0.055, dy * 3 - 0.010, 0.012),
               (XM0 - 0.070, dy * 5 - 0.030, 0.0026), (XM0 - 0.085, dy * 4 - 0.058, 0.0026)]
        w = S.tube(f"WP_Lead{k}", pts, 0.0026, M[col], res=24)
        parts.append(w)
        tip = S.obj(f"WP_LeadTip{k}", S.cyl_bm(0.0011, 0.010, (0, 0, 0), "X", 12), M["copper"])
        p, q = Vector(pts[-1]), Vector(pts[-2])
        d = (p - q).normalized()
        tip.location = p + d * 0.004
        tip.rotation_euler = Vector((1, 0, 0)).rotation_difference(d).to_euler()
        parts.append(tip)
    grom = S.obj("WP_Grommet", S.cyl_bm(0.008, 0.006, (XM0 - 0.010, 0, ZA + 0.006), "X", 32), M["rubber"])
    S.soften(grom, 0.0015, 2, 30)
    parts.append(grom)
    return parts


def head(M):
    parts = []
    L = XH1 - XH0
    prof = [(0, 0), (0.037, 0), (0.039, 0.006), (0.042, 0.010), (0.042, 0.030), (0.044, 0.032), (0.044, 0.050),
            (0.043, 0.052), (0.043, 0.072), (0.041, 0.080), (0.0375, L - 0.004), (0.035, L - 0.0008), (0.033, L), (0, L)]
    hd = S.obj("WP_Head", S.lathe_bm(prof, (0, 0, 0), 128), M["head"])
    along_x(hd, XH0)
    parts.append(hd)
    # joint rings between the head sections
    for x, r in ((XH0 + 0.031, 0.0446), (XH0 + 0.051, 0.0436)):
        rg = S.obj(f"WP_Seam{x:.3f}", S.cyl_bm(r, 0.0016, (x, 0, ZA), "X", 128), M["black"])
        parts.append(rg)
    # five face screws on the front cap and five round the clamp ring
    for k in range(5):
        a = 2 * math.pi * k / 5 + R(90)
        y, z = 0.026 * math.cos(a), 0.026 * math.sin(a)
        sc = S.obj(f"WP_Screw{k}", S.lathe_bm([(0, 0), (0.0042, 0), (0.0042, 0.0012), (0.0032, 0.0022), (0, 0.0024)],
                                               (0, 0, 0), 32), M["steel"])
        sc.rotation_euler = (0, R(90), 0)
        sc.location = (XH0 + L - 0.0003, y, ZA + z)
        parts.append(sc)
        bs = S.obj(f"WP_Boss{k}", S.cyl_bm(0.0045, 0.018, (XH0 + 0.041, 0.0445 * math.cos(a + R(36)),
                                                          ZA + 0.0445 * math.sin(a + R(36))), "X", 24), M["head"])
        S.soften(bs, 0.0012, 2, 30)
        parts.append(bs)
    return parts


def ports(M):
    """Inlet and outlet: square port bosses on each side of the head, barbed tails angled down-forward."""
    parts = []
    xp = XH0 + 0.064
    for side in (-1, 1):
        boss = S.obj(f"WP_PortBoss{side}", S.rbox((0.022, 0.020, 0.024), (xp, side * 0.044, ZA - 0.004), 0.004, 1, 6),
                     M["head"])
        S.soften(boss, 0.0012, 2, 30)
        prof = [(0, 0), (0.0105, 0), (0.0105, 0.010), (0.0090, 0.012)]
        rb = 0.0062
        z = 0.012
        for i in range(3):
            prof += [(rb * 1.05, z), (rb * 1.25, z + 0.0016), (rb * 0.95, z + 0.0055)]
            z += 0.0058
        prof += [(rb * 0.95, z + 0.002), (0.0035, z + 0.002)]
        fit = S.obj(f"WP_Port{side}", S.lathe_bm(prof, (0, 0, 0), 40), M["nylon"])
        hole = S.obj(f"WP_PortHole{side}", S.cyl_bm(0.0035, 0.0006, (0, 0, z + 0.0018), "Z", 24), M["hole"])
        d = Vector((0.10, side * 1.0, -0.08)).normalized()
        q = Vector((0, 0, 1)).rotation_difference(d)
        for o in (fit, hole):
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = q
            o.location = (xp, side * 0.050, ZA - 0.004)
        clip = S.obj(f"WP_PortClip{side}", S.rbox((0.026, 0.004, 0.006), (xp, side * 0.0545, ZA + 0.009), 0.0015, 1, 3),
                     M["black"])
        parts += [boss, fit, hole, clip]
    return parts


def switch(M):
    parts = []
    x = XH0 + 0.046
    zt = ZA + 0.041
    base = S.obj("WP_SwBase", S.rbox((0.034, 0.030, 0.008), (x, 0, zt + 0.002), 0.006, 2, 8), M["head"])
    S.soften(base, 0.0012, 2, 30)
    cap = S.obj("WP_SwCap", S.rbox((0.030, 0.026, 0.009), (x, 0, zt + 0.0095), 0.008, 2, 8), M["black"])
    S.soften(cap, 0.002, 3, 30)
    screw = S.obj("WP_SwScrew", S.cyl_bm(0.0028, 0.0012, (x, 0, zt + 0.0145), "Z", 24), M["steel"])
    parts += [base, cap, screw]
    # leads from the switch back to the motor
    for k, dy in enumerate((0.004, -0.004)):
        pts = [(x - 0.016, dy, zt + 0.007), (x - 0.030, dy, zt + 0.004), (XM1 - 0.020, dy * 1.5, ZA + 0.039),
               (XM0 + 0.030, dy * 1.5, ZA + 0.0385), (XM0 + 0.002, dy * 1.5, ZA + 0.032)]
        parts.append(S.tube(f"WP_SwLead{k}", pts, 0.0017, M["red"] if k == 0 else M["wire"], res=20))
    return parts


def base(M):
    parts = []
    plate = S.obj("WP_Base", S.rbox((0.170, 0.110, 0.006), (-0.012, 0, 0.009), 0.012, 2, 8), M["black"])
    S.soften(plate, 0.0015, 2, 30)
    parts.append(plate)
    for x, r in ((-0.070, 0.036), (0.045, 0.042)):
        sad = S.obj(f"WP_Saddle{x}", S.rbox((0.018, 0.060, ZA - 0.012), (x, 0, 0.012 + (ZA - 0.012) / 2 - 0.004),
                                             0.004, 0, 6), M["black"])
        S.soften(sad, 0.0012, 2, 30)
        parts.append(sad)
    for sx in (-0.085, 0.061):
        for sy in (-0.042, 0.042):
            g = S.obj(f"WP_Foot{sx}{sy}", S.lathe_bm([(0, 0), (0.0105, 0), (0.0115, 0.002), (0.0115, 0.004),
                                                      (0.0085, 0.0045), (0.0085, 0.0075), (0.0110, 0.008),
                                                      (0.0110, 0.0125), (0, 0.0125)], (sx, sy, 0.0), 48), M["rubber"])
            ring = S.obj(f"WP_FootSleeve{sx}{sy}", S.cyl_bm(0.0032, 0.0006, (sx, sy, 0.0128), "Z", 24), M["steel"])
            parts += [g, ring]
    return parts


def build_model():
    S.clear_product()
    M = mats()
    motor(M)
    head(M)
    ports(M)
    switch(M)
    base(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.70, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
