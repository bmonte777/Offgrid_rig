"""Trasharoo spare-tyre trash bag (black), hero model (item: data/items/water/trasharoo.json).

Size from one WebSearch (retailer listings, not the maker): about 35.6 x 35.6 x 40.6 cm (14 x 14 x
16 in); fits 29-40 in spares, 22.7 kg max load from the item. Shown strapped to a spare wheel as it is
meant to ride (on this rig it straps to a tray rear bar or carrier instead, see the item): a boxy
heavy-duty bag against the wheel face, a top flap closed by two buckled straps, and three mounting
straps running round the tread to the back of the tyre. The wheel is the rig's 285/65 R18 spare (about
827 mm across) with a generic all-terrain tread and a satin black rim, only there to show the fit.
Bag depth as hung (about 200 mm), flap and strap layout are estimates. No logo.

Built from scripted geometry (soft.pillow_bm bag, a lathed tyre with procedural tread blocks, softgoods.webbing
straps). No fitting free model.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - rough_linen https://polyhaven.com/a/rough_linen  heavy Cordura-like weave (box-projected)

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/trasharoo.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF
for _m in (MAT, S, studio, SG, SF):
    importlib.reload(_m)

ITEM = "trasharoo"
R_T, W_T, R_RIM = 0.4135, 0.285, 0.2286     # tyre outer radius, section width, rim (18 in) radius
BW, BH, BD = 0.40, 0.36, 0.20               # bag width, height, depth as hung
BAG = "#323436"


def _ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def tyre_profile():
    """Half-section (r, z) from the front bead round the tread to the back bead (z = axial)."""
    pts = []
    hw = W_T / 2
    # sidewall front: bead (r=R_RIM+0.01) -> max bulge -> shoulder
    for i in range(14):
        t = i / 13
        r = R_RIM + 0.012 + (R_T - 0.035 - R_RIM - 0.012) * t
        z = -(hw - 0.025) - 0.022 * math.sin(math.pi * min(1.0, t * 1.15)) ** 0.8
        pts.append((r, z))
    # shoulder round to the tread
    zc, rc = -(hw - 0.035), R_T - 0.035
    a0 = math.atan2(pts[-1][1] - zc, pts[-1][0] - rc)
    for i in range(1, 9):
        a = a0 + (0 - a0) * i / 8
        pts.append((rc + 0.035 * math.cos(a), zc + 0.035 * math.sin(a) * 1.0))
    # tread
    for i in range(1, 22):
        pts.append((R_T, zc + (-2 * zc) * i / 22))
    back = [(r, -z) for r, z in reversed(pts)]
    return pts + back[1:]


def tyre_bm(segs=540):
    prof = tyre_profile()
    N = 34
    bm = bmesh.new()
    rows = []
    for k in range(segs):
        th = 2 * math.pi * k / segs
        row = []
        for r, z in prof:
            dr = 0.0
            if r > R_T - 0.04:
                # tread blocks: staggered rows of lugs, grooves cut 11 mm deep; shoulder lugs run onto the sidewall
                zone = int((z + W_T / 2) / (W_T / 4))
                f = (th * N / (2 * math.pi) + 0.5 * (zone % 2) + 0.15 * math.sin(z * 30)) % 1.0
                blk = _ss(0.0, 0.05, f) * _ss(0.62, 0.57, f)
                gz = abs(((z + W_T / 2) % (W_T / 4)) - W_T / 8) / (W_T / 8)   # 1 at the row edges
                blk *= _ss(0.97, 0.88, gz) if abs(z) < W_T / 2 - 0.03 else 1.0
                dr = -0.009 * (1 - blk) * _ss(R_T - 0.04, R_T - 0.012, r)
            row.append(bm.verts.new(((r + dr) * math.cos(th), (r + dr) * math.sin(th), z)))
        rows.append(row)
    n = len(prof)
    for k in range(segs):
        kk = (k + 1) % segs
        for j in range(n - 1):
            bm.faces.new((rows[k][j], rows[kk][j], rows[kk][j + 1], rows[k][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def rim_bm():
    hw = W_T / 2
    prof = [(0.0, -0.075), (0.05, -0.078), (0.07, -0.072), (0.14, -0.07), (0.19, -0.085), (R_RIM - 0.01, -0.10),
            (R_RIM + 0.012, -(hw - 0.02)), (R_RIM + 0.016, -(hw - 0.012)), (R_RIM + 0.004, -(hw - 0.008)),
            (R_RIM - 0.008, -(hw - 0.03)), (R_RIM - 0.01, hw - 0.03), (R_RIM + 0.012, hw - 0.012), (R_RIM, hw - 0.01),
            (R_RIM - 0.02, hw - 0.03), (0.0, hw - 0.03)]
    return S.lathe_bm(prof, (0, 0, 0), 96)


def side_z(r):
    """Front sidewall z (axial) at radius r, from the profile."""
    prof = tyre_profile()
    best = min(prof[:22], key=lambda p: abs(p[0] - r))
    return best[1]


def strap_round(name, ang, z_start, r_start, M, w=0.025):
    """Mounting strap from the bag edge up the front sidewall, across the tread and down the back.
    ang = angle in the wheel plane (0 = top). Wheel axis = local Z here."""
    c, s = math.sin(ang), math.cos(ang)
    pts = []
    for i in range(7):
        r = r_start + (R_T - 0.035 - r_start) * i / 6
        pts.append((r * c, r * s, min(z_start, side_z(r)) - 0.004))
    for i in range(9):
        a = -math.pi / 2 + math.pi * i / 8
        z = (W_T / 2 - 0.035) * math.sin(a)
        pts.append(((R_T + 0.004) * c, (R_T + 0.004) * s, z + (0.035 + 0.003) * math.sin(a) * 0.0))
    for i in range(5):
        r = R_T - 0.035 - 0.12 * i / 4
        pts.append((r * c, r * s, -side_z(r) + 0.004))
    # carry the tread section out to the tread surface explicitly
    out = []
    for p in pts:
        x, y, z = p
        rr = math.hypot(x, y)
        if abs(z) < W_T / 2 - 0.03 and rr > R_T - 0.04:
            k = (R_T + 0.004) / rr
            x, y = x * k, y * k
        out.append((x, y, z))
    return SG.webbing(name, out, w, 0.002, M["web"], side=(-s, c, 0) if True else None)


def build_model():
    S.clear_product()
    M = {
        "bag": SG.ph_fabric("TR_Bag", BAG, "rough_linen", tile=0.08, coord="Object", rough=(0.75, 0.92), nor=0.6,
                            sheen=0.12, tint_var=0.1, spec=0.2),
        "web": SG.webbing_mat("TR_Web", "#121314", pitch=0.0011, strength=0.35, sheen=0.08),
        "buckle": MAT.plastic("TR_Buckle", "#161718", 0.45, 2500, 0.1),
        "tyre": MAT.rubber("TR_Tyre", "#1c1d1e", 0.82),
        "rim": MAT.powder_coat("TR_Rim", "#232527", 0.38),
        "thread": MAT.simple("TR_Thread", MAT.srgb("#4a4b4d"), 0.7),
    }
    parts = []
    tyre = S.obj("TR_Tyre", tyre_bm(), M["tyre"])
    parts.append(tyre)
    parts.append(S.obj("TR_Rim", rim_bm(), M["rim"]))
    # bag against the wheel face (wheel axis = local Z; the face toward the camera is -Z)
    zf = -W_T / 2 - 0.004
    bag = S.obj("TR_BagBody", SF.pillow_bm((BW, BH, BD), (0, -0.02, zf - BD / 2 + 0.03), 0.035, bulge=0.012,
                                           bulge_sides=0.012, cuts=80, sag=0.004), M["bag"])
    SF.wrinkle(bag, 0.003, 0.06, 2)
    parts.append(bag)
    zb0, zb1 = zf - BD + 0.03, zf + 0.03            # bag front and back faces (z)
    ytop = -0.02 + BH / 2
    # top flap folding over the front, two buckled closure straps down the front
    flap_prof = [(zb1 - 0.01, ytop + 0.006), (zb0 + 0.02, ytop + 0.012), (zb0 - 0.006, ytop - 0.01),
                 (zb0 - 0.008, ytop - 0.07)]
    for i, (z, y) in enumerate(flap_prof):
        pass
    flap = S.obj("TR_Flap", SF.pillow_bm((BW + 0.012, 0.012, BD + 0.01), (0, ytop + 0.006, (zb0 + zb1) / 2), 0.006,
                                         bulge=0.003, cuts=60), M["bag"])
    SF.wrinkle(flap, 0.002, 0.05, 5)
    parts.append(flap)
    lip = S.obj("TR_FlapLip", SF.pillow_bm((BW + 0.012, 0.075, 0.012), (0, ytop - 0.03, zb0 - 0.006), 0.006,
                                           bulge=0.002, cuts=50), M["bag"])
    parts.append(lip)
    for sx in (-1, 1):
        x = sx * 0.12
        st = [(x, ytop - 0.05, zb0 - 0.0135), (x, ytop - 0.09, zb0 - 0.0125), (x, ytop - 0.12, zb0 - 0.011)]
        parts.append(SG.webbing(f"TR_Close{sx}", st, 0.025, 0.002, M["web"], side=(1, 0, 0)))
        bk = S.obj(f"TR_Buckle{sx}", S.rbox((0.032, 0.03, 0.009), (x, ytop - 0.135, zb0 - 0.014), 0.004, 2, 4), M["buckle"])
        S.soften(bk, 0.0012, 2, 30)
        parts.append(bk)
        lo = [(x, ytop - 0.15, zb0 - 0.012), (x, ytop - 0.2, zb0 - 0.011), (x, ytop - 0.24, zb0 - 0.01)]
        parts.append(SG.webbing(f"TR_CloseLo{sx}", lo, 0.025, 0.002, M["web"], side=(1, 0, 0)))
    # stitch lines along the bag's front edges
    for y in (-0.02 - BH / 2 + 0.02, ):
        sl = [(x, y, zb0 - 0.0115) for x in (-BW / 2 + 0.03, 0, BW / 2 - 0.03)]
        parts.append(SF.stitch_line("TR_Stitch", sl, M["thread"]))
    # three mounting straps: top and two lower
    parts.append(strap_round("TR_StrapTop", 0.0, zb1 - 0.01, ytop - 0.01, M))
    for sx in (-1, 1):
        parts.append(strap_round(f"TR_StrapLo{sx}", sx * math.radians(128), zb1 - 0.01, 0.24, M))
    g = S.group("TR", parts, (0, 0, R_T), (math.pi / 2, 0, math.radians(-122)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.0)
    build_model()
    studio.frame_camera((0.85, 0.5, 0.83), elev_deg=20)
    studio.fit_frame(0.55, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
