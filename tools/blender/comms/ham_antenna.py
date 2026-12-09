"""Dual-band VHF/UHF antenna and NMO mount for the ham radio, hero model
(item: data/items/comms/ham-antenna.json).

No model is selected (Diamond / Comet class); pick.dimensions_mm is null. Modelled on the Comet
SBB-5NMO class (one WebSearch: 965 mm long, NMO base, 2 m 1/2 wave and 70 cm 2 x 5/8 wave, black
phasing coil part way up). No brand is printed. The whip is too long for the standard framing,
so the hero is cropped: a brushed stainless Z bracket (the bumper-corner mount in the rig,
estimated 2 mm, 50 mm wide, 80 mm rise) holds the NMO mount; the camera frames the bracket, the
chrome NMO base and the black base section; the whip and its phasing coil run out of the top of
the frame. The pre-wired RG-58 coax drops from the mount and coils on the sweep, ending in a
PL-259 plug.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/ham_antenna.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
from mathutils import Vector
import bpy
import materials as MAT, shapes as S, studio, radio as R
for _m in (MAT, S, studio, R):
    importlib.reload(_m)

ITEM = "ham-antenna"
ANT_LEN = 0.965
T = 0.002                          # bracket plate
RISE = 0.080                       # bracket height
BW = 0.050                         # bracket width (x)
ROT = math.radians(-25)


def mats():
    return {
        "steel": MAT.brushed_aluminium("HA_Stainless", (0.70, 0.71, 0.72, 1), 0.25, "Z"),
        "chrome": MAT.metal("HA_Chrome", "#d8dadc", 0.10),
        "whip": MAT.metal("HA_Whip", "#b9bcbf", 0.20),
        "black": MAT.plastic("HA_Black", "#151617", 0.40, 2200, 0.05),
        "rubber": MAT.rubber("HA_Rubber", "#141516", 0.75),
        "coax": MAT.rubber("HA_Coax", "#121314", 0.5),
        "thread": MAT.threaded("HA_Thread", "#d0d2d4", 0.25, 0.0012, "Z"),
        "brass": MAT.metal("HA_Brass", "#c9a45c", 0.25),
    }


def assembly(M):
    """Z bracket (bottom flange toward -y on the floor, top flange toward +y) with the antenna."""
    p = []
    bot = S.obj("HA_BrBot", S.box_bm((BW, 0.040, T), (0, -0.020, T / 2)), M["steel"])
    for k, x in enumerate((-0.013, 0.013)):
        S.cut(bot, S.rbox((0.0065, 0.016, 0.02), (x, -0.022, 0), 0.0032, 2, 6), f"HA_BotSlot{k}_cut")
    web = S.obj("HA_BrWeb", S.box_bm((BW, T, RISE), (0, T / 2, RISE / 2)), M["steel"])
    top = S.obj("HA_BrTop", S.box_bm((BW, 0.050, T), (0, 0.025, RISE - T / 2)), M["steel"])
    S.cut(top, S.cyl_bm(0.0095, 0.02, (0, 0.027, RISE), "Z", 48), "HA_TopHole_cut")
    for o in (bot, web, top):
        S.soften(o, 0.0005, 1, 40)
        p.append(o)
    ax, ay, zt = 0, 0.027, RISE
    # NMO mount: rubber seal and chrome ring on top, body and coax under the flange
    p.append(S.obj("HA_Seal", S.cyl_bm(0.0175, 0.0015, (ax, ay, zt + 0.00075), "Z", 64), M["rubber"]))
    ring = S.obj("HA_NMORing", S.cyl_bm(0.0165, 0.006, (ax, ay, zt + 0.0045), "Z", 64, r2=0.0150), M["chrome"])
    S.soften(ring, 0.001, 2, 35)
    p.append(ring)
    p.append(S.obj("HA_NMOBody", S.cyl_bm(0.0125, 0.020, (ax, ay, zt - T - 0.010), "Z", 48), M["chrome"]))
    p.append(S.obj("HA_NMONut", S.hex_bm(0.0155, 0.005, (ax, ay, zt - T - 0.0025)), M["chrome"]))
    # antenna base: knurled NMO coupling, black base section, chrome ferrule
    z = zt + 0.0075
    p.append(S.soften(S.obj("HA_Coupling", R.knurl_bm(0.0145, 0.016, (ax, ay, z + 0.008), "Z", 44, 0.0005),
                            M["black"]), 0.0006, 2, 50))
    hb = S.obj("HA_Base", S.cyl_bm(0.0105, 0.060, (ax, ay, z + 0.046), "Z", 48, r2=0.0075), M["black"])
    S.soften(hb, 0.0015, 3, 30)
    p.append(hb)
    p.append(S.soften(S.obj("HA_Ferrule", S.cyl_bm(0.0058, 0.016, (ax, ay, z + 0.084), "Z", 40, r2=0.0042),
                            M["chrome"]), 0.0008, 2, 35))
    zw = z + 0.092
    zc = zw + 0.330                                           # phasing coil
    p.append(R.whip("HA_Whip1", zw, zc - 0.022, 0.0024, 0.0021, M["whip"], ax, ay))
    coil = S.obj("HA_Coil", S.cyl_bm(0.0058, 0.044, (ax, ay, zc), "Z", 40), M["black"])
    S.soften(coil, 0.0018, 3, 30)
    p.append(coil)
    top_z = zt + 0.0075 + ANT_LEN
    p.append(R.whip("HA_Whip2", zc + 0.022, top_z - 0.004, 0.0020, 0.0013, M["whip"], ax, ay))
    p.append(S.obj("HA_Tip", S.cyl_bm(0.0022, 0.006, (ax, ay, top_z - 0.001), "Z", 20, r2=0.0016), M["black"]))
    return p


def build_model():
    S.clear_product()
    M = mats()
    S.group("HA_Mount", assembly(M), (0, 0, 0), (0, 0, ROT))
    c, s = math.cos(ROT), math.sin(ROT)

    def w(x, y, z):
        return (x * c - y * s, x * s + y * c, z)
    # coax from the bottom of the NMO body down under the top flange, out onto the sweep
    zb = RISE - T - 0.020
    pts = [w(0, 0.027, zb), w(0, 0.030, zb - 0.025), w(0.010, 0.050, 0.010), w(0.040, 0.075, 0.003),
           w(0.095, 0.060, 0.003), w(0.110, 0.000, 0.003), w(0.075, -0.050, 0.003), w(0.020, -0.075, 0.003),
           w(-0.040, -0.075, 0.003), w(-0.070, -0.105, 0.003)]
    pts = [(x, y, max(zz, 0.0027)) for x, y, zz in pts]
    R.coax("HA_Coax", pts, M["coax"], r=0.0026)
    d = (Vector(pts[-1]) - Vector(pts[-2])).normalized()
    d.z = 0
    d.normalize()
    p0 = Vector(pts[-1])
    for k, (r, ln, mk) in enumerate(((0.0058, 0.012, "steel"), (0.0090, 0.020, "chrome"))):
        bm = R.knurl_bm(r, ln, (0, 0, 0), "Z", 28, 0.0004) if k else S.cyl_bm(r, ln, (0, 0, 0), "Z", 32)
        o = S.obj(f"HA_PL259_{k}", bm, M[mk])
        o.location = p0 + d * (0.006 + k * 0.016)
        o.location.z = 0.009 if k else 0.006
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        S.soften(o, 0.0006, 2, 40)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    # crop: frame the mount and base with the upper whip hidden from the fit; the whip then runs
    # out of the top of the frame
    sx, sy, _ = S.center_layout()
    studio.frame_camera((sx, sy, 0.30))          # aim low, not at the middle of the whip
    for n in ("HA_Whip1", "HA_Coil", "HA_Whip2", "HA_Tip"):
        bpy.data.objects[n].hide_render = True
    studio.fit_frame(0.70, 0.76, drop=-0.03)
    for n in ("HA_Whip1", "HA_Coil", "HA_Whip2", "HA_Tip"):
        bpy.data.objects[n].hide_render = False
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
