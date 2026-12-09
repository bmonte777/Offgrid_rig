"""Spares, fittings and workshop consumables for catalogue hero flat-lays (added in Task 12 batch B11).

Generic, unbranded shapes: HDPE fluid jugs with offset necks and carry handles, spin-on oil filter
canisters, hex nuts, bolts and washers, flat rings (crush washers, gaskets, tape cores), tape rolls,
hollow hoses and flat hose coils, worm-drive hose clamps, cable ties, wire spools, compartment
organiser trays and aerosol cans. Import like the other helpers:

    import parts as P; importlib.reload(P)
    P.jug("Oil", 0.11, 0.065, 0.24, (0, 0, 0), M["hdpe"], M["cap"])

Units are metres; parts are built at the origin and placed with a group (shapes.group), lying or
standing on the floor at z = 0. Objects go in the "Product" collection through shapes.obj.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix
import shapes as S
import materials as MAT
import soft as SF


def _place(bm, rot=(0, 0, 0), loc=(0, 0, 0)):
    m = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") \
        @ Matrix.Rotation(rot[0], 4, "X")
    bmesh.ops.transform(bm, matrix=m, verts=list(bm.verts))
    return bm


def ring_bm(r_out, r_in, t, center=(0, 0, 0), segs=48, round_=0.0):
    """Flat annulus (washer, gasket, tape core) lying in XY, bottom at center z. round_ (0..1)
    swells the outer rim into a half-round profile (O-ring, rubber gasket)."""
    if round_:
        prof = [(r_in, 0.0)]
        rm = t / 2
        for i in range(9):
            a = -math.pi / 2 + math.pi * i / 8
            prof.append((r_out - rm * round_ + rm * round_ * math.cos(a), rm + rm * math.sin(a)))
        prof.append((r_in, t))
    else:
        prof = [(r_in, 0.0), (r_out, 0.0), (r_out, t), (r_in, t)]
    bm = bmesh.new()
    rings = [[bm.verts.new((center[0] + r * math.cos(2 * math.pi * i / segs),
                            center[1] + r * math.sin(2 * math.pi * i / segs), center[2] + z))
              for i in range(segs)] for r, z in prof]
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def ring(name, r_out, r_in, t, loc, mat, rot=(0, 0, 0), segs=48, round_=0.0):
    ob = S.obj(name, _place(ring_bm(r_out, r_in, t, (0, 0, 0), segs, round_), rot, loc), mat)
    S.sharpen(ob, 40)
    return ob


# ---------------------------------------------------------------- containers

def jug(name, w, d, h, loc, M_body, M_cap, rot_z=0.0, neck_r=0.016, neck_at=(-0.42, -0.30), handle=True,
        shoulder=0.24, cap_h=0.024, p=0.32):
    """Generic HDPE fluid jug standing on the floor: boxy body (superellipse sections, p<1 boxier)
    lofted into a sloped shoulder that ends in an offset round neck, a ribbed cap and an integral
    carry handle arching over the back of the shoulder. neck_at = neck centre as fractions of the
    half width/depth. Returns (body, group); the front face (-Y) is flat between y=-d/2 corners."""
    hx, hy = w / 2, d / 2
    nx, ny = neck_at[0] * hx, neck_at[1] * hy
    zb = h - cap_h - 0.014 - shoulder * h        # top of the straight body
    zn = h - cap_h - 0.014                        # neck base
    n = 64
    rings = []
    for z, f in ((0.0, 0.955), (0.0025, 0.99), (0.008, 1.0)):
        rings.append([(x * f, y * f, z) for x, y, _ in S.superellipse(0, 0, hx, hy, n, p, "XY")])
    rings.append([(x, y, zb) for x, y, _ in S.superellipse(0, 0, hx, hy, n, p, "XY")])
    for k in range(1, 9):
        t = k / 8
        e = 1 - (1 - t) ** 1.6                     # shoulder rounds over, then runs into the neck
        cx, cy = nx * e, ny * e
        ax, ay = hx + (neck_r * 1.15 - hx) * e, hy + (neck_r * 1.15 - hy) * e
        pp = p + (1.0 - p) * e
        z = zb + (zn - zb) * math.sin(t * math.pi / 2)
        rings.append([(x, y, z) for x, y, _ in S.superellipse(cx, cy, ax, ay, n, pp, "XY")])
    body = S.obj(f"{name}_Body", S.loft_bm(rings), M_body)
    neck = S.obj(f"{name}_Neck", S.lathe_bm([(0, -0.002), (neck_r, -0.002), (neck_r, 0.012), (neck_r * 1.12, 0.012),
                                               (neck_r * 1.12, 0.014), (0, 0.014)], (nx, ny, zn), 40), M_body)
    cap = S.obj(f"{name}_Cap", S.lathe_bm([(0, 0.0), (neck_r * 1.18, 0.0), (neck_r * 1.18, cap_h - 0.002),
                                             (neck_r * 1.1, cap_h), (0, cap_h)], (nx, ny, zn + 0.013), 48), M_cap)
    S.soften(cap, 0.0008, 2, 30)
    S.sharpen(neck, 40)
    parts = [body, neck, cap]
    # cap ribs
    for i in range(24):
        a = 2 * math.pi * i / 24
        rb = S.box_bm((0.0012, 0.0014, cap_h * 0.75), (0, 0, 0))
        _place(rb, (0, 0, a), (nx + neck_r * 1.18 * math.cos(a), ny + neck_r * 1.18 * math.sin(a),
                               zn + 0.013 + cap_h * 0.45))
        parts.append(S.obj(f"{name}_Rib{i}", rb, M_cap))
    if handle:
        hxp = hx * 0.38
        y0, y1 = ny * 0.2 + hy * 0.15, hy * 0.92
        za, zt = zb + (zn - zb) * 0.55, zn + 0.004
        pts = [(hxp, y0, za - 0.004), (hxp, y0 + 0.004, zt - 0.006), (hxp, (y0 + y1) / 2, zt + 0.002),
               (hxp, y1 - 0.004, zt - 0.010), (hxp, y1, zb + 0.004)]
        hd = S.tube(f"{name}_Handle", pts, 0.0085, M_body, res=16, bevel_res=6)
        parts.append(hd)
    g = S.group(name, parts, loc, (0, 0, rot_z))
    return body, g


def front_label(name, w, h, zc, d, mat, x=0.0, r=0.002):
    """Print on a jug's flat front face (y = -d/2), centred at height zc."""
    return S.plate(name, w, h, (x, -d / 2 - 0.0002, zc), mat, facing="-Y", thick=0.0002, r=r)


