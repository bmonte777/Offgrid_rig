"""ARB Tree Trunk Protector 75 mm x 3 m, 12,000 kg, hero model
(item: data/items/recovery/tree-trunk-protector.json).

Size from the item: 75 mm wide, 3,000 mm long, 1.2 kg. Built as black heavy polyester webbing about
4 mm thick (double ply) with a flat sewn eye at each end (about 220 mm sewn tail, box-and-cross
stitched in orange thread) and a white rating label on one tail. No logo. Colour of the stitching and
label are estimates. Shown laid flat and partly folded: Z-folded in three runs with an eye at each end,
one eye on the floor, one on top (DESIGN.md soft goods).

Built from scripted geometry (no fitting free model): the whole strap is one flat strip folded with
softgoods.fold_strip (two eye folds whose sewn tails drop back onto the strap, two slanted Z-folds so
the runs fan out), with softgoods.webbing_mat ribs.
No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/tree_trunk_protector.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF
for _m in (MAT, S, studio, SG, SF):
    importlib.reload(_m)

ITEM = "tree-trunk-protector"
W, T = 0.075, 0.004
RF = T * 0.8            # fold radius between stacked runs
RE = 0.009              # eye crown radius (the loop stays a little open)


def mats():
    return {
        "web": SG.webbing_mat("TP_Web", "#141517", pitch=0.0019, rough=0.82, sheen=0.25, strength=0.4),
        "thread": SG.webbing_mat("TP_Thread", "#d4520f", pitch=0.0006, rough=0.6, sheen=0.4, strength=0.2),
        "label": SF.paper("TP_Label", "#ecebe6", rough=0.55, bump=0.03),
        "ink": MAT.simple("TP_Ink", MAT.srgb("#1a1a1a"), 0.6),
    }


LEN = 3.0
EYE = 0.24          # eye: fold-back length including the sewn tail
FOLDS = [
    # eye A: the start folds back over the first run, tail lying back down onto it
    {"u": EYE, "side": -1, "r": RE, "drop": (2 * RE - T * 0.2, 0.03, 0.06)},
    # eye B at the far end, the same
    {"u": LEN - EYE, "side": 1, "r": RE, "drop": (2 * RE - T * 0.2, 0.03, 0.06)},
    # loose Z-folds with slanted creases: each run turns a little, the strap fans out
    {"u": 1.12, "ang": 14, "side": 1, "r": RF * 1.4},
    {"u": 1.86, "ang": -10, "side": 1, "r": RF * 1.4},
]


def tail_frame(ob, which):
    """World centre, direction along the strap and top z of eye A (0) or eye B (1) sewn tail."""
    u_mid = EYE * 0.45 if which == 0 else LEN - EYE * 0.45
    p = SG.flat_to_world(ob, u_mid, 0.0, LEN, W)
    q = SG.flat_to_world(ob, u_mid + 0.02, 0.0, LEN, W)
    d = Vector((q.x - p.x, q.y - p.y, 0)).normalized()
    return p, d, p.z + T / 2


def on_strap(ob, u, v, lift=0.0004):
    p = SG.flat_to_world(ob, u, v, LEN, W)
    return (p.x, p.y, p.z + T / 2 + lift)


def box_stitch(prefix, ob, u0, u1, M):
    """Box-and-cross stitching over flat u0..u1 of the strap, every point mapped onto the folded strap."""
    hw = W / 2 - 0.008
    def line(a, b, n=24):
        return [on_strap(ob, a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
    c = [(u0, -hw), (u1, -hw), (u1, hw), (u0, hw)]
    out = [SF.stitch_line(f"{prefix}_Box", line(c[0], c[1]) + line(c[1], c[2])[1:] + line(c[2], c[3])[1:] +
                          line(c[3], c[0])[1:], M["thread"], r=0.0005)]
    out.append(SF.stitch_line(f"{prefix}_X1", line(c[0], c[2], 40), M["thread"], r=0.0005))
    out.append(SF.stitch_line(f"{prefix}_X2", line(c[1], c[3], 40), M["thread"], r=0.0005))
    return out


def build_model():
    S.clear_product()
    M = mats()
    strap = SG.fold_strip("TP_Strap", LEN, W, FOLDS, M["web"], T, du=0.004, bevel=0.0012)
    parts = [strap]
    bpy.context.view_layer.update()
    # sewn tails: eye A's tail is flat u 0..EYE-pi*RE (folded under the run), eye B's the mirror
    tail = EYE - math.pi * RE * 1.2
    parts += box_stitch("TP_A", strap, 0.02, 0.02 + tail * 0.55, M)
    parts += box_stitch("TP_B", strap, LEN - 0.02 - tail * 0.55, LEN - 0.02, M)
    # rating label on eye B's tail, toward the crown
    c, d, z = tail_frame(strap, 1)
    ang = math.atan2(d.y, d.x)
    lc = Vector(on_strap(strap, LEN - EYE + 0.06, 0.0, 0.0))
    z = lc.z
    lab = S.plate("TP_Label", 0.050, 0.060, (lc.x, lc.y, z + 0.0004), M["label"], facing="+Z", thick=0.0003, r=0.002)
    lab.rotation_euler = (0, 0, ang)
    parts.append(lab)
    s = Vector((-d.y, d.x, 0))
    for i, (txt, sz) in enumerate((("12 000 kg", 0.0068), ("75 mm x 3 m", 0.0048), ("POLYESTER", 0.0040))):
        tp = lc + s * (0.0 ) + d * (0.014 - i * 0.012)
        parts.append(SF.ttext(f"TP_Txt{i}", txt, sz, (tp.x, tp.y, z + 0.0008), M["ink"], rot_z=ang + math.radians(90)))
    for o in parts:
        if o.type == "MESH":
            SG.z_wrinkle(o, 0.0015, 0.15, seed=2)
    S.group("TP", parts, (0, 0, 0), (0, 0, math.radians(-20)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    studio.frame_camera((0.8, 0.5, 0.03), elev_deg=36)
    studio.fit_frame(0.92, 0.95)      # the folded strip's rotated bounding box over-estimates it
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
