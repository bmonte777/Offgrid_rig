"""Primus CampFire Cookset Stainless Steel Large, hero model (item: data/items/food/cookset.json).

The set as sold: a 3.0 L pot (about 200 x 110 mm) with a bail handle for hanging over a fire, a 1.8 L
saucepan (about 175 x 90 mm) with a foldaway handle, two lids with built-in colander holes, and a 21 cm
frying pan with a foldaway handle (one WebSearch: retailer listings, NRS and Altitude Sports; the pot
figures may be width rather than diameter). Packed 200 x 250 x 250 mm, 1.65 kg, 18/8 stainless.
Shown unpacked: the big pot with its lid on and the bail folded down at the back, the saucepan with its
lid and handle out to the right, and the frying pan in front so its polished inside reads. Handle
shapes, lid knobs, hole patterns and the black handle grips are estimates from maker photos. No logo.

Built from scripted geometry (tools/blender/cookware.py, added in B15). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/cookset.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, cookware as CW
for _m in (MAT, S, studio, CW):
    importlib.reload(_m)

ITEM = "cookset"
R = math.radians


def mats():
    return {
        "out": CW.steel("CS_Out", "brushed", "#9c9ea0"),
        "in": CW.steel("CS_In", "polished", "#b4b6b8"),
        "lid": CW.steel("CS_Lid", "satin", "#acaeb0"),
        "wire": CW.steel("CS_Wire", "satin", "#b0b2b4"),
        "grip": CW.silicone("CS_Grip", "#141516", 0.55),
        "hole": MAT.simple("CS_Hole", "#050505", 0.8),
    }


def pot(prefix, r, h, M, corner=0.016):
    """Pot body: brushed outside, polished inside (two shells sharing the wall)."""
    body = S.obj(f"{prefix}_Body", CW.vessel_bm(r * 0.96, r, h, 0.0009, corner, "rolled", 0.0018), M["out"])
    S.sharpen(body, 50)
    # polished inner skin a hair inside the wall
    inn = S.obj(f"{prefix}_In", CW.vessel_bm(r * 0.96 - 0.0010, r - 0.0010, h - 0.0012, 0.0003, corner - 0.001,
                                            "flat", center=(0, 0, 0.0010)), M["in"])
    return [body, inn]


def lid(prefix, r, M, holes_at=0.0):
    """Colander lid sitting in the rim: shallow dome, a crescent of strainer holes, strap knob."""
    ob = S.obj(f"{prefix}_Lid", CW.dome_lid_bm(r, 0.010, 0.007, 0.0008, step=0.006), M["lid"])
    S.sharpen(ob, 50)
    parts = [ob]
    # holes: two staggered rows on a 60 degree arc just inside the shoulder
    for row, rr in enumerate((r - 0.0105, r - 0.0145)):
        u = 1 - ((rr / (r - 0.006)) ** 2)
        z = 0.007 + 0.0008 + 0.010 * u
        slope = -2 * 0.010 * rr / (r - 0.006) ** 2
        angs = [holes_at - 30 + 60 * k / 13 + row * 2.3 for k in range(14)]
        parts += CW.hole_dots(f"{prefix}_H{row}_", (rr, z, slope), angs, M["hole"], rad=0.0016)
    # knob: pressed strap loop on two feet
    top = 0.007 + 0.0008 + 0.010
    pts = [(-0.020, 0, top - 0.0004), (-0.017, 0, top + 0.010), (-0.008, 0, top + 0.015), (0.008, 0, top + 0.015),
           (0.017, 0, top + 0.010), (0.020, 0, top - 0.0004)]
    k = CW.wire(f"{prefix}_Knob", pts, 0.0021, M["wire"])
    k.data.bevel_resolution = 6
    parts.append(k)
    for x in (-0.020, 0.020):
        f = S.obj(f"{prefix}_Rv{x:+.2f}", S.lathe_bm([(0, 0), (0.0042, 0), (0.0040, 0.0012), (0.0025, 0.0020),
                                                        (0, 0.0021)], (x, 0, top - 0.0008), 32), M["wire"])
        parts.append(f)
    return parts


def ear(prefix, r, z, a_deg, M):
    """Riveted bracket on the pot wall that carries the bail."""
    a = R(a_deg)
    bm = S.rbox((0.004, 0.016, 0.020), (0, 0, 0), 0.003, 0, 6)
    ob = S.obj(f"{prefix}", bm, M["out"])
    S.soften(ob, 0.0008, 2)
    ob.location = ((r + 0.0018) * math.cos(a), (r + 0.0018) * math.sin(a), z)
    ob.rotation_euler = (0, 0, a)
    return ob


def big_pot(M):
    r, h = 0.100, 0.110
    parts = pot("P3", r, h, M)
    lp = lid("P3L", r - 0.0012, M, holes_at=-60)
    for o in lp:
        o.location.z += h - 0.0068
    parts += lp
    # bail: ears at +-X, wire folded down over the back (+Y) side
    zb = h - 0.016
    parts += [ear("P3_EarL", r, zb, 180, M), ear("P3_EarR", r, zb, 0, M)]
    pts = []
    n = 24
    for i in range(n + 1):
        a = math.pi * i / n                      # from +X round the back to -X
        rr = r + 0.007
        pts.append((rr * math.cos(a), rr * math.sin(a) + 0.0, zb - 0.040 * math.sin(a) ** 1.6))
    pts = [(r + 0.0035, 0, zb)] + pts + [(-r - 0.0035, 0, zb)]
    parts.append(CW.wire("P3_Bail", pts, 0.0021, M["wire"]))
    # hook loops of the bail through the ears
    for s in (1, -1):
        parts.append(CW.wire(f"P3_Hook{s}", [(s * (r + 0.0035), 0.004, zb), (s * (r + 0.0062), 0.0, zb + 0.002),
                                             (s * (r + 0.0035), -0.004, zb)], 0.0019, M["wire"]))
    return S.group("P3", parts, (-0.070, 0.110, 0), (0, 0, R(205)))


def handle(prefix, r, z, M, length=0.155):
    """Foldaway handle out along +X: pivot bracket on the wall, pressed strap with a black grip."""
    parts = []
    br = S.obj(f"{prefix}_Br", S.rbox((0.012, 0.026, 0.022), (r + 0.004, 0, z), 0.004, 0, 6), M["out"])
    S.soften(br, 0.0008, 2)
    parts.append(br)
    piv = S.obj(f"{prefix}_Piv", S.cyl_bm(0.0035, 0.032, (r + 0.010, 0, z + 0.003), "Y", 32), M["wire"])
    S.sharpen(piv, 40)
    parts.append(piv)
    st = S.obj(f"{prefix}_Strap", CW.strap_handle_bm(length, 0.020, 0.024, 0.0025), M["wire"])
    S.soften(st, 0.0007, 2, 30)
    st.location = (r + 0.008, 0, z + 0.003)
    st.rotation_euler = (R(90), R(-6), 0)
    parts.append(st)
    gp = S.obj(f"{prefix}_Grip", S.rbox((length * 0.55, 0.0075, 0.026), (0, 0, 0), 0.0035, 0, 8), M["grip"])
    S.soften(gp, 0.002, 3, 30)
    gp.location = (r + 0.008 + length * 0.66 * math.cos(R(6)), 0, z + 0.003 + length * 0.66 * math.sin(R(6)))
    gp.rotation_euler = (0, R(-6), 0)
    parts.append(gp)
    return parts


def saucepan(M):
    r, h = 0.0875, 0.090
    parts = pot("P2", r, h, M, 0.014)
    lp = lid("P2L", r - 0.0012, M, holes_at=90)
    for o in lp:
        o.location.z += h - 0.0068
    parts += lp
    parts += handle("P2H", r, h - 0.022, M, 0.150)
    return S.group("P2", parts, (0.120, 0.095, 0), (0, 0, R(-25)))


def frypan(M):
    r, h = 0.105, 0.042
    body = S.obj("FP_Body", CW.vessel_bm(r * 0.84, r, h, 0.0011, 0.018, "rolled", 0.0018, n_wall=10), M["out"])
    S.sharpen(body, 50)
    inn = S.obj("FP_In", CW.vessel_bm(r * 0.84 - 0.0012, r - 0.0012, h - 0.0013, 0.0003, 0.017, "flat",
                                       center=(0, 0, 0.0012)), M["in"])
    parts = [body, inn] + handle("FPH", r - 0.004, h - 0.016, M, 0.165)
    return S.group("FP", parts, (-0.020, -0.125, 0), (0, 0, R(195)))


def build_model():
    S.clear_product()
    M = mats()
    big_pot(M)
    saucepan(M)
    frypan(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.55)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=26)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
