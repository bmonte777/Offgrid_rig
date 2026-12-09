"""Fluid spares, flat-lay hero (item: data/items/recovery/spares-fluids.json).

Kit shown as an overhead-angle flat-lay (catalogue/DESIGN.md, "Kits and assemblies") of what the
pick lists, as generic unbranded containers: 2 L of pink long-life coolant in a translucent jug
(fill line visible), 2 L of ATF WS in a black jug, a 1 L gear-oil bottle with a nozzle cap standing
in for the 1.5 L of 75W-85 GL-5, a 0.5 L brake-fluid bottle and a parts bag of crush washers with
the transfer-case plug. Coolant type and brake-fluid grade are not sourced, so their labels name
no spec. Sizes are estimates (no WebSearch): 2 L jugs about 140 x 85 x 270 mm, gear-oil bottle
85 x 55 x 230 mm, brake-fluid bottle 70 mm across x 150 mm, washers 12-24 mm. No outside assets:
scripted with tools/blender/parts.py and soft.py; nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/spares_fluids.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, parts as P
for _m in (MAT, S, studio, SF, P):
    importlib.reload(_m)

ITEM = "spares-fluids"


def filled_hdpe(name, fluid, empty, z_fill):
    """Translucent HDPE with the liquid colour below z_fill (object space) and milky white above."""
    m, n, l, b = MAT.principled(name)
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sep.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "LINEAR"
    e = ramp.color_ramp.elements
    e[0].position, e[1].position = 0.0, 1.0
    e[0].color, e[1].color = MAT._col(fluid), MAT._col(empty)
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = z_fill - 0.002
    mr.inputs["From Max"].default_value = z_fill + 0.002
    l.new(sep.outputs["Z"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.38
    b.inputs["Subsurface Weight"].default_value = 0.35
    b.inputs["Subsurface Radius"].default_value = (0.01, 0.006, 0.006)
    b.inputs["Subsurface Scale"].default_value = 0.5
    MAT._noise_bump(n, l, b, 1800, 0.04, 0.0003)
    return m


def mats():
    return {
        "cool": filled_hdpe("FL_Coolant", "#e46a9a", "#ecebe6", 0.205),
        "coolcap": MAT.plastic("FL_CoolCap", "#d94f86", 0.4, 2600, 0.04),
        "black": MAT.plastic("FL_Black", "#1e1f22", 0.42, 1800, 0.05),
        "red": MAT.plastic("FL_RedCap", "#b3212a", 0.4, 2600, 0.04),
        "gear": MAT.plastic("FL_Gear", "#3b4046", 0.42, 1800, 0.05),
        "nozzle": MAT.plastic("FL_Nozzle", "#e1e1dc", 0.38, 2600, 0.03),
        "brake": MAT.plastic("FL_Brake", "#eceae2", 0.36, 1800, 0.04),
        "bcap": MAT.plastic("FL_BCap", "#2b2d30", 0.4, 2600, 0.04),
        "lab_w": SF.gloss_print("FL_LabW", "#f3f2ed", 0.35, 0.2),
        "lab_p": SF.gloss_print("FL_LabP", "#d94f86", 0.35, 0.2),
        "lab_r": SF.gloss_print("FL_LabR", "#b3212a", 0.35, 0.2),
        "lab_g": SF.gloss_print("FL_LabG", "#3d6fb0", 0.35, 0.2),
        "lab_y": SF.gloss_print("FL_LabY", "#e5b52e", 0.35, 0.2),
        "ink": MAT.simple("FL_Ink", "#16171a", 0.5),
        "white": MAT.simple("FL_White", "#f4f4f0", 0.45),
        "copper": MAT.metal("FL_Copper", "#c27a4e", 0.3),
        "alu": MAT.metal("FL_Alu", "#c6c8ca", 0.28),
        "steel": MAT.metal("FL_Steel", "#8d9195", 0.32),
        "thread": MAT.threaded("FL_Thread", "#8d9195", 0.32, 0.0015, "Z"),
        "film": SF.film("FL_Film", "#eef1f2", 0.12),
        "white_print": SF.paper("FL_Panel", "#f4f3ef"),
    }


def front_text(g, d, items):
    """items: (name, text, size, x, z, material, font) printed on the jug's flat front face."""
    for nm, body, size, x, z, mat, font in items:
        t = SF.ttext(nm, body, size, (x, -d / 2 - 0.0006, z), mat, font=font)
        t.rotation_euler = (math.radians(90), 0, 0)
        t.parent = g


