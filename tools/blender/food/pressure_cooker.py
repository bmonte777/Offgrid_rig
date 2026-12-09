"""Kuhn Rikon Duromatic Inox 5 L / 22 cm, hero model (item: data/items/food/pressure-cooker.json).

The item gives no size. One WebSearch (Galaxus listing, long-handle model): 44 x 25 x 22.5 cm overall; the
pot is 22 cm across. Modelled as the long-handle model: polished 18/10 stainless pot about 220 x 140 mm on
a thick encapsulated sandwich base, a domed lid that locks inside the rim, the black pot handle with the
lid handle closing over it (slider lock on top), a short helper handle opposite, and the spring valve on
the lid with its red indicator ring. Pot height, handle sections, valve size and slider colour are
estimates from maker photos. No logo.

Built from scripted geometry (tools/blender/cookware.py, added in B15). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/pressure_cooker.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, cookware as CW
for _m in (MAT, S, studio, CW):
    importlib.reload(_m)

ITEM = "pressure-cooker"
R = math.radians


def mats():
    return {
        "pot": CW.steel("PC_Pot", "satin", "#a4a6a8"),
        "base": CW.steel("PC_Base", "brushed", "#9a9c9e"),
        "lid": CW.steel("PC_Lid", "satin", "#acaeb0"),
        "chrome": MAT.metal("PC_Chrome", "#c8cacc", 0.08),
        "bake": MAT.plastic("PC_Bake", "#101112", 0.36, 1800, 0.04, 0.05),
        "red": MAT.plastic("PC_Red", "#a3150f", 0.3, 2000, 0.02),
        "slide": MAT.plastic("PC_Slide", "#2a2c2e", 0.45, 2000, 0.03),
    }


def bar(name, x0, x1, w0, w1, h0, h1, z, mat, n=14, droop=0.0, p=0.55):
    """Tapered rounded handle bar along +X (superellipse sections)."""
    rings = []
    for i in range(n + 1):
        u = i / n
        x = x0 + (x1 - x0) * u
        w = w0 + (w1 - w0) * u
        h = h0 + (h1 - h0) * u
        if u > 0.85:                                # rounded end
            k = math.sqrt(max(1 - ((u - 0.85) / 0.15) ** 2, 0.08))
            w, h = w * (0.55 + 0.45 * k), h * (0.55 + 0.45 * k)
        rings.append(S.superellipse(0, z - droop * u * u, w / 2, h / 2, 32, p, "YZ", x))
    ob = S.obj(name, S.loft_bm(rings), mat)
    S.soften(ob, 0.002, 3, 30)
    return ob


def build_model():
    S.clear_product()
    M = mats()
    parts = []
    r, h, zb = 0.110, 0.138, 0.0055
    base = S.obj("PC_Sandwich", S.lathe_bm([(0, 0), (0.093, 0), (0.0955, 0.0015), (0.0960, zb + 0.001),
                                             (0.0, zb + 0.001)], (0, 0, 0), 128), M["base"])
    S.sharpen(base, 40)
    parts.append(base)
    pot = S.obj("PC_Body", CW.vessel_bm(r - 0.004, r, h, 0.0012, 0.022, "round", center=(0, 0, zb)), M["pot"])
    S.sharpen(pot, 50)
    parts.append(pot)
    # lid locks just inside the rim; its rim edge sits proud by ~4 mm
    lid = S.obj("PC_Lid", CW.dome_lid_bm(r - 0.0025, 0.020, 0.010, 0.0012, step=0.008, center=(0, 0, zb + h - 0.006)),
                M["lid"])
    S.sharpen(lid, 50)
    parts.append(lid)
    lid_top = zb + h - 0.006 + 0.010 + 0.0012
    # pot handle (+X) and lid handle closing over it
    zh = zb + h - 0.008
    parts.append(bar("PC_PotHdl", r - 0.006, r + 0.190, 0.034, 0.032, 0.020, 0.024, zh, M["bake"], droop=0.004))
    br = S.obj("PC_Bracket", S.rbox((0.030, 0.036, 0.030), (r + 0.002, 0, zh - 0.004), 0.006, 1, 8), M["pot"])
    S.soften(br, 0.002, 3, 30)
    parts.append(br)
    lh = bar("PC_LidHdl", 0.040, r + 0.186, 0.030, 0.029, 0.016, 0.014, zh + 0.0175, M["bake"], droop=0.004)
    parts.append(lh)
    # lid handle arm: stainless strap from the lid to the handle
    arm = S.obj("PC_Arm", S.rbox((0.070, 0.026, 0.006), (0.075, 0, lid_top + 0.006), 0.004, 2, 6), M["chrome"])
    S.soften(arm, 0.0015, 3, 30)
    parts.append(arm)
    # slider lock on top of the lid handle
    sl = S.obj("PC_Slider", S.rbox((0.030, 0.016, 0.008), (r + 0.050, 0, zh + 0.0265), 0.005, 2, 6), M["slide"])
    S.soften(sl, 0.0015, 3, 30)
    parts.append(sl)
    for k in range(4):     # grip ribs on the slider
        rb = S.obj(f"PC_Rib{k}", S.rbox((0.0016, 0.012, 0.0016), (r + 0.040 + 0.0065 * k, 0, zh + 0.0305),
                                        0.0007, 1, 3), M["slide"])
        parts.append(rb)
    # helper handle (-X): short loop
    pts = [(-r + 0.004, -0.032, zh), (-r - 0.030, -0.030, zh + 0.002), (-r - 0.042, 0, zh + 0.003),
           (-r - 0.030, 0.030, zh + 0.002), (-r + 0.004, 0.032, zh)]
    hh = CW.wire("PC_Helper", pts, 0.0075, M["bake"])
    hh.scale = (1, 1, 0.75)
    parts.append(hh)
    # spring valve on the lid near the handle, red indicator ring
    vx = 0.050
    vz = zb + h - 0.006 + 0.010 + 0.0012 + 0.020 * (1 - (vx / (r - 0.0105)) ** 2)
    valve = S.obj("PC_Valve", S.lathe_bm([(0, 0), (0.017, 0), (0.0165, 0.004), (0.012, 0.007), (0.012, 0.020),
                                           (0.0105, 0.023), (0, 0.023)], (vx, 0, vz - 0.004), 64), M["chrome"])
    S.sharpen(valve, 40)
    parts.append(valve)
    ring = S.obj("PC_Ind", S.cyl_bm(0.0062, 0.006, (vx, 0, vz + 0.022), "Z", 48), M["red"])
    S.soften(ring, 0.0008, 2, 30)
    parts.append(ring)
    cap = S.obj("PC_IndCap", S.cyl_bm(0.0062, 0.003, (vx, 0, vz + 0.0265), "Z", 48), M["chrome"])
    S.soften(cap, 0.0008, 2, 30)
    parts.append(cap)
    # safety plug opposite the valve
    plug = S.obj("PC_Plug", S.lathe_bm([(0, 0), (0.007, 0), (0.007, 0.004), (0.005, 0.006), (0, 0.006)],
                                        (-0.055, 0.020, vz - 0.004), 32), M["chrome"])
    parts.append(plug)
    S.group("PC", parts, (0, 0, 0), (0, 0, R(12)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=22)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
