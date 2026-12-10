"""Front Runner double jerry can holder (JCHO014), hero model (item: data/items/vehicle/jerrycan-holder.json).

Sizes from the item: 513 x 333 x 371 mm, 4.3 kg, powder-coated steel with a stainless latch and safety catch,
for two 20 L NATO-pattern cans. Shown empty. The 333 mm depth fits two 165 mm cans face to face, so the
cans stand side by side front to back and the 513 mm width leaves room for the end frames. Modelled as a
black powder-coated steel base tray with turned-up lips and mounting slots, square-tube corner posts, a top
rail frame and lower end rails, a sheet divider between the two cans, and a hinged front retaining bar held
by a stainless over-centre latch with a spring safety pin at the right end. Tube sizes, slot pattern and
latch shape are estimates from maker photos. No logo.

Built from scripted geometry (tools/blender/boxes.py from B16, shapes.py, materials.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/vehicle/jerrycan_holder.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, boxes as BX
for _m in (MAT, S, studio, BX):
    importlib.reload(_m)

ITEM = "jerrycan-holder"
R = math.radians
W, D, H = 0.513, 0.333, 0.371
TB = 0.025          # square tube
T = 0.003           # sheet


def mats():
    return {
        "pc": MAT.powder_coat("JH_PC", "#141517", 0.48),
        "ss": MAT.metal("JH_SS", "#c3c6c9", 0.22),
        "dark": MAT.simple("JH_Dark", "#050505", 0.9),
        "rubber": MAT.rubber("JH_Rubber", "#121314", 0.8),
    }


def tube(name, size, center, M):
    ob = S.obj(name, S.rbox(size, center, 0.003, [i for i, v in enumerate(size) if v == max(size)][0], 4), M["pc"])
    S.soften(ob, 0.0012, 2, 30)
    return ob


def frame(M):
    parts = []
    base = S.obj("JH_Base", S.rbox((W, D, T), (0, 0, T / 2), 0.010, 2, 6), M["pc"])
    S.soften(base, 0.001, 2, 30)
    parts.append(base)
    for sy in (-1, 1):
        lp = S.obj(f"JH_LipY{sy}", S.box_bm((W - 0.010, T, 0.028), (0, sy * (D / 2 - T / 2), 0.014)), M["pc"])
        S.soften(lp, 0.0012, 2, 30)
        parts.append(lp)
    for sx in (-1, 1):
        lp = S.obj(f"JH_LipX{sx}", S.box_bm((T, D - 0.010, 0.028), (sx * (W / 2 - T / 2), 0, 0.014)), M["pc"])
        S.soften(lp, 0.0012, 2, 30)
        parts.append(lp)
    # mounting slots in the floor
    for x in (-0.200, -0.065, 0.065, 0.200):
        for y in (-0.110, 0.110):
            sl = S.obj(f"JH_Slot{x:+.2f}{y:+.2f}", S.rbox((0.032, 0.010, 0.0004), (x, y, T + 0.0002), 0.0049, 2, 6),
                       M["dark"])
            parts.append(sl)
    # corner posts and rails
    xo, yo = W / 2 - TB / 2 - 0.006, D / 2 - TB / 2 - 0.004
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(tube(f"JH_Post{sx}{sy}", (TB, TB, H - T), (sx * xo, sy * yo, T + (H - T) / 2), M))
        for z, nm in ((H - TB / 2, "Top"), (0.130, "Low")):
            parts.append(tube(f"JH_End{nm}{sx}", (TB, 2 * yo - TB, TB), (sx * xo, 0, z), M))
    parts.append(tube("JH_TopBack", (2 * xo - TB, TB, TB), (0, yo, H - TB / 2), M))
    # divider sheet between the cans, with a rolled top edge
    dv = S.obj("JH_Divider", S.rbox((2 * xo - TB, T, 0.270), (0, 0, T + 0.135), 0.004, 0, 4), M["pc"])
    S.soften(dv, 0.0012, 2, 30)
    roll = S.obj("JH_DivRoll", S.cyl_bm(0.006, 2 * xo - TB, (0, 0, T + 0.270), "X", 20), M["pc"])
    parts += [dv, roll]
    for sx in (-1, 1):
        gs = S.obj(f"JH_Gusset{sx}", S.profile_bm([(0, 0), (0.060, 0), (0, 0.060)], T, 0.0, "XZ"), M["pc"])
        gs.rotation_euler = (0, 0, R(90) if sx < 0 else R(-90))
        gs.location = (sx * (xo - TB / 2), 0, T)
        S.soften(gs, 0.001, 2, 30)
        parts.append(gs)
    return parts


def front_bar(M):
    """Hinged front retaining bar with stainless latch at the right end."""
    parts = []
    xo, yo = W / 2 - TB / 2 - 0.006, D / 2 - TB / 2 - 0.004
    yf = -yo
    zb = H - TB / 2
    bar = tube("JH_FrontBar", (2 * xo - TB - 0.020, TB, TB), (-0.010, yf, zb), M)
    pad = S.obj("JH_Pad", S.rbox((2 * xo - TB - 0.060, 0.006, 0.018), (-0.010, yf + TB / 2 + 0.003, zb), 0.003, 0, 4),
                M["rubber"])
    parts += [bar, pad]
    # hinge knuckles at the left post
    for dz in (-0.010, 0.010):
        k = S.obj(f"JH_Knuckle{dz:+.3f}", S.cyl_bm(0.008, 0.012, (-xo + TB / 2 + 0.004, yf - 0.008, zb + dz), "Z", 20),
                  M["pc"])
        parts.append(k)
    # latch at the right post
    x = xo - TB / 2 - 0.022
    base = S.obj("JH_LatchBase", S.rbox((0.034, 0.004, 0.044), (x, yf - TB / 2 - 0.002, zb - 0.010), 0.004, 1, 4), M["ss"])
    S.soften(base, 0.0008, 2, 30)
    lever = S.obj("JH_Lever", S.rbox((0.026, 0.008, 0.070), (x, yf - TB / 2 - 0.009, zb - 0.030), 0.006, 1, 6), M["ss"])
    S.soften(lever, 0.0015, 3, 30)
    tab = S.obj("JH_Tab", S.rbox((0.030, 0.012, 0.008), (x, yf - TB / 2 - 0.011, zb - 0.062), 0.0035, 0, 4), M["ss"])
    S.soften(tab, 0.0012, 2, 30)
    keeper = S.obj("JH_Keeper", S.rbox((0.030, 0.006, 0.016), (xo, yf - TB / 2 - 0.004, zb + 0.006), 0.003, 1, 4), M["ss"])
    S.soften(keeper, 0.0008, 2, 30)
    pin = S.obj("JH_Pin", S.cyl_bm(0.0025, 0.040, (x + 0.020, yf - TB / 2 - 0.014, zb - 0.005), "X", 12), M["ss"])
    ring = BX.ring_wall_bm(0.009, -0.0012, 0.0012, 0.0024)
    rg = S.obj("JH_PinRing", ring, M["ss"])
    rg.rotation_euler = (0, R(90), R(20))
    rg.location = (x + 0.042, yf - TB / 2 - 0.014, zb - 0.014)
    for i in range(4):
        r = BX.rivet(f"JH_Rv{i}", (x + (-1) ** i * 0.012, yf - TB / 2 - 0.004, zb - 0.026 + (i // 2) * 0.030), "-Y", 0.0022,
                     M["ss"])
        parts.append(r)
    parts += [base, lever, tab, keeper, pin, rg]
    return parts


def build_model():
    S.clear_product()
    M = mats()
    frame(M)
    front_bar(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.9)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.74, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
