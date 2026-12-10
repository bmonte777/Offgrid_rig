"""Personal purifier bottle, hero model (item: data/items/water/grayl-geopress.json).

Grayl GeoPress Purifier, 0.45 kg, 710 ml (item; no dimensions given). Shape and sizes are estimates
from maker photos as remembered: an outer cup about 85 mm across and 200 mm tall in translucent smoked
plastic with a grippy rubber base band; the inner press lifted out about 60 mm, as before a press,
showing its clear body, the dark purifier cartridge at its foot seen through the outer cup, and the
grey lid with its flip-up drinking cap and fold-down carry loop. Colour shown is a neutral smoke
(the bottle is sold in several colours). No logo or printing.

Built from scripted geometry (cookware.py vessel_bm, shapes.py, materials.py, parts.py tinted
plastic, lights.py lens material). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/grayl_geopress.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, cookware as CW, parts as P, lights as L
for _m in (MAT, S, studio, CW, P, L):
    importlib.reload(_m)

ITEM = "grayl-geopress"
R = math.radians
HO = 0.200          # outer cup height
LIFT = 0.060        # press lifted above its pressed position
RO = 0.0425


def mats():
    return {
        "outer": P.tinted_plastic("GP_Outer", "#56676a", 0.12, 0.92),
        "inner": L.lens_material("GP_Inner", "#e9eff1", 0.08, 1.5),
        "rubber": MAT.rubber("GP_Base", "#1d1f21", 0.8),
        "lid": MAT.plastic("GP_Lid", "#3b3e42", 0.40, 2600, 0.03),
        "lid_d": MAT.plastic("GP_LidDark", "#18191b", 0.40, 2600, 0.03),
        "cart": MAT.plastic("GP_Cartridge", "#2b2d30", 0.5, 2600, 0.05),
        "white": MAT.plastic("GP_White", "#d9dad6", 0.40, 2600, 0.03),
        "loop": MAT.plastic("GP_Loop", "#1a1b1d", 0.45, 2600, 0.03),
    }


def outer(M):
    cup = S.obj("GP_OuterCup", CW.vessel_bm(RO - 0.0015, RO, HO, t=0.0022, corner=0.010, rim="round", segs=128),
                M["outer"])
    band = S.obj("GP_BaseBand", S.lathe_bm([(0, -0.0005), (RO - 0.004, -0.0005), (RO + 0.0008, 0.004),
                                            (RO + 0.0012, 0.028), (RO - 0.0006, 0.031), (RO - 0.0015, 0.031),
                                            (RO - 0.0015, 0.002), (0, 0.002)], (0, 0, 0), 128), M["rubber"])
    ribs = []
    for k in range(48):
        a = 2 * math.pi * k / 48
        rb = S.obj(f"GP_BandRib{k}", S.rbox((0.0014, 0.0016, 0.018), (0, 0, 0), 0.0005, 2, 2), M["rubber"])
        rb.location = ((RO + 0.0012) * math.cos(a), (RO + 0.0012) * math.sin(a), 0.016)
        rb.rotation_euler = (0, 0, a)
        ribs.append(rb)
    return [cup, band] + ribs


def press(M):
    """Inner press: cartridge at the foot, clear body, lid on top. z values at the pressed position, then lifted."""
    parts = []
    ri = RO - 0.0045
    z_c0 = 0.012
    cart = S.obj("GP_Cart", S.lathe_bm([(0, z_c0), (ri - 0.003, z_c0), (ri, z_c0 + 0.004), (ri, z_c0 + 0.050),
                                        (0, z_c0 + 0.050)], (0, 0, 0), 96), M["cart"])
    seal = S.obj("GP_CartSeal", S.lathe_bm([(ri - 0.001, z_c0 + 0.038), (ri + 0.0022, z_c0 + 0.039),
                                            (ri + 0.0022, z_c0 + 0.044), (ri - 0.001, z_c0 + 0.045)], (0, 0, 0), 96,
                                           caps=False), M["rubber"])
    for k in range(24):
        a = 2 * math.pi * k / 24
        rb = S.obj(f"GP_CartRib{k}", S.rbox((0.0016, 0.0018, 0.026), (0, 0, 0), 0.0006, 2, 2), M["cart"])
        rb.location = (ri * math.cos(a), ri * math.sin(a), z_c0 + 0.020)
        rb.rotation_euler = (0, 0, a)
        parts.append(rb)
    body = S.obj("GP_InnerBody", CW.vessel_bm(ri - 0.0005, ri, HO - z_c0 - 0.050 + 0.010, t=0.0016, corner=0.004,
                                              rim="flat", segs=128, center=(0, 0, z_c0 + 0.050)), M["inner"])
    parts += [cart, seal, body]
    # lid: a collar over the outer rim, a domed top, the flip cap and the carry loop
    zt = HO + 0.002
    collar = S.obj("GP_Collar", S.lathe_bm([(0, zt - 0.012), (RO + 0.0025, zt - 0.012), (RO + 0.0035, zt - 0.010),
                                            (RO + 0.0035, zt + 0.010), (RO + 0.0015, zt + 0.014), (0.030, zt + 0.019),
                                            (0, zt + 0.021)], (0, 0, 0), 128), M["lid"])
    S.sharpen(collar, 30)
    parts.append(collar)
    for k in range(60):
        a = 2 * math.pi * k / 60
        rb = S.obj(f"GP_CollarRib{k}", S.rbox((0.0015, 0.0016, 0.016), (0, 0, 0), 0.0005, 2, 2), M["lid"])
        rb.location = ((RO + 0.0035) * math.cos(a), (RO + 0.0035) * math.sin(a), zt - 0.001)
        rb.rotation_euler = (0, 0, a)
        parts.append(rb)
    # flip cap toward the front-right, closed
    cx, cy = 0.012, -0.012
    spout = S.obj("GP_SpoutBase", S.cyl_bm(0.014, 0.008, (cx, cy, zt + 0.022), "Z", 64), M["lid_d"])
    S.soften(spout, 0.0015, 2, 30)
    cap = S.obj("GP_FlipCap", S.lathe_bm([(0, 0), (0.0145, 0), (0.0150, 0.002), (0.0150, 0.008), (0.0135, 0.0115),
                                          (0, 0.012)], (cx, cy, zt + 0.025), 64), M["lid_d"])
    S.sharpen(cap, 35)
    tab = S.obj("GP_CapTab", S.rbox((0.010, 0.008, 0.004), (cx + 0.016, cy - 0.006, zt + 0.031), 0.002, 2, 4),
                M["lid_d"])
    S.soften(tab, 0.001, 2, 30)
    parts += [spout, cap, tab]
    # carry loop hinged at the back of the lid, folded down flat over the top
    hy = 0.018
    for sx in (-1, 1):
        lug = S.obj(f"GP_LoopLug{sx}", S.rbox((0.008, 0.010, 0.010), (sx * 0.026, hy + 0.006, zt + 0.020), 0.003, 0, 4),
                    M["lid"])
        S.soften(lug, 0.001, 2, 30)
        parts.append(lug)
    pts = []
    for i in range(25):
        t = i / 24
        a = math.pi * t
        pts.append((-0.026 * math.cos(a), hy + 0.006 - 0.034 * math.sin(a) * 0.9, zt + 0.022 + 0.008 * math.sin(a)))
    loop = S.tube("GP_Loop", pts, 0.0032, M["loop"], smooth_pts=False, res=2, bevel_res=4)
    loop.data.bevel_mode = "ROUND"
    parts.append(loop)
    for o in parts:
        if o.parent is None:
            o.location.z += LIFT
    return parts


def build_model():
    S.clear_product()
    M = mats()
    outer(M)
    press(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.50, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
