"""ARB E-Z Deflator with PSI/BAR dial (ARB600A), hero model (item: data/items/recovery/deflators.json).

pick.dimensions_mm and weight are null and not published; sizes are estimates from maker photos (no
WebSearch: ARB lists none): 2.5 in (about 65 mm) dial in a black rubber boot about 80 mm across, a
chrome stem block with the red push-button bleed, a black rubber hose about 300 mm long and the valve
core removal chuck (chrome body, black knurled grip, brass nose and side port). Built as solids of
revolution and boxes: the dial face with its PSI (0-60, black) and BAR (0-4, red) scales, needle and
centre cap (the glass is left out so the dial reads); the hose as a curve. Shown lying flat with the
dial up, as an assembly (45 deg view).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/deflators.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, lights as LT, radio as RD
for _m in (MAT, S, studio, LT, RD):
    importlib.reload(_m)

ITEM = "deflators"
RB = 0.040          # boot radius
ZF = 0.0255         # dial face height


def mats():
    return {
        "boot": MAT.rubber("DF_Boot", "#1b1c1d", 0.75),
        "chrome": MAT.metal("DF_Chrome", "#d6d8da", 0.16),
        "face": MAT.simple("DF_Face", "#f3f3ef", 0.4),
        "ink": MAT.simple("DF_Ink", "#141516", 0.5),
        "red": MAT.simple("DF_Red", "#c4161c", 0.45),
        "btn": MAT.plastic("DF_Btn", "#c4161c", 0.4, 2600, 0.05),
        "hose": MAT.rubber("DF_Hose", "#161718", 0.55),
        "grip": MAT.anodised("DF_Grip", "#1e1f21", 0.4),
        "brass": MAT.metal("DF_Brass", "#b89a5a", 0.3),
    }


def gauge(M):
    parts = []
    boot = S.obj("DF_Boot", S.lathe_bm([(0, 0), (RB - 0.004, 0), (RB, 0.004), (RB + 0.001, 0.020), (RB - 0.002, 0.029),
                                        (RB - 0.0065, 0.030), (RB - 0.0065, 0.024), (0, 0.024)], (0, 0, 0), 96), M["boot"])
    S.sharpen(boot, 40)
    parts.append(boot)
    # grip ribs on the boot side
    for k in range(36):
        a = 2 * math.pi * k / 36
        parts.append(S.obj(f"DF_Rib{k}", S.rbox((0.0022, 0.0022, 0.014), ((RB + 0.0008) * math.cos(a),
                                                                          (RB + 0.0008) * math.sin(a), 0.012), 0.0008, 2, 3),
                           M["boot"]))
    parts.append(S.obj("DF_Bezel", LT.ring_bm([(RB - 0.0090, ZF + 0.0035), (RB - 0.0062, ZF + 0.0035),
                                               (RB - 0.0062, ZF - 0.002), (RB - 0.0090, ZF - 0.002)], (0, 0, 0), 96),
                       M["chrome"]))
    R = RB - 0.0090
    parts.append(S.sharpen(S.obj("DF_Face", S.cyl_bm(R, 0.001, (0, 0, ZF - 0.0005), "Z", 96), M["face"])))
    # scales: PSI outer 0-60 over 270 deg, BAR inner 0-4
    a0, sweep = 225.0, 270.0
    for v in range(0, 61, 2):
        a = math.radians(a0 - sweep * v / 60)
        major = v % 10 == 0
        ln = 0.0042 if major else 0.0024
        r = R - 0.0012 - ln / 2
        t = S.obj(f"DF_Tk{v}", S.box_bm((ln, 0.0006 if not major else 0.0009, 0.0002), (0, 0, 0)), M["ink"])
        t.location = (r * math.cos(a), r * math.sin(a), ZF + 0.0001)
        t.rotation_euler = (0, 0, a)
        parts.append(t)
        if major:
            rr = R - 0.0095
            parts.append(S.text(f"DF_N{v}", str(v), "arialbd.ttf", 0.0032, (rr * math.cos(a), rr * math.sin(a), ZF + 0.0001),
                                M["ink"], align="CENTER", facing="+Z", valign="CENTER", extrude=0.00003))
    for k in range(9):           # BAR 0-4 in half bar steps (60 psi ~ 4.14 bar)
        b = k * 0.5
        a = math.radians(a0 - sweep * (b * 14.5038) / 60)
        r = R - 0.0145
        t = S.obj(f"DF_BTk{k}", S.box_bm((0.0022 if k % 2 == 0 else 0.0014, 0.0006, 0.0002), (0, 0, 0)), M["red"])
        t.location = (r * math.cos(a), r * math.sin(a), ZF + 0.0001)
        t.rotation_euler = (0, 0, a)
        parts.append(t)
        if k % 2 == 0:
            rr = R - 0.0190
            parts.append(S.text(f"DF_BN{k}", str(int(b)), "arialbd.ttf", 0.0026, (rr * math.cos(a), rr * math.sin(a), ZF + 0.0001),
                                M["red"], align="CENTER", facing="+Z", valign="CENTER", extrude=0.00003))
    for nm, body, sz, y, mt in (("DF_Brand", "ARB", 0.0062, 0.0085, M["red"]), ("DF_Psi", "PSI", 0.0026, -0.0050, M["ink"]),
                                ("DF_Bar", "BAR", 0.0024, -0.0090, M["red"]),
                                ("DF_Name", "E-Z DEFLATOR", 0.0021, 0.0035, M["ink"])):
        parts.append(S.text(nm, body, "arialbd.ttf", sz, (0, y, ZF + 0.0001), mt, align="CENTER", facing="+Z",
                            valign="CENTER", extrude=0.00003))
    # needle at rest on 0 and the centre cap
    a = math.radians(a0)
    nd = S.obj("DF_Needle", S.profile_bm([(-0.004, -0.0007), (R - 0.004, -0.0003), (R - 0.004, 0.0003), (-0.004, 0.0007)],
                                         0.0004, ZF + 0.0009, "XY"), M["red"])
    nd.rotation_euler = (0, 0, a)
    parts.append(nd)
    parts.append(S.obj("DF_Cap", S.cyl_bm(0.0022, 0.0018, (0, 0, ZF + 0.0012), "Z", 32), M["red"]))
    # no glass disc: at this angle any glass mirrors the bezel and hides the dial
    return parts


def stem_and_hose(M):
    parts = []
    # chrome stem block at 6 o'clock with the red bleed button
    parts.append(S.obj("DF_Neck", S.cyl_bm(0.0055, 0.012, (0, -RB - 0.004, 0.013), "Y", 32), M["chrome"]))
    blk = S.obj("DF_Block", S.rbox((0.017, 0.026, 0.016), (0, -RB - 0.020, 0.012), 0.003, 1, 6), M["chrome"])
    S.soften(blk, 0.0015, 2, 30)
    parts.append(blk)
    btn = S.obj("DF_Button", S.cyl_bm(0.0055, 0.006, (0, -RB - 0.020, 0.0225), "Z", 32), M["btn"])
    S.sharpen(btn, 30)
    btn.modifiers.new("b", "BEVEL").width = 0.0012
    parts.append(btn)
    parts.append(S.obj("DF_Barb", S.cyl_bm(0.0045, 0.014, (0, -RB - 0.039, 0.010), "Y", 32), M["brass"]))
    # hose to the chuck
    pts = [(0, -RB - 0.044, 0.0085), (0.0, -RB - 0.080, 0.0085), (0.040, -0.150, 0.0085), (0.120, -0.150, 0.0085),
           (0.170, -0.105, 0.0085), (0.175, -0.050, 0.0085)]
    parts.append(S.tube("DF_Hose", pts, 0.0060, M["hose"], res=32))
    parts.append(S.obj("DF_Ferrule1", S.cyl_bm(0.0075, 0.016, (0, -RB - 0.050, 0.0085), "Y", 32), M["chrome"]))
    # chuck along +Y from the hose end: ferrule, chrome body, knurled grip, plunger and T knob
    x, y0, z = 0.175, -0.050, 0.0105
    parts.append(S.obj("DF_Ferrule2", S.cyl_bm(0.0075, 0.016, (x, y0 + 0.006, z - 0.002), "Y", 32), M["chrome"]))
    parts.append(S.obj("DF_ChuckBody", S.cyl_bm(0.0090, 0.036, (x, y0 + 0.032, z), "Y", 48), M["chrome"]))
    kn = S.obj("DF_ChuckGrip", RD.knurl_bm(0.0105, 0.020, (x, y0 + 0.060, z), "Y", 40, 0.0006), M["grip"])
    parts.append(kn)
    parts.append(S.obj("DF_ChuckNose", S.cyl_bm(0.0060, 0.010, (x, y0 + 0.075, z), "Y", 32, r2=0.0050), M["brass"]))
    parts.append(S.obj("DF_SidePort", S.cyl_bm(0.0045, 0.012, (x + 0.010, y0 + 0.030, z), "X", 24), M["chrome"]))
    for o in parts:
        if o.type == "MESH" and o.name not in ("DF_Block",):
            S.sharpen(o, 35)
    return parts


def build_model():
    S.clear_product()
    M = mats()
    parts = gauge(M) + stem_and_hose(M)
    S.group("DF", parts, (0, 0, 0), (0, 0, math.radians(20)))
    return S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    size = build_model()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.78, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
