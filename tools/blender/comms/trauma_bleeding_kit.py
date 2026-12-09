"""Reecoil Deploy bleeding-control kit, hero flat-lay (item: data/items/comms/trauma-bleeding-kit.json).

The pick is two identical sets; one set is shown (DESIGN.md, several units). pick.dimensions_mm
is null and one WebSearch found no published size (one retailer lists a 1 x 1 x 1 cm
placeholder), so the pouch is an estimate: about 180 x 110 x 65 mm, about 0.4 kg packed.
Contents (pick.specs.contents and purpose), at standard sizes, no search:
- C-A-T Gen 7 tourniquet in orange, folded as packed: about 150 x 45 x 35 mm, black windlass
  rod 9.5 mm x 110 mm, windlass clip and the white TIME tab;
- 4-inch (10 cm) emergency (Israeli) bandage in its vacuum pack, about 150 x 100 x 30 mm;
- haemostatic Z-fold gauze in a foil pouch, about 160 x 110 mm;
- a pair of blue nitrile gloves, folded flat;
- 7.5-inch (190 mm) trauma shears.
Shown as a flat-lay (contents beside the closed pouch, as DESIGN.md allows for branded kits):
the black pouch with its rip-away hook-and-loop front panel, red pull loop and red cross patch
lies at the back; the contents are laid out in front. No outside assets: the pouch is scripted
(tools/blender/soft.py) with materials.fabric(); nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/trauma_bleeding_kit.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
import bmesh
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF
for _m in (MAT, S, studio, SF):
    importlib.reload(_m)

ITEM = "trauma-bleeding-kit"


def mats():
    return {
        "pouch": MAT.fabric("TK_Pouch", "#1b1c1d", 0.88, weave=2600, strength=0.35, sheen=0.3),
        "loop": MAT.fabric("TK_Loop", "#26272a", 0.95, weave=5200, strength=0.6, sheen=0.15),
        "web": MAT.fabric("TK_Web", "#101111", 0.85, weave=1400, strength=0.35, sheen=0.1),
        "redweb": MAT.fabric("TK_RedWeb", "#a5130f", 0.8, weave=1400, strength=0.35, sheen=0.3),
        "orange": MAT.fabric("TK_Orange", "#d9530e", 0.92, weave=1400, strength=0.6, sheen=0.15),
        "blackp": MAT.plastic("TK_BlackP", "#151617", 0.45, 2600, 0.05),
        "white": MAT.simple("TK_White", MAT.srgb("#ecebe7"), 0.5),
        "red": MAT.simple("TK_Red", MAT.srgb("#b3150f"), 0.5),
        "ink": MAT.simple("TK_Ink", MAT.srgb("#161616"), 0.5),
        "film": SF.film("TK_Film", "#f1f3f2", 0.10),
        "olive": MAT.fabric("TK_Olive", "#5d6248", 0.9, weave=1800, strength=0.4, sheen=0.2),
        "foil": SF.foil("TK_Foil", "#cfd1d3", 0.35),
        "fseal": SF.crimp("TK_FSeal", "#c4c6c8", 0.0012, 0.35, 1.0),
        "blue": MAT.simple("TK_Blue", MAT.srgb("#1f4f9a"), 0.45),
        "glove": MAT.plastic("TK_Glove", "#3d6fd0", 0.55, 900, 0.05),
        "steel": MAT.brushed_aluminium("TK_Steel", (0.72, 0.73, 0.74, 1), 0.25, "X"),
        "label": SF.paper("TK_Label", "#f2f1ec"),
    }


def pouch(M):
    w, d, h = 0.180, 0.110, 0.065
    body = SF.pillow("TK_PouchBody", (w, d, h), (0, 0, h / 2), 0.016, M["pouch"], bulge=0.006, bulge_sides=0.003,
                     cuts=48, wr=0.0014, wr_scale=0.02)
    # rip-away front panel: loop-fabric field stitched on the top face, with a red pull loop
    pnl = SF.pillow("TK_Panel", (w - 0.030, d - 0.026, 0.006), (0, 0, h + 0.0035), 0.003, M["loop"], bulge=0.0015,
                    cuts=24)
    SF.stick(pnl, body, 0.0)
    pnl.modifiers["Stick"].offset = 0.0025
    for k, x in enumerate((-0.045, 0.045)):
        mo = SF.decal(f"TK_Molle{k}", 0.025, d - 0.006, (x, 0, h + 0.03), M["web"], body, 0.0, cuts=4)
        mo.modifiers["Stick"].offset = 0.0045
        mo.modifiers.new("Thick", "SOLIDIFY").thickness = 0.0016
    loop = [(-w / 2 + 0.006, -0.020, h * 0.62), (-w / 2 - 0.016, -0.014, h * 0.55), (-w / 2 - 0.024, 0.0, h * 0.50),
            (-w / 2 - 0.016, 0.014, h * 0.55), (-w / 2 + 0.006, 0.020, h * 0.62)]
    SF.ribbon("TK_PullLoop", loop, 0.020, 0.0018, M["redweb"], side=(0, 0, 1))
    patch = SF.cross_decal("TK_Cross", 0.034, 0.011, (0, 0, h + 0.03), M["red"], body, 0.0)
    patch.modifiers["Stick"].offset = 0.0105
    SF.stick(SF.ttext("TK_Brand", "REECOIL", 0.0085, (0, -0.032, h + 0.03), M["white"], spacing=1.25), body, 0.0)
    return w, d


def tourniquet(M, loc, rot):
    parts = []
    L, Wd = 0.150, 0.038
    # strap folded back on itself: three nested loops of orange webbing standing on edge
    for k in range(3):
        hy = 0.017 - k * 0.0042
        pts = SF.rrect_pts(L / 2 - k * 0.0035, hy, hy - 0.0005, 0.0, 8)
        parts.append(SF.ribbon(f"TQ_Strap{k}", pts, Wd, 0.0016, M["orange"], side=(0, 0, 1)))
        parts[-1].location.z = Wd / 2
    top = Wd + 0.003
    rod = S.obj("TQ_Rod", S.cyl_bm(0.0048, 0.112, (-0.010, 0.0, top + 0.004), "X", 24), M["blackp"])
    S.soften(rod, 0.0008, 2, 30)
    parts.append(rod)
    for k in range(5):
        parts.append(S.obj(f"TQ_Grip{k}", S.cyl_bm(0.0051, 0.003, (-0.040 + k * 0.015, 0, top + 0.004), "X", 24),
                           M["blackp"]))
    clip = S.obj("TQ_Clip", S.rbox((0.022, 0.040, 0.016), (0.060, 0.0, top - 0.002), 0.004, 1, 4), M["blackp"])
    S.soften(clip, 0.001, 2, 30)
    parts.append(clip)
    tab = S.obj("TQ_Tab", S.rbox((0.034, 0.026, 0.0016), (-0.050, -0.030, 0.0008), 0.003, 2, 4), M["white"])
    parts.append(tab)
    parts.append(SF.ttext("TQ_Time", "TIME:", 0.0065, (-0.054, -0.026, 0.0018), M["ink"]))
    parts.append(S.obj("TQ_TabLine", S.box_bm((0.024, 0.0007, 0.0002), (-0.050, -0.036, 0.0017)), M["ink"]))
    S.group("TQ", parts, loc, (0, 0, rot))


def bandage(M, loc, rot):
    w, d, t = 0.150, 0.100, 0.030
    core = SF.pillow("BD_Core", (w - 0.016, d - 0.016, t), (0, 0, t / 2), 0.010, M["olive"], bulge=0.003, cuts=30,
                     wr=0.0012, wr_scale=0.012)
    film = SF.pillow("BD_Film", (w - 0.012, d - 0.012, t + 0.002), (0, 0, t / 2 + 0.0005), 0.010, M["film"],
                     bulge=0.003, cuts=30)
    seal = S.obj("BD_Seal", S.rbox((w, d, 0.0006), (0, 0, 0.0004), 0.004, 2, 4),
                 SF.crimp("BD_SealM", "#d6d8d5", 0.0012, 0.25))
    lab = S.plate("BD_Label", 0.090, 0.040, (0, 0, t + 0.0035), M["label"], facing="+Z", thick=0.0002)
    SF.stick(lab, film, 0.0006)
    txt = [SF.ttext("BD_T1", "EMERGENCY BANDAGE", 0.0060, (0, 0.009, t + 0.006), M["ink"]),
           SF.ttext("BD_T2", "4\" / 10 cm  ·  sterile", 0.0048, (0, -0.002, t + 0.006), M["ink"], font="arial.ttf"),
           SF.ttext("BD_T3", "pressure dressing", 0.0042, (0, -0.012, t + 0.006), M["red"], font="arial.ttf")]
    for o in txt:
        SF.stick(o, film, 0.0010)
    S.group("BD", [core, film, seal, lab] + txt, loc, (0, 0, rot))


def gauze(M, loc, rot):
    b = SF.sachet("GZ", 0.160, 0.110, 0.012, (0, 0, 0), M["foil"], M["fseal"], seal=0.008, wr=0.0004)
    band = SF.decal("GZ_Band", 0.128, 0.034, (0, 0.012, 0.03), M["blue"], b, 0.0004)
    t1 = SF.ttext("GZ_T1", "HAEMOSTATIC GAUZE", 0.0072, (0, 0.016, 0.03), M["white"])
    t2 = SF.ttext("GZ_T2", "Z-fold  ·  7.6 cm x 3 m", 0.0050, (0, 0.004, 0.03), M["white"], font="arial.ttf")
    t3 = SF.ttext("GZ_T3", "pack wound  ·  press 3 min", 0.0050, (0, -0.022, 0.03), M["ink"], font="arial.ttf")
    for o in (t1, t2, t3):
        SF.stick(o, b, 0.0008)
    g = b.parent
    for o in (band, t1, t2, t3):
        o.parent = g
    g.location = loc
    g.rotation_euler = (0, 0, rot)


def glove(name, M, loc, rot, flip=1):
    """Flat nitrile glove (palm down) from rounded slabs: cuff, palm, four fingers, thumb."""
    t = 0.0045
    parts = [S.obj(f"{name}_Palm", S.rbox((0.085, 0.095, t), (0, 0, t / 2), 0.014, 2, 6), M["glove"]),
             S.obj(f"{name}_Cuff", S.rbox((0.080, 0.070, t * 0.7), (0, -0.075, t * 0.35), 0.006, 2, 4), M["glove"])]
    for k, (x, ln) in enumerate(((-0.030, 0.062), (-0.010, 0.074), (0.010, 0.070), (0.030, 0.055))):
        parts.append(S.obj(f"{name}_F{k}", S.rbox((0.0175, ln, t * 0.9), (x, 0.045 + ln / 2 - 0.01, t * 0.45),
                                                  0.0085, 2, 6), M["glove"]))
    th = S.obj(f"{name}_Th", S.rbox((0.019, 0.060, t * 0.9), (0, 0, t * 0.45), 0.009, 2, 6), M["glove"])
    th.location = (flip * 0.052, 0.005, 0)
    th.rotation_euler = (0, 0, flip * math.radians(-38))
    parts.append(th)
    for p in parts:
        S.soften(p, 0.0015, 3, 30)
    S.group(name, parts, loc, (0, 0, rot))


def gloves(M, loc, rot):
    """Pair of nitrile gloves in a sealed white film pack with a blue print band."""
    b = SF.sachet("GV", 0.085, 0.120, 0.010, (0, 0, 0), M["label"], SF.crimp("GV_Seal", "#e9e9e6", 0.0012, 0.4),
                  seal=0.006, wr=0.0005)
    band = SF.decal("GV_Band", 0.062, 0.050, (0, -0.010, 0.03), M["glove"], b, 0.0004)
    t1 = SF.ttext("GV_T1", "NITRILE", 0.0085, (0, 0.034, 0.03), M["blue"])
    t2 = SF.ttext("GV_T2", "GLOVES  ·  1 PAIR  ·  L", 0.0045, (0, 0.022, 0.03), M["ink"], font="arial.ttf")
    t3 = SF.ttext("GV_T3", "powder-free", 0.0055, (0, -0.010, 0.03), M["white"])
    for o in (t1, t2, t3):
        SF.stick(o, b, 0.0008)
    g = b.parent
    for o in (band, t1, t2, t3):
        o.parent = g
    g.location = loc
    g.rotation_euler = (0, 0, rot)


def shears(M, loc, rot):
    """Trauma shears lying flat: angled steel blades, two black plastic loop handles."""
    parts = []
    for k, (ang, z) in enumerate(((4, 0.0015), (-4, 0.0045))):
        bm = bmesh.new()
        outline = [(0.0, -0.009), (0.095, -0.005), (0.104, 0.001), (0.097, 0.007), (0.0, 0.010)]
        vs = [bm.verts.new((x, y, 0)) for x, y in outline]
        f = bm.faces.new(vs)
        r = bmesh.ops.extrude_face_region(bm, geom=[f])
        for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
            v.co.z += 0.0022
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bl = S.obj(f"SH_Blade{k}", bm, M["steel"], smooth=False)
        bl.location = (0.0, 0.0, z)
        bl.rotation_euler = (0, 0, math.radians(ang))
        S.soften(bl, 0.0005, 2, 30)
        parts.append(bl)
        # handle loop and shank
        side = 1 if k == 0 else -1
        loop = SF.rrect_pts(0.034, 0.016, 0.014, 0.0, 10, cx=-0.050, cy=side * 0.022)
        h = S.tube(f"SH_Loop{k}", loop, 0.0045, M["blackp"], smooth_pts=False, res=2, bevel_res=4)
        h.location.z = 0.0045 + (0.003 if k else 0)
        h.data.bevel_depth = 0.0042
        parts.append(h)
        sh = S.obj(f"SH_Shank{k}", S.rbox((0.030, 0.012, 0.007), (-0.012, side * 0.010, 0.0045 + (0.003 if k else 0)),
                                          0.004, 2, 4), M["blackp"])
        S.soften(sh, 0.001, 2, 30)
        parts.append(sh)
    parts.append(S.obj("SH_Pivot", S.cyl_bm(0.0045, 0.011, (0.004, 0, 0.004), "Z", 24), M["steel"]))
    S.group("SH", parts, loc, (0, 0, rot))


def build_model():
    S.clear_product()
    M = mats()
    pw, pd = pouch(M)
    S.group("TK_Pouch", [o for o in S.prod_coll().objects if o.parent is None and o.name.startswith("TK_")],
            (-0.115, 0.095, 0), (0, 0, math.radians(-6)))
    tourniquet(M, (0.085, 0.120, 0), math.radians(8))
    bandage(M, (-0.150, -0.045, 0), math.radians(4))
    gauze(M, (0.020, -0.045, 0), math.radians(-5))
    gloves(M, (0.185, -0.035, 0), math.radians(10))
    shears(M, (0.005, -0.150, 0), math.radians(-4))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    S.group("TK_Layout", [o for o in S.prod_coll().objects if o.parent is None], (0, 0, 0), (0, 0, math.radians(20)))
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
