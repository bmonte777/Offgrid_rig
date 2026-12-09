"""Brettschneider Lodge Terrazzo Black 4 x 3 m box net, hero model (item: data/items/sleep/awning-mosquito-net.json).

From the item: 2.2 m high x 3 m x 4 m set up, packs to 210 x 360 mm, 2.16 kg, black mesh with 240 holes
per square inch (about 1.6 mm cells). Set up it is a room-sized box hung from the awning, far larger
than its bag, so it is shown as packed: the black stuff sack lying on its side with a length of the net
pulled out of the open neck and dropped in loose folds in front of it, so the fine see-through mesh and
its bound edge read. The sack colour and the edge tape are estimates.
No logo.

Built from scripted geometry: sleepbag.stuff_sack for the bag; the net is a sheet dropped onto the floor
and the bag with a short cloth simulation (softgoods.cloth_settle), rendered with packables.netting
(alpha-masked thread grid). No fitting free model.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - terlenka    https://polyhaven.com/a/terlenka     polyester sack weave (UV, metres)

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/awning_mosquito_net.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math, random
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF, sleepbag as SB, packables as PK
for _m in (MAT, S, studio, SG, SF, SB, PK):
    importlib.reload(_m)

ITEM = "awning-mosquito-net"
SD, SH = 0.21, 0.30            # sack diameter, body length (total ~360 with the neck)
NL, NW = 1.25, 1.0             # pulled-out net piece (flat)


def _ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def net_sheet(name, neck, mat, nu=110, nv=90, seed=4):
    """Flat sheet u 0..NL from the neck outward (+X), v across; gathered to a bunch at the neck and
    pleated, held up in the air ready to drop."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.3) for _ in range(4)]
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    grid = []
    for i in range(nu + 1):
        u = NL * i / nu
        g = 0.06 + 0.94 * _ss(0.0, 0.45, u)          # gathered at the neck, spreading out
        row = []
        for j in range(nv + 1):
            v = -NW / 2 + NW * j / nv
            x = neck.x + u * 0.62 + 0.05 * math.sin(v * 9 + ph[0]) * _ss(0.2, 0.6, u)
            y = neck.y + v * g * 0.85 - 0.25 * _ss(0.2, 1.0, u)
            z = neck.z + 0.05 * _ss(0, 0.2, u) + 0.06 * math.sin(2 * math.pi * v / 0.32 + ph[1] + 3 * u) * _ss(0.1, 0.4, u) \
                + 0.03 * math.sin(2 * math.pi * u / 0.45 + ph[2]) * _ss(0.2, 0.5, u) + 0.1 * _ss(0.3, 1.0, u)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            for lp, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uvl].uv = (NL * ii / nu, NW * jj / nv)
    ob = S.obj(name, bm, mat)
    vg = ob.vertex_groups.new(name="Pin")
    vg.add([i * (nv + 1) + j for i in range(3) for j in range(nv + 1)], 1.0, "REPLACE")
    ob["nu"], ob["nv"] = nu, nv
    return ob


def build_model():
    S.clear_product()
    M = {
        "sack": SG.ph_fabric("MN_Sack", "#1a1b1d", "terlenka", tile=0.06, rough=(0.62, 0.82), nor=0.5, sheen=0.15,
                             tint_var=0.08, coat=0.05, spec=0.24),
        "net": PK.netting("MN_Net", "#0d0e0f", cell=0.0016, thread=0.24),
        "tape": SG.webbing_mat("MN_Tape", "#111213", pitch=0.0010, strength=0.3, sheen=0.05),
        "cord": SG.rope_mat("MN_Cord", "#202123", rough=0.7),
        "lock": MAT.plastic("MN_Lock", "#141516", 0.4, 2500, 0.05),
        "btn": MAT.plastic("MN_LockBtn", "#2a2c2e", 0.4, 2500, 0.05),
    }
    sack = SB.stuff_sack("MN_Sack", SD, SH, M["sack"], (-0.35, 0.05, 0), rot_z=math.radians(-15), lie=True,
                         neck_r=0.035, collar=0.035, pleats=11)
    bpy.context.view_layer.update()
    neck = sack.matrix_world @ Vector(sack["neck"])
    net = net_sheet("MN_NetPiece", neck + Vector((-0.02, 0, 0)), M["net"])
    SG.cloth_settle(net, frames=45, colliders=[sack], floor=True, quality=6, mass=0.05, stiff=6.0, bend=0.4,
                    pin_group="Pin", thickness=0.004)
    so = net.modifiers.new("Thick", "SOLIDIFY"); so.thickness = 0.0006; so.offset = 0.0
    # bound edge along the far end of the net
    nu, nv = net["nu"], net["nv"]
    me = net.data
    edge = [net.matrix_world @ me.vertices[nu * (nv + 1) + j].co for j in range(nv + 1)]
    SG.plain_tube("MN_EdgeTape", edge, 0.004, M["tape"], ring=8, flat=0.45)
    # drawcord ends and cord lock at the sack's neck
    tail = [neck + Vector((0.0, 0.03, 0.0)), neck + Vector((0.03, 0.08, -0.06)), neck + Vector((0.05, 0.10, -neck.z + 0.004))]
    SG.plain_tube("MN_CordTail", tail, 0.002, M["cord"], ring=8)
    SB.cord_lock("MN_Lock", tuple(neck + Vector((0.04, 0.09, -neck.z + 0.008))), M["lock"], M["btn"],
                 rot=(math.pi / 2, 0, 0.6))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    build_model()
    studio.frame_camera((1.2, 0.9, 0.25), elev_deg=20)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
