"""Boxes, cans and cylinders for catalogue hero renders (added in Task 12 batch B16).

Materials: mill-finish sheet aluminium (`sheet_alu`) and painted pressed steel with an orange-peel coat and
optional worn spots (`painted_steel`). Transport boxes: moulded shells lofted from rounded-rectangle
stations for draft, lips and steps (`taper_box_bm`, `rrect_path`), pressed beads (`bead_ring`), domed rivets,
steel lever latches and folding spring handles (`lever_latch`, `fold_handle`) and moulded clip latches
(`plastic_latch`). Gas cylinders: shells with elliptical heads (`bottle_body_bm`), thin foot rings and
collars with rolled edges (`ring_wall_bm`) and ribbed valve handwheels (`handwheel`). Slabs and cans:
`rounded_slab_bm` (a convex outline extruded with properly rounded face edges, a loft of inset outlines
so short fillet edges never clamp a bevel; `inset_poly`, `fillet_outline`), raised X panels for pressed
faces (`x_panels`) and a complete NATO-pattern jerrycan (`jerrycan`). Import like the other helpers:

    import boxes as BX; importlib.reload(BX)
    m = BX.sheet_alu("Box_Alu", "#c9cbcd", 0.30, "X")

Units are metres; the product sits on the floor at the origin, front face toward -Y. Objects go in the
"Product" collection through shapes.obj.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix
import shapes as S
import materials as MAT


# ---------------------------------------------------------------- materials

def sheet_alu(name, hexcol="#c9cbcd", rough=0.30, axis="X", streak=0.10):
    """Mill-finish / lightly brushed aluminium sheet: metal with rolling streaks along `axis`, blotchy
    roughness so big flat panels do not read as a CG mirror, and a very fine grain bump."""
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    b.inputs["Metallic"].default_value = 1.0
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = {"X": (2, 160, 160), "Y": (160, 2, 160), "Z": (160, 160, 2)}[axis]
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    st = n.new("ShaderNodeTexNoise")
    st.inputs["Scale"].default_value = 3.0
    st.inputs["Detail"].default_value = 8
    l.new(mp.outputs["Vector"], st.inputs["Vector"])
    big = n.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value = 6.0
    big.inputs["Detail"].default_value = 4
    l.new(tc.outputs["Object"], big.inputs["Vector"])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    mix.inputs["Factor"].default_value = 0.5
    l.new(st.outputs["Fac"], mix.inputs["A"])
    l.new(big.outputs["Fac"], mix.inputs["B"])
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = rough - streak
    mr.inputs["To Max"].default_value = rough + streak
    l.new(mix.outputs["Result"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], b.inputs["Roughness"])
    fine = n.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 2500
    l.new(tc.outputs["Object"], fine.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.03
    bump.inputs["Distance"].default_value = 0.0002
    l.new(fine.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def painted_steel(name, hexcol, rough=0.38, coat=0.35, peel=0.10, wear=0.0):
    """Painted (stove-enamel or wet-paint) pressed steel: orange-peel bump, a clear-ish gloss coat and
    optional small worn spots where bare grey steel shows through (wear 0..1)."""
    m, n, l, b = MAT.principled(name)
    tc = MAT._noise_bump(n, l, b, 380, peel, 0.0006, detail=3)
    MAT._rough_var(n, l, b, tc, rough, 0.06, scale=12)
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.2
    if wear > 0:
        nz = n.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 55
        nz.inputs["Detail"].default_value = 10
        l.new(tc.outputs["Object"], nz.inputs["Vector"])
        ramp = n.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.70 - 0.08 * wear
        ramp.color_ramp.elements[1].position = 0.715 - 0.08 * wear
        ramp.color_ramp.elements[0].color = MAT._col(hexcol)
        ramp.color_ramp.elements[1].color = MAT._col("#5a5c5e")
        l.new(nz.outputs["Fac"], ramp.inputs["Fac"])
        l.new(ramp.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = MAT._col(hexcol)
    return m


# ---------------------------------------------------------------- box hardware

def rrect_path(w, d, r, z, n_arc=10, grow=0.0):
    """Closed rounded-rectangle loop of (x, y, z) points (grow pushes it outward)."""
    hx, hy, rr = w / 2 + grow, d / 2 + grow, r + grow
    pts = []
    for cx, cy, a0 in ((hx - rr, hy - rr, 0), (-hx + rr, hy - rr, 90), (-hx + rr, -hy + rr, 180),
                       (hx - rr, -hy + rr, 270)):
        for i in range(n_arc + 1):
            a = math.radians(a0 + 90 * i / n_arc)
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a), z))
    return pts


def bead_ring(name, w, d, r, z, rad, mat):
    """Pressed bead running round a rounded-rectangle box wall at height z (half proud of the wall)."""
    pts = rrect_path(w, d, r, z, 10, -rad * 0.35)
    pts.append(pts[0])
    return S.tube(name, pts, rad, mat, smooth_pts=False, res=2, bevel_res=4)


def rivet(name, loc, normal, r, mat, h=None):
    """Domed rivet head on a face; normal is one of '-Y', '+Y', '+X', '-X', '+Z'."""
    h = h or r * 0.55
    prof = [(0, 0), (r, 0)] + [(r * math.cos(math.pi / 2 * i / 6), h * math.sin(math.pi / 2 * i / 6)) for i in range(1, 7)]
    ob = S.obj(name, S.lathe_bm(prof, (0, 0, 0), 20), mat)
    rot = {"-Y": (math.radians(90), 0, 0), "+Y": (math.radians(-90), 0, 0), "+X": (0, math.radians(90), 0),
           "-X": (0, math.radians(-90), 0), "+Z": (0, 0, 0)}[normal]
    ob.rotation_euler = rot
    ob.location = loc
    return ob


def lever_latch(prefix, x, yf, zj, M_steel, M_dark, w=0.050):
    """Over-centre lever latch on a front face at y = yf (outward -Y), joint line at height zj: riveted
    base plate on the body, a pressed lever with a rolled top, and a hooked keeper on the lid skirt."""
    parts = []
    bp = S.obj(f"{prefix}_Base", S.rbox((w + 0.012, 0.0025, 0.050), (x, yf - 0.00125, zj - 0.040), 0.006, 1, 6),
               M_steel)
    S.soften(bp, 0.0008, 2, 30)
    parts.append(bp)
    lv = S.obj(f"{prefix}_Lever", S.rbox((w, 0.006, 0.068), (0, 0, -0.034), 0.010, 1, 8), M_steel)
    S.soften(lv, 0.0018, 3, 30)
    roll = S.obj(f"{prefix}_Roll", S.cyl_bm(0.0045, w - 0.004, (0, 0.0005, -0.002), "X", 24), M_steel)
    press = S.obj(f"{prefix}_Press", S.rbox((w - 0.016, 0.0012, 0.020), (0, -0.0034, -0.050), 0.004, 1, 6), M_steel)
    S.soften(press, 0.0005, 2, 30)
    g = S.group(f"{prefix}_LvG", [lv, roll, press], (x, yf - 0.0060, zj + 0.012), (math.radians(4), 0, 0))
    parts.append(g)
    kp = S.obj(f"{prefix}_Keeper", S.rbox((w - 0.006, 0.0035, 0.020), (x, yf - 0.0055, zj + 0.026), 0.004, 1, 6),
               M_steel)
    S.soften(kp, 0.0008, 2, 30)
    parts.append(kp)
    for sx in (-1, 1):
        for z in (zj - 0.058, zj - 0.024):
            parts.append(rivet(f"{prefix}_Rv{sx}{z:.3f}", (x + sx * (w / 2 + 0.0015), yf - 0.0025, z), "-Y", 0.0028,
                               M_steel))
        parts.append(rivet(f"{prefix}_RvK{sx}", (x + sx * (w / 2 - 0.008), yf - 0.0072, zj + 0.022), "-Y", 0.0022,
                           M_steel))
    return parts


def fold_handle(prefix, xf, yc, zp, side, span, M_steel, M_grip, M_dark, drop=0.055, wire_r=0.0035,
                grip_r=0.0115):
    """Folding spring handle on an end wall at x = xf (outward +X for side=1, -X for side=-1), hanging
    down flat from two riveted pivot brackets at height zp, with a moulded grip along Y."""
    parts = []
    ox = side * 0.010
    for sy in (-1, 1):
        y = yc + sy * span / 2
        br = S.obj(f"{prefix}_Br{sy}", S.rbox((0.003, 0.024, 0.036), (xf + side * 0.0015, y, zp + 0.004), 0.005, 0, 6),
                   M_steel)
        S.soften(br, 0.0006, 2, 30)
        lug = S.obj(f"{prefix}_Lug{sy}", S.rbox((0.012, 0.010, 0.016), (xf + side * 0.007, y, zp), 0.003, 1, 4), M_steel)
        S.soften(lug, 0.0008, 2, 30)
        parts += [br, lug]
        for z in (zp + 0.015, zp - 0.008):
            parts.append(rivet(f"{prefix}_Rv{sy}{z:.3f}", (xf + side * 0.003, y + sy * 0.006, z),
                               "+X" if side > 0 else "-X", 0.0022, M_steel))
    yb = span / 2 - 0.004
    pts = [(xf + ox, yc - yb, zp), (xf + ox + side * 0.004, yc - yb + 0.002, zp - drop + 0.012),
           (xf + ox + side * 0.006, yc - yb + 0.010, zp - drop), (xf + ox + side * 0.006, yc + yb - 0.010, zp - drop),
           (xf + ox + side * 0.004, yc + yb - 0.002, zp - drop + 0.012), (xf + ox, yc + yb, zp)]
    parts.append(S.tube(f"{prefix}_Wire", pts, wire_r, M_steel, smooth_pts=True, res=10))
    gl = span - 0.040
    grip = S.obj(f"{prefix}_Grip", S.lathe_bm([(0, -gl / 2), (grip_r * 0.8, -gl / 2), (grip_r, -gl / 2 + 0.006),
                                                (grip_r, gl / 2 - 0.006), (grip_r * 0.8, gl / 2), (0, gl / 2)],
                                               (0, 0, 0), 32), M_grip)
    grip.rotation_euler = (math.radians(90), 0, 0)
    grip.location = (xf + ox + side * 0.0075, yc, zp - drop)
    parts.append(grip)
    for k in range(-4, 5):        # finger ribs
        rb = S.obj(f"{prefix}_GR{k}", S.cyl_bm(grip_r + 0.0006, 0.0025, (0, 0, 0), "Y", 32), M_grip)
        rb.location = (xf + ox + side * 0.0075, yc + k * gl / 11, zp - drop)
        parts.append(rb)
    return parts


def taper_box_bm(stations, r, n_arc=8):
    """Moulded box shell as a loft of rounded rectangles: stations = [(z, w, d), ...] bottom to top, with
    corner radius r (or a per-station radius as a 4th value). Draft, lips and steps come from the stations."""
    rings = []
    for st in stations:
        z, w, d = st[:3]
        rr = st[3] if len(st) > 3 else r
        rings.append(rrect_path(w, d, rr, z, n_arc))
    return S.loft_bm(rings)


def plastic_latch(prefix, loc, normal, M, w=0.042, h=0.060, t=0.008):
    """Moulded over-centre clip latch on a wall: a hinge knuckle low down and a curved clip plate that
    hooks over the lid lip. loc = hinge point on the wall, normal = '-Y', '+Y', '+X' or '-X'."""
    parts = []
    plate = S.obj(f"{prefix}_Plate", S.rbox((w, t, h), (0, -t / 2 - 0.002, h / 2), 0.007, 1, 6), M)
    S.soften(plate, 0.0015, 3, 30)
    knuck = S.obj(f"{prefix}_Knuckle", S.cyl_bm(0.0055, w + 0.010, (0, -0.0045, 0.0), "X", 24), M)
    hook = S.obj(f"{prefix}_Hook", S.rbox((w - 0.004, t + 0.004, 0.009), (0, -t / 2, h - 0.002), 0.003, 0, 4), M)
    S.soften(hook, 0.001, 2, 30)
    grip = S.obj(f"{prefix}_Ridge", S.rbox((w - 0.012, 0.0025, 0.004), (0, -t - 0.003, h * 0.62), 0.0012, 0, 3), M)
    parts += [plate, knuck, hook, grip]
    rz = {"-Y": 0, "+Y": math.pi, "+X": math.pi / 2, "-X": -math.pi / 2}[normal]
    return S.group(prefix, parts, loc, (0, 0, rz))


# ---------------------------------------------------------------- gas cylinders

def bottle_body_bm(r, z0, zs, zn, rn, dome=0.36, neck_h=0.012, segs=96):
    """Gas-cylinder shell as a solid of revolution: an elliptical bottom head of depth dome*r from z0,
    a straight wall up to zs, an elliptical top head closing to the neck radius rn at zn, then the neck."""
    prof = [(0.0, z0)]
    dh = dome * r
    for i in range(1, 13):
        t = math.pi / 2 * i / 12
        prof.append((r * math.sin(t), z0 + dh * (1 - math.cos(t))))
    prof.append((r, zs))
    for i in range(1, 13):
        t = math.pi / 2 * i / 12
        prof.append((rn + (r - rn) * math.cos(t), zs + (zn - zs) * math.sin(t)))
    prof += [(rn, zn + neck_h), (0.0, zn + neck_h)]
    return S.lathe_bm(prof, (0, 0, 0), segs)


def ring_wall_bm(r, z0, z1, t, roll=0.0, segs=96):
    """Thin cylindrical ring (foot ring, valve collar) of outer radius r between z0 and z1, wall t, with
    an optional rolled (bead) top edge of radius roll."""
    prof = [(r - t, z0), (r, z0), (r, z1 - roll)]
    if roll:
        cx = r - t / 2
        for i in range(9):
            a = math.pi * i / 8
            prof.append((cx + roll * math.cos(a), z1 - roll + roll * math.sin(a)))
        prof.append((r - t, z1 - roll))
    else:
        prof.append((r - t, z1))
    return S.lathe_bm(prof, (0, 0, 0), segs, caps=False)


def handwheel(name, r, h, loc, M, ribs=18):
    """Valve handwheel: a ribbed moulded knob."""
    parts = [S.obj(f"{name}_Hub", S.lathe_bm([(0, 0), (r, 0), (r, h * 0.8), (r * 0.9, h), (0, h)], (0, 0, 0), 64), M)]
    S.sharpen(parts[0], 40)
    for k in range(ribs):
        a = 2 * math.pi * k / ribs
        rb = S.obj(f"{name}_R{k}", S.rbox((r * 0.12, r * 0.16, h * 0.8), (0, 0, h * 0.4), r * 0.05, 2, 3), M)
        rb.location = (r * math.cos(a), r * math.sin(a), 0)
        rb.rotation_euler = (0, 0, a)
        parts.append(rb)
    return S.group(name, parts, loc)


# ---------------------------------------------------------------- jerrycans

def fillet_outline(pts, r, n=6):
    """Round every corner of a closed 2D polygon with an arc of radius r (or a list of radii)."""
    out = []
    k = len(pts)
    rs = r if isinstance(r, (list, tuple)) else [r] * k
    for i in range(k):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % k])
        a, b = (p0 - p1).normalized(), (p2 - p1).normalized()
        ang = math.acos(max(-1.0, min(1.0, a.dot(b))))
        ri = rs[i]
        if ri <= 0 or ang > math.pi - 1e-3:
            out.append(tuple(p1))
            continue
        t = ri / math.tan(ang / 2)
        t = min(t, (p0 - p1).length * 0.49, (p2 - p1).length * 0.49)
        ri = t * math.tan(ang / 2)
        s, e = p1 + a * t, p1 + b * t
        bis = (a + b).normalized()
        c = p1 + bis * (ri / math.sin(ang / 2))
        v0, v1 = s - c, e - c
        a0, a1 = math.atan2(v0.y, v0.x), math.atan2(v1.y, v1.x)
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        for j in range(n + 1):
            aa = a0 + da * j / n
            out.append((c.x + ri * math.cos(aa), c.y + ri * math.sin(aa)))
    return out


def inset_poly(pts, d):
    """Offset a convex counter-clockwise 2D polygon inward by d (edges moved in, corners re-intersected)."""
    k = len(pts)
    lines = []
    for i in range(k):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % k])
        t = (b - a).normalized()
        nrm = Vector((-t.y, t.x))           # inward normal for a CCW polygon
        lines.append((a + nrm * d, t))
    out = []
    for i in range(k):
        (p1, t1), (p2, t2) = lines[i - 1], lines[i]
        den = t1.x * t2.y - t1.y * t2.x
        u = ((p2.x - p1.x) * t2.y - (p2.y - p1.y) * t2.x) / den
        q = p1 + t1 * u
        out.append((q.x, q.y))
    return out


def rounded_slab_bm(outline, radii, depth, rr, n=6, n_fil=8):
    """Slab from a convex CCW outline in XZ (x, z), `depth` thick along Y and centred on y = 0, with all
    its face edges rounded by radius rr (a loft of inset, re-filleted outlines; no bevel clamping)."""
    rings = []
    steps = [(-1, math.pi / 2 * (n - i) / n) for i in range(n + 1)] + [(1, math.pi / 2 * i / n) for i in range(n + 1)]
    for side, t in steps:
        ins = rr * (1 - math.cos(t))
        y = side * (depth / 2 - rr + rr * math.sin(t))
        poly = inset_poly(outline, ins) if ins > 1e-7 else list(outline)
        rs = [max(r - ins, 0.002) for r in radii]
        rings.append([(x, y, z) for x, z in fillet_outline(poly, rs, n_fil)])
    return S.loft_bm(rings)


def _inset_tri(tri, d):
    (ax, ay), (bx, by), (cx, cy) = tri
    la = math.hypot(bx - cx, by - cy)
    lb = math.hypot(ax - cx, ay - cy)
    lc = math.hypot(ax - bx, ay - by)
    p = la + lb + lc
    ix, iy = (la * ax + lb * bx + lc * cx) / p, (la * ay + lb * by + lc * cy) / p
    area = abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay)) / 2
    rin = 2 * area / p
    f = max(0.05, 1 - d / rin)
    return [(ix + (x - ix) * f, iy + (y - iy) * f) for x, y in tri]


def x_panels(prefix, x0, x1, z0, z1, y_face, side, mat, channel=0.020, raise_=0.0045, r=0.012):
    """Four raised triangular panels on a flat face (plane y = y_face, outward side = -1 for -Y, +1 for +Y)
    so the X and the border between them read as pressed-in channels (NATO jerrycan faces)."""
    xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
    tris = [[(x0, z0), (x1, z0), (xc, zc)], [(x1, z0), (x1, z1), (xc, zc)], [(x1, z1), (x0, z1), (xc, zc)],
            [(x0, z1), (x0, z0), (xc, zc)]]
    out = []
    for k, t in enumerate(tris):
        pts = fillet_outline(_inset_tri(t, channel / 2), r, 6)
        ob = S.obj(f"{prefix}_X{k}", S.profile_bm(pts, raise_ * 2, y_face, "XZ"), mat)
        S.soften(ob, raise_ * 0.8, 3, 30)
        out.append(ob)
    return out


def jerrycan(prefix, M, W=0.345, D=0.165, H=0.465, chamfer=0.075, handles=(-0.060, 0.025, 0.110)):
    """NATO-pattern 20 L jerrycan standing on the floor, big faces toward -Y/+Y, spout on the top-left
    (-X) chamfer: two pressed halves (body with a welded seam flange round the edge), raised X panels on
    both faces, three tubular carry handles across the top and a bayonet spout cap with its lever and
    locking pin. M needs 'body', 'cap' and 'steel'. Returns the list of parts (built in place)."""
    zt = H - 0.034
    dz = D - 0.010
    outline = [(-W / 2, 0.0), (W / 2, 0.0), (W / 2, zt), (-W / 2 + chamfer, zt), (-W / 2, zt - chamfer)]
    radii = [0.026, 0.026, 0.030, 0.026, 0.026]
    parts = []
    body = S.obj(f"{prefix}_Body", rounded_slab_bm(outline, radii, dz, 0.018, 7, 8), M["body"])
    parts.append(body)
    seam = [(x, 0.0, z) for x, z in fillet_outline(outline, radii, 8)]
    seam.append(seam[0])
    parts.append(S.tube(f"{prefix}_Seam", seam, 0.0042, M["body"], smooth_pts=False, res=2, bevel_res=3))
    m = 0.030
    for side in (-1, 1):
        parts += x_panels(f"{prefix}_F{side}", -W / 2 + m, W / 2 - m, m, zt - 0.060, side * dz / 2, side, M["body"])
    # carry handles: U tubes across the thickness
    for i, x in enumerate(handles):
        pts = [(x, -0.042, zt - 0.010), (x, -0.040, H - 0.012), (x, -0.028, H - 0.007), (x, 0.028, H - 0.007),
               (x, 0.040, H - 0.012), (x, 0.042, zt - 0.010)]
        parts.append(S.tube(f"{prefix}_H{i}", pts, 0.0085, M["body"], res=12, bevel_res=5))
    # spout on the chamfer, pointing up and out to -X
    px, pz = -W / 2 + chamfer / 2 + 0.004, zt - chamfer / 2 + 0.004
    neck = S.obj(f"{prefix}_Neck", S.lathe_bm([(0, -0.010), (0.027, -0.010), (0.027, 0.010), (0.030, 0.012),
                                               (0.030, 0.016), (0, 0.016)], (0, 0, 0), 48), M["body"])
    cap = S.obj(f"{prefix}_Cap", S.lathe_bm([(0, 0.0), (0.035, 0.0), (0.036, 0.004), (0.036, 0.016), (0.033, 0.020),
                                             (0, 0.021)], (0, 0, 0.016), 48), M["cap"])
    S.sharpen(neck, 40)
    S.sharpen(cap, 40)
    lugs = []
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        lg = S.obj(f"{prefix}_Lug{k}", S.rbox((0.008, 0.006, 0.010), (0.037 * math.cos(a), 0.037 * math.sin(a), 0.024),
                                              0.002, 2, 3), M["cap"])
        lg.rotation_euler = (0, 0, a)
        lugs.append(lg)
    lever = S.obj(f"{prefix}_Lever", S.rbox((0.056, 0.020, 0.006), (0.020, 0, 0.0395), 0.005, 2, 4), M["cap"])
    S.soften(lever, 0.0015, 2, 30)
    hinge = S.obj(f"{prefix}_Hinge", S.cyl_bm(0.006, 0.026, (0.004, 0, 0.034), "Y", 20), M["cap"])
    pin = S.obj(f"{prefix}_Pin", S.cyl_bm(0.0025, 0.030, (0.046, 0, 0.036), "Y", 12), M["steel"])
    g = S.group(f"{prefix}_Spout", [neck, cap, lever, hinge, pin] + lugs, (px, 0, pz), (0, math.radians(-45), 0))
    parts.append(g)
    return parts
