"""Astro cables and connectors kit, hero flat-lay (item: data/items/astro/astro-cables-connectors.json).

The pick is a kit specification (pick.dimensions_mm null); parts use standard connector sizes
(no search): GX12 aviation plug 12 mm across the knurled nut, 5.5 x 2.1 mm DC barrel plug,
Anderson Powerpole PP15/45 housing 7.9 x 7.9 x 24.6 mm, XT60 15.5 x 8 x 16 mm, RCA plug.
Parts laid out (one of each): a GX12 mount lead and a 5.5 x 2.1 mm DC lead in loose coils at the
back; a red / black Powerpole pair on a short twin lead, a mated XT60 pair, and a 5.5 x 2.1 mm
to RCA dew-heater adapter at the front. Overhead-angle flat-lay framed by the layout's bounding
box (DESIGN.md, kits).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/astro_cables_connectors.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math, random
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "astro-cables-connectors"
CR = 0.0021


def mats():
    M = S.port_mats("CK")
    M.update({
        "cable": MAT.rubber("CK_Cable", "#151617", 0.58),
        "over": MAT.plastic("CK_Over", "#17181a", 0.5, 2600, 0.05),
        "red": MAT.plastic("CK_Red", "#c0221d", 0.42, 2600, 0.03),
        "blk": MAT.plastic("CK_Blk", "#1a1b1c", 0.45, 2600, 0.03),
        "chrome": MAT.metal("CK_Chrome", "#d4d6d8", 0.16),
        "knurl": MAT.threaded("CK_Knurl", "#b9bcbf", 0.28, 0.0008, "X"),
        "prt": MAT.simple("CK_Print", "#e4e6e8", 0.5),
    })
    return M


# ---- plugs, all built along +X with the cable end at x = 0 and their axis at z = 0 ----

def dc_plug(p, M):
    out = [S.soften(S.obj(f"{p}_Body", S.cyl_bm(0.0050, 0.020, (0.010, 0, 0), "X", 32, r2=0.0046), M["over"]),
                    0.0008, 2, 35),
           S.obj(f"{p}_Relief", S.cyl_bm(CR * 1.3, 0.008, (-0.003, 0, 0), "X", 24, r2=CR * 2.1), M["over"]),
           S.obj(f"{p}_Barrel", S.cyl_bm(0.00275, 0.0095, (0.0245, 0, 0), "X", 32), M["chrome"])]
    S.cut(out[-1], S.cyl_bm(0.00105, 0.01, (0.0290, 0, 0), "X", 16), f"{p}_Bore_cut")
    for k in range(3):
        out.append(S.obj(f"{p}_Grip{k}", S.cyl_bm(0.0052, 0.0012, (0.004 + k * 0.003, 0, 0), "X", 32), M["over"]))
    return out


def gx12_plug(p, M):
    out = [S.obj(f"{p}_Relief", S.cyl_bm(CR * 1.3, 0.012, (-0.002, 0, 0), "X", 24, r2=CR * 2.4), M["blk"]),
           S.soften(S.obj(f"{p}_Body", S.cyl_bm(0.0062, 0.020, (0.014, 0, 0), "X", 40), M["chrome"]), 0.0006, 2, 35),
           S.soften(S.obj(f"{p}_Nut", S.cyl_bm(0.0068, 0.011, (0.0275, 0, 0), "X", 48), M["knurl"]), 0.0006, 2, 35)]
    for k in range(2):
        out.append(S.obj(f"{p}_Groove{k}", S.cyl_bm(0.0063, 0.0008, (0.008 + k * 0.004, 0, 0), "X", 40), M["hole"]))
    out.append(S.obj(f"{p}_Face", S.cyl_bm(0.0050, 0.0005, (0.0332, 0, 0), "X", 40), M["blk"]))
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        out.append(S.obj(f"{p}_Pin{k}", S.cyl_bm(0.0006, 0.002, (0.0335, 0.0027 * math.cos(a), 0.0027 * math.sin(a)),
                                                "X", 12), M["gold"]))
    return out


def rca_plug(p, M):
    out = [S.obj(f"{p}_Relief", S.cyl_bm(CR * 1.3, 0.008, (-0.002, 0, 0), "X", 24, r2=CR * 2.0), M["blk"]),
           S.soften(S.obj(f"{p}_Body", S.cyl_bm(0.0048, 0.018, (0.011, 0, 0), "X", 32), M["blk"]), 0.0006, 2, 35),
           S.obj(f"{p}_Band", S.cyl_bm(0.00485, 0.003, (0.016, 0, 0), "X", 32), M["red"])]
    sh = S.obj(f"{p}_Shell", S.cyl_bm(0.0042, 0.008, (0.024, 0, 0), "X", 32), M["chrome"])
    S.cut(sh, S.cyl_bm(0.0036, 0.008, (0.026, 0, 0), "X", 32), f"{p}_Shell_cut")
    out += [sh, S.obj(f"{p}_Pin", S.cyl_bm(0.0008, 0.010, (0.025, 0, 0), "X", 16), M["chrome"])]
    return out


def powerpole(p, M, mat, mirror=False):
    """One PP15/45 housing, contact end toward +X."""
    L, W = 0.0246, 0.0079
    b = S.obj(f"{p}_Housing", S.box_bm((L, W, W), (L / 2, 0, 0)), mat)
    S.cut(b, S.box_bm((0.006, 0.0042, 0.0050), (L, 0, 0.0004 * (-1 if mirror else 1))), f"{p}_Mouth_cut")
    S.soften(b, 0.0005, 2, 35)
    return [b, S.obj(f"{p}_Contact", S.box_bm((0.0010, 0.0036, 0.0012), (L - 0.0028, 0, -0.0012)), M["nickel"])]


def xt60(p, M, male):
    import bmesh
    L, W, H = 0.016, 0.0155, 0.0081
    bm = S.box_bm((L, W, H), (L / 2, 0, 0))
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs((e.verts[1].co - e.verts[0].co).x) > 1e-6
                              and e.verts[0].co.y > W / 2 - 1e-5 and e.verts[0].co.z > H / 2 - 1e-5],
                    offset=0.0025, segments=1, affect="EDGES")
    out = [S.soften(S.obj(f"{p}_Body", bm, M["yellow"]), 0.0005, 2, 35)]
    for k, sy in enumerate((-1, 1)):
        out.append(S.obj(f"{p}_Shrink{k}", S.cyl_bm(0.0028, 0.012, (-0.005, sy * 0.0036, 0), "X", 24),
                         M["red"] if sy < 0 else M["blk"]))
    return out


def place(parts, name, end, ang_deg, z):
    S.group(name, parts, (end[0], end[1], z), (0, 0, math.radians(ang_deg)))


def coil_lead(name, M, center, R, turns, start_deg, r_plug, plugA, plugB, zA, zB, seed=3):
    """Loose coil; both ends leave tangentially to plugs lying on the floor."""
    random.seed(seed)
    per = 16
    n = int(turns * per)
    cx, cy = center
    pts = []
    for i in range(n + 1):
        a = math.radians(start_deg) + 2 * math.pi * i / per
        k = i / per
        r = R + 0.004 * math.sin(2.3 * a + k) + random.uniform(-0.0015, 0.0015) - 0.0045 * (int(k) % 2)
        z = CR + CR * 1.3 * (0.5 + 0.5 * math.sin(2 * a + k)) + 0.5 * CR * k
        pts.append((cx + r * math.cos(a), cy + r * 0.92 * math.sin(a), z))

    def leg(p0, a, sgn):
        tx, ty = -math.sin(a) * sgn, math.cos(a) * sgn         # travel direction away from the coil
        e1 = (p0[0] + tx * 0.030, p0[1] + ty * 0.030, CR)
        e2 = (p0[0] + tx * 0.055, p0[1] + ty * 0.055, CR)
        return [e1, e2], math.degrees(math.atan2(ty, tx))
    a0 = math.radians(start_deg)
    a1 = a0 + 2 * math.pi * turns
    legA, angA = leg(pts[0], a0, -1)
    legB, angB = leg(pts[-1], a1, 1)
    S.tube(name, legA[::-1] + pts + legB, CR, M["cable"], res=6, bevel_res=4)
    place(plugA, name + "_A", legA[-1], angA, zA)
    place(plugB, name + "_B", legB[-1], angB, zB)


def build_model():
    S.clear_product()
    M = mats()
    # back left: GX12 mount lead
    coil_lead("CK_Gx", M, (-0.070, 0.040), 0.045, 2.6, 200, 0, gx12_plug("CK_GxA", M), gx12_plug("CK_GxB", M),
              0.0068, 0.0068, seed=3)
    # back right: 5.5 x 2.1 DC lead
    coil_lead("CK_Dc", M, (0.075, 0.045), 0.042, 2.4, 160, 0, dc_plug("CK_DcA", M), dc_plug("CK_DcB", M),
              0.0050, 0.0050, seed=5)
    # front left: Powerpole pair on a short twin lead (mated in the middle)
    y0 = -0.062
    for k, (dy, mat) in enumerate(((0.0040, M["red"]), (-0.0040, M["blk"]))):
        a = powerpole(f"CK_PPa{k}", M, mat)
        b = powerpole(f"CK_PPb{k}", M, mat, mirror=True)
        place(a, f"CK_PPaG{k}", (-0.1196, y0 + dy), 0, 0.0040)
        place(b, f"CK_PPbG{k}", (-0.0704, y0 + dy), 180, 0.0040)
        S.tube(f"CK_PPw{k}", [(-0.165, y0 + dy * 2.2 + 0.004, 0.0016), (-0.142, y0 + dy * 1.3, 0.0020),
                              (-0.1206, y0 + dy, 0.0040)], 0.0016, mat)
        S.tube(f"CK_PPv{k}", [(-0.0694, y0 + dy, 0.0040), (-0.048, y0 + dy * 1.3, 0.0020),
                              (-0.026, y0 + dy * 2.2 - 0.004, 0.0016)], 0.0016, mat)
    # front middle-right: mated XT60 pair with short pigtails
    xm, ym = 0.035, -0.066
    place(xt60("CK_XtF", M, False), "CK_XtFG", (xm - 0.016, ym), 0, 0.00405)
    place(xt60("CK_XtM", M, True), "CK_XtMG", (xm + 0.016, ym), 180, 0.00405)
    for k, sy in enumerate((-1, 1)):
        m = M["red"] if sy < 0 else M["blk"]
        S.tube(f"CK_XtW{k}", [(xm - 0.027, ym + sy * 0.0036, 0.004), (xm - 0.040, ym + sy * 0.006, 0.0018),
                              (xm - 0.052, ym + sy * 0.009 - 0.004, 0.0016)], 0.0016, m)
        S.tube(f"CK_XtV{k}", [(xm + 0.027, ym - sy * 0.0036, 0.004), (xm + 0.040, ym - sy * 0.006, 0.0018),
                              (xm + 0.052, ym - sy * 0.009 + 0.004, 0.0016)], 0.0016, m)
    # front right: DC-to-RCA dew adapter (short lead, DC plug one end, RCA the other)
    ax, ay = 0.160, -0.075
    S.tube("CK_AdCable", [(ax - 0.010, ay - 0.040, CR), (ax + 0.010, ay - 0.010, CR), (ax + 0.004, ay + 0.022, CR),
                          (ax - 0.006, ay + 0.050, CR)], CR, M["cable"], res=6, bevel_res=4)
    place(dc_plug("CK_AdDc", M), "CK_AdDcG", (ax - 0.010, ay - 0.040), -120, 0.0050)
    place(rca_plug("CK_AdRca", M), "CK_AdRcaG", (ax - 0.006, ay + 0.050), 105, 0.0048)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.4)
    build_model()
    # turn the flat-lay square to the camera (camera azimuth 35 deg) so the rows read left to right
    S.group("CK_Layout", [o for o in S.prod_coll().objects if o.parent is None], (0, 0, 0), (0, 0, math.radians(35)))
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
