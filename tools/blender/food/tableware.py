"""Sea to Summit Detour Stainless Steel Collapsible Dinnerware Set, 6 piece, hero flat-lay
(item: data/items/food/tableware.json).

The set is the product (two plates, two collapsible bowls, two collapsible mugs: one two-person set; the
item carries two sets), so all six pieces are shown as an overhead-angle flat-lay (catalogue/DESIGN.md,
"Kits and assemblies"): the two stainless plates stacked and offset, one bowl and one mug open, the other
bowl and mug collapsed flat. Sizes from the item and one WebSearch (REI, Altitude Sports): packed
175 x 175 x 62 mm, 775 g; bowl 175 x 48 mm (915 ml), mug 98 x 96 mm (475 ml), plate 1000 ml; 304
stainless bases and plates with silicone walls. The plate's depth, the fold count and the two silicone
colours (retailers list the set as multi-colour: Laurel Wreath green and a slate grey here) are estimates.
No logo.

Built from scripted geometry (tools/blender/cookware.py, added in B15). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/tableware.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, cookware as CW
for _m in (MAT, S, studio, CW):
    importlib.reload(_m)

ITEM = "tableware"
R = math.radians


def mats():
    return {
        "ss": CW.steel("TW_Steel", "brushed", "#9ea0a2"),
        "ssin": CW.steel("TW_SteelIn", "satin", "#a6a8aa"),
        "green": CW.silicone("TW_Green", "#46523c", 0.42),
        "grey": CW.silicone("TW_Grey", "#3d4247", 0.42),
    }


def plate(prefix, M):
    """Deep stainless plate with a flat rolled rim."""
    curve = [(0.0, 0.0), (0.050, 0.0)]
    for i in range(9):
        a = R(-90 + 90 * i / 8)
        curve.append((0.050 + 0.012 * math.cos(a), 0.012 + 0.012 * math.sin(a)))
    curve += [(0.0700, 0.024), (0.0760, 0.031), (0.0790, 0.0335), (0.0860, 0.0345)]
    ob = S.obj(f"{prefix}_Plate", CW.vessel_bm(0, 0, 0, 0.0009, rim="rolled", rim_r=0.0016, curve=curve), M["ss"])
    S.sharpen(ob, 50)
    return ob


def base_pan(prefix, r, M, h=0.012):
    ob = S.obj(f"{prefix}_Base", CW.vessel_bm(r - 0.002, r, h, 0.0009, 0.007, "round"), M["ss"])
    S.sharpen(ob, 50)
    return ob


def collapsible(prefix, r0, r1, h, folds, M, sil, collapsed=False, h_base=0.012):
    """Stainless base pan + silicone wall (open, or collapsed down to the base pan)."""
    parts = [base_pan(prefix, r0, M, h_base)]
    if collapsed:
        # folds lie flat as concentric ridges just above the base rim
        wall = CW.accordion_bm(r0 - 0.0012, r1, 0.010, folds=folds * 2, depth=0.0028, t=0.0014,
                               z0=h_base - 0.004, crisp=0.2)
        top = h_base + 0.006
    else:
        wall = CW.accordion_bm(r0 - 0.0012, r1, h - h_base + 0.004, folds=folds, depth=0.006, t=0.0014,
                               z0=h_base - 0.004, crisp=0.35)
        top = h
    parts.append(S.obj(f"{prefix}_Wall", wall, sil))
    parts.append(S.obj(f"{prefix}_Lip", CW.bead_bm(r1 + 0.0008, top, 0.0022), sil))
    return parts


def build_model():
    S.clear_product()
    M = mats()
    p1 = plate("TW_P1", M)
    S.group("TW_P1G", [p1], (-0.115, 0.080, 0), (0, 0, 0))
    p2 = plate("TW_P2", M)
    S.group("TW_P2G", [p2], (-0.085, 0.100, 0.0115), (R(3.5), R(-2), 0))
    S.group("TW_BowlA", collapsible("TW_BA", 0.058, 0.0865, 0.048, 2, M, M["green"]), (0.100, 0.095, 0))
    S.group("TW_BowlB", collapsible("TW_BB", 0.058, 0.0865, 0.048, 2, M, M["grey"], collapsed=True),
            (-0.130, -0.110, 0))
    S.group("TW_MugA", collapsible("TW_MA", 0.040, 0.0480, 0.096, 3, M, M["green"]), (0.160, -0.095, 0))
    S.group("TW_MugB", collapsible("TW_MB", 0.040, 0.0480, 0.096, 3, M, M["grey"], collapsed=True),
            (0.025, -0.120, 0))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
