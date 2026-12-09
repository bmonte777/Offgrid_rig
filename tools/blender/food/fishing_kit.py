"""Fishing kit, flat-lay hero (item: data/items/food/fishing-kit.json).

Kit shown as an overhead-angle flat-lay (catalogue/DESIGN.md, "Kits and assemblies") of what the
pick lists: a telescopic travel rod, collapsed, with a small spinning reel on its reel seat, and an
open clear tackle box (spoons, a spinner, soft-plastic grubs, a float, split shot, sinkers,
swivels and a hook packet). Generic, unbranded. Sizes are estimates (no WebSearch): rod about
470 mm collapsed (about 2.1 m extended), reel 1000-2000 size (about 105 x 75 x 95 mm), tackle box
160 x 100 x 30 mm. No outside assets: scripted with tools/blender/shapes.py, parts.py and soft.py;
nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/fishing_kit.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, parts as P
for _m in (MAT, S, studio, SF, P):
    importlib.reload(_m)

ITEM = "fishing-kit"
R = math.radians


def mats():
    return {
        "blank": MAT.simple("FK_Blank", "#1d2a24", 0.25, 0.0, 0.8),
        "eva": MAT.fabric("FK_EVA", "#1b1c1d", 0.9, weave=6000, strength=0.15, sheen=0.1),
        "seat": MAT.plastic("FK_Seat", "#202224", 0.4, 2600, 0.04),
        "gold": MAT.metal("FK_Gold", "#b99a55", 0.3),
        "guide": MAT.metal("FK_Guide", "#a9adb1", 0.25),
        "ceramic": MAT.simple("FK_Ceramic", "#3a3b3d", 0.2),
        "reel": MAT.metal("FK_Reel", "#3b3e43", 0.38),
        "reel_acc": MAT.metal("FK_ReelAcc", "#c7cacd", 0.22),
        "spool": MAT.metal("FK_Spool", "#b8bcc0", 0.3),
        "line": MAT.threaded("FK_Line", "#d9d4b8", 0.4, 0.0004, "X"),
        "knob": MAT.rubber("FK_Knob", "#1a1a1b", 0.6),
        "box": P.tinted_plastic("FK_Box", "#e9eef0", 0.15, 0.8),
        "spoon": MAT.metal("FK_Spoon", "#d1d4d6", 0.18),
        "spoon_g": MAT.metal("FK_SpoonG", "#c9a24f", 0.22),
        "red": MAT.plastic("FK_Red", "#c4211f", 0.35, 2600, 0.02),
        "white": MAT.plastic("FK_White", "#f1f0eb", 0.35, 2600, 0.02),
        "grub_g": P.tinted_plastic("FK_GrubG", "#6fa83a", 0.35, 0.35),
        "grub_o": P.tinted_plastic("FK_GrubO", "#e07a1f", 0.35, 0.35),
        "lead": MAT.metal("FK_Lead", "#6b6e72", 0.55),
        "hook": MAT.metal("FK_Hook", "#2a2b2d", 0.3),
        "card": SF.gloss_print("FK_Card", "#2c5aa0", 0.35, 0.2),
        "film": SF.film("FK_Film", "#eef1f2", 0.1),
        "ink": MAT.simple("FK_Ink", "#f4f4f0", 0.5),
    }


def rod(M):
    """Collapsed telescopic rod along +X (butt at x=0), lying on the floor."""
    parts = []
    def seg(nm, r0, r1, x0, x1, mat, segs=40):
        o = S.obj(nm, S.cyl_bm(r0, x1 - x0, ((x0 + x1) / 2, 0, 0), "X", segs, r2=r1), mat)
        S.sharpen(o, 40)
        parts.append(o)
        return o
    seg("RD_ButtCap", 0.0125, 0.0130, 0.000, 0.012, M["seat"])
    seg("RD_RearGrip", 0.0135, 0.0125, 0.012, 0.150, M["eva"])
    seg("RD_Seat", 0.0105, 0.0105, 0.150, 0.235, M["seat"])
    seg("RD_SeatNut", 0.0122, 0.0122, 0.150, 0.172, M["gold"], 32)
    seg("RD_Hood", 0.0115, 0.0110, 0.222, 0.240, M["gold"], 32)
    seg("RD_ForeGrip", 0.0115, 0.0105, 0.240, 0.285, M["eva"])
    seg("RD_Blank", 0.0105, 0.0088, 0.285, 0.455, M["blank"])
    seg("RD_Ferrule", 0.0092, 0.0092, 0.448, 0.456, M["gold"], 32)
    seg("RD_TipCap", 0.0085, 0.0070, 0.455, 0.472, M["seat"], 32)
    # folded guides stacked at the top of the collapsed sections
    for i, (x, rr) in enumerate(((0.300, 0.012), (0.330, 0.010), (0.360, 0.008), (0.392, 0.0065), (0.420, 0.0055))):
        ft = S.obj(f"RD_GFoot{i}", S.rbox((0.010, 0.003, 0.0025), (x, 0, 0.0095), 0.001, 0, 2), M["guide"])
        ring = S.obj(f"RD_GRing{i}", P.ring_bm(rr * 0.55, rr * 0.38, 0.0018, (0, 0, 0), 32), M["guide"])
        ring.rotation_euler = (0, R(90), 0)
        ring.location = (x + 0.004, 0, 0.0095 + rr * 0.55)
        ins = S.obj(f"RD_GIns{i}", P.ring_bm(rr * 0.40, rr * 0.30, 0.0016, (0, 0, 0), 32), M["ceramic"])
        ins.rotation_euler = (0, R(90), 0)
        ins.location = ring.location
        parts += [ft, ring, ins]
    return parts


def reel(M, x0):
    """Small spinning reel on the seat at x0, lying on its side: foot and stem out along -Y, body,
    rotor, spool of line facing the tip (+X), bail arm and a crank handle."""
    parts = []
    yb, zc = -0.062, 0.0125
    foot = S.obj("RL_Foot", S.rbox((0.050, 0.003, 0.010), (x0, -0.0115, 0.0), 0.002, 1, 3), M["reel"])
    stem = S.loft_bm([S.superellipse(x0, 0.0, 0.006, 0.004, 24, 0.7, "XZ", y) for y in (-0.012, -0.045)])
    for v in stem.verts:
        v.co.z += zc * ((-v.co.y - 0.012) / 0.033)
    st = S.obj("RL_Stem", stem, M["reel"])
    body = S.obj("RL_Body", S.lathe_bm([(0, -0.024), (0.016, -0.024), (0.024, -0.012), (0.026, 0.004), (0.020, 0.014),
                                         (0, 0.016)], (0, 0, 0), 48), M["reel"])
    body.rotation_euler = (0, R(90), 0)
    body.location = (x0 - 0.010, yb, zc)
    rotor = S.obj("RL_Rotor", S.lathe_bm([(0, 0), (0.020, 0), (0.024, 0.006), (0.0245, 0.018), (0.012, 0.022), (0, 0.022)],
                                          (0, 0, 0), 48), M["reel"])
    rotor.rotation_euler = (0, R(90), 0)
    rotor.location = (x0 + 0.004, yb, zc)
    spool = S.obj("RL_Spool", S.lathe_bm([(0, 0), (0.019, 0), (0.019, 0.002), (0.0165, 0.004), (0.0165, 0.020),
                                           (0.0205, 0.022), (0.0205, 0.025), (0, 0.025)], (0, 0, 0), 64), M["spool"])
    spool.rotation_euler = (0, R(90), 0)
    spool.location = (x0 + 0.024, yb, zc)
    line = S.obj("RL_Line", S.cyl_bm(0.0178, 0.015, (x0 + 0.036, yb, zc), "X", 64), M["line"])
    knobc = S.obj("RL_DragKnob", S.cyl_bm(0.010, 0.010, (x0 + 0.054, yb, zc), "X", 24), M["knob"])
    S.soften(knobc, 0.001, 2, 30)
    # bail arm: wire arc from one rotor arm over the spool to the other, flipped closed
    pts = []
    for i in range(17):
        a = R(-100 + 200 * i / 16)
        pts.append((x0 + 0.030 + 0.006 * math.sin(R(180 * i / 16)), yb + 0.026 * math.sin(a), zc + 0.026 * math.cos(a)))
    bail = S.tube("RL_Bail", pts, 0.0012, M["reel_acc"], res=8, bevel_res=3)
    # crank handle on the +Z side (towards the camera) is on the floor side here: put it on top
    arm = S.obj("RL_Crank", S.rbox((0.006, 0.004, 0.050), (x0 - 0.016, yb, zc + 0.045), 0.0015, 1, 3), M["reel_acc"])
    knob = S.obj("RL_Knob", S.cyl_bm(0.0055, 0.016, (x0 - 0.016, yb - 0.010, zc + 0.068), "Y", 24), M["knob"])
    S.soften(knob, 0.0015, 2, 30)
    cap = S.obj("RL_HCap", S.cyl_bm(0.008, 0.006, (x0 - 0.016, yb, zc + 0.020), "Z", 24), M["reel_acc"])
    for o in (body, rotor, spool, line):
        S.sharpen(o, 40)
    parts += [foot, st, body, rotor, spool, line, knobc, bail, arm, knob, cap]
    return parts


def spoon(name, M, mat, loc, rot_z, L=0.040):
    """Spoon lure lying flat along X: a flattened ellipsoid blade, split ring at +X and a treble-ish
    hook at -X."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=12, radius=1.0)
    for v in bm.verts:
        v.co.x *= L / 2
        v.co.y *= L * 0.17 * (1 - 0.25 * v.co.x / (L / 2))
        v.co.z = v.co.z * 0.0012 + 0.0014 + 0.0012 * (v.co.x / (L / 2)) ** 2
    b = S.obj(f"{name}_B", bm, mat)
    ring = S.obj(f"{name}_R", P.ring_bm(0.0030, 0.0022, 0.0007, (L * 0.56, 0, 0.0004), 24), M["guide"])
    hk = S.tube(f"{name}_Hk", [(-L * 0.50, 0, 0.0012), (-L * 0.72, 0, 0.0012), (-L * 0.80, 0.004, 0.0012),
                               (-L * 0.74, 0.0065, 0.0012)], 0.0006, M["hook"], res=6, bevel_res=2)
    return S.group(name, [b, ring, hk], loc, (0, 0, rot_z))


