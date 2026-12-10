"""Aluminium skid plates, hero model (item: data/items/vehicle/skid-plates.json).

RCI Off Road skid plate package for the 2022+ Tundra in 1/4 in (6.35 mm) 5052 aluminium: the engine
plate (11.8 kg) and the transmission and transfer-case plate (11.8 kg), 21.8 kg as a package (item).
pick.dimensions_mm is null; the sizes are estimates checked against the weights (6.35 mm aluminium is
about 17 kg/m2, so each plate is about 0.6-0.7 m2 before holes): engine plate about 0.86 m wide and
0.73 m long flat, its front 0.20 m bent up 32 degrees as a ramp, with a bent-up mounting tab at each
corner of the flat part, a rounded-rectangle oil-change access cut-out with a row of vent slots and
countersunk bolt holes along the edges; transmission plate about 0.74 x 0.66 m with a shallow 15 degree
front bend, a 22 degree rear bend and the same tabs, vent slots and bolt holes. Bend radii, hole
layout and slot sizes are estimates from product photos. Bare mill-finish aluminium; no logos. Shown
as a flat-lay of the two plates (45 degree view, large studio sweep).

Built from scripted geometry: each plate is a flat board with its holes from a filled 2D curve
(camp.board_bm, no booleans), sliced across its bend lines and bent with a set radius (bend() here);
boxes.sheet_alu material. No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/vehicle/skid_plates.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector, Matrix
import materials as MAT, shapes as S, studio, camp as C, boxes as BX
for _m in (MAT, S, studio, C, BX):
    importlib.reload(_m)

ITEM = "skid-plates"
R = math.radians
T = 0.00635                 # 1/4 in plate
RB = 0.012                  # inside bend radius


def circle(cx, cy, r, n=20):
    """Hole loop (clockwise) in plan coordinates."""
    return [(cx + r * math.cos(-2 * math.pi * i / n), cy + r * math.sin(-2 * math.pi * i / n)) for i in range(n)]


def board(outline, holes):
    """Flat plate lying on the floor plane from plan outlines (x, y): board_bm builds in XZ, so
    v = -y, then turn it flat (thickness along Z, mid-plane at z = 0)."""
    flip = lambda loop: [(u, -v) for u, v in loop]
    bm = C.board_bm(flip(outline), [flip(h) for h in holes], thick=T, edge_r=0.0016, res=6)
    bmesh.ops.rotate(bm, verts=list(bm.verts), matrix=Matrix.Rotation(R(90), 3, "X"))
    return bm


def bend(bm, axis, edge, sign, angle, rb=RB, cuts=8):
    """Bend the part of the plate beyond `edge` (coordinate `axis` 0=x, 1=y; sign -1 = below edge,
    +1 = above) up by `angle` round an inside radius rb, after slicing the bend zone into strips."""
    L = (rb + T / 2) * angle
    no = Vector((1, 0, 0)) if axis == 0 else Vector((0, 1, 0))
    for i in range(cuts + 1):
        co = Vector((0, 0, 0))
        co[axis] = edge + sign * L * i / cuts
        g = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=co, plane_no=no)
    rm = rb + T / 2          # radius of the mid-plane
    for v in bm.verts:
        s = (v.co[axis] - edge) * sign
        if s <= 1e-7:
            continue
        dz = v.co.z
        r = rm - dz
        if s <= L:
            th = s / rm
            c, z = r * math.sin(th), rm - r * math.cos(th)
        else:
            c = r * math.sin(angle) + (s - L) * math.cos(angle)
            z = rm - r * math.cos(angle) + (s - L) * math.sin(angle)
        v.co[axis] = edge + sign * c
        v.co.z = z
    return bm


def edge_holes(x0, x1, y0, y1, n_x, n_y, inset=0.025, r=0.0055):
    out = []
    for i in range(n_x):
        x = x0 + inset + (x1 - x0 - 2 * inset) * i / (n_x - 1)
        out += [circle(x, y0 + inset, r), circle(x, y1 - inset, r)]
    for j in range(1, n_y - 1):
        y = y0 + inset + (y1 - y0 - 2 * inset) * j / (n_y - 1)
        out += [circle(x0 + inset, y, r), circle(x1 - inset, y, r)]
    return out


def slot(cx, cy, w, h, along_y=False):
    """Stadium hole loop in plan coordinates, w along x (or along y with along_y)."""
    if along_y:
        return [(cx + (v - cy), cy + (u - cx)) for u, v in C.slot_loop(cx, cy, h, w, 6)][::-1]
    return C.slot_loop(cx, cy, w, h, 8)


def with_tabs(hw, ys, w=0.070, h=0.050):
    """Insert tab notches into the straight side edges x = +hw (right, going +y) and x = -hw."""
    r, l = [], []
    for y in sorted(ys):
        r += [(hw, y - w / 2), (hw + h, y - w / 2 + 0.008), (hw + h, y + w / 2 - 0.008), (hw, y + w / 2)]
    for y in sorted(ys, reverse=True):
        l += [(-hw, y + w / 2), (-hw - h, y + w / 2 - 0.008), (-hw - h, y - w / 2 + 0.008), (-hw, y - w / 2)]
    return r, l


def plate(name, hw, y_front, y_bend, y_rear, front_hw, front_angle, rear=None, M=None, access=True):
    """One plate: flat body from y_bend to y_rear (or the rear bend), front ramp from y_front to y_bend
    tapering to front_hw, tabs on the sides, holes and slots; bent and placed flat on the floor."""
    tab_ys = (y_bend + 0.07, (y_rear - 0.07) if not rear else rear[0] - 0.06)
    rt, lt = with_tabs(hw, tab_ys)
    ch = 0.035
    outline = [(-front_hw + ch, y_front), (front_hw - ch, y_front), (front_hw, y_front + ch), (hw, y_bend)]
    outline += rt
    outline += [(hw, y_rear - ch), (hw - ch, y_rear), (-hw + ch, y_rear), (-hw, y_rear - ch)]
    outline += lt
    outline += [(-hw, y_bend), (-front_hw, y_front + ch)]
    holes = edge_holes(-hw, hw, y_bend + 0.0, y_rear, 7, 5)
    holes = [h for h in holes if abs(h[0][1] - tab_ys[0]) > 0.05 or abs(abs(h[0][0]) - hw) > 0.05]
    # tab holes
    for sx in (-1, 1):
        for y in tab_ys:
            holes.append(circle(sx * (hw + 0.030), y, 0.0065))
    # front ramp bolt holes
    for i in range(4):
        x = -front_hw * 0.7 + front_hw * 1.4 * i / 3
        holes.append(circle(x, y_front + 0.03, 0.0055))
    yc = (y_bend + y_rear) / 2
    if access:
        holes.append(slot(0.0, yc + 0.03, 0.20, 0.10))
        slot_y = yc - 0.13
    else:
        slot_y = yc - 0.04
    for k in range(5):
        x = -0.24 + 0.12 * k
        holes.append(slot(x, slot_y, 0.024, 0.15, along_y=True))
    bm = board(outline, holes)
    for sx in (-1, 1):
        bend(bm, 0, sx * hw, sx, R(90), cuts=6)
    bend(bm, 1, y_bend, -1, front_angle)
    if rear:
        bend(bm, 1, rear[0], 1, rear[1])
    bmesh.ops.translate(bm, verts=list(bm.verts), vec=(0, 0, T / 2))
    ob = S.obj(name, bm, M["alu"], smooth=False)
    S.sharpen(ob, 30)
    return ob


def mats():
    return {"alu": BX.sheet_alu("SP_Alu", "#a2a5a8", 0.34, "X", 0.10)}


def build_model():
    S.clear_product()
    M = mats()
    eng = plate("SP_Engine", 0.43, -0.37, -0.17, 0.36, 0.35, R(32), M=M)
    eng.location = (-0.30, 0.22, 0)
    eng.rotation_euler = (0, 0, R(-6))
    tr = plate("SP_Trans", 0.37, -0.33, -0.22, 0.33, 0.33, R(15), rear=(0.23, R(22)), M=M, access=False)
    tr.location = (0.52, -0.30, 0)
    tr.rotation_euler = (0, 0, R(10))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.4)
    # a 1.7 m layout needs a bigger sweep than the default (the camera sees past its edges)
    bpy.data.objects.remove(bpy.data.objects["Studio_Sweep"], do_unlink=True)
    studio.build_sweep(width=30.0, depth=20.0, height=14.0, radius=3.0)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.80, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
