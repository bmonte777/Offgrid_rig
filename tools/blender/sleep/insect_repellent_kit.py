"""Insect repellent and permethrin treatment, kit hero (item: data/items/sleep/insect-repellent-kit.json).

No product is sourced (item gaps): the kit is three icaridin repellent sprays plus a permethrin fabric
treatment. Shown as a kit (catalogue/DESIGN.md, "Kits and assemblies") at the raised kit elevation:
three slim round 100 ml pump sprays (about 36 mm across x 140 mm; one with its clear overcap off,
lying beside it) and a taller oval 500 ml bottle of permethrin treatment with a pump-spray head
(about 85 x 48 x 215 mm). All sizes, colours and prints are generic estimates, not any maker's
artwork: "ICARIDIN 20% INSECT REPELLENT 100 ml" and "PERMETHRIN FABRIC TREATMENT · FOR CLOTHING AND
NETS · NOT FOR SKIN 500 ml"; no logos.

Built from scripted geometry (hygiene.py bottle loft, pump sprayer, overcap, wrapped prints).
No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/insect_repellent_kit.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, hygiene as HY
for _m in (MAT, S, studio, SF, HY):
    importlib.reload(_m)

ITEM = "insect-repellent-kit"
R = math.radians


def mats():
    return {
        "white": MAT.plastic("IR_White", "#eeeeea", 0.32, 2600, 0.02, 0.05),
        "cream": MAT.plastic("IR_Cream", "#e8e2d2", 0.34, 2600, 0.02, 0.05),
        "pump": MAT.plastic("IR_Pump", "#f2f2ef", 0.36, 2600, 0.02),
        "dark": MAT.plastic("IR_Dark", "#2b2f2e", 0.38, 2600, 0.02),
        "hole": MAT.simple("IR_Hole", (0.01, 0.01, 0.01, 1), 0.8),
        "clear": MAT.clear_plastic("IR_Clear", "#eef2f2", 0.22),
        "label_g": SF.gloss_print("IR_LabelG", "#1f7a6b", 0.32, 0.3),
        "label_w": SF.gloss_print("IR_LabelW", "#f6f6f2", 0.32, 0.3),
        "label_k": SF.gloss_print("IR_LabelK", "#c8a24a", 0.32, 0.3),
        "ink": MAT.simple("IR_Ink", MAT.srgb("#1d2422"), 0.5),
        "ink_w": MAT.simple("IR_InkW", MAT.srgb("#f6f6f2"), 0.5),
        "ink_r": MAT.simple("IR_InkR", MAT.srgb("#b23a2a"), 0.5),
    }


def labels(prefix, body, M, yf, items):
    out = []
    for k, (kind, a, b, c, d, mat, off) in enumerate(items):
        if kind == "plate":
            o = HY.front_plate(f"{prefix}_L{k}", a, b, (0, yf, c), M[mat], cuts=28, r=d)
        else:
            o = S.text(f"{prefix}_T{k}", a, d, b, (0, yf - 0.001, c), M[mat], align="CENTER", extrude=0.0,
                       facing="-Y", valign="CENTER")
        HY.wrap_print(o, body, off)
        out.append(o)
    return out


def spray(prefix, M, loc, rot_z, cap_on=True):
    Dm, Hb, nr = 0.036, 0.112, 0.0105
    st = HY.bottle_stations(Dm, Dm, Hb, nr, neck_h=0.008, base_r=0.004, shoulder=0.13, p=1.0)
    body = S.obj(f"{prefix}_Body", HY.oval_bottle_bm(st, 64), M["white"])
    parts = [body]
    pp, top = HY.pump_sprayer(prefix, nr, Hb - 0.004, M["pump"], M["pump"], M["hole"], M["clear"], cap_on=cap_on)
    parts += pp
    yf = -Dm / 2 - 0.004
    parts += labels(prefix, body, M, yf, [
        ("plate", 0.033, 0.074, 0.050, 0.0, "label_g", 0.0002),
        ("plate", 0.033, 0.020, 0.024, 0.0, "label_w", 0.0004),
        ("text", "ICARIDIN", 0.0056, 0.074, "arialbd.ttf", "ink_w", 0.0006),
        ("text", "20%", 0.0110, 0.062, "arialbd.ttf", "ink_w", 0.0006),
        ("text", "INSECT", 0.0040, 0.050, "arialbd.ttf", "ink_w", 0.0006),
        ("text", "REPELLENT", 0.0036, 0.0445, "arialbd.ttf", "ink_w", 0.0006),
        ("text", "8 H PROTECTION", 0.0024, 0.037, "arial.ttf", "ink_w", 0.0006),
        ("text", "100 ml", 0.0048, 0.024, "arialbd.ttf", "ink", 0.0006),
    ])
    return S.group(prefix, parts, loc, (0, 0, rot_z))


def permethrin(M, loc, rot_z):
    W, Dd, Hb, nr = 0.085, 0.048, 0.190, 0.013
    st = HY.bottle_stations(W, Dd, Hb, nr, neck_h=0.010, base_r=0.006, shoulder=0.18, p=0.72, waist=0.04)
    body = S.obj("PM_Body", HY.oval_bottle_bm(st, 72), M["cream"])
    parts = [body]
    pp, top = HY.pump_sprayer("PM", nr, Hb - 0.005, M["dark"], M["dark"], M["hole"], act_h=0.020)
    parts += pp
    yf = -Dd / 2 - 0.006
    parts += labels("PM", body, M, yf, [
        ("plate", 0.072, 0.110, 0.080, 0.003, "label_w", 0.0002),
        ("plate", 0.072, 0.024, 0.122, 0.0, "label_k", 0.0004),
        ("text", "PERMETHRIN", 0.0088, 0.122, "arialbd.ttf", "ink", 0.0006),
        ("text", "FABRIC", 0.0080, 0.102, "arialbd.ttf", "ink", 0.0006),
        ("text", "TREATMENT", 0.0080, 0.091, "arialbd.ttf", "ink", 0.0006),
        ("text", "FOR CLOTHING AND NETS", 0.0036, 0.079, "arial.ttf", "ink", 0.0006),
        ("text", "LASTS 6 WASHES", 0.0036, 0.072, "arial.ttf", "ink", 0.0006),
        ("text", "NOT FOR SKIN", 0.0046, 0.058, "arialbd.ttf", "ink_r", 0.0006),
        ("text", "500 ml", 0.0060, 0.038, "arialbd.ttf", "ink", 0.0006),
    ])
    return S.group("PM", parts, loc, (0, 0, rot_z))


def build_model():
    S.clear_product()
    M = mats()
    # a row across the line of sight (camera from the front right), the tall bottle at the left end
    permethrin(M, (-0.125, 0.010, 0), R(22))
    spray("IR1", M, (-0.050, -0.030, 0), R(14))
    spray("IR2", M, (0.000, 0.005, 0), R(24))
    spray("IR3", M, (0.052, 0.038, 0), R(18), cap_on=False)
    # the third spray's overcap lying on its side in front of it
    HY.overcap("IR3_CapOff", 0.0136, 0.026, (0.070, -0.028, 0.0136), M["clear"], rot=(0, R(90), R(-50)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=30)
    studio.fit_frame(0.70, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