def band_label(name, rad, h, z0, mat, arc_deg=200, a0_deg=0.0, cx=0.0, cy=0.0):
    """Label wrapped round a vertical cylinder of radius rad (bottles, cans), from z0 up h."""
    w = rad * math.radians(arc_deg)
    pl = S.plate(name, w, h, (cx, cy - rad - 0.00025, z0 + h / 2), mat, facing="-Y", thick=0.00015)
    return S.wrap_cyl(pl, rad + 0.00025, cx, cy, a0_deg, max_edge=0.003)


def spray_can(name, r, h, loc, M_can, M_cap, M_valve, rot=(0, 0, 0)):
    """Aerosol can (penetrant, lubricant): tinplate body with domed top, valve cup and a cap."""
    prof = [(0, 0.0), (r * 0.86, 0.0), (r * 0.93, 0.0025), (r, 0.006), (r, h - 0.020), (r * 0.97, h - 0.016),
            (r * 0.62, h - 0.006), (r * 0.40, h - 0.003), (r * 0.40, h), (0, h)]
    can = S.obj(f"{name}_Can", S.lathe_bm(prof, (0, 0, 0), 48), M_can)
    vc = S.obj(f"{name}_Valve", S.lathe_bm([(0, h), (r * 0.36, h), (r * 0.36, h + 0.004), (0.003, h + 0.004),
                                              (0.003, h + 0.011), (0, h + 0.011)], (0, 0, 0), 32), M_valve)
    act = S.obj(f"{name}_Act", S.rbox((0.014, 0.014, 0.010), (0, 0, h + 0.014), 0.004, 2, 4), M_cap)
    S.soften(act, 0.0008, 2, 30)
    tube = S.obj(f"{name}_Straw", S.cyl_bm(0.0011, 0.090, (0.028, -0.0, h + 0.016), "X", 10), M_cap)
    S.sharpen(can, 40)
    return S.group(name, [can, vc, act, tube], loc, rot)


# ---------------------------------------------------------------- filters

