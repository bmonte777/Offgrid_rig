"""Scanstrut flush-socket family (Flip Pro / Ventura) shared by the B02 socket renders.

One family look, built from the Scanstrut product photos: a black moulded rounded-rectangle bezel
(60.3 x 68 mm, the Ventura face size), a shallow rounded-square recess holding the socket insert,
a hinged black cover with a grey rubber seal shown flipped open above the bezel, the SCANSTRUT
wordmark printed under the recess, and the threaded body with its large panel nut and two
flying leads behind the bezel.

    import scanstrut as SS
    SS.socket("Sock", "12v", depth=0.058)        # kind: "12v", "anderson" or "usbc"

The bezel stands on the floor at the origin, front face toward -Y at y = -T.
"""
import math
import materials as MAT, shapes as S

W, H, T = 0.0603, 0.068, 0.0065      # bezel width, height, thickness
REC = 0.044                          # recess (and cover) size
ZC = 0.039                           # recess centre height
BRAND = "bahnschrift.ttf"


def mats():
    return {
        "black": MAT.plastic("SS_Black", "#141516", 0.42, 2600, 0.06),
        "black_in": MAT.plastic("SS_BlackInner", "#0d0e0f", 0.55, 2600, 0.05),
        "seal": MAT.rubber("SS_Seal", "#4a4d50", 0.8),
        "print": MAT.simple("SS_Print", "#e9ebed", 0.5),
        "nickel": MAT.metal("SS_Nickel", "#c3c5c7", 0.25),
        "brass": MAT.metal("SS_Brass", "#c9a764", 0.3),
        "copper": MAT.metal("SS_Copper", "#c9825a", 0.3),
        "nut": MAT.plastic("SS_Nut", "#1a1b1c", 0.5, 2600, 0.06),
        "thread": MAT.threaded("SS_Thread", "#1c1d1e", 0.5, 0.0018, "Y"),
        "grey": MAT.plastic("SS_Grey", "#6b6e70", 0.5, 2400, 0.06),
        "red": MAT.plastic("SS_WireRed", "#a3161a", 0.35, 2400, 0.03),
        "wblack": MAT.plastic("SS_WireBlack", "#121314", 0.35, 2400, 0.03),
        "hole": MAT.simple("SS_Hole", (0.003, 0.003, 0.003, 1), 0.7),
        "led_b": MAT.emissive("SS_LedBlue", "#3a8bff", 6),
    }


def _bezel(prefix, M, hole_bm):
    bm = S.rbox((W, T, H), (0, -T / 2, H / 2), 0.0095, 1, 10)
    bez = S.obj(f"{prefix}_Bezel", bm, M["black"])
    # shallow recess for the cover, then the socket opening through it
    S.cut(bez, S.rbox((REC, 0.004, REC), (0, -T - 0.0005, ZC), 0.007, 1, 8), f"{prefix}_Recess_cut")
    if hole_bm:
        S.cut(bez, hole_bm, f"{prefix}_Hole_cut")
    S.soften(bez, 0.0012, 3, 35)
    S.text(f"{prefix}_Brand", "SCANSTRUT", BRAND, 0.0042, (0, -T - 0.0002, 0.0072), M["print"],
           align="CENTER", spacing=1.18)
    return bez


