"""Shared parts for B19 (showers, toilet and hygiene): oval and round squeeze bottles lofted from
superellipse rings, flip-top and pump-spray caps, prints wrapped onto a curved body by shrinkwrap,
translucent HDPE with liquid inside, and coir (coconut fibre) material.

Units are metres; items stand on the floor (z = 0) with their front toward -Y.
"""
import math, bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S


def ring_at(z, hx, hy, p=0.6, n=64):
    return S.superellipse(0.0, 0.0, hx, hy, n, p, plane="XY", y=z)


def oval_bottle_bm(stations, n=64):
    """Loft a closed bottle from (z, hx, hy, p) stations, bottom to top; ends capped flat. A station
    with hx == hy and p == 1 is round (necks)."""
    rings = [ring_at(z, hx, hy, p, n) for z, hx, hy, p in stations]
    return S.loft_bm(rings)


def bottle_stations(W, D, H, neck_r, neck_h=0.012, base_r=0.006, shoulder=0.22, p=0.62, waist=0.0, n=14):
    """Stations for a flat oval squeeze bottle W x D, body plus shoulder up to height H (neck top),
    with a small rounded foot and an optional waist (fraction of width taken in at mid height)."""
    hx, hy = W / 2, D / 2
    st = []
    # rounded foot
    for i in range(5):
        t = i / 4
        k = 1 - (1 - math.sin(t * math.pi / 2)) * (base_r / min(hx, hy))
        st.append((base_r * (1 - math.cos(t * math.pi / 2)), hx * k, hy * k, p))
    z_sh = (H - neck_h) * (1 - shoulder)
    for i in range(1, n):
        z = base_r + (z_sh - base_r) * i / n
        w = 1 - waist * math.sin(math.pi * i / n)
        st.append((z, hx * w, hy, p))
    # shoulder: blend box-oval into a round neck
    zt = H - neck_h
    for i in range(0, 9):
        t = i / 8
        e = math.sin(t * math.pi / 2)
        st.append((z_sh + (zt - z_sh) * (1 - math.cos(t * math.pi / 2)) ** 0.9,
                   hx + (neck_r - hx) * e ** 1.6, hy + (neck_r - hy) * e ** 1.6, p + (1 - p) * t))
    st.append((H, neck_r, neck_r, 1.0))
    return st


def liquid_bm(stations, fill_z, shrink=0.0012, n=64):
    """Liquid volume inside a lofted bottle, up to fill_z."""
    st = [(z, hx - shrink, hy - shrink, p) for z, hx, hy, p in stations if z <= fill_z]
    st[0] = (st[0][0] + shrink, st[0][1], st[0][2], st[0][3])
    last = st[-1]
    st.append((fill_z, last[1], last[2], last[3]))
    return oval_bottle_bm(st, n)


def flip_cap(name, r, h, z0, M_cap, M_line, hinge_back=True, lip=True, ry=None):
    """Flip-top dispensing cap: a base collar and a lid separated by a fine parting line, a hinge
    bump at the back and a thumb lip at the front."""
    ry = ry or r
    parts = []
    hb = h * 0.55
    base = S.obj(f"{name}_Base", oval_bottle_bm([(z0, r, ry, 0.9), (z0 + hb, r, ry, 0.9)], 48), M_cap)
    lid = S.obj(f"{name}_Lid", oval_bottle_bm([(z0 + hb + 0.0004, r, ry, 0.9), (z0 + h - 0.002, r, ry, 0.9),
                                              (z0 + h - 0.0006, r - 0.0012, ry - 0.0012, 0.9), (z0 + h, r - 0.003,
                                              ry - 0.003, 0.9)], 48), M_cap)
    S.soften(base, 0.0006, 2, 30)
    S.soften(lid, 0.0006, 2, 30)
    line = S.obj(f"{name}_Line", oval_bottle_bm([(z0 + hb - 0.0001, r - 0.0004, ry - 0.0004, 0.9),
                                               (z0 + hb + 0.0005, r - 0.0004, ry - 0.0004, 0.9)], 48), M_line)
    parts += [base, lid, line]
    if lip:
        tl = S.obj(f"{name}_Lip", S.rbox((r * 0.7, 0.0024, 0.0022), (0, -ry - 0.0008, z0 + hb + 0.0016), 0.0008, 1, 4),
                   M_cap)
        parts.append(tl)
    if hinge_back:
        hg = S.obj(f"{name}_Hinge", S.rbox((r * 0.6, 0.0018, 0.004), (0, ry + 0.0004, z0 + hb), 0.0007, 1, 4), M_cap)
        parts.append(hg)
    return parts


