"""Victron MultiPlus-II 12/3000/120-32 hero model (item: data/items/power/inverter-charger.json).

275 x 546 x 147 mm (W x H x D), standing upright as wall-mounted. Built from the Victron
product photos: blue powder-coated steel cover with rounded vertical edges, louvred vents in
both sides, label print top left (wordmark, MultiPlus-II, 12/3000/120-32, 230V), dark LED
panel with status LEDs and labels top right, black plastic base with vent slits and two cover
screws (the cable glands underneath are hidden as it stands on the floor). Shared parts: victron.py.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/inverter_charger.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, victron as V
for _m in (MAT, S, studio, V):
    importlib.reload(_m)

ITEM = "inverter-charger"
W, H, D = 0.275, 0.546, 0.147
BASE_H = 0.058
FRONT = -D / 2 - 0.0027      # face of the front cover panel


def build_model():
    S.clear_product()
    M = V.mats()
    # blue cover
    bm = S.box_bm((W, D, H - BASE_H + 0.004), (0, 0, BASE_H - 0.004 + (H - BASE_H + 0.004) / 2))
    S.round_edges(bm, 2, 0.016, 8)
    S.round_edges(bm, 0, 0.010, 6, pick=lambda e: e.verts[0].co.z > H - 0.02)
    cov = S.obj("MP_Cover", bm, M["blue"])
    # louvres in both sides, two banks
    for side in (-1, 1):
        for zc in (0.17, 0.43):
            specs = [((0.02, 0.085, 0.0035), (side * W / 2, 0.006, zc + k * 0.0085 - 0.042)) for k in range(11)]
            S.cut(cov, V.boxes_bm(specs), f"MP_Louvre_cut_{side}_{zc}")
    S.soften(cov, 0.0015, 2, 30)
    # inner dark backing behind the louvres
    for side in (-1, 1):
        S.obj(f"MP_LouvreBack_{side}", S.box_bm((0.002, 0.09, 0.36), (side * (W / 2 - 0.006), 0.006, 0.30)), M["hole"], smooth=False)
    # black base
    bm = S.box_bm((W - 0.006, D - 0.006, BASE_H), (0, 0.001, BASE_H / 2))
    S.round_edges(bm, 2, 0.014, 8)
    base = S.soften(S.obj("MP_Base", bm, M["black"]), 0.0015, 2, 30)
    fy = -(D - 0.006) / 2 + 0.001
    specs = [((0.004, 0.002, 0.026), (-0.075 + k * 0.0095, fy - 0.0009, BASE_H * 0.5)) for k in range(17)]
    S.obj("MP_BaseVents", V.boxes_bm(specs), M["hole"], smooth=False)
    for sx in (-1, 1):
        V.screw(f"MP_BaseScrew_{sx}", (sx * 0.112, fy - 0.0016, BASE_H * 0.5), 0.0042, M["screw"], slot_mat=M["hole"])
    # front cover panel, 3 mm proud, with its own rounded edges (the seam reads as a steel cover)
    bm = S.box_bm((W - 0.026, 0.003, H - BASE_H - 0.030), (0, -D / 2 - 0.0015 + 0.0003, BASE_H + 0.012 + (H - BASE_H - 0.030) / 2))
    S.round_edges(bm, 1, 0.010, 6)
    S.soften(S.obj("MP_FrontPanel", bm, M["blue"]), 0.0012, 3, 30)
    # label print
    fy = FRONT - 0.0003
    lx = -W / 2 + 0.030
    V.logo("MP_Logo", lx, fy, H - 0.045, 0.0240, M["print"])
    S.text("MP_Name", "MultiPlus-II", "seguisb.ttf", 0.037, (lx, fy, H - 0.112), M["print"])
    S.text("MP_Model", "12/3000/120-32  230V", "segoeuib.ttf", 0.0150, (lx, fy, H - 0.142), M["print"])
    S.text("MP_Type", "Inverter / Charger", "segoeuil.ttf", 0.0140, (lx, fy, H - 0.167), M["print"])
    # LED panel, top right
    px, pz, pw, ph = W / 2 - 0.068, H - 0.215, 0.090, 0.070
    S.plate("MP_LedPanel", pw, ph, (px, FRONT - 0.0001, pz), M["black_gloss"], thick=0.0006, r=0.004)
    py = FRONT - 0.0008
    names = (("mains on", "led_g"), ("bulk", "led_off"), ("absorption", "led_off"), ("float", "led_g")),             (("inverter on", "led_off"), ("overload", "led_off"), ("low battery", "led_off"), ("temperature", "led_off"))
    for c, col in enumerate(names):
        for r_, (txt, key) in enumerate(col):
            x = px - pw / 2 + 0.008 + c * 0.044
            z = pz + ph / 2 - 0.013 - r_ * 0.0145
            V.led(f"MP_Led_{c}_{r_}", (x, py, z), 0.0019, M[key])
            S.text(f"MP_LedTxt_{c}_{r_}", txt, "segoeui.ttf", 0.0042, (x + 0.004, py, z + 0.0015), M["print"])
    # rocker switch below the panel
    sw = S.soften(S.obj("MP_Switch", S.rbox((0.014, 0.008, 0.026), (px, FRONT - 0.003, pz - ph / 2 - 0.028), 0.003, 1, 4), M["black"]), 0.001)
    S.text("MP_SwTxt", "on   off   charger only", "segoeui.ttf", 0.0040, (px, FRONT - 0.0003, pz - ph / 2 - 0.0085), M["print"], align="CENTER")


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.7)
    build_model()
    studio.frame_camera((W, D, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
