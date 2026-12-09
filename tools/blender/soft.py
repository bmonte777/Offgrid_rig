"""Soft goods and medical consumables for catalogue hero renders (added in Task 12 batch B08).

Scripted shapes, no outside assets: pillowed fabric bags with rounded corners and wrinkles,
zips with pulls, webbing ribbons, sealed sachets with crimped edges, clear ziplock bags, blister
packs, bottles, squeeze tubes, rolled SAM-type splints, paperback booklets and paper/card
materials. Import like the other helpers:

    import soft as SF; importlib.reload(SF)
    bag = SF.pillow("Bag", (0.29, 0.19, 0.11), (0, 0, 0.055), 0.03, M["red"], bulge=0.008)

Units are metres; objects go in the "Product" collection through shapes.obj.
"""
import bpy, bmesh, math, random
from mathutils import Vector
import shapes as S
import materials as MAT


# ---------------------------------------------------------------- materials

def paper(name, hexcol="#f1efe9", rough=0.75, bump=0.06):
    """Matt paper or card: fine fibre noise bump."""
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.35
    MAT._noise_bump(n, l, b, 900, bump, 0.0002)
    return m


def gloss_print(name, hexcol, rough=0.28, coat=0.4):
    """Printed laminated card or foil-pack face."""
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.15
    return m


def foil(name, hexcol="#c9cbcd", rough=0.32):
    """Aluminium foil / metallised film with a crinkle bump."""
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough
    MAT._noise_bump(n, l, b, 160, 0.25, 0.0004, detail=4)
    return m


