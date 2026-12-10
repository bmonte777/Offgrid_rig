"""Webasto Air Top Pro 25 diesel heater kit, hero model (item: data/items/sleep/diesel-air-heater.json).

Sizes from the item: heater 321 x 127 x 124 mm, 2.95 kg, 12 V. The kit is shown as a small group: the
heater, its MultiControl and the fuel metering pump (the separate 10 L tank is not part of the kit and
is not shown). Shape from maker photos: a two-part heater case, a warm-silver front cowl with heavily
rounded edges and a round hot-air outlet (fan visible inside), and a dark-grey rear case with a small
status window; three pipe stubs (exhaust, combustion air, fuel) and mounting studs under the front cowl;
the harness leaves the side at the case joint and ends in a connector. The MultiControl is a round dial
with a dark display; the metering pump is a black cylinder in a rubber mounting sleeve with nylon fuel
line at each end. Stub sizes, the controller's face and the pump's size are estimates; no logos.

Built from scripted geometry (tools/blender/boxes.py from B16, camp.py from B17 for tubes, shapes.py,
materials.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/diesel_air_heater.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
from mathutils import Vector
import materials as MAT, shapes as S, studio, boxes as BX, camp as CP, parts as PT
for _m in (MAT, S, studio, BX, CP, PT):
    importlib.reload(_m)

ITEM = "diesel-air-heater"
R = math.radians
L, W, H = 0.321, 0.127, 0.124
ZS = 0.028           # stub length: the heater stands on its stubs
XJ = 0.050           # case joint (x); silver cowl from XJ to +L/2


def mats():
    return {
        "silver": MAT.plastic("WB_Silver", "#a8a49c", 0.34, 2200, 0.04),
        "dark": MAT.plastic("WB_Dark", "#2a2c2f", 0.44, 2400, 0.05),
        "hole": MAT.simple("WB_Hole", "#060606", 0.9),
        "fan": MAT.plastic("WB_Fan", "#1a1b1c", 0.5, 2400, 0.04),
        "steel": MAT.metal("WB_Steel", "#b5b8bb", 0.3),
        "zinc": MAT.metal("WB_Zinc", "#9fa3a6", 0.38),
        "cable": MAT.rubber("WB_Cable", "#141516", 0.6),
        "plug": MAT.plastic("WB_Plug", "#1c1d1f", 0.5, 2400, 0.04),
        "wire_r": MAT.plastic("WB_WireR", "#b8261e", 0.45, 2400, 0.03),
        "wire_y": MAT.plastic("WB_WireY", "#d9b51f", 0.45, 2400, 0.03),
        "led": MAT.emissive("WB_Led", "#f2f6ff", 1.5),
        "screen": MAT.simple("WB_Screen", "#08090a", 0.3, 0.0, 0.2),
        "amber": MAT.emissive("WB_Amber", "#ffb43a", 3.0),
        "nylon": MAT.simple("WB_Nylon", "#e8e4d8", 0.35),
        "rubber": MAT.rubber("WB_Rubber", "#161718", 0.8),
    }


def heater(M):
    z0 = ZS
    # dark rear case, -L/2 .. XJ
    dl = XJ + L / 2
    rear = S.obj("WB_Rear", S.rbox((dl, W, H), (-L / 2 + dl / 2, 0, z0 + H / 2), 0.022, 0, 10), M["dark"])
    S.soften(rear, 0.012, 4, 30)
    # silver front cowl XJ .. L/2: rounded all round, fuller at the front
    cl = L / 2 - XJ
    cowl = S.obj("WB_Cowl", S.rbox((cl, W + 0.003, H + 0.003), (XJ + cl / 2, 0, z0 + H / 2), 0.024, 0, 10), M["silver"])
    S.soften(cowl, 0.022, 6, 30)
    gap = S.obj("WB_Gap", S.rbox((0.003, W - 0.004, H - 0.004), (XJ - 0.0005, 0, z0 + H / 2), 0.020, 0, 8), M["hole"])
    # round hot-air outlet in the front face
    cz = z0 + H * 0.54
    xf = L / 2 + 0.0015
    ring = PT.ring("WB_OutRing", 0.040, 0.031, 0.006, (xf - 0.003, 0, cz), M["silver"], rot=(0, R(90), 0), round_=0.0025)
    S.cut(cowl, S.cyl_bm(0.031, 0.060, (L / 2, 0, cz), "X", 64), "WB_OutCut")
    S.obj("WB_OutBack", S.cyl_bm(0.031, 0.004, (L / 2 - 0.030, 0, cz), "X", 48), M["hole"])
    hub = S.obj("WB_FanHub", S.cyl_bm(0.011, 0.006, (xf - 0.016, 0, cz), "X", 32), M["fan"])
    for k in range(7):
        b = S.obj(f"WB_Blade{k}", S.rbox((0.002, 0.018, 0.010), (0, 0, 0), 0.0008, 0, 3), M["fan"])
        a = 2 * math.pi * k / 7
        b.rotation_euler = (a, R(30), 0)
        b.location = (xf - 0.018, 0.020 * math.cos(a), cz + 0.020 * math.sin(a))
        b.rotation_mode = "ZYX"
    # status window on the dark case
    S.obj("WB_Led", S.rbox((0.012, 0.002, 0.004), (XJ - 0.020, -W / 2 - 0.0002, z0 + H - 0.030), 0.0019, 1, 4), M["led"])
    # pipe stubs and studs under the cowl
    for nm, x, y, r, ln, mat in (("Exhaust", 0.105, 0.030, 0.0120, ZS, "zinc"), ("Air", 0.105, -0.030, 0.0120, ZS, "dark"),
                                 ("Fuel", 0.070, 0.0, 0.0028, ZS + 0.010, "steel")):
        st = S.obj(f"WB_{nm}", S.cyl_bm(r, ln, (x, y, z0 - ln / 2 + 0.001), "Z", 32), M[mat])
        S.sharpen(st, 40)
        if r > 0.005:
            S.obj(f"WB_{nm}Bore", S.cyl_bm(r - 0.0015, 0.004, (x, y, z0 - ln + 0.0015), "Z", 32), M["hole"])
    for k, (x, y) in enumerate(((0.020, 0.045), (0.020, -0.045), (0.135, 0.0))):
        S.obj(f"WB_Stud{k}", S.cyl_bm(0.003, 0.024, (x, y, z0 - 0.012), "Z", 16), M["steel"])
    # harness from the side at the joint down to a connector
    hp = Vector((XJ - 0.010, -W / 2 + 0.010, z0 + 0.020))
    pts = [hp, hp + Vector((0, -0.020, -0.010)), hp + Vector((-0.010, -0.060, -0.035)), Vector((-0.020, -0.120, 0.006)),
           Vector((-0.080, -0.150, 0.006)), Vector((-0.130, -0.140, 0.006))]
    S.tube("WB_Harness", pts, 0.0045, M["cable"])
    plug = S.obj("WB_Plug", S.rbox((0.040, 0.022, 0.016), (0, 0, 0), 0.004, 0, 6), M["plug"])
    plug.location = (-0.150, -0.137, 0.008)
    plug.rotation_euler = (0, 0, R(-12))
    S.soften(plug, 0.0012, 2, 30)
    for k, (dy, m) in enumerate(((-0.005, "wire_r"), (0.0, "wire_y"), (0.005, "cable"))):
        S.tube(f"WB_Wire{k}", [(-0.170, -0.133 + dy, 0.006), (-0.195, -0.128 + dy * 1.6, 0.004), (-0.215, -0.118 + dy * 2.4, 0.003)],
               0.0018, M[m])


def controller(M, loc):
    x, y = loc
    S.obj("WB_MCBack", S.lathe_bm([(0, 0), (0.038, 0), (0.040, 0.004), (0.040, 0.012), (0, 0.012)], (x, y, 0), 64), M["plug"])
    ring = S.obj("WB_MCRing", S.lathe_bm([(0.030, 0.012), (0.041, 0.012), (0.042, 0.016), (0.041, 0.024), (0.036, 0.026),
                                          (0.030, 0.026)], (x, y, 0), 96, caps=False), M["zinc"])
    S.sharpen(ring, 40)
    face = S.obj("WB_MCFace", S.cyl_bm(0.0305, 0.012, (x, y, 0.019), "Z", 64), M["dark"])
    S.sharpen(face, 40)
    S.obj("WB_MCScreen", S.cyl_bm(0.020, 0.0008, (x, y, 0.0252), "Z", 64), M["screen"])
    t = S.text("WB_MCText", "21", "arialbd.ttf", 0.013, (x, y - 0.004, 0.0258), M["amber"], align="CENTER", extrude=0.0001)
    t.rotation_euler = (0, 0, 0)          # lying in XY, upright as seen from the camera side
    S.tube("WB_MCCable", [(x, y + 0.038, 0.004), (x + 0.010, y + 0.070, 0.004), (x + 0.040, y + 0.090, 0.004),
                          (x + 0.090, y + 0.085, 0.004)], 0.0024, M["cable"])


def pump(M, loc, rot_z):
    g = []
    body = S.obj("WB_PumpBody", S.lathe_bm([(0, -0.055), (0.012, -0.055), (0.015, -0.050), (0.016, 0.045), (0.012, 0.055),
                                             (0.004, 0.060), (0, 0.060)], (0, 0, 0), 48), M["plug"])
    g.append(body)
    sl = S.obj("WB_PumpSleeve", S.lathe_bm([(0.0165, -0.030), (0.0195, -0.028), (0.0195, 0.028), (0.0165, 0.030)], (0, 0, 0), 48,
                                           caps=False), M["rubber"])
    g.append(sl)
    for k, z in enumerate((-0.068, 0.068)):
        g.append(S.obj(f"WB_PumpNip{k}", S.cyl_bm(0.0026, 0.020, (0, 0, z), "Z", 16), M["steel"]))
    for o in g:
        o.rotation_euler = (R(90), 0, R(rot_z))
        o.location = (loc[0], loc[1], 0.0195)
    d = Vector((math.cos(R(rot_z + 90)), math.sin(R(rot_z + 90)), 0))
    c = Vector((loc[0], loc[1], 0.0195))
    a, b = c + d * 0.078, c - d * 0.078
    S.tube("WB_FuelA", [a, a + d * 0.030 + Vector((0, 0, -0.012)), a + d * 0.070 + Vector((0.02, 0, -0.016))], 0.0024, M["nylon"])
    S.tube("WB_FuelB", [b, b - d * 0.030 + Vector((0, 0, -0.012)), b - d * 0.060 + Vector((-0.02, 0.01, -0.016))], 0.0024,
           M["nylon"])


def build_model():
    S.clear_product()
    M = mats()
    heater(M)
    controller(M, (-0.060, -0.175))
    pump(M, (0.150, -0.150), 15)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.7)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
