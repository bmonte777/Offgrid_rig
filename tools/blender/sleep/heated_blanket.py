"""Dinyoan 12 V heated blanket, 150 x 100 cm, hero model (item: data/items/sleep/heated-blanket.json).

Size from the item name (150 x 100 cm); 36 W, auto shut-off. Weight and look are not in the item: shown
as a typical 12 V car blanket, soft polyester fleece in a grey check (colours an estimate), folded as
packed: the 1 m width folded in thirds and the 1.5 m length Z-folded in four 375 mm panels. Its lead
(about 2.5 m, as such blankets come) runs from a corner to the in-line controller with its power button
and red heat lamp, then coils loosely on the floor to the 12 V cigarette-socket plug. No logo.

Built from scripted geometry (no fitting free model): softgoods.fold_strip for the folded fleece (the
three plies of the width as one 12 mm layer), sleepbag.fleece with a procedural check, softgoods.hank /
settle / plain_tube for the lead, shapes.rbox and lathe_bm for the controller and plug.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - bi_stretch  https://polyhaven.com/a/bi_stretch   fleece face

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/heated_blanket.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math, random
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF, sleepbag as SB
for _m in (MAT, S, studio, SG, SF, SB):
    importlib.reload(_m)

ITEM = "heated-blanket"
W, T = 0.333, 0.012       # strip width (1 m in thirds), ply-stack thickness
P = 0.375                 # Z-fold panel (1.5 m in four)
L = 4 * P
CR = 0.0024               # lead radius


def plaid(m, c_band, c_line, pitch=0.09):
    """Overlay a woven check on a softgoods fabric material: wide soft bands of c_band along both UV
    axes every `pitch` m and a thin c_line stripe between them."""
    n, l = m.node_tree.nodes, m.node_tree.links
    sc = next(x for x in n if x.bl_idname == "ShaderNodeVectorMath" and x.operation == "SCALE"
              and not x.inputs[0].is_linked)
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["UV"], sep.inputs["Vector"])

    def stripe(ax, phase, power):
        a = n.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"
        a.inputs[1].default_value = 2 * math.pi / pitch; a.inputs[2].default_value = phase
        l.new(sep.outputs[ax], a.inputs[0])
        c = n.new("ShaderNodeMath"); c.operation = "COSINE"; l.new(a.outputs[0], c.inputs[0])
        h = n.new("ShaderNodeMath"); h.operation = "MULTIPLY_ADD"
        h.inputs[1].default_value = 0.5; h.inputs[2].default_value = 0.5; l.new(c.outputs[0], h.inputs[0])
        p = n.new("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = power
        l.new(h.outputs[0], p.inputs[0])
        return p.outputs[0]

    def add(a, b, k=0.5):
        m_ = n.new("ShaderNodeMath"); m_.operation = "ADD"; m_.use_clamp = True
        l.new(a, m_.inputs[0]); l.new(b, m_.inputs[1])
        return m_.outputs[0]
    # gingham: each axis a hard-edged band; crossings get the full band colour, single bands half
    fac = []
    for ax in ("X", "Y"):
        bs = n.new("ShaderNodeMapRange")
        bs.inputs["From Min"].default_value, bs.inputs["From Max"].default_value = 0.40, 0.52
        bs.inputs["To Max"].default_value = 0.5
        l.new(stripe(ax, 0.0, 1.0), bs.inputs["Value"])
        fac.append(bs.outputs["Result"])
    band = add(fac[0], fac[1])
    line = add(stripe("X", math.pi, 400.0), stripe("Y", math.pi, 400.0))
    m1 = n.new("ShaderNodeMix"); m1.data_type = "RGBA"
    m1.inputs[6].default_value = (*sc.inputs[0].default_value[:3], 1)
    m1.inputs[7].default_value = (*MAT._col(c_band)[:3], 1)
    l.new(band, m1.inputs[0])
    m2 = n.new("ShaderNodeMix"); m2.data_type = "RGBA"
    l.new(m1.outputs[2], m2.inputs[6])
    m2.inputs[7].default_value = (*MAT._col(c_line)[:3], 1)
    l.new(line, m2.inputs[0])
    l.new(m2.outputs[2], sc.inputs[0])
    return m


def folds():
    rnd = random.Random(21)
    return [{"u": k * P + rnd.uniform(-0.008, 0.008), "side": 1, "r": T * 0.7, "ang": rnd.uniform(-2.5, 2.5)}
            for k in range(1, 4)]


def plug(M):
    """12 V cigarette-socket plug lying on the floor, axis along +X from its tip at the origin."""
    prof = [(0.0, 0.0), (0.0032, 0.0), (0.0032, 0.004), (0.0045, 0.0045), (0.0098, 0.007), (0.0104, 0.009),
            (0.0104, 0.044), (0.0125, 0.046), (0.013, 0.050), (0.0128, 0.068), (0.0105, 0.072), (0.0065, 0.080),
            (0.0034, 0.092), (0.0026, 0.094), (0.0, 0.094)]
    body = S.obj("HB_PlugBody", S.lathe_bm(prof[3:], (0, 0, 0), 48), M["plug"])
    tip = S.obj("HB_PlugTip", S.lathe_bm([(0.0, -0.0005), (0.0032, -0.0005), (0.0032, 0.0045), (0.0, 0.0045)],
                                          (0, 0, 0), 32), M["nickel"])
    ring = S.obj("HB_PlugLed", S.lathe_bm([(0.0, 0.0441), (0.0124, 0.0441), (0.0127, 0.0459), (0.0, 0.0459)],
                                           (0, 0, 0), 48), M["led"])
    parts = [body, tip, ring]
    for sgn in (-1, 1):
        sp = S.obj(f"HB_Spring{sgn}", S.rbox((0.003, 0.0024, 0.016), (sgn * 0.0102, 0, 0.026), 0.0008, 1, 3),
                   M["nickel"])
        parts.append(sp)
    S.sharpen(body, 40)
    return parts


def build_model():
    S.clear_product()
    fl = SB.fleece("HB_Fleece", "#5a6068", rough=0.93, sheen=0.4, fuzz=0.22, tile=0.035)
    M = {
        "fleece": plaid(fl, "#23262b", "#6a2c2c", pitch=0.085),
        "cable": MAT.rubber("HB_Cable", "#141516", 0.55),
        "ctrl": MAT.plastic("HB_Ctrl", "#1d1e20", 0.45, 2500, 0.08),
        "btn": MAT.rubber("HB_Btn", "#2a2c2f", 0.6),
        "led": MAT.emissive("HB_Led", "#ff2a14", 0.8),
        "plug": MAT.plastic("HB_Plug", "#18191b", 0.42, 2500, 0.08),
        "nickel": MAT.metal("HB_Nickel", "#c9cbcc", 0.25),
        "print": MAT.simple("HB_Print", MAT.srgb("#cfd1d2"), 0.5),
    }
    bl = SG.fold_strip("HB_Blanket", L, W, folds(), M["fleece"], T, du=0.005, dv=0.008, bevel=T * 0.48)
    parts = [bl]
    bpy.context.view_layer.update()
    SG.z_wrinkle(bl, 0.004, 0.06, seed=6)
    SF.wrinkle(bl, 0.0015, 0.03)
    # lead: out of the bottom ply's front edge, down to the floor, to the controller, coil, plug
    y0 = -W / 2
    lead1 = [(0.05, y0 + 0.004, T * 0.5), (0.05, y0 - 0.008, 0.004), (0.065, y0 - 0.04, CR),
             (0.10, y0 - 0.085, CR), (0.135, y0 - 0.11, CR)]
    parts.append(SG.plain_tube("HB_Lead1", SG.smooth_path(lead1, 0.003), CR, M["cable"], ring=12, smooth=False))
    # controller lying on the floor along the lead
    cx, cy, ca = 0.175, y0 - 0.13, math.radians(-28)
    ctrl = S.obj("HB_Ctrl", S.rbox((0.078, 0.036, 0.021), (0, 0, 0.0105), 0.008, 2, 6), M["ctrl"])
    S.soften(ctrl, 0.002, 3, 30)
    btn = S.obj("HB_Button", S.cyl_bm(0.0085, 0.003, (-0.01, 0, 0.0215), "Z", 32), M["btn"])
    S.soften(btn, 0.001, 2, 30)
    led = S.obj("HB_CtrlLed", S.cyl_bm(0.0018, 0.0012, (0.018, 0, 0.0212), "Z", 16), M["led"])
    sym = S.obj("HB_Sym", S.cyl_bm(0.0035, 0.0003, (-0.01, 0, 0.0232), "Z", 24), M["print"])
    parts.append(S.group("HB_CtrlG", [ctrl, btn, led, sym], (cx, cy, 0), (0, 0, ca)))
    d = Vector((math.cos(ca), math.sin(ca), 0))
    # lead on: from the controller's far end into a loose coil, ending at the plug
    st = Vector((cx, cy, CR)) + d * 0.047
    coil = SG.hank(2.2, 0.085, (st.x + 0.13, st.y - 0.02), drift=(0.012, 0.01), wobble=0.08, seed=4,
                   a0=math.radians(200))
    path = [st, st + d * 0.04] + coil
    path = SG.settle(SG.smooth_path(path, 0.004), CR)
    parts.append(SG.plain_tube("HB_Lead2", path, CR, M["cable"], ring=12, smooth=False))
    # plug at the end of the coil, lying on the floor, pointing along the last cable direction
    e, e0 = path[-1], path[-6]
    dd = (e - e0).normalized()
    pp = plug(M)
    parts.append(S.group("HB_PlugG", pp, (e.x + dd.x * 0.094, e.y + dd.y * 0.094, 0.0128),
                (0, -math.pi / 2, math.atan2(dd.y, dd.x))))
    S.group("HB", parts, (0, 0, 0), (0, 0, math.radians(-14)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    studio.frame_camera((0.7, 0.6, 0.1), elev_deg=28)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
