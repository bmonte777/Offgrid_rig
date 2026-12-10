"""Outdoor shower / toilet privacy cubicle, hero model (item: data/items/water/shower-cubicle.json).

Front Runner (Dometic) Rack Mount Shower Cubicle RRAC178: deployed 1004 x 1065 x 1700 mm, stainless
frame, 240 gsm ripstop curtain, 2.9 kg (item). Shown deployed: the square stainless frame hangs from two
mounting brackets under a short cut-off section of black roof-rack slat (the cubicle mounts under a
rack, so without one it would float), and the curtain hangs from the frame on all four sides in loose
vertical folds, with a darker top band where it wraps the frame, a weighted bottom hem, corner seams
and a zipped door at the front centre with its pull. Curtain colour, fold depth, the door and the
bracket shape are estimates, not the maker's drawing; no logos.

Built from scripted geometry: the curtain is one closed sheet hung round a rounded-rectangle path with
folds displaced along the path normal (deeper toward the hem); softgoods.py ripstop material (Poly Haven
"terlenka" fabric scan, CC0, as in B12-B17); shapes.py tubes; boxes.py sheet aluminium. The 1.7 m
subject uses the larger studio sweep (as the telescope cover in B17).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/shower_cubicle.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
import bpy, bmesh
from mathutils import Vector, noise
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, softgoods as SG, boxes as BX
for _m in (MAT, S, studio, SF, SG, BX):
    importlib.reload(_m)

ITEM = "shower-cubicle"
R = math.radians
FW, FD = 1.004, 1.065       # frame (x, y)
ZF = 1.700                  # frame height (top of the curtain)
ZH = 0.025                  # hem height above the floor
RC = 0.07                   # corner radius of the curtain path
TUBE_R = 0.0125


def mats():
    return {
        "curtain": SG.ripstop_mat("SC_Curtain", "#4a4f53", cell=0.006, rough=0.55, coat=0.15),
        "band": SG.ripstop_mat("SC_Band", "#2b2e31", cell=0.006, rough=0.5, coat=0.2),
        "steel": MAT.brushed_aluminium("SC_Steel", (0.72, 0.73, 0.74, 1), 0.22, "X"),
        "rack": MAT.powder_coat("SC_Rack", "#18191a", 0.48),
        "cut": BX.sheet_alu("SC_Cut", "#c4c6c8", 0.3),
        "zip": MAT.plastic("SC_Zip", "#151617", 0.45, 2600, 0.02),
        "pull": MAT.metal("SC_Pull", "#2a2c2e", 0.35),
        "seam": MAT.simple("SC_Seam", MAT.srgb("#2f3336"), 0.7),
    }


def fold_off(s, t):
    """Outward offset of the curtain at path length s and drop fraction t (0 top, 1 hem): irregular
    vertical folds, shallow where the curtain is gathered on the frame and deeper toward the hem, plus a
    slight flare at the hem."""
    ph = (2 * math.pi * s / 0.14 + 7.0 * noise.noise(Vector((s * 0.9, 0.3, 0.9)))
          + 2.0 * noise.noise(Vector((s * 2.6, t * 1.2, 0.7))))
    amp = (0.005 + 0.030 * t ** 0.7) * (0.30 + 0.70 * abs(noise.noise(Vector((s * 1.7, t * 0.6, 4.2)))) + 0.15)
    sway = 0.012 * t * noise.noise(Vector((s * 0.9, t * 0.9, 2.1)))
    return amp * math.sin(ph) + sway + 0.018 * t ** 3


def perimeter(step=0.008):
    """Rounded-rectangle path round the frame, starting at the front centre (x = 0, y = -FD/2) and
    running toward +X (counter-clockwise from above). Returns points (x, y), outward normals and s."""
    hx, hy = FW / 2 - 0.004, FD / 2 - 0.004
    segs = []
    # straight runs and quarter arcs, CCW from the front centre
    corners = [(hx - RC, -hy + RC, -90), (hx - RC, hy - RC, 0), (-hx + RC, hy - RC, 90), (-hx + RC, -hy + RC, 180)]
    pts = [(0.0, -hy)]
    for cx, cy, a0 in corners:
        for i in range(0, 13):
            a = math.radians(a0 + 90 * i / 12)
            pts.append((cx + RC * math.cos(a), cy + RC * math.sin(a)))
    pts.append((0.0, -hy))
    P = SG.resample([Vector((x, y, 0)) for x, y in pts], step)
    out, nrm, ss = [], [], [0.0]
    for i, p in enumerate(P):
        q0, q1 = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]
        t = (q1 - q0).normalized()
        nrm.append(Vector((t.y, -t.x, 0)))   # CCW path: outward is to the right of the tangent
        out.append(p)
        if i:
            ss.append(ss[-1] + (p - P[i - 1]).length)
    return out, nrm, ss


def curtain(M):
    P, N, Ssum = perimeter()
    L = Ssum[-1]
    nz = 150
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    grid = []
    lam = 0.115
    for j in range(nz + 1):
        t = j / nz                       # 0 at the top, 1 at the hem
        z = ZF - (ZF - ZH) * t
        row = []
        for i, (p, n) in enumerate(zip(P, N)):
            s = Ssum[i]
            off = fold_off(s, t)
            flare = 0.0
            # the door: the curtain parts slightly at the zip near the bottom (it is zipped shut above)
            ds = min(s, L - s)
            if ds < 0.03:
                off -= 0.004 * (1 - ds / 0.03)
            w = p + n * (off + flare)
            row.append(bm.verts.new((w.x, w.y, z)))
        grid.append(row)
    for j in range(nz):
        for i in range(len(P) - 1):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            for lp, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uvl].uv = (Ssum[ii], (ZF - ZH) * jj / nz)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    ob = S.obj("SC_Curtain", bm, M["curtain"])
    so = ob.modifiers.new("Thick", "SOLIDIFY")
    so.thickness = 0.0009
    so.offset = 0.0
    return ob, P, N, Ssum


def band_ring(name, P, N, Ssum, z0, z1, push, mat, lam=0.115, amp_fn=None):
    """A band (top valance, hem) following the curtain's folds between z0 and z1, pushed out by `push`."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rows = []
    for z in (z0, (z0 + z1) / 2, z1):
        t = (ZF - z) / (ZF - ZH)
        row = []
        for i, (p, n) in enumerate(zip(P, N)):
            s = Ssum[i]
            off = fold_off(s, max(t, 0.0))
            w = p + n * (off + push)
            row.append(bm.verts.new((w.x, w.y, z)))
        rows.append(row)
    for j in range(2):
        for i in range(len(P) - 1):
            f = bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
            for lp, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uvl].uv = (Ssum[ii], jj * abs(z1 - z0) / 2)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    ob = S.obj(name, bm, mat)
    so = ob.modifiers.new("Thick", "SOLIDIFY")
    so.thickness = 0.0012
    so.offset = 1.0
    return ob


