"""LEE Filters 027 Medium Red lighting gel hero model (item: data/items/astro/red-film-truck-lamps.json).

Size: one 25 x 122 cm sheet (the pick's model name; pick.dimensions_mm was null), about 0.1 mm thick
polyester. Shown as the sheet arrives, loosely rolled across its 25 cm width, with about 30 cm
unrolled flat toward the camera so the deep red colour and its red-tinted shadow read. Built from
LEE's swatch and sheet photos: the white edge print with the filter name and number. No outside
assets. The film is a single surface with a gel shader (lights.gel_material): coloured
transparency without refraction, so the sweep shows through red and the shadow is tinted.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/red_film_truck_lamps.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
import bmesh
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, lights as L
for _m in (MAT, S, studio, L):
    importlib.reload(_m)

ITEM = "red-film-truck-lamps"
WID = 0.25          # sheet width (roll length)
FLAT = 0.30         # unrolled length
R0 = 0.024          # outer roll radius
TURNS = 4.2
DR = 0.0016         # radius lost per turn (loose roll)
T = 0.0002          # shown thickness (real gel ~0.1 mm)


def section():
    """(y, z) points of the sheet's cross-section: flat run toward -Y, then the roll behind."""
    pts = [(-FLAT + i * FLAT / 30, T) for i in range(31)]
    n = int(TURNS * 64)
    for i in range(1, n + 1):
        phi = 2 * math.pi * TURNS * i / n
        r = R0 - DR * phi / (2 * math.pi)
        pts.append((r * math.sin(phi), R0 - r * math.cos(phi) + T))
    return pts


def build_model():
    S.clear_product()
    gel = L.gel_material("Gel_027", (0.50, 0.010, 0.012), 0.06, 1.25)
    bm = bmesh.new()
    a, b = [], []
    for y, z in section():
        a.append(bm.verts.new((-WID / 2, y, z)))
        b.append(bm.verts.new((WID / 2, y, z)))
    for i in range(len(a) - 1):
        bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    sheet = S.obj("Gel_Sheet", bm, gel)
    p = [sheet]
    # white edge print along the flat run, near the +X edge
    ink = MAT.simple("Gel_Ink", (0.92, 0.92, 0.9, 1), 0.5)
    for k, y in enumerate((-0.27, -0.12)):
        t = S.text(f"Gel_Print{k}", "LEE Filters  027  Medium Red", "arialbd.ttf", 0.0042,
                   (WID / 2 - 0.006, y, 1.6 * T), ink, align="LEFT", facing=(0, 0, math.radians(90)),
                   extrude=0.00003)
        p.append(t)
    root = S.group("Gel", p, rot=(0, 0, math.radians(-24)))
    L.drop_to_floor(root, 0.0001)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.55)
    build_model()
    import bpy
    bpy.context.scene.cycles.transparent_max_bounces = 48     # many gel layers in a row
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.70, 0.78)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
