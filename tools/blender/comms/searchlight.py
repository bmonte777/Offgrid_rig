"""Fenix LR40R V2.0 rechargeable searchlight hero model (item: data/items/comms/searchlight.json).

Size: 175 mm long, 82 mm head (pick.dimensions_mm), 843 g. Built from the maker's product photos:
black hard-anodised aluminium body, a wide finned head with a deep smooth central reflector for the
900 m throw and a ring of small flood optics round it under a flat lens, black crenellated bezel,
the side switch with its battery-level lights on top of the head, the gripped battery body with
FENIX print, and the tail cap with the rubber USB-C cover and lanyard hole. Shown lying on the sweep
on its head and tail, turned toward the camera. Flood LED count simplified.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/searchlight.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, lights as L
for _m in (MAT, S, studio, L):
    importlib.reload(_m)

ITEM = "searchlight"
LEN = 0.175
RH = 0.041          # head radius (82 mm)
RB = 0.0265         # body radius
FL = 0.158          # reflector floor


def build_model():
    S.clear_product()
    M = L.mats("LR40")
    M["anod"] = MAT.anodised("LR40_Anod", "#141516", 0.38)
    M["green"] = MAT.emissive("LR40_Green", "#39d46a", 2.0)
    p = []
    # body and head as one turned part (face up: tail at z = 0, front at z = LEN)
    body = S.obj("LR40_Body", S.lathe_bm([
        (0, 0), (RB - 0.002, 0), (RB, 0.002), (RB, 0.096), (RB + 0.0025, 0.100), (0.031, 0.110),
        (0.037, 0.128), (RH - 0.001, 0.142), (RH, 0.146), (RH, LEN - 0.003), (RH - 0.002, LEN),
        (0.0355, LEN), (0.0355, FL), (0, FL)], segs=128), M["anod"])
    S.soften(body, 0.0008, 2, 20)
    p.append(body)
    # cooling fins round the flare
    for k in range(5):
        z = 0.112 + k * 0.0058
        rr = 0.0315 + k * 0.0016
        p.append(S.obj(f"LR40_Fin{k}", L.ring_bm([(rr - 0.004, z - 0.0013), (rr + 0.0032, z - 0.0013),
                                                   (rr + 0.0036, z), (rr + 0.0032, z + 0.0013),
                                                   (rr - 0.004, z + 0.0013)], segs=96), M["anod"]))
    # grip ribs along the battery body
    for k in range(16):
        if k in (3, 4, 5):          # smooth band for the print
            continue
        a = 2 * math.pi * k / 16
        rib = S.obj(f"LR40_Rib{k}", S.rbox((0.0024, 0.0016, 0.070), (0, 0, 0), 0.0007, 2, 3), M["anod"])
        rib.location = (math.sin(a) * (RB + 0.0005), math.cos(a) * (RB + 0.0005), 0.052)
        rib.rotation_euler = (0, 0, -a)
        p.append(rib)
    # crenellated bezel ring
    bez = S.obj("LR40_Bezel", L.ring_bm([(0.0345, LEN - 0.001), (RH + 0.0004, LEN - 0.001), (RH + 0.0004, LEN + 0.0045),
                                          (0.0345, LEN + 0.0045)], segs=128), M["anod"])
    S.cut(bez, S.merge_bm([S.box_bm((0.012, 0.012, 0.003), (math.cos(2 * math.pi * k / 6) * RH,
                                                            math.sin(2 * math.pi * k / 6) * RH, LEN + 0.0045))
                           for k in range(6)]), "LR40_Cren")
    S.soften(bez, 0.0006, 2)
    p.append(bez)
    # reflector floor, central smooth reflector and ring of flood optics
    floor = S.obj("LR40_Floor", S.cyl_bm(0.0355, 0.001, (0, 0, FL + 0.0005), "Z", 96), M["dark"])
    holes = [S.cyl_bm(0.0215, 0.01, (0, 0, FL), "Z", 64)]
    flood = [(0.0285 * math.cos(2 * math.pi * (k + 0.5) / 12), 0.0285 * math.sin(2 * math.pi * (k + 0.5) / 12))
             for k in range(12)]
    S.cut(floor, S.merge_bm(holes), "LR40_FloorCut")
    p.append(floor)
    p.append(L.cup("LR40_Refl", 0.0215, 0.020, (0, 0, FL - 0.019), M, segs=96))
    p += L.led("LR40_LED", (0, 0, FL - 0.0185), M, 0.0060)
    for k, (x, y) in enumerate(flood):
        p.append(S.obj(f"LR40_Tir{k}", L.tir_bm(0.0055, 0.004, (x, y, FL + 0.001)), M["lens"]))
        p += L.led(f"LR40_FLED{k}", (x, y, FL + 0.0018), M, 0.0028)
    p.append(L.disc("LR40_Lens", 0.0356, 0.0025, LEN - 0.006, M))
    # side switch and battery lights on top of the head (+Y)
    sw = S.obj("LR40_SwRing", L.ring_bm([(0.0068, 0), (0.0085, 0), (0.0085, 0.0018), (0.0068, 0.0018)], segs=48),
               M["satin"])
    btn = S.obj("LR40_Switch", S.lathe_bm([(0, 0), (0.0066, 0), (0.0066, 0.0016), (0.0050, 0.0026), (0, 0.0028)],
                                          segs=48), M["rub"])
    leds = [S.obj(f"LR40_Lvl{k}", S.cyl_bm(0.0011, 0.0006, (-0.0045 + k * 0.003, 0.0125, 0.0001), "Z", 16),
                  M["green"] if k < 3 else M["dark"]) for k in range(4)]
    swg = S.group("LR40_SwG", [sw, btn] + leds, loc=(0, RH - 0.0005, 0.150),
                  rot=(math.radians(-90), 0, 0))
    p.append(swg)
    # tail: rubber USB-C cover and lanyard hole
    p.append(S.obj("LR40_TailCap", S.cyl_bm(0.011, 0.0012, (0, 0, -0.0005), "Z", 48), M["rub"]))
    lug = S.obj("LR40_Lug", S.rbox((0.010, 0.006, 0.008), (0, -RB + 0.002, 0.004), 0.002, 0, 4), M["anod"])
    S.cut(lug, S.cyl_bm(0.0018, 0.02, (0, -RB + 0.0005, 0.004), "X", 24), "LR40_LugHole")
    p.append(lug)
    # prints on the body side (+X, facing the camera after the lay-down turn)
    for name, body_txt, font, size, dz, mat in (("LR40_Brand", "FENIX", "ariblk.ttf", 0.0068, 0.016, M["print"]),
                                                ("LR40_Model", "LR40R V2.0", "arialbd.ttf", 0.0042, -0.018, M["print"])):
        t = S.text(name, body_txt, font, size, (0.0, -RB - 0.0011, 0.060 + dz), mat, align="CENTER",
                   facing=(math.radians(90), math.radians(90), 0), valign="CENTER", extrude=0.00005)
        p.append(S.wrap_cyl(t, RB + 0.0002, 0, 0, 90))
    # lay it down: beam toward the front-left, prints and switch toward the camera
    root = S.group("LR40", p, rot=(math.radians(83), 0, math.radians(-10)))
    L.drop_to_floor(root)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.66, 0.78)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
