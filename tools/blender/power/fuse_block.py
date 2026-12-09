"""Blue Sea Systems 5026 ST Blade fuse block hero model (item: data/items/power/fuse-block.json).

About 187 x 91 x 44 mm (L x W x H) with the cover: the item file gives no size, so this is an
estimate from the product photos and the 12-circuit layout. Lying flat. Built from the Blue Sea
product photos: black nylon base with end mounting tabs, two rows of six ATO/ATC blade fuses in
their colours, a screw terminal per circuit along both long edges, the positive input studs at
the left end and the negative bus with its screws at the right end, and the smoked clear snap-on
cover with the moulded wordmark, fitted, the fuses showing through it.
Shared parts: victron.py (materials, studs, screws).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/fuse_block.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, victron as V
for _m in (MAT, S, studio, V):
    importlib.reload(_m)

import math

ITEM = "fuse-block"
L, W, H = 0.187, 0.091, 0.044
BASE_H = 0.016
FUSE_COLS = {5: "#c9a46a", 7.5: "#7a4a2a", 10: "#c8261e", 15: "#1f5fc8", 20: "#e8c21a", 30: "#2f9a3e"}
AMPS = (10, 15, 5, 20, 10, 7.5, 15, 10, 30, 5, 15, 20)


def build_model():
    S.clear_product()
    M = V.mats()
    nylon = MAT.plastic("BS_Nylon", "#161718", 0.6, 1800, 0.15, 0.05)
    smoke = MAT.clear_plastic("BS_Cover", "#c4c9ce", 0.05)
    # base with end mounting tabs
    bm = S.box_bm((L - 0.020, W, BASE_H), (0, 0, BASE_H / 2))
    S.round_edges(bm, 2, 0.006, 6)
    base = S.soften(S.obj("BS_Base", bm, nylon), 0.0012)
    for side in (-1, 1):
        tab = S.obj(f"BS_Tab_{side}", S.rbox((0.022, 0.030, 0.005), (side * (L / 2 - 0.011), 0, 0.0025), 0.010, 2, 8), nylon)
        S.cut(tab, S.cyl_bm(0.0028, 0.02, (side * (L / 2 - 0.007), 0, 0.0), "Z", 24), f"BS_TabHole_cut_{side}")
        S.soften(tab, 0.0008)
    # raised fuse deck
    deck_l = 0.112
    bm = S.box_bm((deck_l, 0.052, 0.008), (-0.004, 0, BASE_H + 0.004))
    S.round_edges(bm, 2, 0.004, 4)
    S.soften(S.obj("BS_Deck", bm, nylon), 0.0008)
    top = BASE_H + 0.008
    # fuses: two rows of six, blades into the deck, coloured translucent bodies with a grip top
    pitch = deck_l / 6
    fuse_mats = {a: MAT.plastic(f"BS_Fuse_{a}", c, 0.35, 2000, 0.05, 0.03) for a, c in FUSE_COLS.items()}
    for k, amp in enumerate(AMPS):
        row, col = divmod(k, 6)
        x = -0.004 - deck_l / 2 + pitch * (col + 0.5)
        y = -0.013 if row == 0 else 0.013
        bm = S.box_bm((0.0185, 0.0052, 0.012), (x, y, top + 0.006))
        S.round_edges(bm, 1, 0.0012, 3)
        S.soften(S.obj(f"BS_Fuse_{k}", bm, fuse_mats[amp]), 0.0005, 2)
        S.text(f"BS_FuseAmp_{k}", str(amp), "segoeuib.ttf", 0.0042,
               (x, y, top + 0.0121), M["print_dark"] if amp in (5, 20) else M["print"], align="CENTER", facing="+Z")
        # circuit screw terminal on the long edge next to each fuse
        ty = -W / 2 + 0.010 if row == 0 else W / 2 - 0.010
        S.obj(f"BS_TermPlate_{k}", S.box_bm((0.010, 0.010, 0.0012), (x, ty, BASE_H + 0.0006)), M["tinned"])
        V.screw(f"BS_TermScrew_{k}", (x, ty, BASE_H + 0.0012), 0.0033, M["screw"], axis="+Z", slot_mat=M["hole"])
        S.text(f"BS_TermNo_{k}", str(k + 1), "segoeuib.ttf", 0.0034,
               (x, ty + (-0.0085 if row == 0 else 0.0085), BASE_H + 0.0001), M["print"], align="CENTER", facing="+Z")
    # positive input studs, left end
    for k, y in enumerate((-0.013, 0.013)):
        S.obj(f"BS_PosPlate_{k}", S.box_bm((0.016, 0.016, 0.0015), (-0.078, y, BASE_H + 0.00075)), M["tinned"])
        V.stud(f"BS_PosStud_{k}", (-0.078, y, BASE_H + 0.0015), 0.0028, 0.012, M)
    S.text("BS_PosTxt", "+", "segoeuib.ttf", 0.010, (-0.078, -0.031, BASE_H + 0.0001), M["red"], align="CENTER", facing="+Z")
    # negative bus, right end: tinned bar with screws and a stud
    S.obj("BS_NegBar", S.box_bm((0.020, 0.074, 0.0016), (0.073, 0, BASE_H + 0.0008)), M["tinned"])
    for k in range(6):
        V.screw(f"BS_NegScrew_{k}", (0.068 + (k % 2) * 0.010, -0.026 + (k // 2) * 0.016, BASE_H + 0.0016), 0.0030, M["screw"], axis="+Z", slot_mat=M["hole"])
    V.stud("BS_NegStud", (0.073, 0.030, BASE_H + 0.0016), 0.0028, 0.012, M)
    S.text("BS_NegTxt", "NEG", "segoeuib.ttf", 0.0048, (0.073, -0.0395, BASE_H + 0.0001), M["print"], align="CENTER", facing="+Z")
    # smoked clear snap-on cover over the fuses and terminals
    ch = H - BASE_H + 0.004
    bm = S.box_bm((L - 0.030, W - 0.004, ch), (0, 0, ch / 2))
    S.round_edges(bm, 2, 0.008, 6)
    S.round_edges(bm, 0, 0.006, 4, pick=lambda e: e.verts[0].co.z > ch - 0.001)
    cov = S.obj("BS_Cover", bm, smoke)
    sol = cov.modifiers.new("Shell", "SOLIDIFY")
    sol.thickness = 0.0018
    sol.offset = -1
    # open the bottom of the shell
    S.cut(cov, S.box_bm((L, W + 0.01, 0.004), (0, 0, 0.0)), "BS_CoverOpen_cut")
    S.soften(cov, 0.0006, 2, 30)
    S.text("BS_CoverTxt", "BLUE SEA SYSTEMS", "arialbd.ttf", 0.0068, (0, 0, ch + 0.0002), MAT.simple("BS_Moulded", "#c9ced3", 0.4),
           align="CENTER", facing="+Z", spacing=1.15).parent = cov
    cov.location = (0, 0, BASE_H - 0.004)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    studio.frame_camera((L, W, H))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
