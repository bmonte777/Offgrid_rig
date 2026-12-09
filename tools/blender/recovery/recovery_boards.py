"""MAXTRAX Xtreme recovery board (Stealth Black), hero model (item: data/items/recovery/recovery-boards.json).

The item is a pair; one board is shown (DESIGN.md: several units). pick.dimensions_mm: 1150 x 330 x
85 mm for two stacked, so one board is about 1150 x 330 x 42 mm. Built as an engineering-nylon board
in stealth black: spade-tapered ends for digging, a raised rim, six moulded grab handles along the
long edges, a field of open cells between cross ribs, and the replaceable hard-anodised alloy cleats
(teeth) along every rib; MAXTRAX moulded into each end. Rib pitch, cell sizes and the cleat shape are
estimates from product photos. Shown lying flat on its perimeter lip.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/recovery_boards.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "recovery-boards"
L, W = 1.150, 0.330
T_PLATE = 0.024          # deck
Z_RIM = 0.034            # rim top
Z_RIB = 0.032            # rib top
RIB_PITCH = 0.074
FIELD_HW = 0.100         # half-width of the cleated field
LIFT = 0.008            # the board stands on its perimeter lip, deck raised off the floor
END_TAPER = 0.034        # spade taper at each end (x), narrowing the end by 2 x 0.045


def mats():
    return {
        "nylon": MAT.plastic("RB_Nylon", "#141516", 0.5, 1400, 0.08, rough_var=0.12),
        "cleat": MAT.anodised("RB_Cleat", "#2b2d30", 0.36),
        "mark": MAT.plastic("RB_Mark", "#1b1c1e", 0.38, 1400, 0.04),
    }


def outline(hx, hy, taper, inset_y):
    return [(-hx, -hy + inset_y), (-hx + taper, -hy), (hx - taper, -hy), (hx, -hy + inset_y),
            (hx, hy - inset_y), (hx - taper, hy), (-hx + taper, hy), (-hx, hy - inset_y)]


def prism(pts, z0, z1):
    bm = bmesh.new()
    a = [bm.verts.new((x, y, z0)) for x, y in pts]
    b = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def deck(M):
    d = S.obj("RB_Deck", prism(outline(L / 2, W / 2, END_TAPER, 0.045), 0.0, T_PLATE), M["nylon"])
    cut = []
    # open cells between the ribs: three across the field
    n = int((L - 0.20) / RIB_PITCH)
    x0 = -(n - 1) * RIB_PITCH / 2
    for i in range(n - 1):
        cx = x0 + (i + 0.5) * RIB_PITCH
        for cy in (-0.050, 0.050):
            cut.append(S.rbox((RIB_PITCH - 0.022, 0.084, 0.08), (cx, cy, T_PLATE / 2), 0.012, 2, 6))
    # grab handles along both long edges
    for hx in (-0.36, 0.0, 0.36):
        for sy in (-1, 1):
            cut.append(S.rbox((0.130, 0.032, 0.08), (hx, sy * 0.132, T_PLATE / 2), 0.016, 2, 8))
    S.cut(d, S.merge_bm(cut), "RB_Holes_cut")
    S.soften(d, 0.0025, 2, 30)
    return d, x0, n


def rim(M):
    outer = prism(outline(L / 2, W / 2, END_TAPER, 0.045), -LIFT, Z_RIM)
    r = S.obj("RB_Rim", outer, M["nylon"])
    S.cut(r, prism(outline(L / 2 - 0.020, W / 2 - 0.016, END_TAPER, 0.040), -0.02, 0.05), "RB_RimIn_cut")
    S.soften(r, 0.003, 3, 30)
    # handle bridges: the strip of rim beside each handle is its grip, lightly rounded
    out = [r]
    # spine bars between the field and the handles
    for sy in (-1, 1):
        b = S.obj(f"RB_Spine_{sy}", S.rbox((L - 0.13, 0.014, Z_RIB - T_PLATE + 0.001),
                                          (0, sy * (FIELD_HW + 0.010), (Z_RIB + T_PLATE) / 2), 0.004, 0, 4),
                  M["nylon"])
        S.soften(b, 0.002, 2, 30)
        out.append(b)
    return out


def ribs_and_cleats(M, x0, n):
    ribs, cleats = [], []
    for i in range(n):
        cx = x0 + i * RIB_PITCH
        ribs.append(S.rbox((0.014, 2 * FIELD_HW + 0.012, Z_RIB - T_PLATE + 0.001), (cx, 0, (Z_RIB + T_PLATE) / 2),
                           0.004, 1, 4))
        for k in range(6):
            cy = -FIELD_HW + 0.017 + k * (2 * FIELD_HW - 0.034) / 5
            # alloy cleat: a tapered tooth with a flat top, sitting on the rib
            bm = S.box_bm((0.012, 0.016, 0.012), (cx, cy, Z_RIB + 0.006))
            for v in bm.verts:
                if v.co.z > Z_RIB + 0.006:
                    v.co.x = cx + (v.co.x - cx) * 0.45
                    v.co.y = cy + (v.co.y - cy) * 0.6
            cleats.append(bm)
    r = S.obj("RB_Ribs", S.merge_bm(ribs), M["nylon"])
    S.soften(r, 0.0015, 2, 30)
    c = S.obj("RB_Cleats", S.merge_bm(cleats), M["cleat"])
    S.soften(c, 0.0008, 2, 30)
    return [r, c]


def marks(M):
    out = []
    for sx in (-1, 1):
        t = S.text(f"RB_Mark_{sx}", "MAXTRAX", "arialbd.ttf", 0.026, (sx * (L / 2 - 0.058), 0, T_PLATE + 0.0003),
                   M["mark"], align="CENTER", extrude=0.0012, facing="+Z", valign="CENTER")
        t.rotation_euler = (0, 0, math.radians(-90 if sx < 0 else 90))
        out.append(t)
    return out


def build_model():
    S.clear_product()
    M = mats()
    d, x0, n = deck(M)
    parts = [d, *rim(M), *ribs_and_cleats(M, x0, n), *marks(M)]
    S.group("RB", parts, (0, 0, LIFT), (0, 0, math.radians(-14)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.0)
    build_model()
    studio.frame_camera((1.15, 0.6, 0.04))
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
