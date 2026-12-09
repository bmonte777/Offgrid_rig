"""Medication pouch, hero flat-lay (item: data/items/comms/medication-pouch.json).

An assembled set of medicine categories, not one product, so there is no size to look up; the
layout uses typical sizes (estimates): a zipped organiser pouch about 200 x 130 x 50 mm, clear
resealable bags about 100 x 120 mm, blister strips 2 x 5 tablets, a 30 ml amber bottle, a
10 ml dropper bottle, a 25 g ointment tube and oral-rehydration sachets. 0.5 kg in all (pick).
Shown as a flat-lay (DESIGN.md, kits): the grey pouch with its MEDICATION card at the back, and
in front six labelled bags, one per category group from pick.specs.categories: pain and fever,
allergy, stomach (with rehydration salts), skin and burns, eyes and ears, and each person's
regular medicines (3-month supply). Labels name categories only, never a product or a dose, as
the item requires; the contents are unbranded generic packs. A folded instruction card lies
beside the bags ("instructions kept with each category").
No outside assets: everything is scripted (tools/blender/soft.py); nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/medication_pouch.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF
for _m in (MAT, S, studio, SF):
    importlib.reload(_m)

ITEM = "medication-pouch"
HAND = "Inkfree.ttf"


def mats():
    return {
        "pouch": MAT.fabric("MP_Pouch", "#4a4f55", 0.9, weave=2600, strength=0.35, sheen=0.25),
        "bind": MAT.fabric("MP_Bind", "#1b1c1e", 0.85, weave=3000, strength=0.25, sheen=0.2),
        "tape": MAT.fabric("MP_Tape", "#1b1c1e", 0.85, weave=3000, strength=0.25, sheen=0.2),
        "zip": MAT.threaded("MP_Zip", "#1e1f21", 0.45, 0.0011, "X"),
        "metal": MAT.metal("MP_Metal", "#6a6c6f", 0.35),
        "pull": MAT.rubber("MP_Pull", "#1d1d1e", 0.6),
        "film": SF.film("MP_Film", "#f3f5f5", 0.08),
        "white_print": SF.paper("MP_Panel", "#f5f4f0"),
        "card": SF.paper("MP_Card", "#f4f2ec"),
        "ink": MAT.simple("MP_Ink", MAT.srgb("#1a1a1c"), 0.5),
        "marker": MAT.simple("MP_Marker", MAT.srgb("#14213f"), 0.45),
        "red": MAT.simple("MP_Red", MAT.srgb("#b3150f"), 0.5),
        "foil": SF.foil("MP_Foil", "#cdd0d3", 0.3),
        "domes": SF.film("MP_Domes", "#f6f7f7", 0.05),
        "pill_w": MAT.plastic("MP_PillW", "#f1efe9", 0.55, 3000, 0.02),
        "pill_y": MAT.plastic("MP_PillY", "#e7c75a", 0.45, 3000, 0.02),
        "pill_p": MAT.plastic("MP_PillP", "#e6a3b8", 0.45, 3000, 0.02),
        "amber": MAT.clear_plastic("MP_Amber", "#8a4a12", 0.08, 1.5),
        "capw": MAT.plastic("MP_CapW", "#f2f2ef", 0.4, 2600, 0.04),
        "capb": MAT.plastic("MP_CapB", "#2a5aa8", 0.4, 2600, 0.04),
        "tube": MAT.metal("MP_Tube", "#e9ebed", 0.35),
        "sachet": SF.gloss_print("MP_Sachet", "#e8eef4", 0.3),
        "sseal": SF.crimp("MP_SSeal", "#dfe5ea", 0.0012, 0.35),
        "orange": MAT.simple("MP_Orange", MAT.srgb("#e07a1f"), 0.5),
        "green": MAT.simple("MP_Green", MAT.srgb("#2f8a4a"), 0.5),
        "lblue": MAT.simple("MP_LBlue", MAT.srgb("#3f78c4"), 0.5),
    }


def pouch(M, loc, rot):
    w, d, h = 0.200, 0.130, 0.050
    R = 0.018
    body = SF.pillow("MP_Body", (w, d, h), (0, 0, h / 2), R, M["pouch"], bulge=0.007, bulge_sides=0.003, cuts=48,
                     wr=0.0016, wr_scale=0.02)
    parts = [body]
    zc = h * 0.55
    parts.append(SF.zip_loop("MP", w / 2 + 0.002, d / 2 + 0.002, R, zc, M, teeth_r=0.0018, tape_w=0.007))
    for k, dz in enumerate((-0.0045, 0.0045)):
        parts.append(S.tube(f"MP_Pipe{k}", SF.rrect_pts(w / 2 + 0.0018, d / 2 + 0.0018, R, zc + dz, 10), 0.0022,
                            M["bind"], smooth_pts=False, res=2, bevel_res=4))
    SF.zip_pull("MP_PullA", (0.040, -d / 2 - 0.0055, zc), M, 0.0, -1, 0.024)
    # clear card window on the lid with a printed card
    win = SF.decal("MP_Card", 0.090, 0.050, (0.0, 0.006, h + 0.03), M["card"], body, 0.0008, cuts=10)
    t1 = SF.ttext("MP_T1", "MEDICATION", 0.0095, (0.0, 0.016, h + 0.03), M["ink"], spacing=1.1)
    t2 = SF.ttext("MP_T2", "30-day baseline  ·  family", 0.0052, (0.0, 0.003, h + 0.03), M["ink"], font="arial.ttf")
    t3 = SF.ttext("MP_T3", "check dates every 3 months", 0.0048, (0.0, -0.008, h + 0.03), M["red"], font="arial.ttf")
    for o in (t1, t2, t3):
        SF.stick(o, body, 0.0012)
    frame = SF.decal("MP_Win", 0.098, 0.058, (0.0, 0.006, h + 0.03), M["bind"], body, 0.0004, cuts=10)
    parts += [win, t1, t2, t3, frame]
    for o in list(S.prod_coll().objects):
        if o.name.startswith("MP_") and o.parent is None and o not in parts:
            parts.append(o)
    S.group("MP_Pouch", parts, loc, (0, 0, rot))


def bag(name, M, loc, rot, label, contents):
    """Clear bag with a handwritten category label; `contents` builds the items inside (bag-local)."""
    w, h = 0.100, 0.122
    g, pnl = SF.ziplock(name, w, h, (0, 0, 0), M, 0.0, strip="#2d63b5", t=0.012)
    film = [o for o in g.children if o.name.endswith("_Film")][0]
    pnl.location.z = 0.0123
    lines = label.split("\n")
    for i, ln in enumerate(lines):
        t = SF.ttext(f"{name}_L{i}", ln, 0.0090 if len(lines) == 1 else 0.0074,
                     (0, h / 2 - 0.024 - (i - (len(lines) - 1) / 2) * 0.0088 + 0.0005, 0.0128), M["marker"], font=HAND)
        t.parent = g
    for o in contents():
        if o.parent is None:
            o.parent = g
    g.location = loc
    g.rotation_euler = (0, 0, rot)
    return g


def build_model():
    S.clear_product()
    M = mats()
    pouch(M, (-0.255, -0.075, 0), math.radians(87))

    def pain():
        a = SF.blister("PB1", 5, 2, 0.013, (0.0, -0.012, 0.0012), M["foil"], M["domes"], M["pill_w"], math.radians(90),
                       0.0045, 0.0032)
        b = SF.blister("PB2", 5, 2, 0.013, (0.008, -0.020, 0.0040), M["foil"], M["domes"], M["pill_y"],
                       math.radians(80), 0.0040, 0.0030, oval=1.5)
        return [a.parent, b.parent]

    def allergy():
        a = SF.blister("AB1", 5, 2, 0.012, (0.0, -0.015, 0.0012), M["foil"], M["domes"], M["pill_p"], math.radians(95),
                       0.0038, 0.0028)
        b1, g1 = SF.squeeze_tube("AT1", 0.0048, 0.060, (-0.030, -0.042, 0.0012), M["tube"], M["capw"],
                                 rot_z=math.radians(-4))
        lab = SF.decal("AT1_Band", 0.035, 0.008, (0.030, 0.0, 0.03), M["lblue"], b1, 0.0003, cuts=12)
        lab.parent = g1
        lab.location = (0.030, 0.0, 0.03)
        return [a.parent, g1]

    def stomach():
        out = []
        for k in range(3):
            b = SF.sachet(f"OR{k}", 0.075, 0.042, 0.004, (0.0, -0.002 - k * 0.022, 0.0012 + k * 0.0030), M["sachet"],
                          M["sseal"], seal=0.004, rot_z=math.radians(4 - k * 5))
            out.append(b.parent)
            stp = SF.decal(f"OR{k}_Band", 0.050, 0.010, (0, 0, 0.03), M["orange"], b, 0.0003, cuts=4)
            stp.parent = b.parent
        a = SF.blister("SB1", 4, 2, 0.012, (0.012, -0.044, 0.0080), M["foil"], M["domes"], M["pill_w"], 0.2, 0.0040, 0.003)
        out.append(a.parent)
        return out

    def skin():
        b1, g1 = SF.squeeze_tube("ST1", 0.0055, 0.068, (-0.040, -0.008, 0.0012), M["tube"], M["capw"],
                                 rot_z=math.radians(-6))
        lab = SF.decal("ST1_Band", 0.045, 0.010, (0.030, 0.0, 0.03), M["green"], b1, 0.0004, cuts=12)
        lab.parent = g1
        lab.location = (0.030, 0.0, 0.03)
        b2, g2 = SF.squeeze_tube("ST2", 0.0048, 0.056, (-0.032, -0.036, 0.0012), M["tube"], M["capb"],
                                 rot_z=math.radians(4))
        return [g1, g2]

    def eyes():
        out = []
        for k in range(5):     # single-dose eye-wash vials
            v = S.obj(f"EV{k}", S.lathe_bm([(0, 0), (0.0036, 0.001), (0.0036, 0.030), (0.0015, 0.034), (0.0015, 0.040),
                                             (0.0045, 0.041), (0.0045, 0.047), (0, 0.047)], (0, 0, 0), 24), M["domes"])
            v.location = (-0.030 + k * 0.0003, 0.002 - k * 0.0085, 0.0048)
            v.rotation_euler = (0, math.radians(90), math.radians(2))
            out.append(v)
        for k in range(3):
            SF.sachet(f"ES{k}", 0.026, 0.036, 0.0030, (-0.026 + k * 0.026, -0.044, 0.0012), M["sachet"], M["sseal"],
                      seal=0.003, rot_z=math.radians(k * 3))
        return out + [o for o in S.prod_coll().objects if o.name in ("ES0", "ES1", "ES2")]

    def personal():
        a = SF.blister("PB3", 5, 2, 0.013, (0.0, -0.008, 0.0012), M["foil"], M["domes"], M["pill_w"], 0.0, 0.0042, 0.003)
        b = SF.blister("PB4", 5, 2, 0.013, (0.004, -0.040, 0.0012), M["foil"], M["domes"], M["pill_y"], math.radians(4),
                       0.0040, 0.003, oval=1.5)
        return [a.parent, b.parent]

    specs = [("BG_Pain", "PAIN / FEVER\nadult + child", pain),
             ("BG_Allergy", "ALLERGY\noral + skin", allergy),
             ("BG_Stomach", "STOMACH\nORS · nausea", stomach),
             ("BG_Skin", "SKIN · BURNS\nantiseptic", skin),
             ("BG_Eyes", "EYES / EARS\nwash · drops", eyes),
             ("BG_Personal", "REGULAR MEDS\n3 months + reserve", personal)]
    for i, (nm, lab, fn) in enumerate(specs):
        col, row = i % 3, i // 3
        x = -0.120 + col * 0.112
        y = 0.0 - row * 0.135
        bag(nm, M, (x + (0.004 if row else 0), y, row * 0.0), math.radians((-3, 2, -1, 3, -2, 1)[i]), lab, fn)
    # reserve supply: amber pharmacy bottle beside the regular-medicines bag
    b, c, g = SF.bottle("PP_Bt", 0.016, 0.068, (0.0, 0.0, 0.0), M["amber"], M["capw"],
                        rot=(0, math.radians(90), math.radians(-8)))
    lab = S.obj("PP_Lab", S.cyl_bm(0.0163, 0.034, (0, 0, 0.026), "Z", 48), M["card"])
    lab.parent = g
    g.location = (0.165, 0.035, 0.016)
    # instruction card beside the bags
    card = SF.label("MP_Instr", 0.070, 0.100, (0.200, -0.095, 0.0), M["card"], math.radians(-8), r=0.002)
    lines = ["INSTRUCTIONS", "", "1  read the category card", "2  check allergies on", "    the person's card",
             "3  note time and dose", "    in the log", "", "doctor's list inside"]
    for i, ln in enumerate(lines):
        if not ln:
            continue
        t = SF.ttext(f"MP_I{i}", ln, 0.0058 if i == 0 else 0.0040, (-0.030, 0.038 - i * 0.0085, 0.0003), M["ink"],
                     font="arialbd.ttf" if i == 0 else "arial.ttf", align="LEFT")
        t.parent = card
    SF.cross_decal("MP_ICross", 0.012, 0.004, (0.022, -0.038, 0.0003), M["red"]).parent = card


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    S.group("MP_Layout", [o for o in S.prod_coll().objects if o.parent is None], (0, 0, 0), (0, 0, math.radians(6)))
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
