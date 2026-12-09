"""Engine oil and filter spares, flat-lay hero (item: data/items/recovery/spares-engine-oil-filter.json).

Kit shown as an overhead-angle flat-lay (catalogue/DESIGN.md, "Kits and assemblies") of what the
pick lists: 2 L of 0W-20 ILSAC GF-6A oil as two generic 1 L bottles, one spin-on oil filter (Toyota
90915-10010 or 90915-YZZN3 by VIN; shown as a plain unbranded canister standing on its closed end so
the base plate and gasket read) and two drain-plug gaskets (90430-12031, 12 mm aluminium crush type).
Sizes are estimates (no WebSearch; nothing published for a generic set): bottles about
95 x 60 x 240 mm, filter about 76 mm across x 82 mm, gaskets 12 x 20 x 2 mm. Prints are generic
(viscosity and spec only, no brand). No outside assets: scripted with tools/blender/parts.py and
soft.py; nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/spares_engine_oil_filter.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, parts as P
for _m in (MAT, S, studio, SF, P):
    importlib.reload(_m)

ITEM = "spares-engine-oil-filter"
BW, BD, BH = 0.095, 0.060, 0.240


def mats():
    return {
        "hdpe": MAT.plastic("OF_Bottle", "#2b2d30", 0.42, 1800, 0.05),
        "cap": MAT.plastic("OF_Cap", "#c9a227", 0.38, 2600, 0.04),
        "label": SF.gloss_print("OF_Label", "#f2f1ec", 0.35, 0.25),
        "band": SF.gloss_print("OF_Band", "#c9a227", 0.35, 0.25),
        "ink": MAT.simple("OF_Ink", "#16171a", 0.5),
        "white": MAT.simple("OF_White", "#f4f4f0", 0.45),
        "can": MAT.powder_coat("OF_Can", "#e9e9e4", 0.32, 0.25),
        "canband": MAT.powder_coat("OF_CanBand", "#1f3e6e", 0.35, 0.25),
        "plate": MAT.metal("OF_Plate", "#9da1a5", 0.35),
        "gasket": MAT.rubber("OF_Gasket", "#1b1b1c", 0.6),
        "hole": MAT.simple("OF_Hole", "#0a0a0a", 0.8),
        "alu": MAT.metal("OF_Alu", "#c6c8ca", 0.28),
    }


def oil_bottle(name, M, loc, rot_z):
    body, g = P.jug(name, BW, BD, BH, (0, 0, 0), M["hdpe"], M["cap"], neck_r=0.0155, neck_at=(-0.45, 0.0),
                    shoulder=0.20, p=0.38)
    zc = 0.090
    lab = P.front_label(f"{name}_Lab", BW * 0.78, 0.120, zc, BD, M["label"])
    band = S.plate(f"{name}_LBand", BW * 0.78, 0.016, (0, -BD / 2 - 0.00035, zc + 0.034), M["band"], facing="-Y",
                   thick=0.0001)
    y = -BD / 2 - 0.0005
    txt = [SF.ttext(f"{name}_T1", "0W-20", 0.026, (0, y, zc + 0.006), M["ink"], font="ariblk.ttf"),
           SF.ttext(f"{name}_T2", "FULL SYNTHETIC", 0.0072, (0, y, zc - 0.016), M["ink"], spacing=1.1),
           SF.ttext(f"{name}_T3", "MOTOR OIL", 0.0072, (0, y, zc - 0.026), M["ink"], spacing=1.1),
           SF.ttext(f"{name}_T4", "ILSAC GF-6A  ·  API SP", 0.0052, (0, y, zc - 0.040), M["ink"], font="arial.ttf"),
           SF.ttext(f"{name}_T5", "1 L", 0.0080, (0.026, y, zc - 0.052), M["ink"]),
           SF.ttext(f"{name}_T6", "ENGINE OIL", 0.0060, (0, y, zc + 0.034), M["ink"], spacing=1.3)]
    for t in txt:
        t.rotation_euler = (math.radians(90), 0, 0)
    for o in [lab, band] + txt:
        o.parent = g
    g.location = loc
    g.rotation_euler = (0, 0, rot_z)
    return g


def build_model():
    S.clear_product()
    M = mats()
    oil_bottle("OB1", M, (-0.070, 0.045, 0), math.radians(8))
    oil_bottle("OB2", M, (0.040, 0.060, 0), math.radians(-6))
    f = P.spin_filter("FLT", 0.038, 0.082, (0.150, -0.030, 0), M["can"], M["plate"], M["gasket"], M["hole"])
    # plain printed band round the canister (no brand)
    band = P.band_label("FLT_Band", 0.038, 0.030, 0.030, M["canband"], arc_deg=359.5)
    band.parent = f
    band.location = (0, 0, 0)
    band.matrix_parent_inverse.identity()
    # the two gaskets in a small parts bag, front left
    M["film"] = SF.film("OF_Film", "#eef1f2", 0.12)
    bag, pnl = SF.ziplock("GSK_Bag", 0.070, 0.085, (-0.110, -0.075, 0), M, rot_z=math.radians(-14), strip="#2a62b8")
    for i, (x, y) in enumerate(((-0.012, -0.012), (0.014, -0.022))):
        g = P.washer(f"GSK{i}", 0.010, 0.0062, 0.0020, (x, y, 0.0003), M["alu"])
        g.parent = bag
    t = SF.ttext("GSK_TagT", "90430-12031  x2", 0.0042, (0, 0.0185, 0.0042), M["ink"], font="arial.ttf")
    t.parent = bag


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=35)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
