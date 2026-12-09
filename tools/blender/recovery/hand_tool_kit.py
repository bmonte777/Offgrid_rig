"""Hand-tool kit in textile rolls (Wera core set, mixed brands), flat-lay hero
(item: data/items/recovery/hand-tool-kit.json).

pick.dimensions_mm is null; this is a kit, shown as an overhead-angle flat-lay of the named parts
(catalogue/DESIGN.md, "Kits and assemblies"). Sizes from the item notes where given, otherwise estimates
from maker photos (no WebSearch): Click-Torque C 3 torque wrench 510 mm (item notes); Zyklop Speed 3/8 in
ratchet about 200 mm with six sockets 10-19 mm out of the 8100 SB 6 textile box; Tool-Check PLUS box
about 141 x 98 x 40 mm; Knipex Cobra 250 mm (87 01 250, red dipped handles); Fluke 117 about
167 x 84 x 46 mm in its yellow holster with red and black leads; 8-19 mm combination spanners in an
open textile tool roll about 620 x 300 mm. Every part is scripted: chrome and atramentized steel,
textured plastics, rubber, woven fabric (no outside assets).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/hand_tool_kit.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector, Matrix
import materials as MAT, shapes as S, studio, soft as SF, lights as LT, radio as RD
for _m in (MAT, S, studio, SF, LT, RD):
    importlib.reload(_m)

ITEM = "hand-tool-kit"
WERA_GREEN = "#8dbb25"


def mats():
    chrome = MAT.metal("HT_Chrome", "#d9dbdd", 0.18)
    return {
        "chrome": chrome,
        "satin": MAT.metal("HT_Satin", "#c4c7ca", 0.28),
        "atram": MAT.metal("HT_Atram", "#4b4e53", 0.42),
        "dark": MAT.simple("HT_Hole", "#070707", 0.85),
        "black": MAT.plastic("HT_Black", "#18191b", 0.48, 2600, 0.05),
        "green": MAT.plastic("HT_Green", WERA_GREEN, 0.42, 2600, 0.05),
        "rubber": MAT.rubber("HT_Rubber", "#1c1d1f", 0.8),
        "red_dip": MAT.rubber("HT_RedDip", "#b3191d", 0.55),
        "yellow": MAT.rubber("HT_Yellow", "#f2b705", 0.6),
        "face": MAT.plastic("HT_Face", "#34373b", 0.45, 2600, 0.04),
        "lcd": MAT.simple("HT_Lcd", "#8e9a8c", 0.18, coat=0.6),
        "digit": MAT.simple("HT_Digit", "#16191a", 0.5),
        "white": MAT.simple("HT_White", "#ecece8", 0.45),
        "roll": MAT.fabric("HT_Roll", "#3b3e40", 0.88, weave=5000, strength=0.15),
        "pocket": MAT.fabric("HT_Pocket", "#2c2e30", 0.88, weave=5000, strength=0.15),
        "binding": MAT.fabric("HT_Binding", "#151617", 0.8, weave=6000, strength=0.1),
        "thread": MAT.simple("HT_Thread", "#6f7275", 0.7),
        "lead_red": MAT.rubber("HT_LeadRed", "#b5161c", 0.5),
        "lead_blk": MAT.rubber("HT_LeadBlk", "#141516", 0.5),
        "scale": MAT.simple("HT_Scale", "#202224", 0.35),
    }


# ------------------------------------------------------------------ spanners and roll

def open_end_pts(s, Ro, n=28):
    """C-shaped open end outline (XY) round the origin, mouth toward +Y, jaw width s."""
    half = s / 2
    vt = math.sqrt(max(Ro * Ro - half * half, 1e-8))
    a0 = math.atan2(vt, half)
    pts = []
    for i in range(n + 1):                   # outer arc clockwise from the right tip to the left tip
        a = a0 - i * (math.pi + 2 * a0) / n
        pts.append((Ro * math.cos(a), Ro * math.sin(a)))
    yb = -0.42 * s
    pts += [(-half, vt * 0.98), (-half, yb + half * 0.4)]
    for i in range(1, 8):                    # rounded jaw bottom
        a = math.pi + math.pi * i / 8
        pts.append((half * math.cos(a), yb + half * 0.4 + half * 0.4 * math.sin(a)))
    pts += [(half, yb + half * 0.4), (half, vt * 0.98)]
    return pts


def spanner(name, s, M):
    """Combination spanner along Y: ring end at -Y, open end at +Y, lying flat. Returns a group."""
    s = s / 1000
    L = 0.135 + (s * 1000 - 8) * 0.0095
    t = 0.0045 + s * 0.12
    Ro = s * 1.02 + 0.0045
    Rr = s * 0.80 + 0.0035
    hole = s * 0.58
    parts = []
    yo, yr = L / 2 - Ro, -L / 2 + Rr
    oe = S.obj(f"{name}_Open", S.profile_bm(open_end_pts(s, Ro), t, t / 2, "XY"), M["chrome"])
    oe.location = (0, yo, 0)
    oe.rotation_euler = (0, 0, math.radians(15))
    S.soften(oe, 0.0008, 2, 40)
    parts.append(oe)
    ring = S.obj(f"{name}_Ring", LT.ring_bm([(hole, 0.0), (Rr, 0.0), (Rr, t), (hole, t)], (0, yr, 0), 64),
                 M["chrome"])
    S.soften(ring, 0.0008, 2, 40)
    parts.append(ring)
    w0, w1 = s * 0.62 + 0.004, s * 0.50 + 0.004
    sh = S.obj(f"{name}_Shaft", S.profile_bm([(-w0 / 2, yr + Rr * 0.6), (w0 / 2, yr + Rr * 0.6),
                                              (w1 / 2, yo - Ro * 0.6), (-w1 / 2, yo - Ro * 0.6)],
                                             t * 0.82, t / 2, "XY"), M["satin"])
    S.soften(sh, 0.0012, 2, 40)
    parts.append(sh)
    parts.append(S.text(f"{name}_Size", f"{int(round(s * 1000))}", "arialbd.ttf", 0.0055,
                        (0, (yr + yo) / 2 + 0.01, t * 0.82 + 0.00005), M["atram"], align="CENTER",
                        facing="+Z", valign="CENTER", extrude=0.00004))
    parts[-1].rotation_euler = (0, 0, math.radians(90))
    return S.group(name, parts), L


def roll(M, loc):
    parts = []
    W, D = 0.62, 0.27
    base = SF.pillow("HT_RollBase", (W, D, 0.0035), (0, 0, 0.00175), 0.0015, M["roll"], cuts=30, wr=0.0006,
                     wr_scale=0.06)
    parts.append(base)
    edge = S.tube("HT_RollEdge", SF.rrect_pts(W / 2, D / 2, 0.012, 0.0018, 6), 0.0026, M["binding"],
                  smooth_pts=False, res=2)
    parts.append(edge)
    spn = []
    sizes = (8, 10, 11, 12, 13, 14, 17, 19)
    pitch = 0.070
    for k, s in enumerate(sizes):
        x = -pitch * (len(sizes) - 1) / 2 + k * pitch
        g, L = spanner(f"HT_Sp{s}", s, M)
        g.location = (x, -D / 2 + 0.016 + L / 2, 0.0036)
        spn.append(g)
    parts += spn
    # pocket strip over the ring ends, stitched between the pockets
    ph = 0.075
    pk = SF.pillow("HT_Pocket", (W - 0.02, ph, 0.016), (0, -D / 2 + 0.010 + ph / 2, 0.008), 0.004, M["pocket"],
                   bulge=0.002, cuts=40, wr=0.0008, wr_scale=0.05)
    parts.append(pk)
    yb = -D / 2 + 0.012
    for k in range(len(sizes) + 1):
        x = -pitch * len(sizes) / 2 + k * pitch
        parts += [SF.stitch_line(f"HT_PkSt{k}", [(x, yb, 0.0165), (x, yb + ph - 0.004, 0.0165)], M["thread"])]
    parts.append(SF.stitch_line("HT_PkTop", [(-W / 2 + 0.014, yb + ph - 0.002, 0.0165),
                                             (W / 2 - 0.014, yb + ph - 0.002, 0.0165)], M["thread"]))
    return S.group("HT_Roll", parts, loc)


# ------------------------------------------------------------------ wrenches and sockets

def lathe_x(name, profile, mat, segs=48):
    """Solid of revolution about X: profile (r, x) from one end to the other."""
    bm = S.lathe_bm(profile, (0, 0, 0), segs)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, "Y"))
    return S.obj(name, bm, mat)


def torque_wrench(M, loc, rot_z=0.0):
    parts = []
    R = 0.016
    parts.append(lathe_x("HT_TwGrip", [(0, 0.0), (0.012, 0.0), (0.0155, 0.006), (0.0160, 0.050), (0.0150, 0.120),
                                       (0.0135, 0.135), (0, 0.135)], M["black"]))
    # Kraftform green grip zones
    for i, x in enumerate((0.030, 0.085)):
        parts.append(lathe_x(f"HT_TwGreen{i}", [(0, x), (0.0162, x), (0.0162, x + 0.030), (0, x + 0.030)], M["green"]))
    parts.append(lathe_x("HT_TwLock", [(0, 0.135), (0.0142, 0.135), (0.0142, 0.160), (0.0125, 0.166), (0, 0.166)],
                         M["green"]))
    parts.append(lathe_x("HT_TwTube", [(0, 0.160), (0.0118, 0.160), (0.0118, 0.462), (0.0100, 0.470), (0, 0.470)],
                         M["chrome"]))
    # scale window on top of the tube
    parts.append(S.obj("HT_TwScale", S.rbox((0.050, 0.010, 0.0006), (0.200, 0, 0.0118), 0.002, 2, 4), M["scale"]))
    for k in range(9):
        parts.append(S.obj(f"HT_TwTick{k}", S.box_bm((0.0005, 0.0035 if k % 2 else 0.006, 0.0002),
                                                     (0.180 + k * 0.005, 0.001, 0.0122)), M["white"]))
    parts.append(S.text("HT_TwPrint", "Click-Torque C 3   40-200 Nm", "arialbd.ttf", 0.0050,
                        (0.300, -0.0123, 0.0), M["dark"], align="CENTER", valign="CENTER", extrude=0.00004))
    # ratchet head: neck, round head, reversing lever
    nk = S.obj("HT_TwNeck", S.rbox((0.030, 0.019, 0.014), (0.480, 0, 0), 0.004, 0, 6), M["chrome"])
    S.soften(nk, 0.002, 2, 30)
    parts.append(nk)
    parts.append(S.sharpen(S.obj("HT_TwHead", S.cyl_bm(0.0185, 0.017, (0.500, 0, 0), "Z", 48), M["chrome"])))
    parts[-1].modifiers.new("b", "BEVEL").width = 0.0015
    parts.append(S.obj("HT_TwLever", S.rbox((0.012, 0.007, 0.004), (0.503, 0.004, 0.0095), 0.002, 2, 4), M["satin"]))
    return S.group("HT_Torque", parts, (loc[0], loc[1], R), (0, 0, rot_z))


def ratchet(M, loc, rot_z=0.0):
    parts = []
    R = 0.0125
    parts.append(lathe_x("HT_RtGrip", [(0, 0.0), (0.009, 0.0), (0.0122, 0.006), (0.0125, 0.060), (0.0115, 0.110),
                                       (0.0085, 0.125), (0, 0.125)], M["black"]))
    parts.append(lathe_x("HT_RtGreen", [(0, 0.022), (0.0128, 0.022), (0.0128, 0.072), (0, 0.072)], M["green"]))
    parts.append(lathe_x("HT_RtShank", [(0, 0.120), (0.0075, 0.120), (0.0075, 0.165), (0, 0.165)], M["chrome"]))
    sp = S.obj("HT_RtSpin", RD.knurl_bm(0.011, 0.012, (0, 0, 0), "X", 30, 0.0006), M["black"])
    sp.location = (0.160, 0, 0)
    parts.append(sp)
    nk = S.obj("HT_RtNeck", S.rbox((0.024, 0.016, 0.012), (0.176, 0, 0), 0.004, 0, 6), M["chrome"])
    S.soften(nk, 0.002, 2, 30)
    parts.append(nk)
    parts.append(S.sharpen(S.obj("HT_RtHead", S.cyl_bm(0.0175, 0.0135, (0.192, 0, 0), "Z", 48), M["chrome"])))
    parts[-1].modifiers.new("b", "BEVEL").width = 0.0012
    parts.append(S.obj("HT_RtLever", S.cyl_bm(0.006, 0.003, (0.194, 0, 0.0075), "Z", 24), M["satin"]))
    parts.append(S.text("HT_RtLogo", "Wera", "arialbd.ttf", 0.0075, (0.050, 0, R + 0.0003), M["white"],
                        align="CENTER", facing="+Z", valign="CENTER"))
    return S.group("HT_Ratchet", parts, (loc[0], loc[1], R), (0, 0, rot_z))


def socket(name, s, M, loc):
    s = s / 1000
    ro = s * 0.68 + 0.0028
    h = 0.028
    bm = S.lathe_bm([(0, 0), (ro * 0.92, 0), (ro, 0.0015), (ro, h * 0.55), (ro * 0.93, h * 0.62),
                     (ro * 0.93, h - 0.0015), (ro * 0.88, h), (0, h)], (0, 0, 0), 64)
    ob = S.sharpen(S.obj(name, bm, M["chrome"]), 25)
    hx = S.hex_bm(s / math.sqrt(3) * 1.0, 0.020, (0, 0, h))
    S.cut(ob, hx, f"{name}_Hex")
    ob.location = loc
    lab = S.text(f"{name}_Lab", f"{int(round(s * 1000))}", "arialbd.ttf", 0.0042, (0, -ro - 0.0001, h * 0.30),
                 M["atram"], align="CENTER", valign="CENTER", extrude=0.00004)
    lab.parent = ob
    return [ob]


def tool_check(M, loc, rot_z=0.0):
    parts = []
    W, D, H = 0.141, 0.098, 0.040
    b = S.obj("HT_TcBox", S.rbox((W, D, H * 0.55), (0, 0, H * 0.275), 0.010, 2, 8), M["black"])
    S.soften(b, 0.003, 3, 30)
    parts.append(b)
    lid = S.obj("HT_TcLid", S.rbox((W, D, H * 0.44), (0, 0, H * 0.78), 0.010, 2, 8), M["black"])
    S.soften(lid, 0.004, 3, 30)
    parts.append(lid)
    parts.append(S.obj("HT_TcSeam", S.rbox((W + 0.001, D + 0.001, 0.0015), (0, 0, H * 0.555), 0.010, 2, 6),
                       M["dark"]))
    # green latch band across the front and the label on the lid
    parts.append(S.obj("HT_TcLatch", S.rbox((0.040, 0.006, 0.022), (0, -D / 2 - 0.001, H * 0.58), 0.003, 1, 6),
                       M["green"]))
    parts.append(S.plate("HT_TcLabel", 0.090, 0.034, (0, 0.006, H + 0.0001), M["green"], facing="+Z", r=0.004))
    parts.append(S.text("HT_TcWera", "Wera", "arialbd.ttf", 0.016, (-0.040, 0.004, H + 0.0004), M["black"],
                        align="LEFT", facing="+Z", valign="CENTER"))
    parts.append(S.text("HT_TcName", "Tool-Check PLUS", "arialbd.ttf", 0.0058, (0.010, 0.006, H + 0.0004),
                        M["black"], align="LEFT", facing="+Z", valign="CENTER"))
    return S.group("HT_ToolCheck", parts, loc, (0, 0, rot_z))


def cobra(M, loc, rot_z=0.0):
    """Knipex Cobra 250 closed, lying flat; head toward +X."""
    parts = []
    T = 0.0105
    upper = S.smooth_outline([(0.135, 0.004), (0.192, 0.000), (0.200, 0.010), (0.247, 0.028), (0.243, 0.038),
                              (0.200, 0.026), (0.180, 0.024), (0.135, 0.016)], 2)
    u = S.obj("HT_CbUpper", S.profile_bm(upper, T * 0.5, T * 0.75, "XY"), M["atram"])
    S.soften(u, 0.0008, 2, 40)
    parts.append(u)
    lower = S.smooth_outline([(0.135, -0.016), (0.180, -0.020), (0.205, -0.018), (0.248, 0.006), (0.241, 0.015),
                              (0.205, 0.000), (0.180, 0.002), (0.135, -0.004)], 2)
    lo = S.obj("HT_CbLower", S.profile_bm(lower, T * 0.5, T * 0.25, "XY"), M["atram"])
    S.soften(lo, 0.0008, 2, 40)
    parts.append(lo)
    # jaw teeth: small ridges along both jaw faces
    for k in range(6):
        f = k / 5
        for nm, a, b, z in (("U", (0.207, 0.024), (0.242, 0.036), T * 0.75),
                            ("L", (0.208, 0.002), (0.243, 0.013), T * 0.25)):
            x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            parts.append(S.obj(f"HT_CbT{nm}{k}", S.box_bm((0.0015, 0.0035, T * 0.48), (x, y - 0.002 if nm == "U" else y + 0.002, z)),
                               M["satin"]))
    # push button and the slotted channel of the joint
    parts.append(S.obj("HT_CbBtn", S.cyl_bm(0.0065, 0.004, (0.178, 0.006, T + 0.001), "Z", 32), M["satin"]))
    for k in range(5):
        parts.append(S.obj(f"HT_CbSlot{k}", S.box_bm((0.0016, 0.012, 0.0004), (0.150 + k * 0.004, 0.006, T + 0.0001)),
                           M["dark"]))
    # red dipped handles
    for nm, pts in (("A", [(0.140, 0.010, T * 0.75), (0.090, 0.014, T * 0.6), (0.004, 0.020, T * 0.55)]),
                    ("B", [(0.140, -0.010, T * 0.25), (0.090, -0.014, T * 0.45), (0.004, -0.022, T * 0.5)])):
        h = S.tube(f"HT_CbH{nm}", pts, 0.0072, M["red_dip"], res=16)
        h.scale = (1, 1, 0.75)
        parts.append(h)
    parts.append(S.text("HT_CbLogo", "KNIPEX", "arialbd.ttf", 0.0058, (0.075, 0.016, T + 0.0006), M["dark"],
                        align="CENTER", facing="+Z", valign="CENTER", extrude=0.00004))
    return S.group("HT_Cobra", parts, loc, (0, 0, rot_z))


def fluke(M, loc, rot_z=0.0):
    """Fluke 117 face up, in its yellow holster; display toward +Y."""
    parts = []
    W, D, H = 0.084, 0.167, 0.046
    hol = SF.pillow("HT_FkHolster", (W, D, H), (0, 0, H / 2), 0.010, M["yellow"], bulge_sides=0.0015, cuts=30)
    parts.append(hol)
    face = S.obj("HT_FkFace", S.rbox((W - 0.014, D - 0.018, 0.004), (0, 0, H - 0.0005), 0.008, 2, 6), M["face"])
    S.soften(face, 0.0015, 2, 30)
    parts.append(face)
    zt = H + 0.0016
    parts.append(S.obj("HT_FkLcd", S.rbox((0.056, 0.036, 0.0008), (0, 0.044, zt), 0.003, 2, 4), M["lcd"]))
    parts.append(S.text("HT_FkDigits", "0.000", "consolab.ttf", 0.017, (0.004, 0.042, zt + 0.0005), M["digit"],
                        align="CENTER", facing="+Z", valign="CENTER", extrude=0.00003))
    parts.append(S.text("HT_FkUnit", "V AC", "arialbd.ttf", 0.0042, (0.020, 0.032, zt + 0.0005), M["digit"],
                        align="CENTER", facing="+Z", valign="CENTER", extrude=0.00003))
    parts.append(S.text("HT_FkName", "FLUKE  117", "arialbd.ttf", 0.0062, (0, 0.071, zt - 0.0006), M["white"],
                        align="CENTER", facing="+Z", valign="CENTER", extrude=0.00003))
    for k in range(4):
        b = S.obj(f"HT_FkBtn{k}", S.rbox((0.012, 0.006, 0.0025), (-0.0225 + k * 0.015, 0.018, zt), 0.002, 2, 4),
                  M["yellow"] if k == 0 else M["black"])
        parts.append(b)
    dial = S.sharpen(S.obj("HT_FkDial", S.cyl_bm(0.0215, 0.006, (0, -0.016, zt + 0.002), "Z", 64), M["black"]))
    dial.modifiers.new("b", "BEVEL").width = 0.0015
    parts.append(dial)
    bar = S.obj("HT_FkPointer", S.rbox((0.008, 0.036, 0.006), (0, -0.016, zt + 0.007), 0.003, 2, 6), M["black"])
    bar.rotation_euler = (0, 0, math.radians(-30))
    S.soften(bar, 0.0015, 2, 30)
    parts.append(bar)
    for k, lab in enumerate(("OFF", "V~", "V", "mV", "\u03a9", "A")):
        a = math.radians(150 - k * 34)
        parts.append(S.text(f"HT_FkLab{k}", lab, "arialbd.ttf", 0.0034,
                            (0.028 * math.cos(a), -0.016 + 0.028 * math.sin(a), zt - 0.0006), M["white"],
                            align="CENTER", facing="+Z", valign="CENTER", extrude=0.00003))
    # input jacks along the bottom of the face, leads plugged into COM and V
    jacks = [(-0.022, M["dark"]), (0.0, M["dark"]), (0.022, M["dark"])]
    for k, (x, mt) in enumerate(jacks):
        parts.append(S.obj(f"HT_FkJack{k}", LT.ring_bm([(0.0035, 0.0), (0.0055, 0.0), (0.0055, 0.002),
                                                        (0.0035, 0.002)], (x, -0.064, zt - 0.0008), 32),
                           M["lead_red"] if k == 2 else M["black"]))
    for nm, x, mt, pts in (("Blk", 0.0, M["lead_blk"],
                            [(0.0, -0.064, zt + 0.012), (0.004, -0.085, 0.030), (0.035, -0.105, 0.006),
                             (0.080, -0.095, 0.004), (0.095, -0.040, 0.004), (0.080, 0.010, 0.004),
                             (0.095, 0.060, 0.004), (0.105, 0.090, 0.004)]),
                           ("Red", 0.022, M["lead_red"],
                            [(0.022, -0.064, zt + 0.012), (0.026, -0.082, 0.032), (0.055, -0.098, 0.006),
                             (0.105, -0.085, 0.003), (0.120, -0.030, 0.003), (0.112, 0.020, 0.003),
                             (0.128, 0.065, 0.003), (0.140, 0.095, 0.003)])):
        parts.append(S.obj(f"HT_FkPlug{nm}", S.cyl_bm(0.0045, 0.014, (x, -0.064, zt + 0.006), "Z", 24), mt))
        parts.append(S.tube(f"HT_FkLead{nm}", pts, 0.0019, mt, res=24))
        # probe at the end of the lead, pointing on along the lead
        end, prev = Vector(pts[-1]), Vector(pts[-2])
        d = (end - prev).normalized()
        d.z = 0
        d.normalize()
        p0 = end + d * 0.003
        pb = S.tube(f"HT_FkProbe{nm}", [tuple(p0), tuple(p0 + d * 0.095)], 0.0048, mt, smooth_pts=False, res=2)
        pb.location.z = 0.0048 - p0.z
        parts.append(pb)
        g0 = p0 + d * 0.060
        guard = S.obj(f"HT_FkGuard{nm}", S.cyl_bm(0.0075, 0.004, (0, 0, 0), "Y", 24), mt)
        guard.location = (g0.x, g0.y, 0.0075)
        guard.rotation_euler = (0, 0, math.atan2(d.y, d.x) - math.pi / 2)
        parts.append(guard)
        t0 = p0 + d * 0.095
        tip = S.tube(f"HT_FkTip{nm}", [(t0.x, t0.y, 0.0048), (t0.x + d.x * 0.018, t0.y + d.y * 0.018, 0.0048)],
                     0.0011, M["chrome"], smooth_pts=False, res=2)
        parts.append(tip)
    return S.group("HT_Fluke", parts, loc, (0, 0, rot_z))


def build_model():
    S.clear_product()
    M = mats()
    roll(M, (0.0, 0.155, 0.0))
    torque_wrench(M, (-0.300, -0.030), 0.0)
    tool_check(M, (-0.255, -0.150, 0.0), math.radians(4))
    ratchet(M, (-0.165, -0.100), math.radians(-2))
    for k, s in enumerate((10, 12, 13, 14, 17, 19)):
        socket(f"HT_Sk{s}", s, M, (-0.150 + k * 0.032, -0.170, 0.0))
    cobra(M, (0.045, -0.255, 0.0), math.radians(62))
    fluke(M, (0.255, -0.150, 0.0), math.radians(-6))
    return S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.9)
    size = build_model()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.84, 0.86)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
