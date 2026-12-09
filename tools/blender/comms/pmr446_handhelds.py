"""Motorola TLKR T92 H2O PMR446 walkie-talkies, hero model (item: data/items/comms/pmr446-handhelds.json).

pick.dimensions_mm is null. Farnell's spec sheet and Decathlon (one WebSearch) give
178 x 61 x 38 mm (H x W x D) including the antenna. The item is four radios bought as two twin
packs; the twin pack is the product, so the render shows one pair (per DESIGN.md).
Built from the Motorola product photos: yellow front shell over a black rubber-armoured rear
body, stubby black antenna on the top left, round speaker grille, small backlit LCD, black
rubber keys (menu, up/down, call), MOTOROLA wordmark, large black PTT on the left side.
Shared parts: radio.grille.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/pmr446_handhelds.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, radio as R
for _m in (MAT, S, studio, R):
    importlib.reload(_m)

ITEM = "pmr446-handhelds"
W, D = 0.061, 0.038
HB = 0.140                     # body height; the antenna takes the rest of the 178 mm
ANT = 0.178 - HB


def mats():
    return {
        "yellow": MAT.plastic("TK_Yellow", "#e6b800", 0.42, 2400, 0.05),
        "black": MAT.rubber("TK_Black", "#18191a", 0.72),
        "dark": MAT.plastic("TK_Dark", "#1b1c1e", 0.45, 2600, 0.06),
        "glass": MAT.simple("TK_Glass", "#1a2420", 0.15, coat=0.3),
        "lcd": MAT.emissive("TK_Lcd", "#b9e8a6", 1.6),
        "seg": MAT.simple("TK_Seg", "#11160f", 0.5),
        "hole": MAT.simple("TK_Hole", (0.004, 0.004, 0.004, 1), 0.7),
        "print": MAT.simple("TK_Print", "#1a1b1c", 0.5),
        "white": MAT.simple("TK_White", "#e6e8ea", 0.5),
    }


def radio(prefix, M):
    """One radio standing, front toward -y, centred at the origin."""
    p = []
    rear = S.obj(f"{prefix}_Rear", S.rbox((W, D - 0.006, HB), (0, 0.003, HB / 2), 0.014, 1, 10), M["black"])
    S.soften(rear, 0.003, 3, 30)
    front = S.obj(f"{prefix}_Front", S.rbox((W - 0.006, 0.016, HB - 0.010), (0, -D / 2 + 0.008, HB / 2 + 0.002), 0.012, 1, 10),
                  M["yellow"])
    S.soften(front, 0.004, 4, 30)
    p += [rear, front]
    fy = -D / 2 - 0.0001
    # speaker: dark round pad with holes
    p.append(S.obj(f"{prefix}_SpkPad", S.cyl_bm(0.019, 0.0008, (0, fy, 0.102), "Y", 64), M["dark"]))
    p.append(R.grille(f"{prefix}_Spk", 0, 0.102, fy - 0.0005, 0.032, 0.032, 0.0034, 0.0009, M["hole"], round_=True))
    p.append(S.text(f"{prefix}_Logo", "MOTOROLA", "bahnschrift.ttf", 0.0050, (0, fy - 0.0001, 0.0745), M["print"],
                    align="CENTER", spacing=1.25))
    # LCD
    p.append(S.obj(f"{prefix}_LcdFrame", S.rbox((0.036, 0.0010, 0.020), (0, fy - 0.0002, 0.058), 0.003, 1, 6), M["dark"]))
    p.append(S.obj(f"{prefix}_Lcd", S.box_bm((0.030, 0.0004, 0.014), (0, fy - 0.0008, 0.058)), M["lcd"]))
    p.append(S.text(f"{prefix}_Ch", "8", "segoeuib.ttf", 0.0095, (0.008, fy - 0.0012, 0.0535), M["seg"], align="CENTER"))
    p.append(S.text(f"{prefix}_Code", "12", "segoeuib.ttf", 0.0042, (-0.007, fy - 0.0012, 0.0535), M["seg"],
                    align="CENTER"))
    # keys
    p.append(S.soften(S.obj(f"{prefix}_Menu", S.cyl_bm(0.0065, 0.003, (0, fy - 0.0012, 0.036), "Y", 40), M["black"]),
                      0.001, 2, 35))
    for k, sx in enumerate((-1, 1)):
        p.append(S.soften(S.obj(f"{prefix}_Arrow{k}", S.rbox((0.010, 0.0025, 0.007), (sx * 0.016, fy - 0.0010, 0.036),
                                                            0.0025, 1, 6), M["black"]), 0.0008, 2, 35))
    p.append(S.soften(S.obj(f"{prefix}_Call", S.rbox((0.022, 0.0025, 0.006), (0, fy - 0.0010, 0.022), 0.0028, 1, 6),
                            M["black"]), 0.0008, 2, 35))
    p.append(S.text(f"{prefix}_H2O", "T92 H2O", "bahnschrift.ttf", 0.0036, (0, fy - 0.0001, 0.0105), M["print"],
                    align="CENTER", spacing=1.2))
    # left side PTT, top antenna and on/off knob
    p.append(S.soften(S.obj(f"{prefix}_PTT", S.rbox((0.004, 0.022, 0.036), (-W / 2 - 0.0015, -0.002, 0.080), 0.003, 0, 6),
                            M["black"]), 0.001, 2, 35))
    ax = -0.016
    p.append(S.soften(S.obj(f"{prefix}_AntBase", S.cyl_bm(0.0085, 0.008, (ax, 0.002, HB + 0.002), "Z", 40), M["black"]),
                      0.0015, 2, 35))
    p.append(S.soften(S.obj(f"{prefix}_Ant", S.cyl_bm(0.0068, ANT - 0.004, (ax, 0.002, HB + ANT / 2 + 0.002), "Z", 40,
                                                     r2=0.0058), M["black"]), 0.003, 3, 30))
    p.append(S.soften(S.obj(f"{prefix}_Knob", S.cyl_bm(0.0075, 0.010, (0.014, 0.002, HB + 0.003), "Z", 32), M["black"]),
                      0.0015, 2, 35))
    return p


def build_model():
    S.clear_product()
    M = mats()
    S.group("TK_A", radio("TK_A", M), (-0.038, -0.010, 0), (0, 0, math.radians(-12)))
    S.group("TK_B", radio("TK_B", M), (0.042, 0.035, 0), (0, 0, math.radians(14)))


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
