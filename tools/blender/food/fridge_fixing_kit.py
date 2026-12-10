"""Dometic CFX Fixing Kit 9108300002, hero model (item: data/items/food/fridge-fixing-kit.json).

From the item: 4 x 1.5 m straps with buckles, 4 low-profile anchor points and hardware, about 0.8 kg.
Shape from maker photos, laid out as a kit flat-lay (45 degree elevation, as for other kits): four round
anchor points, each a grey moulded base ring with four screw holes round a recessed stainless pan that
holds a fold-down D-ring; three straps rolled tight and stood on edge, the fourth laid out with its
stainless cam buckle; and the fixing hardware (bolts, nylon-insert nuts and washers) in a row. Anchor
and buckle sizes and the hardware count shown are estimates; no logos.

Built from scripted geometry (softgoods.py webbing and rolls, parts.py hardware, shapes.py,
materials.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/fridge_fixing_kit.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, parts as PT
for _m in (MAT, S, studio, SG, PT):
    importlib.reload(_m)

ITEM = "fridge-fixing-kit"
R = math.radians
WEB_W, WEB_T = 0.025, 0.0018


def mats():
    return {
        "base": MAT.plastic("FK_Base", "#5d6064", 0.5, 2200, 0.06),
        "ss": MAT.metal("FK_SS", "#c3c6c9", 0.22),
        "hole": MAT.simple("FK_Hole", "#070707", 0.9),
        "web": SG.webbing_mat("FK_Web", "#0f1011", rough=0.92, spec=0.12),
        "zinc": MAT.metal("FK_Zinc", "#a9adb0", 0.3),
        "thread": MAT.threaded("FK_Thread", "#a9adb0", 0.32, 0.001, "X"),
        "nylon": MAT.simple("FK_Nylon", "#e6e2d6", 0.45),
        "print": MAT.simple("FK_Print", "#d6d8da", 0.5),
    }


def anchor(prefix, loc, rot_z, M):
    x, y = loc
    base = S.obj(f"{prefix}_Base", S.lathe_bm([(0.024, 0.0075), (0.026, 0.012), (0.031, 0.0135), (0.0365, 0.010), (0.038, 0.004),
                                                (0.037, 0.0), (0.024, 0.0)], (x, y, 0), 72, caps=False), M["base"])
    S.sharpen(base, 50)
    S.obj(f"{prefix}_Bottom", S.cyl_bm(0.025, 0.001, (x, y, 0.0005), "Z", 48), M["base"])
    pan = S.obj(f"{prefix}_Pan", S.lathe_bm([(0, 0.0045), (0.019, 0.0045), (0.0225, 0.007), (0.0245, 0.0085), (0.0245, 0.0075),
                                              (0.0215, 0.0058), (0.019, 0.0052), (0, 0.0052)], (x, y, 0), 72), M["ss"])
    S.sharpen(pan, 50)
    for k in range(4):
        a = R(45 + 90 * k + rot_z)
        S.obj(f"{prefix}_Screw{k}", S.cyl_bm(0.0028, 0.0004, (x + 0.031 * math.cos(a), y + 0.031 * math.sin(a), 0.0133), "Z", 20),
              M["hole"])
    # hinge bar and a D-ring folded flat into the pan
    c, s_ = math.cos(R(rot_z)), math.sin(R(rot_z))

    def P(u, v, z):
        return Vector((x + u * c - v * s_, y + u * s_ + v * c, z))

    S.tube(f"{prefix}_Hinge", [P(-0.011, -0.010, 0.0072), P(0.011, -0.010, 0.0072)], 0.0022, M["ss"], smooth_pts=False)
    d = [P(-0.010, -0.010, 0.0074), P(-0.012, 0.000, 0.0076), P(-0.008, 0.011, 0.0078), P(0.0, 0.0135, 0.0078),
         P(0.008, 0.011, 0.0078), P(0.012, 0.000, 0.0076), P(0.010, -0.010, 0.0074)]
    S.tube(f"{prefix}_DRing", d, 0.0021, M["ss"])


def cam_buckle(prefix, loc, rot_z, M):
    g = []
    frame = S.obj(f"{prefix}_Frame", S.rbox((0.040, 0.034, 0.003), (0, 0, 0.0015), 0.004, 2, 6), M["ss"])
    S.cut(frame, S.rbox((0.022, 0.028, 0.01), (0.002, 0, 0.0015), 0.002, 2, 4), f"{prefix}_Win")
    g.append(frame)
    for s in (-1, 1):
        g.append(S.obj(f"{prefix}_Side{s}", S.rbox((0.034, 0.003, 0.012), (0.002, s * 0.0155, 0.006), 0.0012, 1, 4), M["ss"]))
    lever = S.obj(f"{prefix}_Lever", S.rbox((0.030, 0.030, 0.003), (0.006, 0, 0.0125), 0.006, 2, 6), M["ss"])
    S.soften(lever, 0.0006, 2, 30)
    g.append(lever)
    for k in range(5):
        g.append(S.obj(f"{prefix}_Tooth{k}", S.box_bm((0.0016, 0.026, 0.0016), (-0.008 + k * 0.0025, 0, 0.0108)), M["ss"]))
    g.append(S.obj(f"{prefix}_Pin", S.cyl_bm(0.0022, 0.034, (-0.010, 0, 0.0085), "Y", 20), M["ss"]))
    return S.group(prefix, g, (loc[0], loc[1], 0.0), (0, 0, R(rot_z)))


def straps(M):
    for k, (cx, cy) in enumerate(((-0.215, 0.085), (-0.150, 0.110), (-0.180, 0.020))):
        SG.webbing_roll(f"FK_Roll{k}", (cx, cy), 0.008, WEB_W, WEB_T, 1.3, M["web"], a0=R(40 * k), gap=0.35)
    # the fourth strap laid out with its buckle, a short loose coil at the far end
    pts = [(-0.230, -0.110, 0.001), (-0.150, -0.105, 0.001), (-0.060, -0.085, 0.001), (0.040, -0.075, 0.001),
           (0.120, -0.090, 0.001), (0.150, -0.120, 0.001), (0.130, -0.150, 0.001), (0.080, -0.150, 0.001)]
    pts = [Vector((x, y, WEB_T / 2 + 0.0003)) for x, y, _ in pts]
    SG.webbing("FK_Strap", pts, WEB_W, WEB_T, M["web"], side=None, step=0.003)
    cam_buckle("FK_Buckle", (-0.250, -0.111), 183, M)


def hardware(M):
    for k in range(4):
        PT.bolt(f"FK_Bolt{k}", 0.006, 0.030, (0.075 + k * 0.024, -0.005, 0.0), M["zinc"], M["thread"], rot=(0, 0, R(-90)))
    for k in range(4):
        PT.nut(f"FK_Nut{k}", 0.010, 0.007, (0.080 + k * 0.022, -0.050, 0.0), M["zinc"], M["hole"])
    for k in range(4):
        PT.washer(f"FK_Washer{k}", 0.009, 0.0033, 0.0014, (0.184 + (k % 2) * 0.022, -0.005 - (k // 2) * 0.024, 0.0), M["zinc"])


def build_model():
    S.clear_product()
    M = mats()
    for k, (x, y) in enumerate(((-0.020, 0.115), (0.070, 0.115), (0.160, 0.110), (0.250, 0.105))):
        anchor(f"FK_A{k}", (x, y), 15 * k, M)
    straps(M)
    hardware(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
