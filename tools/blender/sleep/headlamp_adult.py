"""Petzl Actik Core headlamp hero model (item: data/items/sleep/headlamp-adult.json).

Lamp unit about 60 x 34 x 38 mm (W x D x H) on a 25 mm headband, 88 g. pick.dimensions_mm was null and
one WebSearch (2026-12-09) found no official body size (retail listings give 31 x 31 x 38 mm or the
box), so the lamp is sized from product photos against the 25 mm band; treat it as an estimate.
Built from the maker's photos: dark grey rounded lamp pod that tilts on a black back plate, the large
round mixed-beam window with its reflector, the small red-light window beside it, the big red rubber
button on top, the PETZL print, and the red elastic headband with a reflective strip, shown in a loose
loop standing on the sweep.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/headlamp_adult.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, lights as L
for _m in (MAT, S, studio, L):
    importlib.reload(_m)

ITEM = "headlamp-adult"
BW = 0.025          # band width


def lamp(M):
    """Lamp pod + back plate, front toward -Y, standing on z = 0, back plate against y = 0."""
    p = []
    plate = S.obj("AC_Plate", S.rbox((0.046, 0.007, 0.030), (0, -0.0045, 0.0155), 0.008, axis=1, segs=8), M["house"])
    S.soften(plate, 0.0015, 3)
    p.append(plate)
    for z in (0.0045, 0.0265):     # band guides top and bottom
        p.append(S.obj(f"AC_Guide{z}", S.rbox((0.040, 0.004, 0.0030), (0, 0.0005, z), 0.0012, axis=0), M["house"]))
    # pivot lugs
    for x in (-0.0245, 0.0245):
        p.append(S.obj(f"AC_Lug{x}", S.cyl_bm(0.0055, 0.004, (x, -0.011, 0.019), "X", 32), M["house"]))
    pod = S.obj("AC_Pod", S.rbox((0.060, 0.025, 0.036), (0, -0.0215, 0.019), 0.013, axis=1, segs=10), M["grey"])
    win_c, win_r = (0.0055, 0.019), 0.0118
    red_c, red_r = (-0.0185, 0.017), 0.0052
    S.cut(pod, S.merge_bm([S.cyl_bm(win_r, 0.02, (win_c[0], -0.034, win_c[1]), "Y", 64),
                           S.cyl_bm(red_r, 0.02, (red_c[0], -0.034, red_c[1]), "Y", 48)]), "AC_PodCut")
    S.soften(pod, 0.0035, 4, 30)
    p.append(pod)
    # front bezel ring round the main window
    rim = S.obj("AC_Rim", L.ring_bm([(win_r, 0), (win_r + 0.0018, 0), (win_r + 0.0018, 0.0012),
                                      (win_r, 0.0012)], segs=64), M["house"])
    rim.rotation_euler = (math.radians(90), 0, 0)
    rim.location = (win_c[0], -0.0338, win_c[1])
    p.append(rim)
    # reflector + LED in the main window, red LED in the small one (built face up, turned to -Y)
    parts = [L.cup("AC_Refl", win_r - 0.0003, 0.008, (0, 0, -0.008), M, segs=64)]
    parts += L.led("AC_LED", (0, 0, -0.0076), M, 0.0040)
    parts.append(L.disc("AC_Lens", win_r + 0.0002, 0.0012, -0.0006, M))
    p.append(S.group("AC_Main", parts, loc=(win_c[0], -0.0328, win_c[1]), rot=L.FACE_FRONT))
    parts = [L.cup("AC_RedRefl", red_r - 0.0002, 0.004, (0, 0, -0.004), M, mat="satin", segs=40)]
    parts += L.led("AC_RedLED", (0, 0, -0.0038), M, 0.0026, mat="redled")
    parts.append(L.disc("AC_RedLens", red_r + 0.0002, 0.0010, -0.0005, M))
    p.append(S.group("AC_Red", parts, loc=(red_c[0], -0.0332, red_c[1]), rot=L.FACE_FRONT))
    # big red button on top
    btn = S.obj("AC_Button", S.rbox((0.022, 0.012, 0.004), (-0.002, -0.021, 0.0365), 0.0055, axis=2), M["redrub"])
    S.soften(btn, 0.0015, 3)
    p.append(btn)
    # print
    p.append(S.text("AC_Brand", "PETZL", "ariblk.ttf", 0.0032, (-0.0110, -0.0344, 0.0042), M["print"],
                    align="CENTER", spacing=1.1, extrude=0.00005))
    return p


def build_model():
    S.clear_product()
    M = L.mats("AC")
    M["grey"] = MAT.plastic("AC_Grey", "#2a2d30", 0.45, 1600, 0.05)
    M["redrub"] = MAT.rubber("AC_RedRub", "#a3201b", 0.6)
    M["redled"] = MAT.simple("AC_RedLEDc", (0.55, 0.04, 0.03, 1), 0.3)
    band_m = L.band_fabric("AC_Band", "#a0201c")
    refl = MAT.simple("AC_Reflective", (0.62, 0.63, 0.64, 1), 0.35, metallic=0.4)
    p = lamp(M)
    band = L.headband("AC_Headband", 0.058, 0.055, BW, band_m, z0=0.0035, squash=0.4)
    stripe = L.headband("AC_Stripe", 0.0582, 0.0552, 0.0035, refl, thick=0.0018, z0=0.0035 + BW / 2 - 0.00175,
                        squash=0.4)
    # buckle at the back of the band
    buckle = S.obj("AC_Buckle", S.rbox((0.022, 0.004, BW + 0.004), (0, 0.1105, 0.0035 + BW / 2), 0.002, axis=1),
                   M["house"])
    p += [band, stripe, buckle]
    root = S.group("AC", p, rot=(0, 0, math.radians(-14)))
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
