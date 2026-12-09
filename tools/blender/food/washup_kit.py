"""Sea to Summit Camp Kitchen Clean Up Kit, hero flat-lay (item: data/items/food/washup-kit.json).

Kit shown as an overhead-angle flat-lay (catalogue/DESIGN.md, "Kits and assemblies") of its six pieces
(one WebSearch: REI, Backcountry, Sea to Summit): the 10 L Kitchen Sink standing open and empty, the
palm-sized pot scrubber with the 50 ml Wilderness Wash bottle beside it, the double-sided washcloth and
the DryLite dish towel folded, and the zip carry pouch (packed 131 x 136 x 60 mm, 267 g; item). The sink
is the same build as wash-basins (packables.kitchen_sink, 380 x 140 mm in use). Colours (slate sink,
grey and orange scrubber, two-tone cloth, blue-grey towel, black pouch), the scrubber's shape and the
fold sizes are estimates from maker photos. No logo.

Built from scripted geometry (packables.kitchen_sink, soft.pillow / bottle / zip_loop). Outside assets
(textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - terlenka    https://polyhaven.com/a/terlenka     coated nylon weave (sink, pouch; box-projected)
  - bi_stretch  https://polyhaven.com/a/bi_stretch   microfibre face (cloth, towel; box-projected)

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/washup_kit.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF, packables as PK
for _m in (MAT, S, studio, SG, SF, PK):
    importlib.reload(_m)

ITEM = "washup-kit"
R = math.radians


def mats():
    micro = lambda n, c: SG.ph_fabric(n, c, "bi_stretch", tile=0.03, coord="Object", rough=(0.86, 0.95), nor=0.35,
                                      sheen=0.3, tint_var=0.07, spec=0.18)
    return {
        "shell": SG.ph_fabric("WK_Shell", "#5d646b", "terlenka", tile=0.06, coord="Object", rough=(0.62, 0.82),
                              nor=0.6, sheen=0.1, tint_var=0.12, coat=0.0, spec=0.25),
        "rim": SG.webbing_mat("WK_Binding", "#18191b", pitch=0.0010, strength=0.3),
        "web": SG.webbing_mat("WK_Web", "#18191b", pitch=0.0011, strength=0.35),
        "water": PK.water_mat("WK_Water"),
        "pouch": SG.ph_fabric("WK_Pouch", "#1e2022", "terlenka", tile=0.05, coord="Object", rough=(0.6, 0.8),
                              nor=0.6, sheen=0.1, tint_var=0.1, spec=0.25),
        "zip": MAT.plastic("WK_Zip", "#121314", 0.4, 3000, 0.05),
        "tape": MAT.fabric("WK_Tape", "#141516", 0.85, 1500, 0.3, 0.2),
        "towel": micro("WK_Towel", "#3f5463"),
        "cloth_a": micro("WK_ClothA", "#6b7076"),
        "cloth_b": micro("WK_ClothB", "#2e3236"),
        "sponge": MAT.plastic("WK_Sponge", "#5b5f63", 0.9, 900, 0.6, 0.05, 0.0012),
        "scour": MAT.plastic("WK_Scour", "#b5470f", 0.75, 1400, 0.8, 0.05, 0.0010),
        "bottle": MAT.plastic("WK_Bottle", "#e9ebe8", 0.35, 2500, 0.03),
        "cap": MAT.plastic("WK_Cap", "#1d4f7a", 0.4, 2500, 0.03),
        "label": MAT.simple("WK_Label", "#2f6e3a", 0.5),
    }


def build_model():
    S.clear_product()
    M = mats()
    sink = PK.kitchen_sink("WK_Sink", 0.38, 0.30, 0.14, M, fill=None, seed=5, gathers=28)
    S.group("WK_SinkG", sink, (-0.130, 0.140, 0.0030), (0, 0, R(-20)))   # lifted: wrinkles dip both ways
    # DryLite towel folded in four (two visible plies)
    t1 = SF.pillow("WK_Towel1", (0.190, 0.115, 0.0110), (0, 0, 0.0055), 0.0055, M["towel"], bulge=0.0016,
                   bulge_sides=0.0012, wr=0.0028, wr_scale=0.05)
    t2 = SF.pillow("WK_Towel2", (0.184, 0.110, 0.0100), (0.003, 0.002, 0.0150), 0.0050, M["towel"], bulge=0.0016,
                   bulge_sides=0.0012, wr=0.0028, wr_scale=0.05)
    S.group("WK_TowelG", [t1, t2], (0.165, 0.095, 0), (0, 0, R(12)))
    # washcloth: folded in half, the darker side showing at the turned corner
    c1 = SF.pillow("WK_Cloth1", (0.125, 0.125, 0.0080), (0, 0, 0.0040), 0.0040, M["cloth_a"], bulge=0.0014,
                   bulge_sides=0.001, wr=0.0025, wr_scale=0.045)
    c2 = SF.pillow("WK_Cloth2", (0.040, 0.040, 0.0040), (0.040, -0.040, 0.0095), 0.003, M["cloth_b"], bulge=0.0008, wr=0.0015)
    c2.rotation_euler = (0, 0, R(45))
    S.group("WK_ClothG", [c1, c2], (0.170, -0.060, 0), (0, 0, R(-8)))
    # pot scrubber: palm-size grey sponge with an orange scouring face
    sp = SF.pillow("WK_Sponge", (0.105, 0.072, 0.026), (0, 0, 0.0145), 0.020, M["sponge"], bulge=0.003, bulge_sides=0.002)
    sc = SF.pillow("WK_Scour", (0.100, 0.068, 0.006), (0, 0, 0.0030), 0.018, M["scour"], bulge=0.0005)
    S.group("WK_ScrubG", [sp, sc], (0.020, -0.120, 0), (0, 0, R(25)))
    # Wilderness Wash bottle lying down
    b, c, g = SF.bottle("WK_Soap", 0.0155, 0.082, (0, 0, 0), M["bottle"], M["cap"], cap_h=0.017, neck=0.7)
    lab = S.obj("WK_SoapLabel", S.lathe_bm([(0.0157, 0.016), (0.0157, 0.052)], (0, 0, 0), 40), M["label"])
    lab.parent = g
    g.rotation_euler = (0, R(90), 0)
    S.group("WK_SoapG", [g], (-0.075, -0.150, 0.0155), (0, 0, R(-18)))
    # zip carry pouch, flat
    pch = SF.pillow("WK_Pouch", (0.136, 0.131, 0.034), (0, 0, 0.017), 0.030, M["pouch"], bulge=0.004,
                    bulge_sides=0.004, wr=0.0012)
    zp = SF.zip_loop("WK_PZ", 0.068, 0.0655, 0.030, 0.026, M)
    tape = bpy.data.objects["WK_PZ_ZipTape"]      # zip_loop leaves its tape band out of the return value
    S.group("WK_PouchG", [pch, zp, tape], (-0.200, -0.070, 0), (0, 0, R(15)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.7)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.76, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
