"""Tank level gauge (probe and display), flat-lay hero (item: data/items/water/level-gauge.json).

CBE 33 cm rod probe with the fresh-water tank indicator S display (item: probe 33 cm, for a 345 mm
tank). Shown as an overhead-angle flat-lay of the two parts and the cable between them. Shapes are
estimates from shop photos as remembered: a white probe head (round flange with gasket and four
screw holes, a short body with a cable gland) and four stainless rods of stepped lengths for the
level steps, the longest 330 mm; a white flush-mount display about 56 x 86 mm with a column of four
LEDs (three lit: green, green, amber) and a test button, its back box below; a grey four-core cable.
No logo or printing.

Built from scripted geometry (shapes.py, materials.py, lights.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/level_gauge.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, lights as L
for _m in (MAT, S, studio, L):
    importlib.reload(_m)
from mathutils import Vector

ITEM = "level-gauge"
R = math.radians
RF = 0.030          # flange radius (probe rests on it)
PX, PY = -0.170, 0.030      # probe flange position


def mats():
    return {
        "white": MAT.plastic("LG_White", "#dcdcd8", 0.38, 2600, 0.03, 0.05),
        "grey": MAT.plastic("LG_Grey", "#9a9ea1", 0.40, 2600, 0.03),
        "rubber": MAT.rubber("LG_Gasket", "#151617", 0.75),
        "steel": MAT.metal("LG_Steel", "#c3c6c9", 0.22),
        "cable": MAT.plastic("LG_Cable", "#7d8185", 0.40, 2000, 0.02),
        "black": MAT.plastic("LG_Black", "#141516", 0.4, 2600, 0.03),
        "led_off": L.lens_material("LG_LedOff", "#d8dadb", 0.05),
        "green": MAT.emissive("LG_Green", "#35d45a", 6.0),
        "amber": MAT.emissive("LG_Amber", "#ffae2a", 6.0),
        "hole": MAT.simple("LG_Hole", (0.012, 0.012, 0.012, 1), 0.8),
    }


def probe(M):
    """Built along Z: flange z 0..0.006, body above (outside the tank), rods down -Z."""
    parts = []
    fl = S.obj("LG_Flange", S.lathe_bm([(0, 0), (RF - 0.001, 0), (RF, 0.001), (RF, 0.005), (RF - 0.001, 0.006),
                                        (0, 0.006)], (0, 0, 0), 96), M["white"])
    S.sharpen(fl, 35)
    gs = S.obj("LG_Gasket", S.lathe_bm([(0.014, -0.002), (RF - 0.002, -0.002), (RF - 0.002, 0.0), (0.014, 0.0)],
                                       (0, 0, 0), 96, caps=False), M["rubber"])
    body = S.obj("LG_Body", S.lathe_bm([(0, 0.006), (0.019, 0.006), (0.019, 0.026), (0.017, 0.029), (0, 0.029)],
                                       (0, 0, 0), 64), M["white"])
    S.sharpen(body, 35)
    gland = S.obj("LG_Gland", S.lathe_bm([(0, 0.029), (0.0085, 0.029), (0.0085, 0.040), (0.0060, 0.044), (0, 0.044)],
                                         (0, 0, 0), 32), M["grey"])
    S.sharpen(gland, 35)
    parts += [fl, gs, body, gland]
    for k in range(4):
        a = R(45 + 90 * k)
        sc = S.obj(f"LG_ScrewHole{k}", S.cyl_bm(0.0022, 0.0004, (0.0245 * math.cos(a), 0.0245 * math.sin(a), 0.0062),
                                                "Z", 20), M["hole"])
        parts.append(sc)
    for k, length in enumerate((0.330, 0.250, 0.170, 0.090)):
        a = R(90 * k + 20)
        x, y = 0.0085 * math.cos(a), 0.0085 * math.sin(a)
        rod = S.obj(f"LG_Rod{k}", S.lathe_bm([(0, -length), (0.0016, -length), (0.0022, -length + 0.0008),
                                              (0.0022, 0.0)], (x, y, 0), 24), M["steel"])
        S.sharpen(rod, 35)
        nut = S.obj(f"LG_RodNut{k}", S.hex_bm(0.0042, 0.003, (x, y, -0.0035)), M["steel"])
        S.soften(nut, 0.0004, 1, 30)
        parts += [rod, nut]
    # rotate so the rods run along +X, flange edge on the floor
    g = S.group("LG_Probe", parts, (PX, PY, RF + 0.0005), (0, R(-90), R(-6)))
    return g


DX, DY = -0.070, -0.135     # display centre
DZ = 0.018                  # display face plate underside


def display(M):
    parts = []
    W, H = 0.056, 0.086
    box = S.obj("LG_BackBox", S.rbox((0.044, 0.072, DZ), (0, 0, DZ / 2), 0.006, 2, 6), M["grey"])
    S.soften(box, 0.0012, 2, 30)
    plate = S.obj("LG_Plate", S.rbox((W, H, 0.006), (0, 0, DZ + 0.003), 0.008, 2, 10), M["white"])
    S.soften(plate, 0.0018, 3, 30)
    win = S.obj("LG_Window", S.rbox((0.016, 0.054, 0.0006), (0, 0.010, DZ + 0.0062), 0.003, 2, 6), M["black"])
    parts += [box, plate, win]
    cols = ["amber", "green", "green", "led_off"]
    for k, c in enumerate(cols):
        y = 0.010 - 0.0195 + 0.013 * k
        led = S.obj(f"LG_Led{k}", S.lathe_bm([(0, 0), (0.0036, 0), (0.0036, 0.0008), (0.0030, 0.0018), (0, 0.0021)],
                                             (0, y, DZ + 0.0064), 32), M[c])
        parts.append(led)
    btn = S.obj("LG_Button", S.lathe_bm([(0, 0), (0.0062, 0), (0.0062, 0.0016), (0.0054, 0.0024), (0, 0.0026)],
                                        (0, -0.030, DZ + 0.006), 48), M["grey"])
    S.sharpen(btn, 35)
    parts.append(btn)
    for sy in (-1, 1):
        sh = S.obj(f"LG_ScrewHead{sy}", S.lathe_bm([(0, 0), (0.0026, 0), (0.0022, 0.0008), (0, 0.001)],
                                                   (0, sy * 0.0385, DZ + 0.006), 24), M["steel"])
        parts.append(sh)
    return S.group("LG_Display", parts, (DX, DY, 0), (0, 0, R(18)))


def cable(M):
    rc = 0.0026
    # gland end of the probe: flange at PX, body/gland toward -X after the -90 deg turn
    gx = PX - 0.044 * math.cos(R(-6)) - 0.001
    gy = PY - 0.044 * math.sin(R(-6))
    pts = [(gx + 0.004, gy, RF), (gx - 0.012, gy - 0.002, RF - 0.004), (gx - 0.040, gy - 0.020, 0.012),
           (gx - 0.060, gy - 0.070, rc), (gx - 0.030, gy - 0.130, rc), (DX - 0.060, DY - 0.060, rc),
           (DX - 0.010, DY - 0.050, rc), (DX + 0.002, DY - 0.020, 0.008)]
    return S.tube("LG_Cable", pts, rc, M["cable"], res=24)


def build_model():
    S.clear_product()
    M = mats()
    probe(M)
    display(M)
    cable(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.78, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