def spin_filter(name, r, h, loc, M_can, M_plate, M_gasket, M_hole, base_up=True, rot_z=0.0):
    """Spin-on oil filter: drawn steel can with a rounded closed end and rolled seam, a base plate
    with a threaded centre boss, a ring of inlet holes and a moulded rubber gasket. base_up shows the
    plate and gasket (the canister stands on its closed end)."""
    can = S.obj(f"{name}_Can", S.lathe_bm([(0, 0.0), (r * 0.80, 0.0), (r * 0.94, 0.003), (r * 0.99, 0.009),
                                             (r, 0.015), (r, h - 0.007), (r * 1.025, h - 0.006),
                                             (r * 1.03, h - 0.002), (r * 0.96, h), (0, h)], (0, 0, 0), 64), M_can)
    plate = S.obj(f"{name}_Plate", S.lathe_bm([(0, h), (r * 0.93, h), (r * 0.93, h + 0.0015), (r * 0.64, h + 0.0025),
                                                 (r * 0.30, h + 0.0025), (r * 0.26, h + 0.0045), (0, h + 0.0045)],
                                                (0, 0, 0), 64), M_plate)
    gasket = S.obj(f"{name}_Gasket", ring_bm(r * 0.86, r * 0.70, 0.0055, (0, 0, h + 0.0012), 64, round_=0.7),
                   M_gasket)
    boss = S.obj(f"{name}_Boss", ring_bm(r * 0.26, r * 0.17, 0.0012, (0, 0, h + 0.0045), 48), M_plate)
    hole = S.obj(f"{name}_Bore", S.cyl_bm(r * 0.172, 0.0004, (0, 0, h + 0.0047), "Z", 40), M_hole)
    parts = [can, plate, gasket, boss, hole]
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.2
        parts.append(S.obj(f"{name}_In{i}", S.cyl_bm(r * 0.07, 0.0004, (r * 0.46 * math.cos(a), r * 0.46 * math.sin(a),
                                                                       h + 0.0024), "Z", 20), M_hole))
    for o in (can, plate, boss):
        S.sharpen(o, 40)
    if not base_up:
        for o in parts:
            o.rotation_euler = (math.pi, 0, 0)
            o.location.z = h + 0.0045
    return S.group(name, parts, loc, (0, 0, rot_z))


def pleats_bm(w, d, h, n, center=(0, 0, 0)):
    """Pleated filter media block: a zig-zag sheet across X with pleats running along Y."""
    bm = bmesh.new()
    rows = []
    for i in range(2 * n + 1):
        x = -w / 2 + w * i / (2 * n)
        z = h if i % 2 else 0.0
        rows.append((bm.verts.new((center[0] + x, center[1] - d / 2, center[2] + z)),
                     bm.verts.new((center[0] + x, center[1] + d / 2, center[2] + z))))
    for (a0, a1), (b0, b1) in zip(rows, rows[1:]):
        bm.faces.new((a0, b0, b1, a1))
    return bm


def panel_filter(name, w, d, h, loc, M_media, M_frame, rot=(0, 0, 0), pleat_pitch=0.006, frame_w=0.008):
    """Flat panel air filter: pleated media inside a moulded rubber/urethane frame with a seal lip."""
    n = int((w - 2 * frame_w) / pleat_pitch / 2)
    med = S.obj(f"{name}_Media", pleats_bm(w - 2 * frame_w, d - 2 * frame_w, h * 0.92, n, (0, 0, h * 0.04)), M_media)
    sm = med.modifiers.new("Thick", "SOLIDIFY")
    sm.thickness = 0.0005
    fr = S.obj(f"{name}_Frame", S.rbox((w, d, h * 0.42), (0, 0, h * 0.21), 0.004, 2, 4), M_frame)
    S.cut(fr, S.box_bm((w - 2 * frame_w, d - 2 * frame_w, h), (0, 0, h * 0.21)), f"{name}_FrameCut")
    lip = S.obj(f"{name}_Lip", S.rbox((w + 0.010, d + 0.010, 0.003), (0, 0, h * 0.42 - 0.0015), 0.006, 2, 4), M_frame)
    S.cut(lip, S.box_bm((w - 2 * frame_w, d - 2 * frame_w, 0.02), (0, 0, h * 0.4)), f"{name}_LipCut")
    S.soften(lip, 0.0008, 2, 30)
    ends = []
    for sy in (-1, 1):   # end walls that close the pleat ends
        ends.append(S.obj(f"{name}_End{sy}", S.box_bm((w - 2 * frame_w, 0.0015, h * 0.92),
                                                      (0, sy * (d / 2 - frame_w - 0.00075), h * 0.5)), M_frame))
    return S.group(name, [med, fr, lip] + ends, loc, rot)


