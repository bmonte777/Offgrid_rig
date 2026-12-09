"""Packable soft goods for hero renders: fold-flat sinks, water pouches, netting (added in Task 12 batch B14).

Builds on softgoods.py (fabric scans, webbing) and sleepbag.py. What is here:
- `kitchen_sink`: a collapsible fabric basin standing open (tapered fabric wall on a flat base, a
  spring-wire rim in a binding, gathers under the rim, optional water at a fill height with the wall
  bulging below the waterline) and `sink_coil`, the same basin twisted into its packed coil.
- `pouch`: a welded water bladder lying full (lens-shaped section, flat contact patch underneath, a
  flat seam flange round the edge) from a rounded-rectangle outline; `rrect_sdf` for its distance field.
- `torus_bm`: oval-section ring (rims, bindings, hems).
- `netting`: see-through insect mesh (alpha-masked thread grid; UVs in metres or object coords).
- `water_mat`: clear water with a faint tint and tiny ripples.

Units are metres; objects go in the "Product" collection through shapes.obj.
"""
import bpy, bmesh, math, random
from mathutils import Vector
import shapes as S
import materials as MAT
import soft as SF


def _ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- materials

def netting(name, hexcol="#141516", cell=0.0016, thread=0.22, coord="UV", sheen=0.2, rough=0.7):
    """Insect mesh: a square thread grid every `cell` m, threads `thread` of the cell wide, holes
    transparent. coord 'UV' (metres) or 'Object'."""
    m, n, l, b = MAT.principled(name)
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["UV" if coord == "UV" else "Object"], sep.inputs["Vector"])
    outs = []
    for ax in ("X", "Y"):
        mul = n.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 1.0 / cell
        l.new(sep.outputs[ax], mul.inputs[0])
        fr = n.new("ShaderNodeMath"); fr.operation = "FRACT"
        l.new(mul.outputs[0], fr.inputs[0])
        d = n.new("ShaderNodeMath"); d.operation = "SUBTRACT"; d.inputs[1].default_value = 0.5
        l.new(fr.outputs[0], d.inputs[0])
        a = n.new("ShaderNodeMath"); a.operation = "ABSOLUTE"
        l.new(d.outputs[0], a.inputs[0])
        st = n.new("ShaderNodeMath"); st.operation = "GREATER_THAN"; st.inputs[1].default_value = 0.5 - thread / 2
        l.new(a.outputs[0], st.inputs[0])
        outs.append(st.outputs[0])
    mx = n.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    l.new(outs[0], mx.inputs[0]); l.new(outs[1], mx.inputs[1])
    l.new(mx.outputs[0], b.inputs["Alpha"])
    b.inputs["Base Color"].default_value = MAT.srgb(hexcol)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.25
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Tint"].default_value = MAT.srgb(hexcol)
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    return m


def water_mat(name="Water", tint="#e4efee", ripple=0.25):
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT.srgb(tint)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Roughness"].default_value = 0.03
    tc = n.new("ShaderNodeTexCoord")
    no = n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 9.0; no.inputs["Detail"].default_value = 2.0
    l.new(tc.outputs["Object"], no.inputs["Vector"])
    bu = n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = ripple; bu.inputs["Distance"].default_value = 0.002
    l.new(no.outputs["Fac"], bu.inputs["Height"])
    l.new(bu.outputs["Normal"], b.inputs["Normal"])
    return m


# ---------------------------------------------------------------- shapes

