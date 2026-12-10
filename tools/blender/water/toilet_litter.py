"""Coco-fibre litter bricks, hero model (item: data/items/water/toilet-litter.json).

Berger coco-fibre brick for dry toilets, 650 g (item); quantity three bricks, one shown as the rules
ask. Modelled as one compressed coir brick with a kraft paper band, one corner broken off, and a heap of
crumbled loose fibre beside it (the way it is used: crumbled, a handful or two per use). Sizes are
estimates for a 650 g brick: about 200 x 100 x 60 mm. The band print is generic ("COCO FIBRE",
"DRY TOILET LITTER", "650 g"), not the maker's artwork; no logo.

Built from scripted geometry: a subdivided block and a mound displaced with layered noise (pressed
layers on the brick, loose clumps on the heap), scattered crumbs, and loose fibre strands as thin
curves; hygiene.py coir material; soft.py paper. No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/toilet_litter.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math, random
import bpy, bmesh
from mathutils import Vector, noise
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, hygiene as HY
for _m in (MAT, S, studio, SF, HY):
    importlib.reload(_m)

ITEM = "toilet-litter"
R = math.radians
BW, BD, BH = 0.200, 0.100, 0.060


def mats():
    return {
        "coir": HY.coir("TL_Coir", "#80492a", 0.92, 700.0, 1.4),
        "loose": HY.coir("TL_Loose", "#7e4b2a", 0.95, 520.0, 1.6),
        "fibre": MAT.simple("TL_Fibre", MAT.srgb("#8a5a32"), 0.75),
        "fibre_d": MAT.simple("TL_FibreD", MAT.srgb("#4a2c16"), 0.8),
        "kraft": SF.paper("TL_Kraft", "#c9a77a", 0.85, 0.08),
        "ink": MAT.simple("TL_Ink", MAT.srgb("#2a2118"), 0.6),
        "green": MAT.simple("TL_Green", MAT.srgb("#3f6b3a"), 0.6),
    }


def brick(M):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * BW, v.co.y * BD, v.co.z * BH + BH / 2))
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=40, use_grid_fill=True)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-6)
    # broken corner: cut away a rough wedge at the front-right top corner
    cx, cy, cz = BW / 2, -BD / 2, BH
    for v in bm.verts:
        p = v.co
        # soften the box: pull corners in a little (moulded, pressed block)
        ex = max(0.0, abs(p.x) - (BW / 2 - 0.008)) / 0.008
        ey = max(0.0, abs(p.y) - (BD / 2 - 0.008)) / 0.008
        ez = max(0.0, max(p.z - (BH - 0.006), 0.006 - p.z)) / 0.006
        k = (ex * ex + ey * ey + ez * ez) ** 0.5
        if k > 0:
            n = Vector((math.copysign(ex, p.x), math.copysign(ey, p.y), ez * (1 if p.z > BH / 2 else -1)))
            p -= n.normalized() * 0.0022 * min(k, 1.4) ** 2 if n.length > 0 else Vector()
        d = ((p.x - cx) / 0.055) ** 2 + ((p.y - cy) / 0.05) ** 2 + ((p.z - cz) / 0.038) ** 2
        if d < 1.0:
            s = (1.0 - d) ** 0.7
            jag = 0.85 + 0.25 * noise.noise(p * 90.0)
            p.z -= 0.030 * s * jag
            p.x -= 0.010 * s * jag
            p.y += 0.008 * s * jag
    bm.normal_update()
    # pressed layers: noise stretched in plan, fine along the height, displaced along the normal
    for v in bm.verts:
        p = v.co
        a = noise.noise(Vector((p.x * 60, p.y * 60, p.z * 900))) * 0.0009
        b = noise.noise(p * 220.0) * 0.0006
        c = noise.noise(p * 40.0) * 0.0010
        # the broken face is crumbly: much rougher than the pressed faces
        d = ((p.x - BW / 2) / 0.06) ** 2 + ((p.y + BD / 2) / 0.055) ** 2 + ((p.z - BH) / 0.042) ** 2
        e = noise.noise(p * 380.0) * 0.0012 + noise.noise(p * 120.0) * 0.0016 if d < 1.0 else 0.0
        v.co = p + v.normal * (a + b + c + e * max(0.0, 1 - d) ** 0.5)
    ob = S.obj("TL_Brick", bm, M["coir"])
    return ob


def band(M, brick_ob):
    """Kraft paper band round the brick's middle, with a printed front."""
    t = 0.0004
    w = 0.070
    parts = []
    bm = bmesh.new()
    hx, hy = BW / 2 + 0.0008, BD / 2 + 0.0008
    for sx, sy, rot in ((0, -1, 0), (0, 1, 0)):
        pass
    loop = []
    for x, y in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)):
        loop.append((x, y))
    # four flat strips (front, back, ends), each a thin box, so the band wraps the brick
    pieces = [((0, -hy - t / 2, BH / 2), (w, t, BH + 0.002)), ((0, hy + t / 2, BH / 2), (w, t, BH + 0.002)),
              ((0, 0, BH + 0.0006 + t / 2), (w, BD + 0.003, t)), ((0, 0, -t / 2 + 0.0004), (w, BD + 0.003, t))]
    for k, (c, sz) in enumerate(pieces):
        o = S.obj(f"TL_Band{k}", S.box_bm(sz, c), M["kraft"])
        parts.append(o)
    bm.free()
    # the band sits round the short way, at x = -0.040 (clear of the broken corner)
    yf = -hy - t - 0.0002
    texts = [("COCO FIBRE", 0.0072, 0.040, "ink", "arialbd.ttf"), ("DRY TOILET LITTER", 0.0040, 0.030, "ink",
             "arialbd.ttf"), ("650 g", 0.0060, 0.017, "green", "arialbd.ttf")]
    for k, (txt, size, z, mat, font) in enumerate(texts):
        parts.append(S.text(f"TL_T{k}", txt, font, size, (0, yf, z), M[mat], align="CENTER", extrude=0.00005,
                            facing="-Y", valign="CENTER"))
    leaf = S.obj("TL_Leaf", S.cyl_bm(0.0035, 0.0002, (0, yf, 0.050), "Y", 3), M["green"])
    parts.append(leaf)
    g = S.group("TL_BandG", parts, (-0.045, 0, 0))
    return g


