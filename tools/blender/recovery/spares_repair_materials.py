"""Repair materials, flat-lay hero (item: data/items/recovery/spares-repair-materials.json).

Kit shown as an overhead-angle flat-lay (catalogue/DESIGN.md, "Kits and assemblies") of a
representative selection of what the item lists (the full list is on the page): self-amalgamating,
duct and electrical tape, a coil of 8 mm fuel hose and a piece of 19 mm heater hose with worm-drive
clamps, an epoxy putty stick, a two-part steel epoxy (twin tubes), super glue, RTV, blue thread
locker, a 200 ml penetrant can, black and stainless cable ties, steel tie wire, 1.5 and 4 mm2 wire
on spools, heat-shrink, an organiser of M6-M12 bolts, nuts and washers, a shop rag and a funnel.
All generic and unbranded. Sizes are estimates from common retail sizes (no WebSearch): duct tape
48 mm x 110 mm roll, electrical tape 19 mm, penetrant can 52 x 150 mm, organiser 170 x 110 x 30 mm.
No outside assets: scripted with tools/blender/parts.py and soft.py; nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/spares_repair_materials.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, parts as P
for _m in (MAT, S, studio, SF, P):
    importlib.reload(_m)

ITEM = "spares-repair-materials"
R = math.radians


def mats():
    return {
        "duct": MAT.fabric("RM_Duct", "#a7aaad", 0.45, weave=1400, strength=0.2, sheen=0.1),
        "core": SF.paper("RM_Core", "#b48a5a", 0.8),
        "black_tape": MAT.plastic("RM_BTape", "#151617", 0.35, 2600, 0.02),
        "red_tape": MAT.plastic("RM_RTape", "#b51e22", 0.35, 2600, 0.02),
        "sa_tape": MAT.rubber("RM_SATape", "#1c1d1e", 0.55),
        "pcore": MAT.plastic("RM_PCore", "#e8e7e2", 0.4, 2600, 0.03),
        "hose": MAT.rubber("RM_Hose", "#1a1a1b", 0.6),
        "heater": P.ribbed_rubber("RM_Heater", "#1d1d1e", 0.004, "X", 0.7, 0.15),
        "steel": MAT.metal("RM_Steel", "#c6c9cc", 0.25),
        "screw": MAT.metal("RM_Screw", "#9ea2a6", 0.3),
        "putty": MAT.plastic("RM_Putty", "#8f969b", 0.7, 1500, 0.08),
        "putty_band": SF.gloss_print("RM_PuttyBand", "#2c5aa0", 0.35, 0.2),
        "tube_w": MAT.metal("RM_TubeW", "#d9d9d6", 0.35),
        "tube_k": MAT.metal("RM_TubeK", "#2a2b2d", 0.38),
        "cap_r": MAT.plastic("RM_CapR", "#b51e22", 0.4, 2600, 0.03),
        "cap_k": MAT.plastic("RM_CapK", "#18191b", 0.4, 2600, 0.03),
        "cap_w": MAT.plastic("RM_CapW", "#ecebe6", 0.4, 2600, 0.03),
        "crimp": MAT.metal("RM_Crimp", "#b9bcbf", 0.3),
        "rtv": MAT.metal("RM_RTV", "#3f4043", 0.38),
        "blue": P.tinted_plastic("RM_Blue", "#2457b8", 0.25, 0.4),
        "can": MAT.metal("RM_Can", "#c43a24", 0.3),
        "can_top": MAT.metal("RM_CanTop", "#c5c8cb", 0.25),
        "can_cap": MAT.plastic("RM_CanCap", "#e8e7e2", 0.4, 2600, 0.03),
        "label": SF.gloss_print("RM_Label", "#f3f2ed", 0.35, 0.2),
        "ink": MAT.simple("RM_Ink", "#16171a", 0.5),
        "white": MAT.simple("RM_White", "#f4f4f0", 0.45),
        "tie_k": MAT.plastic("RM_TieK", "#141516", 0.4, 2600, 0.03),
        "wire": MAT.metal("RM_Wire", "#7d8186", 0.35),
        "spool": MAT.plastic("RM_Spool", "#2a2b2d", 0.45, 2600, 0.03),
        "wire_r": MAT.plastic("RM_WireR", "#c0272d", 0.35, 2600, 0.02),
        "wire_k": MAT.plastic("RM_WireK", "#1a1b1c", 0.35, 2600, 0.02),
        "shrink_k": MAT.plastic("RM_ShrK", "#1b1c1d", 0.5, 2600, 0.03),
        "shrink_r": MAT.plastic("RM_ShrR", "#b8262b", 0.5, 2600, 0.03),
        "shrink_y": MAT.plastic("RM_ShrY", "#e2b829", 0.5, 2600, 0.03),
        "box": P.tinted_plastic("RM_Box", "#e9eef0", 0.18, 0.75),
        "zinc": MAT.metal("RM_Zinc", "#c9c6b4", 0.3),
        "thread": MAT.threaded("RM_Thread", "#c9c6b4", 0.3, 0.00125, "X"),
        "rag": MAT.fabric("RM_Rag", "#b8322c", 0.95, weave=5000, strength=0.4, sheen=0.3),
        "funnel": MAT.plastic("RM_Funnel", "#e2b62a", 0.4, 2600, 0.03),
    }


def tapes(M):
    P.tape_roll("DUCT", 0.055, 0.038, 0.048, (-0.300, 0.150, 0), M["duct"], M["core"], tail=0.04)
    P.tape_roll("SA1", 0.034, 0.019, 0.025, (0.105, 0.010, 0), M["sa_tape"], M["pcore"])
    P.tape_roll("ET1", 0.028, 0.019, 0.019, (0.185, 0.030, 0), M["black_tape"], M["pcore"])
    P.tape_roll("ET2", 0.026, 0.019, 0.019, (0.170, -0.035, 0), M["red_tape"], M["pcore"], rot=(0, 0, R(30)))


def hoses(M):
    pts = P.coil_pts((0, 0), 0.040, 2.2, 0.0075, start_deg=0, lead_out=0.06)
    h = P.hose("FUEL_H", pts, 0.0075, 0.0040, M["hose"], res=6)
    S.group("FUEL", [h], (-0.250, 0.010, 0), (0, 0, R(10)))
    hh = P.hose("HEAT_H", [(-0.13, 0, 0.0145), (0.13, 0, 0.0145)], 0.0145, 0.0098, M["heater"], smooth_pts=False)
    S.group("HEAT", [hh], (-0.250, -0.145, 0), (0, 0, R(-12)))
    for i, (r, x, y) in enumerate(((0.016, -0.115, -0.090), (0.012, -0.075, -0.125), (0.0095, -0.110, -0.150))):
        P.worm_clamp(f"CLP{i}", r, 0.009, (x, y, 0), M["steel"], M["screw"], rot=(0, 0, R(40 * i - 20)))


def adhesives(M):
    # epoxy putty stick in its sleeve
    st = S.obj("PUT_Stick", S.cyl_bm(0.013, 0.110, (0, 0, 0), "X", 32), M["putty"])
    S.soften(st, 0.002, 3, 30)
    band = S.obj("PUT_Band", S.cyl_bm(0.0133, 0.060, (0, 0, 0), "X", 32), M["putty_band"])
    S.group("PUT", [st, band], (0.320, 0.070, 0.013), (0, 0, R(80)))
    # two-part steel epoxy twin tubes
    SF.squeeze_tube("EPX_A", 0.009, 0.080, (0.255, -0.040, 0), M["tube_k"], M["cap_k"], M["crimp"], rot_z=R(96))
    SF.squeeze_tube("EPX_B", 0.009, 0.080, (0.278, -0.042, 0), M["tube_w"], M["cap_r"], M["crimp"], rot_z=R(94))
    SF.squeeze_tube("RTV", 0.014, 0.110, (0.345, -0.050, 0), M["rtv"], M["cap_r"], M["crimp"], rot_z=R(84))
    SF.squeeze_tube("GLUE", 0.005, 0.040, (0.225, -0.115, 0), M["tube_w"], M["cap_w"], M["crimp"], rot_z=R(20))
    # blue thread locker bottle standing
    b, c, g = SF.bottle("TL", 0.012, 0.055, (0.300, -0.140, 0), M["blue"], M["cap_r"], cap_h=0.018, neck=0.5)
    # penetrant can lying on its side
    can = P.spray_can("PEN", 0.026, 0.150, (0, 0, 0), M["can"], M["can_cap"], M["can_top"])
    lab = P.band_label("PEN_Lab", 0.026, 0.070, 0.035, M["label"], arc_deg=200)
    t1 = S.text("PEN_T1", "PENETRATING", "ariblk.ttf", 0.0085, (0, -0.0266, 0.080), M["ink"], align="CENTER",
                extrude=0.00005, facing="-Y", valign="CENTER")
    t2 = S.text("PEN_T2", "OIL  200 ml", "arialbd.ttf", 0.0075, (0, -0.0266, 0.062), M["ink"], align="CENTER",
                extrude=0.00005, facing="-Y", valign="CENTER")
    for o in [lab] + [S.wrap_cyl(t, 0.0266) for t in (t1, t2)]:
        o.parent = can
    can.rotation_euler = (R(-90), 0, R(-90))
    can.location = (0.020, 0.170, 0.026)


def ties_wire(M):
    for i in range(7):
        P.cable_tie(f"TIE{i}", 0.200, 0.0048, (-0.060 + i * 0.0012, -0.090 - i * 0.0062, 0), M["tie_k"],
                    rot_z=R(-10 + i * 0.6), curl=0.0)
    for i in range(3):
        P.cable_tie(f"TIS{i}", 0.150, 0.0046, (-0.040 + i * 0.006, -0.150 - i * 0.004, 0), M["steel"], rot_z=R(4 + i * 4))
    P.wire_coil("TWIRE", 0.030, 9, 0.0006, (0.075, -0.150, 0), M["wire"], spread=0.0015)
    P.spool("SPR", 0.026, 0.022, 0.011, 0.030, (0.230, 0.115, 0), M["spool"], M["wire_r"])
    P.spool("SPK", 0.026, 0.023, 0.011, 0.030, (0.170, 0.135, 0), M["spool"], M["wire_k"])
    for i, (k, r, ln) in enumerate((("shrink_k", 0.0035, 0.07), ("shrink_r", 0.0048, 0.07), ("shrink_y", 0.0028, 0.07),
                                    ("shrink_k", 0.0060, 0.07))):
        h = P.hose(f"SHR{i}", [(0, 0, r), (ln, 0, r)], r, r * 0.85, M[k], smooth_pts=False)
        S.group(f"SHRG{i}", [h], (0.115 + i * 0.004, -0.085 - i * 0.012, 0), (0, 0, R(-5 + 4 * i)))


def fasteners(M):
    box, cells, (cw, cd) = P.organiser("ORG", (0.170, 0.110, 0.030), 4, 2, (0, 0, 0), M["box"])
    fl = 0.0021
    kids = [box]
    spec = [(0.006, 0.025), (0.008, 0.030), (0.010, 0.035), (0.012, 0.040)]
    for i, (d, ln) in enumerate(spec):          # back row: bolts
        x, y = cells[4 + i]
        for k in range(2):
            kids.append(P.bolt(f"BLT{i}{k}", d, ln, (x - ln / 2 + 0.004, y - 0.010 + k * 0.018, fl), M["zinc"], M["thread"],
                               rot=(0, 0, R(-6 + 12 * k))))
    for i, (d, ln) in enumerate(spec):          # front row: nuts and washers
        x, y = cells[i]
        af = {0.006: 0.010, 0.008: 0.013, 0.010: 0.016, 0.012: 0.018}[d]
        for k in range(2):
            kids.append(P.nut(f"NUT{i}{k}", af, d * 0.8, (x - 0.008 + k * 0.014, y + 0.010, fl), M["zinc"]))
        kids.append(P.washer(f"WSH{i}", d * 1.0, d * 0.54, 0.0015, (x - 0.002, y - 0.012, fl), M["zinc"]))
    S.group("ORG_All", kids, (-0.045, 0.040, 0), (0, 0, R(-4)))


def rag_funnel(M):
    rag = SF.pillow("RAG", (0.150, 0.110, 0.012), (0, 0, 0.006), 0.005, M["rag"], bulge=0.002, cuts=48, wr=0.003,
                    wr_scale=0.018)
    rag.location = (-0.130, 0.160, 0)
    rag.rotation_euler = (0, 0, R(6))
    # funnel standing on its rim, spout up
    prof = [(0.060, 0.0), (0.058, 0.0), (0.0045, 0.067), (0.0045, 0.117), (0.0060, 0.117), (0.0060, 0.067),
            (0.0615, 0.0015)]
    fn = S.obj("FUN", S.lathe_bm(prof, (0, 0, 0), 64), M["funnel"])
    fn.location = (0.400, 0.120, 0)


def build_model():
    S.clear_product()
    M = mats()
    tapes(M)
    hoses(M)
    adhesives(M)
    ties_wire(M)
    fasteners(M)
    rag_funnel(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.9)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
