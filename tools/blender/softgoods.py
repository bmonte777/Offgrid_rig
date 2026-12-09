"""Ropes, webbing and fabric sheets for soft-goods hero renders (added in Task 12 batch B12).

Reused by the soft-goods batches B12-B14. Import like the other helpers:

    import softgoods as SG; importlib.reload(SG)
    path = SG.settle(SG.hank(5, 0.16, (0, 0)), 0.012)
    rope = SG.braid_rope("Rope", path, 0.012, SG.rope_mat("R", "#d8641c"))

What is here:
- Poly Haven CC0 fabric scans as materials (`ph_fabric`): normal + roughness + diffuse luminance,
  tiled at the scan's real size. Files are downloaded to assets/polyhaven/<asset>/ (not tracked):
      https://polyhaven.com/a/terlenka     (polyester weave; CC0)  -> tarps, bag nylon, vinyl backing
      https://polyhaven.com/a/rough_linen  (coarse crosshatch; CC0) -> heavy canvas, Cordura-like
      https://polyhaven.com/a/bi_stretch   (fine polyester; CC0)     -> fine shells, rope fibre detail
  Re-download: https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/<a>/<a>_{nor_gl,rough,diff}_2k.jpg
- Braided rope as real geometry (`braid_rope`): a tube along a smoothed path whose radius follows an
  over/under braid height field, with UVs in metres and a 'Braid' colour attribute (R = strand height
  for crevice darkening, G = tracer strand) read by `rope_mat`.
- Rope paths: `smooth_path` (Catmull-Rom, resampled by arc length), `hank` (loose flat coil),
  `settle` (drop a path onto the floor and onto earlier rope so loops lie over each other),
  `eye_pts` (teardrop spliced eye).
- Webbing (`webbing`): a flat strap with rounded edges swept along a path, UVs in metres, with
  `webbing_mat` (ribbed weft and twill). `fold_profile` + `sheet` make folded straps, pads and tarp
  layers bent in the XZ plane; `accordion` gives a zigzag folded pack.
- `cloth_settle`: short cloth simulation onto the floor (and optional colliders), applied to the mesh.
- Small fittings: `grommet` (pressed brass eyelet).

Units are metres; objects go in the "Product" collection through shapes.obj.
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix
import shapes as S
import materials as MAT

PH = "K:/Claude Projects/Offgrid Rig/assets/polyhaven/"
PH_TILE = {"terlenka": 0.266, "rough_linen": 0.271, "bi_stretch": 0.264}


# ---------------------------------------------------------------- materials

def _img(n, path, non_color):
    t = n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    if non_color:
        t.image.colorspace_settings.name = "Non-Color"
    return t


def _mapping(n, l, coord, scale, rot=0.0):
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    mp.inputs["Rotation"].default_value = (0, 0, rot)
    l.new(tc.outputs[coord], mp.inputs["Vector"])
    return tc, mp


def ph_fabric(name, hexcol, asset="terlenka", tile=None, coord="UV", rough=(0.55, 0.85), nor=0.8, sheen=0.3,
              tint_var=0.25, rot=0.0, coat=0.0, spec=0.35):
    """Woven fabric from a Poly Haven CC0 scan (see module docstring): normal and roughness maps tiled
    at `tile` metres (default: the scan's real size), base colour = hexcol shaded by the scan's diffuse
    luminance (+-tint_var). coord 'UV' expects UVs in metres (as made by this module); 'Object' uses
    box projection (meshes without UVs, such as soft.pillow bags).
    coat > 0 adds a thin clear coat (PU or silicone coated nylon)."""
    m, n, l, b = MAT.principled(name)
    tile = tile or PH_TILE.get(asset, 0.27)
    tc, mp = _mapping(n, l, coord, 1.0 / tile, rot)
    base = f"{PH}{asset}/{asset}_"
    tn = _img(n, base + "nor_gl_2k.jpg", True)
    tr = _img(n, base + "rough_2k.jpg", True)
    td = _img(n, base + "diff_2k.jpg", False)
    for t in (tn, tr, td):
        l.new(mp.outputs["Vector"], t.inputs["Vector"])
        if coord != "UV":
            # no UVs (pillowed bags etc.): project the scan from the three axes, blended at corners
            t.projection = "BOX"
            t.projection_blend = 0.25
    nm = n.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = nor
    l.new(tn.outputs["Color"], nm.inputs["Color"])
    l.new(nm.outputs["Normal"], b.inputs["Normal"])
    rr = n.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = rough
    l.new(tr.outputs["Color"], rr.inputs["Value"])
    l.new(rr.outputs["Result"], b.inputs["Roughness"])
    bw = n.new("ShaderNodeRGBToBW")
    l.new(td.outputs["Color"], bw.inputs["Color"])
    # normalise the scan's luminance around its mean (~0.45) into a +-tint_var shade
    sh = n.new("ShaderNodeMapRange")
    sh.inputs["From Min"].default_value, sh.inputs["From Max"].default_value = 0.2, 0.7
    sh.inputs["To Min"].default_value, sh.inputs["To Max"].default_value = 1 - tint_var, 1 + tint_var
    l.new(bw.outputs["Val"], sh.inputs["Value"])
    mul = n.new("ShaderNodeVectorMath")
    mul.operation = "SCALE"
    mul.inputs[0].default_value = MAT._col(hexcol)[:3]
    l.new(sh.outputs["Result"], mul.inputs["Scale"])
    l.new(mul.outputs["Vector"], b.inputs["Base Color"])
    b.inputs["Specular IOR Level"].default_value = spec
    try:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Roughness"].default_value = 0.35
        if coat:
            b.inputs["Coat Weight"].default_value = coat
            b.inputs["Coat Roughness"].default_value = 0.35
    except KeyError:
        pass
    return m


def rope_mat(name, hexcol, tracer=None, rough=0.62, sheen=0.25, crevice=0.6, fibre=0.008):
    """Synthetic rope yarn: reads the 'Braid' colour attribute written by braid_rope (R: strand height
    -> darker crevices, G: tracer strand -> `tracer` colour) and a fine fibre normal from the Poly
    Haven bi_stretch scan tiled at `fibre` metres along the rope UVs."""
    m, n, l, b = MAT.principled(name)
    at = n.new("ShaderNodeAttribute")
    at.attribute_type = "GEOMETRY"
    at.attribute_name = "Braid"
    sep = n.new("ShaderNodeSeparateColor")
    l.new(at.outputs["Color"], sep.inputs["Color"])
    base = n.new("ShaderNodeMix")
    base.data_type = "RGBA"
    base.inputs[0].default_value = 0.0
    base.inputs[6].default_value = MAT._col(hexcol)
    base.inputs[7].default_value = MAT._col(tracer or hexcol)
    l.new(sep.outputs["Green"], base.inputs[0])
    dark = n.new("ShaderNodeMapRange")
    dark.inputs["From Min"].default_value, dark.inputs["From Max"].default_value = 0.1, 0.9
    dark.inputs["To Min"].default_value, dark.inputs["To Max"].default_value = 1 - crevice, 1.0
    l.new(sep.outputs["Red"], dark.inputs["Value"])
    mul = n.new("ShaderNodeVectorMath")
    mul.operation = "SCALE"
    l.new(base.outputs[2], mul.inputs[0])
    l.new(dark.outputs["Result"], mul.inputs["Scale"])
    l.new(mul.outputs["Vector"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.35
    try:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Roughness"].default_value = 0.3
    except KeyError:
        pass
    tc, mp = _mapping(n, l, "UV", 1.0 / fibre)
    tn = _img(n, PH + "bi_stretch/bi_stretch_nor_gl_2k.jpg", True)
    l.new(mp.outputs["Vector"], tn.inputs["Vector"])
    nm = n.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 0.9
    l.new(tn.outputs["Color"], nm.inputs["Color"])
    l.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


def webbing_mat(name, hexcol, pitch=0.0011, rough=0.8, sheen=0.3, strength=0.35, spec=0.25):
    """Woven polyester / nylon webbing: weft ribs across the strap (period `pitch` m along the UV u
    axis, which runs along the strap) with a twill diagonal and fibre noise. Needs UVs in metres.
    Keep it rough: flat straps mirror the bright backdrop at the catalogue's camera angle and black
    webbing turns grey below roughness ~0.75."""
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    try:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Roughness"].default_value = 0.3
    except KeyError:
        pass
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["UV"], sep.inputs["Vector"])
    # rib: sin along u; twill: sin along (u + v*0.5)
    def wave(expr_v):
        w = n.new("ShaderNodeTexWave")
        w.wave_type = "BANDS"
        w.bands_direction = "X"
        w.wave_profile = "SIN"
        w.inputs["Scale"].default_value = 1.0
        w.inputs["Distortion"].default_value = 0.0
        l.new(expr_v, w.inputs["Vector"])
        return w
    def comb(ku, kv):
        mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = ku
        l.new(sep.outputs["X"], mu.inputs[0])
        mv = n.new("ShaderNodeMath"); mv.operation = "MULTIPLY_ADD"; mv.inputs[1].default_value = kv
        l.new(sep.outputs["Y"], mv.inputs[0]); l.new(mu.outputs[0], mv.inputs[2])
        cv = n.new("ShaderNodeCombineXYZ")
        l.new(mv.outputs[0], cv.inputs["X"])
        return cv.outputs["Vector"]
    k = 2 * math.pi / (20.0 * pitch)   # X bands: sin(20 x) at Scale 1, so period 2 pi / 20 per unit
    rib = wave(comb(k * 1.0, 0.0))
    tw = wave(comb(k * 0.5, k * 0.5))
    mx = n.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    l.new(rib.outputs["Fac"], mx.inputs[0]); l.new(tw.outputs["Fac"], mx.inputs[1])
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 900.0
    noise.inputs["Detail"].default_value = 4
    l.new(tc.outputs["Object"], noise.inputs["Vector"])
    ad = n.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.25
    l.new(noise.outputs["Fac"], ad.inputs[0]); l.new(mx.outputs[0], ad.inputs[2])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = 0.00025
    l.new(ad.outputs[0], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    # a little darkening in the rib valleys
    dk = n.new("ShaderNodeMapRange")
    dk.inputs["To Min"].default_value, dk.inputs["To Max"].default_value = 0.82, 1.0
    l.new(mx.outputs[0], dk.inputs["Value"])
    mul = n.new("ShaderNodeVectorMath"); mul.operation = "SCALE"
    mul.inputs[0].default_value = MAT._col(hexcol)[:3]
    l.new(dk.outputs["Result"], mul.inputs["Scale"])
    l.new(mul.outputs["Vector"], b.inputs["Base Color"])
    return m


def vinyl(name, hexcol, rough=0.45, coat=0.15, asset="terlenka", nor=0.25, spec=0.3):
    """PVC-coated polyester (damper blankets, truck-tarp PVC, PE tarps): smooth-ish satin face with the
    scrim weave just showing through. Saturated colours wash out under the studio key: pick them a
    shade darker than the product photo."""
    return ph_fabric(name, hexcol, asset, coord="UV", rough=(rough - 0.08, rough + 0.08), nor=nor, sheen=0.0,
                     tint_var=0.06, coat=coat, spec=spec)



def _grid_lines(n, l, uvec_out, cell, width_pow=24.0):
    """Thin raised lines every `cell` m along both UV axes (ripstop grid): returns a float socket."""
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(uvec_out, sep.inputs["Vector"])
    outs = []
    for ax in ("X", "Y"):
        m = n.new("ShaderNodeMath"); m.operation = "MULTIPLY"; m.inputs[1].default_value = 2 * math.pi / cell
        l.new(sep.outputs[ax], m.inputs[0])
        c = n.new("ShaderNodeMath"); c.operation = "COSINE"
        l.new(m.outputs[0], c.inputs[0])
        a = n.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = 0.5; a.inputs[2].default_value = 0.5
        l.new(c.outputs[0], a.inputs[0])
        pw = n.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = width_pow
        l.new(a.outputs[0], pw.inputs[0])
        outs.append(pw.outputs[0])
    mx = n.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    l.new(outs[0], mx.inputs[0]); l.new(outs[1], mx.inputs[1])
    return mx.outputs[0]


def ripstop_mat(name, hexcol, cell=0.0055, rough=0.5, coat=0.2, sheen=0.2, grid=0.35, spec=0.3):
    """Ripstop nylon or polyester (silnylon, PU-coated tarps, bag shells): the Poly Haven terlenka
    weave at a fine tile plus the raised ripstop grid every `cell` m. Needs UVs in metres."""
    m = ph_fabric(name, hexcol, "terlenka", tile=0.045, rough=(rough - 0.1, rough + 0.08), nor=0.5, sheen=sheen,
                  tint_var=0.08, coat=coat, spec=spec)
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    nm = b.inputs["Normal"].links[0].from_node
    tc = n.new("ShaderNodeTexCoord")
    g = _grid_lines(n, l, tc.outputs["UV"], cell)
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = grid
    bump.inputs["Distance"].default_value = 0.0002
    l.new(g, bump.inputs["Height"])
    l.new(nm.outputs["Normal"], bump.inputs["Normal"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def woven_pe(name, hexcol, tape=0.0028, rough=0.5, coat=0.15, strength=0.5):
    """Woven polyethylene tarp (laminated tape weave, the common 'poly tarp'): flat tapes `tape` m
    wide crossing over and under, under a thin glossy laminate. Needs UVs in metres."""
    m, n, l, b = MAT.principled(name)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.35
    try:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.3
    except KeyError:
        pass
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["UV"], sep.inputs["Vector"])
    prof = []
    for ax in ("X", "Y"):
        mm = n.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 2 * math.pi / tape
        l.new(sep.outputs[ax], mm.inputs[0])
        sn = n.new("ShaderNodeMath"); sn.operation = "SINE"
        l.new(mm.outputs[0], sn.inputs[0])
        ab = n.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
        l.new(sn.outputs[0], ab.inputs[0])
        prof.append(ab.outputs[0])
    ck = n.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 1.0
    sc = n.new("ShaderNodeMapping")
    sc.inputs["Scale"].default_value = (1.0 / tape, 1.0 / tape, 1.0)
    l.new(tc.outputs["UV"], sc.inputs["Vector"])
    l.new(sc.outputs["Vector"], ck.inputs["Vector"])
    ck.inputs["Color1"].default_value = (1, 1, 1, 1)
    ck.inputs["Color2"].default_value = (0, 0, 0, 1)
    bw = n.new("ShaderNodeRGBToBW")
    l.new(ck.outputs["Color"], bw.inputs["Color"])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    l.new(bw.outputs["Val"], mix.inputs[0])
    l.new(prof[0], mix.inputs[2])
    l.new(prof[1], mix.inputs[3])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = 0.0002
    l.new(mix.outputs[0], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    dk = n.new("ShaderNodeMapRange")
    dk.inputs["To Min"].default_value, dk.inputs["To Max"].default_value = 0.88, 1.0
    l.new(mix.outputs[0], dk.inputs["Value"])
    mul = n.new("ShaderNodeVectorMath"); mul.operation = "SCALE"
    mul.inputs[0].default_value = MAT._col(hexcol)[:3]
    l.new(dk.outputs["Result"], mul.inputs["Scale"])
    l.new(mul.outputs["Vector"], b.inputs["Base Color"])
    return m


# ---------------------------------------------------------------- paths

def smooth_path(pts, step=0.004, closed=False):
    """Catmull-Rom curve through pts, resampled every `step` m of arc length. Returns Vectors."""
    P = [Vector(p) for p in pts]
    if closed:
        P = [P[-1]] + P + [P[0], P[1]]
    else:
        P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    dense = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int((p2 - p1).length / step * 3) + 1)
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            dense.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
                                (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    dense.append(P[-2])
    return resample(dense, step)


def resample(P, step):
    P = [Vector(p) for p in P]
    out = [P[0]]
    acc = 0.0
    for a, b in zip(P, P[1:]):
        seg = (b - a).length
        while acc + seg >= step:
            t = (step - acc) / seg
            a = a.lerp(b, t)
            seg = (b - a).length
            out.append(a.copy())
            acc = 0.0
        acc += seg
    if (out[-1] - P[-1]).length > step * 0.3:
        out.append(P[-1])
    return out


def path_length(P):
    return sum((Vector(b) - Vector(a)).length for a, b in zip(P, P[1:]))


def hank(loops, R, center=(0.0, 0.0), drift=(0.012, 0.004), wobble=0.07, ellipse=1.0, a0=0.0, seed=3,
         pts_per_loop=24, r_jitter=0.06, grow=0.0):
    """XY points of a loose flat coil: `loops` turns of radius R (each turn a little different), the
    centre drifting by `drift` per turn so the turns fan out like a coil dropped on the floor."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    out = []
    n = int(loops * pts_per_loop)
    for i in range(n + 1):
        th = a0 + 2 * math.pi * i / pts_per_loop
        k = i / pts_per_loop
        r = (R + grow * k) * (1 + wobble * math.sin(2 * th + ph[0]) + 0.5 * wobble * math.sin(3 * th + ph[1])
                 + r_jitter * math.sin(k * 1.7 + ph[2]))
        cx, cy = center[0] + drift[0] * k, center[1] + drift[1] * k
        out.append(Vector((cx + r * math.cos(th), cy + r * ellipse * math.sin(th), 0.0)))
    return out


def settle(P, r, others=(), floor=0.0, skip=None, passes=4, squash=0.88, slope=0.55):
    """Drop a path onto the floor and onto rope already lying there: each point (in order) rests at
    floor + r or on any earlier point (of this path, more than `skip` m back along it, or of `others`,
    lists of (point, radius)) within reach. squash < 1 lets crossing ropes sink into each other a
    little, as soft rope does. The z profile is then smoothed and its descent limited to `slope`
    (rise over run), so the rope arcs down off a crossing instead of dropping. Returns new Vectors."""
    P = [Vector(p) for p in P]
    cell = 4 * r
    grid = {}

    def add(p, rr):
        grid.setdefault((int(math.floor(p.x / cell)), int(math.floor(p.y / cell))), []).append((p, rr))

    for p, rr in others:
        add(Vector(p), rr)
    step = (P[1] - P[0]).length if len(P) > 1 else r
    skip = skip if skip is not None else 6 * r
    nskip = max(2, int(skip / max(step, 1e-6)))
    z = []
    pending = []
    for i, p in enumerate(P):
        best = floor + r
        gx, gy = int(math.floor(p.x / cell)), int(math.floor(p.y / cell))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for q, rr in grid.get((gx + dx, gy + dy), ()):
                    d = math.hypot(p.x - q.x, p.y - q.y)
                    reach = (r + rr) * squash
                    if d < reach:
                        best = max(best, q.z + math.sqrt(reach * reach - d * d))
        z.append(best)
        p.z = best
        pending.append(p)
        if len(pending) > nskip:
            add(pending.pop(0), r)
    # smooth the heights (never below the floor contact)
    for _ in range(passes):
        z2 = z[:]
        for i in range(1, len(z) - 1):
            z2[i] = max(floor + r, (z[i - 1] + 2 * z[i] + z[i + 1]) / 4, z[i] - 0.25 * r)
        z = z2
    # stiff rope does not drop straight down off a crossing: limit the descent per unit length
    if slope:
        for rng in (range(1, len(z)), range(len(z) - 2, -1, -1)):
            for i in rng:
                j = i - 1 if rng.step == 1 else i + 1
                z[i] = max(z[i], z[j] - step * slope)
    for p, zz in zip(P, z):
        p.z = zz
    return P


def eye_pts(base, direction, length, width, n=28, z=None):
    """Spliced eye as a closed teardrop loop of XY(Z) points starting and ending at `base`, pointing along
    `direction` (2D or 3D), `length` from throat to crown and `width` across."""
    d = Vector(direction).normalized()
    s = Vector((-d.y, d.x, 0))
    b = Vector(base)
    out = []
    for i in range(n + 1):
        t = 2 * math.pi * i / n
        # teardrop: x along d from 0 (throat) to length (crown)
        x = length * (1 - math.cos(t)) / 2
        y = width / 2 * math.sin(t) * (math.sin(t / 2) ** 0.6 if t <= math.pi else math.sin(t / 2) ** 0.6)
        out.append(b + d * x + s * y)
    return out


# ---------------------------------------------------------------- tube frames

def frames(P, closed=False):
    """Parallel-transport frames (tangent, normal, binormal) along points."""
    n = len(P)
    T = []
    for i in range(n):
        if closed:
            a, c = P[i - 1], P[(i + 1) % n]
        else:
            a, c = P[max(0, i - 1)], P[min(n - 1, i + 1)]
        t = (c - a)
        T.append(t.normalized() if t.length > 1e-12 else Vector((1, 0, 0)))
    up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = [(up - T[0] * up.dot(T[0])).normalized()]
    for i in range(1, n):
        q = T[i - 1].rotation_difference(T[i])
        v = q @ N[-1]
        v = (v - T[i] * v.dot(T[i])).normalized()
        N.append(v)
    B = [t.cross(nn) for t, nn in zip(T, N)]
    return T, N, B


def _braid_h(s, th, strands, lay):
    """Over/under braid height in [0, 1] at arc length s and angle th."""
    half = strands / 2
    u1 = half * (th / (2 * math.pi) + s / lay)
    u2 = half * (th / (2 * math.pi) - s / lay)
    f1, f2 = u1 - math.floor(u1), u2 - math.floor(u2)
    # flat-topped strands with narrow grooves, each showing three yarn bundles side by side
    b1 = max(0.0, 1 - (2 * f1 - 1) ** 2) ** 0.32 * (1 - 0.10 * abs(math.sin(3 * math.pi * f1)))
    b2 = max(0.0, 1 - (2 * f2 - 1) ** 2) ** 0.32 * (1 - 0.10 * abs(math.sin(3 * math.pi * f2)))
    c1 = math.cos(math.pi * (u2 - 0.5) + math.pi * math.floor(u1))
    c2 = math.cos(math.pi * (u1 - 0.5) + math.pi * math.floor(u2) + math.pi)
    h1 = b1 * (0.62 + 0.38 * c1)
    h2 = b2 * (0.62 + 0.38 * c2)
    return max(h1, h2), (h1 >= h2), int(math.floor(u1))


def braid_rope(name, pts, r, mat, strands=12, lay=None, ring=56, step=None, depth=0.14, closed=False,
               smooth=True, r_fn=None, tracer_every=0, twist=0.0, caps=True):
    """Braided rope (12-strand single braid by default) along pts as a displaced tube mesh.
    lay: length of one full strand turn (default ~6.5 x diameter). r_fn(s, L) -> radius multiplier
    (splice tapers, bunching). tracer_every: every n-th strand of one family gets G = 1 in the
    'Braid' attribute (a tracer). Returns the object."""
    lay = lay or 13 * r
    step = step or min(r * 0.22, lay / strands / 6)
    P = smooth_path(pts, step, closed) if smooth else [Vector(p) for p in pts]
    if closed and (P[0] - P[-1]).length < step * 0.5:
        P = P[:-1]
    T, N, B = frames(P, closed)
    L = path_length(P)
    bm = bmesh.new()
    col = bm.loops.layers.color.new("Braid")
    uvl = bm.loops.layers.uv.new("UVMap")
    rows = []
    attr = []
    s = 0.0
    for i, p in enumerate(P):
        if i:
            s += (P[i] - P[i - 1]).length
        rm = r * (r_fn(s, L) if r_fn else 1.0)
        row, arow = [], []
        for k in range(ring):
            th = 2 * math.pi * k / ring + twist * s
            h, top1, idx = _braid_h(s, th, strands, lay)
            rad = rm * (1 - depth + depth * h)
            v = bm.verts.new(p + (N[i] * math.cos(th) + B[i] * math.sin(th)) * rad)
            tr = 1.0 if (tracer_every and top1 and idx % tracer_every == 0) else 0.0
            row.append(v)
            arow.append((h, tr, s, th * rm))
        rows.append(row)
        attr.append(arow)
    nr = len(rows)
    for i in range(nr if closed else nr - 1):
        j = (i + 1) % nr
        for k in range(ring):
            k2 = (k + 1) % ring
            f = bm.faces.new((rows[i][k], rows[i][k2], rows[j][k2], rows[j][k]))
            for lp, (ii, kk) in zip(f.loops, ((i, k), (i, k2), (j, k2), (j, k))):
                h, tr, ss, vv = attr[ii][kk]
                if kk == 0 and k == ring - 1:
                    vv = 2 * math.pi * r
                if ii == 0 and i == nr - 1:
                    ss = L + (P[0] - P[-1]).length
                lp[col] = (h, tr, 0.0, 1.0)
                lp[uvl].uv = (ss, vv)
    if caps and not closed:
        for row in (rows[0], rows[-1]):
            c = bm.verts.new(sum((v.co for v in row), Vector()) / ring)
            for k in range(ring):
                f = bm.faces.new((row[k], row[(k + 1) % ring], c))
                for lp in f.loops:
                    lp[col] = (0.3, 0.0, 0.0, 1.0)
                    lp[uvl].uv = (0.0, 0.0)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    ob = S.obj(name, bm, mat)
    return ob


def plain_tube(name, pts, r, mat, ring=24, step=None, closed=False, r_fn=None, flat=1.0, smooth=True):
    """Smooth tube mesh with UVs in metres (u along, v around): sleeves, cord, cable. `flat` < 1
    squashes the section vertically (a sleeve or a flat cord lying on the floor)."""
    step = step or r * 0.6
    P = smooth_path(pts, step, closed) if smooth else [Vector(p) for p in pts]
    if closed and (P[0] - P[-1]).length < step * 0.5:
        P = P[:-1]
    T, N, B = frames(P, closed)
    L = path_length(P)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rows, ss = [], []
    s = 0.0
    for i, p in enumerate(P):
        if i:
            s += (P[i] - P[i - 1]).length
        rm = r * (r_fn(s, L) if r_fn else 1.0)
        # keep the squash axis vertical: use world Z projected into the section plane
        up = Vector((0, 0, 1)) - T[i] * T[i].z
        up = up.normalized() if up.length > 1e-6 else N[i]
        side = T[i].cross(up)
        rows.append([bm.verts.new(p + (side * math.cos(2 * math.pi * k / ring) +
                                       up * flat * math.sin(2 * math.pi * k / ring)) * rm) for k in range(ring)])
        ss.append(s)
    nr = len(rows)
    for i in range(nr if closed else nr - 1):
        j = (i + 1) % nr
        for k in range(ring):
            k2 = (k + 1) % ring
            f = bm.faces.new((rows[i][k], rows[i][k2], rows[j][k2], rows[j][k]))
            for lp, (ii, kk, wrapk) in zip(f.loops, ((i, k, 0), (i, k2, 1), (j, k2, 1), (j, k, 0))):
                vv = (kk if not (wrapk and k2 == 0) else ring) / ring * 2 * math.pi * r
                u = ss[ii] if not (ii == 0 and i == nr - 1) else L
                lp[uvl].uv = (u, vv)
    if not closed:
        for row in (rows[0], rows[-1]):
            bm.faces.new(row)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return S.obj(name, bm, mat)


# ---------------------------------------------------------------- webbing and sheets

def webbing(name, pts, width, thick, mat, side=None, step=0.003, smooth=True, edge=0.35, closed=False):
    """Flat strap swept along pts: a thin section with rounded edges (edge = fraction of the
    thickness used as the edge radius... rounded fully when 0.5). `side`: width direction, a vector
    or a function of (index, point, tangent) -> vector; default horizontal across the path.
    UVs in metres: u along the strap, v across."""
    P = smooth_path(pts, step, closed) if smooth else [Vector(p) for p in pts]
    n = len(P)
    # section: rounded rectangle, half sizes width/2 x thick/2
    hw, ht = width / 2, thick / 2
    rr = ht * 0.95
    sec = []
    for cx, a0 in ((hw - rr, -90), (-(hw - rr), 90)):
        for i in range(7):
            a = math.radians(a0 + 180 * i / 6)
            sec.append((cx + rr * math.cos(a), rr * math.sin(a)))
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rows, ss = [], []
    s = 0.0
    for i, p in enumerate(P):
        a = P[i - 1] if (closed or i) else P[0]
        c = P[(i + 1) % n] if (closed or i < n - 1) else P[-1]
        t = (c - a).normalized()
        if i:
            s += (P[i] - P[i - 1]).length
        if callable(side):
            sd = Vector(side(i, p, t))
        elif side is not None:
            sd = Vector(side)
        else:
            sd = t.cross(Vector((0, 0, 1)))
            if sd.length < 1e-6:
                sd = Vector((1, 0, 0))
        sd = (sd - t * sd.dot(t)).normalized()
        nrm = sd.cross(t)
        rows.append([bm.verts.new(p + sd * x + nrm * y) for x, y in sec])
        ss.append(s)
    m = len(sec)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(m):
            k2 = (k + 1) % m
            f = bm.faces.new((rows[i][k], rows[i][k2], rows[j][k2], rows[j][k]))
            for lp, (ii, kk) in zip(f.loops, ((i, k), (i, k2), (j, k2), (j, k))):
                lp[uvl].uv = (ss[ii], sec[kk][0] + width / 2)
    if not closed:
        for row in (rows[0], rows[-1]):
            bm.faces.new(row)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return S.obj(name, bm, mat)


def fold_profile(segs, start=(0.0, 0.0), heading_deg=0.0, step=0.002):
    """Turtle path in the XZ plane: segs is a list of ('line', length) and ('arc', radius, degrees;
    positive turns toward +Z when heading +X). Returns (x, z) points every ~step m."""
    x, z = start
    h = math.radians(heading_deg)
    out = [(x, z)]
    for sg in segs:
        if sg[0] == "line":
            n = max(1, int(sg[1] / step))
            for i in range(n):
                x += math.cos(h) * sg[1] / n
                z += math.sin(h) * sg[1] / n
                out.append((x, z))
        else:
            rad, deg = sg[1], sg[2]
            a = math.radians(deg)
            n = max(4, int(abs(a) * rad / step))
            sgn = 1 if a > 0 else -1
            cx, cz = x - sgn * rad * math.sin(h), z + sgn * rad * math.cos(h)
            for i in range(1, n + 1):
                hh = h + a * i / n
                x, z = cx + sgn * rad * math.sin(hh), cz - sgn * rad * math.cos(hh)
                out.append((x, z))
            h += a
    return out


def sheet(name, prof, width, thick, mat, cuts_w=None, y0=None, bevel=None, y_fn=None):
    """A sheet bent along the XZ profile `prof` (centre line, from fold_profile) and running `width`
    along Y (from y0, default centred), `thick` thick, with softly rounded edges. y_fn(u, y) -> dz lets
    the far edge curl or the sheet wave. UVs in metres (u along the profile, v along Y)."""
    cuts_w = cuts_w or max(2, int(width / 0.004))
    y0 = -width / 2 if y0 is None else y0
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    P = [Vector((x, 0, z)) for x, z in prof]
    us = [0.0]
    for a, b in zip(P, P[1:]):
        us.append(us[-1] + (b - a).length)
    grid = []
    for i, p in enumerate(P):
        row = []
        for j in range(cuts_w + 1):
            y = y0 + width * j / cuts_w
            dz = y_fn(us[i], y) if y_fn else 0.0
            row.append(bm.verts.new((p.x, y, p.z + dz)))
        grid.append(row)
    for i in range(len(P) - 1):
        for j in range(cuts_w):
            f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            for lp, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uvl].uv = (us[ii], width * jj / cuts_w)
    ob = S.obj(name, bm, mat)
    so = ob.modifiers.new("Thick", "SOLIDIFY")
    so.thickness = thick
    so.offset = 0.0
    so.use_rim = True
    so.use_even_offset = True
    bv = ob.modifiers.new("Soft", "BEVEL")
    bv.width = bevel if bevel is not None else thick * 0.45
    bv.segments = 3
    bv.limit_method = "ANGLE"
    bv.angle_limit = math.radians(50)
    return ob


