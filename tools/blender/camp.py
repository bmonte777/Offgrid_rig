"""Camp furniture parts for hero renders (added in Task 12 batch B17).

Hub-and-pole frames of the Helinox type (Chair One, Chair One Mini, Table One), and the fabric slings
and corner pockets that hang on them. Import like the other helpers:

    import camp as CP; importlib.reload(CP)
    CP.pole("Leg", (0, 0, 0.15), (0.24, -0.25, 0), 0.0048, M_alu, joints=(0.5,))
    CP.hub("HubF", (0, 0, 0.15), [d1, d2, d3], M_hub)

What is here:
- `pole` (a straight tube between two points with optional shock-cord joint rings), `end_on_floor`
  (where a leg must end so its rubber cap just touches the floor), `foot_cap` (rubber leg tip),
  `hub` (a moulded hub: rounded core with one socket sleeve per pole).
- `sling` (a fabric seat hung between four corners: edge profile in YZ, half-width and sag functions,
  UVs in metres, optional mesh-panel faces) with `sling_edge_pts` for the binding along its edges, and
  `pocket` (a reinforced corner pocket round a pole tip); tension wrinkles fan out from the corners.
- `chair_one`: a complete Chair One type chair (frame, sling, mesh panels, binding, seams), laid out at
  the full Chair One size and scaled for the Chair One Mini.
- `plywood` (birch plywood: long-grain faces, alternating veneer layers on the cut edges) and
  `board_bm` + `slot_loop` (flat boards with through-holes from a filled 2D curve, no booleans).

Units are metres; front faces -Y; objects go in the "Product" collection through shapes.obj.
"""
import bmesh, math
from mathutils import Vector
import shapes as S
import softgoods as SG


# ---------------------------------------------------------------- poles and hubs

