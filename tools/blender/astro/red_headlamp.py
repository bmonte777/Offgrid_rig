"""Celestron Night Vision Red Headlamp hero model (item: data/items/astro/red-headlamp.json).

Lamp 58 x 30 x 35 mm (W x D x H) and 62 g with two AAA cells, from Celestron's listing for item 93581
(one WebSearch, 2026-12-09; pick.dimensions_mm and weight were null). Built from the maker's photos,
simplified: black rounded lamp housing on a tilt plate, the round main red-LED window and the small
second red window (both shown lit, so the reflectors glow red), the rubber button on top, the battery
door seam, white CELESTRON print, and the black elastic headband in a loose loop on the sweep.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/red_headlamp.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, lights as L
for _m in (MAT, S, studio, L):
    importlib.reload(_m)

ITEM = "red-headlamp"
W, D, H = 0.058, 0.030, 0.035
BW = 0.025
YF = -0.008 - D + 0.006          # housing front face (housing overlaps the plate by 6 mm)


def build_model():
    S.clear_product()
    M = L.mats("CEL")
    M["redlit"] = MAT.emissive("CEL_RedLit", "#ff1a0a", 40.0)
    # lit reflector: the red LED light fills the chrome cup, so it reads red rather than mirror-white
    M["redrefl"] = MAT.emissive("CEL_RedRefl", "#d8261a", 1.2)
    M["redrefl"].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    M["redrefl"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.18
    band_m = L.band_fabric("CEL_Band", "#151617")
    p = []
    plate = S.obj("CEL_Plate", S.rbox((0.044, 0.007, 0.030), (0, -0.0045, 0.0155), 0.007, axis=1), M["house"])
    S.soften(plate, 0.0012, 3)
    p.append(plate)
    hy = YF + D / 2
    body = S.obj("CEL_Body", S.rbox((W, D - 0.006, H), (0, hy, H / 2 + 0.0005), 0.011, axis=1, segs=10), M["cast"])
    main_c, main_r = (0.008, 0.0185), 0.0098
    sec_c, sec_r = (-0.0165, 0.0185), 0.0045
    S.cut(body, S.merge_bm([S.cyl_bm(main_r, 0.02, (main_c[0], YF, main_c[1]), "Y", 64),
                            S.cyl_bm(sec_r, 0.02, (sec_c[0], YF, sec_c[1]), "Y", 40)]), "CEL_BodyCut")
    S.soften(body, 0.003, 4, 30)
    p.append(body)
    # battery door seam round the back half
    p.append(S.obj("CEL_Seam", S.rbox((W + 0.0004, 0.0008, H + 0.0004), (0, hy + 0.006, H / 2 + 0.0005), 0.0112,
                                      axis=1), M["dark"]))
    # windows: reflector + lit red LED, face up then turned to -Y
    for nm, (cx, cz), r, dep in (("CEL_Main", main_c, main_r, 0.007), ("CEL_Sec", sec_c, sec_r, 0.004)):
        parts = [L.cup(nm + "Refl", r - 0.0002, dep, (0, 0, -dep), M, mat="redrefl", segs=56)]
        parts += L.led(nm + "LED", (0, 0, -dep + 0.0004), M, r * 0.55, mat="redlit")
        parts.append(L.disc(nm + "Lens", r + 0.0002, 0.0012, -0.0006, M))
        rim = S.obj(nm + "Rim", L.ring_bm([(r, 0), (r + 0.0016, 0), (r + 0.0016, 0.0010), (r, 0.0010)], segs=56),
                    M["house"])
        parts.append(rim)
        p.append(S.group(nm, parts, loc=(cx, YF + 0.0006, cz), rot=L.FACE_FRONT))
    # top button
    btn = S.obj("CEL_Button", S.rbox((0.014, 0.010, 0.0032), (-0.010, hy, H + 0.0016), 0.0045, axis=2), M["rub"])
    S.soften(btn, 0.0012, 3)
    p.append(btn)
    p.append(S.text("CEL_Brand", "CELESTRON", "arialbd.ttf", 0.0030, (-0.0060, YF - 0.0003, 0.0042), M["print"],
                    align="CENTER", spacing=1.1, extrude=0.00005))
    band = L.headband("CEL_Headband", 0.058, 0.055, BW, band_m, z0=0.004, squash=0.4)
    buckle = S.obj("CEL_Buckle", S.rbox((0.022, 0.004, BW + 0.004), (0, 0.1105, 0.004 + BW / 2), 0.002, axis=1),
                   M["house"])
    p += [band, buckle]
    root = S.group("CEL", p, rot=(0, 0, math.radians(-14)))
    L.drop_to_floor(root)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.62, 0.78)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