def _cover(prefix, M, open_deg):
    """Hinged cover, hinge along X at the top of the recess; open_deg 0 = closed."""
    import bpy
    cw, ch, ct = REC - 0.002, REC - 0.002, 0.0048
    hz = ZC + REC / 2 + 0.0015
    # build closed, hanging below the hinge at the origin, then rotate about the hinge
    parts = []
    bm = S.rbox((cw, ct, ch), (0, -ct / 2 - 0.0002, -ch / 2 - 0.001), 0.0065, 1, 8)
    cov = S.soften(S.obj(f"{prefix}_Cover", bm, M["black"]), 0.0010, 3, 35)
    parts.append(cov)
    seal = S.obj(f"{prefix}_CoverSeal", S.rbox((cw - 0.006, 0.0015, ch - 0.006),
                                              (0, 0.0005, -ch / 2 - 0.001), 0.005, 1, 8), M["seal"])
    parts.append(seal)
    # finger tab at the free edge
    tab = S.soften(S.obj(f"{prefix}_CoverTab", S.rbox((0.014, ct + 0.0025, 0.004),
                                                     (0, -ct / 2 - 0.0012, -ch - 0.0028), 0.0018, 2, 6),
                         M["black"]), 0.0006, 2, 35)
    parts.append(tab)
    # hinge knuckles on the bezel
    for sx in (-1, 1):
        S.soften(S.obj(f"{prefix}_Knuckle_{sx}", S.cyl_bm(0.0024, 0.009, (sx * 0.0135, -T - 0.0016, hz), "X", 24),
                       M["black"]), 0.0005, 2, 35)
    S.obj(f"{prefix}_Pin", S.cyl_bm(0.0024, 0.017, (0, -T - 0.0016, hz), "X", 24), M["black"])
    for p in parts:
        p.location = (0, -T - 0.0016, hz)
        p.rotation_euler = (-math.radians(open_deg), 0, 0)
    return parts


def _insert_12v(prefix, M):
    r = 0.0108
    # raised collar, nickel sleeve, brass centre contact and side springs
    S.soften(S.obj(f"{prefix}_Collar", S.cyl_bm(r + 0.0035, 0.002, (0, -T + 0.0005, ZC), "Y", 48), M["black"]),
             0.0006, 2, 35)
    S.cut(bpy_obj(f"{prefix}_Collar"), S.cyl_bm(r + 0.0012, 0.01, (0, -T, ZC), "Y", 48), f"{prefix}_CollarHole_cut")
    sl = S.obj(f"{prefix}_Sleeve", S.cyl_bm(r + 0.0012, 0.031, (0, -T - 0.0008 + 0.0155, ZC), "Y", 48), M["nickel"])
    S.cut(sl, S.cyl_bm(r - 0.0006, 0.040, (0, 0.006, ZC), "Y", 48), f"{prefix}_SleeveIn_cut")
    S.soften(sl, 0.0004, 2, 35)
    S.obj(f"{prefix}_Floor", S.cyl_bm(r - 0.0006, 0.001, (0, 0.024, ZC), "Y", 40), M["black_in"])
    S.soften(S.obj(f"{prefix}_Tip", S.cyl_bm(0.0028, 0.006, (0, 0.021, ZC), "Y", 24), M["brass"]), 0.0008, 2, 35)
    for sx in (-1, 1):
        S.obj(f"{prefix}_Spring_{sx}", S.box_bm((0.0012, 0.012, 0.004), (sx * (r - 0.0012), 0.008, ZC)), M["nickel"])
    S.text(f"{prefix}_Volt", "12V", BRAND, 0.0034, (0.0175, -T - 0.0002 + 0.0015, ZC - 0.0185),
           M["print"], align="CENTER")
    return S.cyl_bm(r + 0.0012, 0.02, (0, -T, ZC), "Y", 48)


def _insert_anderson(prefix, M):
    # grey SB50 housing face: two contact cavities side by side, copper flat contacts inside
    hw, hh = 0.032, 0.020
    hs = S.soften(S.obj(f"{prefix}_SB50", S.rbox((hw, 0.030, hh), (0, -T + 0.017, ZC), 0.0025, 1, 6), M["grey"]),
                  0.0006, 2, 35)
    for sx in (-1, 1):
        S.cut(hs, S.rbox((0.0125, 0.03, 0.0135), (sx * 0.0074, -T - 0.002, ZC), 0.0012, 1, 4), f"{prefix}_Cav_{sx}_cut")
        S.obj(f"{prefix}_CavBack_{sx}", S.box_bm((0.0125, 0.001, 0.0135), (sx * 0.0074, 0.006, ZC)), M["black_in"])
        S.obj(f"{prefix}_Contact_{sx}", S.box_bm((0.008, 0.016, 0.0012),
                                                 (sx * 0.0074, -0.002, ZC - 0.0040)), M["copper"])
    # mould ridges each side of the housing (the Anderson "hood")
    S.text(f"{prefix}_Volt", "50A", BRAND, 0.0034, (0.0175, -T - 0.0002 + 0.0015, ZC - 0.0185),
           M["print"], align="CENTER")
    return S.rbox((hw, 0.02, hh), (0, -T, ZC), 0.0025, 1, 6)


