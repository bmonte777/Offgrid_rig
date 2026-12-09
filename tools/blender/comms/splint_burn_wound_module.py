"""Splint, burn and wound-care module, hero flat-lay (item: data/items/comms/splint-burn-wound-module.json).

Parts from the pick (pick.dimensions_mm null; standard sizes, no search):
- SAM Splint 36 in (91.4 x 11 cm, pick.specs) rolled as sold, roll about 85 mm across, orange
  outside and blue inside; SAM Junior 18 in (46 x 11 cm) folded in thirds;
- Burnshield hydrogel: 2 x 10 x 10 cm dressing sachets, 1 x 20 x 20 cm foam dressing pack, and
  the 125 ml pump spray (bottle about 45 mm across and 140 mm long, estimate);
- a small roll of cling film for covering burns (about 120 mm long, estimate);
- wound top-ups: a 20 ml irrigation syringe with catheter tip, a 30 ml povidone-iodine bottle,
  wound-closure strip envelopes, transparent film dressings and benzoin swab sachets.
About 1.1 kg (pick, estimate). Shown as a flat-lay (DESIGN.md, kits) with a slim red module
pouch labelled for the module at the back. Pack prints are simplified (Burnshield name and size
only). No outside assets: everything is scripted (tools/blender/soft.py); nothing downloaded or
bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/splint_burn_wound_module.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF
for _m in (MAT, S, studio, SF):
    importlib.reload(_m)

ITEM = "splint-burn-wound-module"


def mats():
    return {
        "pouch": MAT.fabric("SW_Pouch", "#9f1813", 0.9, weave=2600, strength=0.35, sheen=0.25),
        "bind": MAT.fabric("SW_Bind", "#1b1c1e", 0.85, weave=3000, strength=0.25, sheen=0.2),
        "tape": MAT.fabric("SW_Tape", "#1b1c1e", 0.85, weave=3000, strength=0.25, sheen=0.2),
        "zip": MAT.threaded("SW_Zip", "#1e1f21", 0.45, 0.0011, "X"),
        "metal": MAT.metal("SW_Metal", "#6a6c6f", 0.35),
        "pull": MAT.rubber("SW_Pull", "#1d1d1e", 0.6),
        "white": MAT.simple("SW_White", MAT.srgb("#f1f0ec"), 0.5),
        "ink": MAT.simple("SW_Ink", MAT.srgb("#1a1a1c"), 0.5),
        "red": MAT.simple("SW_Red", MAT.srgb("#c0221d"), 0.5),
        "bsred": MAT.simple("SW_BsRed", MAT.srgb("#d0401b"), 0.45),
        "blue": MAT.simple("SW_Blue", MAT.srgb("#1f4f9a"), 0.45),
        "sam_o": MAT.fabric("SW_SamO", "#e8681c", 0.85, weave=900, strength=0.15, sheen=0.1),
        "sam_b": MAT.fabric("SW_SamB", "#2f5f9f", 0.85, weave=900, strength=0.15, sheen=0.1),
        "foil": SF.foil("SW_Foil", "#d3d5d7", 0.3),
        "fseal": SF.crimp("SW_FSeal", "#c8cacc", 0.0012, 0.35, 1.0),
        "pack": SF.gloss_print("SW_Pack", "#f3f2ee", 0.3),
        "pseal": SF.crimp("SW_PSeal", "#e6e5e1", 0.0012, 0.4),
        "bottle": MAT.plastic("SW_Bottle", "#f2f2ef", 0.35, 2600, 0.03),
        "capr": MAT.plastic("SW_CapR", "#c8331b", 0.38, 2600, 0.03),
        "clear": MAT.clear_plastic("SW_Clear", "#f4f6f7", 0.05, 1.49),
        "film": SF.film("SW_Film", "#eef2f2", 0.22),
        "core": SF.paper("SW_Core", "#b48a5a", 0.8, 0.1),
        "amber": MAT.clear_plastic("SW_Amber", "#5a2a0a", 0.06, 1.5),
        "iod": SF.gloss_print("SW_Iod", "#e2b23a", 0.3),
        "plunger": MAT.plastic("SW_Plunger", "#f0f0ee", 0.4, 2600, 0.03),
        "rubber": MAT.rubber("SW_Rubber", "#2a2b2d", 0.6),
        "strip": SF.gloss_print("SW_Strip", "#e9edf2", 0.3),
    }


def pouch(M, loc, rot):
    w, d, h = 0.220, 0.130, 0.040
    R = 0.016
    before = set(S.prod_coll().objects)
    body = SF.pillow("SW_Body", (w, d, h), (0, 0, h / 2), R, M["pouch"], bulge=0.005, bulge_sides=0.003, cuts=48,
                     wr=0.0014, wr_scale=0.02)
    zc = h * 0.55
    SF.zip_loop("SW", w / 2 + 0.002, d / 2 + 0.002, R, zc, M, teeth_r=0.0018, tape_w=0.007)
    for k, dz in enumerate((-0.0045, 0.0045)):
        S.tube(f"SW_Pipe{k}", SF.rrect_pts(w / 2 + 0.0018, d / 2 + 0.0018, R, zc + dz, 10), 0.0022, M["bind"],
               smooth_pts=False, res=2, bevel_res=4)
    SF.zip_pull("SW_PullA", (0.050, -d / 2 - 0.0055, zc), M, 0.0, -1, 0.024)
    SF.decal("SW_Lab", 0.150, 0.034, (0.0, 0.0, h + 0.03), M["white"], body, 0.0005, cuts=14)
    SF.stick(SF.ttext("SW_T1", "SPLINT · BURN · WOUND", 0.0095, (0, 0.003, h + 0.03), M["ink"], spacing=1.05),
             body, 0.0009)
    SF.stick(SF.ttext("SW_T2", "module 3  ·  add to main kit", 0.0055, (0, -0.010, h + 0.03), M["red"],
                      font="arial.ttf"), body, 0.0009)
    parts = [o for o in S.prod_coll().objects if o not in before and o.parent is None]
    S.group("SW_Pouch", parts, loc, (0, 0, rot))


def burn_sachet(name, M, size, loc, rot, foam=False):
    w = size
    t = 0.010 if foam else 0.006
    b = SF.sachet(name, w, w * (1.18 if not foam else 1.1), t, (0, 0, 0), M["foil"], M["fseal"], seal=0.008, wr=0.0004)
    h = w * (1.18 if not foam else 1.1)
    band = SF.decal(f"{name}_Band", w - 0.024, h * 0.34, (0, h * 0.12, 0.05), M["bsred"], b, 0.0004, cuts=10)
    ts = [SF.ttext(f"{name}_T1", "BURNSHIELD", w * 0.085, (0, h * 0.15, 0.05), M["white"]),
          SF.ttext(f"{name}_T2", ("20 x 20 cm  ·  foam" if foam else "10 x 10 cm  ·  hydrogel"), w * 0.050,
                   (0, h * 0.03, 0.05), M["white"], font="arial.ttf"),
          SF.ttext(f"{name}_T3", "burn dressing  ·  sterile", w * 0.045, (0, -h * 0.20, 0.05), M["ink"], font="arial.ttf")]
    for o in ts:
        SF.stick(o, b, 0.0008)
    for o in [band] + ts:
        o.parent = b.parent
    b.parent.location = loc
    b.parent.rotation_euler = (0, 0, rot)


def spray(M, loc, rot):
    r, L = 0.0225, 0.105
    body = S.obj("SP_Body", S.lathe_bm([(0, 0), (0.021, 0), (r, 0.004), (r, L - 0.018), (0.016, L - 0.006),
                                         (0.010, L), (0, L)], (0, 0, 0), 48), M["bottle"])
    lab = S.obj("SP_Lab", S.cyl_bm(r + 0.0002, 0.050, (0, 0, 0.040), "Z", 48), M["pack"])
    band = S.obj("SP_Band", S.cyl_bm(r + 0.0004, 0.016, (0, 0, 0.052), "Z", 48), M["bsred"])
    collar = S.obj("SP_Collar", S.cyl_bm(0.0115, 0.010, (0, 0, L + 0.004), "Z", 40), M["capr"])
    head = S.obj("SP_Head", S.rbox((0.020, 0.024, 0.020), (0, 0, L + 0.019), 0.006, 2, 6), M["capr"])
    S.soften(head, 0.001, 2, 30)
    noz = S.obj("SP_Noz", S.cyl_bm(0.003, 0.010, (0, -0.014, L + 0.022), "Y", 16), M["capr"])
    return S.group("SP", [body, lab, band, collar, head, noz], loc, (0, math.radians(90), rot))


def cling(M, loc, rot):
    L, r = 0.120, 0.017
    parts = [S.obj("CF_Roll", S.cyl_bm(r, L, (0, 0, 0), "X", 48), M["film"]),
             S.obj("CF_Core", S.cyl_bm(0.0125, L + 0.002, (0, 0, 0), "X", 48), M["core"])]
    S.cut(parts[1], S.cyl_bm(0.0105, L + 0.01, (0, 0, 0), "X", 48), "CF_Bore")
    sheet = SF.decal("CF_Sheet", 0.100, 0.026, (0.0, -r - 0.012, -r + 0.0003), M["film"])
    S.group("CF", parts + [sheet], (loc[0], loc[1], r), (0, 0, rot))


def irrigation_syringe(M, loc, rot):
    r, L = 0.0105, 0.085
    parts = [S.obj("IS_Barrel", S.cyl_bm(r, L, (L / 2, 0, 0), "X", 32), M["clear"]),
             S.obj("IS_Cone", S.cyl_bm(0.004, 0.010, (L + 0.005, 0, 0), "X", 24, r2=0.0024), M["clear"]),
             S.obj("IS_Cath", S.cyl_bm(0.0018, 0.032, (L + 0.026, 0, 0), "X", 16, r2=0.0012), M["plunger"]),
             S.obj("IS_Flange", S.rbox((0.003, 0.040, 0.022), (0.0, 0, 0), 0.006, 0, 4), M["clear"]),
             S.obj("IS_Plunger", S.cyl_bm(0.006, 0.060, (-0.012, 0, 0), "X", 24), M["plunger"]),
             S.obj("IS_Seal", S.cyl_bm(r - 0.0006, 0.008, (0.040, 0, 0), "X", 24), M["rubber"]),
             S.obj("IS_Thumb", S.cyl_bm(0.012, 0.003, (-0.043, 0, 0), "X", 32), M["plunger"])]
    for k in range(8):
        parts.append(S.obj(f"IS_Mk{k}", S.box_bm((0.0005, 0.006 if k % 2 else 0.009, 0.0003),
                                                  (0.012 + k * 0.009, 0, r + 0.0001)), M["ink"]))
    S.group("IS", parts, (loc[0], loc[1], 0.0222 / 2 + 0.0002), (0, 0, rot))


def build_model():
    S.clear_product()
    M = mats()
    pouch(M, (-0.090, 0.150, 0), math.radians(-3))
    # SAM 36 in rolled, roll axis across the layout
    SF.rolled_splint("SW_Sam", 0.110, 0.018, 3.6, 0.0042, (-0.250, 0.030, 0), M["sam_o"], M["sam_b"],
                     math.radians(90), gap=0.0010)
    # SAM Junior folded in thirds: three flat layers, blue side up on top
    for k in range(3):
        mat = M["sam_b"] if k % 2 == 0 else M["sam_o"]
        S.soften(S.obj(f"SW_Jr{k}", S.rbox((0.153, 0.110, 0.0040), (0.0, 0.0, 0.0020 + k * 0.0043), 0.006, 2, 6), mat),
                 0.0015, 3, 30)
    S.group("SW_Junior", [o for o in S.prod_coll().objects if o.name.startswith("SW_Jr")], (-0.235, -0.110, 0),
            (0, 0, math.radians(84)))
    burn_sachet("BS10a", M, 0.100, (-0.085, -0.010, 0.0), math.radians(-6))
    burn_sachet("BS10b", M, 0.100, (-0.072, -0.030, 0.0072), math.radians(4))
    burn_sachet("BS20", M, 0.140, (0.065, 0.010, 0.0), math.radians(3), foam=True)
    spray(M, (0.130, 0.120, 0.0225), math.radians(-4))
    cling(M, (0.225, 0.010, 0), math.radians(78))
    irrigation_syringe(M, (-0.080, -0.150, 0), math.radians(2))
    # povidone-iodine bottle lying down
    b, c, g = SF.bottle("SW_Iod", 0.0145, 0.068, (0, 0, 0), M["amber"], M["capr"],
                        rot=(0, math.radians(90), math.radians(-10)))
    lab = S.obj("SW_IodLab", S.cyl_bm(0.0148, 0.030, (0, 0, 0.024), "Z", 48), M["iod"])
    lab.parent = g
    g.location = (0.060, -0.115, 0.0146)
    # closure-strip envelopes, film dressings and benzoin swabs
    for k in range(3):
        sb = SF.sachet(f"CS{k}", 0.052, 0.110, 0.0025, (0, 0, 0), M["strip"], M["pseal"], seal=0.004)
        bnd = SF.decal(f"CS{k}_B", 0.040, 0.014, (0, 0.030, 0.03), M["blue"], sb, 0.0003, cuts=6)
        bnd.parent = sb.parent
        sb.parent.location = (0.150 + k * 0.016, -0.120 - k * 0.006, k * 0.0032)
        sb.parent.rotation_euler = (0, 0, math.radians(80 + k * 6))
    for k in range(2):
        sb = SF.sachet(f"FD{k}", 0.075, 0.095, 0.0025, (0, 0, 0), M["pack"], M["pseal"], seal=0.005)
        win = SF.decal(f"FD{k}_W", 0.050, 0.060, (0, -0.005, 0.03), M["film"], sb, 0.0003, cuts=6)
        win.parent = sb.parent
        sb.parent.location = (0.070 + k * 0.012, -0.160 - k * 0.010, k * 0.0032)
        sb.parent.rotation_euler = (0, 0, math.radians(-10 + k * 7))
    for k in range(3):
        sb = SF.sachet(f"BZ{k}", 0.034, 0.050, 0.0025, (0, 0, 0), M["foil"], M["fseal"], seal=0.004)
        sb.parent.location = (0.255 + k * 0.006, -0.090 - k * 0.030, k * 0.0010)
        sb.parent.rotation_euler = (0, 0, math.radians(10 - k * 12))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.7)
    build_model()
    S.group("SW_Layout", [o for o in S.prod_coll().objects if o.parent is None], (0, 0, 0), (0, 0, math.radians(6)))
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