def wrap_print(ob, target, offset=0.00025):
    """Stick a flat print (a subdivided plate or text) onto a curved body: shrinkwrap to the nearest
    surface point, so labels follow the bottle's curve."""
    if ob.type == "FONT":
        ob.data.extrude = 0.0
    m = ob.modifiers.new("Wrap", "SHRINKWRAP")
    m.wrap_method = "NEAREST_SURFACEPOINT"
    m.wrap_mode = "OUTSIDE_SURFACE"
    m.target = target
    m.offset = offset
    return ob


def front_plate(name, w, h, loc, mat, cuts=24, facing="-Y", r=0.0):
    """Subdivided flat plate (for wrap_print) facing `facing`; loc is its centre."""
    bm = bmesh.new()
    nx = cuts
    ny = max(2, int(cuts * h / max(w, 1e-6)))
    bmesh.ops.create_grid(bm, x_segments=nx, y_segments=ny, size=0.5)
    for v in bm.verts:
        v.co.x *= w
        v.co.y *= h
    if r > 0:   # trim corners: pull corner verts inward along the diagonal
        for v in bm.verts:
            dx, dy = w / 2 - abs(v.co.x), h / 2 - abs(v.co.y)
            if dx < r and dy < r:
                d = math.hypot(r - dx, r - dy)
                if d > r:
                    s = r / d
                    cx, cy = math.copysign(w / 2 - r, v.co.x), math.copysign(h / 2 - r, v.co.y)
                    v.co.x = cx + (v.co.x - cx) * s
                    v.co.y = cy + (v.co.y - cy) * s
    ob = S.obj(name, bm, mat, smooth=True)
    ob.location = loc
    ob.rotation_euler = S.FACING[facing] if isinstance(facing, str) else facing
    return ob


def hdpe(name, hexcol, rough=0.38, trans=0.35, bump=0.03):
    """Translucent squeeze-bottle polyethylene: frosted, light gets through, fine mould texture."""
    m = MAT.plastic(name, hexcol, rough, 2400, bump, 0.06)
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = 1.52
    b.inputs["Subsurface Weight"].default_value = 0.15
    b.inputs["Subsurface Radius"].default_value = (0.004, 0.004, 0.004)
    return m


def liquid(name, hexcol, rough=0.08):
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    b.inputs["Transmission Weight"].default_value = 0.9
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = 1.34
    return m


