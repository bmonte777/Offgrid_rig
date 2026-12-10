"""All-terrain tyre, hero model (item: data/items/vehicle/tyres.json).

BFGoodrich All-Terrain T/A KO3 285/65 R18 121/118S (8PR, 3PMSF), 27.6 kg each; the item is five tyres
(four plus the full-size spare) for the factory 18 in wheels. One tyre is shown, standing, without a
wheel. Sizes from the size code: 828 mm overall diameter (457 mm rim + 2 x 65 % of 285 mm), 285 mm
section width, bead seat at the 18 in rim; tread depth about 15 mm, tread width about 235 mm and the
sidewall profile are estimates. The carcass is a lathed section with a real wall (hollow, open bead);
the tread is a generic interlocking all-terrain pattern (not the KO3 pattern): staggered slanted centre
blocks, intermediate blocks, chunky shoulder blocks that wrap over the shoulder and alternating long
and short sidewall lugs, 46 pitches round the tyre, with moulded rings on the sidewall. Black rubber;
no lettering, logos or markings.

Built from scripted geometry (shapes.py lathe and object helpers, materials.py rubber). No outside
assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/vehicle/tyres.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Matrix
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "tyres"
R = math.radians
RO = 0.4139                 # outer radius (828 mm diameter)
RG = RO - 0.0150            # groove floor (tread depth 15 mm)
N = 46                      # tread pitches


def mats():
    return {
        "tyre": MAT.rubber("TY_Rubber", "#19191a", 0.72),
        "tread": MAT.rubber("TY_Tread", "#1b1b1c", 0.80),
    }


def carcass_profile():
    """Closed (r, axial) section of the carcass with its wall: outer surface y >= 0 crown to bead,
    inner surface back to the crown, then the mirror for y < 0."""
    outer = [(RG, 0.0), (RG, 0.060), (RG - 0.001, 0.090), (RG - 0.004, 0.106), (RG - 0.012, 0.122), (RG - 0.026, 0.134),
             (RG - 0.045, 0.1405), (0.345, 0.1425), (0.315, 0.1420), (0.288, 0.1385), (0.266, 0.1320), (0.252, 0.1240),
             (0.244, 0.1170), (0.238, 0.1135), (0.2315, 0.1110), (0.2290, 0.1060), (0.2290, 0.0960), (0.2330, 0.0930)]
    inner = [(0.2420, 0.0960), (0.2560, 0.1140), (0.2800, 0.1250), (0.3150, 0.1300), (0.3450, 0.1300),
             (RG - 0.048, 0.1270), (RG - 0.030, 0.1190), (RG - 0.020, 0.1050), (RG - 0.016, 0.0800), (RG - 0.015, 0.0)]
    half = outer + inner                    # crown outside -> bead -> crown inside, y >= 0
    neg = [(r, -y) for r, y in reversed(half)][1:-1]     # inside crown -> bead -> outside crown, y <= 0
    return half + neg


def block(bm, base, r0, top, r1, th0):
    """Tread block: base polygon (s, y) at radius r0 lofted to the top polygon at r1; s is arc length at
    the outer radius from the pitch angle th0. The tyre's axle is Y."""
    def v(s, y, r):
        a = th0 + s / RO
        return bm.verts.new((r * math.sin(a), y, r * math.cos(a)))
    a = [v(s, y, r0) for s, y in base]
    b = [v(s, y, r1) for s, y in top]
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)


def side_lug(bm, th0, rad0, rad1, half_w, y0, y1, sign):
    """Sidewall lug: a radial bar on the sidewall from rad0 to rad1, raised from y0 to y1 (axial)."""
    def v(da, rad, y):
        a = th0 + da
        return bm.verts.new((rad * math.sin(a), sign * y, rad * math.cos(a)))
    w0, w1 = half_w / rad0, half_w / rad1
    t = 0.0025
    base = [v(-w0, rad0, y0), v(w0, rad0, y0), v(w1, rad1, y0), v(-w1, rad1, y0)]
    top = [v(-w0 + t / rad0, rad0 + t, y1), v(w0 - t / rad0, rad0 + t, y1), v(w1 - t / rad1, rad1, y1),
           v(-w1 + t / rad1, rad1, y1)]
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((base[i], base[j], top[j], top[i]))
    bm.faces.new(list(reversed(base)))
    bm.faces.new(top)