def crimp(name, hexcol, pitch=0.0012, rough=0.4, metallic=0.0):
    """Heat-seal crimp: fine parallel ridges (along X and Y, maximum of the two)."""
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    tc = n.new("ShaderNodeTexCoord")
    waves = []
    for d in ("X", "Y"):
        w = n.new("ShaderNodeTexWave")
        w.bands_direction = d
        w.inputs["Scale"].default_value = 1.0 / pitch / 6.283
        l.new(tc.outputs["Object"], w.inputs["Vector"])
        waves.append(w)
    mx = n.new("ShaderNodeMath")
    mx.operation = "MINIMUM"
    l.new(waves[0].outputs["Fac"], mx.inputs[0])
    l.new(waves[1].outputs["Fac"], mx.inputs[1])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.5
    bump.inputs["Distance"].default_value = 0.0002
    l.new(mx.outputs["Value"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def film(name, tint="#eef1f2", rough=0.12, alpha_frost=0.0):
    """Clear plastic film (ziplock, blister, document bag): thin-walled glass with a light crinkle."""
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(tint)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.45
    MAT._noise_bump(n, l, b, 60, 0.12, 0.0006, detail=3)
    m.use_backface_culling = False
    try:
        m.surface_render_method = "DITHERED"
    except AttributeError:
        pass
    return m


def reflective(name="Reflective", hexcol="#b9bcbe"):
    """Retroreflective tape (hi-vis vests): silvery satin with a micro-bead bump."""
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    b.inputs["Metallic"].default_value = 0.6
    b.inputs["Roughness"].default_value = 0.38
    MAT._noise_bump(n, l, b, 4000, 0.3, 0.0001, detail=2)
    return m


def pages(name="Pages", hexcol="#efece4", pitch=0.00012):
    """Stack of page edges: fine lines along X (book block side faces)."""
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    b.inputs["Roughness"].default_value = 0.8
    tc = n.new("ShaderNodeTexCoord")
    w = n.new("ShaderNodeTexWave")
    w.bands_direction = "Z"
    w.inputs["Scale"].default_value = 1.0 / pitch / 6.283
    w.inputs["Distortion"].default_value = 2.0
    l.new(tc.outputs["Object"], w.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.4
    bump.inputs["Distance"].default_value = 0.0001
    l.new(w.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


# ---------------------------------------------------------------- bags

def pillow_bm(size, center, r, bulge=0.0, bulge_sides=0.0, cuts=40, sag=0.0):
    """Rounded box (all edges and corners radius r) on a dense grid, top and bottom faces bulged
    out by `bulge` and the side walls by `bulge_sides` (a stuffed fabric case). `sag` drops the
    middle of the top a little (soft contents)."""
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    r = min(r, hx, hy, hz)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=cuts, use_grid_fill=True)
    ix, iy, iz = hx - r, hy - r, hz - r
    for v in bm.verts:
        # spread the unit cube grid so a band of verts lands on each rounded edge
        p = Vector((v.co.x * hx, v.co.y * hy, v.co.z * hz))
        q = Vector((max(-ix, min(ix, p.x)), max(-iy, min(iy, p.y)), max(-iz, min(iz, p.z))))
        d = p - q
        if d.length > 1e-9:
            p = q + d.normalized() * r
        ux, uy, uz = p.x / hx, p.y / hy, p.z / hz
        if bulge and abs(uz) > 0.2:
            f = max(0.0, 1 - ux * ux) * max(0.0, 1 - uy * uy)
            p.z += math.copysign(bulge * f * min(1.0, (abs(uz) - 0.2) / 0.8), uz)
            if sag and uz > 0:
                p.z -= sag * f
        if bulge_sides:
            if abs(ux) > 0.2:
                f = max(0.0, 1 - uy * uy) * max(0.0, 1 - uz * uz)
                p.x += math.copysign(bulge_sides * f * min(1.0, (abs(ux) - 0.2) / 0.8), ux)
            if abs(uy) > 0.2:
                f = max(0.0, 1 - ux * ux) * max(0.0, 1 - uz * uz)
                p.y += math.copysign(bulge_sides * f * min(1.0, (abs(uy) - 0.2) / 0.8), uy)
        v.co = p + Vector(center)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=r * 0.02 + 1e-6)
    return bm


def wrinkle(ob, strength=0.0015, scale=0.04, seed=1):
    """Soft cloth wrinkles: a displace modifier with a stretched clouds texture."""
    tex = bpy.data.textures.new(f"{ob.name}_Wr", "CLOUDS")
    tex.noise_scale = scale
    tex.noise_depth = 2
    tex.noise_basis = "BLENDER_ORIGINAL"
    m = ob.modifiers.new("Wrinkle", "DISPLACE")
    m.texture = tex
    m.strength = strength
    m.mid_level = 0.5
    m.texture_coords = "LOCAL"
    return m


def pillow(name, size, center, r, mat, bulge=0.0, bulge_sides=0.0, cuts=40, sag=0.0, wr=0.0, wr_scale=0.04):
    ob = S.obj(name, pillow_bm(size, center, r, bulge, bulge_sides, cuts, sag), mat)
    if wr:
        wrinkle(ob, wr, wr_scale)
    return ob


def rrect_pts(hx, hy, r, z, n_arc=8, cx=0.0, cy=0.0, closed=True, start=0):
    """Rounded-rectangle loop (half sizes hx, hy, corner radius r) at height z, counter-clockwise."""
    pts = []
    corners = ((hx - r, hy - r, 0), (-hx + r, hy - r, 90), (-hx + r, -hy + r, 180), (hx - r, -hy + r, 270))
    for (x, y, a0) in corners:
        for i in range(n_arc + 1):
            a = math.radians(a0 + 90 * i / n_arc)
            pts.append((cx + x + r * math.cos(a), cy + y + r * math.sin(a), z))
    pts = pts[start:] + pts[:start]
    if closed:
        pts.append(pts[0])
    return pts


def zip_loop(prefix, hx, hy, r, z, M, teeth_r=0.0022, tape_w=0.007, open_ends=False):
    """Zip running round a case at height z: a coil (ridged tube) on a woven tape band.
    M needs 'zip' (teeth) and 'tape' materials. Returns the coil object."""
    pts = rrect_pts(hx + 0.0005, hy + 0.0005, r, z, 10)
    coil = S.tube(f"{prefix}_ZipCoil", pts, teeth_r, M["zip"], smooth_pts=False, res=2, bevel_res=4)
    band = S.tube(f"{prefix}_ZipTape", pts, 1.0, M["tape"], smooth_pts=False, res=2, bevel_res=0)
    band.data.bevel_depth = 0.0
    band.data.extrude = tape_w / 2
    band.data.offset = -0.0003
    band.data.use_fill_caps = False
    return coil


def zip_pull(name, loc, M, rot_z=0.0, hang=-1, length=0.028):
    """Metal slider with a cord-loop pull tab hanging from it (hang -1: down the side, toward -Z)."""
    x, y, z = loc
    sl = S.obj(f"{name}_Slider", S.rbox((0.011, 0.007, 0.006), (0, 0, 0), 0.002, 0, 4), M["metal"])
    S.soften(sl, 0.0008, 2, 30)
    tab = S.obj(f"{name}_Tab", S.rbox((0.008, 0.003, length), (0, -0.003, hang * length / 2 - hang * 0.002),
                                       0.0035, 1, 6), M["pull"])
    S.soften(tab, 0.0008, 2, 30)
    S.group(name, [sl, tab], loc, (0, 0, rot_z))
    return sl


def ribbon(name, pts, width, thick, mat, side=None):
    """Flat webbing strip through pts. `side` is the width direction (default: horizontal, at
    right angles to the path in the XY plane)."""
    bm = bmesh.new()
    rows = []
    for i, p in enumerate(pts):
        p = Vector(p)
        a = Vector(pts[max(0, i - 1)])
        c = Vector(pts[min(len(pts) - 1, i + 1)])
        t = (c - a).normalized()
        if side is None:
            s = t.cross(Vector((0, 0, 1)))
            if s.length < 1e-6:
                s = Vector((1, 0, 0))
            s.normalize()
        else:
            s = Vector(side).normalized()
        rows.append((bm.verts.new(p - s * width / 2), bm.verts.new(p + s * width / 2)))
    for (a0, a1), (b0, b1) in zip(rows, rows[1:]):
        bm.faces.new((a0, a1, b1, b0))
    ob = S.obj(name, bm, mat)
    sm = ob.modifiers.new("Thick", "SOLIDIFY")
    sm.thickness = thick
    sm.offset = 0
    return ob


def stitch_line(name, pts, mat, r=0.00028):
    """Row of stitches along pts as a dashed thin tube (separate short tubes)."""
    out = []
    P = [Vector(p) for p in pts]
    L = sum((b - a).length for a, b in zip(P, P[1:]))
    n = max(2, int(L / 0.0035))
    # resample
    seg = []
    acc = 0.0
    for a, b in zip(P, P[1:]):
        seg.append((acc, a, b))
        acc += (b - a).length

    def at(s):
        for s0, a, b in seg:
            l = (b - a).length
            if s <= s0 + l or (s0, a, b) == seg[-1]:
                return a.lerp(b, (s - s0) / max(l, 1e-9))
        return P[-1]
    bm = bmesh.new()
    for i in range(n):
        s0, s1 = i * L / n, i * L / n + L / n * 0.6
        a, b = at(s0), at(s1)
        mid = (a + b) / 2
        d = b - a
        cb = S.cyl_bm(r, d.length, (0, 0, 0), "X", 6)
        rot = Vector((1, 0, 0)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        bmesh.ops.transform(cb, matrix=rot, verts=list(cb.verts))
        bmesh.ops.translate(cb, vec=mid, verts=list(cb.verts))
        me = bpy.data.meshes.new("tmp")
        cb.to_mesh(me)
        cb.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    return S.obj(name, bm, mat)


# ---------------------------------------------------------------- packets and bottles

def sachet(name, w, h, t, loc, M_face, M_seal, seal=0.006, rot_z=0.0, seal_ends_only=False, wr=0.0004):
    """Sealed flat packet lying on the floor: a pillowed body and a crimped seal border.
    seal_ends_only: crimp only at the two short ends (stick pack, dressing pouch)."""
    x, y, z = loc
    bw, bh = (w - 2 * seal, h - 2 * seal) if not seal_ends_only else (w, h - 2 * seal)
    body = S.obj(f"{name}_Body", pillow_bm((bw, bh, t), (0, 0, t / 2 + 0.0002), min(t / 2, 0.004), bulge=t * 0.25,
                                         cuts=18), M_face)
    if wr:
        wrinkle(body, wr, 0.02)
    parts = [body]
    if seal_ends_only:
        for sy in (-1, 1):
            parts.append(S.obj(f"{name}_Seal{sy}", S.box_bm((w, seal, 0.0004), (0, sy * (h / 2 - seal / 2), 0.0004)),
                               M_seal, smooth=False))
    else:
        rim = S.obj(f"{name}_Seal", S.box_bm((w, h, 0.0004), (0, 0, 0.0004)), M_seal, smooth=False)
        parts.append(rim)
    S.group(name, parts, (x, y, z), (0, 0, rot_z))
    return body


def label(name, w, h, loc, mat, rot_z=0.0, z_off=0.0, r=0.0008):
    """Flat label or card lying face-up (+Z)."""
    ob = S.plate(name, w, h, (loc[0], loc[1], loc[2] + z_off), mat, facing="+Z", thick=0.0002, r=r)
    ob.rotation_euler = (0, 0, rot_z)
    return ob


def ttext(name, body, size, loc, mat, rot_z=0.0, font="arialbd.ttf", align="CENTER", spacing=1.0):
    """Text lying face-up (+Z), baseline along local X."""
    ob = S.text(name, body, font, size, loc, mat, align=align, spacing=spacing, extrude=0.00008, facing="+Z",
                valign="CENTER")
    ob.rotation_euler = (0, 0, rot_z)
    return ob


def ziplock(name, w, h, loc, M, rot_z=0.0, strip="#c3302a", t=0.0035, panel=True):
    """Clear resealable bag lying flat: film pillow, coloured zip strip near the top edge and a white
    write-on panel. M needs 'film'. Returns (group, panel_object or None)."""
    x, y, z = loc
    parts = [S.obj(f"{name}_Film", pillow_bm((w, h, t), (0, 0, t / 2 + 0.0002), t / 2, bulge=t * 0.2, cuts=16),
                   M["film"])]
    sm = MAT.simple(f"{name}_StripM", MAT.srgb(strip), 0.4)
    parts.append(S.obj(f"{name}_Strip", S.box_bm((w * 0.98, 0.0016, 0.0006), (0, h / 2 - 0.009, t + 0.0003)), sm))
    parts.append(S.obj(f"{name}_Lip", S.box_bm((w, 0.008, 0.0003), (0, h / 2 - 0.004, 0.0003)), M["film"]))
    pnl = None
    if panel:
        pnl = S.plate(f"{name}_Panel", w * 0.78, 0.022, (0, h / 2 - 0.024, t + 0.0006), M.get("white_print") or
                      paper(f"{name}_PanelM", "#f4f3ef"), facing="+Z", thick=0.0001)
        parts.append(pnl)
    g = S.group(name, parts, (x, y, z), (0, 0, rot_z))
    return g, pnl


def blister(name, n_x, n_y, pitch, loc, M_foil, M_film, M_pill, rot_z=0.0, pill_r=0.0045, pill_h=0.0035, oval=1.0):
    """Blister strip: foil card with clear domes and a pill in each."""
    x, y, z = loc
    w, h = n_x * pitch + 0.008, n_y * pitch + 0.008
    parts = [S.obj(f"{name}_Card", S.rbox((w, h, 0.0006), (0, 0, 0.0003), 0.002, 2, 4), M_foil)]
    for i in range(n_x):
        for j in range(n_y):
            cx, cy = (i - (n_x - 1) / 2) * pitch, (j - (n_y - 1) / 2) * pitch
            dome = S.lathe_bm([(pill_r * 1.25, 0.0), (pill_r * 1.25, pill_h * 0.6), (pill_r * 1.0, pill_h * 1.1),
                               (pill_r * 0.6, pill_h * 1.35), (0, pill_h * 1.42)], (cx, cy, 0.0006), 24)
            if oval != 1.0:
                for v in dome.verts:
                    v.co.x = cx + (v.co.x - cx) * oval
            parts.append(S.obj(f"{name}_Dome{i}{j}", dome, M_film))
            pill = S.lathe_bm([(pill_r * 0.92, 0), (pill_r, pill_h * 0.25), (pill_r, pill_h * 0.75), (pill_r * 0.7, pill_h),
                               (0, pill_h * 1.05)], (cx, cy, 0.0007), 24)
            if oval != 1.0:
                for v in pill.verts:
                    v.co.x = cx + (v.co.x - cx) * oval
            parts.append(S.obj(f"{name}_Pill{i}{j}", pill, M_pill))
    S.group(name, parts, (x, y, z), (0, 0, rot_z))
    return parts[0]


def bottle(name, r, h, loc, M_body, M_cap, cap_h=None, neck=0.6, rot=(0, 0, 0), shoulder=0.18):
    """Round bottle with a shoulder, neck and ribbed cap, standing on +Z at loc (or rotated)."""
    cap_h = cap_h or h * 0.18
    body_h = h - cap_h
    rn = r * neck
    prof = [(0, 0), (r * 0.94, 0), (r, r * 0.06), (r, body_h * (1 - shoulder)), (r * 0.9, body_h * (1 - shoulder * 0.45)),
            (rn * 1.05, body_h * 0.97), (rn, body_h), (0, body_h)]
    b = S.obj(f"{name}_Body", S.lathe_bm(prof, (0, 0, 0), 40), M_body)
    c = S.obj(f"{name}_Cap", S.lathe_bm([(0, body_h - 0.001), (rn * 1.12, body_h - 0.001), (rn * 1.12, h - 0.0008),
                                          (rn * 1.05, h), (0, h)], (0, 0, 0), 40), M_cap)
    S.soften(c, 0.0005, 2, 30)
    g = S.group(name, [b, c], loc, rot)
    return b, c, g


def squeeze_tube(name, r, length, loc, M_body, M_cap, M_crimp=None, rot_z=0.0, cap_len=0.014):
    """Ointment tube lying on the floor along +X: round cap at -X, body flattening to a crimped seam at +X."""
    bm = bmesh.new()
    rings = []
    n = 24
    steps = 14
    for k in range(steps + 1):
        t = k / steps
        # round at t=0, flat ellipse at t=1
        ax = r * (1 + 0.45 * t ** 1.5)
        az = r * (1 - 0.93 * t ** 1.3)
        xx = t * length
        rings.append([bm.verts.new((xx, ax * math.cos(2 * math.pi * i / n), az * math.sin(2 * math.pi * i / n)))
                      for i in range(n)])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], b[i], b[j], a[j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    body = S.obj(f"{name}_Body", bm, M_body)
    seam = S.obj(f"{name}_Seam", S.box_bm((0.008, r * 2.9, 0.0008), (length + 0.003, 0, 0)), M_crimp or M_body)
    shoulder = S.obj(f"{name}_Sh", S.cyl_bm(r, 0.003, (-0.0015, 0, 0), "X", 24, r2=r * 0.45), M_body)
    cap = S.obj(f"{name}_Cap", S.cyl_bm(r * 0.62, cap_len, (-0.003 - cap_len / 2, 0, 0), "X", 24), M_cap)
    S.soften(cap, 0.0006, 2, 30)
    g = S.group(name, [body, seam, shoulder, cap], (loc[0], loc[1], loc[2] + r), (0, 0, rot_z))
    return body, g


# ---------------------------------------------------------------- splints, books

def rolled_splint(name, width, r_in, turns, thick, loc, M_out, M_in, rot_z=0.0, gap=0.0006, tail=0.0):
    """SAM-type splint rolled up, lying on its side (roll axis along Y): a spiral strip of foam-clad
    aluminium. Outer face uses M_out, inner face M_in (solidify material offset). `tail` unrolls a
    straight end piece of that length along +X on the floor."""
    pts = []
    n = int(turns * 48)
    pitch = thick + gap
    for i in range(n + 1):
        t = i / n
        a = -math.pi / 2 + t * turns * 2 * math.pi
        rr = r_in + pitch * t * turns
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    r_out = r_in + pitch * turns
    if tail:
        lx, ly = pts[-1]
        for k in range(1, 7):
            pts.append((lx + tail * k / 6, ly))
    bm = bmesh.new()
    rows = []
    for (px, pz) in pts:
        rows.append((bm.verts.new((px, -width / 2, pz + r_out)), bm.verts.new((px, width / 2, pz + r_out))))
    for (a0, a1), (b0, b1) in zip(rows, rows[1:]):
        bm.faces.new((a0, b0, b1, a1))
    ob = S.obj(name, bm, M_out)
    ob.data.materials.append(M_in)
    sm = ob.modifiers.new("Thick", "SOLIDIFY")
    sm.thickness = thick
    sm.offset = 1.0
    sm.material_offset = 1
    sm.material_offset_rim = 1
    bv = ob.modifiers.new("Round", "BEVEL")
    bv.width = thick * 0.3
    bv.segments = 2
    bv.limit_method = "ANGLE"
    ob.location = loc
    ob.rotation_euler = (0, 0, rot_z)
    return ob


def booklet(name, w, h, t, loc, M_cover, M_pages, rot_z=0.0, cover=0.0006, r=0.0015):
    """Paperback lying face-up: book block with page-edge material inside a slightly larger cover."""
    x, y, z = loc
    blk = S.obj(f"{name}_Block", S.box_bm((w - 0.002, h - 0.002, t - 2 * cover), (0.0006, 0, t / 2)), M_pages,
                smooth=False)
    top = S.obj(f"{name}_Front", S.rbox((w, h, cover), (0, 0, t - cover / 2), r, 2, 4), M_cover)
    bot = S.obj(f"{name}_Back", S.rbox((w, h, cover), (0, 0, cover / 2), r, 2, 4), M_cover)
    spine = S.obj(f"{name}_Spine", S.rbox((cover * 1.5, h, t), (-w / 2 + cover * 0.4, 0, t / 2), t * 0.45, 1, 6),
                  M_cover)
    S.group(name, [blk, top, bot, spine], (x, y, z), (0, 0, rot_z))
    return top


# ---------------------------------------------------------------- prints that follow a soft surface

def stick(ob, target, offset=0.0003):
    """Project a flat print (text or decal) straight down onto `target` (a pillowed lid) so it
    follows the bulge and wrinkles instead of floating. Text loses its extrusion (a flat print)."""
    if ob.type == "FONT":
        ob.data.extrude = 0.0
    m = ob.modifiers.new("Stick", "SHRINKWRAP")
    m.wrap_method = "PROJECT"
    m.use_project_z = True
    m.use_negative_direction = True
    m.use_positive_direction = True
    m.target = target
    m.offset = offset
    return ob


def decal(name, w, h, loc, mat, target=None, offset=0.0003, rot_z=0.0, cuts=12, r=0.0):
    """Flat printed shape (one face, subdivided) lying face-up; stuck to `target` if given."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=cuts, y_segments=max(2, int(cuts * h / max(w, 1e-6))), size=0.5)
    for v in bm.verts:
        v.co.x *= w
        v.co.y *= h
    ob = S.obj(name, bm, mat, smooth=True)
    ob.location = loc
    ob.rotation_euler = (0, 0, rot_z)
    if target is not None:
        stick(ob, target, offset)
    return ob


def disc_decal(name, rad, loc, mat, target=None, offset=0.0003, segs=48):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, cap_tris=True, segments=segs, radius=rad)
    ob = S.obj(name, bm, mat, smooth=True)
    ob.location = loc
    if target is not None:
        stick(ob, target, offset)
    return ob


def cross_decal(name, size, arm, loc, mat, target=None, offset=0.0005, cuts=4):
    """Plus-sign print (first-aid cross) as one subdivided face set: size = overall span, arm = bar width."""
    bm = bmesh.new()
    a, s = arm / 2, size / 2
    xs = [-s, -a, a, s]
    grid = {}
    for i, x in enumerate(xs):
        for j, y in enumerate(xs):
            grid[i, j] = bm.verts.new((x, y, 0))
    for i in range(3):
        for j in range(3):
            if i != 1 and j != 1:
                continue
            bm.faces.new((grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]))
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=cuts, use_grid_fill=True)
    ob = S.obj(name, bm, mat, smooth=True)
    ob.location = loc
    if target is not None:
        stick(ob, target, offset)
    return ob
