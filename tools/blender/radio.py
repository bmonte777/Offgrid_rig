"""Shared parts for radios, antennas and connectivity hero models (Task 12 batch B04).

Curly microphone cords, knurled knobs, SMA connectors, speaker-grille hole grids and tapered
whips. Built on shapes.py; objects go in the "Product" collection.

    import radio as R; importlib.reload(R)
"""
import bmesh, math
from mathutils import Vector, Matrix
import shapes as S


def _orient(bm, axis, center):
    """Move a bmesh built along Z at the origin onto `axis` at `center` (as shapes.cyl_bm)."""
    for v in bm.verts:
        x, y, z = v.co
        if axis == "X":
            x, y, z = z, x, y
        elif axis == "Y":
            x, y, z = x, z, y
        v.co = Vector((x + center[0], y + center[1], z + center[2]))
    if axis == "Y":
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    return bm


def knurl_bm(r, depth, center, axis="Z", flutes=36, d=0.0004):
    """Cylinder with fine axial flutes (knurled knob or coupling ring)."""
    bm = bmesh.new()
    n = flutes * 2
    rings = []
    for z in (-depth / 2, depth / 2):
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            rr = r if i % 2 == 0 else r - d
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
        rings.append(ring)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[1])
    return _orient(bm, axis, center)


def knob(prefix, x, y, z, r, depth, M, axis="Y", cap=True):
    """Rubber knurled knob with a smooth satin cap; opens toward -axis (front)."""
    k = S.obj(f"{prefix}_Knurl", knurl_bm(r, depth, (x, y, z), axis, flutes=30, d=r * 0.05), M["rubber"])
    S.soften(k, 0.0005, 2, 50)
    out = [k]
    if cap:
        off = {"Y": (0, -depth / 2 - 0.0004, 0), "Z": (0, 0, depth / 2 + 0.0004), "X": (depth / 2 + 0.0004, 0, 0)}[axis]
        c = S.obj(f"{prefix}_Cap", S.cyl_bm(r * 0.82, 0.0012, (x + off[0], y + off[1], z + off[2]), axis, 48), M["cap"])
        S.soften(c, 0.0004, 2, 35)
        out.append(c)
    return out


def bezier(p0, p1, p2, p3, t):
    u = 1 - t
    return p0 * u ** 3 + p1 * 3 * u * u * t + p2 * 3 * u * t * t + p3 * t ** 3


def coil_cord(name, ctrl, turns, R, r, mat, lead=0.03):
    """Curly cord along the cubic Bezier `ctrl` (4 points); straight leads of `lead` m at each end."""
    P = [Vector(p) for p in ctrl]
    N = max(64, int(turns * 20))
    back = [bezier(*P, i / N) for i in range(N + 1)]
    length = sum((back[i + 1] - back[i]).length for i in range(N))
    up = Vector((0, 0, 1))
    pts, s = [], 0.0
    t0 = (back[1] - back[0]).normalized()
    n = t0.cross(up)
    if n.length < 1e-4:
        n = t0.cross(Vector((1, 0, 0)))
    n.normalize()
    for i in range(N + 1):
        if i:
            s += (back[i] - back[i - 1]).length
        t = (back[min(i + 1, N)] - back[max(i - 1, 0)]).normalized()
        n = (n - t * n.dot(t)).normalized()          # parallel transport
        b = t.cross(n)
        f = s / length
        amp = 0.0 if (s < lead or length - s < lead) else 1.0
        if 0 < s - lead < 0.01:
            amp = (s - lead) / 0.01
        if 0 < length - s - lead < 0.01:
            amp = (length - s - lead) / 0.01
        a = 2 * math.pi * turns * f
        p = back[i] + (n * math.cos(a) + b * math.sin(a)) * R * amp
        pts.append(tuple(p))
    return S.tube(name, pts, r, mat, smooth_pts=False, bevel_res=4)