def curtain_pt(P, N, Ssum, s, z, push=0.0):
    """Point on the curtain surface at path length s and height z."""
    L = Ssum[-1]
    s %= L
    i = min(range(len(Ssum)), key=lambda k: abs(Ssum[k] - s))
    t = (ZF - z) / (ZF - ZH)
    off = fold_off(s, t)
    w = P[i] + N[i] * (off + push)
    return (w.x, w.y, z)


def frame(M):
    parts = []
    hx, hy, rc = FW / 2, FD / 2, 0.06
    pts = []
    for cx, cy, a0 in ((hx - rc, -hy + rc, -90), (hx - rc, hy - rc, 0), (-hx + rc, hy - rc, 90), (-hx + rc, -hy + rc, 180)):
        for i in range(0, 7):
            a = math.radians(a0 + 90 * i / 6)
            pts.append((cx + rc * math.cos(a), cy + rc * math.sin(a), ZF + 0.004))
    pts.append(pts[0])
    parts.append(S.tube("SC_Frame", pts, TUBE_R, M["steel"], smooth_pts=False, res=2, bevel_res=6))
    # mounting brackets at the back, up to a cut-off roof-rack slat
    zr = ZF + 0.115
    for sx in (-1, 1):
        x = sx * 0.300
        br = S.obj(f"SC_Bracket{sx}", S.rbox((0.040, 0.006, 0.120), (x, hy - 0.010, ZF + 0.055), 0.004, 1, 4), M["steel"])
        S.soften(br, 0.0012, 2, 30)
        clamp = S.obj(f"SC_Clamp{sx}", S.cyl_bm(TUBE_R + 0.004, 0.034, (x, hy, ZF + 0.004), "X", 32), M["steel"])
        bolt = S.obj(f"SC_Bolt{sx}", S.hex_bm(0.007, 0.006, (0, 0, 0)), M["steel"])
        bolt.rotation_euler = (R(90), 0, 0)
        bolt.location = (x, hy - 0.016, ZF + 0.090)
        parts += [br, clamp, bolt]
    slat = S.obj("SC_Slat", S.rbox((0.80, 0.090, 0.028), (0, hy + 0.010, zr + 0.014), 0.004, 0, 4), M["rack"])
    S.soften(slat, 0.0015, 2, 30)
    groove = S.obj("SC_Groove", S.box_bm((0.80, 0.010, 0.004), (0, hy + 0.010, zr - 0.0005)), M["zip"])
    parts += [slat, groove]
    for sx in (-1, 1):   # bare cut ends of the slat
        parts.append(S.obj(f"SC_Cut{sx}", S.box_bm((0.0008, 0.088, 0.026), (sx * 0.4005, hy + 0.010, zr + 0.014)),
                           M["cut"]))
    return parts