def accordion(length, layers, pitch, start_z=None, tail=0.0, top_tail=0.0):
    """Zigzag profile (x, z) of a sheet folded into `layers` flat layers `length` long, stacked
    `pitch` apart, bends alternating at +X and -X. tail/top_tail add a free end at the bottom/top."""
    r = pitch / 2
    segs = []
    if tail:
        segs.append(("line", tail))
    for i in range(layers):
        segs.append(("line", length))
        if i < layers - 1:
            segs.append(("arc", r, 180 if i % 2 == 0 else -180))
    if top_tail:
        segs.append(("line", top_tail))
    z0 = r if start_z is None else start_z
    return fold_profile(segs, start=(-length / 2 - tail, z0), heading_deg=0.0)


def z_wrinkle(ob, strength=0.002, scale=0.08, seed=1, direction="Z"):
    """Displace the whole object along one axis with a soft cloud texture (local XY coords), so stacked
    layers wave together without passing through each other."""
    tex = bpy.data.textures.new(f"{ob.name}_ZW{seed}", "CLOUDS")
    tex.noise_scale = scale
    tex.noise_depth = 1
    m = ob.modifiers.new("ZWave", "DISPLACE")
    m.texture = tex
    m.strength = strength
    m.direction = direction
    m.mid_level = 0.5
    m.texture_coords = "LOCAL"
    return m


