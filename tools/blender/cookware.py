"""Cookware and stove parts for catalogue hero models (added in B15).

Units are metres; parts are built at the origin standing on z=0 (group and place them with shapes.group).

    import sys, importlib
    sys.path.insert(0, "K:/Claude Projects/Offgrid Rig/tools/blender")
    import cookware as CW; importlib.reload(CW)

Materials
  steel(name, finish)      18/8 stainless: "brushed" (spun, fine lines that follow the meridian, so they run round
                           a lathed wall and in rings on a base), "satin", "polished" (mirror inside of pots)
  titanium(name)           raw titanium, warm grey with a slight straw tint
  hard_anodised(name)      hard-anodised aluminium (dark grey, matte)
  silicone(name, hexcol)   food-grade silicone: soft gloss, slight subsurface
  glass_ceramic(name)      black glass-ceramic hob top
Geometry
  vessel_bm(...)           hollow pot / pan / mug / bowl wall with real thickness and a rounded or rolled rim
  dome_lid_bm(...)         shallow domed lid with a drop rim (sits on or in a pot rim)
  accordion_bm(...)        collapsible silicone wall: folded bellows ring between two radii
  wire(name, pts, r, mat)  round-wire handle or bail (smoothed tube)
  strap_handle_bm(...)     flat folding handle (pressed strap with rounded ends)
  hole_dots(...)           colander / vent holes as dark discs laid on a surface of revolution
"""
import bpy, bmesh, math
from mathutils import Vector
import materials as MAT, shapes as S


