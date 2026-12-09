"""Food repacking kit, flat-lay hero (item: data/items/food/food-repack-kit.json).

Kit shown as an overhead-angle flat-lay (catalogue/DESIGN.md, "Kits and assemblies") of what the
pick lists: Mylar pouches with oxygen absorbers. Two empty 1-gallon pouches fanned at the back, a
filled and heat-sealed gallon pouch and a filled quart pouch with a write-on label, a sealed pack of
oxygen absorbers with three loose sachets, and a marker for labelling. Generic, unbranded. Sizes
are common retail sizes (no WebSearch): gallon pouch 254 x 356 mm, quart 203 x 305 mm, absorber
sachet 50 x 65 mm, absorber pack 130 x 170 mm. No outside assets: the metallised film is the
scripted foil material (tools/blender/soft.py) on pillowed shapes with wrinkle displacement;
nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/food_repack_kit.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, parts as P
for _m in (MAT, S, studio, SF, P):
    importlib.reload(_m)

ITEM = "food-repack-kit"
R = math.radians


def mats():
    return {
        "mylar": SF.foil("RK_Mylar", "#cfd2d5", 0.34),
        "mylar_seal": SF.crimp("RK_Seal", "#b9bcbf", 0.0010, 0.3, metallic=1.0),
        "sachet": SF.paper("RK_Sachet", "#f3f1ea", 0.8),
        "sachet_seal": SF.crimp("RK_SSeal", "#e9e6dd", 0.0010, 0.6),
        "film": SF.film("RK_Film", "#eef1f2", 0.12),
        "white_print": SF.paper("RK_Panel", "#f4f3ef"),
        "label": SF.paper("RK_Label", "#f6f5f0", 0.7),
        "ink": MAT.simple("RK_Ink", "#16171a", 0.5),
        "red": MAT.simple("RK_Red", "#b3241f", 0.5),
        "pen": MAT.plastic("RK_Pen", "#18191b", 0.4, 2600, 0.03),
        "pen_w": MAT.plastic("RK_PenW", "#e9e8e3", 0.4, 2600, 0.03),
    }


def flat_pouch(name, M, w, h, loc, rot_z):
    """Empty pouch lying flat: two thin film layers with the side seals and a tear notch line."""
    b = SF.pillow(f"{name}_Body", (w, h, 0.0016), (0, 0, 0.0008), 0.0008, M["mylar"], cuts=40, wr=0.0006,
                  wr_scale=0.05)
    seal = S.obj(f"{name}_Seal", S.box_bm((w, 0.012, 0.0004), (0, -h / 2 + 0.006, 0.0018)), M["mylar_seal"])
    return S.group(name, [b, seal], loc, (0, 0, rot_z))


def filled_pouch(name, M, w, h, t, loc, rot_z, label=None):
    """Filled, heat-sealed pouch lying flat: bulging foil pillow (lumpy contents), a flat
    crimped seal band across the top and a write-on label."""
    hb = h - 0.030
    # thin edges, fat middle: a bag, not a cushion
    tz = t * 0.36
    body = SF.pillow(f"{name}_Body", (w, hb, tz), (0, -0.015, tz / 2), tz * 0.45, M["mylar"], bulge=t * 0.34,
                     bulge_sides=0.002, cuts=56, sag=t * 0.05, wr=0.0028, wr_scale=0.035)
    top = SF.pillow(f"{name}_Top", (w * 0.97, 0.034, 0.003), (0, hb / 2 - 0.004, 0.0015), 0.0015, M["mylar"], cuts=20,
                    wr=0.0006, wr_scale=0.03)
    seal = S.obj(f"{name}_Seal", S.box_bm((w * 0.97, 0.010, 0.0006), (0, h / 2 - 0.017, 0.0032)), M["mylar_seal"])
    parts = [body, top, seal]
    if label:
        lb = SF.decal(f"{name}_Lab", w * 0.46, 0.060, (0, -0.010, t + 0.01), M["label"], body, 0.0004, cuts=10)
        parts.append(lb)
        for i, (txt, sz) in enumerate(label):
            tt = SF.ttext(f"{name}_T{i}", txt, sz, (0, 0.004 - i * 0.017, t + 0.01), M["ink"], font="segoeprb.ttf")
            SF.stick(tt, body, 0.0008)
            parts.append(tt)
    return S.group(name, parts, loc, (0, 0, rot_z))


def absorber(name, M, loc, rot_z):
    b = SF.sachet(name, 0.050, 0.065, 0.0045, (0, 0, 0), M["sachet"], M["sachet_seal"], seal=0.005)
    ts = [SF.ttext(f"{name}_T0", "OXYGEN", 0.0050, (0, 0.010, 0.006), M["ink"]),
          SF.ttext(f"{name}_T1", "ABSORBER", 0.0050, (0, 0.003, 0.006), M["ink"]),
          SF.ttext(f"{name}_T2", "300 cc", 0.0042, (0, -0.007, 0.006), M["red"]),
          SF.ttext(f"{name}_T3", "DO NOT EAT", 0.0030, (0, -0.016, 0.006), M["ink"], font="arial.ttf")]
    for t in ts:
        SF.stick(t, b, 0.0003)
        t.parent = b.parent
    b.parent.location = loc
    b.parent.rotation_euler = (0, 0, rot_z)
    return b.parent


def marker(M, loc, rot_z):
    body = S.obj("MK_Body", S.cyl_bm(0.0075, 0.110, (0, 0, 0), "X", 40), M["pen_w"])
    cap = S.obj("MK_Cap", S.cyl_bm(0.0082, 0.045, (0.074, 0, 0), "X", 40), M["pen"])
    clip = S.obj("MK_Clip", S.rbox((0.034, 0.003, 0.0025), (0.076, 0, 0.0090), 0.001, 2, 3), M["pen"])
    end = S.obj("MK_End", S.cyl_bm(0.0075, 0.006, (-0.058, 0, 0), "X", 40), M["pen"])
    for o in (body, cap, end):
        S.soften(o, 0.001, 2, 30)
    S.group("MK", [body, cap, clip, end], (loc[0], loc[1], 0.0082), (0, 0, rot_z))


def build_model():
    S.clear_product()
    M = mats()
    flat_pouch("EP1", M, 0.254, 0.356, (-0.120, 0.120, 0), R(-8))
    flat_pouch("EP2", M, 0.254, 0.356, (-0.060, 0.135, 0.0021), R(6))
    filled_pouch("FP1", M, 0.254, 0.300, 0.060, (0.120, 0.075, 0.0), R(-12),
                 label=[("RICE 4.5 kg", 0.013), ("12/2026", 0.011)])
    filled_pouch("FP2", M, 0.203, 0.240, 0.045, (-0.110, -0.135, 0.0), R(14),
                 label=[("LENTILS", 0.013), ("12/2026", 0.011)])
    bag, pnl = SF.ziplock("OXP", 0.130, 0.170, (0, 0, 0), M, rot_z=0.0, strip="#2a62b8")
    for i, (x, y, r) in enumerate(((-0.025, 0.010, 5), (0.022, -0.004, -8), (-0.012, -0.045, 12), (0.026, -0.052, -3))):
        a = absorber(f"OXI{i}", M, (x, y, 0.0004), R(r))
        a.parent = bag
    t = SF.ttext("OXP_T", "O2 ABSORBERS  x20", 0.0050, (0, 0.061, 0.0042), M["ink"], font="arialbd.ttf")
    t.parent = bag
    bag.location = (0.105, -0.135, 0)
    bag.rotation_euler = (0, 0, R(-6))
    absorber("OXL0", M, (0.215, -0.080, 0), R(18))
    absorber("OXL1", M, (0.240, -0.150, 0), R(-10))
    absorber("OXL2", M, (0.200, -0.205, 0), R(34))
    marker(M, (0.300, -0.010, 0), R(78))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
