"""MAXTRAX Indeflate 4 Hose, hero model (item: data/items/recovery/tyre-inflation-hose.json).

pick.dimensions_mm is null; install_notes give four 3.0 m hoses and a gauge to 700 kPa. Other sizes
are estimates from maker photos (no WebSearch): manifold about 90 x 90 x 32 mm, 63 mm dial (0-100 psi
black, 0-700 kPa red), 8 mm hose, clip-on brass chucks about 60 mm long. Built as a black anodised
manifold with a centre gauge in a rubber boot, four brass outlet fittings in a row on the back face, the inlet
quick coupler and the red deflate valve knob; the four hoses are coiled together behind the unit (three
interleaved turns each, about 3 m), each leaving its outlet over the coil and ending at the front in its
chuck.
Shown as an assembly lying flat (45 deg view).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/tyre_inflation_hose.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, lights as LT, radio as RD, gauges as G
for _m in (MAT, S, studio, LT, RD, G):
    importlib.reload(_m)

ITEM = "tyre-inflation-hose"
HR = 0.0042           # hose radius
MH = 0.032            # manifold height


def mats():
    return {
        "body": MAT.anodised("IN_Body", "#1c1d1f", 0.38),
        "boot": MAT.rubber("IN_Boot", "#1b1c1d", 0.75),
        "chrome": MAT.metal("IN_Chrome", "#d4d6d8", 0.18),
        "brass": MAT.metal("IN_Brass", "#b99a58", 0.3),
        "hose": MAT.rubber("IN_Hose", "#171819", 0.5),
        "red": MAT.simple("IN_Red", "#c4161c", 0.45),
        "knob": MAT.plastic("IN_Knob", "#c4161c", 0.4, 2600, 0.05),
        "face": MAT.simple("IN_Face", "#f3f3ef", 0.4),
        "ink": MAT.simple("IN_Ink", "#141516", 0.5),
        "orange": MAT.simple("IN_Orange", "#e8641c", 0.45),
        "white": MAT.simple("IN_White", "#f0f0ec", 0.45),
    }


def manifold(M):
    parts = []
    b = S.obj("IN_Manifold", S.rbox((0.090, 0.090, MH), (0, 0, MH / 2), 0.016, 2, 10), M["body"])
    S.soften(b, 0.003, 3, 30)
    parts.append(b)
    # gauge boot and dial on top
    R = 0.0315
    boot = S.obj("IN_Boot", S.lathe_bm([(0, MH - 0.002), (R + 0.006, MH - 0.002), (R + 0.0065, MH + 0.016),
                                        (R + 0.003, MH + 0.019), (R + 0.0005, MH + 0.019), (R + 0.0005, MH + 0.014),
                                        (0, MH + 0.014)], (0, 0, 0), 96), M["boot"])
    S.sharpen(boot, 40)
    parts.append(boot)
    parts.append(S.obj("IN_Bezel", LT.ring_bm([(R - 0.0005, MH + 0.0175), (R + 0.0015, MH + 0.0175),
                                               (R + 0.0015, MH + 0.0135), (R - 0.0005, MH + 0.0135)], (0, 0, 0), 96),
                       M["chrome"]))
    parts += G.dial("IN", M, R - 0.0005, MH + 0.0150, (0, 100, 10, 2, "PSI"), (0, 700, 100, "kPa"),
                    brand="INDEFLATE")
    # orange MAXTRAX label on the front face
    parts.append(S.plate("IN_Label", 0.050, 0.010, (0, -0.0452, MH * 0.5), M["orange"], r=0.0015))
    parts.append(S.text("IN_LabelT", "MAXTRAX", "arialbd.ttf", 0.0058, (0, -0.0455, MH * 0.5 - 0.002), M["white"],
                        align="CENTER"))
    # outlets: four brass fittings in a row out of the back face
    outs = []
    d = Vector((0, 1, 0))
    for k in range(4):
        x = (k - 1.5) * 0.019
        fit = S.obj(f"IN_Out{k}", S.hex_bm(0.0068, 0.010, (x, 0.050, MH * 0.45), "Y"), M["brass"])
        parts.append(fit)
        parts.append(S.obj(f"IN_Barb{k}", S.cyl_bm(0.0048, 0.012, (x, 0.060, MH * 0.45), "Y", 24), M["brass"]))
        outs.append((Vector((x, 0.066, 0)), d))
    # inlet coupler on the left side and the red deflate knob on the right
    parts.append(S.obj("IN_Inlet", S.cyl_bm(0.0080, 0.022, (-0.056, 0, MH * 0.45), "X", 32), M["chrome"]))
    parts.append(S.obj("IN_InletNose", S.cyl_bm(0.0055, 0.010, (-0.071, 0, MH * 0.45), "X", 32), M["brass"]))
    kn = S.obj("IN_Knob", RD.knurl_bm(0.0090, 0.012, (0.053, 0, MH * 0.45), "X", 24, 0.0008), M["knob"])
    parts.append(kn)
    for o in parts:
        if o.type == "MESH" and o.name.startswith(("IN_Out", "IN_Barb", "IN_Inlet")):
            S.sharpen(o, 35)
    return parts, outs


CC = Vector((0.0, 0.300, 0.0))   # centre of the hose coil, behind the manifold
RB = 0.105                       # radius of the innermost turn
PH = 2 * HR + 0.0012             # spacing between neighbouring turns


def hose(k, M, start, d):
    """Hose k: from its outlet over the coil to the inner turn, three turns outward interleaved with the
    other hoses (a tidy bundle coil), then out to the front where its chuck lies."""
    parts = []
    a0 = math.radians(-90 + (k - 1.5) * 9)
    r_in = RB + k * PH
    # lead from the outlet, lying over the coil turns, down onto the inner turn
    outer = RB + 13 * PH
    lead = [(start.x, start.y, MH * 0.45), (start.x + d.x * 0.012, start.y + d.y * 0.012, 0.012),
            (CC.x + (outer + 0.012) * math.cos(a0), CC.y + (outer + 0.012) * math.sin(a0), 3 * HR + 0.0004),
            (CC.x + (r_in + 0.010) * math.cos(a0), CC.y + (r_in + 0.010) * math.sin(a0), 3 * HR + 0.0004)]
    exit_a = math.radians(-150 if k < 2 else -30)
    a_end = a0 + 3 * 2 * math.pi
    while (a_end - exit_a) % (2 * math.pi) > 1e-6:
        a_end += min(0.01, (exit_a - a_end) % (2 * math.pi))
    sp = []
    n = int((a_end - a0) / (2 * math.pi) * 48)
    for i in range(1, n + 1):
        t = i / n
        a = a0 + 0.25 + (a_end - a0 - 0.25) * t
        turns_done = (a - a0) / (2 * math.pi)
        r = r_in + 4 * PH * turns_done + 0.004 * math.sin(2 * a + 0.7)
        sp.append((CC.x + r * math.cos(a), CC.y + r * math.sin(a), HR))
    # out to the chuck at the front, beside the manifold
    e = Vector(sp[-1])
    side = -1 if k < 2 else 1
    j = k % 2 if side > 0 else 1 - k % 2
    tip = Vector((side * (0.085 + 0.045 * j), -0.070 - 0.035 * j, HR))
    mid = (e + tip) / 2 + Vector((side * 0.03, 0, 0))
    tail = [tuple(mid), tuple(tip)]
    parts.append(S.tube(f"IN_Hose{k}", lead + sp + tail, HR, M["hose"], res=8, bevel_res=4))
    fe = S.obj(f"IN_Ferrule{k}", S.cyl_bm(0.0060, 0.014, (0, 0, 0), "X", 24), M["chrome"])
    fe.location = (start.x, start.y, MH * 0.45)
    fe.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    parts.append(fe)
    # clip-on chuck continuing the hose direction at its end
    u = (tip - mid)
    u.z = 0
    u.normalize()
    ang = math.atan2(u.y, u.x)
    body = S.obj(f"IN_Chuck{k}", S.cyl_bm(0.0062, 0.040, (0, 0, 0), "X", 32), M["brass"])
    body.location = (tip.x + u.x * 0.020, tip.y + u.y * 0.020, 0.0062)
    body.rotation_euler = (0, 0, ang)
    parts.append(body)
    lever = S.obj(f"IN_ChuckLever{k}", S.rbox((0.034, 0.008, 0.004), (0, 0, 0), 0.0018, 2, 4), M["chrome"])
    lever.location = (tip.x + u.x * 0.022, tip.y + u.y * 0.022, 0.0134)
    lever.rotation_euler = (0, math.radians(-8), ang)
    parts.append(lever)
    for o in (fe, body):
        S.sharpen(o, 35)
    return parts


def build_model():
    S.clear_product()
    M = mats()
    parts, outs = manifold(M)
    for k, (start, d) in enumerate(outs):
        parts += hose(k, M, start, d)
    S.group("IN", parts, (0, 0, 0), (0, 0, math.radians(8)))
    return S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.9)
    size = build_model()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.82, 0.86)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
