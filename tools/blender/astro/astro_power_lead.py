"""Fused astro outlet and 6 m lead from the camper, hero model (item: data/items/astro/astro-power-lead.json).

The pick is a specification, not a product, and pick.dimensions_mm is null; sizes are standard
part sizes (no search): Anderson SB50 housing about 50 x 39 x 16 mm (grey), XT60 plug 15.5 x 8 x
16 mm, 6 mm2 flexible twin-core in a round sheath about 9.5 mm across, a 5-6 m lead shown as a
loose coil of about 300 mm with two hook-and-loop ties. The outlet is a flush panel SB50 in a
black 70 x 70 mm flange with a hinged rubber dust cap (shown open) and a "12 V ASTRO 30 A" label;
the 25-30 A fuse sits at the battery end of the camper feed and is not shown.
Layout: outlet at the front left, the lead's SB50 plug at the front, the XT60 (to the powerbox)
at the right. Flat-lay at a raised angle, framed by the layout's bounding box.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/astro_power_lead.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math, random
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "astro-power-lead"
CR = 0.0048               # sheath radius
COIL_C, COIL_R = (0.040, 0.045), 0.115


def mats():
    M = S.port_mats("PL")
    M.update({
        "sheath": MAT.rubber("PL_Sheath", "#141516", 0.62),
        "sb": MAT.plastic("PL_SbGrey", "#8e9295", 0.48, 2600, 0.05),
        "red": MAT.plastic("PL_CoreRed", "#b0201b", 0.45, 2600, 0.03),
        "blk": MAT.plastic("PL_CoreBlk", "#18191a", 0.45, 2600, 0.03),
        "copper": MAT.metal("PL_Copper", "#c98b5a", 0.25),
        "flange": MAT.plastic("PL_Flange", "#1b1c1e", 0.55, 2600, 0.05),
        "cap": MAT.rubber("PL_Cap", "#202123", 0.8),
        "label": MAT.plastic("PL_Label", "#e7e5df", 0.5, 1500, 0.02),
        "ink": MAT.simple("PL_Ink", "#1c1d1f", 0.5),
        "inkred": MAT.simple("PL_InkRed", "#c22a22", 0.5),
        "strap": MAT.fabric("PL_Strap", "#1d1e20", 0.9, 1400, 0.3, 0.3),
        "prt": MAT.simple("PL_Print", "#e4e6e8", 0.5),
    })
    return M


def sb50(prefix, M, with_cores=True):
    """SB50 housing along +X: rear (cable side) at x=0, mating face at x=0.050, base on z=0."""
    L, W, H = 0.050, 0.039, 0.016
    parts = []
    bm = S.rbox((L, W, H), (L / 2, 0, H / 2), 0.0025, 0, 6)
    S.round_edges(bm, 2, 0.002, 3)
    body = S.obj(f"{prefix}_Body", bm, M["sb"])
    S.cut(body, S.merge_bm([S.box_bm((0.020, 0.013, 0.0085), (L, sy * 0.0095, H / 2)) for sy in (-1, 1)]),
          f"{prefix}_Mouth_cut")
    S.soften(body, 0.0005, 2, 35)
    parts.append(body)
    for k, sy in enumerate((-1, 1)):
        parts.append(S.obj(f"{prefix}_Back{k}", S.box_bm((0.0005, 0.013, 0.0085), (L - 0.0098, sy * 0.0095, H / 2)),
                           M["hole"]))
        parts.append(S.obj(f"{prefix}_Contact{k}", S.box_bm((0.009, 0.0095, 0.0012),
                                                           (L - 0.0050, sy * 0.0095, H / 2 - 0.0028)), M["nickel"]))
    # moulded ribs and print on top
    for k in range(5):
        parts.append(S.obj(f"{prefix}_Rib{k}", S.box_bm((0.0012, W - 0.010, 0.0006), (0.006 + k * 0.0026, 0, H)),
                           M["sb"]))
    parts.append(S.text(f"{prefix}_Txt", "SB 50", "segoeuib.ttf", 0.0060, (0.034, 0, H + 0.00002), M["prt"],
                        align="CENTER", facing=(0, 0, math.radians(90)), valign="CENTER", extrude=0.00004))
    if with_cores:
        for k, (sy, m) in enumerate(((-1, M["red"]), (1, M["blk"]))):
            parts.append(S.tube(f"{prefix}_Core{k}", [(-0.026, sy * 0.0022, H / 2), (-0.012, sy * 0.0070, H / 2),
                                                     (0.002, sy * 0.0095, H / 2)], 0.0026, m))
        parts.append(S.obj(f"{prefix}_SheathEnd", S.cyl_bm(CR, 0.010, (-0.031, 0, H / 2), "X", 32), M["sheath"]))
    return parts


def xt60_male(prefix, M):
    """XT60 plug along +X: cable side at x=0, pins at the front."""
    parts = []
    L, W, H = 0.016, 0.0155, 0.0081
    bm = S.box_bm((L, W, H), (L / 2, 0, H / 2))
    import bmesh
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs((e.verts[1].co - e.verts[0].co).x) > 1e-6
                              and e.verts[0].co.y > W / 2 - 1e-5 and e.verts[0].co.z > H - 1e-5],
                    offset=0.0025, segments=1, affect="EDGES")
    parts.append(S.soften(S.obj(f"{prefix}_Body", bm, M["yellow"]), 0.0005, 2, 35))
    for k, sy in enumerate((-1, 1)):
        parts.append(S.obj(f"{prefix}_Pin{k}", S.cyl_bm(0.0017, 0.007, (L + 0.0035, sy * 0.0036, H / 2), "X", 24),
                           M["gold"]))
        parts.append(S.obj(f"{prefix}_Shrink{k}", S.cyl_bm(0.0028, 0.012, (-0.005, sy * 0.0036, H / 2), "X", 24),
                           M["red"] if sy < 0 else M["blk"]))
    for k, (sy, m) in enumerate(((-1, M["red"]), (1, M["blk"]))):
        parts.append(S.tube(f"{prefix}_Core{k}", [(-0.030, sy * 0.0020, H / 2), (-0.018, sy * 0.0034, H / 2),
                                                 (-0.010, sy * 0.0036, H / 2)], 0.0024, m))
    parts.append(S.obj(f"{prefix}_SheathEnd", S.cyl_bm(CR, 0.010, (-0.035, 0, H / 2), "X", 32), M["sheath"]))
    return parts


def outlet(M):
    """Flush panel SB50 outlet lying face up; built at the origin."""
    parts = []
    F, T = 0.070, 0.004
    fl = S.obj("PL_Flange", S.rbox((F, F, T), (0, 0, T / 2), 0.006, 2, 8), M["flange"])
    S.soften(fl, 0.0008, 2, 35)
    parts.append(fl)
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(S.obj(f"PL_Screw_{sx}{sy}", S.cyl_bm(0.0028, 0.0012, (sx * 0.027, sy * 0.027, T + 0.0006),
                                                             "Z", 24), M["nickel"]))
    # SB50 face (two mouths) in a raised grey bezel
    bz = S.obj("PL_Bezel", S.rbox((0.044, 0.024, 0.004), (0, 0.004, T + 0.002), 0.003, 2, 6), M["sb"])
    S.cut(bz, S.merge_bm([S.box_bm((0.0135, 0.009, 0.010), (sx * 0.0095, 0.004, T + 0.004)) for sx in (-1, 1)]),
          "PL_BezelMouth_cut")
    S.soften(bz, 0.0005, 2, 35)
    parts.append(bz)
    for k, sx in enumerate((-1, 1)):
        parts.append(S.obj(f"PL_Mouth{k}", S.box_bm((0.0135, 0.009, 0.0004), (sx * 0.0095, 0.004, T + 0.0005)),
                           M["hole"]))
        parts.append(S.obj(f"PL_MouthC{k}", S.box_bm((0.0095, 0.0012, 0.0008), (sx * 0.0095, 0.0015, T + 0.0010)),
                           M["nickel"]))
    # dust cap hinged at the back edge, flipped open and lying behind
    cap = S.obj("PL_CapPart", S.rbox((0.050, 0.030, 0.006), (0, 0.054, 0.003), 0.004, 2, 8), M["cap"])
    S.soften(cap, 0.0012, 3, 35)
    parts.append(cap)
    parts.append(S.obj("PL_Hinge", S.cyl_bm(0.0030, 0.024, (0, 0.037, 0.003), "X", 24), M["cap"]))
    # label strip at the front
    parts.append(S.plate("PL_Label", 0.050, 0.012, (0, -0.022, T), M["label"], facing="+Z", r=0.001))
    parts.append(S.text("PL_LabelTxt", "12 V  ASTRO", "segoeuib.ttf", 0.0042, (-0.022, -0.0235, T + 0.00025),
                        M["ink"], facing="+Z", extrude=0.00003))
    parts.append(S.text("PL_LabelA", "30 A", "segoeuib.ttf", 0.0042, (0.022, -0.0235, T + 0.00025), M["inkred"],
                        align="RIGHT", facing="+Z", extrude=0.00003))
    return parts


def place(parts, name, cable_end, ang_deg, zoff=0.0):
    """Put a connector built along +X so its cable end (x=0) sits at cable_end, front along ang_deg."""
    a = math.radians(ang_deg)
    S.group(name, parts, (cable_end[0], cable_end[1], zoff), (0, 0, a))
    return a


def coil(M, ends):
    random.seed(11)
    pts = []
    per = 16
    cx, cy = COIL_C
    turns = 7.0
    n = int(turns * per)
    for i in range(n + 1):
        a = 2 * math.pi * i / per - math.pi / 2
        k = i / per
        r = COIL_R + 0.010 * math.sin(2.7 * a + k) + random.uniform(-0.003, 0.003) - 0.011 * (int(k) % 2)
        z = CR + CR * 1.6 * (0.5 + 0.5 * math.sin(a * 2 + k * 1.3)) + 0.45 * CR * k
        pts.append((cx + r * math.cos(a), cy + r * 0.90 * math.sin(a), z))
    pts = pts[1:-1]
    S.tube("PL_Cable", ends[0] + pts + ends[1], CR, M["sheath"], res=6, bevel_res=4)
    # two hook-and-loop ties around the bundle
    for k, ang in enumerate((25, 200)):
        a = math.radians(ang)
        px, py = cx + (COIL_R - 0.005) * math.cos(a), cy + (COIL_R - 0.005) * 0.90 * math.sin(a)
        hgt = CR * 2 + CR * 1.6 + 0.45 * CR * turns + 0.004
        t = S.obj(f"PL_Tie{k}", S.rbox((0.052, 0.020, hgt), (0, 0, hgt / 2), 0.011, 1, 10), M["strap"])
        S.cut(t, S.rbox((0.048, 0.030, hgt - 0.004), (0, 0, hgt / 2), 0.009, 1, 10), f"PL_Tie{k}_cut")
        S.soften(t, 0.0006, 2, 35)
        t.location = (px, py, -0.0005)
        t.rotation_euler = (0, 0, a)


def build_model():
    S.clear_product()
    M = mats()
    S.group("PL_Outlet", outlet(M), (-0.160, -0.075, 0), (0, 0, math.radians(-12)))
    # lead SB50 plug at the front, facing the camera-left; XT60 end at the right
    sb_end, sb_ang = (-0.045, -0.085), -100
    xt_end, xt_ang = (0.185, -0.070), -25
    place(sb50("PL_SB", M), "PL_SBGrp", sb_end, sb_ang)
    place(xt60_male("PL_XT", M), "PL_XTGrp", xt_end, xt_ang)

    def lead(e, ang, back, zc):
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)
        p0 = (e[0] - ux * back, e[1] - uy * back, zc)
        return [p0, (p0[0] - ux * 0.030, p0[1] - uy * 0.030, CR + 0.001), (p0[0] - ux * 0.065, p0[1] - uy * 0.065, CR)]
    s = lead(sb_end, sb_ang, 0.036, 0.008)
    x = lead(xt_end, xt_ang, 0.040, 0.0040)
    coil(M, (s, x[::-1]))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, fill=0.78, elev_deg=30)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
