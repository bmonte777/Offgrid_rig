"""Opinel Nomad Cooking Kit, hero flat-lay (item: data/items/food/knife-board-kit.json).

Kit shown as an overhead-angle flat-lay (catalogue/DESIGN.md, "Kits and assemblies"): the beech cutting
board (20 x 13 cm per the item) on the folded microfibre cloth that doubles as the kit's pouch, the No.12
serrated knife and the No.10 corkscrew / bottle-opener knife open beside it, and the No.06 peeler on the
board. One WebSearch (Opinel, REI, retailers): beech (PEFC) handles and board, stainless blades, microfibre
cloth. Handle lengths follow Opinel's numbering (No.12 about 145 mm closed, No.10 about 125 mm, No.06 about
85 mm); blade outlines, the board's thickness and grain, the cloth colour and the corkscrew's fold are
estimates from maker photos. No logo.

Built from scripted geometry (cookware.utensil_bm for the lofted handles, shapes.profile_bm for blades;
B15). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/knife_board_kit.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, cookware as CW, soft as SF, softgoods as SG
for _m in (MAT, S, studio, CW, SF, SG):
    importlib.reload(_m)

ITEM = "knife-board-kit"
R = math.radians


def mats():
    return {
        "beech": MAT.wood("KB_Beech", "#d2a477", "#bb8a5e", 0.5, 110.0, "X", 0.05),
        "board": MAT.wood("KB_Board", "#d0a274", "#bf9266", 0.55, 120.0, "X", 0.0),
        "blade": MAT.brushed_aluminium("KB_Blade", (0.46, 0.47, 0.48, 1), 0.26, "Y"),
        "edge": MAT.metal("KB_Edge", "#c9cbcd", 0.12),
        "ring": MAT.metal("KB_Ring", "#b9bbbd", 0.2),
        "cloth": SG.ph_fabric("KB_Cloth", "#34373b", "bi_stretch", tile=0.03, coord="Object", rough=(0.85, 0.95), nor=0.35,
                               sheen=0.35, tint_var=0.07, spec=0.18),
    }


def handle(prefix, L, H, Tk, M):
    """Opinel handle lying on its side along +X: butt at x=0, collar end at x=L. H = height (in y),
    Tk = thickness (in z). Returns parts and the collar centre z."""
    zc = Tk / 2
    st = CW.round_end(0.010, 0.010, False, 7, H, Tk, zc) + [
        (0.010, H, Tk, zc, 0, 0), (L * 0.35, H * 0.93, Tk * 0.97, zc, 0, 0),
        (L * 0.80, H * 0.74, Tk * 0.9, zc, 0, 0), (L, H * 0.66, Tk * 0.86, zc, 0, 0)]
    h = S.obj(f"{prefix}_Hdl", CW.utensil_bm(st, 120, 32, 0.62), M["beech"])
    # blade slot along the spine (+y edge): dark groove
    slot = S.obj(f"{prefix}_Slot", S.rbox((L * 0.82, 0.0010, 0.0025), (L * 0.55, H * 0.5 * 0.8, zc), 0.0004, 0, 2),
                 MAT.simple(f"{prefix}_SlotMat", "#2a1d12", 0.8))
    # Virobloc collar: steel ring over the neck with its locking stop
    rr = max(H * 0.66, Tk * 0.86) / 2 + 0.0008
    ring = S.obj(f"{prefix}_Ring", S.cyl_bm(rr, 0.011, (L - 0.007, 0, zc), "X", 48), M["ring"])
    ring.scale = (1, 1, (Tk * 0.86 / 2 + 0.0008) / rr)
    S.soften(ring, 0.0006, 2, 30)
    stop = S.obj(f"{prefix}_Stop", S.rbox((0.004, 0.003, 0.002), (L - 0.007, rr * 0.92, zc + Tk * 0.40), 0.0008, 0, 2),
                 M["ring"])
    pin = S.obj(f"{prefix}_Pin", S.cyl_bm(0.0022, Tk * 0.9 + 0.0004, (L - 0.006, -H * 0.12, zc), "Z", 24), M["ring"])
    return [h, slot, ring, stop, pin], zc


def blade(prefix, outline, x0, z, M, t=0.0017, serr=None):
    """Flat blade from an outline in XY (x from the pivot), lying at height z."""
    pts = outline
    if serr:                       # serrated lower edge: scallops between x a..b
        a, b, pitch, depth = serr
        out = []
        for i, (x, y) in enumerate(pts):
            out.append((x, y))
        sc = []
        n = int((b - a) / pitch)
        for k in range(n * 4 + 1):
            x = a + (b - a) * k / (n * 4)
            ph = (k % 4) / 4.0
            sc.append((x, ph))
        pts = [p for p in pts if not (a < p[0] < b and p[1] < 0)]
        # insert scallops into the lower edge (outline runs along the lower edge first, toward +x)
        lower = [p for p in pts if p[1] < 0 and p[0] <= a]
        rest = [p for p in pts if not (p[1] < 0 and p[0] <= a)]
        y_edge = min(p[1] for p in lower) if lower else -0.008
        scal = [(x, y_edge + depth * math.sin(math.pi * ph) ** 0.5) for x, ph in sc]
        pts = lower + scal + rest
    ob = S.obj(f"{prefix}_Blade", S.profile_bm(pts, t, 0.0, "XY"), M["blade"], smooth=False)
    S.soften(ob, 0.0004, 2, 30)
    ob.location = (x0, 0, z)
    return ob


def knife12(M):
    parts, zc = handle("K12", 0.145, 0.024, 0.016, M)
    # long serrated blade with a straight spine and a rounded tip; lower edge first (toward +x)
    outline = [(0.000, -0.0060), (0.012, -0.0095)]
    outline += [(0.118, -0.0095), (0.126, -0.0080), (0.132, -0.0040), (0.134, 0.0010), (0.131, 0.0050),
                (0.124, 0.0068), (0.010, 0.0068), (0.000, 0.0055)]
    bl = blade("K12", outline, 0.141, zc, M, 0.0016, serr=(0.016, 0.116, 0.0045, 0.0011))
    return S.group("K12G", parts + [bl], (-0.010, 0.110, 0), (0, 0, R(-6)))


def knife10(M):
    parts, zc = handle("K10", 0.125, 0.021, 0.0145, M)
    # classic Opinel clip blade
    outline = [(0.000, -0.0050), (0.010, -0.0090), (0.060, -0.0092), (0.085, -0.0060), (0.098, -0.0010),
               (0.102, 0.0030), (0.090, 0.0040), (0.070, 0.0060), (0.010, 0.0062), (0.000, 0.0050)]
    bl = blade("K10", outline, 0.121, zc, M, 0.0016)
    # corkscrew folded half out of the butt end
    pts = []
    for i in range(60):
        u = i / 59
        a = 2 * math.pi * 4.2 * u
        pts.append((-0.004 - 0.050 * u, 0.0032 * math.cos(a), zc + 0.0032 * math.sin(a)))
    cs = CW.wire("K10_Screw", [(0.006, 0.0, zc)] + pts, 0.0009, M["ring"])
    cg = S.group("K10_Cork", [cs], (0.004, 0.006, 0), (0, 0, R(-38)))
    return S.group("K10G", parts + [bl, cg], (0.095, -0.120, 0), (0, 0, R(172)))


def peeler(M):
    parts, zc = handle("P06", 0.085, 0.015, 0.011, M)
    # peeler blade: frame with a central slot and a cutting lip
    outline = [(0.000, -0.0040), (0.010, -0.0065), (0.058, -0.0060), (0.064, -0.0030), (0.065, 0.0),
               (0.064, 0.0030), (0.058, 0.0060), (0.010, 0.0065), (0.000, 0.0040)]
    bl = blade("P06", outline, 0.081, zc, M, 0.0014)
    S.cut(bl, S.rbox((0.040, 0.0030, 0.02), (0.035, 0.0, 0.0), 0.0014, 2, 4), "P06_SlotCut")
    lip = S.obj("P06_Lip", S.rbox((0.040, 0.0010, 0.0012), (0.081 + 0.035, -0.0018, zc + 0.0008), 0.0004, 0, 2),
                M["edge"])
    return S.group("P06G", parts + [bl, lip], (0.040, 0.010, 0.0183), (0, 0, R(205)))


def board_and_cloth(M):
    th = 0.0125
    bd = S.obj("KB_Board", S.rbox((0.200, 0.130, th), (0, 0, th / 2), 0.012, 2, 8), M["board"])
    S.soften(bd, 0.0018, 3, 35)
    S.group("KB_BoardG", [bd], (0.040, 0.010, 0.0058), (0, 0, R(8)))
    cl = SF.pillow("KB_Cloth", (0.235, 0.165, 0.0060), (0, 0, 0.0030), 0.010, M["cloth"], bulge=0.0012, wr=0.0022,
                   wr_scale=0.045)
    S.group("KB_ClothG", [cl], (0.020, 0.000, 0), (0, 0, R(-4)))


def build_model():
    S.clear_product()
    M = mats()
    board_and_cloth(M)
    knife12(M)
    knife10(M)
    peeler(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    CW.reflector(45, 22, 1.3, 0.9, 3)
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
