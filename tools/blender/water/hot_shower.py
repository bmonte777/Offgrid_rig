"""Heated camp shower, hero model (item: data/items/water/hot-shower.json).

Joolca HOTTAP Go: portable gas water heater with a 12 L tank, 495 x 350 x 180 mm (item), 1 lb propane
canister (about 15 showers each), 12 V, 1.5-3.5 L/min. Modelled as a rounded charcoal case 495 wide x
180 deep x 350 high with a moulded carry handle on top, a screw fill cap for the tank, a front control
panel (temperature and flow knobs with orange rings, a small lit temperature readout), a vent grille
for the burner, a 1 lb propane canister screwed into a brass regulator on the right side, and the
shower hose leading from the left side across the floor to the hand shower lying in front. The external
magnetic battery pack is sold separately and not shown. Case details, colours, the panel layout and the
canister colour are estimates, not the maker's drawing; no logos.

Built from scripted geometry (boxes.py tapered shell and gas-cylinder shell, shapes.py tubes and
lathes, materials.py plastics, rubber, brass and chrome). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/hot_shower.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
import bpy, bmesh
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, boxes as BX
for _m in (MAT, S, studio, SF, BX):
    importlib.reload(_m)

ITEM = "hot-shower"
R = math.radians
W, D, H = 0.495, 0.180, 0.350
HOSE_R = 0.0065


def mats():
    return {
        "case": MAT.plastic("HT_Case", "#2e3133", 0.46, 2200, 0.05, 0.06),
        "panel": MAT.plastic("HT_Panel", "#9aa0a4", 0.38, 2600, 0.03),
        "dark": MAT.plastic("HT_Dark", "#17191a", 0.42, 2600, 0.03),
        "knob": MAT.plastic("HT_Knob", "#232628", 0.36, 2600, 0.02),
        "orange": MAT.plastic("HT_Orange", "#e0692a", 0.36, 2600, 0.02),
        "rubber": MAT.rubber("HT_Rubber", "#1c1d1e", 0.82),
        "hose": MAT.rubber("HT_Hose", "#2a2c2e", 0.55),
        "glass": MAT.simple("HT_Glass", (0.01, 0.012, 0.014, 1), 0.08, coat=1.0),
        "lit": MAT.emissive("HT_Lit", "#ff9a3c", 6.0),
        "brass": MAT.metal("HT_Brass", "#c8a35a", 0.28),
        "chrome": MAT.metal("HT_Chrome", "#d8dadc", 0.12),
        "can": BX.painted_steel("HT_Can", "#2f5f8f", 0.36, 0.35, 0.08),
        "can_top": MAT.metal("HT_CanTop", "#b9bcbf", 0.3),
        "hole": MAT.simple("HT_Hole", (0.01, 0.01, 0.01, 1), 0.8),
        "nozzle": MAT.rubber("HT_Nozzle", "#2a2c2e", 0.6),
        "ink": MAT.simple("HT_Ink", MAT.srgb("#e8e9ea"), 0.5),
    }


def case(M):
    parts = []
    r = 0.045
    st = [(0.0, W - 0.024, D - 0.024, r - 0.012), (0.004, W - 0.010, D - 0.010, r - 0.005), (0.012, W, D, r),
          (H - 0.012, W, D, r), (H - 0.004, W - 0.010, D - 0.010, r - 0.005), (H, W - 0.024, D - 0.024, r - 0.012)]
    body = S.obj("HT_Body", BX.taper_box_bm(st, r, 10), M["case"])
    parts.append(body)
    # parting line round the case and rubber feet
    parts.append(S.obj("HT_Seam", BX.taper_box_bm([(H * 0.62 - 0.0008, W + 0.0006, D + 0.0006, r),
                                                   (H * 0.62 + 0.0008, W + 0.0006, D + 0.0006, r)], r, 10), M["dark"]))
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = S.obj(f"HT_Foot{sx}{sy}", S.cyl_bm(0.014, 0.006, (sx * (W / 2 - 0.05), sy * (D / 2 - 0.035), 0.002),
                                                     "Z", 32), M["rubber"])
            parts.append(f)
    # carry handle: a moulded bar on two posts, rubber grip in the middle
    for sx in (-1, 1):
        post = S.obj(f"HT_Post{sx}", S.rbox((0.040, 0.050, 0.040), (sx * 0.125, 0, H + 0.016), 0.012, 2, 6), M["case"])
        S.soften(post, 0.004, 3, 30)
        parts.append(post)
    bar = S.obj("HT_Bar", S.rbox((0.290, 0.034, 0.024), (0, 0, H + 0.046), 0.011, 0, 8), M["case"])
    S.soften(bar, 0.004, 3, 30)
    grip = S.obj("HT_Grip", S.rbox((0.170, 0.037, 0.027), (0, 0, H + 0.046), 0.012, 0, 8), M["rubber"])
    S.soften(grip, 0.003, 3, 30)
    parts += [bar, grip]
    for k in range(12):
        x = -0.077 + k * 0.014
        parts.append(S.obj(f"HT_GripRib{k}", S.box_bm((0.003, 0.038, 0.0015), (x, 0, H + 0.0598)), M["rubber"]))
    # tank fill cap, top left
    cap = BX.handwheel("HT_Cap", 0.036, 0.016, (-0.190, 0.005, H - 0.001), M["dark"], ribs=20)
    parts.append(cap)
    parts.append(S.obj("HT_CapSeat", S.cyl_bm(0.042, 0.003, (-0.190, 0.005, H - 0.0005), "Z", 64), M["dark"]))
    return parts


def front(M):
    parts = []
    yf = -D / 2
    # control panel recess, left of centre
    pnl = S.obj("HT_PanelPlate", S.rbox((0.250, 0.004, 0.150), (-0.070, yf - 0.0005, 0.200), 0.018, 1, 8), M["panel"])
    S.soften(pnl, 0.0012, 2, 30)
    parts.append(pnl)
    for k, x in enumerate((-0.140, 0.000)):
        z = 0.190
        ring = S.obj(f"HT_KnobRing{k}", S.cyl_bm(0.034, 0.004, (x, yf - 0.004, z), "Y", 64), M["orange"])
        S.sharpen(ring, 40)
        kn = S.obj(f"HT_Knob{k}", S.lathe_bm([(0, 0), (0.027, 0), (0.028, 0.004), (0.027, 0.020), (0.024, 0.024),
                                              (0, 0.0245)], (0, 0, 0), 64), M["knob"])
        kn.rotation_euler = (R(90), 0, 0)
        kn.location = (x, yf - 0.006, z)
        S.soften(kn, 0.0012, 2, 30)
        parts += [ring, kn]
        for i in range(24):
            a = 2 * math.pi * i / 24
            rib = S.obj(f"HT_KR{k}_{i}", S.box_bm((0.0024, 0.016, 0.0024), (0, 0, 0)), M["knob"], smooth=False)
            rib.location = (x + 0.0278 * math.cos(a), yf - 0.016, z + 0.0278 * math.sin(a))
            rib.rotation_euler = (0, -a, 0)
            parts.append(rib)
        ptr = S.obj(f"HT_Ptr{k}", S.box_bm((0.003, 0.002, 0.014), (x - 0.004 + k * 0.008, yf - 0.0306, z + 0.010)),
                    M["ink"])
        ptr.rotation_euler = (0, R(-20 + 40 * k), 0)
        parts.append(ptr)
        # tick marks round the knob
        for i in range(7):
            a = R(-135 + 45 * i)
            tk = S.obj(f"HT_Tick{k}_{i}", S.box_bm((0.0012, 0.0004, 0.005), (0, 0, 0)), M["ink"], smooth=False)
            tk.location = (x + 0.041 * math.sin(a), yf - 0.0027, z + 0.041 * math.cos(a))
            tk.rotation_euler = (0, a, 0)
            parts.append(tk)
    # temperature readout between the knobs, upper edge of the panel
    disp = S.obj("HT_Display", S.rbox((0.054, 0.002, 0.026), (-0.070, yf - 0.0030, 0.245), 0.004, 1, 6), M["glass"])
    parts.append(disp)
    digits = S.text("HT_Digits", "38°", "arialbd.ttf", 0.016, (-0.070, yf - 0.0042, 0.245), M["lit"], align="CENTER",
                    extrude=0.0001, facing="-Y", valign="CENTER")
    parts.append(digits)
    for k, (txt, x) in enumerate((("TEMP", -0.140), ("FLOW", 0.000))):
        parts.append(S.text(f"HT_Lab{k}", txt, "arialbd.ttf", 0.0075, (x, yf - 0.0028, 0.137), M["dark"],
                            align="CENTER", extrude=0.0001, facing="-Y", valign="CENTER"))
    # burner vent grille, right of the panel
    grl = S.obj("HT_Grille", S.rbox((0.110, 0.004, 0.170), (0.150, yf - 0.0005, 0.200), 0.014, 1, 8), M["dark"])
    parts.append(grl)
    for i in range(9):
        x = 0.110 + i * 0.010
        sl = S.obj(f"HT_Slot{i}", S.rbox((0.0045, 0.002, 0.140), (x, yf - 0.0023, 0.200), 0.0022, 1, 4), M["hole"])
        parts.append(sl)
    return parts


def canister(M):
    """1 lb propane canister lying on its side, screwed into a brass regulator on the right side."""
    parts = []
    xr = W / 2
    zc = 0.056
    reg = S.obj("HT_Reg", S.cyl_bm(0.016, 0.030, (xr + 0.013, -0.020, zc), "X", 40), M["brass"])
    S.soften(reg, 0.0012, 2, 30)
    nut = S.obj("HT_RegNut", S.hex_bm(0.019, 0.012, (0, 0, 0)), M["brass"])
    nut.rotation_euler = (0, R(90), 0)
    nut.location = (xr + 0.032, -0.020, zc)
    S.soften(nut, 0.0008, 2, 30)
    parts += [reg, nut]
    rc = 0.0545
    shell = S.obj("HT_CanShell", BX.bottle_body_bm(rc, 0.0, 0.150, 0.178, 0.014, dome=0.26, neck_h=0.010), M["can"])
    shell.rotation_euler = (0, R(-90), 0)
    shell.location = (xr + 0.226, -0.020, rc + 0.0005)
    top_ring = S.obj("HT_CanRing", BX.ring_wall_bm(0.026, 0.168, 0.186, 0.002, roll=0.0015), M["can_top"])
    top_ring.rotation_euler = shell.rotation_euler
    top_ring.location = shell.location
    foot = S.obj("HT_CanFoot", BX.ring_wall_bm(rc - 0.002, -0.006, 0.010, 0.0016, roll=0.0016), M["can_top"])
    foot.rotation_euler = shell.rotation_euler
    foot.location = shell.location
    parts += [shell, top_ring, foot]
    return parts


def shower_head(M, loc, rot_z):
    """Hand shower lying on its back: tapered handle and a round head tilted face-up."""
    parts = []
    L = 0.155
    handle = S.obj("HT_Handle", BX.bottle_body_bm(0.0145, 0.0, L - 0.010, L, 0.010, dome=0.4, neck_h=0.004), M["panel"])
    handle.rotation_euler = (0, R(90), 0)
    handle.location = (0, 0, 0.0155)
    hc = (L + 0.040, 0, 0.026)
    head = S.obj("HT_Head", S.lathe_bm([(0, 0), (0.040, 0), (0.046, 0.006), (0.047, 0.016), (0.044, 0.024),
                                        (0, 0.026)], (0, 0, 0), 72), M["panel"])
    head.rotation_euler = (0, R(-12), 0)
    head.location = (hc[0], 0, 0.0)
    face = S.obj("HT_Face", S.cyl_bm(0.038, 0.002, (0, 0, 0.0255), "Z", 72), M["chrome"])
    face.rotation_euler = head.rotation_euler
    face.location = head.location
    parts += [handle, head, face]
    for ring_r, n in ((0.010, 8), (0.019, 14), (0.028, 20)):
        for i in range(n):
            a = 2 * math.pi * i / n
            nz = S.obj(f"HT_Nz{ring_r}_{i}", S.cyl_bm(0.0018, 0.0014, (ring_r * math.cos(a), ring_r * math.sin(a), 0.027),
                                                       "Z", 12), M["nozzle"])
            nz.rotation_euler = head.rotation_euler
            nz.location = head.location
            parts.append(nz)
    # head tilted on its rim: lift the low side onto the floor
    for o in parts[1:]:
        o.location.z += 0.0
    return S.group("HT_ShowerHead", parts, loc, (0, 0, rot_z))


def hose(M):
    x0 = -W / 2
    pts = [(x0 + 0.004, -0.030, 0.095), (x0 - 0.022, -0.034, 0.095), (x0 - 0.050, -0.060, 0.050),
           (x0 - 0.055, -0.110, HOSE_R), (x0 - 0.010, -0.175, HOSE_R), (x0 + 0.100, -0.205, HOSE_R),
           (x0 + 0.180, -0.178, HOSE_R), (x0 + 0.250, -0.200, HOSE_R), (x0 + 0.300, -0.232, HOSE_R)]
    parts = [S.tube("HT_Hose", pts, HOSE_R, M["hose"], res=24, bevel_res=6)]
    fit = S.obj("HT_HoseFit", S.cyl_bm(0.011, 0.024, (x0 - 0.010, -0.030, 0.095), "X", 40), M["chrome"])
    S.soften(fit, 0.001, 2, 30)
    nut = S.obj("HT_HoseNut", S.hex_bm(0.013, 0.010, (0, 0, 0)), M["chrome"])
    nut.rotation_euler = (0, R(90), 0)
    nut.location = (x0 - 0.002, -0.030, 0.095)
    # water inlet on the same side, higher up
    inl = S.obj("HT_Inlet", S.cyl_bm(0.012, 0.022, (x0 - 0.008, 0.030, 0.150), "X", 40), M["dark"])
    parts += [fit, nut, inl]
    return parts


def build_model():
    S.clear_product()
    M = mats()
    case(M)
    front(M)
    canister(M)
    hose(M)
    shower_head(M, (-W / 2 + 0.300, -0.232, 0), R(-25))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=20)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
