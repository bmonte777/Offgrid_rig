"""Paediatric first-aid module, hero flat-lay (item: data/items/comms/paediatric-module.json).

An assembled module, not one product, so there is no size to look up; parts use typical sizes
(estimates): a zipped pouch about 160 x 110 x 45 mm in light blue, a SAM Junior splint rolled
(18 in / 46 x 11 cm splint, roll about 55 mm across), a 100 ml amber syrup bottle, a 5 ml oral
syringe, a 25 ml dosing cup, a digital stick thermometer, child-size plasters (56 x 19 mm),
oral-rehydration sachets, a child CPR pocket mask, children's sunglasses and the laminated card
with each child's weight, allergies and regular medicines. 0.5 kg (pick, estimate).
Shown as a flat-lay (DESIGN.md, kits). Packs are unbranded and the card shows blank fields
(no doses: the owner and a doctor decide). No outside assets: everything is scripted
(tools/blender/soft.py); nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/paediatric_module.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
import bmesh
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF
for _m in (MAT, S, studio, SF):
    importlib.reload(_m)

ITEM = "paediatric-module"
HAND = "Inkfree.ttf"


def mats():
    return {
        "pouch": MAT.fabric("PM_Pouch", "#3f86c6", 0.9, weave=2600, strength=0.35, sheen=0.25),
        "bind": MAT.fabric("PM_Bind", "#1d3550", 0.85, weave=3000, strength=0.25, sheen=0.2),
        "tape": MAT.fabric("PM_Tape", "#1d3550", 0.85, weave=3000, strength=0.25, sheen=0.2),
        "zip": MAT.threaded("PM_Zip", "#1e2a38", 0.45, 0.0011, "X"),
        "metal": MAT.metal("PM_Metal", "#6a6c6f", 0.35),
        "pull": MAT.rubber("PM_Pull", "#f0b323", 0.55),
        "white": MAT.simple("PM_White", MAT.srgb("#f1f0ec"), 0.5),
        "ink": MAT.simple("PM_Ink", MAT.srgb("#1a1a1c"), 0.5),
        "marker": MAT.simple("PM_Marker", MAT.srgb("#14213f"), 0.45),
        "red": MAT.simple("PM_Red", MAT.srgb("#c0221d"), 0.5),
        "card": SF.gloss_print("PM_Card", "#f6f5f1", 0.25, 0.6),
        "cardband": SF.gloss_print("PM_CardBand", "#e9a23b", 0.3, 0.6),
        "sam_o": MAT.fabric("PM_SamO", "#e8681c", 0.85, weave=900, strength=0.15, sheen=0.1),
        "sam_b": MAT.fabric("PM_SamB", "#2f5f9f", 0.85, weave=900, strength=0.15, sheen=0.1),
        "amber": MAT.clear_plastic("PM_Amber", "#7a3d0e", 0.06, 1.5),
        "capw": MAT.plastic("PM_CapW", "#f2f2ef", 0.4, 2600, 0.04),
        "clear": MAT.clear_plastic("PM_Clear", "#f4f6f7", 0.05, 1.49),
        "cupm": MAT.plastic("PM_CupM", "#e6eaea", 0.3, 2600, 0.02),
        "purple": MAT.plastic("PM_Purple", "#7d4fa8", 0.4, 2600, 0.03),
        "thermo": MAT.plastic("PM_Thermo", "#f3f3f1", 0.35, 2600, 0.03),
        "lcd": MAT.simple("PM_Lcd", MAT.srgb("#9aa39a"), 0.3),
        "tip": MAT.metal("PM_Tip", "#c9cbcd", 0.2),
        "sachet": SF.gloss_print("PM_Sachet", "#eef3f7", 0.3),
        "sseal": SF.crimp("PM_SSeal", "#e2e8ec", 0.0012, 0.35),
        "orange": MAT.simple("PM_Orange", MAT.srgb("#e07a1f"), 0.5),
        "pl1": MAT.fabric("PM_Pl1", "#f2a1b4", 0.8, weave=4000, strength=0.15, sheen=0.1),
        "pl2": MAT.fabric("PM_Pl2", "#8fd1c4", 0.8, weave=4000, strength=0.15, sheen=0.1),
        "pl3": MAT.fabric("PM_Pl3", "#f6d36b", 0.8, weave=4000, strength=0.15, sheen=0.1),
        "pad": MAT.fabric("PM_Pad", "#f6f3ee", 0.95, weave=6000, strength=0.3, sheen=0.0),
        "mask": MAT.clear_plastic("PM_Mask", "#eef3f6", 0.12, 1.49),
        "cushion": MAT.plastic("PM_Cushion", "#4aa3d9", 0.35, 2600, 0.02),
        "frame": MAT.plastic("PM_Frame", "#e0457b", 0.35, 2600, 0.03),
        "lens": MAT.clear_plastic("PM_Lens", "#2b2f36", 0.03, 1.55),
    }


def pouch(M, loc, rot):
    w, d, h = 0.160, 0.110, 0.045
    R = 0.016
    before = set(S.prod_coll().objects)
    body = SF.pillow("PM_Body", (w, d, h), (0, 0, h / 2), R, M["pouch"], bulge=0.006, bulge_sides=0.003, cuts=44,
                     wr=0.0014, wr_scale=0.02)
    zc = h * 0.55
    SF.zip_loop("PM", w / 2 + 0.002, d / 2 + 0.002, R, zc, M, teeth_r=0.0018, tape_w=0.007)
    for k, dz in enumerate((-0.0045, 0.0045)):
        S.tube(f"PM_Pipe{k}", SF.rrect_pts(w / 2 + 0.0018, d / 2 + 0.0018, R, zc + dz, 10), 0.0022, M["bind"],
               smooth_pts=False, res=2, bevel_res=4)
    SF.zip_pull("PM_PullA", (0.030, -d / 2 - 0.0055, zc), M, 0.0, -1, 0.024)
    SF.disc_decal("PM_Dot", 0.020, (-0.040, 0.006, h + 0.03), M["white"], body, 0.0004)
    SF.cross_decal("PM_Cross", 0.026, 0.009, (-0.040, 0.006, h + 0.03), M["red"], body, 0.0008)
    for nm, body_t, sz, y in (("PM_T1", "CHILD", 0.0130, 0.012), ("PM_T2", "FIRST AID", 0.0072, -0.006)):
        SF.stick(SF.ttext(nm, body_t, sz, (0.022, y, h + 0.03), M["white"], spacing=1.1), body, 0.0006)
    parts = [o for o in S.prod_coll().objects if o not in before and o.parent is None]
    S.group("PM_Pouch", parts, loc, (0, 0, rot))


def syringe(M, loc, rot):
    r, L = 0.0058, 0.072
    parts = [S.obj("SY_Barrel", S.cyl_bm(r, L, (L / 2, 0, 0), "X", 32), M["clear"]),
             S.obj("SY_Tip", S.cyl_bm(0.0028, 0.010, (L + 0.005, 0, 0), "X", 24, r2=0.0022), M["clear"]),
             S.obj("SY_Flange", S.rbox((0.003, 0.026, 0.013), (0.0, 0, 0), 0.004, 0, 4), M["clear"]),
             S.obj("SY_Plunger", S.cyl_bm(0.0045, 0.070, (-0.010, 0, 0), "X", 24), M["purple"]),
             S.obj("SY_Seal", S.cyl_bm(r - 0.0004, 0.006, (0.026, 0, 0), "X", 24), M["purple"]),
             S.obj("SY_Thumb", S.cyl_bm(0.009, 0.003, (-0.046, 0, 0), "X", 32), M["purple"])]
    for k in range(6):   # graduation marks on top
        parts.append(S.obj(f"SY_Mk{k}", S.box_bm((0.0005, 0.004 if k % 2 else 0.006, 0.0003),
                                                  (0.010 + k * 0.010, 0, r + 0.0001)), M["ink"]))
    S.group("SY", parts, (loc[0], loc[1], 0.0130 / 2 + 0.0002), (0, 0, rot))


def cup(M, loc):
    bm = S.lathe_bm([(0.0, 0.0), (0.016, 0.0), (0.0205, 0.031), (0.019, 0.031), (0.0148, 0.0015), (0.0, 0.0015)],
                    (0, 0, 0), 48)
    c = S.obj("CP_Cup", bm, M["cupm"])
    marks = []
    for k in range(3):
        z = 0.010 + k * 0.007
        rr = 0.016 + (0.0045 * z / 0.031)
        marks.append(S.obj(f"CP_Mk{k}", S.box_bm((0.008, 0.0004, 0.0006), (0, -rr - 0.0002, z)), M["ink"]))
    S.group("CP", [c] + marks, loc, (0, 0, math.radians(20)))


def thermometer(M, loc, rot):
    L = 0.125
    body = S.obj("TH_Body", S.rbox((L, 0.019, 0.010), (0, 0, 0.0055), 0.007, 0, 6), M["thermo"])
    S.soften(body, 0.0015, 3, 30)
    tip = S.obj("TH_Tip", S.cyl_bm(0.0025, 0.026, (L / 2 + 0.010, 0, 0.0055), "X", 24, r2=0.0021), M["thermo"])
    probe = S.obj("TH_Probe", S.cyl_bm(0.0023, 0.008, (L / 2 + 0.026, 0, 0.0055), "X", 24), M["tip"])
    lcd = S.obj("TH_Lcd", S.rbox((0.026, 0.011, 0.0006), (-0.012, 0, 0.0106), 0.0015, 2, 4), M["lcd"])
    btn = S.obj("TH_Btn", S.cyl_bm(0.0042, 0.0012, (-0.042, 0, 0.0106), "Z", 24), M["cushion"])
    t = SF.ttext("TH_Read", "37.2°", 0.0058, (-0.012, 0.0, 0.0111), M["ink"], font="arialbd.ttf")
    S.group("TH", [body, tip, probe, lcd, btn, t], loc, (0, 0, rot))


def plaster(name, M, mat, loc, rot):
    p = S.obj(name, S.rbox((0.056, 0.019, 0.0007), (0, 0, 0.00035), 0.0094, 2, 8), mat)
    pad = S.obj(f"{name}_Pad", S.rbox((0.020, 0.012, 0.0009), (0, 0, 0.0008), 0.002, 2, 4), M["pad"])
    S.group(f"{name}_G", [p, pad], loc, (0, 0, rot))


def cpr_mask(M, loc, rot):
    prof = [(0.0, 0.026), (0.010, 0.025), (0.022, 0.020), (0.032, 0.012), (0.036, 0.004), (0.037, 0.0)]
    bm = S.lathe_bm(list(reversed([(r, z) for r, z in prof])) + [(0.0, 0.0)], (0, 0, 0), 48)
    for v in bm.verts:
        v.co.y *= 0.78
    dome = S.obj("CM_Dome", bm, M["mask"])
    ring = S.obj("CM_Cush", S.lathe_bm([(0.031, 0.0), (0.039, 0.0), (0.040, 0.005), (0.035, 0.008), (0.030, 0.004)],
                                         (0, 0, 0), 48), M["cushion"])
    for v in ring.data.vertices:
        v.co.y *= 0.78
    valve = S.obj("CM_Valve", S.cyl_bm(0.0085, 0.016, (0, 0, 0.032), "Z", 32), M["white"])
    S.soften(valve, 0.001, 2, 30)
    S.group("CM", [dome, ring, valve], loc, (0, 0, rot))


def sunglasses(M, loc, rot):
    parts = []
    for k, sx in enumerate((-1, 1)):
        cx = sx * 0.028
        pts = [(cx + 0.024 * math.cos(2 * math.pi * i / 32), 0.019 * math.sin(2 * math.pi * i / 32), 0.0) for i in range(33)]
        f = S.tube(f"SG_Rim{k}", pts, 0.0026, M["frame"], smooth_pts=False, res=2, bevel_res=4)
        parts.append(f)
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, segments=32, radius=1.0)
        for v in bm.verts:
            v.co.x = cx + v.co.x * 0.0235
            v.co.y = v.co.y * 0.0185
        bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.0016)
        parts.append(S.obj(f"SG_Lens{k}", bm, M["lens"]))
        # folded temple arm lying back across the lenses
        arm = [(sx * 0.052, 0.006, 0.0), (sx * 0.056, 0.012, 0.004), (sx * 0.040, 0.016, 0.006),
               (-sx * 0.020, 0.016 + k * 0.003, 0.006 + k * 0.004), (-sx * 0.034, 0.010, 0.006 + k * 0.004)]
        parts.append(S.tube(f"SG_Arm{k}", arm, 0.0022, M["frame"], res=10, bevel_res=3))
    parts.append(S.tube("SG_Bridge", [(-0.006, 0.010, 0.0), (0.0, 0.013, 0.001), (0.006, 0.010, 0.0)], 0.0024,
                        M["frame"], res=8, bevel_res=3))
    g = S.group("SG", parts, (loc[0], loc[1], 0.0028), (0, 0, rot))


def child_card(M, loc, rot):
    card = SF.label("CC_Card", 0.086, 0.054, loc, M["card"], rot, r=0.003)
    band = S.plate("CC_Band", 0.086, 0.012, (0, 0.021, 0.0002), M["cardband"], facing="+Z", thick=0.0001)
    band.parent = card
    items = [SF.ttext("CC_T", "CHILD CARD", 0.0058, (-0.039, 0.0195, 0.0004), M["ink"], align="LEFT")]
    rows = [("Name", "Ana"), ("Weight", "18 kg"), ("Allergies", "none known"), ("Meds", "none")]
    for i, (k, v) in enumerate(rows):
        y = 0.004 - i * 0.0095
        items.append(SF.ttext(f"CC_K{i}", k, 0.0040, (-0.039, y, 0.0003), M["ink"], font="arial.ttf", align="LEFT"))
        items.append(SF.ttext(f"CC_V{i}", v, 0.0056, (-0.012, y, 0.0003), M["marker"], font=HAND, align="LEFT"))
        items.append(S.obj(f"CC_Ln{i}", S.box_bm((0.050, 0.0003, 0.0001), (0.012, y - 0.0022, 0.0002)), M["ink"]))
    for o in items:
        o.parent = card


def build_model():
    S.clear_product()
    M = mats()
    pouch(M, (-0.250, 0.040, 0), math.radians(-4))
    # SAM Junior splint, rolled, with a short tail
    SF.rolled_splint("PM_Sam", 0.110, 0.012, 2.4, 0.0042, (-0.250, -0.110, 0), M["sam_o"], M["sam_b"],
                     math.radians(90), gap=0.0008)
    # syrup bottle lying down, syringe and dosing cup
    b, c, g = SF.bottle("PM_Syrup", 0.022, 0.092, (0, 0, 0), M["amber"], M["capw"],
                        rot=(0, math.radians(90), math.radians(-4)))
    lab = S.obj("PM_SyLab", S.cyl_bm(0.0223, 0.040, (0, 0, 0.032), "Z", 48), M["card"])
    lab.parent = g
    g.location = (-0.120, 0.065, 0.0222)
    syringe(M, (-0.110, 0.008, 0), math.radians(-6))
    cup(M, (-0.020, 0.070, 0))
    thermometer(M, (-0.080, -0.040, 0), math.radians(4))
    # ORS sachets
    for k in range(2):
        sb = SF.sachet(f"PM_Ors{k}", 0.075, 0.042, 0.004, (0.0, 0.0, 0.0), M["sachet"], M["sseal"], seal=0.004)
        band = SF.decal(f"PM_Ors{k}_B", 0.050, 0.010, (0, 0, 0.03), M["orange"], sb, 0.0003, cuts=4)
        band.parent = sb.parent
        sb.parent.location = (-0.095 + k * 0.012, -0.105 - k * 0.014, k * 0.0045)
        sb.parent.rotation_euler = (0, 0, math.radians(-8 + k * 14))
    # plasters fanned out
    for k, mat in enumerate(("pl1", "pl2", "pl3", "pl1", "pl2")):
        plaster(f"PM_Pl{k}", M, M[mat], (0.040 + k * 0.006, 0.000 - k * 0.022, k * 0.0012), math.radians(15 - k * 8))
    cpr_mask(M, (0.070, 0.070, 0), math.radians(10))
    sunglasses(M, (0.150, -0.020, 0), math.radians(-12))
    child_card(M, (0.140, -0.100, 0.0), math.radians(5))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    S.group("PM_Layout", [o for o in S.prod_coll().objects if o.parent is None], (0, 0, 0), (0, 0, math.radians(6)))
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
