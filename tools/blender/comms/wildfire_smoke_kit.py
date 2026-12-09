"""Wildfire smoke masks and goggles, hero flat-lay (item: data/items/comms/wildfire-smoke-kit.json).

The pick is 2 x 10-packs of 3M Aura 9332+ FFP3 NR D respirators and 4 uvex ultrasonic 9302
goggles (pick.dimensions_mm null; sizes from typical product data, not looked up): the Aura folds
flat to about 165 x 95 mm and opens to a three-panel cup about 130 x 110 x 55 mm with the
Cool Flow valve and two blue-white head straps; the 10-pack carton is about 205 x 125 x 95 mm
(estimate); the ultrasonic goggle is about 175 mm across and 75 mm high with a clear wrap-round
lens, grey frame and a wide elastic strap.
Shown as a flat-lay (DESIGN.md, kits): one carton at the back, one respirator opened and one
folded flat, and one goggle standing in front (one unit of each: the set is 20 masks and 4
goggles). Prints simplified (maker names and the model and rating only). No outside assets:
everything is scripted (tools/blender/soft.py); nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/wildfire_smoke_kit.py").read())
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

ITEM = "wildfire-smoke-kit"


def mats():
    return {
        "mask": MAT.fabric("WS_Mask", "#f2f1ec", 0.95, weave=7000, strength=0.25, sheen=0.3),
        "edge": SF.crimp("WS_Edge", "#e9e8e3", 0.0010, 0.85),
        "valve": MAT.plastic("WS_Valve", "#f4f4f2", 0.35, 2600, 0.03),
        "valveb": MAT.plastic("WS_ValveB", "#d8dde3", 0.35, 2600, 0.03),
        "strap": MAT.fabric("WS_Strap", "#3c74c4", 0.75, weave=2600, strength=0.3, sheen=0.3),
        "nose": MAT.fabric("WS_Nose", "#e6e5df", 0.9, weave=5000, strength=0.3, sheen=0.2),
        "box": SF.gloss_print("WS_Box", "#f5f5f2", 0.32, 0.4),
        "red": SF.gloss_print("WS_Red", "#c8102e", 0.3, 0.4),
        "navy": SF.gloss_print("WS_Navy", "#1d3d6e", 0.3, 0.4),
        "ink": MAT.simple("WS_Ink", MAT.srgb("#1a1a1c"), 0.5),
        "white": MAT.simple("WS_White", MAT.srgb("#f5f5f2"), 0.45),
        "lens": MAT.clear_plastic("WS_Lens", "#eef3f5", 0.03, 1.55),
        "frame": MAT.plastic("WS_Frame", "#5d6268", 0.45, 2600, 0.04),
        "frameb": MAT.plastic("WS_FrameB", "#2f6db8", 0.42, 2600, 0.04),
        "band": MAT.fabric("WS_Band", "#1d2735", 0.8, weave=1600, strength=0.35, sheen=0.3),
        "foam": MAT.fabric("WS_Foam", "#2a2c30", 0.95, weave=3000, strength=0.6, sheen=0.0),
    }


def carton(M, loc, rot):
    w, d, h = 0.205, 0.125, 0.095
    b = S.obj("CT_Box", S.box_bm((w, d, h), (0, 0, h / 2)), M["box"], smooth=False)
    S.soften(b, 0.0012, 2, 30)
    parts = [b]
    fy = -d / 2 - 0.0002
    parts.append(S.plate("CT_Band", w, 0.026, (0, fy, 0.018), M["navy"], facing="-Y"))
    parts.append(S.plate("CT_Logo", 0.034, 0.020, (-0.072, fy - 0.0002, 0.070), M["red"], facing="-Y", r=0.002))
    parts.append(S.text("CT_3M", "3M", "ariblk.ttf", 0.014, (-0.072, fy - 0.0005, 0.065), M["white"], align="CENTER"))
    parts.append(S.text("CT_Aura", "Aura", "arialbd.ttf", 0.022, (-0.045, fy - 0.0003, 0.062), M["ink"]))
    parts.append(S.text("CT_Model", "9332+  FFP3 NR D", "arialbd.ttf", 0.0095, (-0.045, fy - 0.0003, 0.046), M["ink"]))
    parts.append(S.text("CT_Qty", "10 respirators  ·  with valve", "arial.ttf", 0.0065, (-0.045, fy - 0.0003, 0.034),
                        M["ink"]))
    parts.append(S.text("CT_Std", "EN 149:2001+A1:2009", "arial.ttf", 0.0060, (0.0, fy - 0.0004, 0.0165), M["white"],
                        align="CENTER"))
    tz = h + 0.0002
    parts.append(S.plate("CT_TopBand", w, 0.020, (0, -0.030, tz), M["navy"], facing="+Z"))
    parts.append(SF.ttext("CT_TopT", "3M  Aura  9332+", 0.0090, (0, -0.030, tz + 0.0002), M["white"]))
    S.group("CT", parts, loc, (0, 0, rot))


def cup_mask(M, loc, rot):
    """Opened three-panel respirator lying on its back, cup up, valve on top."""
    a, b, c = 0.066, 0.056, 0.052
    bm = bmesh.new()
    nu, nv = 48, 16
    apex = bm.verts.new((0, 0, c))
    rows = []
    for j in range(1, nv + 1):
        v = j / nv
        row = []
        for i in range(nu):
            u = 2 * math.pi * i / nu
            rr = math.sin(v * math.pi / 2)
            z = c * math.cos(v * math.pi / 2) ** 0.8
            # three-panel crease: a slight ridge across the middle (along X)
            ridge = 0.004 * math.exp(-((math.sin(u) * rr) / 0.18) ** 2) * (1 - v)
            row.append(bm.verts.new((a * rr * math.cos(u), b * rr * math.sin(u), z + ridge)))
        rows.append(row)
    for i in range(nu):
        bm.faces.new((apex, rows[0][i], rows[0][(i + 1) % nu]))
    for j in range(nv - 1):
        for i in range(nu):
            k = (i + 1) % nu
            bm.faces.new((rows[j][i], rows[j][k], rows[j + 1][k], rows[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    shell = S.obj("CM_Shell", bm, M["mask"])
    sm = shell.modifiers.new("Thick", "SOLIDIFY")
    sm.thickness = 0.0015
    SF.wrinkle(shell, 0.0008, 0.012)
    rim = S.tube("CM_Rim", [(a * math.cos(2 * math.pi * i / 48), b * math.sin(2 * math.pi * i / 48), 0.0012)
                            for i in range(49)], 0.0016, M["edge"], smooth_pts=False, res=2, bevel_res=3)
    # Cool Flow valve on the front panel
    valve = S.obj("CM_Valve", S.rbox((0.034, 0.028, 0.012), (0.0, -0.010, c - 0.004), 0.010, 2, 8), M["valve"])
    S.soften(valve, 0.002, 3, 30)
    slats = [S.obj(f"CM_Slat{k}", S.box_bm((0.024, 0.0018, 0.0010), (0.0, -0.019 + k * 0.0045, c + 0.0024)),
                   M["valveb"]) for k in range(5)]
    tab = S.obj("CM_Tab", S.rbox((0.022, 0.010, 0.0016), (0, b - 0.006, 0.010), 0.004, 2, 4), M["mask"])
    # two head straps lying in loops beside the mask
    straps = []
    for k, (rx, ry, z) in enumerate(((0.110, 0.080, 0.0010), (0.095, 0.068, 0.0028))):
        pts = [(rx * math.cos(t) - 0.010, ry * math.sin(t) + 0.020, z)
               for t in [math.radians(200 + 280 * i / 40) for i in range(41)]]
        straps.append(SF.ribbon(f"CM_Strap{k}", pts, 0.0055, 0.0012, M["strap"], side=(0, 0, 1)))
    S.group("CM", [shell, rim, valve, tab] + slats + straps, loc, (0, 0, rot))


def flat_mask(M, loc, rot):
    w, h = 0.165, 0.095
    parts = []
    # three panels: top and bottom panels folded over the middle one
    parts.append(SF.pillow("FM_Mid", (w, h, 0.004), (0, 0, 0.0022), 0.002, M["mask"], bulge=0.0006, cuts=20))
    parts.append(SF.pillow("FM_Top", (w - 0.008, h * 0.46, 0.003), (0, h * 0.25, 0.0055), 0.0015, M["mask"], bulge=0.0006,
                           cuts=20))
    parts.append(SF.pillow("FM_Bot", (w - 0.010, h * 0.44, 0.003), (0, -h * 0.25, 0.0058), 0.0015, M["mask"],
                           bulge=0.0006, cuts=20))
    for o in parts:
        SF.wrinkle(o, 0.0004, 0.010)
    for k, y in enumerate((0.0, -h * 0.03)):
        parts.append(S.obj(f"FM_Fold{k}", S.box_bm((w - 0.012, 0.0012, 0.0008), (0, y + (0.0015 if k == 0 else 0), 0.0072)),
                           M["valveb"]))
    parts.append(S.obj("FM_EdgeL", S.box_bm((0.008, h, 0.0012), (-w / 2 + 0.004, 0, 0.0070)), M["edge"]))
    parts.append(S.obj("FM_EdgeR", S.box_bm((0.008, h, 0.0012), (w / 2 - 0.004, 0, 0.0070)), M["edge"]))
    parts.append(S.obj("FM_Nose", S.rbox((0.070, 0.008, 0.0015), (0, h * 0.40, 0.0074), 0.003, 2, 4), M["nose"]))
    valve = S.obj("FM_Valve", S.rbox((0.034, 0.028, 0.012), (0.0, -0.006, 0.0125), 0.010, 2, 8), M["valve"])
    S.soften(valve, 0.002, 3, 30)
    parts.append(valve)
    parts += [S.obj(f"FM_Slat{k}", S.box_bm((0.024, 0.0018, 0.0010), (0.0, -0.015 + k * 0.0045, 0.0190)), M["valveb"])
              for k in range(5)]
    parts.append(SF.ttext("FM_3M", "3M", 0.0085, (-0.050, -0.026, 0.0074), M["red"], font="ariblk.ttf"))
    parts.append(SF.ttext("FM_Mod", "9332+ FFP3 NR D", 0.0040, (0.044, -0.026, 0.0074), M["ink"], font="arialbd.ttf"))
    S.group("FM", parts, loc, (0, 0, rot))


def goggle(M, loc, rot):
    """uvex ultrasonic standing on its lower edge, lens toward -Y; strap trailing back on the floor."""
    R, span, H = 0.110, math.radians(105), 0.072
    pts = [(R * math.sin(t), -R * math.cos(t) + R * 0.80, 0.0) for t in [-span / 2 + span * i / 40 for i in range(41)]]
    lens = SF.ribbon("GG_Lens", [(x, y, H / 2) for x, y, _ in pts], H - 0.010, 0.0018, M["lens"], side=(0, 0, 1))
    frame_out = []
    for k, z in enumerate((0.004, H - 0.003)):
        frame_out.append(S.tube(f"GG_Rim{k}", [(x * 1.005, y - 0.0005, z) for x, y, _ in pts], 0.0042, M["frame"],
                                smooth_pts=True, res=6, bevel_res=4))
    # soft frame body behind the lens (face seal), dark foam-like
    seal = SF.ribbon("GG_Seal", [(x * 0.96, y + 0.010, H / 2) for x, y, _ in pts], H - 0.004, 0.005, M["frame"],
                     side=(0, 0, 1))
    S.cut(seal, S.rbox((0.30, 0.30, H - 0.022), (0, 0, H / 2), 0.010, 1, 4), "GG_SealWin")
    # side clips (blue) at both ends where the band attaches
    clips = []
    for k, sx in enumerate((-1, 1)):
        x, y, _ = pts[0 if sx < 0 else -1]
        c = S.obj(f"GG_Clip{k}", S.rbox((0.010, 0.022, 0.036), (x + sx * 0.002, y + 0.010, H / 2), 0.004, 1, 4),
                  M["frameb"])
        S.soften(c, 0.0015, 2, 30)
        clips.append(c)
    # bridge cut-out for the nose: dark notch in the lower rim centre
    nose = S.obj("GG_Nose", S.rbox((0.034, 0.016, 0.018), (0, pts[20][1] + 0.006, 0.010), 0.008, 1, 6), M["frame"])
    # elastic band lying in a loop behind on the floor
    x0, y0, _ = pts[0]
    x1, y1, _ = pts[-1]
    band_pts = [(x0 - 0.002, y0 + 0.016, 0.022), (x0 - 0.012, y0 + 0.040, 0.004), (x0 + 0.010, y0 + 0.110, 0.0012),
                (0.0, y0 + 0.140, 0.0012), (x1 - 0.010, y1 + 0.110, 0.0012), (x1 + 0.012, y1 + 0.040, 0.004),
                (x1 + 0.002, y1 + 0.016, 0.022)]
    band = SF.ribbon("GG_Band", band_pts, 0.032, 0.0018, M["band"], side=(0, 0, 1))
    band.modifiers.new("Smooth", "SUBSURF").levels = 2
    logo = SF.ttext("GG_Logo", "uvex", 0.010, (0.0, y0 + 0.140, 0.0034), M["white"], font="arialbd.ttf")
    S.group("GG", [lens] + frame_out + [seal, nose, band, logo] + clips, loc, (0, 0, rot))


def build_model():
    S.clear_product()
    M = mats()
    carton(M, (-0.150, 0.110, 0), math.radians(4))
    cup_mask(M, (0.060, 0.080, 0), math.radians(-12))
    flat_mask(M, (-0.150, -0.075, 0), math.radians(6))
    goggle(M, (0.110, -0.110, 0), math.radians(-8))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    S.group("WS_Layout", [o for o in S.prod_coll().objects if o.parent is None], (0, 0, 0), (0, 0, math.radians(6)))
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
