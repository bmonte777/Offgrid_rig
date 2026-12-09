"""NOLS Wilderness Medicine Field Guide (6th edition), hero model (item: data/items/comms/medical-reference.json).

Size: 4.25 x 5 in = 108 x 127 mm (pick.dimensions_mm), 88 pages (pick.specs); on waterproof
synthetic paper about 0.1 mm a leaf, so the book block is about 4.5 mm and the whole booklet
about 6 mm thick (estimate). About 0.1 kg (pick, estimate).
Shown lying flat as a paper item (overhead-angle view as for flat-lays, DESIGN.md), turned a
little to the camera, with its front cover partly lifted so the page block and the first
spread's page edge read. The cover art is a simplified stand-in, not the publisher's design:
dark green cover, the title and edition, the NOLS name and a mountain outline with a first-aid
cross. No outside assets: everything is scripted (tools/blender/soft.py); nothing downloaded or
bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/medical_reference.py").read())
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

ITEM = "medical-reference"
W, H, T = 0.108, 0.127, 0.0060
COV = 0.0005


def mats():
    return {
        "cover": SF.gloss_print("MR_Cover", "#1f4a36", 0.62, 0.05),
        "inside": SF.paper("MR_Inside", "#f1efe8"),
        "pages": SF.pages("MR_Pages", "#efece3"),
        "white": MAT.simple("MR_White", MAT.srgb("#f4f2ea"), 0.45),
        "yellow": MAT.simple("MR_Yellow", MAT.srgb("#e8b93a"), 0.45),
        "red": MAT.simple("MR_Red", MAT.srgb("#c42a1f"), 0.45),
        "ink": MAT.simple("MR_Ink", MAT.srgb("#1b1b1b"), 0.5),
        "grey": MAT.simple("MR_Grey", MAT.srgb("#8a8a86"), 0.5),
    }


def cover_print(M, z, parent):
    """Front-cover print in cover-local coordinates (cover centred at x=0, y=0, top face at z)."""
    items = []
    items.append(S.plate("MR_Band", W, 0.030, (0, H / 2 - 0.022, z), M["yellow"], facing="+Z", thick=0.0001))
    zt = z + 0.00016
    items.append(SF.ttext("MR_Nols", "NOLS", 0.0110, (0, H / 2 - 0.022, zt), M["ink"], font="ariblk.ttf", spacing=1.2))
    for i, ln in enumerate(("WILDERNESS", "MEDICINE", "FIELD GUIDE")):
        items.append(SF.ttext(f"MR_Title{i}", ln, 0.0100, (-W / 2 + 0.010, 0.020 - i * 0.0135, zt), M["white"],
                              font="arialbd.ttf", align="LEFT"))
    items.append(SF.ttext("MR_Ed", "6th edition", 0.0055, (-W / 2 + 0.010, -0.024, zt), M["yellow"], font="arial.ttf",
                          align="LEFT"))
    # mountain outline and a cross, lower right
    pts = [(-0.010, -0.050), (0.008, -0.030), (0.016, -0.040), (0.030, -0.022), (0.046, -0.050)]
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        p = S.plate(f"MR_Mt{k}", ln + 0.0015, 0.0015, (mid[0], mid[1], zt), M["white"], facing="+Z", thick=0.0001)
        p.rotation_euler = (0, 0, math.atan2(b[1] - a[1], b[0] - a[0]))
        items.append(p)
    items.append(S.obj("MR_CrossBg", S.cyl_bm(0.0075, 0.0001, (-0.030, -0.044, zt), "Z", 40), M["white"]))
    items.append(SF.cross_decal("MR_Cross", 0.010, 0.0034, (-0.030, -0.044, zt + 0.0001), M["red"]))
    items.append(SF.ttext("MR_Water", "waterproof", 0.0045, (W / 2 - 0.008, -H / 2 + 0.007, zt), M["grey"],
                          font="arial.ttf", align="RIGHT"))
    for o in items:
        o.parent = parent
        if o.type == "FONT":
            o.data.extrude = 0.0


def build_model():
    S.clear_product()
    M = mats()
    blk = S.obj("MR_Block", S.box_bm((W - 0.002, H - 0.002, T - 2 * COV), (0.0005, 0, T / 2)), M["pages"], smooth=False)
    S.soften(blk, 0.0004, 2, 30)
    back = S.obj("MR_Back", S.rbox((W, H, COV), (0, 0, COV / 2), 0.0012, 2, 4), M["cover"])
    spine = S.obj("MR_Spine", S.rbox((0.0016, H, T), (-W / 2 + 0.0002, 0, T / 2), 0.0028, 1, 6), M["cover"])
    # front cover hinged at the spine and lifted about 9 degrees; underside shows the inside paper
    front = S.obj("MR_Front", S.rbox((W, H, COV), (W / 2, 0, COV / 2), 0.0012, 2, 4), M["cover"])
    lin = S.obj("MR_FrontIn", S.box_bm((W - 0.003, H - 0.003, 0.0001), (W / 2, 0, -0.00006)), M["inside"])
    lin.parent = front
    g = S.group("MR_FrontG", [front], (-W / 2, 0, T - COV), (0, math.radians(-9), 0))
    pr = S.group("MR_PrintG", [], (W / 2, 0, 0), (0, 0, 0))
    pr.parent = front
    cover_print(M, COV + 0.00001, pr)
    # top page slightly lifted following the cover
    pg = S.obj("MR_Page", S.box_bm((W - 0.004, H - 0.004, 0.0002), ((W - 0.004) / 2, 0, 0)), M["inside"])
    S.group("MR_PageG", [pg], (-W / 2 + 0.001, 0, T - COV - 0.0001), (0, math.radians(-3.5), 0))
    S.group("MR_Book", [o for o in S.prod_coll().objects if o.parent is None], (0, 0, 0), (0, 0, math.radians(-14)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.62, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
