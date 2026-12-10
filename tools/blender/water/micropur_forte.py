"""Chemical purification tablets (last resort), hero model (item: data/items/water/micropur-forte.json).

Katadyn Micropur Forte MF 1T, pack of 100 tablets, 1 tablet per litre (item; quantity 2 packs, one
shown as the rules ask). Shown as one carton standing with two foil strips of tablets in front and
one tablet out of its pocket. Sizes are estimates: carton about 95 x 32 x 120 mm; strips of 2 x 5
foil pockets. The carton print is generic, not the maker's artwork: a white carton with a blue band
and plain text ("WATER PURIFICATION TABLETS", "100 TABLETS", "1 TABLET = 1 LITRE"); no logo.

Built from scripted geometry (soft.py paper, gloss print, foil and blister strip; shapes.py text).
No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/micropur_forte.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF
for _m in (MAT, S, studio, SF):
    importlib.reload(_m)

ITEM = "micropur-forte"
R = math.radians
BW, BD, BH = 0.095, 0.032, 0.120


def mats():
    return {
        "card": SF.gloss_print("MF_Card", "#f2f2ee", 0.32, 0.3),
        "blue": SF.gloss_print("MF_Blue", "#1d5fa8", 0.30, 0.3),
        "navy": SF.gloss_print("MF_Navy", "#123a6b", 0.32, 0.2),
        "ink": MAT.simple("MF_Ink", MAT.srgb("#1b2a3c"), 0.5),
        "ink_w": MAT.simple("MF_InkW", MAT.srgb("#f4f4f0"), 0.5),
        "edge": SF.paper("MF_Edge", "#e2e0d8", 0.8, 0.05),
        "foil": SF.foil("MF_Foil", "#c9cbcd", 0.30),
        "perf": MAT.simple("MF_Perf", MAT.srgb("#8b8e91"), 0.5),
        "tablet": SF.paper("MF_Tablet", "#f3f2ec", 0.6, 0.15),
    }


def carton(M):
    parts = []
    box = S.obj("MF_Box", S.rbox((BW, BD, BH), (0, 0, BH / 2), 0.0012, 2, 2), M["card"])
    S.soften(box, 0.0008, 2, 30)
    parts.append(box)
    yf = -BD / 2 - 0.0002
    band = S.plate("MF_Band", BW - 0.0006, 0.038, (0, yf, 0.022), M["blue"], facing="-Y", thick=0.0002)
    top = S.plate("MF_TopStripe", BW - 0.0006, 0.006, (0, yf, BH - 0.010), M["navy"], facing="-Y", thick=0.0002)
    side_band = S.plate("MF_SideBand", BD - 0.0006, 0.038, (BW / 2 + 0.0002, 0, 0.022), M["blue"], facing="+X",
                        thick=0.0002)
    parts += [band, top, side_band]
    # tuck flap line on the top
    flap = S.obj("MF_FlapLine", S.box_bm((BW - 0.004, 0.0006, 0.0003), (0, BD / 2 - 0.010, BH + 0.0001)), M["edge"])
    parts.append(flap)
    lines = [("WATER", 0.0125, BH - 0.032, "ink"), ("PURIFICATION", 0.0095, BH - 0.047, "ink"),
             ("TABLETS", 0.0095, BH - 0.060, "ink"), ("100 TABLETS", 0.0072, 0.028, "ink_w"),
             ("1 TABLET = 1 LITRE", 0.0052, 0.016, "ink_w")]
    for k, (txt, size, z, mat) in enumerate(lines):
        t = S.text(f"MF_Text{k}", txt, "arialbd.ttf", size, (-BW / 2 + 0.008, yf - 0.0002, z), M[mat], align="LEFT",
                   extrude=0.00006, facing="-Y", valign="CENTER")
        parts.append(t)
    # water-drop mark: a navy disc with a white drop
    drop = S.obj("MF_Drop", S.lathe_bm([(0, 0), (0.0062, 0), (0.0068, 0.0040), (0.0055, 0.0085), (0.0030, 0.0120),
                                        (0, 0.0155)], (0, 0, 0), 32), M["blue"])
    drop.scale = (1, 0.06, 1)
    drop.location = (BW / 2 - 0.016, yf - 0.0002, BH - 0.046)
    parts.append(drop)
    return S.group("MF_Carton", parts, (-0.030, 0.035, 0), (0, 0, R(18)))


def strip(name, loc, rot_z, missing=None):
    M = MATS
    nx, ny, pitch = 5, 2, 0.0155
    card = SF.blister(name, nx, ny, pitch, (0, 0, 0), M["foil"], M["foil"], M["foil"], 0.0, 0.0058, 0.0030)
    g = card.parent
    parts = []
    w, h = nx * pitch + 0.008, ny * pitch + 0.008
    for i in range(1, nx):
        x = (i - nx / 2) * pitch
        parts.append(S.obj(f"{name}_PerfX{i}", S.box_bm((0.0004, h - 0.002, 0.0001), (x, 0, 0.00065)), M["perf"]))
    parts.append(S.obj(f"{name}_PerfY", S.box_bm((w - 0.002, 0.0004, 0.0001), (0, 0, 0.00065)), M["perf"]))
    for p in parts:
        p.parent = g
    if missing is not None:
        for o in list(g.children):
            if o.name.endswith(f"Dome{missing[0]}{missing[1]}") or o.name.endswith(f"Pill{missing[0]}{missing[1]}"):
                o.hide_render = o.hide_viewport = True
        cx, cy = (missing[0] - (nx - 1) / 2) * pitch, (missing[1] - (ny - 1) / 2) * pitch
        torn = S.obj(f"{name}_Torn", S.cyl_bm(0.0064, 0.0002, (cx, cy, 0.0007), "Z", 24), M["edge"])
        torn.parent = g
    g.location = loc
    g.rotation_euler = (0, 0, rot_z)
    return g


def tablet(M, loc):
    tb = S.obj("MF_Tablet", S.lathe_bm([(0, 0), (0.0052, 0), (0.0058, 0.0008), (0.0058, 0.0024), (0.0050, 0.0032),
                                        (0, 0.0035)], loc, 40), M["tablet"])
    score = S.obj("MF_TabletScore", S.box_bm((0.0090, 0.0005, 0.0003), (loc[0], loc[1], loc[2] + 0.0035)),
                  MAT.simple("MF_ScoreM", MAT.srgb("#d8d6cf"), 0.7))
    score.rotation_euler = (0, 0, R(30))
    return [tb, score]


MATS = None


def build_model():
    global MATS
    S.clear_product()
    MATS = M = mats()
    carton(M)
    strip("MF_Strip1", (0.050, -0.040, 0.0), R(-12), missing=(4, 0))
    strip("MF_Strip2", (-0.040, -0.075, 0.0), R(8))
    tablet(M, (0.098, -0.072, 0.0))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=28)
    studio.fit_frame(0.70, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