# ---------------------------------------------------------------- hardware

def nut(name, af, h, loc, M, M_hole=None, rot=(0, 0, 0), bore=None, flange=0.0):
    """Hex nut (af = across flats) with a chamfered top, a dark threaded bore and an optional
    washer flange (flange = extra radius)."""
    rc = af / 2 / math.cos(math.radians(30))
    bore = bore or af * 0.36
    body = S.obj(f"{name}_Hex", S.cyl_bm(rc, h, (0, 0, h / 2 + (0.0012 if flange else 0)), "Z", 6), M)
    S.cut(body, S.cyl_bm(bore, h * 3, (0, 0, h / 2), "Z", 32), f"{name}_HexBore")
    # chamfer both faces with an intersect cone
    cone = S.lathe_bm([(0, -0.001), (af / 2 * 0.97 + h * 0.6, -0.001), (af / 2 * 0.97, h * 0.18), (af / 2 * 0.97, h * 0.82),
                       (af / 2 * 0.97 + h * 0.6, h + 0.001), (0, h + 0.001)],
                      (0, 0, 0.0012 if flange else 0), 48)
    S.cut(body, cone, f"{name}_Cham", op="INTERSECT")
    parts = [body]
    if flange:
        fl = S.obj(f"{name}_Fl", ring_bm(af / 2 + flange, bore, 0.0014, (0, 0, 0), 48), M)
        S.soften(fl, 0.0004, 2, 30)
        parts.append(fl)
    if M_hole:
        parts.append(S.obj(f"{name}_BoreIn", S.cyl_bm(bore * 0.98, h * 0.9, (0, 0, h / 2), "Z", 32), M_hole))
    return S.group(name, parts, loc, rot)


def bolt(name, d, length, loc, M_head, M_thread, rot=(0, 0, 0), af=None, head_h=None, thread_len=None,
         flange=False):
    """Hex-head bolt lying along +X from its head at the origin (rot to place). M_thread should be a
    materials.threaded() material with axis 'X'."""
    af = af or d * 1.6
    head_h = head_h or d * 0.65
    rc = af / 2 / math.cos(math.radians(30))
    hd = S.obj(f"{name}_Head", S.cyl_bm(rc, head_h, (-head_h / 2, 0, 0), "X", 6), M_head)
    # chamfer the top of the head: intersect with a cone
    S.cut(hd, S.cyl_bm(af / 2 * 0.9, head_h * 1.5, (-head_h / 2, 0, 0), "X", 48, r2=rc * 1.2),
          f"{name}_HeadCh", op="INTERSECT")
    parts = [hd]
    if flange:
        parts.append(S.obj(f"{name}_Fl", S.cyl_bm(af * 0.62, d * 0.12, (-d * 0.06, 0, 0), "X", 48), M_head))
    tl = thread_len or length
    if tl < length:
        parts.append(S.obj(f"{name}_Shank", S.cyl_bm(d / 2, length - tl, ((length - tl) / 2, 0, 0), "X", 32), M_head))
    th = S.obj(f"{name}_Thread", S.cyl_bm(d / 2 * 0.97, tl, (length - tl / 2, 0, 0), "X", 32), M_thread)
    tip = S.obj(f"{name}_Tip", S.cyl_bm(d / 2 * 0.97, d * 0.12, (length + d * 0.06, 0, 0), "X", 32, r2=d / 2 * 0.75),
                M_head)
    parts += [th, tip]
    for o in parts:
        S.sharpen(o, 40)
    g = S.group(name, parts, (loc[0], loc[1], loc[2] + rc * math.cos(math.radians(30))), rot)
    return g


def washer(name, r_out, r_in, t, loc, M, rot=(0, 0, 0)):
    ob = ring(name, r_out, r_in, t, (0, 0, 0), M)
    S.soften(ob, min(0.0003, t * 0.3), 2, 30)
    return S.group(name + "_G", [ob], loc, rot)


# ---------------------------------------------------------------- tape, hose, ties, wire