def coolant(M, loc, rot_z):
    w, d, h = 0.140, 0.085, 0.270
    body, g = P.jug("CL", w, d, h, (0, 0, 0), M["cool"], M["coolcap"], neck_r=0.019, neck_at=(-0.45, -0.25))
    lab = P.front_label("CL_Lab", w * 0.80, 0.085, 0.085, d, M["lab_w"])
    band = S.plate("CL_Band", w * 0.80, 0.018, (0, -d / 2 - 0.0004, 0.115), M["lab_p"], facing="-Y", thick=0.0001)
    for o in (lab, band):
        o.parent = g
    front_text(g, d, [("CL_T0", "COOLANT", 0.0075, 0, 0.115, M["white"], "arialbd.ttf"),
                      ("CL_T1", "LONG LIFE", 0.016, 0, 0.088, M["ink"], "ariblk.ttf"),
                      ("CL_T2", "PRE-MIXED  ·  READY TO USE", 0.0060, 0, 0.070, M["ink"], "arial.ttf"),
                      ("CL_T3", "2 L", 0.0090, 0.040, 0.052, M["ink"], "arialbd.ttf")])
    g.location, g.rotation_euler = loc, (0, 0, rot_z)


def atf(M, loc, rot_z):
    w, d, h = 0.135, 0.080, 0.265
    body, g = P.jug("AT", w, d, h, (0, 0, 0), M["black"], M["red"], neck_r=0.018, neck_at=(-0.45, -0.25))
    lab = P.front_label("AT_Lab", w * 0.80, 0.105, 0.100, d, M["lab_w"])
    band = S.plate("AT_Band", w * 0.80, 0.020, (0, -d / 2 - 0.0004, 0.140), M["lab_r"], facing="-Y", thick=0.0001)
    for o in (lab, band):
        o.parent = g
    front_text(g, d, [("AT_T0", "AUTOMATIC TRANSMISSION FLUID", 0.0050, 0, 0.140, M["white"], "arialbd.ttf"),
                      ("AT_T1", "ATF WS", 0.022, 0, 0.108, M["ink"], "ariblk.ttf"),
                      ("AT_T2", "GEARBOX  ·  TRANSFER CASE", 0.0055, 0, 0.083, M["ink"], "arial.ttf"),
                      ("AT_T3", "2 L", 0.0090, 0.038, 0.062, M["ink"], "arialbd.ttf")])
    g.location, g.rotation_euler = loc, (0, 0, rot_z)


def gear_oil(M, loc, rot_z):
    w, d, h = 0.085, 0.055, 0.205
    body, g = P.jug("GO", w, d, h, (0, 0, 0), M["gear"], M["nozzle"], neck_r=0.014, neck_at=(0.0, 0.0),
                    handle=False, shoulder=0.16, cap_h=0.020, p=0.45)
    # long dispensing nozzle on the cap
    zc = h - 0.020 - 0.014 + 0.013 + 0.020
    nz = S.obj("GO_Nozzle", S.lathe_bm([(0, 0), (0.008, 0), (0.0055, 0.022), (0.0032, 0.040), (0.0022, 0.046),
                                         (0, 0.046)], (0, 0, zc - 0.001), 32), M["nozzle"])
    nz.parent = g
    lab = P.front_label("GO_Lab", w * 0.82, 0.090, 0.080, d, M["lab_w"])
    band = S.plate("GO_Band", w * 0.82, 0.016, (0, -d / 2 - 0.0004, 0.113), M["lab_g"], facing="-Y", thick=0.0001)
    for o in (lab, band):
        o.parent = g
    front_text(g, d, [("GO_T0", "GEAR OIL", 0.0062, 0, 0.113, M["white"], "arialbd.ttf"),
                      ("GO_T1", "75W-85", 0.015, 0, 0.090, M["ink"], "ariblk.ttf"),
                      ("GO_T2", "API GL-5", 0.0065, 0, 0.073, M["ink"], "arialbd.ttf"),
                      ("GO_T3", "1 L", 0.0070, 0.024, 0.054, M["ink"], "arialbd.ttf")])
    g.location, g.rotation_euler = loc, (0, 0, rot_z)


