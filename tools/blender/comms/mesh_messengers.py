"""Meshtastic mesh devices (868 MHz), hero model (item: data/items/comms/mesh-messengers.json).

The pick is the LILYGO T-Deck Plus. pick.dimensions_mm is null; the LILYGO wiki and Digitec
(one WebSearch) give 115 x 72 x 20 mm, and the external antenna is 203 mm long.
The T-Deck Plus stands on its long edge with the face toward the camera; its SMA antenna is
folded down on its swivel so it runs back and to the left behind the top edge (it would otherwise
triple the height).
One SenseCAP T1000-E card tracker (the "2-3 cards carried by family members" in the suggested
set) lies in front for scale and context; its size is an estimate (credit-card size, about
86 x 55 x 6.5 mm), not looked up.
Built from the product photos: T-Deck Plus in a black shell with a 2.8-inch screen (Meshtastic
message list), a trackball to the right of the screen, a compact backlit QWERTY keyboard
below, speaker slot on the left; T1000-E in matt black with a white button and a lanyard hole.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/mesh_messengers.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, radio as R
for _m in (MAT, S, studio, R):
    importlib.reload(_m)

ITEM = "mesh-messengers"
W, H, D = 0.115, 0.072, 0.020
ANT = 0.203
KEYS = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]


def mats():
    return {
        "shell": MAT.plastic("TD_Shell", "#1a1b1d", 0.45, 2600, 0.07),
        "bezel": MAT.plastic("TD_Bezel", "#111213", 0.35, 2600, 0.04),
        "glass": MAT.simple("TD_Glass", "#05070a", 0.06, coat=0.6),
        "scr_bg": MAT.emissive("TD_ScrBg", "#10161c", 0.6),
        "scr_bar": MAT.emissive("TD_ScrBar", "#67ea94", 2.0),
        "scr_txt": MAT.emissive("TD_ScrTxt", "#e8eef5", 2.6),
        "scr_dim": MAT.emissive("TD_ScrDim", "#8a96a3", 1.4),
        "bubble": MAT.emissive("TD_Bubble", "#24364a", 0.9),
        "key": MAT.plastic("TD_Key", "#232528", 0.4, 2600, 0.04),
        "keytxt": MAT.emissive("TD_KeyTxt", "#d9e2ea", 0.9),
        "ball": MAT.simple("TD_Ball", "#0c0d0e", 0.12, coat=0.6),
        "ant": MAT.rubber("TD_Ant", "#141516", 0.6),
        "nickel": MAT.metal("TD_Nickel", "#c3c5c7", 0.25),
        "card": MAT.plastic("TD_Card", "#1c1d1f", 0.55, 2600, 0.06),
        "white": MAT.plastic("TD_White", "#e9eaeb", 0.4, 2400, 0.04),
        "print": MAT.simple("TD_Print", "#c9ccd0", 0.5),
        "hole": MAT.simple("TD_Hole", (0.004, 0.004, 0.004, 1), 0.7),
    }


def tdeck(M):
    """Standing on its long edge, face toward -y, centred at x = 0."""
    p = []
    body = S.obj("TD_Body", S.rbox((W, D, H), (0, 0, H / 2), 0.008, 1, 10), M["shell"])
    S.soften(body, 0.002, 3, 30)
    p.append(body)
    fy = -D / 2 - 0.0002
    # screen (upper part), 2.8 inch: about 57 x 43 mm active
    sz = 0.047
    p.append(S.obj("TD_Bezel", S.rbox((0.068, 0.0008, 0.046), (-0.004, fy, sz), 0.003, 1, 6), M["bezel"]))
    p.append(S.obj("TD_Glass", S.box_bm((0.058, 0.0004, 0.040), (-0.004, fy - 0.0005, sz)), M["glass"]))
    ys = fy - 0.0008
    p.append(S.obj("TD_ScrBg", S.box_bm((0.0565, 0.0002, 0.0385), (-0.004, ys, sz)), M["scr_bg"]))
    p.append(S.obj("TD_Bar", S.box_bm((0.0565, 0.0002, 0.0050), (-0.004, ys - 0.0002, sz + 0.0167)), M["scr_bar"]))
    p.append(S.text("TD_Title", "LongFast", "segoeuib.ttf", 0.0030, (-0.031, ys - 0.0004, sz + 0.0156), M["bezel"]))
    msgs = [("Mum: at the lake, all good", -0.0285, 0.0098, False), ("Kids: back by 6", -0.0285, 0.0010, False),
            ("Camp: copy, dinner at 7", 0.0010, -0.0078, True)]
    for k, (t, x, dz, mine) in enumerate(msgs):
        p.append(S.obj(f"TD_Bub{k}", S.rbox((0.030, 0.0002, 0.0062), (x + 0.0145, ys - 0.0002, sz + dz + 0.0010), 0.0015,
                                            1, 4), M["scr_bar"] if mine else M["bubble"]))
        p.append(S.text(f"TD_Msg{k}", t, "segoeui.ttf", 0.0021, (x + 0.0012, ys - 0.0004, sz + dz), M["bezel"] if mine
                        else M["scr_txt"]))
    p.append(S.text("TD_Nodes", "4 nodes  |  868 MHz", "segoeui.ttf", 0.0019, (-0.031, ys - 0.0004, sz - 0.0175),
                    M["scr_dim"]))
    # trackball right of the screen, speaker slot left
    p.append(S.obj("TD_BallRing", S.cyl_bm(0.0055, 0.0008, (0.044, fy, sz), "Y", 40), M["bezel"]))
    p.append(S.obj("TD_Ball", S.cyl_bm(0.0040, 0.0035, (0.044, fy - 0.0010, sz), "Y", 40), M["ball"]))
    S.soften(p[-1], 0.0015, 3, 25)
    p.append(S.obj("TD_Spk", S.rbox((0.0025, 0.0006, 0.016), (-0.050, fy, sz), 0.0012, 1, 4), M["hole"]))
    # keyboard
    kw, kp = 0.0078, 0.0092
    for r, row in enumerate(KEYS):
        z = 0.0180 - r * 0.0060
        x0 = -(len(row) - 1) * kp / 2
        for i, ch in enumerate(row):
            x = x0 + i * kp
            p.append(S.soften(S.obj(f"TD_K{r}{i}", S.rbox((kw, 0.0015, 0.0048), (x, fy - 0.0005, z), 0.0012, 1, 4),
                                    M["key"]), 0.0004, 2, 35))
            p.append(S.text(f"TD_KT{r}{i}", ch, "segoeuib.ttf", 0.0022, (x, fy - 0.0013, z - 0.0008), M["keytxt"],
                            align="CENTER"))
    p.append(S.soften(S.obj("TD_Space", S.rbox((0.030, 0.0015, 0.0040), (0, fy - 0.0005, 0.0005 + 0.0002), 0.0012, 1, 4),
                            M["key"]), 0.0004, 2, 35))
    # SMA and antenna swung back on its swivel (top right, behind)
    ax = 0.046
    p.append(S.obj("TD_SMA", R.knurl_bm(0.0045, 0.007, (ax, 0.002, H + 0.0035), "Z", 24, 0.0003), M["nickel"]))
    p.append(S.soften(S.obj("TD_Knuckle", S.cyl_bm(0.0055, 0.011, (ax, 0.002, H + 0.0115), "X", 32), M["ant"]),
                      0.0012, 2, 35))
    return p


def antenna_blade(M, base, tilt, turn):
    """Antenna from the knuckle at `base`, leaning back by `tilt` from vertical, swung by `turn` about Z."""
    o = S.obj("TD_Ant", S.cyl_bm(0.0055, ANT - 0.016, (0, 0, (ANT - 0.016) / 2), "Z", 32, r2=0.0042), M["ant"])
    S.soften(o, 0.0015, 2, 30)
    tip = S.obj("TD_AntTip", S.cyl_bm(0.0042, 0.006, (0, 0, ANT - 0.016 + 0.003), "Z", 24, r2=0.002), M["ant"])
    S.group("TD_AntGrp", [o, tip], base, (-tilt, 0, turn))


def t1000e(M):
    """Card tracker lying flat, built at the origin."""
    p = []
    c = S.obj("TE_Card", S.rbox((0.086, 0.055, 0.0065), (0, 0, 0.00325), 0.006, 2, 8), M["card"])
    S.soften(c, 0.0018, 3, 30)
    S.cut(c, S.rbox((0.008, 0.004, 0.02), (-0.034, 0.020, 0), 0.0018, 2, 6), "TE_Lanyard_cut")
    p.append(c)
    p.append(S.soften(S.obj("TE_Btn", S.cyl_bm(0.0042, 0.0012, (0.030, -0.014, 0.0068), "Z", 32), M["white"]),
                      0.0005, 2, 35))
    p.append(S.text("TE_Logo", "SenseCAP", "bahnschrift.ttf", 0.0042, (-0.006, -0.002, 0.0066), M["print"],
                    align="CENTER", facing="+Z"))
    p.append(S.text("TE_Model", "T1000-E", "bahnschrift.ttf", 0.0030, (-0.006, -0.009, 0.0066), M["print"],
                    align="CENTER", facing="+Z"))
    return p


def build_model():
    S.clear_product()
    M = mats()
    rot = math.radians(-10)
    S.group("TD_Device", tdeck(M), (0.010, 0.020, 0), (0, 0, rot))
    c, s = math.cos(rot), math.sin(rot)
    bx, by = 0.010 + 0.046 * c - 0.002 * s, 0.020 + 0.046 * s + 0.002 * c
    antenna_blade(M, (bx, by, H + 0.0115), math.radians(80), math.radians(72))
    S.group("TE_Tracker", t1000e(M), (-0.055, -0.045, 0), (0, 0, math.radians(20)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.72, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
