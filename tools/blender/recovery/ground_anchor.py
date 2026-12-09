"""Deadman Earth Anchor V2 with its Bodybag, hero model (item: data/items/recovery/ground-anchor.json).

pick.dimensions_mm: 500 x 200 x 100 mm packed. One WebSearch (retailer listings) found that the
Deadman is not a folding steel plate but an 18 in (457 mm) rip-stop polyester tarp sewn to 2 in
Class VII sling webbing, sold with a carry bag (the Bodybag); the item file's "folding plate"
wording is out of date. Built as a kit flat-lay: the tarp laid out with the webbing running down
both sides and gathered at each end into a sewn bridle eye for a soft shackle, and the packed
Bodybag in front. Colours (black tarp, grey webbing, white print), the bridle length (about 250 mm
each end) and the bag shape are estimates. No outside assets: everything is scripted with soft.py.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/ground_anchor.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
import materials as MAT, shapes as S, studio, soft as SF
for _m in (MAT, S, studio, SF):
    importlib.reload(_m)

ITEM = "ground-anchor"
TARP = 0.457
T_TARP = 0.0016
WEB_W, WEB_T = 0.050, 0.0028


def _matte(m, spec=0.12):
    """Black fabric lying flat sees the bright sweep at a grazing angle and greys out: cut the specular."""
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = spec
    return m


def mats():
    return {
        "tarp": _matte(MAT.fabric("GA_Tarp", "#0f1011", 0.8, weave=2600, strength=0.18, sheen=0.0)),
        "web": _matte(MAT.fabric("GA_Web", "#34373a", 0.72, weave=1800, strength=0.35, sheen=0.0), 0.18),
        "bag": _matte(MAT.fabric("GA_Bag", "#18191b", 0.8, weave=1400, strength=0.25, sheen=0.1), 0.2),
        "thread": MAT.simple("GA_Thread", "#d6d8da", 0.6),
        "print": MAT.simple("GA_Print", "#e9ebed", 0.55),
        "tag": MAT.fabric("GA_Tag", "#b5221c", 0.7, weave=2400, strength=0.15),
    }


def tarp(M):
    t = SF.pillow("GA_Tarp", (TARP, TARP, T_TARP), (0, 0, T_TARP / 2), 0.0008, M["tarp"], cuts=90, wr=0.011,
                  wr_scale=0.18)
    return t


def webbing(M):
    """Sling webbing sewn down both sides of the tarp; beyond each end the two legs run together into a
    bar-tacked section and a flat sewn eye for a soft shackle (webbing drops to the floor off the tarp)."""
    z_on, z_off = T_TARP + WEB_T / 2 + 0.0006, WEB_T / 2 + 0.0002
    hx, hy = TARP / 2 - WEB_W / 2 - 0.004, TARP / 2
    out = []
    for sy in (-1, 1):
        for sx in (-1, 1):
            zl = z_off + (WEB_T if sx > 0 else 0.0)        # the right leg lies on top where they meet
            path = [(sx * hx, -sy * 0.002, z_on), (sx * hx, sy * (hy - 0.010), z_on),
                    (sx * hx * 0.93, sy * (hy + 0.030), zl + 0.0008), (sx * hx * 0.45, sy * (hy + 0.110), zl),
                    (sx * 0.006, sy * (hy + 0.170), zl), (sx * 0.002, sy * (hy + 0.215), zl)]
            r = SF.ribbon(f"GA_Leg_{sy}{sx}", path, WEB_W, WEB_T, M["web"])
            sub = r.modifiers.new("Smooth", "SUBSURF")
            sub.levels = sub.render_levels = 1
            out.append(r)
            for dx in (-0.016, 0.016):        # stitch rows along the tarp edge
                out.append(SF.stitch_line(f"GA_Edge_{sy}{sx}{dx}",
                                          [(sx * hx + dx, -sy * 0.002, z_on + WEB_T / 2 + 0.0002),
                                           (sx * hx + dx, sy * (hy - 0.012), z_on + WEB_T / 2 + 0.0002)],
                                          M["thread"]))
        # flat sewn eye beyond the legs
        cy = sy * (hy + 0.300)
        eye = [(0.034 * math.sin(2 * math.pi * i / 40), cy + 0.064 * math.cos(2 * math.pi * i / 40), z_off)
               for i in range(41)]
        e = SF.ribbon(f"GA_Eye_{sy}", eye, WEB_W * 0.8, WEB_T, M["web"])
        out.append(e)
        # bar-tacked section where legs and eye meet, with box stitching
        y0 = sy * (hy + 0.200)
        bt = S.obj(f"GA_Tack_{sy}", S.rbox((0.054, 0.070, WEB_T * 2.4), (0, y0, WEB_T * 1.2), 0.004, 2, 4), M["web"])
        S.soften(bt, 0.001, 2, 30)
        out.append(bt)
        for k in range(5):
            yy = y0 - 0.026 + k * 0.013
            out.append(SF.stitch_line(f"GA_Box_{sy}{k}", [(-0.022, yy, WEB_T * 2.45), (0.022, yy, WEB_T * 2.45)],
                                      M["thread"]))
    return out


def print_marks(M, target):
    t = SF.ttext("GA_Brand", "DEADMAN", 0.040, (0, 0.020, T_TARP + 0.004), M["print"], font="arialbd.ttf", spacing=1.1)
    SF.stick(t, target, 0.0003)
    t2 = SF.ttext("GA_Sub", "EARTH ANCHOR", 0.014, (0, -0.030, T_TARP + 0.004), M["print"], font="bahnschrift.ttf",
                  spacing=1.3)
    SF.stick(t2, target, 0.0003)
    return [t, t2]


def bag(M):
    w, d, h = 0.480, 0.190, 0.095
    b = SF.pillow("GA_Bag", (w, d, h), (0, 0, h / 2), 0.040, M["bag"], bulge=0.008, bulge_sides=0.010, cuts=48,
                  wr=0.0035, wr_scale=0.05)
    parts = [b]
    # two webbing carry handles over the top
    for sx in (-1, 1):
        x = sx * 0.11
        parts.append(SF.ribbon(f"GA_BagHandle_{sx}", [(x, -0.030, h + 0.004), (x, -0.012, h + 0.030),
                                                      (x, 0.012, h + 0.030), (x, 0.030, h + 0.004)],
                               0.025, 0.002, M["web"], side=(1, 0, 0)))
    # end-to-end compression strap over the front
    parts.append(SF.ribbon("GA_BagStrap", [(-w / 2 + 0.06, -d / 2 - 0.004, h * 0.8), (0, -d / 2 - 0.012, h * 0.55),
                                          (w / 2 - 0.06, -d / 2 - 0.004, h * 0.8)], 0.025, 0.002, M["web"],
                           side=(0, 0, 1)))
    # woven red tag and the print on the front
    tag = S.plate("GA_Tag", 0.040, 0.016, (w / 2 - 0.070, -d / 2 - 0.010, h * 0.32), M["tag"], r=0.002)
    parts.append(tag)
    parts.append(S.text("GA_BagPrint", "DEADMAN", "arialbd.ttf", 0.020, (-0.070, -d / 2 - 0.0125, h * 0.26),
                        M["print"], align="CENTER", extrude=0.0001, spacing=1.08))
    return parts


def build_model():
    S.clear_product()
    M = mats()
    t = tarp(M)
    parts = [t, *webbing(M), *print_marks(M, t)]
    S.group("GA_Anchor", parts, (0.12, 0.16, 0), (0, 0, math.radians(40)))
    S.group("GA_BagG", bag(M), (-0.30, -0.26, 0), (0, 0, math.radians(18)))
    return S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.9)
    size = build_model()
    studio.frame_camera(size)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