def brake(M, loc):
    r, h = 0.035, 0.150
    b, c, g = SF.bottle("BF", r, h, (0, 0, 0), M["brake"], M["bcap"], cap_h=0.026, neck=0.55, shoulder=0.22)
    lab = P.band_label("BF_Lab", r, 0.060, 0.025, M["lab_w"], arc_deg=230)
    band = P.band_label("BF_Band", r + 0.0002, 0.014, 0.068, M["lab_y"], arc_deg=230)
    t1 = S.text("BF_T1", "BRAKE", "ariblk.ttf", 0.012, (0, -r - 0.0006, 0.052), M["ink"], align="CENTER",
                extrude=0.00005, facing="-Y", valign="CENTER")
    t2 = S.text("BF_T2", "FLUID", "ariblk.ttf", 0.012, (0, -r - 0.0006, 0.038), M["ink"], align="CENTER",
                extrude=0.00005, facing="-Y", valign="CENTER")
    t3 = S.text("BF_T3", "500 ml", "arialbd.ttf", 0.0060, (0, -r - 0.0006, 0.075), M["ink"], align="CENTER",
                extrude=0.00005, facing="-Y", valign="CENTER")
    ts = [S.wrap_cyl(t, r + 0.0006) for t in (t1, t2, t3)]
    for o in [lab, band] + ts:
        o.parent = g
    g.location = loc


def washers(M, loc, rot_z):
    bag, pnl = SF.ziplock("CW_Bag", 0.110, 0.090, (0, 0, 0), M, rot_z=0.0, strip="#2a62b8")
    pos = [(-0.036, -0.004), (-0.020, -0.018), (-0.004, -0.004), (0.012, -0.020)]
    for i, (x, y) in enumerate(pos):          # 12157-10010 x4 (aluminium)
        g = P.washer(f"CW{i}", 0.0100, 0.0066, 0.0018, (x, y, 0.0004), M["alu"])
        g.parent = bag
    g = P.washer("CW24", 0.0165, 0.0122, 0.0020, (0.032, 0.000, 0.0004), M["copper"])   # 90430-24017
    g.parent = bag
    g = P.washer("CW12", 0.0095, 0.0062, 0.0018, (0.032, -0.026, 0.0004), M["copper"])  # 90430-12008
    g.parent = bag
    # transfer-case plug 36136-0C020: hex head with a short threaded stub, lying flat
    hd = S.obj("TP_Head", S.hex_bm(0.0098, 0.007, (0, 0, 0.0035)), M["steel"])
    S.soften(hd, 0.0004, 2, 30)
    th = S.obj("TP_Thread", S.cyl_bm(0.0090, 0.012, (0, 0, 0.0130), "Z", 32), M["thread"])
    plug = S.group("TP", [hd, th], (-0.072, -0.010, 0.0), (0, math.radians(90), math.radians(15)))
    plug.location.z = 0.0098
    t = SF.ttext("CW_T", "CRUSH WASHERS", 0.0042, (0, 0.0215, 0.0042), M["ink"], font="arialbd.ttf")
    t.parent = bag
    S.group("CW_All", [bag, plug], loc, (0, 0, rot_z))


def build_model():
    S.clear_product()
    M = mats()
    coolant(M, (-0.165, 0.050, 0), math.radians(6))
    atf(M, (-0.010, 0.075, 0), math.radians(-3))
    gear_oil(M, (0.125, 0.045, 0), math.radians(-10))
    brake(M, (0.215, -0.025, 0))
    washers(M, (-0.030, -0.105, 0), math.radians(-6))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=35)
    studio.fit_frame(0.76, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
