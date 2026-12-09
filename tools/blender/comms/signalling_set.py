"""Signalling set, hero flat-lay (item: data/items/comms/signalling-set.json).

Parts from the pick: four Fox 40 Classic whistles, an Odeo LED electronic distress flare, a
signal mirror and hi-vis vests (EN ISO 20471) for each occupant including children.
Sizes: Odeo Flare 256 mm long x 50 mm across (Danish Marine Center listing; Daniamant data
sheet about 250 x 51 mm; one WebSearch). Fox 40 Classic about 47 x 22 x 17 mm, a 2 x 3 in
(51 x 76 mm) signal mirror with a sighting hole, an adult vest folded to about 230 x 170 x 18 mm
and a child vest to about 160 x 120 x 14 mm (standard sizes and estimates, not looked up).
Shown as a flat-lay of the set (DESIGN.md, kits; the set is the product, so all four whistles
are shown): the Odeo across the front with its lanyard, the folded adult and child vests at the
back, the mirror and four whistles on cords. Prints simplified. No outside assets: everything is
scripted (tools/blender/soft.py); nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/signalling_set.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, lights as LT
for _m in (MAT, S, studio, SF, LT):
    importlib.reload(_m)

ITEM = "signalling-set"


def mats():
    return {
        "orange": MAT.plastic("SG_Orange", "#f05a14", 0.38, 2600, 0.04),
        "orange2": MAT.plastic("SG_Orange2", "#e8501a", 0.45, 2600, 0.05),
        "black": MAT.plastic("SG_Black", "#151617", 0.45, 2600, 0.05),
        "rubber": MAT.rubber("SG_Rubber", "#1a1b1c", 0.7),
        "lens": LT.lens_material("SG_Lens", "#f6f4ee", 0.03),
        "led": MAT.plastic("SG_Led", "#e9d9a8", 0.3, 2600, 0.02),
        "chrome": MAT.metal("SG_Chrome", "#c9ccce", 0.2),
        "cord": MAT.fabric("SG_Cord", "#202224", 0.85, weave=1600, strength=0.4, sheen=0.2),
        "cordo": MAT.fabric("SG_CordO", "#d8541b", 0.85, weave=1600, strength=0.4, sheen=0.2),
        "yellow": MAT.fabric("SG_Yellow", "#c4e000", 0.9, weave=2600, strength=0.4, sheen=0.25),
        "vorange": MAT.fabric("SG_VOrange", "#f26a1b", 0.9, weave=2600, strength=0.4, sheen=0.25),
        "refl": SF.reflective("SG_Refl", "#b8bbbd"),
        "mirror": MAT.metal("SG_Mirror", "#eef0f2", 0.02),
        "mframe": MAT.plastic("SG_MFrame", "#2a2c2f", 0.45, 2600, 0.04),
        "white": MAT.simple("SG_White", MAT.srgb("#f2f2ef"), 0.45),
        "ink": MAT.simple("SG_Ink", MAT.srgb("#161616"), 0.5),
        "dark": MAT.simple("SG_Dark", MAT.srgb("#080808"), 0.6),
    }


def odeo(M, loc, rot):
    """Distress flare lying along +X: grip end cap, orange body, clear LED head."""
    L, r = 0.256, 0.025
    prof = [(0, 0), (0.023, 0), (r, 0.004), (r, 0.050), (0.0235, 0.054), (0.0235, 0.190), (r, 0.196), (r, 0.214),
            (0.022, 0.216), (0, 0.216)]
    body = S.obj("OD_Body", S.lathe_bm(prof, (0, 0, 0), 56), M["orange"])
    cap = S.obj("OD_Cap", S.lathe_bm([(0, -0.002), (0.0245, -0.002), (0.0252, 0.002), (0.0252, 0.040), (0, 0.040)],
                                      (0, 0, 0), 56), M["rubber"])
    for k in range(6):
        S.obj(f"OD_Rib{k}", S.cyl_bm(0.0256, 0.0025, (0, 0, 0.008 + k * 0.0055), "Z", 56), M["rubber"])
    head = S.obj("OD_Head", S.lathe_bm([(0, 0.214), (0.022, 0.214), (0.022, 0.248), (0.019, 0.254), (0.010, 0.256),
                                         (0, 0.2562)], (0, 0, 0), 56), M["lens"])
    core = S.obj("OD_Core", S.cyl_bm(0.008, 0.032, (0, 0, 0.232), "Z", 24), M["led"])
    for k in range(4):
        a = math.radians(45 + k * 90)
        S.obj(f"OD_Led{k}", S.box_bm((0.004, 0.004, 0.0012), (0.010 * math.cos(a), 0.010 * math.sin(a), 0.240)), M["led"])
    ring = S.obj("OD_Ring", S.cyl_bm(0.0255, 0.008, (0, 0, 0.210), "Z", 56), M["black"])
    loop = S.obj("OD_Loop", S.cyl_bm(0.006, 0.010, (0, 0, -0.006), "Z", 24), M["black"])
    parts = [o for o in S.prod_coll().objects if o.name.startswith("OD_") and o.parent is None]
    band = S.obj("OD_Band", S.cyl_bm(r + 0.0003, 0.060, (0, 0, 0.125), "Z", 56), M["white"])
    parts.append(band)
    g = S.group("OD", parts, (loc[0], loc[1], r), (0, math.radians(90), rot))
    # print on the white band, projected onto the lying body
    import bpy
    bpy.context.view_layer.update()
    ca, sa = math.cos(rot), math.sin(rot)
    cx, cy = loc[0] + 0.125 * ca, loc[1] + 0.125 * sa
    for nm, body_t, sz, off, font in (("OD_T1", "ODEO", 0.0115, 0.004, "ariblk.ttf"),
                                     ("OD_T2", "DISTRESS FLARE", 0.0042, -0.007, "arialbd.ttf")):
        t = SF.ttext(nm, body_t, sz, (cx - off * sa, cy + off * ca, 2 * r + 0.01), M["ink"], rot_z=rot, font=font)
        SF.stick(t, band, 0.0004)
    return g


def whistle(name, M, loc, rot, mat):
    body = S.obj(f"{name}_Body", S.rbox((0.034, 0.022, 0.016), (0.004, 0, 0.0085), 0.0075, 0, 8), M[mat])
    S.soften(body, 0.003, 3, 25)
    mouth = S.obj(f"{name}_Mouth", S.rbox((0.016, 0.016, 0.0075), (-0.020, 0, 0.0050), 0.003, 0, 6), M[mat])
    S.soften(mouth, 0.0015, 2, 30)
    slot = S.obj(f"{name}_Slot", S.box_bm((0.0006, 0.010, 0.0018), (-0.0282, 0, 0.0050)), M["dark"])
    tops = [S.obj(f"{name}_Hole{k}", S.rbox((0.009, 0.006, 0.0006), (-0.006, sy * 0.0045, 0.0168), 0.0025, 2, 4),
                  M["dark"]) for k, sy in enumerate((-1, 1))]
    ring = S.obj(f"{name}_Ring", LT.ring_bm([(0.0045, -0.0025), (0.0065, -0.0025), (0.0065, 0.0025), (0.0045, 0.0025)],
                                             (0.026, 0, 0.0085)), M[mat])
    S.group(name, [body, mouth, slot, ring] + tops, loc, (0, 0, rot))


def mirror(M, loc, rot):
    w, h = 0.051, 0.076
    fr = S.obj("MR_Frame", S.rbox((w + 0.006, h + 0.006, 0.006), (0, 0, 0.003), 0.006, 2, 6), M["mframe"])
    S.soften(fr, 0.0012, 2, 30)
    gl = S.obj("MR_Glass", S.rbox((w, h, 0.0012), (0, 0, 0.0062), 0.004, 2, 6), M["mirror"])
    S.cut(gl, S.cyl_bm(0.0028, 0.02, (0, 0.010, 0.006), "Z", 32), "MR_Sight")
    S.obj("MR_SightRim", LT.ring_bm([(0.0028, 0.0055), (0.0040, 0.0055), (0.0040, 0.0072), (0.0028, 0.0072)]), M["mframe"]).location = (0, 0.010, 0)
    hole = S.obj("MR_Lan", S.cyl_bm(0.0022, 0.02, (0, h / 2 - 0.000, 0.003), "Z", 16), M["dark"])
    hole.hide_render = True
    parts = [o for o in S.prod_coll().objects if o.name.startswith("MR_") and o.parent is None]
    S.group("MR", parts, loc, (0, 0, rot))


def vest(name, M, size, loc, rot, mat):
    w, d, t = size
    body = SF.pillow(f"{name}_Body", (w, d, t * 0.55), (0, 0, t * 0.275), 0.005, M[mat], bulge=0.0015, cuts=40,
                     wr=0.0024, wr_scale=0.012)
    # folded-over half on top, slightly offset, so the fold edge shows
    flap = SF.pillow(f"{name}_Flap", (w * 0.62, d - 0.006, t * 0.5), (w * 0.19, 0.002, t * 0.55 + t * 0.25 - 0.001),
                     0.004, M[mat], bulge=0.0015, cuts=36, wr=0.0026, wr_scale=0.011)
    parts = [body, flap]
    # two reflective bands across the folded vest and one vertical fold edge
    fx0 = w * 0.19 - w * 0.31                   # left edge of the folded-over half
    for k, y in enumerate((-d * 0.18, d * 0.22)):
        bh = 0.036 * (w / 0.23)
        top = SF.decal(f"{name}_Band{k}", w * 0.62 - 0.008, bh, (w * 0.19, y, t + 0.02), M["refl"], flap, 0.0006,
                       cuts=24)
        lw = fx0 - (-w / 2) - 0.010
        low = SF.decal(f"{name}_BandL{k}", lw, bh, (-w / 2 + 0.005 + lw / 2, y, t + 0.02), M["refl"], body, 0.0006,
                       cuts=10)
        parts += [top, low]
    fold = SF.decal(f"{name}_Fold", 0.003, d - 0.010, (w * 0.18, 0, t + 0.02), M["ink"], body, 0.0008, cuts=2)
    fold.hide_render = True
    lab = SF.decal(f"{name}_Tag", 0.026, 0.018, (-w * 0.30, -d * 0.40, t + 0.02), M["white"], body, 0.0008, cuts=4)
    parts += [fold, lab]
    S.group(name, parts, loc, (0, 0, rot))


def build_model():
    S.clear_product()
    M = mats()
    vest("VS_Adult", M, (0.230, 0.170, 0.018), (-0.120, 0.090, 0), math.radians(-4), "yellow")
    vest("VS_Child", M, (0.160, 0.120, 0.014), (0.090, 0.105, 0), math.radians(6), "vorange")
    odeo(M, (-0.250, -0.095, 0), math.radians(3))
    mirror(M, (0.070, -0.030, 0), math.radians(-12))
    cols = ["orange", "orange", "orange2", "orange"]
    spots = [(0.160, -0.040, 50), (0.205, -0.065, 20), (0.150, -0.105, -15), (0.210, -0.120, 70)]
    for k, ((x, y, a), c) in enumerate(zip(spots, cols)):
        whistle(f"WH{k}", M, (x, y, 0), math.radians(a), c)
        # breakaway lanyard loop from the whistle ring, lying on the floor
        ar = math.radians(a)
        rx, ry = x + 0.026 * math.cos(ar), y + 0.026 * math.sin(ar)
        loop = [(rx + 0.045 * math.cos(ar + math.radians(d)) * (1 - 0.5 * abs(math.sin(math.radians(d / 2)))),
                 ry + 0.045 * math.sin(ar + math.radians(d)) * (1 - 0.5 * abs(math.sin(math.radians(d / 2)))), 0.0018)
                for d in range(-60, 61, 10)]
        S.tube(f"WH{k}_Cord", [(rx, ry, 0.0085)] + loop[1:-1] + [(rx, ry, 0.0085)], 0.0016,
               M["cord"] if k % 2 else M["cordo"], res=8, bevel_res=3)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    S.group("SG_Layout", [o for o in S.prod_coll().objects if o.parent is None], (0, 0, 0), (0, 0, math.radians(6)))
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
