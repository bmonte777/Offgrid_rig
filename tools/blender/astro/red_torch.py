"""Celestron 93588 Night Vision LED Flashlight hero model (item: data/items/astro/red-torch.json).

Size: 116 x 34 x 25 mm (pick.dimensions_mm), 80 g with its 9 V block. Built from the maker's product
photos, simplified: black moulded body with rounded long edges and the battery door seam underneath,
two red LEDs side by side in the head (shown lit), the ridged dimmer thumbwheel set into the top,
white CELESTRON print, and the lanyard loop at the tail. Shown lying flat, head toward the camera.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/red_torch.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, lights as L
for _m in (MAT, S, studio, L):
    importlib.reload(_m)

ITEM = "red-torch"
LX, WY, HZ = 0.116, 0.034, 0.025
XH = -LX / 2            # head end


def build_model():
    S.clear_product()
    M = L.mats("RT")
    M["redlit"] = MAT.emissive("RT_RedLit", "#e0140a", 1.6)
    M["cord"] = MAT.fabric("RT_Cord", "#161718", 0.8, weave=4000, strength=0.3)
    p = []
    body = S.obj("RT_Body", S.rbox((LX, WY, HZ), (0, 0, HZ / 2), 0.0095, axis=0, segs=10), M["house"])
    holes = [S.cyl_bm(0.0034, 0.010, (XH, y, HZ / 2), "X", 40) for y in (-0.0075, 0.0075)]
    holes.append(S.box_bm((0.006, 0.0110, 0.0185), (-0.020, 0, HZ)))       # thumbwheel slot
    S.cut(body, S.merge_bm(holes), "RT_Cuts")
    S.soften(body, 0.0045, 4, 30)
    p.append(body)
    # battery door seam on the underside and side line
    p.append(S.obj("RT_Seam", S.rbox((0.0008, WY + 0.0003, HZ * 0.62), (0.020, 0, HZ * 0.31), 0.004, axis=0),
                   M["dark"]))
    # red LEDs: 5 mm domes in chrome collars
    for k, y in enumerate((-0.0075, 0.0075)):
        p.append(S.obj(f"RT_Collar{k}", L.ring_bm([(0.0026, 0), (0.0034, 0), (0.0034, 0.0016), (0.0026, 0.0016)], segs=40),
                       M["satin"]))
        p[-1].rotation_euler = (0, math.radians(-90), 0)
        p[-1].location = (XH + 0.0022, y, HZ / 2)
        dome = S.obj(f"RT_LED{k}", S.lathe_bm([(0, 0), (0.0025, 0), (0.0025, 0.0035), (0.0021, 0.0047),
                                               (0.0012, 0.0054), (0, 0.0056)], segs=32), M["redlit"])
        dome.rotation_euler = (0, math.radians(-90), 0)
        dome.location = (XH + 0.0042, y, HZ / 2)
        p.append(dome)
    # dimmer thumbwheel (axis along Y), knurled by flat facets
    wheel = S.obj("RT_Wheel", S.cyl_bm(0.0090, 0.0095, (-0.020, 0, HZ - 0.0060), "Y", 30), M["rub"], smooth=False)
    S.soften(wheel, 0.0004, 1, 40)
    p.append(wheel)
    p.append(S.obj("RT_Axle", S.cyl_bm(0.0020, 0.0125, (-0.020, 0, HZ - 0.0060), "Y", 16), M["dark"]))
    # print on top
    p.append(S.text("RT_Brand", "CELESTRON", "arialbd.ttf", 0.0046, (0.012, -0.0028, HZ + 0.0001), M["print"],
                    align="CENTER", facing="+Z", spacing=1.1, extrude=0.00005))
    p.append(S.text("RT_Name", "NIGHT VISION", "arial.ttf", 0.0030, (0.012, -0.0082, HZ + 0.0001), M["print"],
                    align="CENTER", facing="+Z", spacing=1.2, extrude=0.00005))
    # lanyard lug and cord loop at the tail
    lug = S.obj("RT_Lug", S.rbox((0.008, 0.012, 0.006), (LX / 2 + 0.002, 0, 0.006), 0.0025, axis=2), M["house"])
    S.cut(lug, S.cyl_bm(0.0018, 0.02, (LX / 2 + 0.0035, 0, 0.006), "Z", 20), "RT_LugHole")
    p.append(lug)
    loop = [(LX / 2 + 0.0035 + 0.030 * (1 - math.cos(t)) * 0.9, 0.013 * math.sin(t), 0.0022)
            for t in [i * math.pi / 10 for i in range(21)]]
    p.append(S.tube("RT_Cord", loop, 0.0014, M["cord"]))
    root = S.group("RT", p, rot=(0, 0, math.radians(62)))
    L.drop_to_floor(root)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.62, 0.70)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
