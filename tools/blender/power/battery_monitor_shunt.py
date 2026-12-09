"""Victron SmartShunt 500A hero model (item: data/items/power/battery-monitor-shunt.json).

120 x 54 x 46 mm (L x W x H), lying on its base. Built from the Victron product photos: black
moulded base, tinned-copper shunt pads at both ends on raised pedestals with M10 studs, washers
and nuts, blue cover over the electronics in the middle with the label print on top
(wordmark, SmartShunt, 500A / 50mV), VE.Direct port and the two-pole Vbatt / aux terminal on
the front. Shared parts: victron.py.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/battery_monitor_shunt.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, victron as V
for _m in (MAT, S, studio, V):
    importlib.reload(_m)

ITEM = "battery-monitor-shunt"
L, W, H = 0.120, 0.054, 0.046
COVER_H = 0.034          # top of the blue cover; the studs reach the full 46 mm
COVER_X = 0.036          # half length of the blue cover
PAD_Z = 0.021            # top of the copper pads


def build_model():
    S.clear_product()
    M = V.mats()
    # black base plate with rounded corners
    bm = S.round_edges(S.box_bm((L, W, 0.012), (0, 0, 0.006)), 2, 0.006, 6)
    S.soften(S.obj("Shunt_Base", bm, M["black"]), 0.0012)
    # raised pedestals carrying the copper pads, one each end
    for side in (-1, 1):
        cx = side * (L / 2 - (L / 2 - COVER_X) / 2)
        ln = L / 2 - COVER_X
        bm = S.round_edges(S.box_bm((ln - 0.002, W - 0.010, PAD_Z - 0.003 - 0.010), (cx, 0, 0.010 + (PAD_Z - 0.013) / 2)), 2, 0.004, 6)
        S.soften(S.obj(f"Shunt_Pedestal_{side}", bm, M["black"]), 0.0008)
        bm = S.round_edges(S.box_bm((ln - 0.004, 0.032, 0.003), (cx, 0, PAD_Z - 0.0015)), 2, 0.003, 6)
        S.soften(S.obj(f"Shunt_Pad_{side}", bm, M["tinned"]), 0.0004, 2)
        V.stud(f"Shunt_Stud_{side}", (cx, 0, PAD_Z), 0.005, H - PAD_Z, M)
        # pedestal print: which side is which
        S.text(f"Shunt_Side_{side}", "BATTERY MINUS" if side < 0 else "SYSTEM MINUS", "segoeuib.ttf", 0.0026,
               (cx, -(W - 0.010) / 2 - 0.0003, 0.0125), M["print"], align="CENTER", spacing=1.05)
    # blue electronics cover
    bm = S.box_bm((2 * COVER_X, W, COVER_H - 0.010), (0, 0, 0.010 + (COVER_H - 0.010) / 2))
    S.round_edges(bm, 2, 0.006, 6)
    S.round_edges(bm, 0, 0.007, 6, pick=lambda e: e.verts[0].co.z > 0.025)
    cov = S.soften(S.obj("Shunt_Cover", bm, M["blue_pl"]), 0.001, 2, 30)
    # VE.Direct port and aux terminal on the front face
    fy = -W / 2
    port = S.obj("Shunt_PortFrame", S.rbox((0.014, 0.002, 0.008), (-0.016, fy - 0.0005, 0.020), 0.001, 1, 4), M["black"])
    S.obj("Shunt_PortHole", S.box_bm((0.011, 0.0006, 0.005), (-0.016, fy - 0.0016, 0.020)), M["hole"], smooth=False)
    S.text("Shunt_PortTxt", "VE.Direct", "segoeuib.ttf", 0.0022, (-0.016, fy - 0.0002, 0.0139), M["print"], align="CENTER")
    blk = S.soften(S.obj("Shunt_Terminal", S.rbox((0.014, 0.006, 0.010), (0.014, fy - 0.002, 0.020), 0.001, 1, 4), M["black"]), 0.0005)
    for k, x in enumerate((0.0105, 0.0175)):
        V.screw(f"Shunt_TermScrew_{k}", (x, fy - 0.0049, 0.0215), 0.0016, M["screw"], slot_mat=M["hole"])
    S.text("Shunt_TermTxt", "Vbatt+   Aux", "segoeuib.ttf", 0.0019, (0.014, fy - 0.0002, 0.0139), M["print"], align="CENTER")
    # label print on top
    tz = COVER_H + 0.0001
    V.logo("Shunt_Logo", -COVER_X + 0.006, 0.013, tz, 0.0058, M["print"], facing="+Z")
    S.text("Shunt_Name", "SmartShunt", "seguisb.ttf", 0.0110, (-COVER_X + 0.006, -0.003, tz), M["print"], facing="+Z")
    S.text("Shunt_Rating", "500A / 50mV", "segoeuib.ttf", 0.0058, (-COVER_X + 0.006, -0.015, tz), M["print"], facing="+Z")
    V.led("Shunt_Led", (COVER_X - 0.008, 0.016, tz), 0.0012, M["led_b"], axis="+Z")


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.25)
    build_model()
    studio.frame_camera((L, W, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
