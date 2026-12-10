"""Emergency rations and freeze-dried meals (30-day reserve), hero flat-lay
(item: data/items/food/food-rations-reserve-30-day.json).

The item is a mix bought by weight (about 6.7 kg): Seven Oceans 500 g emergency ration packs in their
24-pack carton as the permanent reserve, plus about 1.7 kg of freeze-dried meal pouches for no-cook days.
The set is the product, so it is shown as a kit flat-lay at the 45 degree kit elevation: the sealed carton,
three ration packs in front of it (one lying flat, two stacked) and two freeze-dried pouches. No sizes in
the item; estimates: ration pack 160 x 105 x 38 mm (a vacuum-sealed brick of nine bars with crimped film
ends), carton 430 x 330 x 165 mm (24 packs, 4 x 3 x 2), pouch 175 x 240 mm. Prints are plain generic
labels ("EMERGENCY FOOD RATION", "FREEZE-DRIED MEAL"); no maker logos or artwork.

Built from scripted geometry (soft.py sachets, paper, foil and print materials from B08; shapes.py,
materials.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/food_rations_reserve_30_day.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF
for _m in (MAT, S, studio, SF):
    importlib.reload(_m)

ITEM = "food-rations-reserve-30-day"
R = math.radians
PW, PH, PT = 0.160, 0.105, 0.038       # ration pack
CW, CD, CH = 0.430, 0.330, 0.165       # carton


def mats():
    return {
        "kraft": SF.paper("FR_Kraft", "#8e6233", 0.86, 0.10),
        "tape": SF.gloss_print("FR_Tape", "#7f5a2e", 0.55, 0.05),
        "ink": MAT.simple("FR_Ink", "#1d1f22", 0.7),
        "label": SF.paper("FR_Label", "#f3f1ea", 0.6, 0.04),
        "pack": SF.gloss_print("FR_Pack", "#f1f1ee", 0.30, 0.3),
        "film": SF.crimp("FR_Crimp", "#e6e6e2", 0.0012, 0.35),
        "navy": SF.gloss_print("FR_Navy", "#1f3a68", 0.32, 0.3),
        "white": MAT.simple("FR_White", "#f4f4f2", 0.4),
        "red": SF.gloss_print("FR_Red", "#b3261e", 0.32, 0.3),
        "groove": MAT.simple("FR_Groove", "#c9c9c4", 0.45),
        "pouch": SF.foil("FR_Pouch", "#3e4a36", 0.48),
        "pouch2": SF.foil("FR_Pouch2", "#8a3b1c", 0.48),
        "pseal": SF.crimp("FR_PSeal", "#4a5541", 0.0012, 0.45, 0.6),
        "pseal2": SF.crimp("FR_PSeal2", "#8f4424", 0.0012, 0.45, 0.6),
        "plabel": SF.paper("FR_PLabel", "#efe9da", 0.55, 0.04),
    }


def carton(M, x, y):
    parts = []
    bx = S.obj("FR_Carton", S.rbox((CW, CD, CH), (0, 0, CH / 2), 0.003, 2, 3), M["kraft"])
    S.soften(bx, 0.002, 2, 30)
    parts.append(bx)
    seam = S.obj("FR_Seam", S.box_bm((CW - 0.004, 0.002, 0.0004), (0, 0, CH + 0.0001)), M["ink"])
    tape = S.obj("FR_Tape", S.box_bm((CW + 0.002, 0.050, 0.0004), (0, 0, CH + 0.0004)), M["tape"])
    parts += [seam, tape]
    for sx in (-1, 1):   # tape running down the ends
        t2 = S.obj(f"FR_TapeEnd{sx}", S.box_bm((0.0004, 0.050, 0.060), (sx * (CW / 2 + 0.0004), 0, CH - 0.030)), M["tape"])
        parts.append(t2)
    yf = -CD / 2 - 0.0004
    parts.append(S.text("FR_CT1", "EMERGENCY FOOD RATION", "arialbd.ttf", 0.024, (-CW / 2 + 0.030, yf, CH - 0.055),
                        M["ink"], align="LEFT", extrude=0.0001))
    parts.append(S.text("FR_CT2", "24 x 500 g     2,500 kcal per pack", "arial.ttf", 0.014,
                        (-CW / 2 + 0.030, yf, CH - 0.080), M["ink"], align="LEFT", extrude=0.0001))
    parts.append(S.text("FR_CT3", "KEEP DRY  -  BEST BEFORE 2031", "arial.ttf", 0.011, (-CW / 2 + 0.030, yf, 0.030),
                        M["ink"], align="LEFT", extrude=0.0001))
    # this-way-up arrows on the front, right
    for k in range(2):
        ar = S.obj(f"FR_Arrow{k}", S.profile_bm([(-0.008, 0), (0.008, 0), (0.008, 0.020), (0.016, 0.020), (0, 0.036),
                                                (-0.016, 0.020), (-0.008, 0.020)], 0.0003, yf + 0.0001, "XZ"), M["ink"])
        ar.location = (CW / 2 - 0.080 + k * 0.040, 0, CH - 0.090)
        parts.append(ar)
    lbl = S.plate("FR_CLabel", 0.110, 0.070, (CW / 4, 0.0, CH + 0.0009), M["label"], facing="+Z", thick=0.0002)
    lbl.location = (-CW / 4 - 0.020, -0.090, CH + 0.0002)
    parts.append(lbl)
    for k, s in enumerate(("LOT 2611-07", "NET 12 kg", "")):
        if s:
            parts.append(SF.ttext(f"FR_LT{k}", s, 0.010, (-CW / 4 - 0.020, -0.075 - k * 0.018, CH + 0.0006), M["ink"]))
    return S.group("FR_CartonG", parts, (x, y, 0), (0, 0, R(-4)))


def ration(M, name, loc, rot_z=0.0):
    body = SF.sachet(name, PW + 0.024, PH, PT, (0, 0, 0), M["pack"], M["film"], seal=0.012, seal_ends_only=False,
                     wr=0.0003)
    parts = [body.parent] if body.parent else [body]
    zt = PT * 1.4 + 0.01            # prints start above the bulged top and are projected onto it
    st = lambda o: SF.stick(o, body, 0.0010)
    parts.append(SF.decal(f"{name}_Band", PW - 0.034, 0.032, (0, 0.012, zt), M["navy"], body, 0.0003))
    parts.append(st(SF.ttext(f"{name}_T1", "EMERGENCY FOOD RATION", 0.0085, (0, 0.016, zt), M["white"])))
    parts.append(st(SF.ttext(f"{name}_T2", "500 g", 0.011, (0, 0.003, zt), M["white"])))
    parts.append(SF.decal(f"{name}_Stripe", PW - 0.034, 0.004, (0, -0.008, zt), M["red"], body, 0.0003))
    parts.append(st(SF.ttext(f"{name}_T3", "9 BARS  -  2,500 kcal", 0.0065, (0, -0.022, zt), M["ink"], font="arial.ttf")))
    for gx in (-PW / 6, PW / 6):     # bar outlines pressed through the vacuum film
        parts.append(SF.decal(f"{name}_G{gx:+.2f}", 0.0012, PH - 0.044, (gx, 0, zt), M["groove"], body, 0.0001, cuts=8))
    return S.group(f"{name}_G", parts, loc, (0, 0, rot_z))


def pouch(M, name, loc, rot_z, face, seal, title, sub):
    w, h, t = 0.175, 0.240, 0.026
    body = SF.sachet(name, w, h, t, (0, 0, 0), M[face], M[seal], seal=0.009, wr=0.0012)
    parts = [body.parent] if body.parent else [body]
    zt = t * 1.4 + 0.01
    st = lambda o: SF.stick(o, body, 0.0010)
    parts.append(SF.decal(f"{name}_Lbl", 0.120, 0.090, (0, -0.010, zt), M["plabel"], body, 0.0004, cuts=16))
    parts.append(st(SF.ttext(f"{name}_T1", "FREEZE-DRIED MEAL", 0.0085, (0, 0.020, zt), M["ink"])))
    parts.append(st(SF.ttext(f"{name}_T2", title, 0.0115, (0, 0.001, zt), M["ink"])))
    parts.append(st(SF.ttext(f"{name}_T3", sub, 0.0068, (0, -0.018, zt), M["ink"], font="arial.ttf")))
    parts.append(st(SF.ttext(f"{name}_T4", "ADD 400 ml BOILING WATER", 0.0058, (0, -0.040, zt), M["ink"],
                             font="arial.ttf")))
    parts.append(SF.decal(f"{name}_Zip", w - 0.026, 0.003, (0, h / 2 - 0.032, zt), M[seal], body, 0.0008, cuts=24))
    nt = S.obj(f"{name}_Notch", S.cyl_bm(0.0025, 0.002, (w / 2 - 0.002, h / 2 - 0.020, 0.0005), "Z", 12), M["white"])
    parts.append(nt)
    return S.group(f"{name}_G", parts, loc, (0, 0, rot_z))


def build_model():
    S.clear_product()
    M = mats()
    carton(M, -0.150, 0.130)
    ration(M, "FR_P1", (-0.230, -0.165, 0), R(6))
    ration(M, "FR_P2", (-0.035, -0.150, 0), R(-8))
    ration(M, "FR_P3", (-0.040, -0.146, PT + 0.001), R(3))
    pouch(M, "FR_Q1", (0.230, 0.095, 0), R(-10), "pouch", "pseal", "CHILLI CON CARNE", "2 SERVINGS  -  125 g")
    pouch(M, "FR_Q2", (0.185, -0.145, 0.0), R(14), "pouch2", "pseal2", "PASTA BOLOGNESE", "2 SERVINGS  -  125 g")


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.9)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