def torus_bm(R, a, b, z=0.0, segs=96, ring=12, wobble=None):
    """Ring of radius R about Z at height z with an oval section: a (radial half-size) x b (vertical).
    wobble(theta) -> (dR, dz) lets the ring sag or ovalise."""
    bm = bmesh.new()
    rows = []
    for i in range(segs):
        th = 2 * math.pi * i / segs
        dR, dz = wobble(th) if wobble else (0.0, 0.0)
        row = []
        for j in range(ring):
            ph = 2 * math.pi * j / ring
            r = R + dR + a * math.cos(ph)
            row.append(bm.verts.new((r * math.cos(th), r * math.sin(th), z + dz + b * math.sin(ph))))
        rows.append(row)
    for i in range(segs):
        for j in range(ring):
            bm.faces.new((rows[i][j], rows[(i + 1) % segs][j], rows[(i + 1) % segs][(j + 1) % ring],
                          rows[i][(j + 1) % ring]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def kitchen_sink(prefix, D, Db, H, M, fill=None, seed=3, gathers=26, segs=160, handles=2, rim_a=0.006):
    """Collapsible fabric basin standing open: top (rim) diameter D, base diameter Db, height H.
    M: shell (fabric, box-projected or UV), rim (binding), web (handle loops); optional 'water'.
    fill: water height (m) or None (empty; the wall slumps a little and creases more).
    Returns the list of objects (origin at the base centre)."""
    rnd = random.Random(seed)
    R, Rb = D / 2, Db / 2
    ph = [rnd.uniform(0, 6.3) for _ in range(6)]
    full = fill is not None
    # profile (r, z): base centre -> base edge round -> wall -> rim
    prof = []
    nb = 14
    for i in range(nb):
        prof.append((Rb * 0.92 * i / nb, 0.0))
    for i in range(7):
        a = math.pi / 2 * i / 6
        rc = 0.018
        prof.append((Rb * 0.92 + rc * math.sin(a), rc * (1 - math.cos(a))))
    nw = 46
    z0 = prof[-1][1]
    r0 = prof[-1][0]
    for i in range(1, nw + 1):
        t = i / nw
        z = z0 + (H - z0) * t
        r = r0 + (R - r0) * (t ** 0.9)
        if full:
            # hoop tension below the waterline bulges the wall out
            r += 0.007 * math.sin(math.pi * min(1.0, z / max(fill, 1e-3))) * _ss(fill + 0.03, fill - 0.01, z)
        else:
            r -= 0.018 * math.sin(math.pi * t) ** 1.5
        prof.append((r, z))
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        row = []
        for k in range(segs):
            th = 2 * math.pi * k / segs
            t = z / H
            # gathers under the rim binding and slow waviness of the soft wall
            g = (math.sin(gathers * th + ph[0] + 0.6 * math.sin(3 * th + ph[1])) * 0.5 + 0.5) ** 2
            dr = -0.006 * g * _ss(0.55, 1.0, t)
            dr += (0.004 if full else 0.010) * math.sin(5 * th + ph[2]) * math.sin(math.pi * t) * \
                (_ss(fill / H, 1.0, t) if full else 1.0)
            dr += 0.003 * math.sin(9 * th + ph[3] + 4 * t) * math.sin(math.pi * t)
            # a few diagonal creases running down from the rim (fabric twisted by the wire)
            for c in range(3):
                ac = ph[4] + c * 2.1 + 0.5 * math.sin(c * 7.0)
                dth = math.atan2(math.sin(th - ac - 0.9 * (1 - t)), math.cos(th - ac - 0.9 * (1 - t)))
                dr -= 0.0035 * math.exp(-(dth / 0.05) ** 2) * _ss(0.2, 0.9, t) * (0.5 if full else 1.0)
            rr = max(0.0, r + dr * (1.0 if r > Rb * 0.5 else 0.0))
            row.append(bm.verts.new((rr * math.cos(th), rr * math.sin(th), z)))
        rings.append(row)
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            kk = (k + 1) % segs
            bm.faces.new((a[k], b[k], b[kk], a[kk]))
    bmesh.ops.remove_doubles(bm, verts=rings[0], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    shell = S.obj(f"{prefix}_Wall", bm, M["shell"])
    so = shell.modifiers.new("Thick", "SOLIDIFY"); so.thickness = 0.0012; so.offset = 0.0
    SF.wrinkle(shell, 0.0022, 0.035, seed)
    objs = [shell]
    rim = S.obj(f"{prefix}_Rim", torus_bm(R - 0.001, rim_a, rim_a * 0.85, H, segs=128, ring=14), M["rim"])
    SF.wrinkle(rim, 0.0006, 0.02, seed + 1)
    objs.append(rim)
    for h in range(handles):
        th = math.radians(20) + 2 * math.pi * h / handles
        c, s = math.cos(th), math.sin(th)
        tx, ty = -s, c
        pts = []
        for i in range(25):
            a = 2 * math.pi * i / 24
            rad = R + 0.008 + 0.007 * math.sin(a)
            pts.append((rad * c, rad * s, H - 0.001 - 0.032 * (1 - math.cos(a)) / 2))
        import softgoods as SG
        objs.append(SG.webbing(f"{prefix}_Loop{h}", pts, 0.016, 0.0016, M["web"], side=(tx, ty, 0.0)))
    if full and "water" in M:
        # water: the wall's own rings below the fill height, pulled 3 mm in, capped flat at the fill
        bw = bmesh.new()
        # sample the evaluated wall (wrinkles included) so the water never pokes through it
        dg = bpy.context.evaluated_depsgraph_get()
        ev = shell.evaluated_get(dg).to_mesh()
        pts = [v.co.copy() for v in ev.vertices]
        shell.evaluated_get(dg).to_mesh_clear()
        nseg = 96
        zs = [fill * k / 10 for k in range(11)]
        rows = []
        for zk in zs:
            rad = [1e9] * nseg
            for p in pts:
                if abs(p.z - zk) < 0.006:
                    k = int((math.atan2(p.y, p.x) % (2 * math.pi)) / (2 * math.pi) * nseg) % nseg
                    rad[k] = min(rad[k], math.hypot(p.x, p.y))
            good = [x for x in rad if x < 1e8]
            fillr = min(good) if good else Rb
            rad = [x if x < 1e8 else fillr for x in rad]
            rad = [min(rad[k - 1], rad[k], rad[(k + 1) % nseg]) - 0.0025 for k in range(nseg)]
            rows.append([bw.verts.new((rr * math.cos(2 * math.pi * (k + 0.5) / nseg),
                                       rr * math.sin(2 * math.pi * (k + 0.5) / nseg), max(zk, 0.0015)))
                         for k, rr in enumerate(rad)])
        for a, b in zip(rows, rows[1:]):
            for k in range(nseg):
                kk = (k + 1) % nseg
                bw.faces.new((a[k], b[k], b[kk], a[kk]))
        bw.faces.new(rows[0]); bw.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bw, faces=list(bw.faces))
        w = S.obj(f"{prefix}_Water", bw, M["water"])
        objs.append(w)
    return objs


def sink_coil(prefix, D, H, M, loops=3, seed=5):
    """The basin twisted into its packed coil: `loops` stacked rim loops of diameter D, total height
    H, with the fabric bunched between and spilling a little past the binding."""
    rnd = random.Random(seed)
    objs = []
    R = D / 2
    pitch = H / (loops + 0.3)
    for k in range(loops):
        z = pitch * (k + 0.65)
        ph = rnd.uniform(0, 6.3)
        ring = S.obj(f"{prefix}_Coil{k}", torus_bm(R - 0.004 - 0.002 * k, 0.0055, 0.0045, z, 96, 12,
                                                    wobble=lambda th, ph=ph: (0.002 * math.sin(2 * th + ph),
                                                                              0.0025 * math.sin(th + ph))), M["rim"])
        objs.append(ring)
    # bunched fabric: a squat lathe body with radial folds poking out between the loops
    bm = bmesh.new()
    segs, nz = 120, 18
    rows = []
    phs = [rnd.uniform(0, 6.3) for _ in range(4)]
    for i in range(nz + 1):
        t = i / nz
        z = H * (0.04 + 0.92 * t)
        row = []
        for k in range(segs):
            th = 2 * math.pi * k / segs
            fold = (math.sin(11 * th + phs[0] + 3 * t + 1.5 * math.sin(3 * th + phs[2])) * 0.5 + 0.5) ** 3
            r = R - 0.006 + 0.0045 * fold * math.sin(math.pi * (t * loops % 1.0)) + 0.002 * math.sin(4 * th + phs[1])
            row.append(bm.verts.new((r * math.cos(th), r * math.sin(th), z)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for k in range(segs):
            kk = (k + 1) % segs
            bm.faces.new((a[k], b[k], b[kk], a[kk]))
    for row, zc in ((rows[0], H * 0.02), (rows[-1], H * 0.97)):
        c = bm.verts.new((0, 0, zc))
        for k in range(segs):
            bm.faces.new((row[k], row[(k + 1) % segs], c))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    body = S.obj(f"{prefix}_Fabric", bm, M["shell"])
    SF.wrinkle(body, 0.003, 0.02, seed)
    objs.append(body)
    return objs


def rrect_sdf(x, y, hx, hy, r):
    """Signed distance to a rounded rectangle (half sizes hx, hy, corner radius r); negative inside."""
    qx, qy = abs(x) - (hx - r), abs(y) - (hy - r)
    out = math.hypot(max(qx, 0.0), max(qy, 0.0))
    return out + min(max(qx, qy), 0.0) - r


def pouch(name, L, W, H, mat, corner=0.05, seam_z=None, nu=110, nv=64, belly=0.55, seed=7, wr=0.0025, pucker=0.0025):
    """Full welded bladder lying on the floor, outline L (x) x W (y) with corner radius `corner`, max
    thickness H. Top and bottom skins meet at the seam (height seam_z, default 0.38 H); the bottom
    flattens onto the floor (`belly` = how far in the contact patch reaches). Returns the object;
    the seam outline is in ob['seam'] as a flat list of (x, y) for flanges and binding."""
    rnd = random.Random(seed)
    hx, hy = L / 2, W / 2
    seam_z = H * 0.38 if seam_z is None else seam_z
    Dk = min(hx, hy) * 0.95
    bm = bmesh.new()

    def z_top(d):
        s = min(1.0, -d / Dk)
        return seam_z + (H - seam_z) * math.sqrt(max(0.0, 1 - (1 - s) ** 2.2))

    def z_bot(d):
        s = min(1.0, -d / (Dk * (1 - belly) + 1e-4))
        return seam_z * (1 - math.sqrt(max(0.0, 1 - (1 - s) ** 2))) * 1.0

    # grid over the bounding rectangle, then pull border verts onto the outline (sdf = 0)
    grid_t, grid_b = [], []
    for i in range(nu + 1):
        rt, rb = [], []
        for j in range(nv + 1):
            # squeeze the grid toward the outline so the edge has resolution
            u = -1 + 2 * i / nu
            v = -1 + 2 * j / nv
            x = hx * math.copysign(abs(u) ** 0.8, u)
            y = hy * math.copysign(abs(v) ** 0.8, v)
            d = rrect_sdf(x, y, hx, hy, corner)
            if d > 0:  # outside: project onto the outline
                gx = (rrect_sdf(x + 1e-4, y, hx, hy, corner) - d) / 1e-4
                gy = (rrect_sdf(x, y + 1e-4, hx, hy, corner) - d) / 1e-4
                x, y = x - gx * d, y - gy * d
                d = 0.0
            rt.append((x, y, d))
        grid_t.append(rt)
    ph0 = rnd.uniform(0, 6.3)

    def pk(x, y, d):
        # short creases running in from the welded edge (the skin is gathered at the seam)
        a = math.atan2(y / hy, x / hx)
        return pucker * math.sin(38 * a + ph0 + 3 * math.sin(5 * a)) * math.exp(d / 0.022) * min(1.0, -d / 0.006)

    vt = [[bm.verts.new((x, y, z_top(d) + pk(x, y, d))) for x, y, d in row] for row in grid_t]
    vb = [[bm.verts.new((x, y, z_bot(d))) for x, y, d in row] for row in grid_t]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((vt[i][j], vt[i + 1][j], vt[i + 1][j + 1], vt[i][j + 1]))
            bm.faces.new((vb[i][j], vb[i][j + 1], vb[i + 1][j + 1], vb[i + 1][j]))
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=2e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=list(bm.edges), dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    ob = S.obj(name, bm, mat)
    SF.wrinkle(ob, wr, 0.06, seed)
    n = 160
    seam = []
    per = 2 * (L - 2 * corner) + 2 * (W - 2 * corner) + 2 * math.pi * corner
    for k in range(n):
        s = per * k / n
        seam.append(_rrect_at(s, hx, hy, corner))
    ob["seam_z"] = seam_z
    ob["seam"] = [c for p in seam for c in p]
    return ob


def _rrect_at(s, hx, hy, r):
    """Point at arc length s round a rounded rectangle, starting mid right side, counter-clockwise."""
    segs = [("L", (hx, 0), (hx, hy - r)), ("A", (hx - r, hy - r), 0), ("L", (hx - r, hy), (-hx + r, hy)),
            ("A", (-hx + r, hy - r), 90), ("L", (-hx, hy - r), (-hx, -hy + r)), ("A", (-hx + r, -hy + r), 180),
            ("L", (-hx + r, -hy), (hx - r, -hy)), ("A", (hx - r, -hy + r), 270), ("L", (hx, -hy + r), (hx, 0))]
    for kind, a, b in segs:
        ln = math.dist(a, b) if kind == "L" else math.pi * r / 2
        if s <= ln or kind == segs[-1][0] and b == (hx, 0):
            if kind == "L":
                t = s / ln if ln else 0
                return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            ang = math.radians(b) + s / r
            return (a[0] + r * math.cos(ang), a[1] + r * math.sin(ang))
        s -= ln
    return (hx, 0)


def flange(name, seam, z, width, thick, mat, inset=0.0):
    """Flat welded seam band following a closed outline (list of (x, y)) at height z, `width` wide
    outward from the outline (inset shifts it inward)."""
    n = len(seam)
    bm = bmesh.new()
    inner, outer = [], []
    for k in range(n):
        p0, p1, p2 = Vector((*seam[k - 1], 0)), Vector((*seam[k], 0)), Vector((*seam[(k + 1) % n], 0))
        t = (p2 - p0).normalized()
        nrm = Vector((t.y, -t.x, 0))
        inner.append(bm.verts.new(p1 - nrm * inset + Vector((0, 0, z))))
        outer.append(bm.verts.new(p1 + nrm * (width - inset) + Vector((0, 0, z - 0.0006))))
    for k in range(n):
        kk = (k + 1) % n
        bm.faces.new((inner[k], outer[k], outer[kk], inner[kk]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    ob = S.obj(name, bm, mat)
    so = ob.modifiers.new("Thick", "SOLIDIFY"); so.thickness = thick; so.offset = 0.0
    bv = ob.modifiers.new("Bevel", "BEVEL"); bv.width = thick * 0.4; bv.segments = 2
    return ob
