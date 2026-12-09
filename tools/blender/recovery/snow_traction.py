"""Konig XG-12 Pro snow chain (size group 274, for 285/65 R18), hero model
(item: data/items/recovery/snow-traction.json).

From the item and one WebSearch: self-tensioning chain with micro-adjustment, track-cross (diamond)
net, 12 mm clearance, about 10 kg the pair. The pair is the product but the two chains are identical:
one chain is shown, laid out flat as it comes out of the case (DESIGN.md: several units).
Layout sizes are estimates for a 788 mm tyre: rear steel cable hoop in a black plastic sleeve about
660 mm across (closed with a plastic hook), diamond net of 3.6 mm hardened-steel links out to a front
side chain about 340 mm across, with the black self-tensioning unit and its red pull handle on it.

Built from scripted geometry (no free model): every link is a stadium ring (a swept circle) placed
along the net's segments, alternating flat and upright; cable from softgoods.plain_tube. No outside
assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/snow_traction.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math, random
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector, Matrix
import materials as MAT, shapes as S, studio, softgoods as SG
for _m in (MAT, S, studio, SG):
    importlib.reload(_m)

ITEM = "snow-traction"
WD = 0.0036                 # link wire diameter
LL, LW = 0.024, 0.0135      # link outer length and width
PITCH = LL - 2 * WD         # inner length: centre-to-centre of linked links
R_OUT, R_IN = 0.33, 0.17    # rear cable hoop and front side chain radii
N = 12                      # diamonds round the chain


def mats():
    return {
        "steel": MAT.metal("SC_Steel", "#a7aaad", 0.33),
        "cable": MAT.plastic("SC_Sleeve", "#141516", 0.5, 2500, 0.08),
        "tens": MAT.plastic("SC_Tens", "#1a1b1d", 0.45, 3000, 0.1),
        "red": MAT.plastic("SC_Red", "#b5161a", 0.4, 3000, 0.08),
        "hook": MAT.plastic("SC_Hook", "#202123", 0.45, 3000, 0.08),
    }


def link_bm():
    """One stadium link in its local XY plane, long axis X, centred at the origin."""
    r = WD / 2
    a = LW / 2 - r                       # centreline radius of the end bends
    st = LL / 2 - LW / 2                 # half of the straight part
    path = []
    for i in range(10):
        t = -math.pi / 2 + math.pi * i / 9
        path.append(Vector((st + a * math.cos(t), a * math.sin(t), 0)))
    for i in range(10):
        t = math.pi / 2 + math.pi * i / 9
        path.append(Vector((-st + a * math.cos(t), a * math.sin(t), 0)))
    bm = bmesh.new()
    n, ring = len(path), 8
    rows = []
    for i, p in enumerate(path):
        tng = (path[(i + 1) % n] - path[i - 1]).normalized()
        nrm = Vector((0, 0, 1)).cross(tng).normalized()
        rows.append([bm.verts.new(p + (nrm * math.cos(2 * math.pi * k / ring) +
                                       Vector((0, 0, 1)) * math.sin(2 * math.pi * k / ring)) * r) for k in range(ring)])
    for i in range(n):
        for k in range(ring):
            bm.faces.new((rows[i][k], rows[(i + 1) % n][k], rows[(i + 1) % n][(k + 1) % ring], rows[i][(k + 1) % ring]))
    return bm


class Chain:
    """Collects links into one mesh."""
    def __init__(self):
        self.bm = bmesh.new()
        self.tpl = bpy.data.meshes.new("SC_LinkTpl")
        b = link_bm()
        b.to_mesh(self.tpl)
        b.free()
        self.rnd = random.Random(7)

    def add_link(self, c, d, upright):
        d = Vector((d.x, d.y, 0)).normalized()
        side = Vector((-d.y, d.x, 0))
        if upright:
            m = Matrix((d, Vector((0, 0, 1)), side)).transposed()     # link plane vertical
            z = LW / 2 - WD * 0.15
        else:
            m = Matrix((d, side, Vector((0, 0, 1)))).transposed()
            z = WD / 2
        rot = m.to_4x4() @ Matrix.Rotation(self.rnd.uniform(-0.12, 0.12), 4, "X")
        T = Matrix.Translation(Vector((c.x, c.y, z))) @ rot
        tmp = bmesh.new()
        tmp.from_mesh(self.tpl)
        bmesh.ops.transform(tmp, matrix=T, verts=list(tmp.verts))
        me = bpy.data.meshes.new("tmp")
        tmp.to_mesh(me)
        tmp.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)

    def run(self, a, b, sag=0.25, start_upright=False):
        """Links from a to b (XY), with the chain bowing sideways a little (slack)."""
        a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
        L = (b - a).length
        n = max(1, int(L / PITCH))
        d = (b - a).normalized()
        side = Vector((-d.y, d.x, 0))
        bow = sag * PITCH * self.rnd.choice((-1, 1)) * self.rnd.uniform(0.5, 1.0)
        prev = a
        for k in range(n):
            t = (k + 0.5) / n
            c = a + (b - a) * t + side * bow * math.sin(math.pi * t) * n * 0.08
            t2 = (k + 1.0) / n
            nxt = a + (b - a) * t2 + side * bow * math.sin(math.pi * t2) * n * 0.08
            self.add_link(c, nxt - prev, (k % 2 == 1) ^ start_upright)
            prev = nxt
        return n

    def ring(self, r, n_skip=0):
        n = int(2 * math.pi * r / PITCH)
        for k in range(n - n_skip):
            a0 = 2 * math.pi * k / n
            a1 = 2 * math.pi * (k + 1) / n
            c = Vector((r * math.cos((a0 + a1) / 2), r * math.sin((a0 + a1) / 2), 0))
            d = Vector((-math.sin((a0 + a1) / 2), math.cos((a0 + a1) / 2), 0))
            self.add_link(c, d, k % 2 == 1)

    def finish(self, name, mat):
        ob = S.obj(name, self.bm, mat)
        bpy.data.meshes.remove(self.tpl)
        return ob


def torus(name, R, r, loc, mat, axis="Z"):
    bm = bmesh.new()
    segs, ring = 24, 8
    rows = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        c = Vector((R * math.cos(a), R * math.sin(a), 0))
        rows.append([bm.verts.new(c + (c.normalized() * math.cos(2 * math.pi * k / ring) +
                                       Vector((0, 0, 1)) * math.sin(2 * math.pi * k / ring)) * r) for k in range(ring)])
    for i in range(segs):
        for k in range(ring):
            bm.faces.new((rows[i][k], rows[(i + 1) % segs][k], rows[(i + 1) % segs][(k + 1) % ring], rows[i][(k + 1) % ring]))
    ob = S.obj(name, bm, mat)
    ob.location = loc
    if axis == "X":
        ob.rotation_euler = (0, math.radians(90), 0)
    return ob


def build_model():
    S.clear_product()
    M = mats()
    ch = Chain()
    parts = []
    da = 2 * math.pi / N
    R_MID = (R_OUT + R_IN) / 2 + 0.01
    pol = lambda r, a: Vector((r * math.cos(a), r * math.sin(a), 0))
    rj = random.Random(4)
    jit = lambda: Vector((rj.uniform(-0.008, 0.008), rj.uniform(-0.008, 0.008), 0))
    inner = [pol(R_IN, i * da) for i in range(N)]
    mid = [pol(R_MID, (i + 0.5) * da) + jit() for i in range(N)]
    outer = [pol(R_OUT - 0.022, (i + 1) * da) + jit() * 0.5 for i in range(N)]
    for i in range(N):
        ch.run(inner[i], mid[i])
        ch.run(mid[i], inner[(i + 1) % N])
        ch.run(mid[i], outer[i])
        ch.run(outer[i], mid[(i + 1) % N])
        # short link from each outer node to the cable hoop
        ch.run(outer[i], pol(R_OUT - 0.004, (i + 1) * da), sag=0.0)
    # front side chain (leave a gap where the tensioner sits)
    ch.ring(R_IN, n_skip=4)
    parts.append(ch.finish("SC_Chain", M["steel"]))
    # node rings where the diamonds meet
    for i, p in enumerate(mid + outer):
        parts.append(torus(f"SC_Node{i}", 0.0075, WD / 2, (p.x, p.y, WD / 2), M["steel"]))
    # rear cable hoop in its sleeve, open at the closing hook
    gap = math.radians(8)
    cab = [pol(R_OUT, gap / 2 + (2 * math.pi - gap) * k / 120) + Vector((0, 0, 0.0055)) for k in range(121)]
    parts.append(SG.plain_tube("SC_Cable", cab, 0.0055, M["cable"], ring=16, smooth=False))
    a_h = 0.0
    hk = S.obj("SC_CloseHook", S.rbox((0.012, 0.040, 0.012), (0, 0, 0), 0.004, 2, 6), M["hook"])
    hk.location = (R_OUT, 0, 0.006)
    S.soften(hk, 0.002, 3, 30)
    parts.append(hk)
    # self-tensioning unit on the front chain with its red pull handle on a short tension chain
    ang = -2 * PITCH / R_IN
    tc = pol(R_IN, ang)
    tens = S.obj("SC_Tensioner", S.rbox((0.070, 0.030, 0.026), (0, 0, 0.014), 0.008, 2, 8), M["tens"])
    tens.location = (tc.x, tc.y, 0)
    tens.rotation_euler = (0, 0, ang + math.pi / 2)
    S.soften(tens, 0.002, 3, 30)
    parts.append(tens)
    knob = S.obj("SC_TensKnob", S.cyl_bm(0.011, 0.008, (0, 0, 0.031), "Z", 32), M["red"])
    knob.location = (tc.x, tc.y, 0)
    S.soften(knob, 0.0015, 2, 30)
    parts.append(knob)
    ch2 = Chain()
    hand = pol(R_IN - 0.11, ang - 0.25)
    ch2.run(tc + pol(0.04, ang + math.pi), hand, sag=0.6)
    parts.append(ch2.finish("SC_PullChain", M["steel"]))
    grip = S.obj("SC_Pull", S.rbox((0.045, 0.022, 0.016), (0, 0, 0.008), 0.007, 2, 8), M["red"])
    grip.location = (hand.x, hand.y, 0)
    grip.rotation_euler = (0, 0, ang - 0.6)
    S.soften(grip, 0.002, 3, 30)
    parts.append(grip)
    S.group("SC", parts, (0, 0, 0), (0, 0, math.radians(-100)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    studio.frame_camera((0.7, 0.7, 0.03), elev_deg=40)
    studio.fit_frame(0.86, 1.0)      # bounding boxes of the rotated round parts over-estimate the ring
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
