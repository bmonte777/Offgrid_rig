"""Aluminium flatbed tray (bed delete), hero model (item: data/items/vehicle/flatbed-tray.json).

Alublack flatbed tray for the 3rd-gen Tundra, aluminium, 267.6 kg as listed (item), with T-slot rails
for the camper tie-downs and a camper wiring panel. The item asks for a 2,388 mm deck to match the
Four Wheel Campers Hawk Flatbed floor; that length is used here. Every other size is an estimate:
1.95 m wide (about the truck's width), a 30 mm extruded plank deck whose top sits 10 mm below a
50 x 120 mm perimeter extrusion, a T-slot rail along each long side of the deck with sliding tie-down
rings, a low front lip with the wiring panel (two round sockets and a switch) on its rear face, round
tail, indicator and reverse lamps recessed in the rear end cap, and under the deck six cross members
on two longitudinal bearers (the frame-mount brackets are left off). Shown on its bearers, no headboard,
no under-tray boxes or wheel guards (not given for this tray); seen from the rear three-quarter so the
lamps and the wiring panel show. Black powder-coated aluminium, bare
anodised T-slot rails; no logos. A 2.4 m subject: the default sweep is replaced by a larger one.

Built from scripted geometry (shapes.py boxes, rounded boxes, lathes and bevels, materials.py powder
coat, anodised aluminium, plastics and rubber). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/vehicle/flatbed_tray.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
import materials as MAT, shapes as S, studio, parts as P
for _m in (MAT, S, studio, P):
    importlib.reload(_m)

ITEM = "flatbed-tray"
R = math.radians
L, W = 2.388, 1.950         # deck length (y) and width (x)
HL, HW = L / 2, W / 2
ZD = 0.250                  # deck top
PW, PH = 0.050, 0.120       # perimeter extrusion width and height


def mats():
    return {
        "coat": MAT.powder_coat("FT_Coat", "#1b1c1d", 0.50),
        "deck": MAT.powder_coat("FT_Deck", "#202122", 0.58),
        "groove": MAT.simple("FT_Groove", (0.012, 0.012, 0.013, 1), 0.7),
        "rail": MAT.anodised("FT_Rail", "#b9bcbf", 0.30),
        "steel": MAT.metal("FT_Steel", "#c8cbce", 0.22),
        "red": MAT.clear_plastic("FT_Red", "#c4140f", 0.08),
        "amber": MAT.clear_plastic("FT_Amber", "#e08a12", 0.08),
        "clear": MAT.clear_plastic("FT_Clear", "#eef0f2", 0.06),
        "lampback": MAT.metal("FT_LampBack", "#e2e5e8", 0.12),
        "panel": MAT.plastic("FT_Panel", "#151617", 0.40, 2400, 0.03),
        "rubber": MAT.rubber("FT_Rubber", "#121314", 0.7),
        "dark": MAT.simple("FT_Dark", (0.01, 0.01, 0.01, 1), 0.8),
    }


def deck(M):
    parts = []
    z0 = ZD - 0.030
    d = S.obj("FT_Deck", S.box_bm((W - 2 * PW, L - 2 * PW, 0.030), (0, 0, z0 + 0.015)), M["deck"])
    parts.append(d)
    # plank joints running the length of the deck (one groove every 136 mm)
    n = 13
    for k in range(1, n):
        x = -HW + PW + (W - 2 * PW) * k / n
        if abs(abs(x) - (HW - PW - 0.07)) < 0.05:
            continue
        parts.append(S.obj(f"FT_Groove{k}", S.box_bm((0.004, L - 2 * PW, 0.0006), (x, 0, ZD + 0.0001)), M["groove"]))
    # perimeter extrusion: two sides and the rear end cap, front lip a little taller
    zt = ZD + 0.010
    for sx in (-1, 1):
        ob = S.obj(f"FT_Side{sx}", S.box_bm((PW, L, PH), (sx * (HW - PW / 2), 0, zt - PH / 2)), M["coat"])
        S.soften(ob, 0.004, 3, 30)
        parts.append(ob)
    rear = S.obj("FT_Rear", S.box_bm((W - 2 * PW, PW, PH), (0, HL - PW / 2, zt - PH / 2)), M["coat"])
    S.soften(rear, 0.004, 3, 30)
    parts.append(rear)
    lip = S.obj("FT_FrontLip", S.box_bm((W, 0.060, PH + 0.050), (0, -HL + 0.030, zt + 0.050 - (PH + 0.050) / 2)), M["coat"])
    S.soften(lip, 0.005, 3, 30)
    parts.append(lip)
    # T-slot rails along both long sides of the deck, with sliding tie-down rings
    for sx in (-1, 1):
        x = sx * (HW - PW - 0.045)
        rl = S.obj(f"FT_Rail{sx}", S.box_bm((0.040, L - 2 * PW - 0.06, 0.010), (x, 0.0, ZD + 0.0035)), M["rail"])
        S.cut(rl, S.box_bm((0.012, L, 0.02), (x, 0, ZD + 0.010)), f"FT_RailSlot{sx}")
        S.soften(rl, 0.0015, 2, 30)
        parts.append(rl)
        parts.append(S.obj(f"FT_RailIn{sx}", S.box_bm((0.012, L - 2 * PW - 0.07, 0.001), (x, 0, ZD + 0.0025)), M["dark"]))
        for k, y in enumerate((-0.80, -0.05, 0.75)):
            base = S.obj(f"FT_TieBase{sx}{k}", S.rbox((0.034, 0.060, 0.010), (x, y, ZD + 0.0135), 0.008, 2, 6), M["steel"])
            S.soften(base, 0.0012, 2, 30)
            ring_ = P.ring(f"FT_TieRing{sx}{k}", 0.026, 0.019, 0.007, (0, 0, 0), M["steel"], round_=1.0)
            g = S.group(f"FT_TieRingG{sx}{k}", [ring_], (x - sx * 0.004, y, ZD + 0.020), (0, R(90 + 70 * sx), 0))
            parts.append(base)
    return parts


def lamps(M):
    """Round lamps in the rear end cap: tail (red), indicator (amber) and reverse (clear) each side."""
    parts = []
    yb = HL + 0.0005
    zc = ZD + 0.010 - PH / 2
    for sx in (-1, 1):
        for k, (dx, mat) in enumerate(((0.10, "red"), (0.19, "amber"), (0.28, "clear"))):
            x = sx * (HW - dx)
            # recess in the end cap (the outer two sit in the side extrusions' end faces)
            host = bpy.data.objects["FT_Rear"] if abs(x) < HW - PW - 0.032 else bpy.data.objects[f"FT_Side{sx}"]
            S.cut(host, S.cyl_bm(0.0305, 0.030, (x, yb, zc), "Y", 48), f"FT_LampCut{sx}{k}")
            bez = S.obj(f"FT_Bezel{sx}{k}", P._place(P.ring_bm(0.037, 0.030, 0.006, segs=48), (R(-90), 0, 0), (x, yb + 0.003, zc)),
                        M["rubber"])
            parts.append(bez)
            parts.append(S.obj(f"FT_Cup{sx}{k}", S.cyl_bm(0.031, 0.004, (x, yb - 0.013, zc), "Y", 48), M["lampback"]))
            lens = S.obj(f"FT_Lens{sx}{k}", S.lathe_bm([(0, 0), (0.030, 0), (0.030, 0.002), (0.024, 0.005), (0, 0.006)],
                                                       (0, 0, 0), 48), M[mat])
            lens.rotation_euler = (R(-90), 0, 0)
            lens.location = (x, yb - 0.010, zc)
            parts.append(lens)
    return parts


def underside(M):
    parts = []
    zb = 0.105                       # bearer top
    for sx in (-1, 1):
        b = S.obj(f"FT_Bearer{sx}", S.box_bm((0.090, L - 0.30, zb), (sx * 0.45, 0.02, zb / 2)), M["coat"])
        S.soften(b, 0.004, 3, 30)
        parts.append(b)
    for k in range(6):
        y = -HL + 0.20 + (L - 0.40) * k / 5
        c = S.obj(f"FT_Cross{k}", S.box_bm((W - 2 * PW - 0.004, 0.070, ZD - 0.030 - zb), (0, y, (ZD - 0.030 + zb) / 2)), M["coat"])
        S.soften(c, 0.003, 3, 30)
        parts.append(c)
    return parts


def wiring_panel(M):
    """Camper wiring panel on the rear face of the front lip, right-hand side."""
    parts = []
    x0, y0, z0 = HW - 0.32, -HL + 0.060, ZD + 0.060
    pnl = S.obj("FT_Panel", S.rbox((0.200, 0.016, 0.090), (x0, y0 + 0.008, z0), 0.010, 1, 6), M["panel"])
    S.soften(pnl, 0.0015, 2, 30)
    parts.append(pnl)
    for k, dx in enumerate((-0.055, 0.010)):
        sk = S.obj(f"FT_Socket{k}", S.lathe_bm([(0, 0), (0.022, 0), (0.022, 0.012), (0.019, 0.016), (0, 0.016)], (0, 0, 0), 40),
                   M["panel"])
        sk.rotation_euler = (R(-90), 0, 0)
        sk.location = (x0 + dx, y0 + 0.016, z0)
        S.sharpen(sk, 30)
        cap = S.obj(f"FT_SocketCap{k}", S.cyl_bm(0.017, 0.004, (x0 + dx, y0 + 0.034, z0), "Y", 40), M["rubber"])
        S.soften(cap, 0.001, 2, 30)
        parts += [sk, cap]
    sw = S.obj("FT_Switch", S.rbox((0.022, 0.014, 0.034), (x0 + 0.068, y0 + 0.022, z0), 0.004, 1, 4), M["dark"])
    parts.append(sw)
    return parts


def build_model():
    S.clear_product()
    M = mats()
    deck(M)
    lamps(M)
    underside(M)
    wiring_panel(M)
    # turned round: the camera sees the rear end cap with its lamps and the wiring panel on the lip
    top = [o for o in S.prod_coll().objects if o.parent is None]
    S.group("FT_Tray", top, (0, 0, 0), (0, 0, R(180)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.6)
    # a 2.4 m subject needs a bigger sweep than the default (the camera sees past its edges)
    bpy.data.objects.remove(bpy.data.objects["Studio_Sweep"], do_unlink=True)
    studio.build_sweep(width=30.0, depth=20.0, height=14.0, radius=3.0)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=20)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
