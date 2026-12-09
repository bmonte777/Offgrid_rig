"""Ledlenser Kidled4R children's headlamp hero model (item: data/items/sleep/headlamp-kids.json).

Lamp head 37 mm across (Ledlenser data sheet via one WebSearch, 2026-12-09; pick.dimensions_mm was
null), about 22 mm deep, 28 g with band; depth estimated from photos. Built from the maker's photos,
simplified: round purple lamp head on a black tilt plate, white front ring round the reflector, the
small red and blue LEDs beside the main LED, the top button, and the soft purple headband (its print
left out) in a loose loop standing on the sweep.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/headlamp_kids.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, lights as L
for _m in (MAT, S, studio, L):
    importlib.reload(_m)

ITEM = "headlamp-kids"
R = 0.0185          # head radius (37 mm)
DP = 0.022          # head depth
BW = 0.020          # band width
ZC = 0.0195         # head centre height


def build_model():
    S.clear_product()
    M = L.mats("KID")
    M["purple"] = MAT.plastic("KID_Purple", "#55308a", 0.38, 1800, 0.04)
    M["white"] = MAT.plastic("KID_White", "#eeeeea", 0.35, 2000, 0.03)
    M["redled"] = MAT.simple("KID_Red", (0.55, 0.04, 0.03, 1), 0.3)
    M["blueled"] = MAT.simple("KID_Blue", (0.05, 0.12, 0.60, 1), 0.3)
    band_m = L.band_fabric("KID_Band", "#62409a")
    p = []
    # tilt plate the band threads through
    plate = S.obj("KID_Plate", S.rbox((0.032, 0.006, 0.026), (0, -0.004, ZC - 0.0035), 0.007, axis=1), M["house"])
    S.soften(plate, 0.0012, 3)
    p.append(plate)
    # head, built face up (back at z = 0, front at z = DP)
    h = []
    h.append(S.obj("KID_Head", S.lathe_bm([(0, 0), (R - 0.0025, 0), (R, 0.003), (R, DP - 0.004), (R - 0.001, DP - 0.0015),
                                            (0.0150, DP - 0.0015), (0.0150, DP - 0.006), (0, DP - 0.006)], segs=96),
                   M["purple"]))
    h.append(S.obj("KID_Ring", L.ring_bm([(0.0146, DP - 0.0025), (R - 0.0012, DP - 0.0025), (R - 0.0012, DP - 0.0005),
                                           (R - 0.0025, DP + 0.0004), (0.0152, DP + 0.0004), (0.0146, DP - 0.0005)],
                                          segs=96), M["white"]))
    fl = DP - 0.006
    h.append(L.cup("KID_Refl", 0.0088, 0.006, (0, 0, fl - 0.0055), M, segs=64))
    h += L.led("KID_LED", (0, 0, fl - 0.0052), M, 0.0034)
    h.append(L.disc("KID_Floor", 0.0150, 0.0008, fl - 0.0004, M, mat="dark"))
    S.cut(h[-1], S.cyl_bm(0.0088, 0.01, (0, 0, fl), "Z", 64), "KID_FloorCut")
    for nm, x, mat in (("KID_RedLED", -0.0118, "redled"), ("KID_BlueLED", 0.0118, "blueled")):
        h += L.led(nm, (x, 0.0, fl + 0.0004), M, 0.0024, mat=mat)
    h.append(L.disc("KID_Lens", 0.0152, 0.0012, DP - 0.0026, M))
    # top button (+Y in the face-up frame)
    h.append(S.obj("KID_Button", S.cyl_bm(0.0042, 0.0026, (0, R + 0.0004, DP * 0.5), "Y", 32), M["rub"]))
    p.append(S.group("KID_HeadG", h, loc=(0, -0.007, ZC), rot=L.FACE_FRONT))
    # soft elastic band
    band = L.headband("KID_Headband", 0.046, 0.044, BW, band_m, z0=0.0025, squash=0.45)
    p.append(band)
    p.append(S.obj("KID_Buckle", S.rbox((0.018, 0.0035, BW + 0.003), (0, 0.0890, 0.0025 + BW / 2), 0.0016, axis=1),
                   M["house"]))
    root = S.group("KID", p, rot=(0, 0, math.radians(-14)))
    L.drop_to_floor(root)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.62, 0.78)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
