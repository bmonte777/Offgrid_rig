"""Omegon Tent Observatory, hero model (item: data/items/astro/windbreak-shelter.json).

Size from one WebSearch (Astroshop and Telescoop listings): green, 2.8 m base diameter, 1.4 m high,
2.0 m top opening, 4.5 kg. Shown set up: a pop-up ring wall that keeps wind and stray light off the
telescope while the sky stays open through the top hoop, the fabric panels drawn slightly in between
the seams, a darker ground skirt, a zipped door rolled up and tied, peg loops round the base and four
guy lines to pegs. Panel count, door, skirt and guy lines are estimates (the listings show no detail).
No logo.

Built from scripted geometry (a parametric panelled wall, softgoods tubes for seams, hoop and lines).
No fitting free model.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - terlenka    https://polyhaven.com/a/terlenka     polyester tent fabric weave (UV, metres)

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/windbreak_shelter.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF, sleepbag as SB
for _m in (MAT, S, studio, SG, SF, SB):
    importlib.reload(_m)

ITEM = "windbreak-shelter"
RB, RT, HT = 1.40, 1.00, 1.40
NP = 10                         # wall panels
DOOR = math.radians(-60)        # door centre angle
GREEN = "#2f4a2c"


def _ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def r_wall(th, z):
    t = z / HT
    r = RB + (RT - RB) * t
    f = (th * NP / (2 * math.pi)) % 1.0
    pan = (1 - math.cos(2 * math.pi * f)) / 2           # 0 on seams, 1 mid-panel
    r -= 0.07 * pan * math.sin(math.pi * min(1.0, t * 1.05)) ** 0.8
    r += 0.012 * math.sin(3 * th + 7 * t) * math.sin(math.pi * t)
    return r


def door_hole(th, z):
    d = math.atan2(math.sin(th - DOOR), math.cos(th - DOOR))
    w = 0.30 * math.sqrt(max(0.0, 1 - ((z - 0.05) / 1.12) ** 2)) if z > 0.05 else 0.30
    return abs(d) * RB < w and z < 1.17


def wall_bm(nth=900, nz=160):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    lw = bm.verts.layers.float.new("Lining")
    rows = []
    for i in range(nth + 1):
        th = 2 * math.pi * i / nth
        row = []
        for j in range(nz + 1):
            z = HT * j / nz
            r = r_wall(th, z)
            v = bm.verts.new((r * math.cos(th), r * math.sin(th), z))
            v[lw] = _ss(0.16, 0.14, z)
            row.append(v)
        rows.append(row)
    for i in range(nth):
        th = 2 * math.pi * (i + 0.5) / nth
        for j in range(nz):
            z = HT * (j + 0.5) / nz
            if door_hole(th, z):
                continue
            f = bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
            for lp, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uvl].uv = (2 * math.pi * RB * ii / nth, HT * jj / nz)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    return bm


def build_model():
    S.clear_product()
    fab = SG.ph_fabric("WS_Fabric", GREEN, "terlenka", tile=0.12, rough=(0.55, 0.75), nor=0.5, sheen=0.15,
                       tint_var=0.08, coat=0.1, spec=0.28)
    M = {
        "wall": SB.lined(fab, "#1b1c1d", rough=0.7),
        "roll": SG.ph_fabric("WS_Roll", GREEN, "terlenka", tile=0.12, coord="Object", rough=(0.55, 0.75), nor=0.5,
                             sheen=0.15, tint_var=0.08, coat=0.1, spec=0.28),
        "tape": SG.webbing_mat("WS_Tape", "#1c2a1b", pitch=0.0011, strength=0.3, sheen=0.05),
        "hoop": SG.webbing_mat("WS_Hoop", "#161717", pitch=0.0011, strength=0.3, sheen=0.05),
        "line": SG.rope_mat("WS_Line", "#c9c4b5", rough=0.7),
        "peg": MAT.metal("WS_Peg", "#9a9da1", 0.35),
        "zip": MAT.plastic("WS_Zip", "#111213", 0.4, 3000, 0.08),
    }
    parts = []
    wall = S.obj("WS_Wall", wall_bm(), M["wall"])
    so = wall.modifiers.new("Thick", "SOLIDIFY"); so.thickness = 0.0015; so.offset = 0.0
    SF.wrinkle(wall, 0.012, 0.3, 3)
    parts.append(wall)
    # seam tapes up each panel join (skip where the door is cut)
    for k in range(NP):
        th = 2 * math.pi * k / NP
        pts = [((r_wall(th, z) + 0.004) * math.cos(th), (r_wall(th, z) + 0.004) * math.sin(th), z)
               for z in [HT * i / 30 for i in range(31)] if not door_hole(th, z)]
        if len(pts) > 3:
            parts.append(SG.plain_tube(f"WS_Seam{k}", pts, 0.006, M["tape"], ring=8, flat=0.35))
    # top hoop sleeve and bottom hem
    for name, z, rr in (("WS_Hoop", HT, 0.018), ("WS_Hem", 0.01, 0.012)):
        ring = []
        for i in range(181):
            th = 2 * math.pi * i / 180
            if name == "WS_Hem" and door_hole(th, 0.03):
                ring.append(None)
                continue
            ring.append(((r_wall(th, z) + 0.002) * math.cos(th), (r_wall(th, z) + 0.002) * math.sin(th), z))
        segs, cur = [], []
        for p in ring:
            if p is None:
                if cur:
                    segs.append(cur); cur = []
            else:
                cur.append(p)
        if cur:
            segs.append(cur)
        for n_, sg in enumerate(segs):
            if len(sg) > 3:
                parts.append(SG.plain_tube(f"{name}{n_}", sg, rr, M["hoop"], ring=12, smooth=False))
    # door: rolled up over the opening and tied with two toggles
    dz = 1.17
    roll = []
    for i in range(25):
        d = -0.32 + 0.64 * i / 24
        th = DOOR + d / RB
        rr = r_wall(th, dz) + 0.05
        roll.append((rr * math.cos(th), rr * math.sin(th), dz - 0.02))
    parts.append(SG.plain_tube("WS_DoorRoll", roll, 0.05, M["roll"], ring=24, flat=0.8))
    parts[-1].data.materials[0] = M["roll"]
    SF.wrinkle(parts[-1], 0.004, 0.05, 7)
    for sd in (-1, 1):
        th = DOOR + sd * 0.2 / RB
        r0 = r_wall(th, dz + 0.1) + 0.006
        tie = [(r0 * math.cos(th), r0 * math.sin(th), dz + 0.1), ((r0 + 0.07) * math.cos(th), (r0 + 0.07) * math.sin(th), dz),
               ((r0 + 0.03) * math.cos(th), (r0 + 0.03) * math.sin(th), dz - 0.05)]
        parts.append(SG.webbing(f"WS_Tie{sd}", tie, 0.02, 0.0016, M["tape"],
                                side=(-math.sin(th), math.cos(th), 0)))
    # zip along the door edge
    zp = []
    for i in range(61):
        a = math.pi * i / 60
        z = 0.05 + 1.12 * math.sin(a)
        d = -0.30 * math.cos(a)
        th = DOOR + d / RB
        rr = r_wall(th, min(z, 1.16)) + 0.003
        if z <= 1.16:
            zp.append((rr * math.cos(th), rr * math.sin(th), z))
    parts.append(SG.plain_tube("WS_DoorZip", zp, 0.004, M["zip"], ring=8))
    # peg loops and pegs round the base, guy lines from the hoop
    for k in range(NP):
        th = 2 * math.pi * k / NP
        if door_hole(th, 0.03):
            continue
        r0 = r_wall(th, 0.0)
        peg = S.obj(f"WS_Peg{k}", S.cyl_bm(0.003, 0.05, (0, 0, 0.015), "Z", 8), M["peg"])
        peg.location = ((r0 + 0.06) * math.cos(th), (r0 + 0.06) * math.sin(th), 0)
        parts.append(peg)
        loop = [(r0 * math.cos(th), r0 * math.sin(th), 0.02), ((r0 + 0.06) * math.cos(th), (r0 + 0.06) * math.sin(th), 0.012)]
        parts.append(SG.webbing(f"WS_PegLoop{k}", loop, 0.018, 0.0016, M["tape"], side=(-math.sin(th), math.cos(th), 0)))
    for k in range(4):
        th = 2 * math.pi * (k + 0.5) / 4 + 0.2
        r0 = r_wall(th, HT)
        a = (r0 * math.cos(th), r0 * math.sin(th), HT - 0.01)
        b = ((RB + 0.75) * math.cos(th), (RB + 0.75) * math.sin(th), 0.03)
        parts.append(SG.plain_tube(f"WS_Guy{k}", [a, b], 0.0018, M["line"], ring=6, smooth=False))
        pg = S.obj(f"WS_GuyPeg{k}", S.cyl_bm(0.003, 0.08, (0, 0, 0.03), "Z", 8), M["peg"])
        pg.location = (b[0], b[1], 0)
        pg.rotation_euler = (math.radians(-20) * math.cos(th + math.pi / 2), math.radians(20) * math.sin(th + math.pi / 2), 0)
        parts.append(pg)
    S.group("WS", parts, (0, 0, 0), (0, 0, 0))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=2.4)
    # a 2.8 m tent needs a bigger sweep than the default 12 m one (the camera sees past its edges)
    old = bpy.data.objects["Studio_Sweep"]
    bpy.data.objects.remove(old, do_unlink=True)
    studio.build_sweep(width=40.0, depth=24.0, height=16.0, radius=3.0)
    build_model()
    bpy.data.objects["WS"].location.y -= 0.9
    studio.frame_camera((3.4, 3.4, 1.42), elev_deg=20)
    studio.fit_frame(0.80, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
