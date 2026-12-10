"""Portuguese 11 kg exchange LPG bottle with clip-on regulator, hero model
(item: data/items/food/pt-exchange-bottle.json).

The item names no single maker (Repsol, Cepsa or Tuti Gas exchange bottle) and gives no dimensions; about
24 kg full (estimate). Sizes are estimates for an Iberian 11-12.5 kg steel bottle: 300 mm diameter, about
580 mm tall to the top of the collar. Shape: an orange stove-enamelled pressed-steel bottle made of two
drawn halves with a circumferential weld bead at mid height, a foot ring with drain notches, a welded collar
with two hand slots and a stamped tare plate, and a clip-on valve with a black clip-on regulator fitted (on/off
lever on top, hose nozzle to the side). Light paint wear on the foot ring and collar edge. No logo or reseller
markings.

Built from scripted geometry (tools/blender/boxes.py from B16, shapes.py, materials.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/pt_exchange_bottle.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, boxes as BX
for _m in (MAT, S, studio, BX):
    importlib.reload(_m)

ITEM = "pt-exchange-bottle"
R = math.radians
RAD = 0.150
ZF = 0.045          # foot ring height
ZS = 0.405          # top of the straight wall
ZN = 0.500          # neck
RN = 0.030


def mats():
    return {
        "paint": BX.painted_steel("PB_Paint", "#de4c12", 0.34, 0.45, 0.10),
        "worn": BX.painted_steel("PB_Worn", "#d9491a", 0.40, 0.3, 0.12, wear=0.35),
        "steel": MAT.metal("PB_Steel", "#9da1a5", 0.32),
        "brass": MAT.metal("PB_Brass", "#b8964f", 0.3),
        "black": MAT.plastic("PB_Black", "#141516", 0.45, 2400, 0.05),
        "grey": MAT.plastic("PB_Grey", "#4a4d51", 0.45, 2400, 0.05),
        "plate": MAT.metal("PB_Plate", "#8f9295", 0.42),
    }


def shell(M):
    parts = []
    b = S.obj("PB_Shell", BX.bottle_body_bm(RAD, ZF - 0.032, ZS, ZN, RN, 0.34, 0.014), M["paint"])
    parts.append(b)
    seam = S.obj("PB_Seam", S.lathe_bm([(RAD - 0.001, 0.243), (RAD + 0.0025, 0.2445), (RAD + 0.0035, 0.2475),
                                        (RAD + 0.0025, 0.2505), (RAD - 0.001, 0.252)], (0, 0, 0), 128, caps=False),
               M["paint"])
    parts.append(seam)
    ft = S.obj("PB_Foot", BX.ring_wall_bm(RAD - 0.006, 0.0, ZF + 0.010, 0.003, 0.0035), M["worn"])
    for k in range(3):
        a = R(30 + 120 * k)
        c = S.cut(ft, S.rbox((0.034, 0.040, 0.022), (0, 0, 0), 0.009, 1, 6), f"PB_Notch{k}")
        c.location = ((RAD - 0.006) * math.cos(a), (RAD - 0.006) * math.sin(a), 0.004)
        c.rotation_euler = (0, 0, a + math.pi / 2)
    parts.append(ft)
    cz0, cz1 = ZN - 0.040, 0.580
    col = S.obj("PB_Collar", BX.ring_wall_bm(0.100, cz0, cz1, 0.0035, 0.0045), M["worn"])
    S.cut(col, S.rbox((0.26, 0.085, 0.032), (0, 0, cz1 - 0.036), 0.015, 0, 8), "PB_Grips")
    parts.append(col)
    # welded foot of the collar on the head
    weld = S.obj("PB_CWeld", S.lathe_bm([(0.090, cz0 - 0.004), (0.101, cz0 + 0.001), (0.101, cz0 + 0.006),
                                         (0.094, cz0 + 0.004)], (0, 0, 0), 96, caps=False), M["paint"])
    parts.append(weld)
    # stamped tare plate on the collar front (facing the camera)
    pl = S.plate("PB_Tare", 0.050, 0.022, (0, -0.1012, cz0 + 0.025), M["plate"], facing="-Y", thick=0.0006, r=0.002)
    parts.append(S.wrap_cyl(pl, 0.1012, 0, 0, 25))
    return parts


def valve(M):
    parts = []
    z = ZN + 0.014
    v = S.obj("PB_Valve", S.lathe_bm([(0, 0), (0.020, 0), (0.020, 0.010), (0.014, 0.012), (0.014, 0.030),
                                      (0.0125, 0.032), (0, 0.032)], (0, 0, z), 48), M["brass"])
    S.sharpen(v, 40)
    parts.append(v)
    # clip-on regulator
    rz = z + 0.026
    body = S.obj("PB_Reg", S.lathe_bm([(0, 0), (0.033, 0), (0.035, 0.004), (0.035, 0.030), (0.031, 0.040),
                                       (0.018, 0.044), (0, 0.044)], (0, 0, rz), 64), M["black"])
    S.sharpen(body, 40)
    ring = S.obj("PB_RegRing", S.lathe_bm([(0.0352, 0.006), (0.0362, 0.008), (0.0362, 0.014), (0.0352, 0.016)],
                                          (0, 0, rz), 64, caps=False), M["grey"])
    lever = S.obj("PB_Lever", S.rbox((0.052, 0.016, 0.010), (0.010, 0, rz + 0.048), 0.005, 0, 6), M["grey"])
    S.soften(lever, 0.0015, 2, 30)
    lever.rotation_euler = (0, R(-8), R(-30))
    piv = S.obj("PB_Pivot", S.cyl_bm(0.008, 0.024, (0, 0, rz + 0.046), "Y", 24), M["black"])
    piv.rotation_euler = (0, 0, R(-30))
    noz = S.obj("PB_Nozzle", S.lathe_bm([(0, 0), (0.0065, 0), (0.0065, 0.010), (0.0045, 0.012), (0.0055, 0.018),
                                         (0.0045, 0.020), (0.0055, 0.026), (0.0040, 0.030), (0, 0.030)], (0, 0, 0), 32),
                M["grey"])
    noz.rotation_euler = (0, R(90), 0)
    noz.location = (0.030, 0, rz + 0.020)
    parts += [body, ring, lever, piv, noz]
    return parts


def build_model():
    S.clear_product()
    M = mats()
    shell(M)
    valve(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.0)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.70, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
