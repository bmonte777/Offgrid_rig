"""Backup pump purifier, hero model (item: data/items/water/msr-guardian.json).

MSR Guardian Purifier, 0.49 kg (item; no dimensions given). Shape and sizes are estimates from maker
photos as remembered: about 215 mm tall; a light-grey filter housing about 70 mm across with dark-grey
end caps, the pump barrel beside it joined by a moulded bridge, a long blue pump lever hinged at the top
and folded down along the barrel, a black wide-mouth bottle adapter under the housing, and the clear
intake hose with a blue float and grey prefilter lying in a loose loop on the floor. Shown standing,
lever folded. No logo or printing.

Built from scripted geometry (shapes.py, materials.py, lights.py lens material). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/msr_guardian.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, lights as L, parts as P
for _m in (MAT, S, studio, L, P):
    importlib.reload(_m)
from mathutils import Vector

ITEM = "msr-guardian"
R = math.radians
RH = 0.035          # filter housing radius
PXY = (-0.050, 0.012)   # pump barrel centre
RP = 0.019


def mats():
    return {
        "housing": MAT.plastic("MG_Housing", "#9ba5ac", 0.34, 2200, 0.03, 0.05),
        "dark": MAT.plastic("MG_Dark", "#2f3236", 0.40, 2600, 0.03),
        "black": MAT.plastic("MG_Black", "#141516", 0.40, 2600, 0.03),
        "blue": MAT.plastic("MG_Blue", "#1f67b0", 0.32, 2600, 0.03),
        "rubber": MAT.rubber("MG_Grip", "#1b1c1e", 0.75),
        "clear": L.lens_material("MG_Hose", "#e4eef0", 0.10, 1.45),
        "mesh": MAT.plastic("MG_Mesh", "#8a8f93", 0.5, 4000, 0.15),
        "steel": MAT.metal("MG_Steel", "#bfc2c5", 0.25),
        "hole": MAT.simple("MG_Hole", (0.01, 0.01, 0.01, 1), 0.8),
    }


def body(M):
    parts = []
    hs = S.obj("MG_Housing", S.lathe_bm([(0, 0.030), (RH - 0.002, 0.030), (RH, 0.034), (RH, 0.172), (RH - 0.002, 0.176),
                                         (0, 0.176)], (0, 0, 0), 128), M["housing"])
    S.sharpen(hs, 35)
    top = S.obj("MG_TopCap", S.lathe_bm([(0, 0.174), (RH + 0.0015, 0.174), (RH + 0.0015, 0.192), (RH - 0.004, 0.200),
                                         (0.018, 0.204), (0, 0.205)], (0, 0, 0), 128), M["dark"])
    bot = S.obj("MG_BotCap", S.lathe_bm([(0, 0.018), (RH + 0.0015, 0.018), (RH + 0.0015, 0.034), (0, 0.034)],
                                        (0, 0, 0), 128), M["dark"])
    adp = S.obj("MG_Adapter", S.lathe_bm([(0, 0.0), (0.028, 0.0), (0.030, 0.002), (0.030, 0.016), (0.031, 0.018),
                                          (0, 0.018)], (0, 0, 0), 96), M["black"])
    for o in (top, bot, adp):
        S.sharpen(o, 35)
    parts += [hs, top, bot, adp]
    for k in range(40):
        a = 2 * math.pi * k / 40
        for z0, mat, r in ((0.177, "dark", RH + 0.0015), (0.003, "black", 0.030)):
            rb = S.obj(f"MG_Grip{z0}{k}", S.rbox((0.0016, 0.0018, 0.012), (0, 0, 0), 0.0006, 2, 2), M[mat])
            rb.location = (r * math.cos(a), r * math.sin(a), z0 + 0.006)
            rb.rotation_euler = (0, 0, a)
            parts.append(rb)
    # pump barrel beside the housing, joined by a bridge
    px, py = PXY
    bar = S.obj("MG_Barrel", S.lathe_bm([(0, 0.040), (RP - 0.002, 0.040), (RP, 0.044), (RP, 0.180), (RP - 0.003, 0.186),
                                         (0, 0.186)], (px, py, 0), 96), M["dark"])
    S.sharpen(bar, 35)
    br = S.obj("MG_Bridge", S.rbox((0.036, 0.024, 0.130), (px / 2 - 0.004, py / 2, 0.110), 0.008, 2, 6), M["dark"])
    S.soften(br, 0.002, 2, 30)
    inlet = S.obj("MG_Inlet", S.lathe_bm([(0, 0), (0.0075, 0), (0.0075, 0.010), (0.0055, 0.012), (0.0055, 0.026),
                                          (0.0045, 0.028), (0, 0.028)], (0, 0, 0), 32), M["black"])
    inlet.rotation_euler = (0, R(-90), 0)
    inlet.location = (px - RP + 0.004, py, 0.060)
    # lever hinge on top of the barrel
    hinge = S.obj("MG_Hinge", S.cyl_bm(0.008, 0.034, (px, py, 0.194), "Y", 40), M["dark"])
    pin = S.obj("MG_Pin", S.cyl_bm(0.0035, 0.037, (px, py, 0.194), "Y", 24), M["steel"])
    parts += [bar, br, inlet, hinge, pin]
    return parts


def lever(M):
    """Blue lever folded down along the outer side of the barrel."""
    px, py = PXY
    xo = px - RP - 0.0068
    n = 16
    # build as a loft of section rings in the YX plane at each z
    bm_rings = []
    for i in range(n + 1):
        t = i / n
        z = 0.200 - t * 0.175
        x = xo - 0.004 * math.sin(math.pi * t)
        w = 0.024 if t > 0.5 else 0.018 + 0.006 * t / 0.5
        th = 0.013 if t > 0.5 else 0.010
        ring = []
        for k in range(24):
            a = 2 * math.pi * k / 24
            c, s = math.cos(a), math.sin(a)
            ring.append((x + th / 2 * math.copysign(abs(c) ** 0.5, c), py + w / 2 * math.copysign(abs(s) ** 0.5, s), z))
        bm_rings.append(ring)
    lv = S.obj("MG_Lever", S.loft_bm(bm_rings[::-1]), M["blue"])
    sm = lv.modifiers.new("Smooth", "SUBSURF")
    sm.levels = sm.render_levels = 1
    grip = S.obj("MG_LeverGrip", S.rbox((0.004, 0.020, 0.070), (xo - 0.0075, py, 0.065), 0.0018, 2, 3), M["rubber"])
    S.soften(grip, 0.001, 2, 30)
    return [lv, grip]


def hose(M):
    px, py = PXY
    r = 0.0045
    x0 = px - RP - 0.024
    pts = [(x0 + 0.002, py, 0.060), (x0 - 0.012, py - 0.004, 0.054), (x0 - 0.030, py - 0.020, 0.025),
           (x0 - 0.040, py - 0.060, r), (x0 - 0.010, py - 0.110, r), (0.040, -0.120, r), (0.100, -0.090, r),
           (0.110, -0.040, r), (0.085, -0.005, r)]
    h = P.hose("MG_Hose", pts, r, 0.003, M["clear"], res=24)
    # float and prefilter at the end
    p, q = Vector(pts[-1]), Vector(pts[-2])
    d = (p - q).normalized()
    ang = math.atan2(d.y, d.x)
    pre = S.obj("MG_Prefilter", S.lathe_bm([(0, 0), (0.0095, 0), (0.0105, 0.003), (0.0105, 0.042), (0.0095, 0.045),
                                            (0, 0.045)], (0, 0, 0), 48), M["mesh"])
    ends = [S.obj(f"MG_PreEnd{k}", S.cyl_bm(0.011, 0.005, (0, 0, z), "Z", 48), M["dark"]) for k, z in
            enumerate((0.0025, 0.0425))]
    flt = S.obj("MG_Float", S.lathe_bm([(0, -0.024), (0.006, -0.024), (0.012, -0.018), (0.0135, -0.010),
                                        (0.0135, -0.004), (0.006, 0.0), (0, 0.0)], (0, 0, 0), 48), M["blue"])
    S.group("MG_EndG", [pre, flt] + ends, tuple(p + d * 0.026 + Vector((0, 0, 0.0135 - r))), (0, R(90), ang))
    return [h]


def build_model():
    S.clear_product()
    M = mats()
    body(M)
    lever(M)
    hose(M)
    # turn the whole purifier so the barrel and lever come round toward the camera
    tops = [o for o in S.prod_coll().objects if o.parent is None]
    S.group("MG_All", tops, (0, 0, 0), (0, 0, R(50)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.66, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
