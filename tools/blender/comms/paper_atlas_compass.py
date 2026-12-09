"""Paper atlas and mirror compass, hero model (item: data/items/comms/paper-atlas-compass.json).

Michelin Spain & Portugal Road Atlas 2026 (spiral-bound, 1:400,000): about 288 x 240 mm and
0.61 kg (pick.specs.atlas), so about 12 mm thick (estimate). Suunto MC-2G mirror compass:
pick gives no size; a standard MC-2 is about 64 x 104 x 18 mm closed (estimate, not looked up;
no WebSearch spent).
Shown as a paper flat-lay at the overhead flat-lay angle (DESIGN.md): the atlas lies closed and
turned a little, spiral binding on its left edge, with the compass on its lower right, mirror lid
raised. The atlas cover is a simplified stand-in (Michelin wordmark band, title, scale, and a
procedural relief map in place of the cover photo; no Michelin Man). The compass has the clear
base plate with ruler and scales, the capsule with its black bezel, degree ticks and a red/white
needle, the lid with mirror and sighting line, and the red lanyard.
No outside assets: everything is scripted (tools/blender/soft.py and lights.py); nothing
downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/paper_atlas_compass.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
import bpy, bmesh
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, lights as LT
for _m in (MAT, S, studio, SF, LT):
    importlib.reload(_m)

ITEM = "paper-atlas-compass"
AW, AH, AT = 0.240, 0.288, 0.012


def map_print(name):
    """Printed relief-map patch: noise through a colour ramp (sea, lowland green, upland tan, high grey)
    with thin red road lines from a distorted wave texture."""
    m, n, l, b = MAT.principled(name)
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Coat Weight"].default_value = 0.2
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 9
    nz.inputs["Detail"].default_value = 8
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.36, MAT.srgb("#9cc6e0")
    els[1].position, els[1].color = 0.40, MAT.srgb("#cfe0b0")
    e = els.new(0.55)
    e.color = MAT.srgb("#e6d7a4")
    e = els.new(0.68)
    e.color = MAT.srgb("#c9a878")
    l.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    vor = n.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 13
    try:
        vor.inputs["Randomness"].default_value = 0.9
    except KeyError:
        pass
    warp = n.new("ShaderNodeVectorMath")
    warp.operation = "ADD"
    nz2 = n.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 30
    l.new(tc.outputs["Object"], nz2.inputs["Vector"])
    sc = n.new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    sc.inputs["Scale"].default_value = 0.004
    l.new(nz2.outputs["Color"], sc.inputs[0])
    l.new(tc.outputs["Object"], warp.inputs[0])
    l.new(sc.outputs["Vector"], warp.inputs[1])
    l.new(warp.outputs["Vector"], vor.inputs["Vector"])
    road = n.new("ShaderNodeMapRange")
    road.inputs["From Min"].default_value = 0.012
    road.inputs["From Max"].default_value = 0.007
    l.new(vor.outputs["Distance"], road.inputs["Value"])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = MAT.srgb("#c8322a")
    l.new(road.outputs["Result"], mix.inputs["Factor"])
    l.new(ramp.outputs["Color"], mix.inputs["A"])
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


def mats():
    return {
        "cover": SF.gloss_print("AC_Cover", "#f4f3ee", 0.35, 0.3),
        "blue": SF.gloss_print("AC_Blue", "#1f3f8f", 0.35, 0.3),
        "yellow": SF.gloss_print("AC_Yellow", "#f2c21b", 0.35, 0.3),
        "map": map_print("AC_Map"),
        "pages": SF.pages("AC_Pages", "#f2f0ea", 0.00009),
        "wire": MAT.metal("AC_Wire", "#2a2b2d", 0.3),
        "white": MAT.simple("AC_White", MAT.srgb("#f5f5f2"), 0.45),
        "ink": MAT.simple("AC_Ink", MAT.srgb("#161616"), 0.5),
        "clear": LT.lens_material("AC_Clear", "#f3f6f7", 0.03),
        "black": MAT.plastic("AC_Black", "#141516", 0.4, 2600, 0.04),
        "mirror": MAT.metal("AC_Mirror", "#eef0f2", 0.02),
        "red": MAT.simple("AC_Red", MAT.srgb("#c8221b"), 0.4),
        "needle_w": MAT.simple("AC_NeedleW", MAT.srgb("#efefec"), 0.4),
        "liquid": LT.lens_material("AC_Liquid", "#f6f7f4", 0.02),
        "cord": MAT.fabric("AC_Cord", "#c62a20", 0.8, weave=1600, strength=0.4, sheen=0.25),
        "lum": MAT.simple("AC_Lum", MAT.srgb("#cfe8b8"), 0.4),
    }


def atlas(M):
    parts = []
    blk = S.obj("AT_Block", S.box_bm((AW - 0.006, AH - 0.004, AT - 0.001), (0.002, 0, AT / 2)), M["pages"], smooth=False)
    parts.append(blk)
    for k, z in enumerate((0.0004, AT - 0.0004)):
        c = S.obj(f"AT_Cov{k}", S.rbox((AW, AH, 0.0008), (0, 0, z), 0.003, 2, 4), M["cover"])
        parts.append(c)
    zt = AT + 0.00002
    parts.append(S.plate("AT_Band", AW, 0.046, (0, AH / 2 - 0.023, zt), M["blue"], facing="+Z", thick=0.0001))
    parts.append(S.plate("AT_MapP", AW - 0.030, 0.150, (0.008, -0.030, zt), M["map"], facing="+Z", thick=0.0001))
    parts.append(S.plate("AT_Yel", 0.070, 0.026, (AW / 2 - 0.045, -AH / 2 + 0.024, zt), M["yellow"], facing="+Z",
                         thick=0.0001))
    tz = zt + 0.00016
    txt = [SF.ttext("AT_Mich", "MICHELIN", 0.020, (0.0, AH / 2 - 0.026, tz), M["white"], font="ariblk.ttf", spacing=1.05),
           SF.ttext("AT_T1", "ESPAÑA  PORTUGAL", 0.0145, (0.004, 0.083, tz), M["blue"], font="ariblk.ttf"),
           SF.ttext("AT_T2", "Atlas de carreteras  ·  Road atlas", 0.0075, (0.004, 0.066, tz), M["ink"], font="arial.ttf"),
           SF.ttext("AT_Yr", "2026", 0.0150, (AW / 2 - 0.045, -AH / 2 + 0.024, tz), M["blue"], font="ariblk.ttf"),
           SF.ttext("AT_Sc", "1:400 000", 0.0085, (-AW / 2 + 0.040, -AH / 2 + 0.024, tz), M["ink"], font="arialbd.ttf")]
    for t in txt:
        t.data.extrude = 0.0
    parts += txt
    # spiral wire binding along the left edge
    pts = []
    nl = 34
    for i in range(nl * 16 + 1):
        t = i / 16
        a = 2 * math.pi * t
        y = -AH / 2 + 0.010 + (AH - 0.020) * t / nl
        pts.append((-AW / 2 + 0.006 + 0.0075 * math.cos(a), y, AT / 2 + 0.0085 * math.sin(a)))
    parts.append(S.tube("AT_Wire", pts, 0.0006, M["wire"], smooth_pts=False, res=1, bevel_res=3))
    for k in range(nl):
        y = -AH / 2 + 0.010 + (AH - 0.020) * (k + 0.5) / nl
        S.cut(blk, S.cyl_bm(0.0018, 0.03, (-AW / 2 + 0.008, y, AT / 2), "Z", 12), f"AT_Hole{k}")
    return parts


def compass(M):
    parts = []
    bw, bl, bt = 0.064, 0.104, 0.0032
    base = S.obj("CP_Base", S.rbox((bw, bl, bt), (0, 0, bt / 2), 0.006, 2, 6), M["clear"])
    S.soften(base, 0.0008, 2, 30)
    parts.append(base)
    zt = bt + 0.00005
    # ruler ticks along both long edges, white print on the clear plate
    for k in range(10):
        ln = 0.006 if k % 5 == 0 else 0.0035
        for sx in (-1, 1):
            parts.append(S.obj(f"CP_Tk{k}{sx}", S.box_bm((ln, 0.0004, 0.0001),
                                                         (sx * (bw / 2 - 0.002 - ln / 2), -0.040 + k * 0.009, zt)),
                               M["white"]))
    parts.append(S.plate("CP_Arrow", 0.006, 0.030, (0, 0.034, zt), M["red"], facing="+Z", thick=0.0001))
    parts.append(SF.ttext("CP_Brand", "SUUNTO", 0.0050, (0, -0.044, zt + 0.0001), M["white"], font="arialbd.ttf"))
    parts.append(SF.ttext("CP_Mod", "MC-2G", 0.0038, (0, -0.0505, zt + 0.0001), M["white"], font="arial.ttf"))
    # capsule: black bezel ring with ticks, liquid, needle
    cz = bt
    bez = S.obj("CP_Bezel", LT.ring_bm([(0.0205, 0.0), (0.0245, 0.0), (0.0245, 0.0095), (0.0205, 0.0095)],
                                        (0, -0.008, cz)), M["black"])
    for k in range(36):     # knurl ribs on the bezel outside
        a = 2 * math.pi * k / 36
        parts.append(S.obj(f"CP_Kn{k}", S.box_bm((0.0012, 0.0012, 0.008),
                                                 (0.0249 * math.cos(a), -0.008 + 0.0249 * math.sin(a), cz + 0.0048)),
                           M["black"]))
    parts.append(bez)
    floor = S.obj("CP_Floor", S.cyl_bm(0.0205, 0.0010, (0, -0.008, cz + 0.0008), "Z", 64), M["ink"])
    parts.append(floor)
    for k in range(72):    # degree ticks on the bezel top
        a = 2 * math.pi * k / 72
        ln = 0.0030 if k % 9 == 0 else 0.0016
        r0 = 0.0237 - ln / 2
        t = S.obj(f"CP_Deg{k}", S.box_bm((ln, 0.0004, 0.0001), (0, 0, 0)), M["white"])
        t.location = (r0 * math.cos(a), -0.008 + r0 * math.sin(a), cz + 0.0096)
        t.rotation_euler = (0, 0, a)
        parts.append(t)
    for lab, ang in (("N", 90), ("E", 0), ("S", 270), ("W", 180)):
        a = math.radians(ang)
        parts.append(SF.ttext(f"CP_{lab}", lab, 0.0040, (0.0170 * math.cos(a), -0.008 + 0.0170 * math.sin(a),
                                                          cz + 0.0020), M["white"], font="arialbd.ttf",
                              rot_z=a - math.pi / 2))
    # orienting lines on the capsule floor
    for k, x in enumerate((-0.008, 0.0, 0.008)):
        parts.append(S.obj(f"CP_Ol{k}", S.box_bm((0.0005, 0.030, 0.0001), (x, -0.008, cz + 0.0014)),
                           M["red"] if k == 1 else M["lum"]))
    # needle: red north half, white south half, turned a few degrees
    nd = []
    for k, (mat, sgn) in enumerate((("red", 1), ("needle_w", -1))):
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in ((-0.0028, 0, 0), (0, sgn * 0.0165, 0), (0.0028, 0, 0))]
        f = bm.faces.new(vs if sgn > 0 else list(reversed(vs)))
        bmesh.ops.solidify(bm, geom=[f], thickness=0.0008)
        nd.append(S.obj(f"CP_Needle{k}", bm, M[mat], smooth=False))
    nd.append(S.obj("CP_Pivot", S.cyl_bm(0.0015, 0.0016, (0, 0, 0.0005), "Z", 16), M["wire"]))
    S.group("CP_NeedleG", nd, (0, -0.008, cz + 0.0045), (0, 0, math.radians(-22)))
    parts.append(S.obj("CP_Liquid", S.cyl_bm(0.0205, 0.0082, (0, -0.008, cz + 0.0050), "Z", 64), M["liquid"]))
    # mirror lid, hinged at the far end (+Y) and raised about 60 degrees, mirror facing the base
    lw, ll, lt = 0.064, 0.068, 0.0035
    lid = S.obj("CP_Lid", S.rbox((lw, ll, lt), (0, ll / 2, lt / 2), 0.006, 2, 6), M["black"])
    S.soften(lid, 0.0008, 2, 30)
    mir = S.obj("CP_Mirror", S.rbox((lw - 0.012, ll - 0.016, 0.0008), (0, ll / 2 + 0.002, lt + 0.0002), 0.003, 2, 4),
                M["mirror"])
    line = S.obj("CP_Sight", S.box_bm((0.0006, ll - 0.018, 0.0002), (0, ll / 2 + 0.002, lt + 0.0007)), M["ink"])
    notch = S.obj("CP_Notch", S.box_bm((0.006, 0.004, lt + 0.001), (0, ll - 0.001, lt / 2)), M["ink"])
    notch.hide_render = True
    S.cut(lid, S.box_bm((0.006, 0.006, 0.02), (0, ll, 0)), "CP_NotchCut")
    hinge = S.obj("CP_Hinge", S.cyl_bm(0.0028, lw - 0.010, (0, bl / 2, bt + 0.0010), "X", 24), M["black"])
    parts.append(hinge)
    g = S.group("CP_LidG", [lid, mir, line, notch], (0, bl / 2, bt + 0.0010), (math.radians(58), 0, 0))
    # lanyard from a hole at the base's near end, trailing on the atlas
    pts = [(0.0, -bl / 2 + 0.004, bt + 0.001), (-0.010, -bl / 2 - 0.012, 0.0015), (-0.040, -bl / 2 - 0.030, 0.0012),
           (-0.080, -bl / 2 - 0.020, 0.0012), (-0.100, -bl / 2 + 0.010, 0.0012)]
    parts.append(S.tube("CP_Cord", pts, 0.0014, M["cord"], res=16, bevel_res=3))
    return parts


def build_model():
    S.clear_product()
    M = mats()
    S.group("AT", atlas(M), (-0.020, 0.0, 0), (0, 0, math.radians(-8)))
    cp = [o for o in compass(M)] + [bpy.data.objects["CP_NeedleG"], bpy.data.objects["CP_LidG"]]
    S.group("CP", cp, (0.070, -0.090, AT + 0.0001), (0, 0, math.radians(18)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.72, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
