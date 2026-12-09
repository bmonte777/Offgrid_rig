"""texdev / Tigerexped remote-control switch panel 12/24 V, 6 ports, hero model
(item: data/items/power/switch-panel.json).

pick.dimensions_mm is null and one WebSearch did not find the sizes (the manual's figures are in
images). Estimated from the Tigerexped product photos and similar 6-gang keypad kits: keypad
110 x 56 x 13 mm, relay/fuse box 130 x 90 x 36 mm.
Built from the product photos: matt black IP67 keypad with six round rubber buttons (2 x 3)
with backlit rings and channel numbers, one cable from the keypad to the relay box; black relay
box with a smoked clear lid with an open fuse well holding the six blade fuses, red M6 battery stud and the output
lead grommet. Two channels are shown switched on.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/switch_panel.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "switch-panel"
KW, KT, KH = 0.110, 0.013, 0.056      # keypad
BW, BD, BH = 0.130, 0.090, 0.036      # relay box
BOX_C = (0.030, 0.085)                # relay box centre (x, y)
KEY_C = (-0.035, -0.040)              # keypad centre (x, y)


def mats():
    return {
        "black": MAT.plastic("SP_Black", "#161718", 0.5, 2600, 0.07),
        "rubber": MAT.rubber("SP_Rubber", "#1c1d1e", 0.7),
        "smoke": MAT.clear_plastic("SP_Smoke", "#5d6166", 0.08),
        "print": MAT.simple("SP_Print", "#e9ebed", 0.5),
        "ring_on": MAT.emissive("SP_RingOn", "#3d8bff", 7),
        "ring_off": MAT.simple("SP_RingOff", "#c9ccd0", 0.4),
        "red": MAT.plastic("SP_Red", "#b3191c", 0.4, 2400, 0.05),
        "steel": MAT.metal("SP_Steel", "#b9bcbf", 0.3),
        "copper": MAT.metal("SP_Copper", "#c9825a", 0.3),
        "relay": MAT.plastic("SP_Relay", "#26282a", 0.45, 2400, 0.05),
        "cable": MAT.rubber("SP_Cable", "#141516", 0.55),
        "pcb": MAT.simple("SP_Pcb", "#1d3b2a", 0.5),
        "fuse": [MAT.plastic(f"SP_Fuse{i}", c, 0.25, 2400, 0.02) for i, c in
                 enumerate(("#d6c21a", "#2a6fd1", "#d6c21a", "#c22222", "#2a6fd1", "#d6c21a"))],
    }


def group(name, objs, loc, rot):
    e = bpy.data.objects.new(name, None)
    S.prod_coll().objects.link(e)
    for o in objs:
        o.parent = e
    e.location = loc
    e.rotation_euler = rot
    return e


def keypad(M):
    """Upright keypad, front toward -Y at y = -KT, bottom on the floor, centred at x = 0."""
    parts = []
    bm = S.rbox((KW, KT, KH), (0, -KT / 2, KH / 2), 0.012, 1, 10)
    S.round_edges(bm, 0, 0.003, 3, pick=lambda e: e.verts[0].co.y < -KT + 1e-4)
    parts.append(S.soften(S.obj("SP_Keypad", bm, M["black"]), 0.0012, 3, 35))
    on = (0, 3)
    for i in range(6):
        col, row = i % 3, i // 3
        x = (col - 1) * 0.030
        z = KH / 2 + (0.5 - row) * 0.024
        parts.append(S.soften(S.obj(f"SP_Btn_{i}", S.cyl_bm(0.0092, 0.0032, (x, -KT - 0.0012, z), "Y", 48),
                                    M["rubber"]), 0.0012, 3, 30))
        ring = S.obj(f"SP_Ring_{i}", S.cyl_bm(0.0068, 0.0004, (x, -KT - 0.0030, z), "Y", 48),
                     M["ring_on"] if i in on else M["ring_off"])
        S.cut(ring, S.cyl_bm(0.0058, 0.002, (x, -KT - 0.0030, z), "Y", 48), f"SP_RingIn_{i}_cut")
        parts.append(ring)
        t = S.text(f"SP_Num_{i}", str(i + 1), "segoeuib.ttf", 0.0062, (x, -KT - 0.0029, z - 0.0022), M["print"],
                   align="CENTER")
        parts.append(t)
    # cable leaving the back
    parts.append(S.obj("SP_Gland", S.cyl_bm(0.004, 0.008, (0, 0.004, KH * 0.5), "Y", 24), M["black"]))
    return parts


def relay_box(M):
    """Relay / fuse box lying flat, centred at the origin."""
    parts = []
    bm = S.rbox((BW, BD, BH - 0.006), (0, 0, (BH - 0.006) / 2), 0.008, 2, 8)
    parts.append(S.soften(S.obj("SP_Box", bm, M["black"]), 0.0015, 3, 35))
    # mounting ears
    for sx in (-1, 1):
        ear = S.obj(f"SP_Ear_{sx}", S.rbox((0.014, 0.024, 0.004), (sx * (BW / 2 + 0.006), 0, 0.002), 0.004, 2, 6),
                    M["black"])
        S.cut(ear, S.cyl_bm(0.0025, 0.02, (sx * (BW / 2 + 0.007), 0, 0.002), "Z", 24), f"SP_EarHole_{sx}_cut")
        parts.append(ear)
    # lid with an open fuse well along the front: six blade fuses, channel numbers, print
    lid = S.obj("SP_Lid", S.rbox((BW - 0.006, BD - 0.006, 0.0065), (0, 0, BH - 0.0033), 0.006, 2, 8), M["black"])
    S.cut(lid, S.rbox((0.112, 0.020, 0.02), (0, -0.022, BH), 0.003, 2, 6), "SP_Well_cut")
    parts.append(S.soften(lid, 0.0012, 3, 35))
    zt = BH - 0.0066
    parts.append(S.obj("SP_WellFloor", S.box_bm((0.112, 0.020, 0.001), (0, -0.022, zt)), M["relay"]))
    for i in range(6):
        x = -0.045 + i * 0.018
        parts.append(S.soften(S.obj(f"SP_Fuse_{i}", S.rbox((0.0045, 0.0105, 0.0105), (x, -0.022, zt + 0.0055), 0.0008, 2, 4),
                                    M["fuse"][i]), 0.0004, 2, 35))
        parts.append(S.text(f"SP_FNum_{i}", f"{i + 1}", "segoeuib.ttf", 0.0042, (x, -0.0055, BH + 0.0001),
                            M["print"], align="CENTER", facing="+Z"))
    S.text("SP_LidTxt", "6-WAY  SWITCHBOX  12/24V", "segoeuib.ttf", 0.0050, (0, 0.012, BH + 0.0001), M["print"],
           align="CENTER", facing="+Z", spacing=1.1)
    S.text("SP_LidTxt2", "10A / CH", "segoeui.ttf", 0.0042, (0, 0.024, BH + 0.0001), M["print"],
           align="CENTER", facing="+Z")
    parts += [bpy.data.objects["SP_LidTxt"], bpy.data.objects["SP_LidTxt2"]]
    # battery stud (red cap) and earth stud on the front edge
    for k, (x, mat) in enumerate(((0.042, "red"), (0.058, "black"))):
        parts.append(S.soften(S.obj(f"SP_StudBoot_{k}", S.cyl_bm(0.0065, 0.010, (x, -BD / 2 - 0.006, 0.012), "Y", 32),
                                    M[mat]), 0.0012, 2, 35))
    # output lead bundle grommet on the left end
    parts.append(S.soften(S.obj("SP_Grommet", S.cyl_bm(0.0085, 0.010, (-BW / 2 - 0.004, -0.010, 0.014), "X", 32),
                                M["black"]), 0.001, 2, 35))
    return parts


def build_model():
    S.clear_product()
    M = mats()
    group("SP_KeypadGrp", keypad(M), (KEY_C[0], KEY_C[1], 0), (0, 0, math.radians(-8)))
    group("SP_BoxGrp", relay_box(M), (BOX_C[0], BOX_C[1], 0), (0, 0, math.radians(-12)))
    # keypad cable: from the back of the keypad over to the box
    kx, ky = KEY_C
    a = math.radians(-8)
    bx, by = kx + 0.008 * math.sin(-a), ky + 0.008 * math.cos(a)
    S.tube("SP_KeyCable", [(bx, by, KH * 0.5), (bx + 0.003, by + 0.018, KH * 0.42), (bx - 0.010, by + 0.040, 0.0025),
                           (-0.075, 0.085, 0.0025), (-0.060, 0.120, 0.0025), (-0.030, 0.138, 0.010)], 0.0025, M["cable"])
    # output wires from the grommet
    gx = BOX_C[0] - (BW / 2 + 0.008) * math.cos(math.radians(-12))
    gy = BOX_C[1] - (BW / 2 + 0.008) * math.sin(math.radians(-12)) - 0.010
    for k in range(3):
        S.tube(f"SP_Out_{k}", [(gx, gy + (k - 1) * 0.003, 0.014), (gx - 0.020, gy + 0.004 + k * 0.006, 0.006),
                               (gx - 0.045, gy + 0.020 + k * 0.012, 0.0015), (gx - 0.060, gy + 0.045 + k * 0.012, 0.0015)],
               0.0015, [M["red"], M["black"], M["red"]][k])


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    studio.frame_camera((0.20, 0.20, 0.06), fill=0.72)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
