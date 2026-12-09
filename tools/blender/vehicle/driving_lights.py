"""Lazer Lamps Sentinel 9 in Elite hero model (item: data/items/vehicle/driving-lights.json).

Size: 225 x 86 x 230 mm (W x D x H with the mounting foot, pick.dimensions_mm), 2.5 kg each; one of the
pair is shown. Built from the maker's product photos: round 9 in die-cast housing in satin black with
a gloss black front bezel, clear polycarbonate lens over a chrome reflector with rings of LED cups,
the frosted position-light ring round the outside, a black horizontal bar across the centre with the
LAZER logo, cooling ribs round the back, the sealed cable exit and a single stainless foot bracket
under the lamp. LED count and reflector pattern are simplified.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/vehicle/driving_lights.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, lights as L
for _m in (MAT, S, studio, L):
    importlib.reload(_m)

ITEM = "driving-lights"
R = 0.1125          # housing radius (225 mm)
D = 0.086           # depth front to back
RI = 0.100          # inner (lens) radius
FLOOR = -0.0335     # reflector floor


def build_model():
    S.clear_product()
    M = L.mats("SEN")
    M["frost"] = MAT.plastic("SEN_Frost", "#e9ebec", 0.35, 2200, 0.02)
    M["gloss"] = MAT.simple("SEN_Gloss", (0.008, 0.008, 0.009, 1), 0.22, coat=0.25)
    # big curved housing: matte, low-spec black so the white sweep does not turn it silver
    M["cast"] = MAT.plastic("SEN_Cast", "#070708", 0.58, 700, 0.06)
    M["cast"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.14
    p = []
    # housing: a deep cup (face up, front at z = 0)
    house = S.obj("SEN_House", S.lathe_bm([(0, -D), (0.055, -D), (0.080, -D + 0.008), (0.098, -0.056),
                                            (0.108, -0.032), (R, -0.012), (R, 0.0), (RI, 0.0),
                                            (RI, FLOOR), (0, FLOOR)], segs=128), M["cast"])
    S.soften(house, 0.003, 3, 25)
    p.append(house)
    for k in range(4):     # cooling ribs round the back
        z = -0.072 + k * 0.010
        rr = 0.080 + k * 0.007
        p.append(S.obj(f"SEN_Rib{k}", S.lathe_bm([(0, z - 0.0025), (rr + 0.004, z - 0.0025), (rr + 0.006, z),
                                                   (rr + 0.004, z + 0.0025), (0, z + 0.0025)], segs=96), M["cast"]))
    # gloss bezel ring
    p.append(S.obj("SEN_Bezel", L.ring_bm([(RI - 0.001, -0.002), (R + 0.0005, -0.002), (R + 0.0005, 0.003),
                                             (R - 0.003, 0.0065), (RI + 0.002, 0.0065), (RI - 0.001, 0.004)],
                                            segs=128), M["gloss"]))
    # reflector floor with cup rings
    cups = []
    for n, rr, cr in ((18, 0.0735, 0.0118), (10, 0.0445, 0.0118)):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            x, y = rr * math.cos(a), rr * math.sin(a)
            if abs(y) < 0.0125 + cr * 0.6:     # keep the centre bar clear
                continue
            cups.append((x, y, cr))
    floor = S.obj("SEN_Floor", S.cyl_bm(RI - 0.0005, 0.001, (0, 0, FLOOR + 0.0005), "Z", 128), M["chrome"])
    S.cut(floor, S.merge_bm([S.cyl_bm(cr, 0.01, (x, y, FLOOR), "Z", 40) for x, y, cr in cups]), "SEN_FloorCut")
    p.append(floor)
    for k, (x, y, cr) in enumerate(cups):
        p.append(L.cup(f"SEN_Cup{k}", cr, 0.010, (x, y, FLOOR - 0.0095), M, segs=40))
        p += L.led(f"SEN_LED{k}", (x, y, FLOOR - 0.0090), M, 0.0045)
    # frosted position-light ring
    ring = S.obj("SEN_DRL", L.ring_bm([(0.0905, FLOOR + 0.001), (0.0975, FLOOR + 0.001), (0.0975, FLOOR + 0.006),
                                         (0.0905, FLOOR + 0.006)], segs=128), M["frost"])
    p.append(ring)
    # centre bar with logo
    bar = S.obj("SEN_Bar", S.rbox((2 * 0.0905, 0.025, 0.012), (0, 0, FLOOR + 0.006), 0.004, axis=0), M["house"])
    S.soften(bar, 0.0012, 2)
    p.append(bar)
    p.append(S.obj("SEN_BarTrim", S.rbox((0.17, 0.0175, 0.0008), (0, 0, FLOOR + 0.0124), 0.003, axis=2),
                   M["satin"]))
    p.append(S.text("SEN_Logo", "LAZER", "ariblk.ttf", 0.0118, (0, -0.0042, FLOOR + 0.0130), M["dark"],
                    align="CENTER", facing="+Z", spacing=1.2, extrude=0.0002))
    # clear lens
    p.append(L.disc("SEN_Lens", RI + 0.0005, 0.004, -0.0045, M))
    # mounting foot and stainless bracket under the lamp
    boss = S.obj("SEN_Boss", S.rbox((0.042, 0.020, 0.036), (0, -R + 0.002, -0.046), 0.008, axis=1), M["cast"])
    S.soften(boss, 0.002, 3)
    p.append(boss)
    brk = S.obj("SEN_Bracket", S.rbox((0.060, 0.005, 0.056), (0, -R - 0.0145, -0.046), 0.006, axis=1), M["steel"])
    S.soften(brk, 0.0012, 2)
    p.append(brk)
    p.append(S.obj("SEN_Web", S.rbox((0.060, 0.010, 0.004), (0, -R - 0.007, -0.0185), 0.0015, axis=0), M["steel"]))
    for x in (-0.018, 0.018):
        p.append(S.obj(f"SEN_Bolt{x}", S.hex_bm(0.0065, 0.004, (x, -R - 0.009, -0.0185 + 0.004), "Z"), M["steel"]))
    # cable gland at the back
    p.append(S.obj("SEN_Gland", S.cyl_bm(0.0065, 0.010, (0, -0.040, -D - 0.004), "Z", 32), M["rub"]))
    p.append(S.tube("SEN_Cable", [(0, -0.040, -D - 0.008), (0, -0.044, -D - 0.030), (0.010, -0.075, -D - 0.040),
                                  (0.030, -0.112, -D - 0.042)], 0.0035, M["rub"]))
    # front to -Y, turned slightly toward the camera; bracket on the floor
    S.group("SEN", p, loc=(0, 0, R + 0.017), rot=(math.radians(90), 0, math.radians(-2)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.62, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
