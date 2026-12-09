"""Document pouches, hero flat-lay (item: data/items/comms/document-pouch.json).

The pick is an Ortlieb waterproof Document Bag (A4) plus a Rottner fire-resistant A4 document
wallet (hook-and-loop flap). Sizes: Rottner T06216 outer 340 x 250 x 20 mm (H x W x D), inner
320 x 230 x 15 mm, 0.22 kg (Rottner spec sheet, one WebSearch); Ortlieb Document Bag A4 about
330 x 270 mm (estimate, not looked up). Under 0.4 kg together (pick).
Shown as a flat-lay (DESIGN.md, kits): the silver aluminium-coated glass-fibre Rottner wallet
with its flap closed, and the clear Ortlieb bag lying across it with papers and a passport-style
booklet inside (generic: no country, name or emblem; document text is grey lines only) and its
grey press-seal closure at the top. No outside assets: everything is scripted
(tools/blender/soft.py); nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/document_pouch.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF
for _m in (MAT, S, studio, SF):
    importlib.reload(_m)

ITEM = "document-pouch"


def silver_glass(name):
    """Aluminium-coated glass-fibre cloth: metallic woven fabric with a soft crinkle."""
    m = MAT.fabric(name, "#b4b8bb", 0.40, weave=5200, strength=0.18, sheen=0.1)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = 0.75
    return m


def mats():
    return {
        "silver": silver_glass("DP_Silver"),
        "edge": MAT.fabric("DP_Edge", "#9a9da0", 0.6, weave=2600, strength=0.3, sheen=0.1),
        "velcro": MAT.fabric("DP_Velcro", "#8e9194", 0.9, weave=6000, strength=0.6, sheen=0.0),
        "film": SF.film("DP_Film", "#eef2f3", 0.08),
        "seal": MAT.plastic("DP_Seal", "#5b5f63", 0.45, 2600, 0.03),
        "white": MAT.simple("DP_White", MAT.srgb("#f2f2ef"), 0.45),
        "ink": MAT.simple("DP_Ink", MAT.srgb("#161616"), 0.5),
        "red": MAT.simple("DP_Red", MAT.srgb("#c1121c"), 0.45),
        "paper": SF.paper("DP_Paper", "#f5f4f0"),
        "line": MAT.simple("DP_Line", MAT.srgb("#9a9b98"), 0.6),
        "dline": MAT.simple("DP_DLine", MAT.srgb("#55575a"), 0.6),
        "booklet": MAT.fabric("DP_Booklet", "#4a1218", 0.6, weave=3000, strength=0.25, sheen=0.2),
        "gold": MAT.metal("DP_Gold", "#c8a45a", 0.35),
        "pages": SF.pages("DP_Pages", "#efe9dc"),
    }


def rottner(M, loc, rot):
    w, h, t = 0.250, 0.340, 0.014
    body = SF.pillow("RT_Body", (w, h, t), (0, 0, t / 2), 0.006, M["silver"], bulge=0.002, cuts=48, wr=0.0007,
                     wr_scale=0.05)
    # closed flap over the top end with a stitched hem and a hook-and-loop strip showing at its edge
    fh = 0.075
    flap = SF.pillow("RT_Flap", (w - 0.002, fh, 0.003), (0, h / 2 - fh / 2, t + 0.0015), 0.0015, M["silver"],
                     bulge=0.0006, cuts=24, wr=0.0004, wr_scale=0.04)
    hem = S.obj("RT_Hem", S.box_bm((w - 0.004, 0.006, 0.0012), (0, h / 2 - fh + 0.003, t + 0.0034)), M["edge"])
    velc = S.obj("RT_Velcro", S.box_bm((0.120, 0.020, 0.0016), (0, h / 2 - fh - 0.004, t + 0.0007)), M["velcro"])
    binding = S.tube("RT_Bind", SF.rrect_pts(w / 2, h / 2, 0.006, t / 2, 6), 0.0045, M["edge"], smooth_pts=False,
                     res=2, bevel_res=3)
    lab = SF.decal("RT_Lab", 0.070, 0.022, (w / 2 - 0.050, -h / 2 + 0.025, t + 0.03), M["white"], body, 0.0006, cuts=6)
    t1 = SF.stick(SF.ttext("RT_T1", "ROTTNER", 0.0080, (w / 2 - 0.050, -h / 2 + 0.028, t + 0.03), M["ink"],
                           font="ariblk.ttf"), body, 0.0010)
    t2 = SF.stick(SF.ttext("RT_T2", "fire resistant  ·  A4", 0.0042, (w / 2 - 0.050, -h / 2 + 0.019, t + 0.03),
                           M["red"], font="arial.ttf"), body, 0.0010)
    st = SF.stitch_line("RT_Stitch", SF.rrect_pts(w / 2 - 0.007, h / 2 - 0.007, 0.004, t + 0.0016, 4)[:-1] +
                        [SF.rrect_pts(w / 2 - 0.007, h / 2 - 0.007, 0.004, t + 0.0016, 4)[0]], M["dline"], 0.0003)
    st.hide_render = False
    SF.stick(st, body, 0.0002)
    S.group("RT", [body, flap, hem, velc, binding, lab, t1, t2, st], loc, (0, 0, rot))
    return t


def ortlieb(M, loc, rot, z0):
    w, h, t = 0.270, 0.330, 0.010
    parts = []
    # contents first: two A4 sheets and a passport-style booklet
    for k, (dx, dy, a) in enumerate(((0.0, -0.012, 0.0), (0.006, -0.018, 2.0))):
        sh = S.obj(f"OR_Sheet{k}", S.box_bm((0.210, 0.297, 0.0002), (dx, dy, 0.0006 + k * 0.0003)), M["paper"],
                   smooth=False)
        sh.rotation_euler = (0, 0, math.radians(a))
        parts.append(sh)
    for i in range(16):        # grey text lines on the top sheet
        wl = 0.150 if i % 5 != 4 else 0.090
        parts.append(S.obj(f"OR_Ln{i}", S.box_bm((wl, 0.0016, 0.0001), (0.006 - (0.150 - wl) / 2 - 0.015,
                                                                      0.085 - i * 0.010, 0.0011)),
                           M["dline"] if i == 0 else M["line"]))
    parts.append(S.obj("OR_Head", S.box_bm((0.060, 0.012, 0.0001), (-0.045, 0.110, 0.0011)), M["dline"]))
    bk = SF.booklet("OR_Pass", 0.088, 0.125, 0.0045, (0.040, -0.060, 0.0012), M["booklet"], M["pages"],
                    rot_z=math.radians(-8))
    parts.append(bk.parent)
    emb = S.obj("OR_Emb", S.cyl_bm(0.012, 0.0001, (0.040, -0.052, 0.0058), "Z", 48), M["gold"])
    emb2 = S.obj("OR_Emb2", S.cyl_bm(0.0095, 0.00012, (0.040, -0.052, 0.0058), "Z", 48), M["booklet"])
    parts += [emb, emb2]
    pt = SF.ttext("OR_PassT", "PASSPORT", 0.0068, (0.044, -0.020, 0.0058), M["gold"], font="arialbd.ttf",
                  rot_z=math.radians(-8))
    pt.data.extrude = 0.0
    parts.append(pt)
    # the clear bag and its press-seal closure strip
    film = S.obj("OR_Film", SF.pillow_bm((w, h, t), (0, 0, t / 2), 0.004, bulge=0.002, cuts=24), M["film"])
    parts.append(film)
    parts.append(S.obj("OR_Seal", S.rbox((w - 0.004, 0.018, 0.0035), (0, h / 2 - 0.016, t + 0.0010), 0.0015, 0, 4),
                       M["seal"]))
    parts.append(S.obj("OR_Lip", S.box_bm((w, 0.008, 0.0006), (0, h / 2 - 0.003, 0.0010)), M["film"]))
    parts.append(SF.ttext("OR_Logo", "ORTLIEB", 0.0085, (-w / 2 + 0.040, h / 2 - 0.016, t + 0.0030), M["white"],
                          font="ariblk.ttf"))
    parts.append(SF.ttext("OR_Doc", "DOCUMENT-BAG  A4", 0.0050, (w / 2 - 0.050, h / 2 - 0.016, t + 0.0030),
                          M["white"], font="arialbd.ttf"))
    S.group("OR", parts, (loc[0], loc[1], z0), (0, 0, rot))


def build_model():
    S.clear_product()
    M = mats()
    t = rottner(M, (-0.145, 0.015, 0), math.radians(-5))
    ortlieb(M, (0.150, -0.015, 0), math.radians(7), 0.0)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.7)
    build_model()
    S.group("DP_Layout", [o for o in S.prod_coll().objects if o.parent is None], (0, 0, 0), (0, 0, math.radians(4)))
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