# ---------------------------------------------------------------- cloth

def cloth_settle(ob, frames=40, colliders=(), floor=True, quality=8, mass=0.15, stiff=12.0, bend=0.6,
                 self_collide=False, pin_group=None, apply=True, thickness=0.002):
    """Run a short cloth simulation on `ob` (a mesh lying slightly above the floor) and apply the
    result at the last frame: natural sag and folds. A floor collider plane is added for the run."""
    scn = bpy.context.scene
    tmp = []
    if floor:
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=5.0)
        fl = S.obj("SG_ClothFloor", bm)
        fl.modifiers.new("Collision", "COLLISION")
        fl.collision.thickness_outer = 0.001
        fl.hide_render = True
        tmp.append(fl)
    for c in colliders:
        if not any(m.type == "COLLISION" for m in c.modifiers):
            c.modifiers.new("Collision", "COLLISION")
            c.collision.thickness_outer = 0.001
    cm = ob.modifiers.new("Cloth", "CLOTH")
    st = cm.settings
    st.quality = quality
    st.mass = mass
    st.tension_stiffness = st.compression_stiffness = stiff
    st.shear_stiffness = stiff * 0.5
    st.bending_stiffness = bend
    st.air_damping = 2.0
    if pin_group:
        st.vertex_group_mass = pin_group
    cs = cm.collision_settings
    cs.distance_min = thickness
    cs.use_self_collision = self_collide
    cs.self_distance_min = thickness
    cm.point_cache.frame_start = 1
    cm.point_cache.frame_end = frames
    scn.frame_start = 1
    for f in range(1, frames + 1):
        scn.frame_set(f)
    if apply:
        bpy.context.view_layer.objects.active = ob
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        old = ob.data
        # keep modifiers that come after the cloth (none expected); drop cloth and earlier ones
        ob.modifiers.clear()
        ob.data = me
        bpy.data.meshes.remove(old)
        scn.frame_set(1)
    for t in tmp:
        bpy.data.objects.remove(t, do_unlink=True)
    for c in colliders:
        for m in list(c.modifiers):
            if m.type == "COLLISION":
                c.modifiers.remove(m)
    return ob


