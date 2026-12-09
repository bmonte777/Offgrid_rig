"""President Bill II+ compact CB radio, hero model (item: data/items/comms/cb-radio.json).

102 x 25 x 100 mm (pick.dimensions_mm: W x H x D), with its hand microphone on a curly cord.
One WebSearch for the look: retailer copy describes the Bill II as a phone-sized, DIN-style
body with a large 7-colour LCD, a front-mounted microphone socket and a quick-release bracket.
Built from the President product photos: slim black body with a ribbed top, front bezel with the
LCD (channel 19, AM, backlit pale blue here), a volume/squelch rotary knob on the right, two
small keys and the round microphone socket on the left; power lead and SO-239 antenna socket
at the back. The microphone lies in front: black body with grille slots, PTT on the side and
UP/DN keys, curly cord to the front socket.
Shared parts: radio.coil_cord / knob / grille.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/cb_radio.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, radio as R
for _m in (MAT, S, studio, R):
    importlib.reload(_m)

ITEM = "cb-radio"
W, H, D = 0.102, 0.025, 0.100
Z0 = 0.002                         # feet
RADIO_ROT = math.radians(-14)


def mats():
    return {
        "body": MAT.powder_coat("CB_Body", "#1b1c1e", 0.5),
        "bezel": MAT.plastic("CB_Bezel", "#141516", 0.45, 2600, 0.05),
        "glass": MAT.simple("CB_Glass", "#0b1620", 0.15, coat=0.3),
        "lcd": MAT.emissive("CB_Lcd", "#a9dcff", 3.0),
        "lcd_dim": MAT.emissive("CB_LcdDim", "#5a8fb5", 1.2),
        "rubber": MAT.rubber("CB_Rubber", "#1a1b1c", 0.7),
        "cap": MAT.metal("CB_KnobCap", "#8e9296", 0.35),
        "nickel": MAT.metal("CB_Nickel", "#c3c5c7", 0.25),
        "print": MAT.simple("CB_Print", "#dfe2e5", 0.5),
        "hole": MAT.simple("CB_Hole", (0.004, 0.004, 0.004, 1), 0.7),
        "mic": MAT.plastic("CB_Mic", "#111213", 0.62, 2400, 0.07),
        "cord": MAT.rubber("CB_Cord", "#141516", 0.45),
        "red": MAT.plastic("CB_Red", "#b3191c", 0.4, 2400, 0.05),
    }


def radio(M):
    p = []
    body = S.obj("CB_Body", S.rbox((W, D - 0.004, H), (0, 0.002, Z0 + H / 2), 0.003, 1, 6), M["body"])
    S.soften(body, 0.0007, 2, 35)
    p.append(body)
    for i in range(9):                            # ribs on the top
        x = -0.040 + i * 0.010
        p.append(S.soften(S.obj(f"CB_Rib_{i}", S.rbox((0.0035, 0.070, 0.0016), (x, 0.012, Z0 + H + 0.0006), 0.0008, 1, 4),
                                M["body"]), 0.0004, 2, 35))
    fy = -D / 2
    bz = Z0 + H / 2
    bez = S.obj("CB_Bezel", S.rbox((W + 0.001, 0.005, H + 0.001), (0, fy + 0.0005, bz), 0.0035, 1, 8), M["bezel"])
    S.soften(bez, 0.0008, 2, 35)
    p.append(bez)
    y = fy - 0.002
    # LCD
    p.append(S.obj("CB_Glass", S.rbox((0.044, 0.001, 0.0150), (0.002, y - 0.0002, bz), 0.0012, 1, 4), M["glass"]))
    p.append(S.text("CB_Ch", "19", "segoeuib.ttf", 0.0125, (0.006, y - 0.0008, bz - 0.0048), M["lcd"], align="CENTER"))
    p.append(S.text("CB_Mode", "AM", "segoeuib.ttf", 0.0040, (-0.014, y - 0.0008, bz + 0.0022), M["lcd"]))
    p.append(S.text("CB_Band", "EU", "segoeuib.ttf", 0.0032, (-0.014, y - 0.0008, bz - 0.0040), M["lcd_dim"]))
    for i in range(5):                            # signal bars
        p.append(S.obj(f"CB_Bar_{i}", S.box_bm((0.0016, 0.0004, 0.0014 + i * 0.0006),
                                                (0.016 + i * 0.0024, y - 0.0008, bz - 0.0050 + (0.0014 + i * 0.0006) / 2)),
                       M["lcd"] if i < 4 else M["lcd_dim"]))
    # knob, keys, mic socket
    p += R.knob("CB_Knob", 0.038, y - 0.004, bz, 0.0088, 0.008, M)
    for i, z in enumerate((bz + 0.0042, bz - 0.0042)):
        p.append(S.soften(S.obj(f"CB_Key_{i}", S.rbox((0.0070, 0.002, 0.0048), (-0.028, y - 0.0005, z), 0.0012, 1, 4),
                                M["rubber"]), 0.0004, 2, 35))
    p.append(S.text("CB_KeyTxt0", "CH", "segoeuib.ttf", 0.0020, (-0.0225, y + 0.0004, bz + 0.0034), M["print"]))
    p.append(S.text("CB_KeyTxt1", "F", "segoeuib.ttf", 0.0020, (-0.0225, y + 0.0004, bz - 0.0050), M["print"]))
    sock = S.obj("CB_Sock", S.cyl_bm(0.0062, 0.003, (-0.041, y - 0.0005, bz), "Y", 40), M["nickel"])
    p.append(sock)
    p.append(S.soften(S.obj("CB_MicPlug", S.cyl_bm(0.0058, 0.012, (-0.041, y - 0.0080, bz), "Y", 40), M["mic"]),
                      0.0008, 2, 35))
    p.append(S.text("CB_Brand", "PRESIDENT", "bahnschrift.ttf", 0.0042, (0.002, y + 0.0004, bz + 0.0089), M["print"],
                    align="CENTER", spacing=1.3))
    p.append(S.text("CB_Model", "BILL II", "bahnschrift.ttf", 0.0030, (0.038, y + 0.0004, bz - 0.0118), M["print"],
                    align="CENTER", spacing=1.2, valign="BOTTOM"))
    # back: SO-239 and power lead
    by = D / 2
    p.append(S.obj("CB_SO239", S.cyl_bm(0.008, 0.010, (0.030, by + 0.005, bz), "Y", 32), M["nickel"]))
    for k, (dx, mk) in enumerate(((-0.003, "red"), (0.003, "cord"))):
        p.append(S.tube(f"CB_Pwr_{k}", [(-0.030 + dx, by, bz), (-0.031 + dx, by + 0.014, bz - 0.006),
                                        (-0.036 + dx * 2, by + 0.024, 0.0018), (-0.052 + dx * 3, by + 0.034, 0.0018)],
                        0.0018, M[mk]))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(S.obj(f"CB_Foot_{sx}{sy}", S.cyl_bm(0.004, Z0, (sx * 0.040, sy * 0.038, Z0 / 2), "Z", 20),
                           M["rubber"]))
    return p


def mic(M):
    """Hand microphone lying face up, cord end toward +y, built at the origin."""
    p = []
    ml, mw, mt = 0.092, 0.054, 0.028
    bm = S.rbox((mw, ml, mt), (0, 0, mt / 2), 0.012, 2, 10)
    body = S.obj("CB_MicBody", bm, M["mic"])
    S.soften(body, 0.004, 4, 30)
    p.append(body)
    p.append(R.grille("CB_Mic", 0, -0.016, mt + 0.0001, 0.034, 0.030, 0.0032, 0.0008, M["hole"], round_=True,
                      axis="Z"))
    for i, (lab, yy) in enumerate((("UP", 0.020), ("DN", 0.031))):
        p.append(S.soften(S.obj(f"CB_MicKey_{i}", S.rbox((0.012, 0.007, 0.002), (0, yy, mt + 0.0008), 0.0015, 2, 4),
                                M["rubber"]), 0.0005, 2, 35))
        p.append(S.text(f"CB_MicTxt_{i}", lab, "segoeuib.ttf", 0.0025, (0.0105, yy - 0.001, mt + 0.0002), M["print"],
                        facing="+Z"))
    p.append(S.soften(S.obj("CB_PTT", S.rbox((0.004, 0.034, 0.014), (-mw / 2 - 0.0015, -0.004, mt / 2), 0.0018, 1, 4),
                            M["rubber"]), 0.001, 2, 35))
    p.append(S.obj("CB_MicBoot", S.cyl_bm(0.0045, 0.014, (0, ml / 2 + 0.006, 0.010), "Y", 24, r2=0.003), M["cord"]))
    return p


def build_model():
    S.clear_product()
    M = mats()
    rx, ry = 0.035, 0.040
    S.group("CB_Radio", radio(M), (rx, ry, 0), (0, 0, RADIO_ROT))
    mx, my, mrot = -0.125, -0.075, math.radians(-72)
    S.group("CB_Mic", mic(M), (mx, my, 0), (0, 0, mrot))
    # curly cord: mic boot -> front socket
    ca, sa = math.cos(mrot), math.sin(mrot)
    bx, by = mx - 0.059 * sa, my + 0.059 * ca                  # boot end (local y = +0.059)
    c, s = math.cos(RADIO_ROT), math.sin(RADIO_ROT)
    lx, ly = -0.041, -D / 2 - 0.016
    sx_, sy_ = rx + lx * c - ly * s, ry + lx * s + ly * c      # mic plug at the socket
    R.coil_cord("CB_Cord", [(bx, by, 0.010), (bx + 0.035, by + 0.004, 0.006), (sx_ - 0.012, sy_ - 0.045, 0.006),
                            (sx_, sy_, Z0 + H / 2)], 16, 0.0045, 0.0013, M["cord"], lead=0.015)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.4)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.72, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
