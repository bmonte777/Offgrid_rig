"""Solo Stove Campfire wood-burning stove, hero model (item: data/items/food/twig-stove.json).

Sizes from the item: 178 mm across x 235 mm high with the pot stand, 1.0 kg, stainless. Modelled as the
double-wall gasifier: a brushed outer wall with a ring of round air inlets near the base, a rolled top
collar joining the inner wall, a ring of secondary-burn holes just under the collar inside, a perforated
fire grate low in the burn chamber, and the pot stand ring sitting on top with three inward supports.
Shown new (no heat tint or soot). Hole counts and sizes, the collar profile and the pot-stand tabs are
estimates from maker photos. No logo.

Built from scripted geometry (tools/blender/cookware.py, shapes.py; B15). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/twig_stove.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, cookware as CW
for _m in (MAT, S, studio, CW):
    importlib.reload(_m)

ITEM = "twig-stove"
R = math.radians
RO, RI = 0.089, 0.0745          # outer / inner wall radius
HO = 0.207                      # outer wall top


def mats():
    return {
        "out": CW.steel("SS_Out", "brushed", "#a2a4a6"),
        "in": CW.steel("SS_In", "satin", "#8d8f91"),
        "dark": MAT.simple("SS_Dark", "#0e0e0e", 0.8),
    }


def build_model():
    S.clear_product()
    M = mats()
    parts = []
    t = 0.0008
    # outer wall + base + rolled collar + inner wall as one lathed skin
    prof = [(0, 0.0), (RO - 0.006, 0.0), (RO - 0.001, 0.0012), (RO, 0.006), (RO, HO),
            (RO - 0.002, HO + 0.006), (RO - 0.007, HO + 0.009), (RI + 0.004, HO + 0.009), (RI + 0.0005, HO + 0.006),
            (RI, HO + 0.001), (RI, 0.030), (RI - t, 0.030), (RI - t, HO + 0.001), (RI + 0.0005 - t, HO + 0.006 + t),
            (RI + 0.004, HO + 0.009 - t), (RO - 0.007, HO + 0.009 - t), (RO - 0.002 - t, HO + 0.006 - t * 0.5),
            (RO - t, HO), (RO - t, 0.006), (RO - 0.001 - t, 0.0012 + t), (RO - 0.006, t), (0, t)]
    shell = S.obj("SS_Shell", S.lathe_bm(prof, (0, 0, 0), 160), M["out"])
    S.sharpen(shell, 50)
    parts.append(shell)
    # air inlets near the base: one merged cutter of 24 round holes
    holes = []
    for k in range(24):
        a = 2 * math.pi * (k + 0.5) / 24
        bm = S.cyl_bm(0.0068, 0.012, (0, 0, 0), "X", 28)
        from parts import _place
        _place(bm, (0, 0, a), ((RO) * math.cos(a), (RO) * math.sin(a), 0.026))
        holes.append(bm)
    S.cut(shell, S.merge_bm(holes), "SS_InletCut")
    # secondary-burn holes on the inner wall under the collar
    holes = []
    for k in range(36):
        a = 2 * math.pi * k / 36
        bm = S.cyl_bm(0.0034, 0.008, (0, 0, 0), "X", 20)
        from parts import _place
        _place(bm, (0, 0, a), (RI * math.cos(a), RI * math.sin(a), HO - 0.012))
        holes.append(bm)
    S.cut(shell, S.merge_bm(holes), "SS_SecondaryCut")
    # dark cavity between the walls (seen through the inlets), kept inside both skins
    import parts as P
    cav = S.obj("SS_Cavity", P.ring_bm(RO - 0.003, RI + 0.002, HO - 0.010, (0, 0, 0.005), 96), M["dark"])
    parts.append(cav)
    # fire grate: dished perforated disc low in the chamber
    gr = S.obj("SS_Grate", S.lathe_bm([(0, 0.032), (RI - 0.002, 0.034), (RI - 0.002, 0.036), (0, 0.034)],
                                      (0, 0, 0), 96), M["in"])
    parts.append(gr)
    for ring_r, n in ((0.012, 8), (0.026, 16), (0.040, 24), (0.054, 32), (0.066, 40)):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (n % 16 == 0)) / n
            d = S.obj(f"SS_GH{ring_r:.3f}_{k}", S.cyl_bm(0.0022, 0.0003, (ring_r * math.cos(a), ring_r * math.sin(a),
                                                                         0.0356), "Z", 12), M["dark"], smooth=False)
            parts.append(d)
    # pot stand on top: ring with three inward supports
    zs = HO + 0.009
    stand = S.obj("SS_Stand", S.lathe_bm([(RI + 0.0015, zs), (RO - 0.004, zs), (RO - 0.004, zs + 0.002),
                                          (RO - 0.0045, zs + 0.021), (RO - 0.0055, zs + 0.021),
                                          (RO - 0.006, zs + 0.004), (RI + 0.0015, zs + 0.004)], (0, 0, 0), 160,
                                         caps=False),
                  M["out"])
    S.sharpen(stand, 50)
    parts.append(stand)
    for k in range(3):
        a = R(30 + 120 * k)
        tab = S.obj(f"SS_Tab{k}", S.rbox((0.026, 0.014, 0.0022), (0, 0, 0), 0.003, 2, 4), M["out"])
        tab.location = ((RO - 0.017) * math.cos(a), (RO - 0.017) * math.sin(a), zs + 0.020)
        tab.rotation_euler = (0, 0, a)
        S.soften(tab, 0.0005, 2, 30)
        parts.append(tab)
    S.group("SS", parts, (0, 0, 0), (0, 0, R(8)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=28)
    studio.fit_frame(0.56, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