# ---------------------------------------------------------------- fittings

def grommet(name, r_in, r_out, loc, mat, normal=(0, 0, 1), h=0.0018):
    """Pressed brass/zinc eyelet: a rolled ring (lathed) through a sheet, axis along `normal`."""
    prof = [(r_in, -h / 2), (r_in + 0.0004, -h / 2 - 0.0004), (r_out, -h / 2 - 0.0002), (r_out, -h / 2 + 0.0002),
            (r_in + 0.0008, -h / 2 + 0.0003), (r_in + 0.0006, h / 2 - 0.0003), (r_out, h / 2 - 0.0002),
            (r_out, h / 2 + 0.0002), (r_in + 0.0004, h / 2 + 0.0004), (r_in, h / 2)]
    bm = bmesh.new()
    segs = 40
    rings = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    m = len(prof)
    for k in range(segs):
        k2 = (k + 1) % segs
        for i in range(m):
            i2 = (i + 1) % m
            bm.faces.new((rings[k][i], rings[k2][i], rings[k2][i2], rings[k][i2]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    ob = S.obj(name, bm, mat)
    ob.location = loc
    ob.rotation_euler = Vector((0, 0, 1)).rotation_difference(Vector(normal).normalized()).to_euler()
    return ob


# ---------------------------------------------------------------- ropes with spliced eyes

def eye_rope(prefix, main_pts, r, M, eyes, strands=12, lay=None, splice=0.28, splice_k=1.18, sleeve_r=1.38,
             sleeve_frac=0.62, others=(), tracer_every=0, settle_main=True, depth=0.24):
    """Rope with a spliced eye at each end, lying on the floor.
    main_pts: XY(Z) points from the first throat to the second (already shaped as a coil etc.).
    eyes: two dicts (start eye, end eye) with 'len', 'width' and optional 'turn' (degrees off the
    line's end tangent, which the eye continues) and 'sleeve' (False for a bare eye). M needs 'rope' and 'sleeve' (and 'whip' for the throat
    wrap). The main line thickens over `splice` m at each end (the buried tail). Returns
    (objects, settled main points)."""
    out = []
    P = smooth_path(main_pts, r * 0.5)
    if settle_main:
        P = settle(P, r * splice_k, others)
    L = path_length(P)

    def thick(s, L_):
        k = 1.0
        for d in (s, L_ - s):
            if d < splice:
                t = 1 - d / splice
                k = max(k, 1 + (splice_k - 1) * (0.5 - 0.5 * math.cos(math.pi * min(1.0, t * 1.6))))
        return k

    out.append(braid_rope(f"{prefix}_Line", P, r, M["rope"], strands, lay, r_fn=thick, smooth=False,
                          tracer_every=tracer_every, depth=depth))
    nsp = int(splice * 1.3 / max((P[1] - P[0]).length, 1e-6))
    line_pts = [(p, r * splice_k) for p in P[nsp:len(P) - nsp:2]]
    pts_all = list(others)
    for k, (e, end) in enumerate(zip(eyes, (P[0], P[-1]))):
        # the eye continues the line's end tangent (turned by e['turn'] degrees if given)
        far = P[min(len(P) - 1, nsp // 2)] if k == 0 else P[max(0, len(P) - 1 - nsp // 2)]
        d = Vector((end.x - far.x, end.y - far.y, 0)).normalized()
        d.rotate(Matrix.Rotation(math.radians(e.get("turn", 0.0)), 3, "Z"))
        base = Vector((end.x, end.y, 0)) - d * r * 1.5
        loop = eye_pts(base, d, e["len"], e["width"], n=36)
        er = r * (sleeve_r if e.get("sleeve", True) else 1.0)
        E = smooth_path(loop, r * 0.5, closed=False)
        E = settle(E, er, pts_all + line_pts, skip=1e9)
        out.append(braid_rope(f"{prefix}_Eye{k}", E, r, M["rope"], strands, lay, smooth=False, caps=True,
                              tracer_every=tracer_every, depth=depth))
        LE = path_length(E)
        if e.get("sleeve", True):
            a, b = LE * (1 - sleeve_frac) / 2, LE * (1 + sleeve_frac) / 2
            acc, seg = 0.0, []
            for p0, p1 in zip(E, E[1:]):
                if a <= acc <= b:
                    seg.append(p1)
                acc += (p1 - p0).length

            def taper(s, L_):
                t = min(s, L_ - s) / (r * 1.2)
                return 0.86 + 0.14 * min(1.0, t)
            out.append(plain_tube(f"{prefix}_Sleeve{k}", seg, r * sleeve_r, M["sleeve"], ring=28, r_fn=taper,
                                  flat=0.82, smooth=False))
        # throat whipping / splice cover where the eye legs meet the line
        th0 = Vector((end.x, end.y, end.z))
        tp = [th0 - d * r * 1.2, th0 + d * r * 2.2]
        tp = [Vector((q.x, q.y, max(q.z, r * splice_k * 1.25))) for q in tp]
        if "whip" in M:
            out.append(plain_tube(f"{prefix}_Throat{k}", tp, r * splice_k * 1.22, M["whip"], ring=28, flat=0.9))
        pts_all += [(p, er) for p in E[::2]]
    return out, P


def knot_ball_pts(center, R, leads=2, bights=3, tilt=0.85, n=160, rot=0.0):
    """Closed path winding round a sphere of radius R (Turk's-head style, `leads` turns round the axis
    with `bights` up-and-down waves): with a rope of radius ~R/3 along it this reads as a diamond or
    button knot (soft shackle stopper, lanyard knot). Axis is Z; rot turns it about Z."""
    c = Vector(center)
    out = []
    T = 2 * math.pi * leads
    for i in range(n):
        t = T * i / n
        lat = tilt * math.sin(bights / leads * t)
        lon = t + rot
        out.append(c + Vector((math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat))) * R)
    return out


def soft_shackle(prefix, C, r, M, knot_r, eye_len=0.06, eye_w=None, closed_ring=None, lay=None, gap=1.0,
                 knot_rot=0.0, tracer_every=0):
    """Soft shackle lying on the floor: two legs of rope (radius r) side by side along the XY centre line
    C (from the stopper knot to the eye end), an eye at the far end and a diamond-knot ball at the start.
    closed_ring: (center, radius) instead of C lays it closed in a ring with the eye round the knot.
    M needs 'rope'. Returns the objects."""
    out = []
    lay = lay or 14 * r
    if closed_ring:
        (cx, cy), rr = closed_ring
        n = 64
        a0 = math.radians(18)
        C = [Vector((cx + rr * math.cos(a0 + (2 * math.pi - 2 * a0) * i / n),
                     cy + rr * math.sin(a0 + (2 * math.pi - 2 * a0) * i / n), 0)) for i in range(n + 1)]
        knot_at = Vector((cx + rr, cy, 0))
    C = smooth_path(C, r * 0.6)
    knot_at = Vector(C[0]) if not closed_ring else knot_at
    T, _, _ = frames(C)
    legA, legB = [], []
    for p, t in zip(C, T):
        side = Vector((-t.y, t.x, 0)).normalized()
        legA.append(p + side * r * gap)
        legB.append(p - side * r * gap)
    d = (C[-1] - C[-4]).normalized()
    if closed_ring:
        # the eye opens round the knot ball (the closing knot passes through it)
        eye_len = 2 * knot_r + 3 * r
        eye_w = 2 * knot_r + 2.5 * r
    # eye: the legs flare apart into a round crown (no pinch where they meet)
    eye_w = eye_w or 4 * r
    left = Vector((-d.y, d.x, 0))
    cen = C[-1] + d * (eye_len - eye_w / 2)
    loop = [legA[-1] + d * eye_len * 0.25 + left * (eye_w / 2 - r) * 0.45]
    for i in range(13):
        a = math.pi / 2 - math.pi * i / 12
        loop.append(cen + left * math.sin(a) * eye_w / 2 + d * math.cos(a) * eye_w / 2)
    loop.append(legB[-1] + d * eye_len * 0.25 - left * (eye_w / 2 - r) * 0.45)
    path = legA + loop + list(reversed(legB))
    P = settle(smooth_path(path, r * 0.4), r, skip=8 * r)
    out.append(braid_rope(f"{prefix}_Legs", P, r, M["rope"], 12, lay, smooth=False, tracer_every=tracer_every))
    kc = knot_at - (T[0] if not closed_ring else Vector((0, 0, 0))) * knot_r * 0.6
    ball = knot_ball_pts((kc.x, kc.y, knot_r * 1.02), knot_r - r * 0.6, rot=knot_rot)
    out.append(braid_rope(f"{prefix}_Knot", ball, r, M["rope"], 12, lay, closed=True, step=r * 0.25))
    # second pass of the knot, offset, so the ball reads as a dense diamond knot
    ball2 = knot_ball_pts((kc.x, kc.y, knot_r * 1.02), knot_r - r * 0.6, rot=knot_rot + 0.9, tilt=0.7)
    out.append(braid_rope(f"{prefix}_Knot2", ball2, r, M["rope"], 12, lay, closed=True, step=r * 0.25))
    return out


# ---------------------------------------------------------------- folding a flat strip or sheet

def fold_strip(name, L, W, folds, mat, thick, du=0.004, dv=None, bevel=None, uv_scale=1.0):
    """A flat strip L x W (flat coords: u along 0..L, v across -W/2..W/2) lying on the floor, folded
    in order along creases. Each fold is a dict:
        u      crease position (flat u at v = 0)
        ang    crease angle in degrees off square-across (slanted folds turn the next run by 2 x ang)
        r      inner bend radius (the bend sits on top of whatever is already under the crease)
        side   +1 folds the part beyond u (toward L) up and back over; -1 folds the part before u
        drop   optional (depth, start, length): after folding, lower the folded part by `depth`
               from `start` m past the bend over `length` m (a sewn eye tail lying back down)
        vlim   optional (v0, v1): only fold the part of the sheet with v in this range (flat coords)
    Each crease folds only the material beyond it in flat coords; bend radius grows with the layers
    already stacked under it, so stacked plies nest instead of crossing. UVs in metres (u, v).
    Returns the object (solidify `thick`, soft bevel)."""
    dv = dv or min(W / 6, du * 2)
    nu, nv = max(2, int(L / du)), max(2, int(W / dv))
    flat = [(L * i / nu, -W / 2 + W * j / nv) for i in range(nu + 1) for j in range(nv + 1)]
    X = [Vector((u, v, thick / 2)) for u, v in flat]

    def beyond(f, u, v):
        a = math.radians(f.get("ang", 0.0))
        d = (u - f["u"]) * math.cos(a) - v * math.sin(a)
        ok = d * f.get("side", 1) > 0
        if ok and "vlim" in f:
            ok = f["vlim"][0] <= v <= f["vlim"][1]
        return ok

    for f in folds:
        a = math.radians(f.get("ang", 0.0))
        sd = f.get("side", 1)
        # crease in flat coords through (u, 0) along (sin a, cos a); find its world line from two
        # flat points on it, approximated by the nearest vertices' current world positions
        def world_of(u, v):
            i = min(nu, max(0, round(u / L * nu)))
            j = min(nv, max(0, round((v + W / 2) / W * nv)))
            return X[i * (nv + 1) + j]
        c0f = (f["u"] - math.tan(a) * (-W / 2) * 0.0, 0.0)
        p_on0 = world_of(f["u"], 0.0)
        p_on1 = world_of(f["u"] + math.sin(a) * W * 0.4, math.cos(a) * W * 0.4)
        p_bey = world_of(f["u"] + sd * math.cos(a) * W * 0.2, -sd * math.sin(a) * W * 0.2)
        cw = Vector((p_on1.x - p_on0.x, p_on1.y - p_on0.y, 0)).normalized()
        pw = Vector((-cw.y, cw.x, 0))
        if (Vector((p_bey.x - p_on0.x, p_bey.y - p_on0.y, 0))).dot(pw) < 0:
            pw = -pw
        Q = Vector((p_on0.x, p_on0.y, 0))
        sel = [k for k, (u, v) in enumerate(flat) if beyond(f, u, v)]
        if not sel:
            continue
        # stack top near the crease (everything already lying there, folded or not)
        near = [X[k].z for k in range(len(X)) if abs((X[k] - Q).dot(pw)) < f["r"] * 3 + du
                and abs((X[k] - Q).dot(cw)) < W]
        zc = max(near) + f["r"]
        dr = f.get("drop")
        for k in sel:
            p = X[k]
            d = (p - Q).dot(pw)
            rho = max(zc - p.z, 1e-5)
            base = p - pw * d
            if d <= 0:
                continue
            if d < math.pi * rho:
                th = d / rho
                X[k] = base + pw * rho * math.sin(th) + Vector((0, 0, zc - rho * math.cos(th) - p.z))
            else:
                e = d - math.pi * rho
                z = 2 * zc - p.z
                if dr:
                    depth, st, ln = dr
                    t = min(1.0, max(0.0, (e - st) / ln))
                    z -= depth * (3 * t * t - 2 * t * t * t)
                X[k] = base - pw * e + Vector((0, 0, z - p.z))
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    V = [bm.verts.new(p) for p in X]
    for i in range(nu):
        for j in range(nv):
            ids = (i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1)
            fc = bm.faces.new([V[q] for q in ids])
            for lp, q in zip(fc.loops, ids):
                u, v = flat[q]
                lp[uvl].uv = (u * uv_scale, (v + W / 2) * uv_scale)
    ob = S.obj(name, bm, mat)
    so = ob.modifiers.new("Thick", "SOLIDIFY")
    so.thickness = thick
    so.offset = 0.0
    so.use_even_offset = True
    bv = ob.modifiers.new("Soft", "BEVEL")
    bv.width = bevel if bevel is not None else thick * 0.4
    bv.segments = 2
    bv.limit_method = "ANGLE"
    bv.angle_limit = math.radians(50)
    return ob


def flat_to_world(ob, u, v, L, W, du=0.004, dv=None):
    """World position of the strip vertex nearest flat (u, v) on an object made by fold_strip (before
    its modifiers): for placing labels and stitching on a folded strap."""
    dv = dv or min(W / 6, du * 2)
    nu, nv = max(2, int(L / du)), max(2, int(W / dv))
    i = min(nu, max(0, round(u / L * nu)))
    j = min(nv, max(0, round((v + W / 2) / W * nv)))
    return ob.matrix_world @ ob.data.vertices[i * (nv + 1) + j].co


def webbing_roll(name, center, r_in, width, thick, length, mat, a0=0.0, tail=None, gap=0.15, step=0.003):
    """A strap rolled up tight and stood on its edge (roll axis vertical), as straps are sold: an
    Archimedean spiral of `length` m of webbing from r_in outward, `width` tall. tail: optional list of
    XY(Z) points the free end runs to from the outer turn (it twists from on-edge to lying flat).
    Returns the object."""
    cx, cy = center
    pitch = thick * (1 + gap)
    pts, s, th, r = [], 0.0, a0, r_in
    while s < length:
        pts.append(Vector((cx + r * math.cos(th), cy + r * math.sin(th), width / 2)))
        dth = step / max(r, 1e-3)
        th += dth
        r += pitch * dth / (2 * math.pi)
        s += step
    n_roll = len(pts)
    if tail:
        t0 = pts[-1]
        tang = (pts[-1] - pts[-2]).normalized()
        lead = [t0 + tang * 0.02]
        pts_t = smooth_path([t0] + lead + [Vector(p) for p in tail], step)[1:]
        pts += pts_t
    n = len(pts)

    def side(i, p, t):
        if i < n_roll:
            return Vector((0, 0, 1))
        k = min(1.0, (i - n_roll) / max(1, (n - n_roll) * 0.45))
        flat = t.cross(Vector((0, 0, 1)))
        return Vector((0, 0, 1)).lerp(flat.normalized(), k)

    if tail:
        # lower the tail from mid-height of the roll to lying on the floor
        for i in range(n_roll, n):
            k = min(1.0, (i - n_roll) / max(1, (n - n_roll) * 0.45))
            pts[i].z = width / 2 * (1 - k) + (thick / 2 + 0.0003) * k
    return webbing(name, pts, width, thick, mat, side=side, smooth=False, step=step)