def tape_roll(name, r_out, r_in, w, loc, M_tape, M_core, rot=(0, 0, 0), core_t=0.002, tail=0.0):
    """Roll of tape lying flat (axis Z): tape annulus on a card or plastic core. `tail` peels a short
    loose end off the outside along +X."""
    tp = S.obj(f"{name}_Tape", ring_bm(r_out, r_in + core_t, w, (0, 0, 0), 96), M_tape)
    S.soften(tp, 0.0004, 2, 30)
    co = S.obj(f"{name}_Core", ring_bm(r_in + core_t, r_in, w * 1.02, (0, 0, -w * 0.01), 64), M_core)
    S.soften(co, 0.0003, 2, 30)
    parts = [tp, co]
    if tail:
        pts = [(0.0, -r_out, w / 2), (tail * 0.5, -r_out - 0.0015, w / 2 - 0.0005), (tail, -r_out - 0.004, w / 2 - 0.002)]
        t = SF.ribbon(f"{name}_Tail", pts, w * 0.98, 0.0003, M_tape, side=(0, 0, 1))
        parts.append(t)
    return S.group(name, parts, (loc[0], loc[1], loc[2] + w * 0.01), rot)


def hose(name, pts, r_out, r_in, mat, smooth_pts=True, res=12):
    """Hollow hose (open ends show the wall) along pts."""
    t = S.tube(name, pts, r_out, mat, smooth_pts=smooth_pts, res=res, bevel_res=6)
    t.data.use_fill_caps = False
    sm = t.modifiers.new("Wall", "SOLIDIFY")
    sm.thickness = r_out - r_in
    sm.offset = 1.0
    sm.use_even_offset = True
    return t


def coil_pts(center, r0, turns, r_hose, start_deg=0.0, lead_in=0.0, lead_out=0.0, gap=0.0004, wobble=0.004, z=None):
    """Points for a hose laid in a flat coil (a spiral, each turn beside the last, resting on the
    floor at z = r_hose), with optional straight tails off the inner and outer ends along +X."""
    z = r_hose if z is None else z
    out = []
    n = max(8, int(turns * 18))
    for i in range(n + 1):
        t = i / n
        a = math.radians(start_deg) + t * turns * 2 * math.pi
        r = r0 + t * turns * (2 * r_hose + gap) + wobble * math.sin(a * 3 + 1.3)
        out.append((center[0] + r * math.cos(a), center[1] + r * math.sin(a), z))
    if lead_out:
        p, q = Vector(out[-1]), Vector(out[-2])
        dv = (p - q).normalized()
        out.append(tuple(p + dv * lead_out * 0.5))
        out.append(tuple(p + dv * lead_out))
    return out


def worm_clamp(name, r, w, loc, M_band, M_screw, rot=(0, 0, 0)):
    """Stainless worm-drive hose clamp lying flat (axis Z): perforated band with an overlap, the
    housing and the screw with its slotted hex head."""
    band = S.obj(f"{name}_Band", ring_bm(r + 0.0006, r, w, (0, 0, 0), 64), M_band)
    S.soften(band, 0.0002, 2, 30)
    parts = [band]
    for i in range(18):   # slots on the band
        a = math.radians(30 + i * 17)
        sl = S.box_bm((0.0006, 0.0007, w * 0.45), (0, 0, 0))
        _place(sl, (0, 0, a), ((r + 0.00065) * math.cos(a), (r + 0.00065) * math.sin(a), w / 2))
        parts.append(S.obj(f"{name}_Sl{i}", sl, M_screw))
    hs = S.obj(f"{name}_House", S.rbox((w * 1.3, 0.004, w * 1.15), (0, -r - 0.002, w / 2), 0.001, 0, 3), M_band)
    S.soften(hs, 0.0003, 2, 30)
    sc = S.obj(f"{name}_Screw", S.cyl_bm(0.0022, w * 1.6, (w * 0.95, -r - 0.0025, w / 2), "X", 6), M_screw)
    S.soften(sc, 0.0003, 2, 30)
    parts += [hs, sc]
    for o in (band,):
        S.sharpen(o, 40)
    return S.group(name, parts, loc, rot)


def cable_tie(name, length, width, loc, M, rot_z=0.0, curl=0.0):
    """Unused cable tie lying flat along +X: strap with a square head at the origin end. curl bends
    the tail up a little (a loose tie never lies dead flat)."""
    pts = []
    n = 12
    for i in range(n + 1):
        t = i / n
        pts.append((0.004 + t * length, curl * math.sin(t * math.pi) * 0.3, 0.0006 + curl * t * t))
    st = SF.ribbon(f"{name}_Strap", pts, width, 0.0011, M, side=(0, 1, 0))
    hd = S.obj(f"{name}_Head", S.rbox((0.0055, width * 1.5, 0.0040), (0.0018, 0, 0.0020), 0.0006, 0, 3), M)
    S.soften(hd, 0.0003, 2, 30)
    return S.group(name, [st, hd], loc, (0, 0, rot_z))


