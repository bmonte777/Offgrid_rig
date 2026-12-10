"""Front winch, 12,000 lb synthetic rope, hero model (item: data/items/recovery/winch.json).

Warn ZEON 12-S class winch: 5443 kg rated pull, 9.5 mm x 24.4 m synthetic rope, 32 kg. pick.dimensions_mm
is null; the size is an estimate from the maker's published figures as remembered (about 587 long x
160 deep x 257 mm high with the control pack on top), not checked this session.
Modelled as a long black winch lying along X, front toward -Y: the round series-wound motor on the left
with a domed end cap, the left drum support, the aluminium drum with the rope wound on (outer layer as
real helical wraps over a solid rope pack), the gearbox housing on the right with the clutch lever on
top, two tie bars behind the drum, and the sealed control pack spanning the top with red and black
terminal boots and the remote socket. The rope leaves the drum underneath (underwind) through an
aluminium hawse fairlead standing in front and runs to a forged hook with a spring latch lying on the
floor, the rope end in a protective sleeve. Housing shapes, the control-pack outline, the rope colour
and the hook shape are estimates from product photos; no logos.

Built from scripted geometry (shapes.py boxes, lathes and booleans, softgoods.py braided rope and tubes,
materials.py powder coat, aluminium, rubber, steel). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/winch.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG
for _m in (MAT, S, studio, SG):
    importlib.reload(_m)

ITEM = "winch"
R = math.radians
ZA = 0.085                    # drum axis height
X_MOT, X_DL, X_DR, X_GB = -0.293, -0.088, 0.142, 0.293   # motor end, drum left/right, gearbox end
R_PACK, ROPE_R = 0.060, 0.00475
FAIR_Y = -0.175


def mats():
    return {
        "housing": MAT.powder_coat("WN_Housing", "#1b1c1e", 0.40, 0.25),
        "satin": MAT.powder_coat("WN_Satin", "#232527", 0.52),
        "drum": MAT.brushed_aluminium("WN_Drum", (0.70, 0.71, 0.72, 1), 0.28, "X"),
        "fair": MAT.anodised("WN_Fair", "#b9bcbf", 0.26),
        "rope": SG.rope_mat("WN_Rope", "#45494d", rough=0.6),
        "wrap": MAT.fabric("WN_Wrap", "#45494d", 0.7, weave=1400, strength=0.35, sheen=0.3),
        "sleeve": MAT.fabric("WN_Sleeve", "#1c1d1f", 0.8, weave=900, strength=0.3),
        "hook": MAT.powder_coat("WN_Hook", "#2a2c2e", 0.36, 0.3),
        "steel": MAT.metal("WN_Steel", "#c3c6c9", 0.24),
        "bolt": MAT.metal("WN_Bolt", "#8d9194", 0.3),
        "red": MAT.rubber("WN_Red", "#a8181b", 0.5),
        "black": MAT.rubber("WN_Black", "#151617", 0.55),
        "hole": MAT.simple("WN_Hole", (0.01, 0.01, 0.01, 1), 0.8),
    }


def motor(M):
    prof = [(0, 0), (0.054, 0), (0.060, 0.004), (0.060, 0.030), (0.0615, 0.032), (0.0615, 0.040), (0.060, 0.042),
            (0.060, 0.138), (0.058, 0.150), (0.052, 0.160), (0.040, 0.1665), (0.0, 0.170)]
    m = S.obj("WN_Motor", S.lathe_bm(prof, (0, 0, 0), 96), M["housing"])
    m.rotation_euler = (0, R(-90), 0)
    m.location = (X_DL - 0.035, 0, ZA)
    S.sharpen(m, 35)
    parts = [m]
    # through-bolts on the end cap and a brush-cover band
    for k in range(4):
        a = R(45 + 90 * k)
        b = S.obj(f"WN_EndBolt{k}", S.cyl_bm(0.0045, 0.006, (X_MOT + 0.006, 0.040 * math.cos(a), ZA + 0.040 * math.sin(a)),
                                             "X", 6), M["bolt"])
        parts.append(b)
    return parts


def supports(M):
    parts = []
    # left drum support: a rounded plate with feet
    ls = S.obj("WN_LeftSup", S.rbox((0.035, 0.150, 0.168), (X_DL - 0.0175, 0, 0.084), 0.022, 0, 8), M["housing"])
    S.soften(ls, 0.003, 3, 30)
    parts.append(ls)
    # gearbox housing with an end cover
    gb = S.obj("WN_Gearbox", S.rbox((X_GB - X_DR - 0.012, 0.148, 0.168), ((X_DR + X_GB - 0.012) / 2, 0, 0.084), 0.028, 0, 10),
               M["housing"])
    S.soften(gb, 0.004, 3, 30)
    cv = S.obj("WN_GbCover", S.rbox((0.014, 0.138, 0.156), (X_GB - 0.007, 0, 0.084), 0.026, 0, 10), M["satin"])
    S.soften(cv, 0.003, 3, 30)
    parts += [gb, cv]
    for sy in (-1, 1):
        for sz in (-1, 1):
            parts.append(S.obj(f"WN_GbBolt{sy}{sz}", S.cyl_bm(0.005, 0.005, (X_GB + 0.002, sy * 0.054, 0.084 + sz * 0.062),
                                                              "X", 6), M["bolt"]))
    # mounting feet (bolt pads) under both housings
    for x in (X_DL - 0.0175, X_DR + 0.040):
        for sy in (-1, 1):
            f = S.obj(f"WN_Foot{x:.2f}{sy}", S.rbox((0.034, 0.030, 0.010), (x, sy * 0.057, 0.005), 0.004, 2, 4), M["satin"])
            S.soften(f, 0.0015, 2, 30)
            parts.append(f)
    # clutch lever on top of the gearbox
    hub = S.obj("WN_ClutchHub", S.cyl_bm(0.016, 0.010, (X_DR + 0.075, 0.035, 0.173), "Z", 48), M["satin"])
    S.soften(hub, 0.002, 2, 30)
    lev = S.obj("WN_Clutch", S.rbox((0.012, 0.050, 0.010), (X_DR + 0.075, 0.010, 0.181), 0.005, 2, 6), M["red"])
    S.soften(lev, 0.002, 2, 30)
    parts += [hub, lev]
    # tie bars behind the drum
    for z in (0.028, 0.142):
        t = S.obj(f"WN_Tie{z}", S.cyl_bm(0.0085, X_DR - X_DL, ((X_DL + X_DR) / 2, 0.058, z), "X", 32), M["housing"])
        parts.append(t)
    return parts


def drum(M):
    parts = []
    cx, L = (X_DL + X_DR) / 2, X_DR - X_DL
    for x in (X_DL + 0.004, X_DR - 0.004):
        f = S.obj(f"WN_Flange{x:.2f}", S.cyl_bm(0.074, 0.006, (x, 0, ZA), "X", 96), M["drum"])
        S.soften(f, 0.0015, 2, 30)
        parts.append(f)
    parts.append(S.obj("WN_Pack", S.cyl_bm(R_PACK - ROPE_R, L - 0.014, (cx, 0, ZA), "X", 96), M["wrap"]))
    # outer layer: helical wraps, left to right, ending at the front-bottom where the rope leaves
    x0, x1 = X_DL + 0.008 + ROPE_R, X_DR - 0.030
    turns = (x1 - x0) / (2 * ROPE_R + 0.0003)
    n = int(turns * 40)
    pts = []
    for i in range(n + 1):
        t = i / n
        a = t * turns * 2 * math.pi
        a_end = turns * 2 * math.pi
        ph = -math.pi / 2 + (a_end - a)  # ends at the bottom moving toward -Y (underwind)
        pts.append((x0 + t * (x1 - x0), R_PACK * math.cos(ph), ZA + R_PACK * math.sin(ph)))
    wr = SG.plain_tube("WN_Wraps", pts, ROPE_R, M["wrap"], ring=12, step=0.004)
    parts.append(wr)
    return parts, pts[-1], (Vector(pts[-1]) - Vector(pts[-2])).normalized()


def control_pack(M):
    parts = []
    cp = S.obj("WN_CtrlPack", S.rbox((0.330, 0.104, 0.074), (0.012, 0.008, 0.215), 0.030, 0, 10), M["housing"])
    S.soften(cp, 0.004, 3, 30)
    lid = S.obj("WN_CtrlLid", S.rbox((0.290, 0.084, 0.012), (0.012, 0.008, 0.255), 0.026, 2, 10), M["satin"])
    S.soften(lid, 0.003, 3, 30)
    parts += [cp, lid]
    for x in (-0.110, 0.134):     # posts down to the housings
        p = S.obj(f"WN_CtrlPost{x}", S.rbox((0.040, 0.070, 0.016), (x, 0.008, 0.172), 0.008, 2, 6), M["satin"])
        parts.append(p)
    # terminal boots on the motor end, remote socket on the front
    for k, (yy, mat) in enumerate(((-0.022, "red"), (0.022, "black"))):
        b = S.obj(f"WN_Boot{k}", S.cyl_bm(0.011, 0.024, (-0.163, yy, 0.212), "X", 32, r2=0.007), M[mat])
        S.soften(b, 0.002, 2, 30)
        parts.append(b)
    sk = S.obj("WN_Socket", S.cyl_bm(0.012, 0.010, (0.090, -0.047, 0.214), "Y", 40), M["satin"])
    cap = S.obj("WN_SocketCap", S.cyl_bm(0.0105, 0.006, (0.090, -0.054, 0.214), "Y", 40), M["black"])
    S.soften(cap, 0.0015, 2, 30)
    parts += [sk, cap]
    return parts


def fairlead(M):
    parts = []
    W, H, T = 0.300, 0.086, 0.026
    pl = S.obj("WN_Fairlead", S.rbox((W, T, H), (0, 0, H / 2), H * 0.42, 1, 12), M["fair"])
    S.cut(pl, S.rbox((0.170, T * 3, 0.034), (0, 0, H / 2), 0.017, 1, 12), "WN_FairSlot_cut")
    for sx in (-1, 1):
        S.cut(pl, S.cyl_bm(0.0065, T * 3, (sx * 0.127, 0, H / 2), "Y", 32), f"WN_FairHole{sx}_cut")
    S.soften(pl, 0.007, 5, 30)
    parts.append(pl)
    for sx in (-1, 1):
        parts.append(S.obj(f"WN_FairBolt{sx}", S.cyl_bm(0.0062, T * 0.9, (sx * 0.127, 0, H / 2), "Y", 32), M["hole"]))
    return parts, H / 2


def hook(M):
    """Forged hook lying flat, built at the origin: eye at (0, 0), throat opening toward +X."""
    parts = []
    eye = S.obj("WN_HookEye", S.lathe_bm([(0.012, 0.0), (0.022, 0.0), (0.024, 0.008), (0.022, 0.016), (0.012, 0.016),
                                          (0.011, 0.008)], (0, 0, 0), 64, caps=False), M["hook"])
    S.sharpen(eye, 50)
    pts = [(0, -0.020), (0.0, -0.060), (0.004, -0.092), (0.020, -0.118), (0.045, -0.126), (0.068, -0.112),
           (0.078, -0.088), (0.074, -0.066)]
    pts = [(x, y, 0.008) for x, y in pts]
    body = SG.plain_tube("WN_HookBody", pts, 0.0125, M["hook"], ring=24,
                         r_fn=lambda s, L: 1.0 - 0.45 * (s / L) ** 1.4, flat=0.68)
    latch = SG.plain_tube("WN_Latch", [(0.007, -0.046, 0.0125), (0.040, -0.056, 0.0125), (0.067, -0.064, 0.012)], 0.0032,
                          M["steel"], ring=12, smooth=False, flat=0.45)
    parts += [eye, body, latch]
    return parts


def build_model():
    S.clear_product()
    M = mats()
    motor(M)
    supports(M)
    control_pack(M)
    _, p_end, t_end = drum(M)
    fp, fz = fairlead(M)
    S.group("WN_FairGrp", fp, ((X_DL + X_DR) / 2, FAIR_Y, 0))
    # free rope: from the drum through the fairlead slot, down to the floor and round to the hook
    p = Vector(p_end)
    hx, hy = 0.235, -0.365
    rope = [tuple(p), tuple(p + Vector((0.0, -0.030, 0.004))), (p.x - 0.008, FAIR_Y + 0.040, fz - 0.010),
            (p.x - 0.020, FAIR_Y, fz - 0.012), (p.x - 0.022, FAIR_Y - 0.045, fz - 0.016),
            (p.x - 0.005, FAIR_Y - 0.095, ROPE_R + 0.004), (p.x + 0.050, -0.330, ROPE_R),
            (hx - 0.070, hy + 0.004, ROPE_R), (hx - 0.020, hy, ROPE_R + 0.002)]
    SG.braid_rope("WN_Rope", rope, ROPE_R, M["rope"], strands=12)
    sl = [(hx - 0.095, hy + 0.010, ROPE_R), (hx - 0.040, hy + 0.001, ROPE_R + 0.001), (hx - 0.012, hy, ROPE_R + 0.002)]
    SG.plain_tube("WN_Sleeve", sl, ROPE_R * 1.45, M["sleeve"], ring=20, flat=0.85)
    g = S.group("WN_HookGrp", hook(M), (hx, hy, 0), (0, 0, R(90)))
    g.scale = (1.45, 1.45, 1.45)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=20)
    studio.fit_frame(0.76, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
