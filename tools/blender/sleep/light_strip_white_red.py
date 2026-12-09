"""Hella marine surface-mount strip lamp with switch, white and red, 12 V (2JA 958 121-001) hero model
(item: data/items/sleep/light-strip-white-red.json).

Size: 283 mm long, 25 mm wide (Hella marine product sheet via one WebSearch, 2026-12-09:
a = 283, b = 25, switch cap 14 mm, plain cap 11 mm; pick.dimensions_mm was null); the height of about
12 mm is estimated from photos. 75 g with its 500 mm tinned cable. Built from the maker's photos,
simplified: satin anodised aluminium base extrusion, opal frosted diffuser along the top, black end
caps, the white / off / red rocker switch in the switch cap, and the pre-wired cable out of the
plain end looped back alongside, with its tinned ends. Shown lying on the sweep, unlit.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/light_strip_white_red.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, lights as L
for _m in (MAT, S, studio, L):
    importlib.reload(_m)

ITEM = "light-strip-white-red"
LT, WD = 0.283, 0.025
CS, CP = 0.014, 0.011          # switch cap, plain cap
LB = LT - CS - CP              # body length
XB = -LT / 2 + CS              # body start (switch end at -X)


def build_model():
    S.clear_product()
    M = L.mats("HS")
    M["alu"] = MAT.anodised("HS_Alu", "#b9bcc0", 0.30)
    M["opal"] = MAT.plastic("HS_Opal", "#f0f0ec", 0.32, 2600, 0.02)
    M["sheath"] = MAT.rubber("HS_Sheath", "#141516", 0.55)
    p = []
    xc = XB + LB / 2
    base = S.obj("HS_Base", S.rbox((LB, WD, 0.0070), (xc, 0, 0.0035), 0.0028, axis=0, segs=6), M["alu"])
    S.soften(base, 0.0006, 2)
    p.append(base)
    lens = S.obj("HS_Lens", S.cyl_bm(0.0098, LB, (xc, 0, 0.0040), "X", 64), M["opal"])
    lens.scale = (1, 1, 0.80)
    lens.location.z = 0.0040 * (1 - 0.80)
    p.append(lens)
    # end caps
    for nm, x0, ln in (("HS_CapSw", -LT / 2, CS), ("HS_CapEnd", LT / 2 - CP, CP)):
        cap = S.obj(nm, S.rbox((ln, WD + 0.0006, 0.0118), (x0 + ln / 2, 0, 0.0059), 0.0045, axis=0, segs=8),
                    M["cast"])
        S.soften(cap, 0.0018, 3)
        p.append(cap)
    # rocker switch in the switch cap: white / off / red
    p.append(S.obj("HS_SwBezel", S.rbox((0.0085, 0.0130, 0.0012), (-LT / 2 + CS / 2, 0, 0.0118), 0.0018, axis=2),
                   M["dark"]))
    rk = S.obj("HS_Rocker", S.rbox((0.0065, 0.0110, 0.0024), (0, 0, 0), 0.0012, axis=0), M["rub"])
    S.soften(rk, 0.0006, 2)
    rk.location = (-LT / 2 + CS / 2, 0, 0.0132)
    rk.rotation_euler = (math.radians(9), 0, 0)
    p.append(rk)
    p.append(S.obj("HS_RedDot", S.cyl_bm(0.0011, 0.0003, (-LT / 2 + CS / 2, 0.0038, 0.0147), "Z", 16),
                   MAT.simple("HS_Red", (0.6, 0.03, 0.02, 1), 0.4)))
    # pre-wired cable out of the plain end, in a loose loop on the floor
    x1 = LT / 2
    pts = [(x1 - 0.002, 0, 0.0040), (x1 + 0.012, 0.0, 0.0030), (x1 + 0.034, 0.008, 0.0026),
           (x1 + 0.048, 0.030, 0.0026), (x1 + 0.040, 0.052, 0.0026), (x1 + 0.012, 0.060, 0.0026),
           (x1 - 0.040, 0.052, 0.0026), (x1 - 0.090, 0.044, 0.0026), (x1 - 0.130, 0.050, 0.0026)]
    p.append(S.tube("HS_Cable", pts, 0.0024, M["sheath"]))
    for k, (dx, col) in enumerate(((0.0012, (0.55, 0.03, 0.02, 1)), (-0.0012, (0.02, 0.02, 0.02, 1)))):
        p.append(S.tube(f"HS_Core{k}", [(x1 - 0.1300, 0.0500, 0.0026), (x1 - 0.1440, 0.0520 + dx * 2, 0.0026)],
                        0.0011, MAT.metal(f"HS_Tin{k}", "#c9ccce", 0.25)))
    root = S.group("HS", p, rot=(0, 0, math.radians(200)))
    L.drop_to_floor(root)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.72, 0.70)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