def grub(name, mat, loc, rot_z, L=0.050):
    pts = [(L * t, 0.006 * math.sin(t * 7), 0.004) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
    t = S.tube(name, pts, 0.0035, mat, res=8, bevel_res=4)
    t.data.bevel_factor_start = 0.0
    tail = S.obj(name + "_Tail", S.rbox((0.014, 0.008, 0.0012), (L + 0.006, 0.004, 0.003), 0.003, 2, 4), mat)
    return S.group(name + "_G", [t, tail], loc, (0, 0, rot_z))


def tackle_box(M, loc, rot_z):
    box, cells, (cw, cd) = P.organiser("TB", (0.160, 0.100, 0.030), 4, 2, (0, 0, 0), M["box"])
    kids = [box]
    fl = 0.0021
    c = cells
    kids.append(spoon("SP1", M, M["spoon"], (c[0][0] - 0.006, c[0][1] - 0.002, fl), R(264), L=0.036))
    kids.append(spoon("SP2", M, M["spoon_g"], (c[0][0] + 0.009, c[0][1], fl), R(96), L=0.030))
    kids.append(grub("GR1", M["grub_g"], (c[5][0] - 0.016, c[5][1] - 0.010, fl), R(20), L=0.030))
    kids.append(grub("GR2", M["grub_o"], (c[5][0] - 0.014, c[5][1] + 0.006, fl), R(-10), L=0.030))
    # float: red/white sphere
    fl_b = S.obj("FL_Bot", S.lathe_bm([(0, 0), (0.008, 0.002), (0.011, 0.010), (0, 0.010)], (0, 0, 0), 32), M["white"])
    fl_t = S.obj("FL_Top", S.lathe_bm([(0, 0.010), (0.011, 0.010), (0.008, 0.018), (0, 0.020)], (0, 0, 0), 32), M["red"])
    fl_s = S.obj("FL_Stem", S.cyl_bm(0.0012, 0.040, (0, 0, 0.010), "Z", 12), M["red"])
    g = S.group("FLT", [fl_b, fl_t, fl_s], (0, 0, 0), (0, R(90), 0))
    kids.append(S.group("FLT_R", [g], (c[6][0], c[6][1], fl + 0.0105), (0, 0, R(90))))
    # split shot and sinkers
    import random
    rnd = random.Random(5)
    for i in range(9):
        x, y = c[1][0] + rnd.uniform(-0.012, 0.012), c[1][1] + rnd.uniform(-0.016, 0.016)
        rr = rnd.uniform(0.0022, 0.0032)
        kids.append(S.obj(f"SS{i}", S.lathe_bm([(0, -rr), (rr * 0.7, -rr * 0.7), (rr, 0), (rr * 0.7, rr * 0.7), (0, rr)],
                                               (x, y, fl + rr), 16), M["lead"]))
    for i in range(3):
        kids.append(S.obj(f"SK{i}", S.lathe_bm([(0, 0), (0.0045, 0.003), (0.005, 0.007), (0.002, 0.014), (0, 0.015)],
                                               (0, 0, 0), 24), M["lead"]))
        kids[-1].rotation_euler = (0, R(90), R(10 * i))
        kids[-1].location = (c[2][0] - 0.008, c[2][1] - 0.012 + i * 0.012, fl + 0.005)
    for i in range(5):     # swivels: two rings and a barrel
        x, y = c[3][0] - 0.010 + (i % 3) * 0.009, c[3][1] - 0.012 + (i // 3) * 0.020
        kids.append(S.obj(f"SW{i}a", P.ring_bm(0.0022, 0.0015, 0.0007, (x - 0.004, y, fl), 16), M["guide"]))
        kids.append(S.obj(f"SW{i}b", S.cyl_bm(0.0016, 0.0050, (x, y, fl + 0.0016), "X", 12), M["spoon_g"]))
        kids.append(S.obj(f"SW{i}c", P.ring_bm(0.0022, 0.0015, 0.0007, (x + 0.004, y, fl), 16), M["guide"]))
    # hook packet
    card = S.obj("HK_Card", S.rbox((0.030, 0.045, 0.0008), (c[4][0], c[4][1], fl + 0.0004), 0.002, 2, 3), M["card"])
    kids.append(card)
    kids.append(SF.ttext("HK_T", "HOOKS  #8", 0.0040, (c[4][0], c[4][1] + 0.015, fl + 0.0010), M["ink"]))
    for i in range(4):
        kids.append(S.tube(f"HK{i}", [(c[4][0] - 0.008 + i * 0.005, c[4][1] + 0.008, fl + 0.0012),
                                      (c[4][0] - 0.008 + i * 0.005, c[4][1] - 0.010, fl + 0.0012),
                                      (c[4][0] - 0.005 + i * 0.005, c[4][1] - 0.014, fl + 0.0012),
                                      (c[4][0] - 0.003 + i * 0.005, c[4][1] - 0.010, fl + 0.0012)],
                           0.0005, M["hook"], res=6, bevel_res=2))
    # spinner in the last cell
    kids.append(spoon("SPN", M, M["spoon_g"], (c[7][0], c[7][1], fl), R(90), L=0.024))
    S.group("TB_All", kids, loc, (0, 0, rot_z))


def build_model():
    S.clear_product()
    M = mats()
    parts = rod(M) + reel(M, 0.195)
    S.group("ROD", parts, (-0.230, 0.075, 0.0135), (0, 0, R(-8)))
    tackle_box(M, (0.090, -0.110, 0), R(8))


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
