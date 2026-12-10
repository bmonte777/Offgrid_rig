"""Suspension kit, hero model (item: data/items/vehicle/suspension-kit.json).

Dobinsons MRR 3-way adjustable lift kit for the 2022+ Tundra (DSSKITMRA22T), about 50 kg (item): a pair
of front MRR coil-overs with their coils, a pair of rear MRR remote-reservoir shocks and a pair of rear
coil springs. pick.dimensions_mm is null; every size here is an estimate from typical mid-size
truck parts: front coil-over about 0.58 m long with a 65 mm monotube body, a threaded preload collar,
a 3-stud top hat and a coil of 135 mm OD in 15 mm wire; rear shock about 0.60 m eye to eye with a
65 mm body, 22 mm chrome shaft and bump cap; each damper has a 50 mm remote reservoir on a short
black hose with anodised compression and rebound adjuster knobs; rear coil about 0.42 m free length,
150 mm OD in 17 mm wire with closed, ground ends. Shown as a kit flat-lay (45 degree view): the two
coil-overs at the back, the two rear shocks with their reservoirs in the middle and the two rear coils
lying on their sides at the front. Colours are generic (satin black springs and bodies, dark grey
reservoirs, red adjuster knobs); no logos or prints.

Built from scripted geometry (shapes.py lathes, cylinders and booleans, softgoods.py plain_tube for the
spring wire and hoses, parts.py rings, nuts and bolts, materials.py powder coat, chrome, anodised
aluminium, rubber and threads). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/vehicle/suspension_kit.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
from mathutils import Vector
import materials as MAT, shapes as S, studio, parts as P, softgoods as SG
for _m in (MAT, S, studio, P, SG):
    importlib.reload(_m)

ITEM = "suspension-kit"
R = math.radians


def mats():
    return {
        "spring": MAT.powder_coat("SK_Spring", "#1d1f21", 0.36, 0.35),
        "body": MAT.powder_coat("SK_Body", "#141516", 0.44, 0.2),
        "thread": MAT.threaded("SK_Thread", "#2a2c2e", 0.4, 0.002, "Z"),
        "chrome": MAT.metal("SK_Chrome", "#eceef0", 0.05),
        "zinc": MAT.metal("SK_Zinc", "#bdbcb2", 0.28),
        "res": MAT.anodised("SK_Res", "#2b2d30", 0.30),
        "knob": MAT.anodised("SK_Knob", "#a41b18", 0.30),
        "rubber": MAT.rubber("SK_Rubber", "#121314", 0.7),
        "hose": MAT.rubber("SK_Hose", "#101112", 0.5),
        "steel": MAT.metal("SK_Steel", "#c3c6c9", 0.25),
        "dark": MAT.simple("SK_Dark", (0.01, 0.01, 0.01, 1), 0.8),
    }


def helix_pts(r, z0, z1, turns, wire_r, dead=0.85, n_per=56):
    """Coil-spring centreline from z0 to z1 (outer faces of the end coils), closed ends: the end
    `dead` turns at a pitch of one wire diameter, the active turns spread over the rest."""
    p_dead = 2 * wire_r * 1.02
    h = (z1 - z0) - 2 * wire_r
    p_act = (h - 2 * dead * p_dead) / (turns - 2 * dead)
    pts = []
    n = int(turns * n_per)
    for i in range(n + 1):
        u = turns * i / n
        if u < dead:
            z = u * p_dead
        elif u > turns - dead:
            z = h - (turns - u) * p_dead
        else:
            # smooth the change of pitch at both ends of the active section
            z = dead * p_dead + (u - dead) * p_act
        a = 2 * math.pi * u
        pts.append((r * math.cos(a), r * math.sin(a), z0 + wire_r + z))
    return pts


def spring(name, r, z0, z1, turns, wire_r, mat):
    ob = SG.plain_tube(name, helix_pts(r, z0, z1, turns, wire_r), wire_r, mat, ring=20, smooth=False)
    return ob


def eye(prefix, M, z, r_out=0.026, width=0.050):
    """Shock eye along local X at height z: steel eye ring, rubber bush and steel sleeve."""
    parts = []
    parts.append(S.obj(f"{prefix}Eye", P._place(P.ring_bm(r_out, 0.018, width, segs=48), (0, R(90), 0),
                                                 (-width / 2, 0, z)), M["body"]))
    S.soften(parts[-1], 0.0015, 2, 40)
    parts.append(S.obj(f"{prefix}Bush", P._place(P.ring_bm(0.0185, 0.009, width + 0.006, segs=40), (0, R(90), 0),
                                                  (-width / 2 - 0.003, 0, z)), M["rubber"]))
    parts.append(S.obj(f"{prefix}Sleeve", P._place(P.ring_bm(0.0092, 0.0065, width + 0.016, segs=32), (0, R(90), 0),
                                                    (-width / 2 - 0.008, 0, z)), M["zinc"]))
    return parts


def reservoir(prefix, M, length=0.17, r=0.025):
    """Remote reservoir lying along local Z, with end caps, a hose fitting and a 3-way adjuster head."""
    parts = []
    prof = [(0, 0), (r * 0.9, 0), (r, 0.004), (r, length - 0.004), (r * 0.9, length), (0, length)]
    parts.append(S.obj(f"{prefix}ResBody", S.lathe_bm(prof, (0, 0, 0), 56), M["res"]))
    S.sharpen(parts[-1], 30)
    for zc in (0.012, length - 0.012):
        parts.append(S.obj(f"{prefix}ResBand{zc:.2f}", P._place(P.ring_bm(r + 0.0012, r - 0.002, 0.004, segs=56),
                                                                (0, 0, 0), (0, 0, zc - 0.002)), M["dark"]))
    # adjuster head on the far end: hex base, knurled knob, small rebound knob
    parts.append(S.obj(f"{prefix}ResHex", S.hex_bm(0.019, 0.010, (0, 0, length + 0.005)), M["res"]))
    S.soften(parts[-1], 0.0008, 2, 40)
    knob = S.obj(f"{prefix}Knob", S.lathe_bm([(0, 0), (0.017, 0), (0.0175, 0.002), (0.0175, 0.012), (0.016, 0.014),
                                              (0, 0.014)], (0, 0, length + 0.010), 48), M["knob"])
    S.sharpen(knob, 30)
    parts.append(knob)
    for k in range(18):
        a = 2 * math.pi * k / 18
        rb = S.obj(f"{prefix}KnobRib{k}", S.box_bm((0.0016, 0.0016, 0.009),
                                                   (0.0177 * math.cos(a), 0.0177 * math.sin(a), length + 0.0165)), M["knob"])
        rb.rotation_euler = (0, 0, a)
        rb.location = (0, 0, 0)
        parts.append(rb)
    parts.append(S.obj(f"{prefix}Knob2", S.cyl_bm(0.006, 0.010, (0, 0, length + 0.029), "Z", 32), M["knob"]))
    S.soften(parts[-1], 0.0008, 2, 30)
    # hose fitting near the start end, pointing sideways (+X)
    parts.append(S.obj(f"{prefix}ResPort", S.cyl_bm(0.0075, 0.016, (0, -(r + 0.004), 0.030), "Y", 32), M["zinc"]))
    parts.append(S.obj(f"{prefix}ResPortHex", S.hex_bm(0.010, 0.008, (0, -(r + 0.010), 0.030), "Y"), M["zinc"]))
    return parts


def coilover(prefix, M):
    """Front coil-over standing on local Z (lower eye at z=0), built at the origin."""
    parts = eye(prefix, M, 0.0, 0.026, 0.048)
    body = S.obj(f"{prefix}CoBody", S.lathe_bm([(0, 0.020), (0.030, 0.020), (0.0325, 0.030), (0.0325, 0.335),
                                                 (0.030, 0.345), (0.014, 0.348), (0, 0.348)], (0, 0, 0), 64), M["body"])
    S.sharpen(body, 30)
    parts.append(body)
    parts.append(S.obj(f"{prefix}CoThread", S.cyl_bm(0.0335, 0.14, (0, 0, 0.170), "Z", 64), M["thread"]))
    # preload collar and lock ring with spanner slots, lower spring seat
    parts.append(S.obj(f"{prefix}Collar", P._place(P.ring_bm(0.046, 0.0335, 0.014, segs=64), (0, 0, 0), (0, 0, 0.112)),
                       M["res"]))
    parts.append(S.obj(f"{prefix}Lock", P._place(P.ring_bm(0.044, 0.0335, 0.009, segs=64), (0, 0, 0), (0, 0, 0.100)),
                       M["res"]))
    for k in range(4):
        a = 2 * math.pi * k / 4
        sl = S.obj(f"{prefix}Slot{k}", S.box_bm((0.006, 0.006, 0.0095), (0.044 * math.cos(a), 0.044 * math.sin(a), 0.1045)),
                   M["dark"])
        parts.append(sl)
    parts.append(S.obj(f"{prefix}Seat", S.lathe_bm([(0.034, 0.126), (0.068, 0.126), (0.068, 0.131), (0.050, 0.140),
                                                     (0.034, 0.140)], (0, 0, 0), 64), M["body"]))
    S.sharpen(parts[-1], 30)
    # shaft, bump stop, upper seat and top hat with three studs
    parts.append(S.obj(f"{prefix}Shaft", S.cyl_bm(0.011, 0.18, (0, 0, 0.43), "Z", 40), M["chrome"]))
    parts.append(S.obj(f"{prefix}Bump", S.lathe_bm([(0.011, 0.36), (0.022, 0.36), (0.025, 0.38), (0.022, 0.40),
                                                     (0.025, 0.42), (0.020, 0.44), (0.011, 0.44)], (0, 0, 0), 48),
                       M["rubber"]))
    parts.append(S.obj(f"{prefix}TopSeat", S.lathe_bm([(0.012, 0.506), (0.050, 0.506), (0.068, 0.515), (0.068, 0.521),
                                                        (0.012, 0.521)], (0, 0, 0), 64), M["body"]))
    S.sharpen(parts[-1], 30)
    parts.append(S.obj(f"{prefix}TopHat", S.lathe_bm([(0, 0.521), (0.058, 0.521), (0.058, 0.527), (0.040, 0.535),
                                                       (0.034, 0.556), (0, 0.556)], (0, 0, 0), 64), M["body"]))
    S.sharpen(parts[-1], 25)
    for k in range(3):
        a = 2 * math.pi * k / 3 + R(30)
        st = S.obj(f"{prefix}Stud{k}", S.cyl_bm(0.005, 0.040, (0.048 * math.cos(a), 0.048 * math.sin(a), 0.545), "Z", 20),
                   M["zinc"])
        parts.append(st)
    parts.append(S.obj(f"{prefix}TopPin", S.cyl_bm(0.008, 0.022, (0, 0, 0.566), "Z", 24), M["zinc"]))
    parts.append(S.obj(f"{prefix}TopNut", S.hex_bm(0.012, 0.009, (0, 0, 0.5605)), M["zinc"]))
    parts.append(spring(f"{prefix}Coil", 0.060, 0.131, 0.515, 6.6, 0.0075, M["spring"]))
    # hose port at the foot of the body
    parts.append(S.obj(f"{prefix}Port", S.cyl_bm(0.0075, 0.018, (0, -0.040, 0.055), "Y", 32), M["zinc"]))
    parts.append(S.obj(f"{prefix}PortHex", S.hex_bm(0.010, 0.008, (0, -0.046, 0.055), "Y"), M["zinc"]))
    return parts


def rear_shock(prefix, M):
    """Rear remote-reservoir shock standing on local Z, eyes both ends."""
    parts = eye(prefix + "L", M, 0.0, 0.026, 0.050)
    body = S.obj(f"{prefix}RsBody", S.lathe_bm([(0, 0.020), (0.030, 0.020), (0.0325, 0.030), (0.0325, 0.380),
                                                 (0.030, 0.390), (0.014, 0.393), (0, 0.393)], (0, 0, 0), 64), M["body"])
    S.sharpen(body, 30)
    parts.append(body)
    parts.append(S.obj(f"{prefix}Shaft", S.cyl_bm(0.011, 0.16, (0, 0, 0.465), "Z", 40), M["chrome"]))
    parts.append(S.obj(f"{prefix}Wiper", P._place(P.ring_bm(0.016, 0.011, 0.006, segs=40), (0, 0, 0), (0, 0, 0.393)),
                       M["rubber"]))
    parts.append(S.obj(f"{prefix}Cap", S.lathe_bm([(0.011, 0.505), (0.030, 0.505), (0.0325, 0.512), (0.0325, 0.540),
                                                    (0.028, 0.548), (0.011, 0.552)], (0, 0, 0), 64), M["body"]))
    S.sharpen(parts[-1], 30)
    parts += eye(prefix + "U", M, 0.575, 0.026, 0.050)
    parts.append(S.obj(f"{prefix}Neck", S.cyl_bm(0.012, 0.030, (0, 0, 0.553), "Z", 32), M["body"]))
    parts.append(S.obj(f"{prefix}Port", S.cyl_bm(0.0075, 0.018, (0, -0.040, 0.060), "Y", 32), M["zinc"]))
    parts.append(S.obj(f"{prefix}PortHex", S.hex_bm(0.010, 0.008, (0, -0.046, 0.060), "Y"), M["zinc"]))
    return parts


def lay(objs, name, x, y, r_rest, rot_z=0.0):
    """Lay a part built on local Z down along +X (eye toward -X), resting on radius r_rest."""
    return S.group(name, objs, (x, y, r_rest), (0, R(90), rot_z))


def hose(name, port, res_port, M, run_y):
    """Black reservoir hose from the damper port (pointing -Y) along the floor to the reservoir port."""
    (px, py, pz), (rx, ry, rz) = port, res_port
    hr = 0.0065
    pts = [(px, py, pz), (px + 0.004, py - 0.020, pz - 0.006), (px + 0.03, run_y, hr + 0.001),
           ((px + rx) / 2, run_y - 0.006, hr), (rx - 0.035, run_y, hr + 0.001), (rx - 0.004, ry - 0.020, rz - 0.004),
           (rx, ry, rz)]
    SG.plain_tube(name, pts, hr, M["hose"], ring=20, step=0.003)


def build_model():
    S.clear_product()
    M = mats()
    RX = 0.345                      # reservoirs start just right of the damper top ends
    # front coil-overs at the back of the layout, eyes to the left
    rows = [("F", 0.47, 0.068, 0.055, coilover), ("F", 0.30, 0.068, 0.055, coilover),
            ("R", 0.13, 0.0325, 0.060, rear_shock), ("R", -0.01, 0.0325, 0.060, rear_shock)]
    for k, (tag, y, rr, zp, fn) in enumerate(rows):
        x0 = -0.27
        lay(fn(f"SK_{tag}{k}", M), f"SK_{tag}G{k}", x0, y, rr)
        yr = y - 0.015
        S.group(f"SK_ResG{k}", reservoir(f"SK_Res{k}", M), (RX, yr, 0.025), (0, R(90), 0))
        # world positions of the two hose ports (lay() turns local z into world +x)
        port = (x0 + zp, y - 0.054, rr)
        rport = (RX + 0.030, yr - 0.040, 0.025)
        hose(f"SK_Hose{k}", port, rport, M, y - 0.050)
    # rear coils on their sides at the front
    for k, x in enumerate((-0.36, 0.13)):
        sp = spring(f"SK_RearCoil{k}", 0.0665, 0.0, 0.42, 7.4, 0.0085, M["spring"])
        S.group(f"SK_RearCoilG{k}", [sp], (x, -0.27 - 0.03 * k, 0.075), (0, R(90), R(6 * (1 - 2 * k))))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.0)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
