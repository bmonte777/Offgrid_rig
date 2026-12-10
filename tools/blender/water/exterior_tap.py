"""Exterior water outlet with hand shower, hero model (item: data/items/water/exterior-tap.json).

Reich water outlet set with the Charisma adjustable shower head and pump switch. Item: face about
90 x 96 mm, 62 mm cut-out, about 60 mm deep, detachable 2 m hose. Shape from shop photos as
remembered, details estimated: a white rounded-square wall housing with a recessed well behind a
hinged flap (shown open), the water socket in the well and the pump switch beside it, the round
body that goes into the wall cut-out behind; the white hand shower with a satin-chrome adjusting
ring round its spray face and rubber nozzles, plugged into the socket on its white PVC hose, which
lies in a loose loop on the floor. No logo or printing.

Built from scripted geometry (shapes.py, materials.py, parts.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/exterior_tap.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, parts as P
for _m in (MAT, S, studio, P):
    importlib.reload(_m)
from mathutils import Vector, Matrix

ITEM = "exterior-tap"
R = math.radians
HX, HY = 0.0, 0.0           # housing built at the origin, then placed by HOUSE_AT / HOUSE_ROT
HOUSE_AT = Vector((0.085, 0.060, 0.0))
HOUSE_ROT = R(30)           # face turned toward the camera
FW, FH, FT = 0.090, 0.096, 0.009


def mats():
    return {
        "white": MAT.plastic("ET_White", "#d8d8d4", 0.36, 2600, 0.03, 0.05),
        "well": MAT.plastic("ET_Well", "#bdbebb", 0.45, 2600, 0.03),
        "grey": MAT.plastic("ET_Grey", "#8e9295", 0.40, 2600, 0.03),
        "black": MAT.plastic("ET_Black", "#18191b", 0.42, 2600, 0.03),
        "chrome": MAT.metal("ET_Chrome", "#d6d8da", 0.16),
        "rubber": MAT.rubber("ET_Nozzle", "#2a2c2e", 0.6),
        "hose": MAT.plastic("ET_Hose", "#dcdcd8", 0.30, 1800, 0.02, 0.04),
        "hole": MAT.simple("ET_Hole", (0.01, 0.01, 0.01, 1), 0.8),
    }


def housing(M):
    parts = []
    zc = FH / 2
    face = S.obj("ET_Face", S.rbox((FW, FT, FH), (HX, HY + FT / 2, zc), 0.014, 1, 10), M["white"])
    S.soften(face, 0.0025, 3, 30)
    well = S.obj("ET_Well", S.rbox((0.066, 0.004, 0.064), (HX, HY - 0.0015, zc - 0.006), 0.010, 1, 10), M["well"])
    S.cut(face, S.rbox((0.066, 0.040, 0.064), (HX, HY + 0.011, zc - 0.006), 0.010, 1, 10), "ET_WellCut")
    back = S.obj("ET_Back", S.cyl_bm(0.031, 0.052, (HX, HY + FT + 0.026, zc), "Y", 96), M["white"])
    S.soften(back, 0.0015, 2, 30)
    parts += [face, well, back]
    # water socket (female coupling) in the well, left of centre
    sx, sz = HX - 0.010, zc - 0.012
    sock = S.obj("ET_Socket", S.lathe_bm([(0, 0), (0.013, 0), (0.013, 0.006), (0.0115, 0.008), (0.0085, 0.008),
                                          (0.0085, 0.004), (0, 0.004)], (0, 0, 0), 64), M["grey"])
    sock.rotation_euler = (R(90), 0, 0)
    sock.location = (sx, HY + 0.0055, sz)
    S.sharpen(sock, 35)
    # pump switch: small black rocker top right of the well
    sw = S.obj("ET_Switch", S.rbox((0.012, 0.007, 0.018), (HX + 0.018, HY + 0.002, zc + 0.006), 0.003, 1, 4),
               M["black"])
    S.soften(sw, 0.0008, 2, 30)
    parts += [sock, sw]
    # flap hinged at the top of the face, swung open upward
    hz = zc + FH / 2 - 0.010
    flap = S.obj("ET_Flap", S.rbox((0.076, 0.006, 0.072), (0, -0.003, -0.036), 0.011, 1, 10), M["white"])
    S.soften(flap, 0.0015, 2, 30)
    grip = S.obj("ET_FlapGrip", S.rbox((0.030, 0.003, 0.006), (0, -0.0065, -0.066), 0.0025, 1, 4), M["white"])
    S.soften(grip, 0.0008, 2, 30)
    hinge = S.obj("ET_Hinge", S.cyl_bm(0.0035, 0.060, (0, 0, 0), "X", 24), M["white"])
    for o in (flap, grip, hinge):
        o.parent = None
    g = S.group("ET_FlapGroup", [flap, grip, hinge], (HX, HY - 0.004, hz), (R(-118), 0, 0))
    parts.append(g)
    S.group("ET_Housing", parts, tuple(HOUSE_AT), (0, 0, HOUSE_ROT))
    rot = Matrix.Rotation(HOUSE_ROT, 3, "Z")
    sock_w = HOUSE_AT + rot @ Vector((sx, HY - 0.002, sz))
    normal = rot @ Vector((0, -1, 0))
    return parts, sock_w, normal


SH_A = R(-62)       # shower axis direction on the floor (radians from +X)
SH_P = Vector((-0.085, -0.035, 0.0))   # handle end (hose side)


def shower(M):
    """Charisma-type hand shower lying on the floor, spray face up and to the camera."""
    parts = []
    L = 0.150
    prof = [(0, -0.012), (0.0105, -0.012), (0.0115, -0.002), (0.0110, 0.0), (0.0118, 0.004), (0.0128, 0.040),
            (0.0140, 0.090), (0.0152, 0.125), (0.0160, L), (0.0150, L + 0.008), (0, L + 0.008)]
    handle = S.obj("ET_Handle", S.lathe_bm(prof, (0, 0, 0), 64), M["white"])
    nut = S.obj("ET_HoseNut", S.lathe_bm([(0, 0), (0.0112, 0), (0.0112, 0.014), (0.0100, 0.016), (0, 0.016)],
                                         (0, 0, -0.026), 48), M["chrome"])
    S.sharpen(nut, 35)
    hz = 0.0145
    rad = 0.036
    hc = L + rad - 0.004
    head = S.obj("ET_Head", S.lathe_bm([(0, -0.012), (0.028, -0.012), (0.034, -0.009), (rad, -0.004), (rad, 0.006),
                                        (0.034, 0.008), (0, 0.008)], (0, 0, 0), 96), M["white"])
    ring = S.obj("ET_Ring", S.lathe_bm([(0.030, 0.006), (0.0345, 0.006), (0.036, 0.0075), (0.036, 0.011),
                                        (0.0345, 0.0125), (0.030, 0.0125)], (0, 0, 0), 96, caps=False), M["chrome"])
    face = S.obj("ET_SprayFace", S.lathe_bm([(0, 0.0075), (0.0302, 0.0075), (0.0302, 0.0105), (0.024, 0.0112),
                                             (0, 0.0115)], (0, 0, 0), 96), M["grey"])
    S.sharpen(face, 30)
    hp = [head, ring, face]
    for rr, n in ((0.008, 6), (0.015, 12), (0.022, 18)):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (n % 12 == 0)) / n
            d = S.obj(f"ET_Nozzle{rr}{k}", S.lathe_bm([(0, 0), (0.0013, 0), (0.0012, 0.0012), (0, 0.0014)],
                                                      (rr * math.cos(a), rr * math.sin(a), 0.0112), 16), M["rubber"])
            hp.append(d)
    for k in range(36):
        a = 2 * math.pi * k / 36
        rb = S.obj(f"ET_RingRib{k}", S.rbox((0.0012, 0.0014, 0.0040), (0, 0, 0), 0.0005, 2, 2), M["chrome"])
        rb.location = (0.0362 * math.cos(a), 0.0362 * math.sin(a), 0.0092)
        rb.rotation_euler = (0, 0, a)
        hp.append(rb)
    # assemble: handle along local +X (lathe Z turned to X), head disc face up at the far end
    handle.rotation_euler = nut.rotation_euler = (0, R(90), 0)
    hg = S.group("ET_HeadGroup", hp, (hc, 0, 0), (R(0), R(-12), 0))
    sg = S.group("ET_Shower", [handle, nut, hg], (SH_P.x, SH_P.y, hz), (0, R(2), SH_A))
    parts.append(sg)
    return parts


def hose(M, sock, normal):
    """From the shower's hose nut back and round in one loose curve on the floor, then up into the socket."""
    rh = 0.0058
    d = Vector((math.cos(SH_A), math.sin(SH_A), 0))
    p0 = SH_P - d * 0.028
    s, n = Vector(sock), Vector(normal)
    f = lambda x, y: Vector((x, y, rh))
    pts = [p0 + Vector((0, 0, 0.0145)), p0 - d * 0.035 + Vector((0, 0, rh + 0.003)), f(-0.112, 0.045),
           f(-0.075, 0.105), f(-0.010, 0.100), f(0.020, 0.040), f(0.045, -0.025), f(0.095, -0.045),
           s + n * 0.075 + Vector((0, 0, rh - s.z)), s + n * 0.040 + Vector((0, 0, -s.z * 0.45)),
           s + n * 0.018, s - n * 0.002]
    h = S.tube("ET_Hose", [tuple(p) for p in pts], rh, M["hose"], res=24)
    plug = S.obj("ET_Plug", S.lathe_bm([(0, 0), (0.0095, 0), (0.0095, 0.016), (0.0080, 0.022), (0.0068, 0.030),
                                        (0, 0.030)], (0, 0, 0), 48), M["grey"])
    plug.rotation_mode = "QUATERNION"
    plug.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(n)
    plug.location = s - n * 0.004
    return [h, plug]


def build_model():
    S.clear_product()
    M = mats()
    hp, sock, normal = housing(M)
    shower(M)
    hose(M, sock, normal)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.72, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
