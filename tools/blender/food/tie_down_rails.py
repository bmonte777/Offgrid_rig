"""Kaiserkraft airline rail 2042, 1000 mm, hero model (item: data/items/food/tie-down-rails.json).

Sizes from the item: 1000 x 42 x 9.5 mm, semi-circular profile, 20 mm holes at 25 mm pitch, anodised
aluminium; 0.56 kg. The item is two rails (sold as a pack of two); one rail is shown. Modelled as a hollow
extrusion: a flat base strip with thin flanges and a domed top 9.5 mm high, a continuous slot along the
crown that opens into a 20 mm round hole every 25 mm (40 holes), and countersunk screw holes in the floor of
the channel under every fourth hole. Wall thickness, slot width and screw spacing are estimates. The rail is
long and low, so it is framed at the 45 degree kit elevation and laid at an angle to fill the frame. No
markings.

Built from scripted geometry (shapes.py, materials.py; boxes.py from B16). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/food/tie_down_rails.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bmesh
import materials as MAT, shapes as S, studio, boxes as BX
for _m in (MAT, S, studio, BX):
    importlib.reload(_m)

ITEM = "tie-down-rails"
R = math.radians
L, Wd, H = 1.000, 0.042, 0.0095
PITCH, HOLE = 0.025, 0.020
SLOT = 0.0105
WALL = 0.0024


def mats():
    return {
        "alu": MAT.anodised("TR_Alu", "#b9bbbd", 0.30, 0.05),
        "dark": MAT.simple("TR_Dark", "#1a1b1c", 0.7),
        "cut": MAT.anodised("TR_Cut", "#c9cbcd", 0.22, 0.04),
    }


def dome(r_half, h, base_z, n=24):
    """(y, z) points of a low circular arc from -r_half to +r_half rising h above base_z."""
    rad = (r_half ** 2 + h ** 2) / (2 * h)
    zc = base_z + h - rad
    a0 = math.asin(r_half / rad)
    return [(rad * math.sin(-a0 + 2 * a0 * i / n), zc + rad * math.cos(-a0 + 2 * a0 * i / n)) for i in range(n + 1)]


def section():
    """Closed outline (y, z) of the outer profile: flanges, then the dome."""
    pts = [(-Wd / 2, 0.0), (Wd / 2, 0.0), (Wd / 2, 0.0016), (0.017, 0.0022)]
    pts += [p for p in dome(0.017, H - 0.0022, 0.0022)][::-1][1:-1]
    pts += [(-0.017, 0.0022), (-Wd / 2, 0.0016)]
    return pts


def extrude_x_bm(pts_yz, length):
    """Solid from a closed (y, z) outline extruded along X, centred on x = 0."""
    bm = bmesh.new()
    vs = [bm.verts.new((-length / 2, y, z)) for y, z in pts_yz]
    f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f], ngon_method="EAR_CLIP")
    ex = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for e in ex["geom"]:
        if isinstance(e, bmesh.types.BMVert):
            e.co.x += length
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def rail(M):
    parts = []
    r = S.obj("TR_Rail", extrude_x_bm(section(), L), M["alu"])
    S.sharpen(r, 30)
    # hollow channel under the dome (closed floor stays)
    inner = [(-0.0145, 0.0020)] + [p for p in dome(0.0145, H - WALL - 0.0020, 0.0020)][1:-1] + [(0.0145, 0.0020)]
    inner = inner[::-1]
    S.cut(r, extrude_x_bm(inner, L + 0.01), "TR_Cavity")
    # slot and round holes through the crown
    S.cut(r, S.box_bm((L - 0.010, SLOT, 0.010), (0, 0, H)), "TR_Slot")
    n = int(round((L - 0.025) / PITCH)) + 1
    holes = []
    for k in range(n):
        x = -L / 2 + 0.0125 + k * PITCH
        holes.append(S.cyl_bm(HOLE / 2, 0.012, (x, 0, H), "Z", 40))
    S.cut(r, S.merge_bm(holes), "TR_Holes")
    S.soften(r, 0.0004, 2, 35)
    parts.append(r)
    # countersunk screw holes in the channel floor, under every fourth hole
    for k in range(2, n, 4):
        x = -L / 2 + 0.0125 + k * PITCH
        cs = S.obj(f"TR_CS{k}", S.lathe_bm([(0, 0.0), (0.0032, 0.0), (0.0032, 0.0012), (0.0058, 0.0021), (0, 0.0021)],
                                           (x, 0, -0.0001), 32), M["dark"])
        parts.append(cs)
    return parts


def build_model():
    S.clear_product()
    M = mats()
    parts = rail(M)
    S.group("TR_G", parts, (0, 0, 0), (0, 0, R(16)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.82, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