def tube_bm(a, b, r, segs=24, r2=None):
    """Closed cylinder from point a to point b (r2: radius at b)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    q = d.normalized().to_track_quat("Z", "Y")
    bm = S.cyl_bm(r, d.length, (0, 0, 0), "Z", segs, r2)
    for v in bm.verts:
        v.co = q @ (v.co + Vector((0, 0, d.length / 2))) + a
    return bm


def pole(name, a, b, r, mat, joints=(), segs=24, M_joint=None):
    """Aluminium pole a -> b; `joints` are fractions along it where a shock-corded section meets the
    next (a hairline groove ring)."""
    ob = S.obj(name, tube_bm(a, b, r, segs), mat)
    S.sharpen(ob, 40)
    a, b = Vector(a), Vector(b)
    for k, t in enumerate(joints):
        p = a.lerp(b, t)
        d = (b - a).normalized()
        g = S.obj(f"{name}_J{k}", tube_bm(p - d * 0.0006, p + d * 0.0006, r * 1.012, segs), M_joint or mat)
        S.sharpen(g, 40)
    return ob


def end_on_floor(hub, foot_xy, r):
    """Leg tip point above (x, y) so that a cap of radius r on a leg from `hub` just touches z = 0."""
    hub = Vector(hub)
    tip = Vector((foot_xy[0], foot_xy[1], 0.0))
    for _ in range(4):
        d = (tip - hub).normalized()
        tip.z = r * math.sqrt(max(0.0, 1 - d.z * d.z))
    return tip


def foot_cap(name, hub, tip, r, length, mat):
    """Rubber cap over the end of a leg (from hub toward tip), slightly fatter than the pole, with a
    domed end."""
    hub, tip = Vector(hub), Vector(tip)
    d = (tip - hub).normalized()
    q = d.to_track_quat("Z", "Y")
    prof = [(0, -length), (r * 0.92, -length), (r, -length + 0.003), (r, -0.004), (r * 0.9, -0.0008), (r * 0.6, 0.0),
            (0, 0.0)]
    bm = S.lathe_bm(prof, (0, 0, 0), 28)
    for v in bm.verts:
        v.co = q @ v.co + tip
    ob = S.obj(name, bm, mat)
    S.sharpen(ob, 40)
    return ob


def hub(name, center, dirs, mat, core_r=0.016, sock_r=0.0085, sock_len=0.034, flat=0.75):
    """Moulded hub: a slightly flattened rounded core plus one socket sleeve per pole direction."""
    c = Vector(center)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=core_r)
    for v in bm.verts:
        v.co.z *= flat
        v.co += c
    parts = [S.obj(name, bm, mat)]
    for k, d in enumerate(dirs):
        d = Vector(d).normalized()
        prof = [(0, 0.0), (sock_r * 1.08, 0.0), (sock_r * 1.08, sock_len * 0.55), (sock_r, sock_len * 0.62),
                (sock_r * 0.96, sock_len), (0.0, sock_len)]
        sb = S.lathe_bm(prof, (0, 0, 0), 24)
        q = d.to_track_quat("Z", "Y")
        for v in sb.verts:
            v.co = q @ v.co + c
        so = S.obj(f"{name}_S{k}", sb, mat)
        S.sharpen(so, 40)
        parts.append(so)
    return parts


# ---------------------------------------------------------------- fabric

def _profile(edge_yz, n):
    P = SG.smooth_path([(0.0, y, z) for y, z in edge_yz], 0.002)
    P = [Vector(p) for p in P]
    L = SG.path_length(P)
    out, acc = [P[0]], 0.0
    targets = [L * i / n for i in range(1, n)]
    seg_s = [0.0]
    for a, b in zip(P, P[1:]):
        seg_s.append(seg_s[-1] + (b - a).length)
    j = 0
    for t in targets:
        while seg_s[j + 1] < t:
            j += 1
        f = (t - seg_s[j]) / max(seg_s[j + 1] - seg_s[j], 1e-9)
        out.append(P[j].lerp(P[j + 1], f))
    out.append(P[-1])
    return out, L


def sling(name, edge_yz, half_w, sag, mat, nu=36, nv=90, mesh_mat=None, mesh_fn=None, pinch=None, wrinkles=0.0):
    """Fabric sling. `edge_yz`: the side-edge profile in YZ from the front edge to the top edge (front
    -> back). `half_w(v)` and `sag(v)` are functions of v in [0, 1] (arc length fraction): the half
    width and how far the middle hangs below / behind the edges (along the profile normal).
    `pinch(v)` (optional) pulls the side edges in (m) where the fabric is unsupported.
    `mesh_fn(u, v)` -> True picks faces that get `mesh_mat` (see-through side panels).
    `wrinkles` (m): amplitude of tension ripples fanning out from the four corners (taut fabric pulled
    into the pockets), fading over about 15 cm.
    UVs in metres. Returns the object and a function pt(u, v) giving surface points."""
    prof, L = _profile(edge_yz, nv)
    tang = []
    for i in range(len(prof)):
        a, b = prof[max(i - 1, 0)], prof[min(i + 1, len(prof) - 1)]
        tang.append((b - a).normalized())

    def pt(u, v):
        f = v * nv
        i = min(int(f), nv - 1)
        t = f - i
        p = prof[i].lerp(prof[i + 1], t)
        tg = tang[i].lerp(tang[i + 1], t).normalized()
        nrm = Vector((0.0, tg.z, -tg.y))
        hw = half_w(v) - (pinch(v) if pinch else 0.0) * (abs(u) ** 6)
        off = sag(v) * (1 - abs(u) ** 2.6)
        if wrinkles:
            for cu, cv in ((-1, 0), (1, 0), (-1, 1), (1, 1)):
                du, dv = (u - cu) * hw, (v - cv) * L
                r = math.hypot(du, dv)
                ang = math.atan2(dv, du)
                off += wrinkles * math.exp(-r / 0.15) * min(1.0, r / 0.025) * math.sin(ang * 7 + r * 18)
        return Vector((u * hw, p.y, p.z)) + nrm * off

    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    grid = [[bm.verts.new(pt(-1 + 2 * i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            uc, vc = -1 + 2 * (i + 0.5) / nu, (j + 0.5) / nv
            if mesh_fn and mesh_fn(uc, vc):
                f.material_index = 1
            for lp in f.loops:
                vv = lp.vert
                jj = next(k for k in range(j, j + 2) if vv in grid[k])
                ii = grid[jj].index(vv)
                u = -1 + 2 * ii / nu
                lp[uvl].uv = (u * half_w(jj / nv), L * jj / nv)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    ob = S.obj(name, bm, mat)
    if mesh_mat:
        ob.data.materials.append(mesh_mat)
    m = ob.modifiers.new("Thickness", "SOLIDIFY")
    m.thickness = 0.0014
    m.offset = 0.0
    return ob, pt


def sling_edge_pts(pt, n=60):
    """Points round the sling outline (closed): front edge, right side, top edge, left side."""
    out = [pt(-1 + 2 * i / n, 0.0) for i in range(n)]
    out += [pt(1.0, i / n) for i in range(n)]
    out += [pt(1 - 2 * i / n, 1.0) for i in range(n)]
    out += [pt(-1.0, 1 - i / n) for i in range(n)]
    return out


def pocket(name, tip, d, mat, r=0.0115, length=0.05):
    """Reinforced fabric pocket over a pole tip (pole runs along unit vector d into the tip)."""
    d = Vector(d).normalized()
    q = d.to_track_quat("Z", "Y")
    prof = [(0, -length), (r * 0.8, -length), (r, -length + 0.008), (r * 1.04, -0.012), (r * 0.85, 0.002),
            (r * 0.45, 0.007), (0, 0.008)]
    bm = S.lathe_bm(prof, (0, 0, 0), 28)
    for v in bm.verts:
        v.co = q @ v.co + Vector(tip)
    return S.obj(name, bm, mat)


# ---------------------------------------------------------------- Helinox Chair One type

def chair_one(prefix, M, W=0.52, D=0.50, H=0.66, seat_h=0.34, pole_r=0.0048, mesh=True):
    """A Chair One type camp chair: front and rear hubs on a centre pole, two legs and two arms from
    each hub, a sling seat with mesh side panels hung from the four arm tips by corner pockets.
    Geometry is laid out for the full-size Chair One (52 x 50 x 66 cm, seat 34 cm) and scaled to
    W x D x H; seat_h scales the seat profile. M needs: frame, hub, foot, seat, mesh, binding, pocket,
    joint."""
    sx, sy, sz = W / 0.52, D / 0.50, H / 0.66
    ss = seat_h / 0.34

    def P(x, y, z):
        return Vector((x * sx, y * sy, z * sz))

    hf, hr = P(0, -0.095, 0.195), P(0, 0.070, 0.215)
    fc = [Vector((s * 0.226 * sx, -0.205 * sy, 0.372 * ss)) for s in (-1, 1)]       # front seat corners
    bc = [P(s * 0.228, 0.236, 0.664) for s in (-1, 1)]                       # back top corners
    feet_f = [(s * 0.250 * sx, -0.248 * sy) for s in (-1, 1)]
    feet_r = [(s * 0.238 * sx, 0.250 * sy) for s in (-1, 1)]
    cap_r = pole_r * 1.45
    out = []
    # centre pole
    out.append(pole(f"{prefix}_Centre", hf, hr, pole_r, M["frame"]))
    for hubp, tips, feet, tag in ((hf, fc, feet_f, "F"), (hr, bc, feet_r, "R")):
        dirs = [(hr - hf) if tag == "F" else (hf - hr)]
        for k, (fxy, tip) in enumerate(zip(feet, tips)):
            ft = end_on_floor(hubp, fxy, cap_r)
            out.append(pole(f"{prefix}_Leg{tag}{k}", hubp, ft, pole_r, M["frame"], (0.5,), M_joint=M["joint"]))
            out.append(foot_cap(f"{prefix}_Foot{tag}{k}", hubp, ft, cap_r, 0.028 * min(sz, 1.0) + 0.006, M["foot"]))
            dirs.append(ft - hubp)
            arm_end = tip
            out.append(pole(f"{prefix}_Arm{tag}{k}", hubp, arm_end, pole_r, M["frame"],
                            (0.55,) if tag == "R" else (), M_joint=M["joint"]))
            dirs.append(arm_end - hubp)
            out.append(pocket(f"{prefix}_Pocket{tag}{k}", arm_end, arm_end - hubp, M["pocket"],
                              r=0.0115 * min(sx, 1.0) ** 0.5, length=0.05 * min(sz, 1.0) ** 0.5))
        out += hub(f"{prefix}_Hub{tag}", hubp, dirs, M["hub"], core_r=0.016 * min(sx, 1) ** 0.4,
                   sock_r=pole_r * 1.75, sock_len=0.034 * min(sx, 1) ** 0.4)
    # sling: side-edge profile from the front corner, down through the seat, up the back
    z0 = fc[0].z
    edge = [(fc[0].y + 0.004, z0 - 0.004),
            (-0.12 * sy, z0 + 0.002 * sz), (-0.04 * sy, z0 + 0.022 * sz), (0.04 * sy, z0 + 0.060 * sz),
            (0.11 * sy, 0.49 * sz), (0.17 * sy, 0.57 * sz), (bc[0].y - 0.004, bc[0].z - 0.004)]
    hw0, hw1 = abs(fc[0].x) - 0.002, abs(bc[0].x) - 0.002

    def half_w(v):
        return (hw0 + (hw1 - hw0) * v) * (1 - 0.05 * math.sin(math.pi * v))

    def sag(v):
        # deep under the seat, shallower up the back, a little at the front and top edges
        seat = 0.128 * math.exp(-((v - 0.27) / 0.20) ** 2)
        back = 0.050 * math.exp(-((v - 0.66) / 0.22) ** 2)
        return (0.034 + seat + back) * min(sx, sy) * (1 - 0.6 * max(0.0, v - 0.9) / 0.1)

    def mesh_fn(u, v):
        return mesh and abs(u) > 0.60 and 0.40 < v < 0.93

    seat, pt = sling(f"{prefix}_Seat", edge, half_w, sag, M["seat"], mesh_mat=M["mesh"] if mesh else None,
                     mesh_fn=mesh_fn, wrinkles=0.011 * min(sx, 1.0), nu=48, nv=110)
    out.append(seat)
    SG.plain_tube(f"{prefix}_Binding", sling_edge_pts(pt), 0.0036 * min(sx, 1) ** 0.5, M["binding"], closed=True,
                  step=0.003)
    # self-coloured seam where the seat panel meets the backrest panel
    SG.plain_tube(f"{prefix}_CrossSeam", [pt(-0.995 + 1.99 * i / 40, 0.40) for i in range(41)], 0.0017 * min(sx, 1) ** 0.5,
                  M["seat"], step=0.003)
    if mesh:
        for s in (-1, 1):
            seam = [pt(s * 0.60, 0.40 + 0.53 * i / 30) for i in range(31)]
            SG.plain_tube(f"{prefix}_MeshSeam{s}", seam, 0.0022, M["binding"], step=0.003)
            low = [pt(s * (0.60 + 0.40 * i / 12), 0.40) for i in range(13)]
            SG.plain_tube(f"{prefix}_MeshSeamL{s}", low, 0.0022, M["binding"], step=0.003)
            top = [pt(s * (0.60 + 0.40 * i / 12), 0.93) for i in range(13)]
            SG.plain_tube(f"{prefix}_MeshSeamT{s}", top, 0.0022, M["binding"], step=0.003)
    return out, pt


# ---------------------------------------------------------------- plywood

def plywood(name, light="#e2c79e", dark="#c9a577", edge_light="#e8d3b0", edge_dark="#a8865c", ply=0.0016,
            thick_axis="Y", grain_axis="Z", rough=0.5, coat=0.2):
    """Lacquered birch plywood: long-grain faces (materials.wood) and, on the cut edges (faces whose
    object-space normal lies across `thick_axis`), alternating light and dark veneer layers every `ply`
    metres through the thickness. Boards are built with their thickness along `thick_axis` in object
    space and rotated into place afterwards."""
    import materials as MAT
    m = MAT.wood(name, light, dark, rough, grain=40.0, axis=grain_axis, coat=coat)
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    face_src = b.inputs["Base Color"].links[0].from_socket
    geo = n.new("ShaderNodeNewGeometry")
    vt = n.new("ShaderNodeVectorTransform")
    vt.vector_type, vt.convert_from, vt.convert_to = "NORMAL", "WORLD", "OBJECT"
    l.new(geo.outputs["Normal"], vt.inputs["Vector"])
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(vt.outputs["Vector"], sep.inputs["Vector"])
    ab = n.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
    l.new(sep.outputs[thick_axis.upper()], ab.inputs[0])
    edge = n.new("ShaderNodeMath"); edge.operation = "LESS_THAN"; edge.inputs[1].default_value = 0.5
    l.new(ab.outputs[0], edge.inputs[0])
    tc = n.new("ShaderNodeTexCoord")
    sp = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sp.inputs["Vector"])
    mul = n.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = math.pi / ply
    l.new(sp.outputs[thick_axis.upper()], mul.inputs[0])
    sn = n.new("ShaderNodeMath"); sn.operation = "SINE"
    l.new(mul.outputs[0], sn.inputs[0])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = MAT.srgb(edge_dark)
    ramp.color_ramp.elements[1].position = 0.58
    ramp.color_ramp.elements[1].color = MAT.srgb(edge_light)
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -1.0, 1.0
    l.new(sn.outputs[0], mr.inputs["Value"])
    l.new(mr.outputs["Result"], ramp.inputs["Fac"])
    mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"
    l.new(edge.outputs[0], mix.inputs["Factor"])
    l.new(face_src, mix.inputs["A"])
    l.new(ramp.outputs["Color"], mix.inputs["B"])
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


def board_bm(outline, holes=(), thick=0.018, edge_r=0.0015, res=12):
    """Flat board with through-holes, without booleans: a filled 2D curve (outline plus one inner loop per
    hole) extruded to `thick` with rounded edges (edge_r), converted to a mesh. Outline and holes are
    (u, v) points; the board lies in the XZ plane (u -> x, v -> z) with its thickness along Y, centred
    on y = 0, like shapes.profile_bm."""
    import bpy
    cu = bpy.data.curves.new("_board", "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    cu.extrude = thick / 2 - edge_r
    cu.bevel_depth = edge_r
    cu.bevel_resolution = 2
    for loop in [outline] + list(holes):
        sp = cu.splines.new("POLY")
        sp.points.add(len(loop) - 1)
        for p, (u, v) in zip(sp.points, loop):
            p.co = (u, v, 0, 1)
        sp.use_cyclic_u = True
    ob = bpy.data.objects.new("_board", cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    for v in bm.verts:
        x, y, z = v.co
        v.co = Vector((x, z, y))
    bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def slot_loop(cx, cz, w, h, n=8):
    """Closed (u, v) outline of a rounded slot (stadium) w x h centred at (cx, cz), for board_bm holes;
    listed clockwise so it reads as a hole."""
    r = h / 2
    pts = []
    for cxx, a0 in ((cx + w / 2 - r, -90), (cx - w / 2 + r, 90)):
        for i in range(n + 1):
            a = math.radians(a0 + 180 * i / n)
            pts.append((cxx + r * math.cos(a), cz + r * math.sin(a)))
    return pts[::-1]
