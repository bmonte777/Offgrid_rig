"""Dentanurse First Aid Kit for Teeth (flat pack), hero model (item: data/items/comms/dental-kit.json).

pick.dimensions_mm is null and one WebSearch found no published size (retailers describe a slim
flat pack for a suitcase or first-aid box; contents: zinc-oxide/eugenol cement for several
repairs, a dental mirror, instructions and a sterile dental needle). The pack is an estimate:
about 165 x 115 x 16 mm, 0.2 kg (pick).
Branded kit, so the closed pack is shown (DESIGN.md) with the contents laid beside it because
they read better than the box alone: the slim blue-and-white card pack with the Dentanurse name
and a tooth mark, a clear-lidded tray partly drawn out, the dental mirror, plastic tweezers, a
mixing spatula, the two small cement pots (powder and liquid), three cotton rolls and the sterile
needle in its peel pack. Prints are simplified. No outside assets: everything is scripted
(tools/blender/soft.py); nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/dental_kit.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF
for _m in (MAT, S, studio, SF):
    importlib.reload(_m)

ITEM = "dental-kit"
W, D, T = 0.165, 0.115, 0.016


def mats():
    return {
        "card": SF.gloss_print("DK_Card", "#f4f4f1", 0.3, 0.5),
        "blue": SF.gloss_print("DK_Blue", "#0d4a92", 0.3, 0.5),
        "lblue": SF.gloss_print("DK_LBlue", "#8cc3ea", 0.3, 0.5),
        "ink": MAT.simple("DK_Ink", MAT.srgb("#1a1a1c"), 0.5),
        "white": MAT.simple("DK_White", MAT.srgb("#f6f6f3"), 0.45),
        "tray": MAT.plastic("DK_Tray", "#eef1f2", 0.3, 2600, 0.02),
        "clear": MAT.clear_plastic("DK_Clear", "#f4f6f7", 0.06, 1.49),
        "handle": MAT.plastic("DK_Handle", "#2c7fc4", 0.4, 2600, 0.03),
        "mirror": MAT.metal("DK_Mirror", "#e8eaec", 0.03),
        "steel": MAT.metal("DK_Steel", "#c8cbce", 0.22),
        "potw": MAT.plastic("DK_PotW", "#f3f3f0", 0.35, 2600, 0.02),
        "capb": MAT.plastic("DK_CapB", "#2c7fc4", 0.35, 2600, 0.02),
        "capy": MAT.plastic("DK_CapY", "#e6b532", 0.35, 2600, 0.02),
        "cotton": MAT.fabric("DK_Cotton", "#f7f6f2", 0.98, weave=5000, strength=0.6, sheen=0.4),
        "pack": SF.paper("DK_Pack", "#f2f1ed"),
        "pseal": SF.crimp("DK_PSeal", "#e6e5e1", 0.0012, 0.4),
        "film": SF.film("DK_Film", "#eef2f2", 0.1),
    }


def pack(M):
    """Closed card sleeve with the printed face up."""
    sl = S.obj("DK_Sleeve", S.rbox((W, D, T), (0, 0, T / 2), 0.0015, 1, 3), M["card"])
    S.soften(sl, 0.0008, 2, 30)
    z = T + 0.0001
    parts = [sl,
             S.plate("DK_Top", W, 0.040, (0, D / 2 - 0.020, z), M["blue"], facing="+Z", thick=0.0002),
             S.plate("DK_Bot", W, 0.010, (0, -D / 2 + 0.005, z), M["lblue"], facing="+Z", thick=0.0002)]
    zt = z + 0.0003
    parts.append(SF.ttext("DK_Name", "DENTANURSE", 0.0150, (0, D / 2 - 0.018, zt), M["white"], font="ariblk.ttf"))
    parts.append(SF.ttext("DK_Sub", "FIRST AID KIT FOR TEETH", 0.0068, (0, D / 2 - 0.032, zt), M["white"], spacing=1.1))
    # simple tooth mark: crown and two roots
    tx, ty = -0.050, -0.012
    parts.append(S.obj("DK_ToothC", S.rbox((0.026, 0.016, 0.0006), (tx, ty + 0.006, zt), 0.007, 2, 6), M["blue"]))
    for sx in (-1, 1):
        parts.append(S.obj(f"DK_ToothR{sx}", S.rbox((0.009, 0.020, 0.0006), (tx + sx * 0.0075, ty - 0.008, zt),
                                                    0.0044, 2, 6), M["blue"]))
    lines = ["re-fix lost crowns", "replace lost fillings", "dress broken teeth", "until you reach a dentist"]
    for i, ln in enumerate(lines):
        parts.append(SF.ttext(f"DK_L{i}", ln, 0.0058, (-0.026, 0.000 - i * 0.0095, zt), M["ink"], font="arial.ttf",
                              align="LEFT"))
    parts.append(SF.ttext("DK_Flat", "FLAT PACK", 0.0052, (0, -D / 2 + 0.005, zt), M["blue"], spacing=1.3))
    return parts


def mirror(M, loc, rot):
    parts = [S.obj("MR_Handle", S.cyl_bm(0.0042, 0.100, (0, 0, 0), "X", 24, r2=0.0036), M["handle"]),
             S.obj("MR_Shank", S.cyl_bm(0.0013, 0.026, (0.062, 0, 0), "X", 16), M["steel"]),
             S.obj("MR_Rim", S.cyl_bm(0.0115, 0.0030, (0.082, 0, 0.0010), "Z", 48), M["steel"]),
             S.obj("MR_Glass", S.cyl_bm(0.0102, 0.0006, (0.082, 0, 0.0027), "Z", 48), M["mirror"])]
    for k in range(10):
        parts.append(S.obj(f"MR_Grip{k}", S.cyl_bm(0.0044, 0.0012, (-0.040 + k * 0.006, 0, 0), "X", 24), M["handle"]))
    S.group("MR", parts, (loc[0], loc[1], 0.0045), (0, 0, rot))


def tweezers(M, loc, rot):
    parts = []
    for k, sy in enumerate((-1, 1)):
        pts = [(-0.050, 0.0, 0.0), (0.0, sy * 0.0045, 0.0), (0.050, sy * 0.0012, 0.0)]
        parts.append(SF.ribbon(f"TW_Arm{k}", pts, 0.0035, 0.0012, M["handle"], side=(0, 0, 1)))
        parts[-1].location.z = 0.0018 + k * 0.0002
    parts.append(S.obj("TW_End", S.rbox((0.008, 0.0042, 0.0042), (-0.052, 0, 0.0021), 0.0012, 2, 3), M["handle"]))
    S.group("TW", parts, loc, (0, 0, rot))


def spatula(M, loc, rot):
    p = [S.obj("SP_Handle", S.rbox((0.090, 0.0055, 0.0022), (0, 0, 0.0011), 0.0025, 2, 4), M["steel"]),
         S.obj("SP_Blade", S.rbox((0.018, 0.0085, 0.0008), (0.052, 0, 0.0004), 0.0040, 2, 6), M["steel"])]
    S.group("SP", p, loc, (0, 0, rot))


def pot(name, M, cap, loc, label):
    b = S.obj(f"{name}_Body", S.lathe_bm([(0, 0), (0.0105, 0), (0.0110, 0.002), (0.0110, 0.016), (0, 0.016)],
                                          (0, 0, 0), 40), M["potw"])
    c = S.obj(f"{name}_Cap", S.lathe_bm([(0, 0.0150), (0.0122, 0.0150), (0.0122, 0.0230), (0.0115, 0.0238),
                                          (0, 0.0238)], (0, 0, 0), 40), M[cap])
    S.soften(c, 0.0005, 2, 30)
    t = SF.ttext(f"{name}_T", label, 0.0040, (0, -0.0124, 0.0090), M["ink"], font="arialbd.ttf")
    t.rotation_euler = (math.radians(90), 0, 0)
    S.group(name, [b, c, t], loc, (0, 0, 0))


def build_model():
    S.clear_product()
    M = mats()
    S.group("DK_Pack", pack(M), (-0.055, 0.030, 0), (0, 0, math.radians(-4)))
    # contents in front and to the right
    mirror(M, (0.065, -0.085, 0), math.radians(8))
    tweezers(M, (-0.075, -0.075, 0), math.radians(-6))
    spatula(M, (-0.080, -0.100, 0), math.radians(-2))
    pot("PT_Powder", M, "capb", (0.080, 0.050, 0), "POWDER")
    pot("PT_Liquid", M, "capy", (0.108, 0.030, 0), "LIQUID")
    for k in range(3):
        c = S.obj(f"DK_Cotton{k}", S.cyl_bm(0.0050, 0.036, (0, 0, 0), "X", 24), M["cotton"])
        S.soften(c, 0.0035, 3, 25)
        c.location = (0.075 + k * 0.004, -0.010 - k * 0.0105, 0.0050)
        c.rotation_euler = (0, 0, math.radians(18 - k * 4))
    sb = SF.sachet("DK_Needle", 0.022, 0.095, 0.004, (0, 0, 0), M["pack"], M["pseal"], seal=0.004)
    win = SF.decal("DK_NeedleWin", 0.012, 0.070, (0, -0.004, 0.03), M["film"], sb, 0.0003, cuts=4)
    win.parent = sb.parent
    ndl = S.obj("DK_NeedleHub", S.cyl_bm(0.0025, 0.016, (0, 0.020, 0.0048), "Y", 16), M["capb"])
    ndl.parent = sb.parent
    shaft = S.obj("DK_NeedleShaft", S.cyl_bm(0.0004, 0.036, (0, -0.006, 0.0048), "Y", 8), M["steel"])
    shaft.parent = sb.parent
    sb.parent.location = (0.145, 0.000, 0)
    sb.parent.rotation_euler = (0, 0, math.radians(-10))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    S.group("DK_Layout", [o for o in S.prod_coll().objects if o.parent is None], (0, 0, 0), (0, 0, math.radians(8)))
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
