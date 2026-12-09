"""Diagnostics set, hero flat-lay (item: data/items/comms/diagnostics-set.json).

Three devices (pick: Braun ThermoScan 7+ IRT 6525, Beurer PO 60, Omron M3 Comfort). Sizes:
- Omron M3 Comfort main unit 105 x 152 x 85 mm (Omron UK product page, one WebSearch), with its
  pre-formed Intelli Wrap cuff (22-42 cm) shown curled, about 145 mm wide, and the air tube;
- Braun ThermoScan 7+: about 150 x 40 x 50 mm (estimate from photos, not looked up);
- Beurer PO 60 fingertip pulse oximeter: about 62 x 36 x 32 mm (estimate, not looked up).
Shown as a flat-lay of the set (DESIGN.md, kits), each device in white plastic with its display
lit: blood pressure on the Omron (reading 118 / 76, pulse 64), oxygen saturation and pulse on the
oximeter, a temperature on the thermometer. Shapes are simplified from product photos; prints
limited to the maker names. No outside assets: everything is scripted (shared helpers and
tools/blender/soft.py); nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/diagnostics_set.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, screens as SC
for _m in (MAT, S, studio, SF, SC):
    importlib.reload(_m)

ITEM = "diagnostics-set"


def mats():
    return {
        "white": MAT.plastic("DG_White", "#f1f1ee", 0.32, 2600, 0.03),
        "grey": MAT.plastic("DG_Grey", "#9ea2a6", 0.35, 2600, 0.03),
        "dark": MAT.plastic("DG_Dark", "#2a2c2f", 0.3, 2600, 0.03),
        "blue": MAT.plastic("DG_Blue", "#2a6fc0", 0.35, 2600, 0.03),
        "lcd": SC.lit("DG_Lcd", "#b9c4b4", 0.25, 0.08),
        "oled": SC.lit("DG_Oled", "#050607", 0.0, 0.5),
        "ink": MAT.simple("DG_Ink", MAT.srgb("#1b1d1c"), 0.45),
        "cyan": MAT.emissive("DG_Cyan", "#3fd3f0", 2.0),
        "yellow": MAT.emissive("DG_Yellow", "#f2d23c", 2.0),
        "cuff": MAT.fabric("DG_Cuff", "#3a3d42", 0.9, weave=2600, strength=0.35, sheen=0.25),
        "cuffin": MAT.fabric("DG_CuffIn", "#8c9096", 0.9, weave=3200, strength=0.3, sheen=0.25),
        "tube": MAT.rubber("DG_Tube", "#5d6166", 0.45),
        "lens": MAT.clear_plastic("DG_Lens", "#f2f5f6", 0.04, 1.5),
        "rubber": MAT.rubber("DG_Rubber", "#45484c", 0.6),
    }


def omron(M):
    """Wedge body from an extruded side profile, display on the slope facing up and toward -Y,
    start button below; built at the origin."""
    import bmesh
    w, d, h = 0.105, 0.152, 0.085
    zf = 0.030                                   # height of the front edge
    prof = [(-d / 2, 0.0), (d / 2, 0.0), (d / 2, h - 0.006), (d / 2 - 0.030, h), (-d / 2, zf)]
    bm = bmesh.new()
    left = [bm.verts.new((-w / 2, y, z)) for y, z in prof]
    right = [bm.verts.new((w / 2, y, z)) for y, z in prof]
    n = len(prof)
    bm.faces.new(list(reversed(left)))
    bm.faces.new(right)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((left[i], left[j], right[j], right[i]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.010, offset_type="OFFSET", segments=8, profile=0.5,
                    affect="EDGES", clamp_overlap=True)
    body = S.obj("OM_Body", bm, M["white"])
    ang = math.atan2(h - zf, d - 0.030)
    face = S.obj("OM_Face", S.rbox((w - 0.022, 0.106, 0.0012), (0, 0, 0.0006), 0.008, 2, 6), M["grey"])
    face2 = S.obj("OM_Face2", S.rbox((w - 0.024, 0.104, 0.0012), (0, 0, 0.0010), 0.007, 2, 6), M["white"])
    lcd = S.obj("OM_Lcd", S.rbox((0.072, 0.056, 0.0012), (0, 0.016, 0.0016), 0.003, 2, 4), M["lcd"])
    btn = S.obj("OM_Start", S.cyl_bm(0.0095, 0.004, (0, -0.032, 0.0020), "Z", 40), M["blue"])
    S.soften(btn, 0.0012, 2, 30)
    small = [S.obj(f"OM_Btn{k}", S.rbox((0.012, 0.007, 0.002), (sx, -0.032, 0.0016), 0.0025, 2, 4), M["grey"])
             for k, sx in enumerate((-0.028, 0.028))]
    zt = 0.0023
    txt = [SF.ttext("OM_Sys", "118", 0.019, (0.012, 0.030, zt), M["ink"], font="bahnschrift.ttf", align="RIGHT"),
           SF.ttext("OM_Dia", "76", 0.015, (0.012, 0.011, zt), M["ink"], font="bahnschrift.ttf", align="RIGHT"),
           SF.ttext("OM_Pul", "64", 0.010, (0.030, -0.002, zt), M["ink"], font="bahnschrift.ttf", align="RIGHT"),
           SF.ttext("OM_mm", "mmHg", 0.0036, (0.026, 0.030, zt), M["ink"], font="arial.ttf"),
           SF.ttext("OM_Brand", "OMRON", 0.0072, (-0.020, -0.047, zt - 0.0005), M["blue"], font="ariblk.ttf"),
           SF.ttext("OM_Model", "M3 Comfort", 0.0046, (0.022, -0.047, zt - 0.0005), M["ink"], font="arial.ttf")]
    yc, zc = (-d / 2 + d / 2 - 0.030) / 2, (zf + h) / 2
    g = S.group("OM_FaceG", [face, face2, lcd, btn] + small + txt, (0, yc, zc - 0.0002), (ang, 0, 0))
    sock = S.obj("OM_Sock", S.cyl_bm(0.005, 0.006, (-w / 2 - 0.002, 0.020, 0.035), "X", 24), M["grey"])
    return [body, g, sock]


def cuff(M, loc, rot):
    c = SF.rolled_splint("CU_Cuff", 0.145, 0.050, 0.92, 0.012, (0, 0, 0), M["cuff"], M["cuffin"], 0.0, gap=0.0)
    c.modifiers["Round"].width = 0.004
    c.modifiers["Round"].segments = 3
    strip = S.obj("CU_Hook", S.box_bm((0.0012, 0.120, 0.050), (0.0, 0.0, 0.0)), M["cuffin"])
    strip.hide_render = True
    S.group("CU", [c, strip], loc, (0, 0, rot))
    return c


def thermometer(M, loc, rot):
    L = 0.140
    body = S.obj("TS_Body", S.rbox((0.040, L, 0.028), (0, 0, 0.014), 0.014, 1, 10), M["white"])
    S.soften(body, 0.006, 3, 25)
    neck = S.obj("TS_Neck", S.cyl_bm(0.016, 0.020, (0, L / 2 + 0.006, 0.016), "Y", 40, r2=0.011), M["white"])
    probe = S.obj("TS_Probe", S.cyl_bm(0.0105, 0.018, (0, L / 2 + 0.024, 0.016), "Y", 40, r2=0.0055), M["white"])
    tip = S.obj("TS_Tip", S.cyl_bm(0.0058, 0.006, (0, L / 2 + 0.035, 0.016), "Y", 32, r2=0.0045), M["lens"])
    disp = S.obj("TS_Disp", S.rbox((0.026, 0.030, 0.0012), (0, 0.030, 0.0285), 0.004, 2, 4), M["lcd"])
    b1 = S.obj("TS_Btn1", S.rbox((0.018, 0.010, 0.002), (0, 0.004, 0.0285), 0.004, 2, 4), M["grey"])
    b2 = S.obj("TS_Btn2", S.rbox((0.020, 0.024, 0.002), (0, -0.030, 0.0280), 0.008, 2, 4), M["blue"])
    tx = [SF.ttext("TS_Read", "36.8°", 0.0085, (0, 0.030, 0.0302), M["ink"], font="bahnschrift.ttf", rot_z=math.radians(-90)),
          SF.ttext("TS_Brand", "BRAUN", 0.0055, (0, -0.052, 0.0285), M["dark"], font="arialbd.ttf", rot_z=math.radians(-90))]
    tx[0].location = (0.0, 0.030, 0.0298)
    S.group("TS", [body, neck, probe, tip, disp, b1, b2] + tx, loc, (0, 0, rot))


def oximeter(M, loc, rot):
    w, d, h = 0.062, 0.036, 0.032
    base = S.obj("OX_Base", S.rbox((w, d, h * 0.48), (0, 0, h * 0.24), 0.008, 1, 8), M["white"])
    top = S.obj("OX_Top", S.rbox((w * 0.96, d * 0.96, h * 0.48), (0, 0, h * 0.74), 0.008, 1, 8), M["white"])
    for o in (base, top):
        S.soften(o, 0.003, 3, 25)
    gap = S.obj("OX_Gap", S.box_bm((w * 0.94, d * 0.94, 0.0028), (0, 0, h * 0.49)), M["rubber"])
    lens = S.obj("OX_Disp", S.rbox((0.030, 0.020, 0.0012), (0.004, 0, h + 0.0002), 0.003, 2, 4), M["oled"])
    btn = S.obj("OX_Btn", S.cyl_bm(0.0042, 0.0016, (-0.020, 0, h + 0.0002), "Z", 24), M["blue"])
    hinge = S.obj("OX_Hinge", S.cyl_bm(0.006, d * 0.8, (w / 2 - 0.002, 0, h * 0.5), "Y", 24), M["grey"])
    tx = [SF.ttext("OX_Spo", "98", 0.0090, (-0.002, 0.003, h + 0.0012), M["cyan"], font="bahnschrift.ttf"),
          SF.ttext("OX_Pr", "72", 0.0070, (0.012, -0.004, h + 0.0012), M["yellow"], font="bahnschrift.ttf"),
          SF.ttext("OX_Lab", "SpO2  PR", 0.0026, (0.004, 0.0075, h + 0.0012), M["cyan"], font="arial.ttf"),
          SF.ttext("OX_Brand", "beurer", 0.0050, (0.0, -d / 2 - 0.0002, h * 0.25), M["grey"], font="arialbd.ttf")]
    tx[-1].rotation_euler = (math.radians(90), 0, 0)
    S.group("OX", [base, top, gap, lens, btn, hinge] + tx, loc, (0, 0, rot))


def build_model():
    S.clear_product()
    M = mats()
    S.group("OM", omron(M), (-0.020, 0.020, 0), (0, 0, math.radians(-8)))
    cuff(M, (-0.180, 0.060, 0), math.radians(-4))
    # air tube from the cuff to the unit's left side
    S.tube("DG_AirTube", [(-0.125, 0.030, 0.004), (-0.105, -0.020, 0.0025), (-0.085, -0.010, 0.0025),
                          (-0.077, 0.030, 0.015), (-0.075, 0.033, 0.035)], 0.0028, M["tube"], res=16, bevel_res=4)
    thermometer(M, (0.120, -0.005, 0), math.radians(-18))
    oximeter(M, (0.035, -0.120, 0), math.radians(8))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    S.group("DG_Layout", [o for o in S.prod_coll().objects if o.parent is None], (0, 0, 0), (0, 0, math.radians(6)))
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
