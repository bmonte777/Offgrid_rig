"""IKEA TILLREDA portable induction hob, 1 zone, hero model (item: data/items/food/induction-hob.json).

Sizes from the item: 270 x 305 x 62 mm, 2.33 kg, one 170 mm zone, 2,000 W, 1.4 m cord. Modelled as a
black glass-ceramic top in a dark grey plastic housing with a slightly rounded, tapered base, the
printed zone ring on the glass, a touch-control strip along the front edge (power, minus/plus and a
row of level marks, shown off), vent slots on the sides and rubber feet, with the mains cord leaving the
back and coiled beside it round its Schuko plug. Housing colour, glass print layout, control icons and vent pattern are
estimates from shop photos (no WebSearch). No logo.

Built from scripted geometry (tools/blender/cookware.py, shapes.py; B15). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/induction_hob.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, cookware as CW, parts as P
for _m in (MAT, S, studio, CW, P):
    importlib.reload(_m)

ITEM = "induction-hob"
R = math.radians
W, D, H = 0.270, 0.305, 0.062
GT = 0.004                       # glass thickness


def mats():
    return {
        "body": MAT.plastic("IH_Body", "#2b2d30", 0.45, 2400, 0.05),
        "glass": CW.glass_ceramic("IH_Glass", "#070809", 0.06),
        "print": MAT.simple("IH_Print", "#8d9196", 0.45),
        "print_dim": MAT.simple("IH_PrintDim", "#55595e", 0.45),
        "slot": MAT.simple("IH_Slot", "#0b0b0c", 0.8),
        "rubber": MAT.rubber("IH_Rubber", "#111213", 0.8),
        "cord": MAT.rubber("IH_Cord", "#1a1b1c", 0.55),
        "plug": MAT.plastic("IH_Plug", "#1d1e20", 0.4, 2200, 0.04),
        "pin": MAT.metal("IH_Pin", "#c4c6c8", 0.25),
    }


def build_model():
    S.clear_product()
    M = mats()
    parts = []
    zf = 0.006                                     # feet
    # housing: tapered tub (wider at the top), rounded corners
    rings = []
    for z, inset in ((zf, 0.010), (zf + 0.006, 0.004), (H - GT - 0.004, 0.0), (H - GT, 0.0)):
        rings.append([(x, y, z) for x, y, _ in
                      __import__("soft").rrect_pts(W / 2 - inset, D / 2 - inset, 0.018 - inset * 0.5, 0.0, 10,
                                                   closed=False)])
    body = S.obj("IH_Body", S.loft_bm(rings), M["body"])
    S.soften(body, 0.0015, 3, 30)
    parts.append(body)
    # glass top with polished bevel
    gl = S.obj("IH_Glass", S.rbox((W - 0.004, D - 0.004, GT), (0, 0, H - GT / 2), 0.016, 2, 10), M["glass"])
    S.soften(gl, 0.0012, 3, 30)
    parts.append(gl)
    ztop = H + 0.00005
    zc = (0, 0.022)
    # zone rings (printed)
    for rr, w in ((0.085, 0.0016), (0.060, 0.0010)):
        parts.append(S.obj(f"IH_Zone{rr}", P.ring_bm(rr, rr - w, 0.00005, (zc[0], zc[1], ztop - 0.00003), 160),
                           M["print"], smooth=False))
    for k in range(4):                              # cross ticks at the centre of the zone
        a = R(45 + 90 * k)
        t = S.obj(f"IH_Tick{k}", S.box_bm((0.010, 0.0012, 0.00005), (0, 0, 0)), M["print_dim"], smooth=False)
        t.location = (zc[0] + 0.050 * math.cos(a), zc[1] + 0.050 * math.sin(a), ztop)
        t.rotation_euler = (0, 0, a)
        parts.append(t)
    # touch controls along the front edge
    yc = -D / 2 + 0.026
    pw = S.obj("IH_Power", P.ring_bm(0.0065, 0.0053, 0.00005, (-0.095, yc, ztop - 0.00003), 48), M["print"], smooth=False)
    pwl = S.obj("IH_PowerBar", S.box_bm((0.0012, 0.0060, 0.00005), (-0.095, yc + 0.004, ztop)), M["print"], smooth=False)
    mi = S.obj("IH_Minus", S.box_bm((0.009, 0.0013, 0.00005), (-0.060, yc, ztop)), M["print"], smooth=False)
    pl1 = S.obj("IH_Plus1", S.box_bm((0.009, 0.0013, 0.00005), (0.095, yc, ztop)), M["print"], smooth=False)
    pl2 = S.obj("IH_Plus2", S.box_bm((0.0013, 0.009, 0.00005), (0.095, yc, ztop)), M["print"], smooth=False)
    parts += [pw, pwl, mi, pl1, pl2]
    for k in range(9):                              # level marks, growing
        x = -0.040 + 0.0095 * k
        h = 0.002 + 0.0008 * k
        parts.append(S.obj(f"IH_Lvl{k}", S.box_bm((0.0050, h, 0.00005), (x, yc - 0.003 + h / 2, ztop)),
                           M["print_dim"], smooth=False))
    # vent slots on both sides
    for sx in (-1, 1):
        for k in range(12):
            y = -0.080 + k * 0.0145
            sl = S.obj(f"IH_Vent{sx}_{k}", S.rbox((0.003, 0.0042, 0.026), (sx * (W / 2 - 0.0002), y, 0.032), 0.0018, 0, 4),
                       M["slot"])
            parts.append(sl)
    # feet
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(S.obj(f"IH_Foot{sx}{sy}", S.cyl_bm(0.011, zf + 0.001, (sx * (W / 2 - 0.040), sy * (D / 2 - 0.040),
                                                                              (zf + 0.001) / 2), "Z", 32), M["rubber"]))
    S.group("IH_Hob", parts, (0, 0, 0), (0, 0, 0))
    # mains cord from the back, coiled loosely to the right, Schuko plug
    pts = [(0.090, D / 2 - 0.002, 0.020), (0.095, D / 2 + 0.030, 0.010), (0.120, D / 2 + 0.050, 0.004)]
    cx, cy = 0.235, 0.120
    coil = P.coil_pts((cx, cy), 0.040, 1.7, 0.0035, start_deg=150, gap=0.022, wobble=0.005, z=0.0035)
    coil = list(reversed(coil))                    # outer turn first, ending at the plug in the middle
    pts += coil
    cord = CW.wire("IH_Cord", pts, 0.0035, M["cord"])
    plug = S.obj("IH_Plug", S.rbox((0.036, 0.046, 0.024), (0, 0, 0.012), 0.010, 1, 8), M["plug"])
    S.soften(plug, 0.003, 3, 30)
    pins = [S.obj(f"IH_Pin{k}", S.cyl_bm(0.0024, 0.019, (s * 0.0095, -0.032, 0.012), "Y", 16), M["pin"])
            for k, s in enumerate((-1, 1))]
    end = coil[-1]
    ang = math.atan2(end[1] - cy, end[0] - cx)     # plug's cord end (+Y) toward the coil's inner end
    S.group("IH_PlugG", [plug] + pins, (cx - 0.006 * math.cos(ang), cy - 0.006 * math.sin(ang), 0),
            (0, 0, ang - math.pi / 2))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=30)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
