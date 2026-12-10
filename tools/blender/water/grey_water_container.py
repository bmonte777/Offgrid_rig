"""Camp4 "Foul water boy" 20 L foldable grey-water container, hero model
(item: data/items/water/grey-water-container.json).

The item gives no dimensions or weight beyond 20 L and an estimated 0.5 kg; it is transparent, foldable and
has a shut-off cock. The item is a pair; one container is shown, empty and opened out. Sizes are estimates
for a 20 L folding canister: 290 x 190 x 330 mm body plus handle and tap. Modelled as a thin-walled
translucent LDPE canister (a rounded box with gently bulging faces, given wall thickness), concertina folds
on both narrow ends that fade out toward the corners, a moulded carry handle along the top, a screw neck
on the front-right top corner with a white cap and blue shut-off tap, and moulded litre marks on the
front. Fold count, handle and tap shapes are estimates. No logo.

Built from scripted geometry (soft.pillow_bm and soft.film from B08, boxes.py from B16, shapes.py,
materials.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/grey_water_container.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bmesh
import materials as MAT, shapes as S, studio, boxes as BX, soft as SF
for _m in (MAT, S, studio, BX, SF):
    importlib.reload(_m)

ITEM = "grey-water-container"
R = math.radians
W, D, H = 0.290, 0.190, 0.330
BS = 0.008           # side bulge
PITCH, AMP = 0.052, 0.011


def mats():
    return {
        "pe": SF.film("GW_PE", "#d9e5e6", 0.24),
        "pe_thick": SF.film("GW_PEThick", "#d2dddd", 0.32),
        "cap": MAT.plastic("GW_Cap", "#ecebe6", 0.40, 2600, 0.05),
        "tap": MAT.plastic("GW_Tap", "#2b62a8", 0.38, 2600, 0.05),
        "ink": MAT.simple("GW_Ink", "#5e6869", 0.5),
    }


def body(M):
    bm = SF.pillow_bm((W, D, H), (0, 0, H / 2), 0.030, bulge=0.004, bulge_sides=BS, cuts=56)
    hx, hy = W / 2, D / 2
    for v in bm.verts:
        x, y, z = v.co
        if abs(x) > hx - 0.012 and 0.025 < z < H - 0.025:
            t = (z - 0.025) / PITCH
            tri = 1 - abs((t % 1.0) * 2 - 1)          # 0..1 zigzag
            fy = max(0.0, 1 - (y / (hy * 0.95)) ** 2)
            fz = min(1.0, (z - 0.025) / 0.03, (H - 0.025 - z) / 0.03)
            v.co.x -= math.copysign(AMP * tri * fy * fz, x)
    b = S.obj("GW_Body", bm, M["pe"])
    sol = b.modifiers.new("Wall", "SOLIDIFY")
    sol.thickness = 0.0009
    sol.offset = -1
    return [b]


def top(M):
    parts = []
    zt = H + 0.003
    # moulded handle along the top
    pts = [(-0.085, 0, zt - 0.004), (-0.080, 0, zt + 0.030), (-0.050, 0, zt + 0.042), (0.040, 0, zt + 0.042),
           (0.070, 0, zt + 0.030), (0.075, 0, zt - 0.004)]
    hd = S.tube("GW_Handle", pts, 0.0085, M["pe_thick"], res=16, bevel_res=6)
    hd.scale = (1, 0.7, 1)
    parts.append(hd)
    for x in (-0.085, 0.075):
        rt = S.obj(f"GW_HRoot{x:+.2f}", S.rbox((0.030, 0.022, 0.012), (x, 0, zt - 0.004), 0.008, 1, 6), M["pe_thick"])
        S.soften(rt, 0.003, 2, 30)
        parts.append(rt)
    # neck, cap and tap on the front-right corner
    nx, ny = W / 2 - 0.042, -D / 2 + 0.042
    neck = S.obj("GW_Neck", S.lathe_bm([(0, -0.006), (0.024, -0.006), (0.024, 0.012), (0.027, 0.013), (0.027, 0.016),
                                        (0, 0.016)], (nx, ny, zt), 48), M["pe_thick"])
    S.sharpen(neck, 40)
    cap = S.obj("GW_Cap", S.lathe_bm([(0, 0), (0.031, 0), (0.031, 0.022), (0.028, 0.025), (0, 0.025)],
                                     (nx, ny, zt + 0.016), 64), M["cap"])
    S.sharpen(cap, 40)
    parts += [neck, cap]
    for k in range(24):
        a = 2 * math.pi * k / 24
        rb = S.obj(f"GW_CapRib{k}", S.rbox((0.0025, 0.003, 0.018), (0, 0, 0), 0.001, 2, 2), M["cap"])
        rb.location = (nx + 0.031 * math.cos(a), ny + 0.031 * math.sin(a), zt + 0.027)
        rb.rotation_euler = (0, 0, a)
        parts.append(rb)
    # shut-off tap pointing forward out of the cap
    tz = zt + 0.030
    tb = S.obj("GW_TapBody", S.cyl_bm(0.011, 0.040, (nx, ny - 0.040, tz), "Y", 32), M["cap"])
    S.soften(tb, 0.0015, 2, 30)
    sp = S.obj("GW_Spout", S.lathe_bm([(0, 0), (0.0085, 0), (0.0085, 0.020), (0.0070, 0.024), (0, 0.024)], (0, 0, 0), 24),
               M["cap"])
    sp.rotation_euler = (R(180), 0, 0)
    sp.location = (nx, ny - 0.054, tz - 0.004)
    lever = S.obj("GW_Lever", S.rbox((0.046, 0.012, 0.007), (nx, ny - 0.045, tz + 0.015), 0.0035, 2, 4), M["tap"])
    S.soften(lever, 0.0015, 2, 30)
    stem = S.obj("GW_Stem", S.cyl_bm(0.007, 0.010, (nx, ny - 0.045, tz + 0.009), "Z", 20), M["tap"])
    parts += [tb, sp, lever, stem]
    return parts


def marks(M):
    """Moulded litre marks on the front face, near the left edge."""
    parts = []
    hx, hy = W / 2, D / 2
    x0 = -hx + 0.040
    for k, lit in enumerate((5, 10, 15, 20)):
        z = 0.030 + (H - 0.060) * lit / 21.5
        ux, uz = x0 / hx, (z - H / 2) / (H / 2)
        y = -(hy + BS * max(0.0, 1 - ux * ux) * max(0.0, 1 - uz * uz)) - 0.0004
        ln = S.plate(f"GW_Mk{lit}", 0.022, 0.0022, (x0 + 0.011, y, z), M["ink"], facing="-Y", thick=0.0003)
        tx = S.text(f"GW_Tx{lit}", f"{lit} L", "arialbd.ttf", 0.013, (x0 + 0.027, y, z - 0.0045), M["ink"], align="LEFT")
        parts += [ln, tx]
    return parts


def build_model():
    S.clear_product()
    M = mats()
    body(M)
    top(M)
    marks(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.70, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