def wire_coil(name, r, turns, wire_r, loc, M, rot=(0, 0, 0), spread=0.004):
    """Loose coil of wire lying flat (tie wire, cord): loops of nearly the same radius, slightly
    offset so they read as separate turns."""
    pts = []
    n = int(turns * 36)
    for i in range(n + 1):
        t = i / n
        a = t * turns * 2 * math.pi
        rr = r + spread * math.sin(a * 0.37 + 0.8)
        cx = spread * 0.6 * math.cos(t * 5.1)
        cy = spread * 0.6 * math.sin(t * 4.3)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a), wire_r + (wire_r * 1.6) * (0.5 + 0.5 * math.sin(a * 1.7))))
    t = S.tube(name, pts, wire_r, M, smooth_pts=True, res=4, bevel_res=2)
    return S.group(name + "_G", [t], loc, rot)


def spool(name, r_flange, r_wound, r_core, w, loc, M_spool, M_wire, rot=(0, 0, 0)):
    """Wire spool lying flat: two flanges, a core and the wound wire (a ridged cylinder)."""
    parts = []
    for z in (0.0, w - 0.0015):
        f = S.obj(f"{name}_Fl{int(z * 1e4)}", ring_bm(r_flange, r_core * 0.55, 0.0015, (0, 0, z), 64), M_spool)
        S.soften(f, 0.0004, 2, 30)
        parts.append(f)
    wd = S.obj(f"{name}_Wire", ring_bm(r_wound, r_core, w - 0.003, (0, 0, 0.0015), 64), M_wire)
    parts.append(wd)
    return S.group(name, parts, loc, rot)


def organiser(name, size, cols, rows, loc, M_box, rot_z=0.0, wall=0.0018):
    """Open compartment organiser tray (lid off): a box with a grid of divider walls. Returns
    (group, list of cell centres in local coordinates)."""
    w, d, h = size
    box = S.obj(f"{name}_Box", S.rbox((w, d, h), (0, 0, h / 2), 0.004, 2, 4), M_box)
    S.cut(box, S.rbox((w - 2 * wall, d - 2 * wall, h), (0, 0, h / 2 + wall), 0.003, 2, 4), f"{name}_Hollow")
    S.soften(box, 0.0006, 2, 30)
    parts = [box]
    cw, cd = (w - 2 * wall) / cols, (d - 2 * wall) / rows
    for i in range(1, cols):
        x = -w / 2 + wall + i * cw
        parts.append(S.obj(f"{name}_DX{i}", S.box_bm((wall * 0.7, d - 2 * wall, h * 0.88), (x, 0, h * 0.44 + wall / 2)),
                           M_box))
    for j in range(1, rows):
        y = -d / 2 + wall + j * cd
        parts.append(S.obj(f"{name}_DY{j}", S.box_bm((w - 2 * wall, wall * 0.7, h * 0.88), (0, y, h * 0.44 + wall / 2)),
                           M_box))
    cells = [(-w / 2 + wall + (i + 0.5) * cw, -d / 2 + wall + (j + 0.5) * cd) for j in range(rows) for i in range(cols)]
    g = S.group(name, parts, loc, (0, 0, rot_z))
    return g, cells, (cw, cd)


def ribbed_rubber(name, hexcol="#1a1a1b", pitch=0.0035, axis="Z", rough=0.7, strength=0.8):
    """Rubber with parallel V-ribs as a bump along `axis` (poly-V belt ribs, ribbed hose)."""
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    b.inputs["Roughness"].default_value = rough
    tc = n.new("ShaderNodeTexCoord")
    wave = n.new("ShaderNodeTexWave")
    wave.bands_direction = axis
    wave.wave_profile = "TRI"
    wave.inputs["Scale"].default_value = 0.6283 / pitch
    l.new(tc.outputs["Object"], wave.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = pitch * 0.4
    l.new(wave.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def tinted_plastic(name, hexcol, rough=0.25, trans=0.55):
    """Translucent coloured moulding (blade-fuse bodies, strainer bowls)."""
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["IOR"].default_value = 1.5
    return m
