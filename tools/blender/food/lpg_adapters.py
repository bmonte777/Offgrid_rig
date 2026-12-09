"""LPG filling adapters, flat-lay hero (item: data/items/food/lpg-adapters.json).

Kit shown as an overhead-angle flat-lay (catalogue/DESIGN.md, "Kits and assemblies") of the three
adapters the pick names, all stainless and 67R-01 marked: the dish adapter (flat cup face with a
centre nozzle), the bayonet adapter (two locking lugs round a sprung centre valve, lying on its side
so the threaded bore reads) and the Euroconnector (long tapered nozzle). Each has a knurled
grip collar over the thread that screws onto the tank's filler. Generic, unbranded shapes; the
optional ACME/POL fill adapter for US bottles is not pictured. Sizes are estimates from maker photos
(no WebSearch): dish about 50 mm across x 38 mm, bayonet 40 x 45 mm, Euroconnector 32 x 78 mm.
No outside assets: scripted with tools/blender/shapes.py and parts.py; nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/lpg_adapters.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, parts as P
for _m in (MAT, S, studio, SF, P):
    importlib.reload(_m)

ITEM = "lpg-adapters"
R = math.radians


def mats():
    return {
        "ss": MAT.brushed_aluminium("LA_Steel", (0.62, 0.62, 0.63, 1), 0.22, "Z"),
        "ss_knurl": MAT.threaded("LA_Knurl", "#b9bcbe", 0.3, 0.0008, "Z"),
        "ss_thread": MAT.threaded("LA_Thread", "#a9acae", 0.3, 0.0018, "Z"),
        "seal": MAT.rubber("LA_Seal", "#141415", 0.5),
        "hole": MAT.simple("LA_Hole", "#0c0c0c", 0.7),
        "etch": MAT.simple("LA_Etch", "#5d6064", 0.5, 0.6),
    }


def collar(name, M, r=0.0200, h=0.016):
    """Knurled grip collar (fine ridges as 48 flutes) with the internal thread bore at the bottom."""
    c = S.obj(f"{name}_Collar", S.cyl_bm(r, h, (0, 0, h / 2), "Z", 96), M["ss_knurl"])
    S.soften(c, 0.0006, 2, 30)
    S.sharpen(c, 40)
    out = [c]
    for i in range(40):     # raised grip flutes
        a = 2 * math.pi * i / 40
        fl = S.rbox((0.0012, 0.0014, h * 0.80), (0, 0, 0), 0.0005, 2, 2)
        P._place(fl, (0, 0, a), (r * math.cos(a), r * math.sin(a), h / 2))
        out.append(S.obj(f"{name}_Fl{i}", fl, M["ss"]))
    # threaded bore that screws onto the tank's filler: hollow collar, thread sleeve, dark back
    S.cut(c, S.cyl_bm(r * 0.70, 0.024, (0, 0, 0), "Z", 64), f"{name}_BoreCut")
    out.append(S.obj(f"{name}_Sleeve", P.ring_bm(r * 0.70, r * 0.64, 0.0115, (0, 0, 0.0002), 64), M["ss_thread"]))
    bore = S.obj(f"{name}_Bore", S.cyl_bm(r * 0.70, 0.0004, (0, 0, 0.0118), "Z", 48), M["hole"])
    return out + [bore]


def dish(M):
    parts = collar("DS", M, 0.0200, 0.015)
    body = S.obj("DS_Body", S.lathe_bm([(0, 0.015), (0.0150, 0.015), (0.0130, 0.020), (0.0140, 0.024), (0.0250, 0.031),
                                         (0.0255, 0.0335), (0.0235, 0.0340), (0.0080, 0.0300), (0, 0.0300)],
                                        (0, 0, 0), 96), M["ss"])
    S.sharpen(body, 35)
    noz = S.obj("DS_Noz", S.lathe_bm([(0, 0.0295), (0.0062, 0.0295), (0.0062, 0.0375), (0.0050, 0.0390), (0, 0.0390)],
                                      (0, 0, 0), 48), M["ss"])
    S.sharpen(noz, 35)
    oring = S.obj("DS_ORing", P.ring_bm(0.0070, 0.0050, 0.0022, (0, 0, 0.0318), 48, round_=1.0), M["seal"])
    pin = S.obj("DS_Pin", S.cyl_bm(0.0028, 0.0006, (0, 0, 0.0392), "Z", 32), M["hole"])
    t = S.text("DS_Mark", "67R-01", "arial.ttf", 0.0030, (0, 0, 0.0262), M["etch"], align="CENTER", extrude=0.00003,
               facing="+Z", valign="CENTER")
    t.rotation_euler = (R(-27), 0, 0)
    t.location = (0, -0.0170, 0.0285)
    return S.group("DS", parts + [body, noz, oring, pin, t], (-0.050, 0.020, 0), (0, 0, R(10)))


def bayonet(M):
    parts = collar("BY", M, 0.0200, 0.016)
    body = S.obj("BY_Body", S.lathe_bm([(0, 0.016), (0.0160, 0.016), (0.0160, 0.042), (0.0150, 0.044), (0.0110, 0.044),
                                         (0.0110, 0.040), (0, 0.040)], (0, 0, 0), 96), M["ss"])
    S.sharpen(body, 35)
    lugs = []
    for k in (0, 1):
        a = k * math.pi
        bm = S.rbox((0.0050, 0.0060, 0.0040), (0, 0, 0), 0.0008, 2, 3)
        P._place(bm, (0, 0, a), (0.0180 * math.cos(a), 0.0180 * math.sin(a), 0.0385))
        lg = S.obj(f"BY_Lug{k}", bm, M["ss"])
        S.soften(lg, 0.0004, 2, 30)
        lugs.append(lg)
    seal = S.obj("BY_Seal", P.ring_bm(0.0108, 0.0060, 0.0015, (0, 0, 0.0400), 48), M["seal"])
    valve = S.obj("BY_Valve", S.cyl_bm(0.0045, 0.0030, (0, 0, 0.0410), "Z", 32), M["ss"])
    g = S.group("BY_In", parts + [body, seal, valve] + lugs, (0, 0, 0), (R(90), 0, 0))
    g.location.z = 0.0200
    return S.group("BY", [g], (0.035, -0.030, 0), (0, 0, R(-150)))


def euro(M):
    parts = collar("EU", M, 0.0160, 0.016)
    body = S.obj("EU_Body", S.lathe_bm([(0, 0.016), (0.0120, 0.016), (0.0120, 0.024), (0.0105, 0.026), (0.0095, 0.050),
                                         (0.0075, 0.068), (0.0068, 0.074), (0.0050, 0.077), (0, 0.077)],
                                        (0, 0, 0), 96), M["ss"])
    S.sharpen(body, 30)
    hexr = S.obj("EU_Hex", S.cyl_bm(0.0135, 0.008, (0, 0, 0.030), "Z", 6), M["ss"])
    S.soften(hexr, 0.0006, 2, 25)
    tip = S.obj("EU_Tip", P.ring_bm(0.0055, 0.0030, 0.0015, (0, 0, 0.0760), 48), M["seal"])
    hole = S.obj("EU_Hole", S.cyl_bm(0.0029, 0.0006, (0, 0, 0.0772), "Z", 32), M["hole"])
    return S.group("EU", parts + [body, hexr, tip, hole], (0.060, 0.045, 0), (0, 0, R(30)))


def build_model():
    S.clear_product()
    M = mats()
    dish(M)
    bayonet(M)
    euro(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=35)
    studio.fit_frame(0.72, 0.78)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