def details(M, P, N, Ssum):
    parts = []
    L = Ssum[-1]
    # top band wrapping the frame, and the hem band
    parts.append(band_ring("SC_TopBand", P, N, Ssum, ZF + 0.022, ZF - 0.075, 0.0016, M["band"]))
    parts.append(band_ring("SC_Hem", P, N, Ssum, ZH + 0.060, ZH, 0.0016, M["band"]))
    # zip up the front centre, with its pull near the top
    zip_pts = [curtain_pt(P, N, Ssum, 0.0, z, 0.0016) for z in [ZF - 0.08 - k * 0.05 for k in range(32)]]
    parts.append(SG.plain_tube("SC_Zip", zip_pts, 0.0035, M["zip"], ring=10, flat=0.45))
    zp = curtain_pt(P, N, Ssum, 0.0, ZF - 0.25, 0.006)
    pull = S.obj("SC_Pull", S.rbox((0.012, 0.005, 0.040), (zp[0], zp[1] - 0.002, zp[2] - 0.020), 0.003, 1, 4), M["pull"])
    parts.append(pull)
    # corner seams
    for k in range(4):
        sc = L / 8 + k * L / 4
        sp = [curtain_pt(P, N, Ssum, sc, z, 0.0012) for z in [ZF - 0.08 - i * 0.06 for i in range(27)]]
        parts.append(SG.plain_tube(f"SC_Seam{k}", sp, 0.0016, M["seam"], ring=8, flat=0.5))
    return parts


def build_model():
    S.clear_product()
    M = mats()
    ob, P, N, Ssum = curtain(M)
    frame(M)
    details(M, P, N, Ssum)
    for o in S.prod_coll().objects:
        if o.parent is None:
            o.rotation_euler.z += 0.0


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.3)
    # a 1.8 m subject needs a bigger sweep than the default (the camera sees past its edges)
    bpy.data.objects.remove(bpy.data.objects["Studio_Sweep"], do_unlink=True)
    studio.build_sweep(width=30.0, depth=20.0, height=14.0, radius=3.0)
    build_model()
    studio.frame_camera((1.1, 1.2, 1.85), elev_deg=20)
    studio.fit_frame(0.56, 0.86)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
