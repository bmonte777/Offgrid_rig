"""Shared alarm models for catalogue hero renders (added in B06): Ei Electronics Ei650 smoke alarm and
Ei208D carbon monoxide alarm, used by comms/smoke_co_alarms.py and sleep/co_alarm.py.

Each builder makes the device at the origin and returns a group empty you can place with loc / rot.
Sizes: Ei650 115 mm diameter x 50 mm (Aico product page, Rapid Online); Ei208D 120 x 105 x 40 mm
(Ei208D German datasheet).

    import sys, importlib
    sys.path.insert(0, "K:/Claude Projects/Offgrid Rig/tools/blender")
    import alarms as AL; importlib.reload(AL)
"""
import math
import materials as MAT
import shapes as S

VERT = (math.radians(90), 0, 0)


def mats(prefix):
    return {
        "white": MAT.plastic(f"{prefix}_White", "#e8e7e2", 0.45, 2800, 0.03),
        "white2": MAT.plastic(f"{prefix}_White2", "#dedcd5", 0.5, 2800, 0.03),
        "dark": MAT.simple(f"{prefix}_Dark", "#1a1a1a", 0.65),
        "grey": MAT.simple(f"{prefix}_Grey", "#8a8a88", 0.5),
        "ink": MAT.simple(f"{prefix}_Ink", "#202020", 0.5),
        "red": MAT.simple(f"{prefix}_Red", "#8e0f09", 0.5),
        "led_r": MAT.emissive(f"{prefix}_LedR", "#ff2a1a", 2.0),
        "led_g": MAT.simple(f"{prefix}_LedG", "#2f6e3a", 0.25, coat=0.6),
        "led_y": MAT.simple(f"{prefix}_LedY", "#b98a12", 0.25, coat=0.6),
        "lcd": MAT.simple(f"{prefix}_Lcd", "#a9ae9c", 0.35),
        "lens": MAT.clear_plastic(f"{prefix}_Lens", "#eef0f0", 0.05),
    }


def ei650(prefix, M, loc=(0, 0, 0), rot=VERT):
    """Ei650 optical smoke alarm, face toward +Z before `rot` (default: standing, face toward -Y)."""
    R = 0.0575
    o = []
    # mounting base and lower body
    o.append(S.obj(f"{prefix}_Base", S.lathe_bm([(0, 0), (0.0560, 0), (0.0575, 0.002), (0.0575, 0.014),
                                                  (0, 0.014)], segs=96), M["white2"]))
    # smoke chamber skirt: dark inner drum with radial white fins
    o.append(S.obj(f"{prefix}_Drum", S.cyl_bm(0.0490, 0.022, (0, 0, 0.025), "Z", 72), M["dark"]))
    n = 56
    for k in range(n):
        a = 2 * math.pi * k / n
        f = S.obj(f"{prefix}_Fin{k}", S.box_bm((0.0072, 0.0040, 0.022), (0.0520, 0, 0.025)), M["white"])
        f.rotation_euler = (0, 0, a)
        o.append(f)
    # domed face
    o.append(S.obj(f"{prefix}_Face", S.lathe_bm([(0, 0.035), (0.0560, 0.035), (0.0560, 0.038), (0.0530, 0.043),
                                                  (0.0440, 0.0465), (0.0250, 0.0480), (0, 0.0484)], segs=96),
                   M["white"]))
    # centre test button with the Ei mark and the red LED
    o.append(S.obj(f"{prefix}_Btn", S.lathe_bm([(0, 0.0470), (0.0175, 0.0470), (0.0180, 0.0490),
                                                 (0.0165, 0.0500), (0, 0.0503)], segs=72), M["white2"]))
    t = S.text(f"{prefix}_Logo", "Ei", "ariblk.ttf", 0.0110, (0, 0.0005, 0.0502), M["grey"], align="CENTER",
               facing="+Z", valign="CENTER")
    o.append(t)
    o.append(S.obj(f"{prefix}_Led", S.cyl_bm(0.0016, 0.0012, (0.0120, -0.0080, 0.0500), "Z", 20), M["led_r"]))
    t2 = S.text(f"{prefix}_Test", "PRESS TO TEST", "arialbd.ttf", 0.0030, (0, -0.0300, 0.0472), M["grey"],
                align="CENTER", facing="+Z", valign="CENTER")
    o.append(t2)
    # face sunk ring line
    o.append(S.obj(f"{prefix}_Ring", S.lathe_bm([(0.0300, 0.0478), (0.0310, 0.0478), (0.0310, 0.0481),
                                                  (0.0300, 0.0481)], segs=96), M["white2"]))
    return S.group(f"{prefix}_Grp", o, loc=loc, rot=rot)


