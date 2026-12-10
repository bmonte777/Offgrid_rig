"""Geoptik Nadira observing chair, hero model (item: data/items/astro/observing-chair.json).

From the item: all-wood, seat height 23-78 cm, 130 kg load, 4.9 kg. Shape from maker and dealer photos:
an A-frame of two birch-plywood boards. The front board leans back and carries a ladder of paired slots;
it widens at the foot into two splayed feet with an arched cut-out between them, and has a hand hole
at the top. A narrower rear leg board is hinged to the back of the front board near the top, and a
webbing strap between the two feet stops the frame spreading. The seat is a plywood board with a
support underneath that hooks into the slots, so it can be moved from 23 to 78 cm. Overall height
(about 1 m), board widths and thickness (18 mm), slot sizes and the strap are estimates from the photos
(the item has no folded size). Boards are filled 2D outlines with the slots as holes (camp.board_bm). The seat is shown at about 50 cm. No markings.

Built from scripted geometry (tools/blender/camp.py from B17 for the plywood material, softgoods.py for
the strap, shapes.py, materials.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/observing_chair.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, camp as CP
for _m in (MAT, S, studio, SG, CP):
    importlib.reload(_m)

ITEM = "observing-chair"
R = math.radians
T = 0.018                    # plywood thickness
LF, TILT_F = 1.000, 13.0     # front board length and lean back from vertical (deg)
W_F = 0.270                  # front board width above the feet
SEAT_Z = 0.500


def mats():
    return {
        "ply": CP.plywood("NA_Ply", light="#e6cfa8", dark="#d8b98d"),
        "strap": SG.webbing_mat("NA_Strap", "#151617"),
        "steel": MAT.metal("NA_Hinge", "#a9acaf", 0.32),
        "dark": MAT.simple("NA_Dark", "#0b0b0b", 0.8),
    }


def front_board(M):
    hw = W_F / 2
    o = [(-0.215, 0.0), (-0.115, 0.0), (-0.095, 0.045), (-0.060, 0.072), (0.0, 0.080), (0.060, 0.072), (0.095, 0.045),
         (0.115, 0.0), (0.215, 0.0), (0.205, 0.040), (0.170, 0.110), (hw + 0.004, 0.200), (hw, 0.260),
         (hw, LF - 0.090), (hw - 0.020, LF - 0.030), (0.080, LF - 0.002), (0.0, LF),
         (-0.080, LF - 0.002), (-(hw - 0.020), LF - 0.030), (-hw, LF - 0.090), (-hw, 0.260),
         (-(hw + 0.004), 0.200), (-0.170, 0.110), (-0.205, 0.040)]
    o = S.smooth_outline(o, 2)
    holes = [CP.slot_loop(0, LF - 0.075, 0.105, 0.036)]                         # hand hole
    for k in range(8):
        z = 0.235 + k * 0.088
        holes += [CP.slot_loop(s * 0.058, z, 0.074, 0.024) for s in (-1, 1)]
    ob = S.obj("NA_Front", CP.board_bm(o, holes, T), M["ply"], smooth=False)
    return ob


def rear_leg(M, length):
    hw0, hw1 = 0.150, 0.100
    o = [(-hw0, 0.0), (-0.045, 0.0), (-0.030, 0.040), (0.0, 0.050), (0.030, 0.040), (0.045, 0.0), (hw0, 0.0),
         (hw1 + 0.010, 0.240), (hw1, length - 0.040), (hw1 - 0.030, length), (-(hw1 - 0.030), length),
         (-hw1, length - 0.040), (-(hw1 + 0.010), 0.240)]
    o = S.smooth_outline(o, 2)
    holes = [CP.slot_loop(0, z, 0.090, 0.030) for z in (0.33, 0.50)]
    ob = S.obj("NA_Rear", CP.board_bm(o, holes, T), M["ply"], smooth=False)
    return ob


def seat(M):
    sw, sd = 0.300, 0.235
    top = S.obj("NA_Seat", S.rbox((sw, sd, T), (0, -sd / 2, -T / 2), 0.045, axis=2, segs=10), M["ply"])
    S.soften(top, 0.002, 3, 35)
    # support board under the seat (in the YZ plane): a tapered bracket to a lower slot
    br = [(0.0, -0.012), (-0.150, -0.012), (-0.110, -0.040), (-0.030, -0.130), (0.0, -0.150)]
    bm = S.profile_bm([(y, z) for y, z in br], T, 0.0, "XZ")
    for v in bm.verts:      # build in XZ then swap: x -> y, extrude along x
        x, y, z = v.co
        v.co = Vector((y, x, z))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    sup = S.obj("NA_SeatSupport", bm, M["ply"], smooth=False)
    S.soften(sup, 0.0015, 2, 35)
    return [top, sup]


def build_model():
    S.clear_product()
    M = mats()
    tf = R(TILT_F)
    fb = front_board(M)
    fb.rotation_euler = (-tf, 0, 0)
    fb.location = (0, T / 2 * math.cos(tf), T / 2 * math.sin(tf))
    # hinge on the back face near the top; rear leg down to the floor behind
    wh = LF - 0.190
    hinge = Vector((0, wh * math.sin(tf) + T * math.cos(tf), wh * math.cos(tf)))
    foot = Vector((0, 0.520, 0))
    d = hinge - foot
    lr = d.length
    rb = rear_leg(M, lr)
    ta = math.atan2(d.y, d.z)          # negative: top leans toward -Y
    rb.rotation_euler = (-ta, 0, 0)
    rb.location = foot + Vector((0, T / 2, 0))
    S.obj("NA_Hinge", CP.tube_bm(hinge + Vector((-0.095, 0.004, -0.004)), hinge + Vector((0.095, 0.004, -0.004)), 0.0055), M["steel"])
    for k, x in enumerate((-0.07, 0.0, 0.07)):
        S.obj(f"NA_HingeKnuckle{k}", CP.tube_bm(hinge + Vector((x - 0.012, 0.004, -0.004)), hinge + Vector((x + 0.012, 0.004, -0.004)),
                                                0.0062), M["steel"])
    # seat on the front face at SEAT_Z
    wz = SEAT_Z / math.cos(tf)
    yface = wz * math.sin(tf) - 0.002
    for p in seat(M):
        p.location = (0, yface, SEAT_Z)
    # strap between the feet
    a = Vector((0, 0.040 * math.sin(tf) + T, 0.050))
    b = foot + Vector((0, -0.002, 0.050))
    pts = [a.lerp(b, i / 12) + Vector((0, 0, -0.012 * math.sin(math.pi * i / 12))) for i in range(13)]
    SG.webbing("NA_Strap", pts, 0.025, 0.0022, M["strap"], side=Vector((1, 0, 0)))
    # floor cut so both boards stand flat
    for ob, nm in ((fb, "NA_FloorF"), (rb, "NA_FloorR")):
        c = S.cut(ob, S.box_bm((1.0, 1.0, 0.2), (0, 0, -0.1)), nm)
        c.parent = None
        c.matrix_parent_inverse.identity()
        c.location = (0, 0, 0)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.0)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.62, 0.86)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
