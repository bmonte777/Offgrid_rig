"""Sirio Turbo 2000 PL CB antenna and mount, hero model (item: data/items/comms/cb-antenna.json).

1435 mm long without its base (pick.dimensions_mm). The whip is too long for the standard
framing, so the hero is cropped: the antenna stands full length on its chrome PL/DV foot and the
camera frames the foot, the black loading-coil base and the lower whip, which runs out of the
top of the frame. The stainless angle bracket it bolts to (on the winch bumper in the rig) lies
beside it with its fixings, and the coax tail with its PL-259 plug coils on the sweep.
Built from the Sirio and retailer photos: chrome PL-259 coupling, black tapered base housing
over the loading coil with moulded rings, chrome ferrule, tapered stainless 17-7 PH whip;
foot and bracket sizes are estimates (DV foot about 40 mm across, bracket 2 mm stainless,
70 x 50 mm legs).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/cb_antenna.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
import materials as MAT, shapes as S, studio, radio as R
for _m in (MAT, S, studio, R):
    importlib.reload(_m)

ITEM = "cb-antenna"
ANT_LEN = 1.435
AX, AY = 0.020, 0.030              # antenna position on the sweep


def mats():
    return {
        "chrome": MAT.metal("CA_Chrome", "#d8dadc", 0.10),
        "steel": MAT.brushed_aluminium("CA_Stainless", (0.70, 0.71, 0.72, 1), 0.25, "Z"),
        "whip": MAT.metal("CA_Whip", "#b9bcbf", 0.22),
        "base": MAT.simple("CA_Base", "#0a0b0c", 0.46),
        "coax": MAT.rubber("CA_Coax", "#121314", 0.5),
        "thread": MAT.threaded("CA_Thread", "#d0d2d4", 0.25, 0.0015, "Z"),
        "brass": MAT.metal("CA_Brass", "#c9a45c", 0.25),
        "ptfe": MAT.simple("CA_Ptfe", "#eceae4", 0.5),
        "hole": MAT.simple("CA_Hole", (0.004, 0.004, 0.004, 1), 0.7),
        "print": MAT.simple("CA_Print", "#cfd2d5", 0.5),
    }


def antenna(M):
    """Antenna on its DV foot, built at the origin, bottom on the floor."""
    p = []
    p.append(S.soften(S.obj("CA_FootFlange", S.cyl_bm(0.020, 0.005, (0, 0, 0.0025), "Z", 64), M["chrome"]), 0.0012, 2, 35))
    p.append(S.soften(S.obj("CA_FootBody", S.cyl_bm(0.0145, 0.016, (0, 0, 0.013), "Z", 64, r2=0.0125), M["chrome"]),
                      0.0012, 2, 35))
    p.append(S.obj("CA_FootNut", S.hex_bm(0.016, 0.004, (0, 0, 0.0070)), M["chrome"]))
    p.append(S.obj("CA_FootSide", S.cyl_bm(0.0085, 0.016, (0.016, 0, 0.011), "X", 32), M["chrome"]))  # SO-239 tail
    # PL-259 coupling (knurled) and base
    p.append(S.soften(S.obj("CA_PLRing", R.knurl_bm(0.0118, 0.018, (0, 0, 0.030), "Z", 40, 0.0005), M["chrome"]),
                      0.0006, 2, 50))
    z = 0.039
    zb = z + 0.215                                          # top of the black coil housing
    hb = S.obj("CA_Housing", S.cyl_bm(0.0130, zb - z, (0, 0, (z + zb) / 2), "Z", 48, r2=0.0092), M["base"])
    S.soften(hb, 0.0015, 3, 30)
    p.append(hb)
    for i in range(4):                                       # moulded rings near the bottom
        zz = z + 0.010 + i * 0.006
        rr = 0.0130 - (zz - z) / (zb - z) * 0.0038 + 0.0006
        p.append(S.soften(S.obj(f"CA_Ring_{i}", S.cyl_bm(rr, 0.0025, (0, 0, zz), "Z", 48), M["base"]), 0.0008, 2, 35))
    p.append(S.text("CA_Logo", "SIRIO", "bahnschrift.ttf", 0.0070, (0.0027, -0.0123, z + 0.070), M["print"], align="CENTER",
                    facing=(math.radians(90), math.radians(-90), 0)))
    p.append(S.soften(S.obj("CA_Ferrule", S.cyl_bm(0.0068, 0.022, (0, 0, zb + 0.009), "Z", 40, r2=0.0050), M["chrome"]),
                      0.001, 2, 35))
    p.append(S.obj("CA_SetScrew", S.cyl_bm(0.0015, 0.004, (0, -0.0060, zb + 0.012), "Y", 12), M["hole"]))
    top = 0.039 + ANT_LEN
    p.append(R.whip("CA_Whip", zb + 0.016, top, 0.0030, 0.0011, M["whip"]))
    p.append(S.obj("CA_Tip", S.cyl_bm(0.0022, 0.006, (0, 0, top + 0.003), "Z", 20, r2=0.0012), M["base"]))
    return p


def bracket(M):
    """Stainless angle bracket lying on the sweep (horizontal leg down), built at the origin."""
    p = []
    t = 0.002
    h = S.obj("CA_BrH", S.box_bm((0.070, 0.050, t), (0, 0, t / 2)), M["steel"])
    S.cut(h, S.cyl_bm(0.0085, 0.02, (0.010, 0, 0), "Z", 48), "CA_BrHole_cut")
    for k, x in enumerate((-0.022,)):
        S.cut(h, S.rbox((0.014, 0.0065, 0.02), (x, 0, 0), 0.003, 2, 6), f"CA_BrSlot{k}_cut")
    v = S.obj("CA_BrV", S.box_bm((t, 0.050, 0.050), (-0.035 + t / 2, 0, 0.025)), M["steel"])
    for k, yy in enumerate((-0.012, 0.012)):
        S.cut(v, S.cyl_bm(0.0042, 0.02, (-0.035, yy, 0.032), "X", 24), f"CA_BrVHole{k}_cut")
    for o in (h, v):
        S.soften(o, 0.0004, 1, 40)
        p.append(o)
    # two M8 bolts with nuts lying beside
    for k in range(2):
        y0 = -0.040 - k * 0.016
        p.append(S.obj(f"CA_BoltHead{k}", S.hex_bm(0.0075, 0.0055, (0.012, y0, 0.0065), "X"), M["steel"]))
        p.append(S.obj(f"CA_BoltShank{k}", S.cyl_bm(0.004, 0.025, (0.027, y0, 0.0065), "X", 24), M["thread"]))
    return p


def build_model():
    S.clear_product()
    M = mats()
    S.group("CA_Antenna", antenna(M), (AX, AY, 0), (0, 0, math.radians(-20)))
    S.group("CA_Bracket", bracket(M), (-0.062, -0.030, 0), (0, 0, math.radians(30)))
    # coax tail from the foot's SO-239 side, a loose loop on the sweep, PL-259 plug at the end
    c, s = math.cos(math.radians(-20)), math.sin(math.radians(-20))
    sx, sy = AX + 0.024 * c, AY + 0.024 * s
    pts = [(sx, sy, 0.011), (sx + 0.018, sy - 0.006, 0.006), (sx + 0.040, sy - 0.020, 0.0035),
           (sx + 0.045, sy - 0.055, 0.0035), (sx + 0.015, sy - 0.075, 0.0035), (sx - 0.020, sy - 0.062, 0.0035),
           (sx - 0.022, sy - 0.040, 0.0035), (sx + 0.005, sy - 0.035, 0.0035), (sx + 0.035, sy - 0.050, 0.0035),
           (sx + 0.050, sy - 0.085, 0.0035), (sx + 0.040, sy - 0.110, 0.0035)]
    R.coax("CA_Coax", pts, M["coax"], r=0.0033)
    # PL-259 plug on the end, pointing along the last segment
    from mathutils import Vector
    d = (Vector(pts[-1]) - Vector(pts[-2])).normalized()
    p0 = Vector(pts[-1])
    for k, (r, ln, mk) in enumerate(((0.0060, 0.012, "steel"), (0.0090, 0.020, "chrome"))):
        o = S.obj(f"CA_PL259_{k}", R.knurl_bm(r, ln, (0, 0, 0), "Z", 28, 0.0004) if k else S.cyl_bm(r, ln, (0, 0, 0), "Z", 32),
                  M[mk])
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
    for n in ("CA_Whip", "CA_Tip"):
        bpy.data.objects[n].hide_render = True
    studio.fit_frame(0.70, 0.76, drop=-0.03)
    for n in ("CA_Whip", "CA_Tip"):
        bpy.data.objects[n].hide_render = False
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