def ei208d(prefix, M, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Ei208D CO alarm with LCD, standing on its bottom edge, face toward -Y."""
    W, H, D = 0.120, 0.105, 0.040
    o = []
    back = S.obj(f"{prefix}_Back", S.rbox((W, 0.012, H), (0, D / 2 - 0.006, H / 2), 0.016, 1, 12), M["white2"])
    S.soften(back, 0.0015, 2, 30)
    o.append(back)
    body = S.obj(f"{prefix}_Body", S.rbox((W - 0.004, D - 0.010, H - 0.004), (0, -0.003, H / 2), 0.015, 1, 12),
                 M["white"])
    S.soften(body, 0.0050, 4, 30)
    o.append(body)
    fy = -D / 2 + 0.002
    # side vent slots (both ends)
    for sx in (-1, 1):
        for k in range(7):
            o.append(S.obj(f"{prefix}_Slot{sx}{k}", S.rbox((0.0016, 0.020, 0.0030),
                                                          (sx * (W / 2 - 0.0028), -0.004, 0.028 + k * 0.0075),
                                                          0.0012, 0, 4), M["dark"]))
    # front vent slots under the button
    for k in range(9):
        x = (k - 4) * 0.0090
        o.append(S.obj(f"{prefix}_FSlot{k}", S.rbox((0.0022, 0.0016, 0.013), (x, fy - 0.0002, 0.023), 0.0010, 2, 4),
                       M["dark"]))
    # LCD window with segment digits
    o.append(S.obj(f"{prefix}_LcdFrame", S.rbox((0.046, 0.002, 0.024), (0, fy - 0.0004, 0.078), 0.003, 1, 6),
                   M["dark"]))
    o.append(S.plate(f"{prefix}_Lcd", 0.040, 0.018, (0, fy - 0.0016, 0.078), M["lcd"]))
    o.append(S.text(f"{prefix}_Ppm", "0", "bahnschrift.ttf", 0.0130, (0.004, fy - 0.0019, 0.0728), M["ink"],
                    align="RIGHT"))
    o.append(S.text(f"{prefix}_PpmU", "PPM", "arialbd.ttf", 0.0034, (0.008, fy - 0.0019, 0.0728), M["ink"]))
    o.append(S.text(f"{prefix}_Max", "PEAK", "arialbd.ttf", 0.0026, (-0.017, fy - 0.0019, 0.0832), M["ink"]))
    # test / hush button and LEDs
    btn = S.obj(f"{prefix}_Btn", S.cyl_bm(0.0095, 0.0030, (0, fy - 0.0008, 0.050), "Y", 48), M["white2"])
    S.soften(btn, 0.0010, 2, 30)
    o.append(btn)
    o.append(S.text(f"{prefix}_BtnT", "TEST / HUSH", "arialbd.ttf", 0.0026, (0, fy - 0.0024, 0.0490), M["grey"],
                    align="CENTER"))
    for k, (m, lab) in enumerate((("led_g", "POWER"), ("led_r", "ALARM"), ("led_y", "FAULT"))):
        x = (-0.042, 0.033, 0.042)[k]
        o.append(S.obj(f"{prefix}_Led{k}", S.cyl_bm(0.0018, 0.0012, (x, fy - 0.0006, 0.054), "Y", 20), M[m]))
    o.append(S.text(f"{prefix}_CO", "CO", "ariblk.ttf", 0.0090, (-0.040, fy - 0.0005, 0.073), M["red"],
                    align="CENTER"))
    o.append(S.text(f"{prefix}_Brand", "Ei", "ariblk.ttf", 0.0075, (0.040, fy - 0.0005, 0.074), M["grey"],
                    align="CENTER"))
    o.append(S.text(f"{prefix}_Model", "Ei208D", "arialbd.ttf", 0.0030, (0.040, fy - 0.0005, 0.0685), M["grey"],
                    align="CENTER"))
    o.append(S.text(f"{prefix}_Kind", "Carbon Monoxide Alarm", "arialbd.ttf", 0.0032, (0, fy - 0.0005, 0.0935),
                    M["grey"], align="CENTER"))
    return S.group(f"{prefix}_Grp", o, loc=loc, rot=rot)

