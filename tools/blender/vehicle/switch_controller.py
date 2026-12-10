"""Switch controller (lighting), hero model (item: data/items/vehicle/switch-controller.json).

Switch-Pros SP9100 class switch panel power system, 8 circuits, 12 V, about 2 kg with harnesses (item).
pick.dimensions_mm is null; sizes are estimates from product photos: keypad 142 x 66 x 24 mm with
eight square backlit buttons in two rows of four, on a short swivel stalk and dash foot; power module
178 x 114 x 44 mm, a black anodised aluminium extrusion with cooling fins on top, end caps and two
mounting ears. Shown as a set on the sweep: the keypad standing in front tilted back a little with
three channels lit, its thin cable running back to the module, the red battery-stud boot and a black
ground lead on the module end, and the output harness leaving through a grey multi-pin plug with
four sealed pigtails ending in two-pin connectors. Button icons are generic channel numbers and bars;
no logos.

Built from scripted geometry (shapes.py boxes, cylinders, text and tubes, materials.py anodised
aluminium, plastics, rubber and emissive). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/vehicle/switch_controller.py").read())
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

ITEM = "switch-controller"
R = math.radians
KW, KT, KH = 0.142, 0.024, 0.066       # keypad
MW, MD, MH = 0.178, 0.114, 0.044       # module (body height without fins)
KEY_C = (-0.070, -0.105)
MOD_C = (0.040, 0.060)
STALK_H = 0.040


def mats():
    return {
        "anod": MAT.anodised("SC_Anod", "#1b1c1e", 0.36),
        "black": MAT.plastic("SC_Black", "#141516", 0.48, 2600, 0.06),
        "btn": MAT.rubber("SC_Btn", "#1f2123", 0.62),
        "lit": MAT.emissive("SC_Lit", "#3f8cff", 9.0),
        "off": MAT.simple("SC_Off", MAT.srgb("#c8ccd0"), 0.45),
        "print": MAT.simple("SC_Print", MAT.srgb("#e6e8ea"), 0.5),
        "grey": MAT.plastic("SC_Grey", "#6d7175", 0.45, 2600, 0.04),
        "red": MAT.rubber("SC_Red", "#ac1a1d", 0.5),
        "cable": MAT.rubber("SC_Cable", "#141516", 0.55),
        "loom": MAT.rubber("SC_Loom", "#1a1b1c", 0.7),
        "steel": MAT.metal("SC_Steel", "#bfc2c5", 0.28),
        "copper": MAT.metal("SC_Copper", "#c98a5c", 0.3),
        "pin": MAT.plastic("SC_PinGrey", "#8c9196", 0.4, 2600, 0.03),
    }


def keypad(M):
    """Keypad facing -Y, front face at y = -KT, built with its bottom edge at z = 0 (raised by the stalk)."""
    parts = []
    bm = S.rbox((KW, KT, KH), (0, -KT / 2, KH / 2), 0.010, 1, 10)
    S.round_edges(bm, 0, 0.003, 3, pick=lambda e: e.verts[0].co.y < -KT + 1e-4)
    parts.append(S.soften(S.obj("SC_Keypad", bm, M["black"]), 0.0012, 3, 35))
    bez = S.obj("SC_Bezel", S.rbox((KW - 0.010, 0.0012, KH - 0.010), (0, -KT - 0.0004, KH / 2), 0.007, 1, 8), M["anod"])
    parts.append(bez)
    lit = (0, 2, 5)
    for i in range(8):
        col, row = i % 4, i // 4
        x = (col - 1.5) * 0.031
        z = KH / 2 + (0.5 - row) * 0.028
        b = S.obj(f"SC_Btn{i}", S.rbox((0.025, 0.004, 0.023), (x, -KT - 0.0028, z), 0.004, 1, 6), M["btn"])
        S.soften(b, 0.0012, 3, 30)
        bar = S.obj(f"SC_Bar{i}", S.box_bm((0.012, 0.0004, 0.0018), (x, -KT - 0.0049, z + 0.0065)),
                    M["lit"] if i in lit else M["off"])
        t = S.text(f"SC_Num{i}", str(i + 1), "segoeuib.ttf", 0.0075, (x, -KT - 0.0049, z - 0.0075), M["print"],
                   align="CENTER")
        parts += [b, bar, t]
    # swivel ball on the back
    parts.append(S.obj("SC_Ball", S.cyl_bm(0.010, 0.012, (0, 0.005, KH * 0.35), "Y", 40), M["black"]))
    return parts


def keypad_mount(M):
    parts = []
    foot = S.obj("SC_Foot", S.rbox((0.060, 0.050, 0.006), (0, 0.020, 0.003), 0.010, 2, 8), M["black"])
    S.soften(foot, 0.0015, 3, 30)
    stalk = S.obj("SC_Stalk", S.cyl_bm(0.008, STALK_H, (0, 0.022, STALK_H / 2 + 0.004), "Z", 32), M["black"])
    S.soften(stalk, 0.0012, 2, 30)
    parts += [foot, stalk]
    return parts


def module(M):
    parts = []
    body = S.obj("SC_Module", S.rbox((MW - 0.012, MD, MH), (0, 0, MH / 2), 0.008, 0, 8), M["anod"])
    S.soften(body, 0.0015, 3, 30)
    parts.append(body)
    nf = 9
    for k in range(nf):
        y = (k - (nf - 1) / 2) * (MD - 0.016) / (nf - 1)
        f = S.obj(f"SC_Fin{k}", S.rbox((MW - 0.030, 0.0035, 0.012), (0, y, MH + 0.006), 0.0015, 0, 4), M["anod"])
        S.soften(f, 0.0008, 2, 30)
        parts.append(f)
    for sx in (-1, 1):
        cap = S.obj(f"SC_Cap{sx}", S.rbox((0.008, MD + 0.004, MH + 0.004), (sx * (MW / 2 - 0.004), 0, MH / 2 + 0.001),
                                         0.009, 0, 8), M["black"])
        S.soften(cap, 0.0015, 3, 30)
        ear = S.obj(f"SC_Ear{sx}", S.rbox((0.018, 0.030, 0.005), (sx * (MW / 2 + 0.008), -MD / 2 + 0.022, 0.0025),
                                         0.005, 2, 6), M["black"])
        S.cut(ear, S.cyl_bm(0.0028, 0.02, (sx * (MW / 2 + 0.010), -MD / 2 + 0.022, 0.0025), "Z", 24), f"SC_EarHole{sx}_cut")
        parts += [cap, ear]
        for sy in (-1, 1):
            for sz in (0.012, MH - 0.010):
                parts.append(S.obj(f"SC_Screw{sx}{sy}{sz}", S.cyl_bm(0.0026, 0.0012, (sx * MW / 2, sy * (MD / 2 - 0.010), sz),
                                                                     "X", 16), M["steel"]))
    # right end: battery stud with red boot, ground stud; left end: harness plug and keypad socket
    xe = MW / 2 + 0.001
    boot = S.obj("SC_Boot", S.cyl_bm(0.011, 0.022, (xe + 0.011, -0.022, 0.024), "X", 40, r2=0.008), M["red"])
    S.soften(boot, 0.002, 2, 30)
    gstud = S.obj("SC_GndStud", S.cyl_bm(0.004, 0.012, (xe + 0.006, 0.022, 0.024), "X", 16), M["steel"])
    gnut = S.obj("SC_GndNut", S.hex_bm(0.0075, 0.006, (xe + 0.004, 0.022, 0.024), "X"), M["steel"])
    lug = S.obj("SC_GndLug", S.rbox((0.003, 0.016, 0.022), (xe + 0.0085, 0.022, 0.016), 0.005, 0, 6), M["copper"])
    parts += [boot, gstud, gnut, lug]
    plug = S.obj("SC_Plug", S.rbox((0.030, 0.064, 0.026), (-xe - 0.015, 0.010, 0.022), 0.005, 0, 6), M["grey"])
    S.soften(plug, 0.0015, 3, 30)
    lock = S.obj("SC_PlugLock", S.rbox((0.012, 0.050, 0.004), (-xe - 0.012, 0.010, 0.036), 0.0015, 0, 4), M["pin"])
    ksock = S.obj("SC_KeySock", S.cyl_bm(0.0075, 0.012, (-xe - 0.006, -0.036, 0.022), "X", 32), M["black"])
    parts += [plug, lock, ksock]
    return parts


def build_model():
    S.clear_product()
    M = mats()
    kp = S.group("SC_KeyFace", keypad(M), (0, 0, STALK_H + 0.004), (R(-12), 0, 0))
    S.group("SC_KeyGrp", keypad_mount(M) + [kp], (KEY_C[0], KEY_C[1], 0), (0, 0, R(-10)))
    S.group("SC_ModGrp", module(M), (MOD_C[0], MOD_C[1], 0), (0, 0, R(8)))
    bpy.context.view_layer.update()
    # keypad cable: from the swivel ball down the stalk, across the floor into the module socket
    b = bpy.data.objects["SC_Ball"].matrix_world.translation
    s = bpy.data.objects["SC_KeySock"].matrix_world.translation
    cr = 0.0022
    S.tube("SC_KeyCable", [(b.x, b.y + 0.010, b.z), (b.x + 0.004, b.y + 0.030, b.z - 0.030), (b.x + 0.006, b.y + 0.050, cr),
                           (s.x - 0.060, s.y - 0.040, cr), (s.x - 0.030, s.y - 0.006, cr + 0.006),
                           (s.x - 0.008, s.y, s.z)], cr, M["cable"])
    # battery lead from the red boot, ground lead from the lug
    bt = bpy.data.objects["SC_Boot"].matrix_world.translation
    S.tube("SC_BattLead", [(bt.x + 0.008, bt.y, bt.z), (bt.x + 0.026, bt.y - 0.004, 0.014), (bt.x + 0.040, bt.y - 0.025, 0.0045),
                           (bt.x + 0.048, bt.y - 0.070, 0.0045), (bt.x + 0.034, bt.y - 0.110, 0.0045)], 0.0045, M["red"])
    lx, ly = bt.x + 0.029, bt.y - 0.124
    ferr = S.obj("SC_BattFerrule", S.cyl_bm(0.0050, 0.014, (0, 0, 0), "Y", 24), M["copper"])
    ring = S.obj("SC_BattLug", S.rbox((0.016, 0.018, 0.0016), (0, -0.015, -0.0034), 0.007, 2, 8), M["copper"])
    S.cut(ring, S.cyl_bm(0.0042, 0.01, (0, -0.017, -0.0034), "Z", 24), "SC_BattLugHole_cut")
    S.group("SC_BattLugG", [ferr, ring], (lx, ly + 0.004, 0.005), (0, 0, R(-20)))
    lg = bpy.data.objects["SC_GndLug"].matrix_world.translation
    S.tube("SC_GndLead", [(lg.x + 0.002, lg.y, lg.z - 0.008), (lg.x + 0.030, lg.y + 0.010, 0.010),
                          (lg.x + 0.060, lg.y + 0.030, 0.004), (lg.x + 0.100, lg.y + 0.040, 0.004)], 0.004, M["cable"])
    # output harness: loom from the plug splitting into four pigtails with two-pin plugs
    pg = bpy.data.objects["SC_Plug"].matrix_world.translation
    S.tube("SC_Loom", [(pg.x - 0.014, pg.y, pg.z), (pg.x - 0.040, pg.y + 0.004, 0.012), (pg.x - 0.070, pg.y + 0.020, 0.008),
                       (pg.x - 0.095, pg.y + 0.045, 0.008)], 0.008, M["loom"])
    ends = [(-0.205, 0.175), (-0.235, 0.140), (-0.250, 0.095), (-0.230, 0.050)]
    for k, (ex, ey) in enumerate(ends):
        S.tube(f"SC_Pig{k}", [(pg.x - 0.092, pg.y + 0.045 + (k - 1.5) * 0.004, 0.008),
                              (pg.x - 0.115, pg.y + 0.055 + (k - 1.5) * 0.020, 0.004), (ex + 0.025, ey, 0.003),
                              (ex, ey, 0.003)], 0.003, M["cable"])
        con = S.obj(f"SC_Con{k}", S.rbox((0.026, 0.014, 0.012), (0, 0, 0), 0.003, 0, 4), M["grey"])
        S.soften(con, 0.001, 2, 30)
        cap = S.obj(f"SC_ConLock{k}", S.box_bm((0.010, 0.010, 0.002), (0.002, 0, 0.0065)), M["pin"])
        g = S.group(f"SC_ConG{k}", [con, cap], (ex - 0.010, ey, 0.006),
                    (0, 0, math.atan2(ey - ends[k][1], 0.025) + R(180) * 0))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=30)
    studio.fit_frame(0.76, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