def _insert_usbc(prefix, M):
    # round port boss with a lit ring, a USB-C receptacle in the middle
    S.soften(S.obj(f"{prefix}_Boss", S.cyl_bm(0.0115, 0.0035, (0, -T + 0.0012, ZC), "Y", 64), M["black"]),
             0.0008, 2, 35)
    ring = S.obj(f"{prefix}_Ring", S.cyl_bm(0.0092, 0.0004, (0, -T - 0.0007, ZC), "Y", 64), M["led_b"])
    S.cut(ring, S.cyl_bm(0.0082, 0.002, (0, -T - 0.0007, ZC), "Y", 64), f"{prefix}_RingIn_cut")
    sw, sh = 0.0090, 0.0034
    shell = S.obj(f"{prefix}_Shell", S.rbox((sw, 0.007, sh), (0, -T + 0.002, ZC), sh / 2 - 0.00001, 1, 10), M["nickel"])
    S.cut(shell, S.rbox((sw - 0.0006, 0.01, sh - 0.0006), (0, -T + 0.001, ZC), sh / 2 - 0.0003, 1, 10),
          f"{prefix}_ShellIn_cut")
    S.obj(f"{prefix}_PortBack", S.box_bm((sw, 0.0005, sh), (0, -T + 0.005, ZC)), M["hole"])
    S.obj(f"{prefix}_Tongue", S.box_bm((0.0066, 0.004, 0.0007), (0, -T + 0.0028, ZC)), M["black_in"])
    S.text(f"{prefix}_Volt", "100W", BRAND, 0.0034, (0.0170, -T - 0.0002 + 0.0015, ZC - 0.0185),
           M["print"], align="CENTER")
    return None


def bpy_obj(name):
    import bpy
    return bpy.data.objects[name]


def socket(prefix, kind, depth, open_deg=150, leads=True):
    """Whole socket. depth = overall depth front of bezel to back of body (m)."""
    M = mats()
    hole = {"12v": _insert_12v, "anderson": _insert_anderson, "usbc": _insert_usbc}[kind](prefix, M)
    _bezel(prefix, M, hole)
    _cover(prefix, M, open_deg)
    # threaded body and panel nut behind the bezel
    blen = depth - T
    S.obj(f"{prefix}_Body", S.cyl_bm(0.0155, blen - 0.004, (0, (blen - 0.004) / 2, ZC), "Y", 48), M["thread"])
    S.soften(S.obj(f"{prefix}_BodyCap", S.cyl_bm(0.0145, 0.004, (0, blen - 0.002, ZC), "Y", 48), M["nut"]),
             0.0008, 2, 35)
    nut = S.obj(f"{prefix}_Nut", S.cyl_bm(0.0235, 0.007, (0, 0.012, ZC), "Y", 12), M["nut"])
    S.cut(nut, S.cyl_bm(0.0156, 0.02, (0, 0.012, ZC), "Y", 48), f"{prefix}_NutIn_cut")
    S.soften(nut, 0.0008, 2, 25)
    if leads:
        for k, (mat, dx) in enumerate((("red", -0.0045), ("wblack", 0.0045))):
            y0 = blen
            pts = [(dx, y0 - 0.002, ZC), (dx, y0 + 0.012, ZC - 0.002), (dx * 1.6, y0 + 0.026, ZC * 0.40),
                   (dx * 2.2 + 0.003 * k, y0 + 0.045, 0.0018), (dx * 2.6 + 0.006 * k, y0 + 0.070, 0.0018)]
            S.tube(f"{prefix}_Lead_{k}", pts, 0.0018, M[mat])
            S.obj(f"{prefix}_Ferrule_{k}", S.cyl_bm(0.0012, 0.008, (dx * 2.6 + 0.006 * k, y0 + 0.074, 0.0018), "Y", 16),
                  M["nickel"])
    return M