def coir(name, hexcol="#7a4a26", rough=0.9, scale=600.0, strength=0.9):
    """Coconut fibre: dark-to-tan stringy fibres in random directions (two stretched noise layers),
    strong bump, slight sheen on the fibres."""
    m, n, l, b = MAT.principled(name)
    tc = n.new("ShaderNodeTexCoord")
    out = []
    for k, (sx, rot) in enumerate(((1.0, (0.3, 0.9, 0.2)), (1.0, (1.1, 0.2, 0.8)))):
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = rot
        mp.inputs["Scale"].default_value = (scale * 0.08, scale * 0.08, scale)
        l.new(tc.outputs["Object"], mp.inputs["Vector"])
        nz = n.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.0
        nz.inputs["Detail"].default_value = 4.0
        nz.inputs["Distortion"].default_value = 0.6
        l.new(mp.outputs["Vector"], nz.inputs["Vector"])
        out.append(nz)
    mx = n.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    l.new(out[0].outputs["Fac"], mx.inputs[0])
    l.new(out[1].outputs["Fac"], mx.inputs[1])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = MAT._col("#2a170b")
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = MAT._col(hexcol)
    e = ramp.color_ramp.elements.new(0.95)
    e.color = MAT._col("#b07a45")
    l.new(mx.outputs["Value"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bp = n.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = 0.0015
    l.new(mx.outputs["Value"], bp.inputs["Height"])
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Sheen Weight"].default_value = 0.3
    return m


def pump_sprayer(name, neck_r, z0, M_collar, M_head, M_hole, M_cap=None, cap_on=False, act_h=0.016, front=(0, -1)):
    """Fine-mist pump spray head on a round neck at height z0: a ribbed screw collar, a round actuator
    with a dished finger pad and a small nozzle hole facing `front` (xy direction), and optionally a
    clear overcap fitted over it. Returns (parts, top_z)."""
    parts = []
    rc = neck_r + 0.0025
    collar = S.obj(f"{name}_Collar", S.lathe_bm([(0, z0), (rc, z0), (rc, z0 + 0.010), (rc - 0.0015, z0 + 0.0115),
                                                 (neck_r * 0.55, z0 + 0.0118), (0, z0 + 0.0118)], (0, 0, 0), 48),
                   M_collar)
    S.soften(collar, 0.0004, 2, 30)
    parts.append(collar)
    for i in range(36):   # collar ribs
        a = 2 * math.pi * i / 36
        rib = S.obj(f"{name}_Rib{i}", S.box_bm((0.0007, 0.0009, 0.0085), (0, 0, 0)), M_collar, smooth=False)
        rib.location = (rc * math.cos(a), rc * math.sin(a), z0 + 0.005)
        rib.rotation_euler = (0, 0, a)
        parts.append(rib)
    stem = S.obj(f"{name}_Stem", S.cyl_bm(0.0018, 0.004, (0, 0, z0 + 0.0135), "Z", 16), M_collar)
    ra = neck_r * 0.82
    za = z0 + 0.0150
    act = S.obj(f"{name}_Act", S.lathe_bm([(0, za), (ra, za), (ra, za + act_h - 0.002), (ra - 0.0015, za + act_h),
                                           (ra * 0.55, za + act_h - 0.0012), (0, za + act_h - 0.0015)], (0, 0, 0), 48),
                M_head)
    S.soften(act, 0.0004, 2, 30)
    fx, fy = front
    hole = S.obj(f"{name}_Nozzle", S.cyl_bm(0.0011, 0.002, (fx * ra, fy * ra, za + act_h * 0.6),
                                             "Y" if fy else "X", 16), M_hole)
    parts += [stem, act, hole]
    top = za + act_h
    if cap_on and M_cap is not None:
        parts.append(overcap(f"{name}_Overcap", rc + 0.0006, top - z0 + 0.004, (0, 0, z0 + 0.001), M_cap))
        top = z0 + 0.001 + top - z0 + 0.004
    return parts, top


def overcap(name, r, h, loc, M, rot=(0, 0, 0)):
    """Clear dust cap (a thin-walled cup with a rounded top), open end at loc."""
    t = 0.0009
    prof = [(r - t, 0), (r, 0), (r, h - 0.003), (r - 0.0012, h - 0.0004), (r - 0.003, h), (0, h), (0, h - t),
            (r - 0.003 - t * 0.5, h - t), (r - t - 0.001, h - 0.0012 - t), (r - t, h - 0.003)]
    ob = S.obj(name, S.lathe_bm(prof, (0, 0, 0), 56, caps=False), M)
    ob.location = loc
    ob.rotation_euler = rot
    return ob