def mound(M, center, r, h, seed=4):
    prof = []
    for i in range(25):
        t = i / 24
        rr = r * (1 - t)
        z = h * (1 - (1 - (1 - t) ** 2) ** 0) * 0 + h * math.sin(t * math.pi / 2) ** 1.4
        prof.append((max(rr, 0.0), z))
    prof[-1] = (0.0, h)
    prof.insert(0, (0.0, -0.001))
    prof.insert(1, (r, -0.001))
    bm = S.lathe_bm(prof, (0, 0, 0), 96)
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=1, use_grid_fill=True)
    bm.normal_update()
    off = Vector((seed * 3.1, seed * 1.7, 0))
    for v in bm.verts:
        if v.co.z <= 0.0:
            continue
        p = v.co
        a = noise.noise(p * 70 + off) * 0.006
        b = noise.noise(p * 260 + off) * 0.0018
        c = max(0.0, noise.noise(p * 30 + off)) * 0.006
        v.co = p + v.normal * (a + b + c) * min(1.0, p.z / 0.004)
        v.co.z = max(v.co.z, 0.0)
    ob = S.obj("TL_Heap", bm, M["loose"])
    ob.location = center
    return ob


def crumbs(M, center, r_in, r_out, n, seed=8):
    rnd = random.Random(seed)
    verts, faces = [], []
    t = bmesh.new()
    bmesh.ops.create_icosphere(t, subdivisions=2, radius=1.0)
    tv = [v.co.copy() for v in t.verts]
    tf = [[v.index for v in f.verts] for f in t.faces]
    t.free()
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        rr = r_in + (r_out - r_in) * rnd.random() ** 1.6
        x, y = center[0] + rr * math.cos(a), center[1] + rr * math.sin(a) * 0.8
        s = rnd.uniform(0.0015, 0.0042) * (1.2 - 0.6 * (rr - r_in) / (r_out - r_in))
        sx, sy, sz = s * rnd.uniform(0.8, 1.6), s * rnd.uniform(0.7, 1.3), s * rnd.uniform(0.35, 0.7)
        rot = rnd.uniform(0, 6.28)
        base = len(verts)
        seed_v = Vector((rnd.random() * 50, rnd.random() * 50, 0))
        for c in tv:
            j = 1.0 + 0.35 * noise.noise(c * 2.2 + seed_v)
            px, py, pz = c.x * sx * j, c.y * sy * j, c.z * sz * j
            verts.append((x + px * math.cos(rot) - py * math.sin(rot), y + px * math.sin(rot) + py * math.cos(rot),
                          max(pz + sz * 0.55, 0.0)))
        faces += [[base + i for i in f] for f in tf]
    me = bpy.data.meshes.new("TL_Crumbs")
    me.from_pydata(verts, [], faces)
    me.shade_smooth()
    ob = bpy.data.objects.new("TL_Crumbs", me)
    S.prod_coll().objects.link(ob)
    me.materials.append(M["loose"])
    return ob


def fibres(M, center, r, n, zfn, seed=12, name="TL_Fibres", mat="fibre"):
    """Loose fibre strands lying over the heap: short wavy curves, a few longer ones sticking out."""
    rnd = random.Random(seed)
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.00015
    cu.bevel_resolution = 1
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        rr = r * rnd.random() ** 0.7
        x, y = center[0] + rr * math.cos(a), center[1] + rr * math.sin(a)
        L = rnd.uniform(0.008, 0.030) * (1.6 if rnd.random() < 0.15 else 1.0)
        h = rnd.uniform(0, 2 * math.pi)
        sp = cu.splines.new("NURBS")
        npt = 5
        sp.points.add(npt - 1)
        for i in range(npt):
            t = i / (npt - 1) - 0.5
            px = x + math.cos(h) * L * t + rnd.uniform(-0.002, 0.002)
            py = y + math.sin(h) * L * t + rnd.uniform(-0.002, 0.002)
            pz = zfn(px, py) + rnd.uniform(0.0003, 0.0030) * (1 + 3 * abs(t))
            sp.points[i].co = (px, py, pz, 1)
        sp.use_endpoint_u = True
        sp.order_u = 3
    ob = bpy.data.objects.new(name, cu)
    S.prod_coll().objects.link(ob)
    cu.materials.append(M[mat])
    return ob


def build_model():
    S.clear_product()
    M = mats()
    b = brick(M)
    g = band(M, b)
    S.group("TL_BrickG", [b, g], (-0.055, 0.035, 0), (0, 0, R(12)))
    hc, hr, hh = (0.105, -0.035, 0), 0.070, 0.034
    mound(M, hc, hr, hh)
    crumbs(M, hc[:2], hr * 0.85, hr * 1.35, 70)

    def zfn(x, y):
        d = math.hypot(x - hc[0], y - hc[1]) / hr
        return hh * max(0.0, 1 - d) ** 0.8 if d < 1 else 0.0005
    fibres(M, hc, hr * 1.25, 1300, zfn, 12)
    fibres(M, hc, hr * 1.1, 600, zfn, 13, "TL_FibresD", "fibre_d")


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=28)
    studio.fit_frame(0.70, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
