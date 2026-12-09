"""Milwaukee M18 FUEL Hatchet 20 cm pruning saw (M18 FHS20), hero model
(item: data/items/recovery/battery-saw.json).

pick.dimensions_mm is null. One WebSearch (Milwaukee datasheet and the US 3004-20 listing): 20 cm bar,
3/8 in chain pitch, 1.1 mm gauge, overall about 503 x 251 x 102 mm, 3.1 kg with the 5.5 Ah pack. Built
as the shared M18 XC 5.0 pack (tools/blender/m18.py) slid into the receiver under the rear handle; the
red motor housing from a side outline with the black clutch cover and vent grille, the rubber front
handle arching over the top, the black hand guard, the felling dogs; the closed rear handle with its red
trigger and lock-off; the grey 20 cm bar with the chain of drive links and cutters run round it. Shown
standing on the pack and housing feet, bar to the right.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/battery_saw.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector, Matrix
import materials as MAT, shapes as S, studio, m18 as M18
for _m in (MAT, S, studio, M18):
    importlib.reload(_m)

ITEM = "battery-saw"
BAR_Z = 0.085
BAR_Y = -0.046        # bar plane on the camera side of the housing
BAR_X0, BAR_X1 = 0.030, 0.252
BAR_H = 0.042         # bar height at the root
NOSE_R = 0.0165
PITCH = 0.009525      # 3/8 in


def bar_outline(off=0.0, n_arc=24):
    """Bar outline in XZ (counter-clockwise from the root bottom), offset outward by `off`."""
    hr = BAR_H / 2 + off
    nr = NOSE_R + off
    cx = BAR_X1 - NOSE_R
    pts = []
    for i in range(21):                       # bottom edge root -> nose
        t = i / 20
        x = BAR_X0 + (cx - BAR_X0) * t
        h = hr + (nr - hr) * t
        pts.append((x, BAR_Z - h))
    for i in range(1, n_arc):                 # nose
        a = -math.pi / 2 + math.pi * i / n_arc
        pts.append((cx + nr * math.cos(a), BAR_Z + nr * math.sin(a)))
    for i in range(21):                       # top edge nose -> root
        t = i / 20
        x = cx + (BAR_X0 - cx) * t
        h = nr + (hr - nr) * t
        pts.append((x, BAR_Z + h))
    return pts


def resample(pts, step):
    """Points every `step` along an open polyline, with the tangent at each."""
    out, acc = [], 0.0
    seg = [(Vector((*a, 0)), Vector((*b, 0))) for a, b in zip(pts, pts[1:])]
    d = 0.0
    for a, b in seg:
        L = (b - a).length
        while d <= L:
            p = a + (b - a) * (d / L)
            out.append(((p.x, p.y), (b - a).normalized()))
            d += step
        d -= L
    return out


def mats():
    M = M18.mats("HS")
    M["bar"] = MAT.metal("HS_Bar", "#7c8084", 0.42)
    M["chain"] = MAT.metal("HS_Chain", "#4a4d51", 0.35)
    M["cutter"] = MAT.metal("HS_Cutter", "#c9ccd0", 0.22)
    return M


def housing(M):
    parts = []
    out = S.smooth_outline([(-0.138, 0.060), (-0.138, 0.165), (-0.115, 0.197), (0.000, 0.197), (0.045, 0.168),
                            (0.058, 0.070), (0.046, 0.018), (-0.112, 0.018)], 3)
    h = S.obj("HS_Housing", S.profile_bm(out, 0.078, 0.0, "XZ"), M["red"])
    S.soften(h, 0.010, 4, 30)
    parts.append(h)
    # black clutch / bar cover on the camera side, over the bar root
    cov = S.smooth_outline([(-0.025, 0.055), (-0.025, 0.118), (0.000, 0.132), (0.062, 0.124), (0.076, 0.104),
                            (0.076, 0.062), (0.058, 0.044), (0.000, 0.044)], 3)
    c = S.obj("HS_Cover", S.profile_bm(cov, 0.012, -0.0565, "XZ"), M["black"])
    S.soften(c, 0.005, 3, 30)
    parts.append(c)
    # black skid along the bottom of the housing
    sk = S.obj("HS_Skid", S.rbox((0.168, 0.082, 0.024), (-0.042, 0, 0.026), 0.010, 0, 8), M["black"])
    S.soften(sk, 0.004, 3, 30)
    parts.append(sk)
    # bar nuts on the cover
    for x in (0.030, 0.052):
        parts.append(S.obj(f"HS_BarNut{x}", S.hex_bm(0.0060, 0.006, (x, -0.0635, BAR_Z), "Y"), M["steel"]))
    # vent grille on the rear of the housing side
    for k in range(7):
        parts.append(S.obj(f"HS_Vent{k}", S.rbox((0.0035, 0.004, 0.034), (-0.118 + k * 0.0075, -0.0395, 0.105),
                                                 0.0015, 1, 4), M["hole"]))
    # felling dogs at the bar root, under the cover
    for k in range(3):
        z = 0.048 + k * 0.011
        parts.append(S.obj(f"HS_Dog{k}", S.profile_bm([(0.078, z - 0.005), (0.090, z), (0.078, z + 0.005)], 0.003,
                                                      -0.036, "XZ"), M["dark_steel"]))
    # wordmark and model line on the housing side
    parts.append(S.text("HS_Brand", "MILWAUKEE", "impact.ttf", 0.0125, (-0.124, -0.0395, 0.160), M["white"],
                        align="LEFT", spacing=1.05))
    parts.append(S.plate("HS_FuelBadge", 0.036, 0.011, (-0.106, -0.0395, 0.146), M["black"], r=0.002))
    parts.append(S.text("HS_Fuel", "FUEL", "impact.ttf", 0.0082, (-0.106, -0.0398, 0.1428), M["print_red"],
                        align="CENTER"))
    parts.append(S.text("HS_Model", "HATCHET", "arialbd.ttf", 0.0062, (-0.124, -0.0395, 0.131), M["white"],
                        align="LEFT", spacing=1.1))
    return parts


def handles(M):
    parts = []
    # rubber front handle arching over the top of the housing
    parts.append(S.tube("HS_FrontHandle", [(-0.112, 0, 0.188), (-0.095, 0, 0.226), (-0.040, 0, 0.234),
                                           (0.010, 0, 0.226), (0.030, 0, 0.190)], 0.0135, M["rubber"], res=24))
    # black hand guard in front of it
    g = S.profile_bm(S.smooth_outline([(0.050, 0.150), (0.060, 0.150), (0.078, 0.252), (0.068, 0.252)], 2),
                     0.074, 0.0, "XZ")
    gd = S.obj("HS_Guard", g, M["rubber"])
    S.soften(gd, 0.003, 2, 30)
    parts.append(gd)
    # rear handle: closed loop from the housing back and down to the battery receiver
    parts.append(S.tube("HS_RearGrip", [(-0.125, 0, 0.180), (-0.165, 0, 0.188), (-0.212, 0, 0.170),
                                        (-0.236, 0, 0.128), (-0.228, 0, 0.088)], 0.0165, M["rubber"], res=24))
    trig = S.smooth_outline([(-0.185, 0.168), (-0.160, 0.172), (-0.158, 0.150), (-0.178, 0.154)], 2)
    t = S.obj("HS_Trigger", S.profile_bm(trig, 0.014, 0.0, "XZ"), M["red"])
    S.soften(t, 0.002, 2, 30)
    parts.append(t)
    lock = S.obj("HS_LockOff", S.rbox((0.022, 0.016, 0.008), (-0.172, 0, 0.205), 0.003, 1, 6), M["red"])
    S.soften(lock, 0.0015, 2, 30)
    parts.append(lock)
    # battery receiver under the rear handle
    rc = S.obj("HS_Receiver", S.rbox((0.124, 0.080, 0.026), (-0.190, 0, 0.077), 0.008, 0, 6), M["red"])
    S.soften(rc, 0.004, 3, 30)
    parts.append(rc)
    return parts


def bar_chain(M):
    parts = []
    bm = S.profile_bm(bar_outline(), 0.0045, BAR_Y, "XZ")
    b = S.obj("HS_Bar", bm, M["bar"])
    S.soften(b, 0.0008, 2, 30)
    parts.append(b)
    # bar print and the nose sprocket rivet
    parts.append(S.text("HS_BarPrint", "MILWAUKEE", "impact.ttf", 0.0110, (0.105, BAR_Y - 0.0024, BAR_Z - 0.0045),
                        M["white"], align="CENTER", spacing=1.08))
    parts.append(S.text("HS_BarSize", '8" / 20 cm', "arialbd.ttf", 0.0042, (0.190, BAR_Y - 0.0024, BAR_Z - 0.002),
                        M["white"], align="CENTER"))
    parts.append(S.obj("HS_Rivet", S.cyl_bm(0.0042, 0.0052, (BAR_X1 - NOSE_R, BAR_Y, BAR_Z), "Y", 24), M["steel"]))
    # chain: side straps every half pitch round the bar, cutters every other drive link
    path = bar_outline(0.0018)
    links = resample(path, PITCH / 2)
    for k, ((x, z), tan) in enumerate(links):
        if x < BAR_X0 + 0.030:
            continue                          # under the cover
        ang = math.atan2(tan.y, tan.x)
        cutter = (k % 4 == 0)
        size = (PITCH * 0.52, 0.0065, 0.0052 if not cutter else 0.0072)
        # the outline runs counter-clockwise, so the outward normal is the link's local -z
        lb = S.rbox(size, (0, 0, -(size[2] / 2 - 0.0015)), 0.0012, 1, 3)
        o = S.obj(f"HS_Link{k}", lb, M["cutter"] if cutter else M["chain"])
        o.location = (x, BAR_Y, z)
        o.rotation_euler = (0, -ang, 0)
        parts.append(o)
    return parts


def build_model():
    S.clear_product()
    M = mats()
    pack = M18.battery("HS_Bat", M, (-0.195, 0, 0))
    parts = [pack] + housing(M) + handles(M) + bar_chain(M)
    S.group("HS", parts, (0, 0, 0), (0, 0, math.radians(15)))
    return S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    size = build_model()
    studio.frame_camera(size)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
