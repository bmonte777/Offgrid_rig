"""Yaesu FTM-510DE dual-band mobile transceiver, hero model (item: data/items/comms/ham-mobile-radio.json).

Controller 156 x 64 x 59 mm (pick.dimensions_mm). The main unit is not given; estimated at
140 x 42 x 160 mm from the FTM-500 family photos. Shown as the set: the detachable controller
standing on its swivel bracket in front, the finned main unit lying behind it with the
controller cable between them, and the hand microphone on its curly cord.
Built from the Yaesu product photos: black controller with a wide colour display (two bands,
frequencies in white, band A active), a large DIAL/VOL knob at each end, a row of soft keys
under the display, power key and the YAESU wordmark; main unit with a die-cast heat-sink top,
cooling fan grille at the back and the speaker; microphone with grille, PTT and keypad.
Shared parts: radio.coil_cord / knob / grille.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/ham_mobile_radio.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, radio as R
for _m in (MAT, S, studio, R):
    importlib.reload(_m)

ITEM = "ham-mobile-radio"
CW, CH, CD = 0.156, 0.064, 0.059     # controller
MW, MH, MD = 0.140, 0.042, 0.160     # main unit (estimate)
TILT = math.radians(-12)             # controller tilted back on its bracket


def mats():
    return {
        "body": MAT.plastic("FT_Body", "#17181a", 0.45, 2600, 0.06),
        "face": MAT.plastic("FT_Face", "#1d1f21", 0.38, 2600, 0.05),
        "glass": MAT.simple("FT_Glass", "#05070a", 0.08, coat=0.5),
        "scr_bg": MAT.emissive("FT_ScrBg", "#0b1d3a", 0.8),
        "scr_hi": MAT.emissive("FT_ScrHi", "#163a6e", 1.2),
        "scr_txt": MAT.emissive("FT_ScrTxt", "#f4f7ff", 3.5),
        "scr_or": MAT.emissive("FT_ScrOr", "#ffae3b", 3.0),
        "scr_g": MAT.emissive("FT_ScrG", "#53ff8c", 2.5),
        "rubber": MAT.rubber("FT_Rubber", "#1a1b1c", 0.7),
        "cap": MAT.metal("FT_KnobCap", "#7d8186", 0.35),
        "print": MAT.simple("FT_Print", "#dde0e3", 0.5),
        "fin": MAT.powder_coat("FT_Fin", "#1c1d1f", 0.55),
        "hole": MAT.simple("FT_Hole", (0.004, 0.004, 0.004, 1), 0.7),
        "steel": MAT.metal("FT_Bracket", "#2a2b2d", 0.45),
        "cord": MAT.rubber("FT_Cord", "#141516", 0.45),
        "red": MAT.plastic("FT_Red", "#b3191c", 0.4, 2400, 0.05),
    }


def controller(M):
    """Controller head, front toward -y, bottom at z = 0, centred at x = 0."""
    p = []
    bm = S.rbox((CW, CD, CH), (0, CD / 2 - 0.004, CH / 2), 0.008, 1, 8)
    S.round_edges(bm, 0, 0.004, 3, pick=lambda e: e.verts[0].co.y < -0.003)
    body = S.obj("FT_CtrlBody", bm, M["body"])
    S.soften(body, 0.001, 2, 35)
    p.append(body)
    fy = -0.0045
    face = S.obj("FT_CtrlFace", S.rbox((CW - 0.006, 0.002, CH - 0.006), (0, fy, CH / 2), 0.006, 1, 8), M["face"])
    p.append(S.soften(face, 0.0006, 2, 35))
    y = fy - 0.0012
    # display
    dx, dz, dw, dh = 0.0, 0.037, 0.064, 0.034
    p.append(S.obj("FT_Glass", S.rbox((dw + 0.004, 0.0008, dh + 0.004), (dx, y, dz), 0.002, 1, 4), M["glass"]))
    ys = y - 0.0005
    p.append(S.obj("FT_ScrBg", S.box_bm((dw, 0.0002, dh), (dx, ys, dz)), M["scr_bg"]))
    p.append(S.obj("FT_ScrA", S.box_bm((dw - 0.002, 0.0002, 0.013), (dx, ys - 0.0002, dz + 0.0082)), M["scr_hi"]))
    for k, (freq, zz, mk) in enumerate((("145.500", dz + 0.0045, "scr_txt"), ("433.500", dz - 0.0095, "scr_txt"))):
        p.append(S.text(f"FT_Freq{k}", freq, "bahnschrift.ttf", 0.0095, (dx + 0.004, ys - 0.0004, zz), M[mk],
                        align="CENTER"))
        p.append(S.text(f"FT_Band{k}", "A" if k == 0 else "B", "segoeuib.ttf", 0.0042,
                        (dx - 0.028, ys - 0.0004, zz + 0.0005), M["scr_or"]))
    p.append(S.text("FT_Mode", "DN   C4FM", "segoeuib.ttf", 0.0026, (dx - 0.028, ys - 0.0004, dz + 0.0132),
                    M["scr_g"]))
    for i in range(6):
        p.append(S.obj(f"FT_SBar{i}", S.box_bm((0.0016, 0.0002, 0.0012 + i * 0.0005),
                                                (dx + 0.018 + i * 0.0023, ys - 0.0004, dz + 0.0135 + i * 0.00025)),
                       M["scr_txt"] if i < 4 else M["scr_hi"]))
    # soft keys under the display
    for i in range(6):
        x = -0.030 + i * 0.012
        p.append(S.soften(S.obj(f"FT_Key{i}", S.rbox((0.0090, 0.0025, 0.0050), (x, y - 0.0008, 0.0115), 0.0015, 1, 4),
                                M["rubber"]), 0.0005, 2, 35))
    # two DIAL/VOL knobs
    for k, sx in enumerate((-1, 1)):
        x = sx * 0.056
        p += R.knob(f"FT_Dial{k}", x, y - 0.007, 0.033, 0.0145, 0.012, M)
        p += R.knob(f"FT_Vol{k}", x, y - 0.0145, 0.033, 0.0080, 0.004, M, cap=False)
    p.append(S.soften(S.obj("FT_Pwr", S.rbox((0.0080, 0.0025, 0.0045), (-0.056, y - 0.0008, 0.0095), 0.0015, 1, 4),
                            M["rubber"]), 0.0005, 2, 35))
    p.append(S.text("FT_Logo", "YAESU", "bahnschrift.ttf", 0.0062, (0, y - 0.0001, 0.0575), M["print"], align="CENTER",
                    spacing=1.35))
    p.append(S.text("FT_ModelTxt", "FTM-510", "bahnschrift.ttf", 0.0034, (0.056, y - 0.0001, 0.0575), M["print"],
                    align="CENTER", spacing=1.2))
    p.append(S.text("FT_PwrTxt", "PWR", "segoeuib.ttf", 0.0022, (-0.056, y - 0.0001, 0.0140), M["print"],
                    align="CENTER"))
    return p


def ctrl_bracket(M):
    """Swivel bracket under the controller (built at the origin)."""
    p = []
    p.append(S.soften(S.obj("FT_BrFoot", S.rbox((0.070, 0.055, 0.004), (0, 0.020, 0.002), 0.008, 2, 6), M["steel"]),
                      0.0008, 2, 35))
    p.append(S.soften(S.obj("FT_BrNeck", S.rbox((0.030, 0.020, 0.016), (0, 0.025, 0.012), 0.004, 0, 6), M["steel"]),
                      0.0008, 2, 35))
    return p


def main_unit(M):
    """Main unit lying flat, front toward -y."""
    p = []
    body = S.obj("FT_Main", S.rbox((MW, MD, MH * 0.55), (0, 0, MH * 0.275), 0.004, 1, 6), M["body"])
    p.append(S.soften(body, 0.0008, 2, 35))
    base = MH * 0.55
    p.append(S.obj("FT_FinBase", S.box_bm((MW - 0.004, MD - 0.004, 0.003), (0, 0, base + 0.0015)), M["fin"]))
    for i in range(13):
        x = -MW / 2 + 0.008 + i * (MW - 0.016) / 12
        p.append(S.soften(S.obj(f"FT_Fin{i}", S.box_bm((0.0022, MD - 0.010, MH - base - 0.003),
                                                       (x, 0, base + 0.003 + (MH - base - 0.003) / 2)), M["fin"]),
                          0.0005, 2, 40))
    fy = -MD / 2
    p.append(S.text("FT_MainLogo", "YAESU", "bahnschrift.ttf", 0.0060, (-0.040, fy - 0.0001, 0.008), M["print"],
                    align="CENTER", spacing=1.3))
    # front sockets: controller and mic jacks
    for k, x in enumerate((0.020, 0.040)):
        p.append(S.obj(f"FT_Jack{k}", S.rbox((0.012, 0.002, 0.009), (x, fy - 0.0008, 0.012), 0.002, 1, 4), M["hole"]))
    return p


def mic(M):
    """Hand microphone lying face up, cord end toward +y."""
    p = []
    ml, mw, mt = 0.105, 0.056, 0.030
    body = S.obj("FT_MicBody", S.rbox((mw, ml, mt), (0, 0, mt / 2), 0.014, 2, 10), M["body"])
    S.soften(body, 0.005, 4, 30)
    p.append(body)
    p.append(R.grille("FT_Mic", 0, -0.025, mt + 0.0001, 0.034, 0.028, 0.0032, 0.0008, M["hole"], round_=True, axis="Z"))
    for r_ in range(4):
        for c_ in range(3):
            p.append(S.soften(S.obj(f"FT_MK{r_}{c_}", S.rbox((0.0085, 0.0055, 0.0018),
                                                            ((c_ - 1) * 0.0115, 0.004 + r_ * 0.0085, mt + 0.0007),
                                                            0.0015, 2, 4), M["rubber"]), 0.0004, 2, 35))
    p.append(S.soften(S.obj("FT_PTT", S.rbox((0.004, 0.040, 0.015), (-mw / 2 - 0.0015, -0.006, mt / 2), 0.0018, 1, 4),
                            M["rubber"]), 0.001, 2, 35))
    p.append(S.obj("FT_MicBoot", S.cyl_bm(0.0045, 0.014, (0, ml / 2 + 0.006, 0.010), "Y", 24, r2=0.003), M["cord"]))
    return p


def build_model():
    S.clear_product()
    M = mats()
    # main unit behind, slightly turned
    S.group("FT_MainGrp", main_unit(M), (0.045, 0.110, 0), (0, 0, math.radians(-8)))
    # controller on its bracket in front
    S.group("FT_BrGrp", ctrl_bracket(M), (-0.020, -0.020, 0), (0, 0, math.radians(-6)))
    S.group("FT_CtrlGrp", controller(M), (-0.020, -0.020, 0.020), (TILT, 0, math.radians(-6)))
    # controller cable: back of the head to the main unit's front jack
    S.tube("FT_CtrlCable", [(-0.020, 0.040, 0.035), (-0.015, 0.060, 0.010), (0.010, 0.025, 0.0025),
                            (0.040, 0.012, 0.0025), (0.051, 0.018, 0.006), (0.0535, 0.024, 0.012)], 0.0022, M["cord"])
    # power lead from the back of the main unit
    for k, (dx, mk) in enumerate(((-0.004, "red"), (0.004, "cord"))):
        S.tube(f"FT_Pwr{k}", [(0.010 + dx, 0.192, 0.012), (0.012 + dx, 0.215, 0.004), (0.000 + dx, 0.240, 0.0025),
                              (-0.040 + dx, 0.255, 0.0025)], 0.002, M[mk])
    # microphone in front-right, curly cord to the main unit's mic jack
    mx, my, mrot = 0.170, -0.070, math.radians(47)
    S.group("FT_MicGrp", mic(M), (mx, my, 0), (0, 0, mrot))
    ca, sa = math.cos(mrot), math.sin(mrot)
    bx, by = mx - 0.065 * sa, my + 0.065 * ca
    R.coil_cord("FT_Cord", [(bx, by, 0.010), (bx - 0.015, by + 0.016, 0.006), (0.078, -0.010, 0.008), (0.073, 0.022, 0.012)],
                14, 0.0045, 0.0013, M["cord"], lead=0.02)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.68, 0.76)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