def para(s0, s1, y0, y1, skew, inset=0.0):
    """Slanted block outline: s range shifted by skew * y (gives the chevron look)."""
    pts = [(s0 + skew * y0, y0), (s1 + skew * y0, y0), (s1 + skew * y1, y1), (s0 + skew * y1, y1)]
    if inset:
        cs = sum(p[0] for p in pts) / 4
        cy = sum(p[1] for p in pts) / 4
        pts = [(p[0] + (cs - p[0]) * inset, p[1] + (cy - p[1]) * inset) for p in pts]
    return pts


def tread_bm():
    bm = bmesh.new()
    P = 2 * math.pi * RO / N
    r0 = RG - 0.002
    for k in range(N):
        th = 2 * math.pi * k / N
        h = P / 2
        # centre blocks, staggered half a pitch, slanted opposite ways
        for sgn, ds in ((-1, 0.0), (1, h)):
            y0, y1 = (0.008, 0.052) if sgn > 0 else (-0.052, -0.008)
            for a0, a1 in ((ds - 0.024, ds - 0.0035), (ds - 0.0015, ds + 0.016)):     # split by a sipe
                block(bm, para(a0, a1, y0, y1, 0.30 * sgn), r0, para(a0, a1, y0, y1, 0.30 * sgn, 0.07), RO, th)
        # intermediate blocks
        for sgn, ds in ((-1, h), (1, 0.0)):
            y0, y1 = (0.060, 0.094) if sgn > 0 else (-0.094, -0.060)
            for a0, a1 in ((ds - 0.020, ds - 0.001), (ds + 0.001, ds + 0.020)):
                block(bm, para(a0, a1, y0, y1, -0.25 * sgn), r0, para(a0, a1, y0, y1, -0.25 * sgn, 0.08), RO, th)
        # shoulder blocks wrapping over the shoulder
        for sgn in (-1, 1):
            ds = 0.0 if k % 2 == 0 else 0.002
            base = [(ds - 0.023, sgn * 0.102), (ds + 0.023, sgn * 0.102), (ds + 0.024, sgn * 0.143), (ds - 0.022, sgn * 0.143)]
            top = [(ds - 0.021, sgn * 0.103), (ds + 0.021, sgn * 0.103), (ds + 0.021, sgn * 0.128), (ds - 0.020, sgn * 0.128)]
            if sgn < 0:
                base, top = base[::-1], top[::-1]
            block(bm, base, RG - 0.038, top, RO, th)
        # sidewall lugs, long and short alternately
        for sgn in (-1, 1):
            long_ = (k + (0 if sgn > 0 else 1)) % 2 == 0
            side_lug(bm, th + (0.004 if long_ else -0.004), 0.315 if long_ else 0.345, 0.372, 0.012, 0.133, 0.1475, sgn)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def ring_prof(rad, y, h, w):
    """Moulded ridge round the sidewall at radius rad, raised h from the wall at axial y."""
    prof = [(rad - w / 2, y - 0.003), (rad - w / 2, y + h * 0.8), (rad - w * 0.2, y + h), (rad + w * 0.2, y + h),
            (rad + w / 2, y + h * 0.8), (rad + w / 2, y - 0.003)]
    return prof


def build_model():
    S.clear_product()
    M = mats()
    rot = Matrix.Rotation(R(-90), 3, "X")      # lathe axis Z -> tyre axle Y
    bm = S.lathe_bm(carcass_profile(), (0, 0, 0), 192, caps=False)
    bmesh.ops.rotate(bm, verts=list(bm.verts), matrix=rot)
    car = S.obj("TY_Carcass", bm, M["tyre"])
    parts = [car]
    # moulded rings on both sidewalls: rim protector near the bead and a fine line higher up
    for sgn in (-1, 1):
        for k, (rad, h, w) in enumerate(((0.262, 0.004, 0.010), (0.300, 0.0015, 0.003))):
            y = 0.1300 if k == 0 else 0.1410
            prof = ring_prof(rad, y, h, w)
            if sgn < 0:
                prof = [(r, -yy) for r, yy in reversed(prof)]
            rb = S.lathe_bm(prof, (0, 0, 0), 192, caps=False)
            bmesh.ops.rotate(rb, verts=list(rb.verts), matrix=rot)
            parts.append(S.obj(f"TY_Ring{sgn}{k}", rb, M["tyre"]))
    tr = S.obj("TY_Tread", tread_bm(), M["tread"], smooth=False)
    S.soften(tr, 0.0012, 2, 30)
    parts.append(tr)
    S.group("TY_Tyre", parts, (0, 0, RO), (0, 0, R(-12)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.0)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=20)
    studio.fit_frame(0.78, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
