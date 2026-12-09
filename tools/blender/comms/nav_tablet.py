"""Samsung Galaxy Tab Active5 Pro rugged navigation tablet, hero model
(item: data/items/comms/nav-tablet.json).

242.9 x 170.2 x 10.2 mm: pick.dimensions_mm gives only the 10.2 mm thickness; width and height from
GSMArena and Samsung's spec pages (one WebSearch). Shown in landscape, standing on its long edge and
leaned back 10 degrees, with the S Pen lying in front.
Built from the Samsung product photos: dark green rugged body with raised rubber-armoured corners,
black glass front with a 10.1-inch 16:10 display (217.6 x 136 mm) and wide bezels, front camera in
the top bezel, the programmable Active key and the volume / power keys on the top edge, and the
chunky IP68 S Pen. The screen shows an offline topo map with a route, the next-turn card and the
position arrow (procedural map from screens.py).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/nav_tablet.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, screens as SC
for _m in (MAT, S, studio, SC):
    importlib.reload(_m)

ITEM = "nav-tablet"
W, H, D = 0.2429, 0.1702, 0.0102
SW, SH = 0.2176, 0.1360
TILT = math.radians(-10)


def mats():
    return {
        "body": MAT.plastic("TB_Body", "#283026", 0.55, 2600, 0.06),
        "armour": MAT.rubber("TB_Armour", "#1b1f1a", 0.72),
        "glass": MAT.simple("TB_Glass", "#06080a", 0.05, coat=0.8),
        "map": SC.map_material("TB_Map", scale=44.0, strength=1.15, contours=12),
        "route": MAT.emissive("TB_Route", "#b5108c", 2.0),
        "card": SC.lit("TB_Card", "#1f6b4a", 1.6, coat=0.0),
        "bar": SC.lit("TB_Bar", "#15191d", 1.0),
        "white": MAT.emissive("TB_White", "#f2f5f7", 2.4),
        "arrow": MAT.emissive("TB_Arrow", "#2f7de0", 2.6),
        "btn": SC.lit("TB_Btn", "#f4f6f8", 1.6),
        "btntxt": MAT.emissive("TB_BtnTxt", "#30363c", 0.8),
        "key": MAT.rubber("TB_Key", "#222622", 0.6),
        "active": MAT.rubber("TB_Active", "#cf4a1c", 0.55),
        "cam": MAT.simple("TB_Cam", "#020203", 0.15, coat=0.6),
        "pen": MAT.plastic("TB_Pen", "#2a2e2b", 0.45, 2600, 0.05),
        "tip": MAT.plastic("TB_Tip", "#d9dcde", 0.5, 2400, 0.03),
    }


def tablet(M):
    parts = []
    core = S.obj("TB_Core", S.rbox((W - 0.004, D, H - 0.004), (0, 0, H / 2), 0.011, 1, 10), M["body"])
    S.soften(core, 0.0025, 3, 30)
    parts.append(core)
    # raised rubber corner armour
    cw = 0.030
    for i, sx in enumerate((-1, 1)):
        for j, sz in enumerate((0, 1)):
            x = sx * (W / 2 - cw / 2)
            z = cw / 2 if sz == 0 else H - cw / 2
            c = S.obj(f"TB_Corner{i}{j}", S.rbox((cw, D + 0.0012, cw), (x, 0, z), 0.013, 1, 10), M["armour"])
            S.soften(c, 0.0025, 3, 30)
            parts.append(c)
    fy = -D / 2 - 0.0006
    g = S.obj("TB_Glass", S.rbox((W - 0.012, 0.0008, H - 0.012), (0, fy + 0.0003, H / 2), 0.008, 1, 8), M["glass"])
    S.soften(g, 0.0004, 2, 30)
    parts.append(g)
    sy = fy - 0.0002
    cz = H / 2 + 0.002
    scr = S.obj("TB_Screen", S.box_bm((SW, 0.0002, SH), (0, sy, cz)), M["map"], smooth=False)
    parts.append(scr)
    ty = sy - 0.0002
    x0, z0 = -SW / 2, cz - SH / 2
    # route across the map, position arrow on it
    pts = [(-0.085, -0.055), (-0.060, -0.038), (-0.050, -0.012), (-0.020, 0.000), (0.004, 0.022),
           (0.036, 0.030), (0.058, 0.052), (0.090, 0.058)]
    parts.append(SC.route("TB_Route", [(x, cz + z) for x, z in pts], ty, M["route"], 0.0012))
    ab = S.obj("TB_ArrowBase", S.cyl_bm(0.0055, 0.0003, (-0.050, ty - 0.0003, cz - 0.012), "Y", 32), M["white"])
    ar = S.obj("TB_Arrow", S.cyl_bm(0.0042, 0.0003, (0, 0, 0), "Y", 3), M["arrow"])
    ar.rotation_euler = (0, math.radians(30), 0)
    ar.location = (-0.050, ty - 0.0006, cz - 0.012)
    parts += [ab, ar]
    # status bar, next-turn card, bottom ETA bar, zoom buttons
    parts.append(S.obj("TB_Status", S.box_bm((SW, 0.0002, 0.0055), (0, ty, cz + SH / 2 - 0.00275)), M["bar"], False))
    parts.append(S.text("TB_Time", "09:41", "segoeuib.ttf", 0.0040, (x0 + 0.004, ty - 0.0003, cz + SH / 2 - 0.0042),
                        M["white"]))
    parts.append(S.obj("TB_Card", S.rbox((0.062, 0.0002, 0.026), (x0 + 0.036, ty, cz + SH / 2 - 0.0215), 0.003, 1, 6),
                       M["card"]))
    parts.append(S.text("TB_Dist", "2.4 km", "segoeuib.ttf", 0.0085, (x0 + 0.024, ty - 0.0003, cz + SH / 2 - 0.0215),
                        M["white"]))
    parts.append(S.text("TB_Turn", "Track to Vale do Zêzere", "segoeui.ttf", 0.0034,
                        (x0 + 0.008, ty - 0.0003, cz + SH / 2 - 0.0305), M["white"]))
    tri = S.obj("TB_TurnArrow", S.cyl_bm(0.0055, 0.0003, (x0 + 0.014, ty - 0.0003, cz + SH / 2 - 0.0182), "Y", 3),
                M["white"])
    parts.append(tri)
    parts.append(S.obj("TB_Bottom", S.box_bm((SW, 0.0002, 0.013), (0, ty, z0 + 0.0065)), M["bar"], False))
    parts.append(S.text("TB_ETA", "14:22  arrival      38 km      1 h 05 min", "segoeuib.ttf", 0.0060,
                        (x0 + 0.010, ty - 0.0003, z0 + 0.0043), M["white"]))
    for k, (lbl, dz) in enumerate((("+", 0.012), ("-", -0.004))):
        bx = SW / 2 - 0.012
        parts.append(S.obj(f"TB_Zoom{k}", S.cyl_bm(0.0062, 0.0003, (bx, ty - 0.0002, cz + dz), "Y", 40), M["btn"]))
        parts.append(S.text(f"TB_ZoomT{k}", lbl, "segoeuib.ttf", 0.008, (bx, ty - 0.0006, cz + dz - 0.0028),
                            M["btntxt"], align="CENTER"))
    # front camera
    parts.append(S.obj("TB_FCam", S.cyl_bm(0.0018, 0.0003, (0, fy - 0.0002, H - 0.0095), "Y", 24), M["cam"]))
    # top-edge keys: Active key (left), volume and power (right)
    for name, x, w, mk in (("Active", -0.080, 0.016, "active"), ("VolUp", 0.050, 0.018, "key"),
                           ("VolDn", 0.071, 0.018, "key"), ("Power", 0.094, 0.012, "key")):
        k = S.obj(f"TB_{name}", S.rbox((w, 0.0042, 0.0016), (x, 0, H - 0.0012), 0.0014, 2, 4), M[mk])
        S.soften(k, 0.0005, 2, 35)
        parts.append(k)
    return parts


def pen(M):
    L, r = 0.118, 0.0048
    parts = [S.obj("TB_Pen", S.cyl_bm(r, L, (0, 0, 0), "X", 32), M["pen"])]
    S.soften(parts[0], 0.0012, 3, 30)
    # cyl_bm along X puts the first radius at the -X end: narrow toward the tip
    parts.append(S.obj("TB_PenCone", S.cyl_bm(0.0016, 0.014, (-L / 2 - 0.007, 0, 0), "X", 32, r2=r), M["pen"]))
    parts.append(S.obj("TB_PenTip", S.cyl_bm(0.0008, 0.003, (-L / 2 - 0.0155, 0, 0), "X", 16), M["tip"]))
    parts.append(S.obj("TB_PenBtn", S.rbox((0.012, 0.0030, 0.0020), (-0.030, 0, r + 0.0002), 0.001, 2, 4), M["key"]))
    return parts


def build_model():
    S.clear_product()
    M = mats()
    S.group("TB_Tablet", tablet(M), loc=(0, 0, 0.0012), rot=(TILT, 0, 0))
    S.group("TB_SPen", pen(M), loc=(0.020, -0.085, 0.0048), rot=(0, 0, math.radians(-14)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.74, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
