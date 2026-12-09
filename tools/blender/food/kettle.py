"""Sea to Summit Detour Stainless Steel Collapsible Kettle 1.6 L, hero model (item: data/items/food/kettle.json).

Sizes from the item: 170 x 170 x 151 mm in use, 180 x 170 x 58 mm packed, 436 g. Materials (one WebSearch:
REI and Backcountry listings, Sea to Summit spec): 304 stainless base and lid, silicone sides in Laurel
Wreath green, glass-reinforced nylon handles, a silicone grip on the lid and a LidKeep clip to the rim.
Shown open (in use). The spun stainless base pan, three silicone folds, the stainless top ring with its
pinched pouring spout and the two black folding handles that meet over the lid are modelled; the exact
green, fold count, spout shape and handle section are estimates from maker photos. No logo.

Built from scripted geometry (tools/blender/cookware.py, added in B15). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/kettle.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, cookware as CW
for _m in (MAT, S, studio, CW):
    importlib.reload(_m)

ITEM = "kettle"
R = math.radians
GREEN = "#46523c"


def mats():
    return {
        "ss": CW.steel("KT_Steel", "brushed", "#909294"),
        "lid": CW.steel("KT_Lid", "satin", "#a8aaac"),
        "sil": CW.silicone("KT_Sil", GREEN, 0.42),
        "nylon": MAT.plastic("KT_Nylon", "#151617", 0.48, 2200, 0.05),
    }


def build_model():
    S.clear_product()
    M = mats()
    parts = []
    rb, hb = 0.080, 0.036                 # stainless base pan
    base = S.obj("KT_Base", CW.vessel_bm(rb - 0.003, rb, hb, 0.0010, 0.012, "round"), M["ss"])
    S.sharpen(base, 50)
    parts.append(base)
    # silicone bellows: three folds tapering in to the top ring
    z0, z1, rt = hb - 0.004, 0.128, 0.073
    bel = S.obj("KT_Bellows", CW.accordion_bm(rb - 0.0015, rt - 0.0015, z1 - z0, folds=4, depth=0.0065, t=0.0014, crisp=0.35,
                                              z0=z0), M["sil"])
    parts.append(bel)
    # stainless top ring with rolled rim
    ring = S.obj("KT_Ring", S.lathe_bm([(rt - 0.0012, z1 - 0.006), (rt + 0.0006, z1 - 0.006), (rt + 0.0006, 0.146),
                                         (rt - 0.0002, 0.1475), (rt - 0.0016, 0.146), (rt - 0.0012, z1 - 0.006)],
                                        (0, 0, 0), 128), M["ss"])
    parts.append(ring)
    bead = S.obj("KT_Bead", CW.bead_bm(rt + 0.0012, 0.1462, 0.0016), M["ss"])
    parts.append(bead)
    # pouring spout on -X: lofted pinched lip
    rings = []
    for i in range(10):
        u = i / 9
        x = -(rt - 0.010) - 0.036 * u
        hw = 0.023 * (1 - 0.55 * u)            # open U channel, narrowing to the lip
        dep = 0.012 * (1 - 0.55 * u)
        zc = 0.1455 + 0.010 * u ** 1.5
        outer, inner = [], []
        for k in range(13):
            a = math.pi + math.pi * k / 12
            outer.append((x, hw * math.cos(a), zc + dep * math.sin(a)))
            inner.append((x, (hw - 0.0013) * math.cos(a), zc + (dep - 0.0013) * math.sin(a)))
        rings.append(outer + list(reversed(inner)))
    sp = S.obj("KT_Spout", S.loft_bm(rings), M["ss"])
    S.soften(sp, 0.0005, 2, 40)
    sp.scale = (1, 1, 1)
    parts.append(sp)
    # lid in the ring
    lid = S.obj("KT_Lid", CW.dome_lid_bm(rt - 0.0022, 0.012, 0.006, 0.0008, step=0.004, center=(0, 0, 0.1405)),
                M["lid"])
    S.sharpen(lid, 50)
    parts.append(lid)
    knob = S.obj("KT_Knob", S.lathe_bm([(0, 0), (0.016, 0), (0.0165, 0.004), (0.014, 0.011), (0.010, 0.014),
                                         (0, 0.0145)], (0, 0, 0.1585), 64), M["sil"])
    parts.append(knob)
    # lidkeep clip: small silicone tab from lid edge over the rim at +X
    tab = S.obj("KT_Keep", S.rbox((0.016, 0.012, 0.005), (rt - 0.002, 0, 0.1495), 0.0024, 1, 6), M["sil"])
    S.soften(tab, 0.0015, 3, 30)
    parts.append(tab)
    # handles: two nylon halves pivoting at +-Y on the ring, meeting over the lid
    for s in (1, -1):
        pv = S.obj(f"KT_Piv{s}", S.rbox((0.018, 0.008, 0.014), (0, s * (rt + 0.004), 0.140), 0.003, 1, 6), M["nylon"])
        S.soften(pv, 0.0015, 3, 30)
        parts.append(pv)
        pts = []
        for i in range(13):
            a = R(90 * i / 12)
            pts.append((0, s * (rt + 0.006) * math.cos(a) * 0.95, 0.142 + 0.085 * math.sin(a)))
        h = CW.wire(f"KT_Hdl{s}", pts, 0.0042, M["nylon"])
        h.scale = (1.0, 1.0, 1.0)
        h.data.bevel_resolution = 6
        parts.append(h)
    # flattened grip where the halves meet
    grip = S.obj("KT_Grip", S.rbox((0.014, 0.050, 0.010), (0, 0, 0.227), 0.0045, 1, 8), M["nylon"])
    S.soften(grip, 0.002, 3, 30)
    parts.append(grip)
    S.group("KT", parts, (0, 0, 0), (0, 0, R(-5)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=20)
    studio.fit_frame(0.62, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
