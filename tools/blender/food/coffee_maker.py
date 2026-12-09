"""AeroPress Go travel coffee press, hero model (item: data/items/food/coffee-maker.json).

The item gives no size. One WebSearch (AeroPress product page and help centre, retailers): the 15 oz
(444 ml) travel mug is 4.5 x 3.6 in (114 x 91 mm), the brewer holds 8 oz and fits cups up to about
82 mm inside; packed about 326 g with 20 filters. Shown brewing: the smoke-grey translucent chamber
seated on the frosted polypropylene mug, the black plunger pushed part way in, coffee in the chamber
and in the mug, with the folding stirrer and the scoop in front. The mug lid lies beside it. Chamber and
plunger lengths, flange shape and colours are estimates from maker photos. No logo.

Built from scripted geometry (tools/blender/cookware.py, parts.py; added in B15). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/coffee_maker.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, cookware as CW, parts as P
for _m in (MAT, S, studio, CW, P):
    importlib.reload(_m)

ITEM = "coffee-maker"
R = math.radians


def mats():
    mug = P.tinted_plastic("AP_Mug", "#e9ebeb", 0.38, 0.85)
    chamber = MAT.clear_plastic("AP_Chamber", "#7d8084", 0.10, 1.53)
    coffee = MAT.simple("AP_Coffee", "#1c0e07", 0.08)
    crema = MAT.simple("AP_Crema", "#5a3418", 0.35)
    return {
        "mug": mug, "chamber": chamber, "coffee": coffee, "crema": crema,
        "plunger": P.tinted_plastic("AP_Plunger", "#1b1c1e", 0.22, 0.25),
        "black": MAT.plastic("AP_Black", "#121314", 0.42, 2200, 0.04),
        "seal": MAT.rubber("AP_Seal", "#2a2b2c", 0.6),
        "lid": MAT.plastic("AP_Lid", "#2f3133", 0.5, 2200, 0.04),
    }


def build_model():
    S.clear_product()
    M = mats()
    parts = []
    # mug: frosted PP, slight taper, thick rounded rim
    mug = S.obj("AP_MugBody", CW.vessel_bm(0.0405, 0.0455, 0.114, 0.0018, 0.008, "round"), M["mug"])
    parts.append(mug)
    cof = S.obj("AP_MugCoffee", S.lathe_bm([(0, 0.0025), (0.0395, 0.0025), (0.0400, 0.022), (0, 0.022)],
                                           (0, 0, 0), 96), M["coffee"])
    parts.append(cof)
    # chamber: seated in the mug, flange resting on the rim
    zf = 0.1155
    ch_prof = [(0.0345, zf - 0.088), (0.0360, zf - 0.086), (0.0360, zf - 0.004), (0.0480, zf - 0.002),
               (0.0492, zf + 0.002), (0.0480, zf + 0.0045), (0.0360, zf + 0.006), (0.0360, zf + 0.012)]
    ch = S.obj("AP_Chamber", S.lathe_bm(ch_prof + [(0.0345, zf + 0.012), (0.0345, zf - 0.083), (0.0330, zf - 0.088)], (0, 0, 0), 128),
               M["chamber"])
    S.sharpen(ch, 50)
    parts.append(ch)
    # filter cap at the bottom of the chamber
    cap = S.obj("AP_Cap", S.lathe_bm([(0, 0), (0.0372, 0), (0.0375, 0.008), (0.0352, 0.008), (0.0352, 0.0015),
                                       (0, 0.0015)], (0, 0, zf - 0.092), 96), M["black"])
    parts.append(cap)
    # coffee slurry in the chamber under the plunger seal
    slurry = S.obj("AP_Slurry", S.cyl_bm(0.0338, 0.014, (0, 0, zf - 0.077), "Z", 96), M["coffee"])
    parts.append(slurry)
    # plunger: tube, rubber seal at its foot, flared top cap
    zs = zf - 0.070
    seal = S.obj("AP_Seal", S.lathe_bm([(0, 0), (0.0336, 0), (0.0342, 0.004), (0.0336, 0.008), (0.0342, 0.012),
                                        (0.0300, 0.014), (0, 0.014)], (0, 0, zs), 96), M["seal"])
    parts.append(seal)
    pl = S.obj("AP_Plunger", S.lathe_bm([(0.0315, 0), (0.0315, 0.098), (0.0365, 0.100), (0.0370, 0.104),
                                          (0.0360, 0.108), (0, 0.109), (0, 0.105), (0.0335, 0.103),
                                          (0.0298, 0.100), (0.0298, 0.0)], (0, 0, zs + 0.012), 128), M["plunger"])
    S.sharpen(pl, 50)
    parts.append(pl)
    S.group("AP_Brew", parts, (0.012, 0.030, 0), (0, 0, 0))
    # mug lid lying on its back to the left
    lid = S.obj("AP_LidMain", S.lathe_bm([(0, 0), (0.044, 0), (0.0475, 0.002), (0.0480, 0.012), (0.0455, 0.013),
                                           (0.0445, 0.004), (0, 0.004)], (0, 0, 0), 96), M["lid"])
    S.sharpen(lid, 40)
    tab = S.obj("AP_LidTab", S.rbox((0.026, 0.012, 0.010), (0, 0, 0.009), 0.004, 2, 6), M["lid"])
    S.soften(tab, 0.002, 3, 30)
    S.group("AP_Lid", [lid, tab], (0.105, 0.075, 0), (0, 0, R(30)))
    # scoop
    bowl = S.obj("AP_Scoop", CW.vessel_bm(0.016, 0.022, 0.017, 0.0014, 0.008, "round"), M["black"])
    hdl = S.obj("AP_ScoopHdl", S.rbox((0.058, 0.010, 0.0025), (0.048, 0, 0.0155), 0.004, 2, 6), M["black"])
    S.soften(hdl, 0.0008, 2, 30)
    S.group("AP_ScoopG", [bowl, hdl], (-0.085, -0.020, 0), (0, 0, R(205)))
    # folding stirrer: flat paddle
    st = S.obj("AP_Stir", S.profile_bm(S.smooth_outline([(0, -0.006), (0.085, -0.004), (0.110, -0.011),
                                                         (0.122, 0), (0.110, 0.011), (0.085, 0.004), (0, 0.006)], 4),
                                        0.003, 0.0015, "XY"), M["black"], smooth=False)
    S.soften(st, 0.0008, 2, 30)
    S.group("AP_StirG", [st], (-0.020, -0.075, 0), (0, 0, R(168)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.4)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=22)
    studio.fit_frame(0.66, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