def grille(prefix, cu, cv, level, w, h, pitch, hole_r, mat, round_=False, axis="Y"):
    """Staggered grid of small dark holes in a w x h box (or ellipse when round_).
    axis "Y": on a front face at y = level, grid centre (x, z) = (cu, cv).
    axis "Z": on a top face at z = level, grid centre (x, y) = (cu, cv)."""
    bm = bmesh.new()
    rot = Matrix.Rotation(math.radians(90), 4, "X") if axis == "Y" else Matrix.Identity(4)
    rows = int(h / pitch)
    for j in range(rows + 1):
        v = cv - h / 2 + j * pitch
        off = pitch / 2 if j % 2 else 0
        for i in range(int(w / pitch) + 1):
            u = cu - w / 2 + i * pitch + off
            if u > cu + w / 2:
                continue
            if round_ and ((u - cu) / (w / 2)) ** 2 + ((v - cv) / (h / 2)) ** 2 > 1:
                continue
            loc = (u, level, v) if axis == "Y" else (u, v, level)
            bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=hole_r, radius2=hole_r, depth=0.0004,
                                  matrix=Matrix.Translation(loc) @ rot)
    return S.obj(f"{prefix}_Grille", bm, mat, smooth=False)


def sma_jack(prefix, x, y, z, M, out=1):
    """Panel SMA / RP-SMA jack sticking out along +Y (out=1) or -Y (out=-1) from a face at y."""
    sgn = out
    parts = [S.obj(f"{prefix}_Nut", S.hex_bm(0.0048, 0.0022, (x, y + sgn * 0.0011, z), "Y"), M["gold"])]
    barrel = S.obj(f"{prefix}_Barrel", S.cyl_bm(0.0031, 0.0085, (x, y + sgn * 0.0055, z), "Y", 32), M["thread"])
    S.cut(barrel, S.cyl_bm(0.0021, 0.004, (x, y + sgn * 0.0095, z), "Y", 24), f"{prefix}_Bore_cut")
    parts.append(barrel)
    parts.append(S.obj(f"{prefix}_Ins", S.cyl_bm(0.0021, 0.0008, (x, y + sgn * 0.0080, z), "Y", 24), M["ptfe"]))
    parts.append(S.obj(f"{prefix}_Pin", S.cyl_bm(0.00045, 0.0016, (x, y + sgn * 0.0086, z), "Y", 12), M["gold"]))
    return parts


def sma_plug(prefix, p, d, M, length=0.017):
    """Cable-end SMA plug at point p pointing along unit vector d (knurled nut + hex + boot)."""
    p, d = Vector(p), Vector(d).normalized()
    parts = []
    specs = [(0.0040, 0.0060, "gold", "knurl"), (0.0042, 0.0040, "gold", "hex"), (0.0032, 0.0070, "boot", "cyl")]
    s = 0.0
    for k, (r, ln, mk, kind) in enumerate(specs):
        c = p - d * (s + ln / 2)
        if kind == "knurl":
            bm = knurl_bm(r, ln, (0, 0, 0), "Z", 24, 0.0003)
        elif kind == "hex":
            bm = S.hex_bm(r, ln, (0, 0, 0))
        else:
            bm = S.cyl_bm(r, ln, (0, 0, 0), "Z", 24, r2=r * 0.75)
        o = S.obj(f"{prefix}_{k}", bm, M[mk])
        o.location = c
        o.rotation_euler = (-d).to_track_quat("Z", "Y").to_euler()
        S.soften(o, 0.0003, 1, 40)
        parts.append(o)
        s += ln
    return parts


def whip(name, z0, z1, r0, r1, mat, x=0.0, y=0.0, segs=24):
    """Tapered round whip along Z from z0 to z1 (radius r0 at the bottom, r1 at the top)."""
    return S.obj(name, S.cyl_bm(r0, z1 - z0, (x, y, (z0 + z1) / 2), "Z", segs, r2=r1), mat)


def coax(name, pts, mat, r=0.0026):
    return S.tube(name, pts, r, mat)