# ---------------------------------------------------------------- materials
def _spun_lines(n, l, b, scale=900.0, strength=0.05, rough=0.24, var=0.06):
    """Fine spinning lines: a noise driven by (r + z) so lines run round the Z axis on walls and in
    concentric rings on bases; roughness varies along the same lines."""
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sep.inputs["Vector"])
    cxy = n.new("ShaderNodeCombineXYZ")
    l.new(sep.outputs["X"], cxy.inputs["X"])
    l.new(sep.outputs["Y"], cxy.inputs["Y"])
    ln = n.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    l.new(cxy.outputs["Vector"], ln.inputs[0])
    add = n.new("ShaderNodeMath")
    add.operation = "ADD"
    l.new(ln.outputs["Value"], add.inputs[0])
    l.new(sep.outputs["Z"], add.inputs[1])
    mul = n.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = scale
    l.new(add.outputs[0], mul.inputs[0])
    at = n.new("ShaderNodeMath")
    at.operation = "ARCTAN2"
    l.new(sep.outputs["Y"], at.inputs[0])
    l.new(sep.outputs["X"], at.inputs[1])
    v = n.new("ShaderNodeCombineXYZ")
    l.new(mul.outputs[0], v.inputs["X"])
    l.new(at.outputs[0], v.inputs["Y"])
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.0
    noise.inputs["Detail"].default_value = 8.0
    l.new(v.outputs["Vector"], noise.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = 0.0001
    l.new(noise.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.01, rough - var)
    mr.inputs["To Max"].default_value = rough + var
    l.new(noise.outputs["Fac"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], b.inputs["Roughness"])
    # large smudges so wide faces are not uniformly lit
    big = n.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value = 14.0
    l.new(tc.outputs["Object"], big.inputs["Vector"])
    mr2 = n.new("ShaderNodeMapRange")
    mr2.inputs["To Min"].default_value = 0.0
    mr2.inputs["To Max"].default_value = var * 1.5
    l.new(big.outputs["Fac"], mr2.inputs["Value"])
    add2 = n.new("ShaderNodeMath")
    add2.operation = "ADD"
    l.new(mr.outputs["Result"], add2.inputs[0])
    l.new(mr2.outputs["Result"], add2.inputs[1])
    l.new(add2.outputs[0], b.inputs["Roughness"])


def steel(name, finish="brushed", hexcol="#a9abad"):
    """18/8 stainless. finish: brushed (spun lines, anisotropic round Z), satin, polished."""
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    b.inputs["Metallic"].default_value = 1.0
    rough, var, aniso, strength = {"brushed": (0.22, 0.06, 0.55, 0.06),
                                   "satin": (0.30, 0.05, 0.25, 0.03),
                                   "polished": (0.07, 0.025, 0.15, 0.015)}[finish]
    b.inputs["Anisotropic"].default_value = aniso
    _spun_lines(n, l, b, 900.0, strength, rough, var)
    return m


def titanium(name, hexcol="#8f8a80", rough=0.28):
    m = steel(name, "brushed", hexcol)
    m.node_tree.nodes["Principled BSDF"].inputs["Anisotropic"].default_value = 0.35
    return m


def hard_anodised(name, hexcol="#3a3c3f", rough=0.42):
    return MAT.anodised(name, hexcol, rough, 0.06)


def silicone(name, hexcol, rough=0.38):
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    tc = MAT._noise_bump(n, l, b, 2200, 0.08, 0.0002)
    MAT._rough_var(n, l, b, tc, rough, 0.05)
    b.inputs["Subsurface Weight"].default_value = 0.12
    b.inputs["Subsurface Radius"].default_value = (0.004, 0.003, 0.003)
    b.inputs["Specular IOR Level"].default_value = 0.4
    return m


def glass_ceramic(name, hexcol="#08090a", rough=0.05):
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Coat Roughness"].default_value = 0.04
    tc = MAT._noise_bump(n, l, b, 60, 0.02, 0.0004)
    return m


# ---------------------------------------------------------------- geometry
def _offset(curve, t):
    """Offset an open (r, z) polyline by t to its left (inside of a vessel drawn bottom-out-up)."""
    out = []
    for i, (r, z) in enumerate(curve):
        a = curve[max(i - 1, 0)]
        c = curve[min(i + 1, len(curve) - 1)]
        dr, dz = c[0] - a[0], c[1] - a[1]
        L = math.hypot(dr, dz) or 1.0
        nr, nz = -dz / L, dr / L          # left normal (inward / upward)
        out.append((r + nr * t, z + nz * t))
    return out


def vessel_curve(r_base, r_rim, h, corner=0.012, n_corner=10, belly=0.0, n_wall=12):
    """Outer (r, z) curve of a pot from the base centre out and up to the rim. belly bows the wall out."""
    pts = [(0.0, 0.0), (max(r_base - corner, 0.0) * 0.5, 0.0)]
    cx, cz = r_base - corner, corner
    for i in range(n_corner + 1):
        a = math.radians(-90 + 90 * i / n_corner)
        pts.append((cx + corner * math.cos(a), cz + corner * math.sin(a)))
    z0, r0 = corner, r_base
    for i in range(1, n_wall + 1):
        t = i / n_wall
        z = z0 + (h - z0) * t
        r = r0 + (r_rim - r0) * t + belly * math.sin(math.pi * t)
        pts.append((r, z))
    return pts


def vessel_bm(r_base, r_rim, h, t=0.0009, corner=0.012, rim="round", rim_r=0.0022, belly=0.0, segs=128,
              center=(0, 0, 0), n_wall=12, curve=None):
    """Hollow vessel as one closed solid of revolution: outer skin, rim, inner skin (thickness t).
    rim: "round" (half-round lip), "rolled" (outward bead of radius rim_r), "flat"."""
    outer = curve or vessel_curve(r_base, r_rim, h, corner, belly=belly, n_wall=n_wall)
    inner = _offset(outer, t)
    inner[0] = (0.0, t)
    rt, zt = outer[-1]
    ri, zi = inner[-1]
    cap = []
    if rim in ("round", "rolled"):
        cx, cz = (rt + ri) / 2, (zt + zi) / 2
        rr = math.hypot(rt - ri, zt - zi) / 2
        for i in range(1, 8):
            a = math.radians(180 * i / 8)
            cap.append((cx + rr * math.cos(a), cz + rr * math.sin(a)))
    prof = outer + cap + list(reversed(inner))
    bm = S.lathe_bm(prof, center, segs)
    if rim == "rolled":                     # outward bead round the lip
        bm2 = bead_bm(rt + rim_r * 0.55, zt - rim_r * 0.35, rim_r, center, segs)
        bm = S.merge_bm([bm, bm2])
    return bm


def bead_bm(R, z, a, center=(0, 0, 0), segs=128, ring=12):
    """Round-section ring (rolled rim bead) of section radius a at radius R, height z."""
    bm = bmesh.new()
    rings = []
    for i in range(segs):
        A = 2 * math.pi * i / segs
        rings.append([bm.verts.new((center[0] + (R + a * math.cos(2 * math.pi * k / ring)) * math.cos(A),
                                    center[1] + (R + a * math.cos(2 * math.pi * k / ring)) * math.sin(A),
                                    center[2] + z + a * math.sin(2 * math.pi * k / ring))) for k in range(ring)])
    for i in range(segs):
        a0, a1 = rings[i], rings[(i + 1) % segs]
        for k in range(ring):
            bm.faces.new((a0[k], a1[k], a1[(k + 1) % ring], a0[(k + 1) % ring]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def dome_lid_bm(r, dome=0.012, drop=0.006, t=0.0008, segs=128, center=(0, 0, 0), flange=0.0, step=0.0, n=20):
    """Lid: a drop rim of height `drop` at radius r (base at z=0), a flat shoulder of width `step`, then a
    parabolic dome rising `dome`. flange>0 adds an outward flat lip at the top of the drop rim."""
    r_sh = r - step
    top = []                                   # centre -> shoulder (top surface)
    for i in range(n + 1):
        rr = r_sh * i / n
        top.append((rr, drop + t + dome * (1 - (rr / r_sh) ** 2)))
    if step > 0:
        top.append((r, drop + t))
    if flange > 0:
        top += [(r + flange, drop + t), (r + flange, drop), (r + 0.0004, drop)]
    top += [(r, drop * 0.5), (r - t * 0.3, 0.0), (r - t, 0.0)]     # drop rim, soft bottom edge
    und = [(r - t, drop)]
    if step > 0:
        und.append((r_sh - t, drop))
    for i in range(n, -1, -1):
        rr = (r_sh - t) * i / n
        und.append((rr, drop + dome * (1 - (rr / r_sh) ** 2)))
    return S.lathe_bm(_dedupe(top + und), center, segs)


def _dedupe(prof, eps=1e-6):
    out = []
    for p in prof:
        if not out or abs(out[-1][0] - p[0]) > eps or abs(out[-1][1] - p[1]) > eps:
            out.append(p)
    return out


def accordion_bm(r_bot, r_top, h, folds=4, depth=0.006, t=0.0012, z0=0.0, segs=128, center=(0, 0, 0),
                 squash=1.0, crisp=0.0):
    """Collapsible silicone bellows between radius r_bot (z0) and r_top (z0+h): zig-zag wall with rounded
    folds, as a hollow solid (thickness t). squash<1 compresses the folds (partly collapsed)."""
    pts = []
    n = folds * 2
    for i in range(n * 10 + 1):
        u = i / (n * 10)
        z = z0 + h * u
        if crisp > 0:       # creased folds: sharp outer ridges at the ends of each fold, rounded valleys
            r = r_bot + (r_top - r_bot) * u - depth * abs(math.sin(math.pi * folds * u)) ** (1 - crisp) * squash
        else:
            r = r_bot + (r_top - r_bot) * u + depth * 0.5 * (1 - math.cos(2 * math.pi * folds * u)) * squash
        pts.append((r, z))
    inner = _offset(list(reversed(pts)), t)
    prof = pts + inner
    return S.lathe_bm(prof, center, segs)


def wire(name, pts, r, mat, res=10):
    ob = S.tube(name, pts, r, mat, True, res, 6)
    return ob


def strap_handle_bm(length, w0, w1, t, r_end=None, n=24):
    """Flat pressed strap lying along +X from x=0 (pivot end, width w0) to x=length (grip end, width w1),
    thickness t, rounded ends. Built in XY, extruded along Z."""
    r_end = r_end or w1 / 2
    pts = []
    # bottom edge (y<0) from pivot to grip, around the grip end, back along top edge, around pivot
    m = 20
    for i in range(m + 1):
        x = (length - r_end) * i / m
        w = w0 + (w1 - w0) * (x / max(length - r_end, 1e-6))
        pts.append((x, -w / 2))
    for i in range(1, n):
        a = math.radians(-90 + 180 * i / n)
        pts.append((length - r_end + r_end * math.cos(a), r_end * math.sin(a) * (w1 / 2) / r_end))
    for i in range(m, -1, -1):
        x = (length - r_end) * i / m
        w = w0 + (w1 - w0) * (x / max(length - r_end, 1e-6))
        pts.append((x, w / 2))
    for i in range(1, n):
        a = math.radians(90 + 180 * i / n)
        pts.append((w0 / 2 * math.cos(a), w0 / 2 * math.sin(a)))
    return S.profile_bm(pts, t, t / 2, "XY")


def hole_dots(prefix, profile_r_z, angles_deg, mat, rad=0.0018, lift=0.0002, segs=16):
    """Dark discs (stamped holes) at (r, z) on a surface of revolution, one per angle; each disc is
    tilted to the local surface. profile_r_z: (r, z, slope) slope = dz/dr of the surface there."""
    out = []
    r, z, slope = profile_r_z
    tilt = math.atan(slope)
    for k, a in enumerate(angles_deg):
        bm = S.cyl_bm(rad, 0.0002, (0, 0, 0), "Z", segs)
        ob = S.obj(f"{prefix}{k}", bm, mat, smooth=False)
        A = math.radians(a)
        ob.location = (r * math.cos(A), r * math.sin(A), z + lift)
        ob.rotation_euler = (0, -tilt, 0)
        ob.rotation_mode = "ZYX"
        ob.rotation_euler = (0, -tilt, A)
        out.append(ob)
    return out


def _interp(stations, x):
    """Catmull-Rom interpolation of station tuples (x, ...) at x (smooth through every station)."""
    n = len(stations)
    if x <= stations[0][0]:
        return stations[0]
    if x >= stations[-1][0]:
        return stations[-1]
    for i in range(n - 1):
        a, b = stations[i], stations[i + 1]
        if a[0] <= x <= b[0]:
            p0 = stations[max(i - 1, 0)]
            p3 = stations[min(i + 2, n - 1)]
            u = (x - a[0]) / max(b[0] - a[0], 1e-9)
            out = [x]
            for k in range(1, len(a)):
                m1 = (b[k] - p0[k]) / max(b[0] - p0[0], 1e-9) * (b[0] - a[0])
                m2 = (p3[k] - a[k]) / max(p3[0] - a[0], 1e-9) * (b[0] - a[0])
                h00, h10 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u
                h01, h11 = -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
                out.append(h00 * a[k] + h10 * m1 + h01 * b[k] + h11 * m2)
            return tuple(out)


def round_end(x_c, a, at_end, n=8, w=None, t=None, zc=None, dip=0.0, yo=0.0):
    """Stations closing a utensil end as a half ellipse of half-length a about x_c (at_end: toward +X).
    w, t, zc are the values at x_c; returns stations ordered by x."""
    out = []
    for i in range(1, n + 1):
        th = math.pi / 2 * i / n
        f = math.cos(th)
        x = x_c + (a if at_end else -a) * math.sin(th)
        out.append((x, max(w * f, 0.0015), t * (0.6 + 0.4 * f), zc, dip * f * f, yo))
    return out if at_end else list(reversed(out))


def utensil_bm(stations, steps=160, n_sec=28, p=0.32):
    """Flatware blank lofted along +X from stations (x, width, thickness, z_centre, dip, y_offset):
    boxy-round sections, a dip across the width for spoon bowls (both faces follow it, so the bowl is a
    shell), y_offset for asymmetric blades. Ends close down to the first and last stations' widths: give
    them a small width for rounded ends."""
    x0, x1 = stations[0][0], stations[-1][0]
    rings = []
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * (0.5 - 0.5 * math.cos(math.pi * i / steps))   # denser at the ends
        _, w, t, zc, dip, yo = _interp(stations, x)
        w = max(w, 0.0008)
        ring = []
        for k in range(n_sec):
            a = 2 * math.pi * k / n_sec
            c, s = math.cos(a), math.sin(a)
            y = (w / 2) * math.copysign(abs(c) ** p, c)
            z = (t / 2) * math.copysign(abs(s) ** p, s)
            q = y / (w / 2) if w > 1e-6 else 0.0
            ring.append((x, y + yo, z + zc - dip * (1 - q * q)))
        rings.append(ring)
    return S.loft_bm(rings)


def reflector(elev_deg=45, azim_deg=35, dist=1.4, size=1.2, power=60.0, name="Reflector"):
    """Soft area light placed where flat polished faces seen from the studio camera (elev/azim as in
    studio.frame_camera) reflect, so flat-lay steel mirrors a bright card instead of the dark world.
    Hidden from the camera; lights the scene only a little."""
    import studio
    a, e = math.radians(azim_deg), math.radians(elev_deg)
    d = Vector((-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    ob = studio.area_light(name, tuple(d * dist), (0, 0, 0), size, power)
    ob.visible_camera = False
    return ob
