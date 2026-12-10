"""Caframo (SEEKR) Sirocco II 12/24 V gimbal fan, hero model (item: data/items/sleep/ventilation-fan.json).

The item is two fans; one is shown. The item gives the weight (1.25 kg) and draw (0.12-0.35 A) but no
size; the model uses an overall size of about 210 x 115 x 265 mm (a 7 inch, 175 mm fan head), an
estimate from maker photos. Shape from maker photos: a fan head with three blades inside a round
grille (concentric rings and a cross of spokes, centre badge, a rear cage round the motor pod), carried
on side pivots inside a gimbal ring that swivels on a moulded wall-mount base with a speed switch and
lead; shown standing on its base as a desk fan, head tilted slightly up. Colour shown: black. Ring
counts, blade shape and base details are estimates; no logo.

Built from scripted geometry (parts.py, packables.py for the rings, shapes.py, materials.py). No outside
assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/ventilation_fan.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bmesh
from mathutils import Vector, Matrix
import materials as MAT, shapes as S, studio, parts as PT, packables as PK
for _m in (MAT, S, studio, PT, PK):
    importlib.reload(_m)

ITEM = "ventilation-fan"
R = math.radians
RG = 0.0875          # head (grille rim) outer radius
RR_O, RR_I = 0.110, 0.099   # gimbal ring radii
ZB = 0.034           # base height
ZC = ZB + 0.012 + RR_O       # head / ring centre height
TILT = 12.0


def mats():
    return {
        "body": MAT.plastic("FN_Body", "#1b1c1e", 0.36, 2400, 0.04),
        "grille": MAT.plastic("FN_Grille", "#151617", 0.4, 2600, 0.03),
        "blade": MAT.plastic("FN_Blade", "#202124", 0.3, 2600, 0.03),
        "badge": MAT.plastic("FN_Badge", "#2a2c2f", 0.3, 2600, 0.03),
        "knob": MAT.rubber("FN_Knob", "#121314", 0.6),
        "cable": MAT.rubber("FN_Cable", "#141516", 0.55),
        "print": MAT.simple("FN_Print", "#cfd2d4", 0.5),
    }


def torus(name, R0, a, z, mat, segs=96):
    ob = S.obj(name, PK.torus_bm(R0, a, a, z, segs, 10), mat)
    return ob


def head(M):
    """Fan head built with its axis along +Z (front up), returned as a list of objects."""
    o = []
    band = S.obj("FN_Band", S.lathe_bm([(RG - 0.006, -0.020), (RG, -0.017), (RG + 0.001, 0.0), (RG, 0.020), (RG - 0.006, 0.024),
                                        (RG - 0.009, 0.020), (RG - 0.009, -0.016)], (0, 0, 0), 96, caps=False), M["body"])
    o.append(band)
    pod = S.obj("FN_Pod", S.lathe_bm([(0, -0.058), (0.020, -0.058), (0.030, -0.052), (0.036, -0.040), (0.038, -0.022),
                                       (0.032, -0.012), (0, -0.012)], (0, 0, 0), 64), M["body"])
    o.append(pod)
    # front grille: three domed rings, a cross of spokes and a centre badge
    for k, (r, z) in enumerate(((0.071, 0.022), (0.054, 0.025), (0.037, 0.027))):
        o.append(torus(f"FN_FRing{k}", r, 0.0017, z, M["grille"]))
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 4
        p0 = Vector((0.015 * math.cos(a), 0.015 * math.sin(a), 0.028))
        p1 = Vector(((RG - 0.006) * math.cos(a), (RG - 0.006) * math.sin(a), 0.020))
        o.append(S.tube(f"FN_FSpoke{k}", [p0, p0.lerp(p1, 0.5) + Vector((0, 0, 0.0015)), p1], 0.0019, M["grille"]))
    for k in range(16):
        a = 2 * math.pi * k / 16
        p0 = Vector((0.037 * math.cos(a), 0.037 * math.sin(a), 0.027))
        p1 = Vector(((RG - 0.007) * math.cos(a), (RG - 0.007) * math.sin(a), 0.021))
        o.append(S.tube(f"FN_FRib{k}", [p0, p1], 0.0011, M["grille"], smooth_pts=False))
    badge = S.obj("FN_Badge", S.lathe_bm([(0, 0.027), (0.017, 0.027), (0.017, 0.030), (0.014, 0.0325), (0, 0.033)], (0, 0, 0), 48),
                  M["badge"])
    S.sharpen(badge, 40)
    o.append(badge)
    # rear cage
    for k, (r, z) in enumerate(((0.072, -0.018), (0.056, -0.016))):
        o.append(torus(f"FN_RRing{k}", r, 0.0016, z, M["grille"]))
    for k in range(12):
        a = 2 * math.pi * k / 12
        p0 = Vector((0.034 * math.cos(a), 0.034 * math.sin(a), -0.020))
        p1 = Vector(((RG - 0.007) * math.cos(a), (RG - 0.007) * math.sin(a), -0.016))
        o.append(S.tube(f"FN_RRib{k}", [p0, p1], 0.0012, M["grille"], smooth_pts=False))
    # blades
    hub = S.obj("FN_Hub", S.lathe_bm([(0, -0.010), (0.018, -0.010), (0.019, 0.004), (0.012, 0.010), (0, 0.011)], (0, 0, 0), 48),
                M["blade"])
    o.append(hub)
    for k in range(3):
        bm = bmesh.new()
        n_u, n_v = 10, 6
        vs = []
        for i in range(n_u + 1):
            t = i / n_u
            r = 0.016 + t * 0.054
            half = 0.016 + 0.020 * math.sin(math.pi * min(t * 1.1, 1.0)) ** 0.7
            row = []
            for j in range(n_v + 1):
                s = -1 + 2 * j / n_v
                ang = s * half / r
                pitch = R(28) * (1 - 0.35 * t)
                row.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), -s * half * math.tan(pitch) * 0.6)))
            vs.append(row)
        for i in range(n_u):
            for j in range(n_v):
                bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
        b = S.obj(f"FN_Blade{k}", bm, M["blade"])
        sol = b.modifiers.new("T", "SOLIDIFY")
        sol.thickness = 0.0016
        b.modifiers.new("Sub", "SUBSURF").levels = 1
        b.rotation_euler = (0, 0, 2 * math.pi * k / 3 + 0.3)
        o.append(b)
    # side pivots
    for s in (-1, 1):
        pv = S.obj(f"FN_Pivot{s}", S.cyl_bm(0.0095, 0.014, (s * (RG + 0.006), 0, 0), "X", 32), M["body"])
        S.sharpen(pv, 40)
        o.append(pv)
    return o


def gimbal(M):
    ring = PT.ring("FN_Gimbal", RR_O, RR_I, 0.020, (0, 0.010, ZC), M["body"], rot=(R(90), 0, 0), segs=96, round_=0.0)
    S.soften(ring, 0.0025, 3, 30)
    for s in (-1, 1):
        S.obj(f"FN_RingBoss{s}", S.cyl_bm(0.013, 0.012, (s * (RR_O - 0.001), 0, ZC), "X", 32), M["body"])
    stem = S.obj("FN_Stem", S.cyl_bm(0.016, 0.016, (0, 0, ZB + 0.008), "Z", 48), M["body"])
    S.soften(stem, 0.002, 2, 30)


def base(M):
    b = S.obj("FN_Base", S.rbox((0.135, 0.085, ZB), (0, 0, ZB / 2), 0.022, 2, 10), M["body"])
    S.soften(b, 0.006, 4, 30)
    for k in range(5):
        S.obj(f"FN_Rib{k}", S.rbox((0.004, 0.060, 0.002), (-0.052 + k * 0.007, 0, ZB + 0.0003), 0.0018, 2, 4), M["grille"])
    kn = S.obj("FN_Knob", S.lathe_bm([(0, 0), (0.010, 0), (0.010, 0.010), (0.008, 0.013), (0, 0.013)], (0, 0, 0), 32), M["knob"])
    kn.rotation_euler = (R(90), 0, 0)
    kn.location = (0.040, -0.0425 + 0.004, ZB * 0.55)
    S.obj("FN_KnobMark", S.box_bm((0.0016, 0.001, 0.007), (0.040, -0.0425 - 0.009, ZB * 0.55 + 0.003)), M["print"])
    for k, t in enumerate(("0", "1", "2", "3")):
        a = R(150 - k * 40)
        S.text(f"FN_Sp{k}", t, "arialbd.ttf", 0.0045, (0.040 + 0.0145 * math.cos(a), -0.0427, ZB * 0.55 + 0.0145 * math.sin(a) - 0.0016),
               M["print"], align="CENTER", extrude=0.00005)
    S.tube("FN_Lead", [(-0.050, 0.040, 0.010), (-0.060, 0.075, 0.004), (-0.050, 0.130, 0.004), (0.020, 0.160, 0.004),
                       (0.090, 0.150, 0.004)], 0.0028, M["cable"])


def build_model():
    S.clear_product()
    M = mats()
    base(M)
    gimbal(M)
    objs = head(M)
    S.group("FN_Head", objs, loc=(0, 0.010, ZC), rot=(R(90 - TILT), 0, 0))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.60, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
