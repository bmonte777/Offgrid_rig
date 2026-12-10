"""Urine-separating dry toilet, hero model (item: data/items/water/dry-toilet.json).

Trelino Evo L: waterless separating toilet, W 330 x D 390 x H 430 mm (Reimo figure, item), 10 L urine
and 10 L solids containers, ABS, 150 kg load rating. Modelled as a moulded anthracite body with a little
draft, side carry recesses and rubber feet; a flat seat deck; the lid hinged at the back and standing
open, so the separator shows: a light-grey insert with the urine funnel at the front draining to its
outlet, and the round solids opening at the back with the compostable bag folded over its rim and a
layer of coir litter in the bottom. Proportions of the insert and lid, the colours and the hinge are
estimates, not the maker's drawing; no logos.

Built from scripted geometry (boxes.py tapered shell and rounded paths, camp.py board with holes,
shapes.py lathes, soft.py film, hygiene.py coir). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/dry_toilet.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
import bpy, bmesh
from mathutils import Vector, noise
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, boxes as BX, camp as CP, hygiene as HY
for _m in (MAT, S, studio, SF, BX, CP, HY):
    importlib.reload(_m)

ITEM = "dry-toilet"
R = math.radians
W, D, H = 0.330, 0.390, 0.430
HB = 0.398          # top of the body
SEAT_T = 0.016      # seat deck
LID_T = 0.016
YF, YB = -0.075, 0.072      # urine funnel and solids opening centres (y)


def mats():
    return {
        "body": MAT.plastic("DT_Body", "#3a3d40", 0.40, 2400, 0.04, 0.06),
        "seat": MAT.plastic("DT_Seat", "#303336", 0.32, 2600, 0.03, 0.05),
        "insert": MAT.plastic("DT_Insert", "#c9ccce", 0.30, 2600, 0.02, 0.04),
        "dark": MAT.plastic("DT_Dark", "#1d1f21", 0.45, 2600, 0.03),
        "rubber": MAT.rubber("DT_Rubber", "#1a1b1c", 0.85),
        "hole": MAT.simple("DT_Hole", (0.012, 0.012, 0.012, 1), 0.8),
        "bag": SF.film("DT_Bag", "#d7e4c0", 0.38),
        "coir": HY.coir("DT_Coir", "#7e4b2a", 0.95, 520.0, 1.4),
        "steel": MAT.metal("DT_Steel", "#b8bbbe", 0.3),
    }


def oval(cx, cy, rx, ry, n=48, cw=False):
    pts = [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return list(reversed(pts)) if cw else pts


def flat_board(name, outline, holes, thick, z0, mat, edge_r=0.003):
    """camp.board_bm laid flat: outline/holes as (x, y), bottom face at z0."""
    bm = CP.board_bm([(x, y) for x, y in outline], [[(x, y) for x, y in h] for h in holes], thick=thick,
                     edge_r=edge_r, res=8)
    ob = S.obj(name, bm, mat)
    ob.rotation_euler = (R(90), 0, 0)
    ob.location = (0, 0, z0 + thick / 2)
    return ob


def body(M):
    parts = []
    st = [(0.0, W - 0.026, D - 0.026, 0.040), (0.006, W - 0.018, D - 0.018, 0.044), (0.020, W - 0.014, D - 0.014, 0.046),
          (HB - 0.010, W, D, 0.054), (HB, W, D, 0.054)]
    # open at the top (the seat deck closes it), so the separator below the deck is not hidden
    b = S.obj("DT_BodyShell", S.loft_bm([BX.rrect_path(w, d, r, z, 10) for z, w, d, r in st], True, False), M["body"])
    S.soften(b, 0.003, 3, 30)
    parts.append(b)
    for sx in (-1, 1):
        rec = S.obj(f"DT_Grip{sx}", S.rbox((0.006, 0.120, 0.030), (sx * (W / 2 - 0.0015), 0.0, HB - 0.070), 0.012, 0, 8),
                    M["dark"])
        S.soften(rec, 0.002, 2, 30)
        parts.append(rec)
        for sy in (-1, 1):
            parts.append(S.obj(f"DT_Foot{sx}{sy}", S.cyl_bm(0.016, 0.006, (sx * (W / 2 - 0.045), sy * (D / 2 - 0.05),
                                                                                0.002), "Z", 32), M["rubber"]))
    # parting line where the top half lifts off the containers
    parts.append(S.obj("DT_Split", BX.taper_box_bm([(0.255, W - 0.0042, D - 0.0042, 0.0505),
                                                    (0.257, W - 0.0042, D - 0.0042, 0.0505)], 0.05, 10), M["dark"]))
    return parts


def seat(M):
    parts = []
    outline = [(x, y) for x, y, _ in BX.rrect_path(W - 0.004, D - 0.004, 0.052, 0, 10)]
    hole = oval(0, -0.005, 0.105, 0.150, 64, cw=True)
    deck = flat_board("DT_Deck", outline, [hole], SEAT_T, HB, M["seat"], 0.004)
    parts.append(deck)
    # separator insert: a deck inside the seat opening with the funnel and the solids opening
    z_ins = HB - 0.016
    ins_out = oval(0, -0.005, 0.110, 0.155, 64)
    fun = oval(0, YF, 0.062, 0.050, 48, cw=True)
    sol = oval(0, YB, 0.078, 0.070, 48, cw=True)
    ins = flat_board("DT_Insert", ins_out, [fun, sol], 0.004, z_ins, M["insert"], 0.0015)
    parts.append(ins)
    # sloping wall from the seat opening down to the insert
    wall = S.loft_bm([[(x * 1.0, y, HB + 0.001, ) for x, y in oval(0, -0.005, 0.106, 0.151, 64)],
                      [(x, y, z_ins + 0.004) for x, y in oval(0, -0.005, 0.110, 0.155, 64)]], False, False)
    parts.append(S.obj("DT_Wall", wall, M["insert"]))
    # urine funnel: a scooped bowl down to the outlet
    prof = [(0.0125, -0.050), (0.016, -0.046), (0.030, -0.030), (0.046, -0.014), (0.056, -0.004), (0.060, 0.0)]
    bowl = S.lathe_bm([(0.012, -0.052)] + prof, (0, 0, 0), 64, caps=False)
    bmesh.ops.reverse_faces(bowl, faces=list(bowl.faces))
    fb = S.obj("DT_Funnel", bowl, M["insert"])
    fb.scale = (1.0, 0.82, 1.0)
    fb.location = (0, YF, z_ins + 0.002)
    parts.append(fb)
    parts.append(S.obj("DT_Drain", S.cyl_bm(0.012, 0.003, (0, YF, z_ins - 0.050), "Z", 32), M["hole"]))
    # drain grille bars across the outlet
    for k in (-1, 0, 1):
        parts.append(S.obj(f"DT_DrainBar{k}", S.box_bm((0.024, 0.0025, 0.002), (0, YF + k * 0.006, z_ins - 0.0485)),
                           M["insert"]))
    # solids opening: a dark shaft with the bag folded over its rim and coir at the bottom
    shaft = S.loft_bm([[(x, y, z_ins + 0.002) for x, y in oval(0, YB, 0.078, 0.070, 48)],
                       [(x, y, 0.060) for x, y in oval(0, YB, 0.080, 0.072, 48)]], False, False)
    bmesh.ops.reverse_faces(shaft, faces=list(shaft.faces))
    parts.append(S.obj("DT_Shaft", shaft, M["hole"]))
    # bag lining: a slightly baggy wall inside the shaft, folded over the rim
    rings = []
    for i in range(14):
        t = i / 13
        z = z_ins + 0.006 - t * 0.215
        rx, ry = 0.0755 - 0.010 * t ** 2, 0.0675 - 0.010 * t ** 2
        ring = []
        for j in range(64):
            a = 2 * math.pi * j / 64
            w = 1 + 0.035 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, t * 4)))
            ring.append((rx * w * math.cos(a), YB + ry * w * math.sin(a), z))
        rings.append(ring)
    lip = [[(x * 1.08, YB + (y - YB) * 1.09, z_ins + 0.0065) for x, y, _ in rings[0]]]
    bag = S.loft_bm(lip + rings, False, True)
    bmesh.ops.reverse_faces(bag, faces=list(bag.faces))
    bob = S.obj("DT_Bag", bag, M["bag"])
    so = bob.modifiers.new("Thick", "SOLIDIFY")
    so.thickness = 0.0004
    parts.append(bob)
    coir = S.obj("DT_Coir", S.lathe_bm([(0, 0.0), (0.066, 0.0), (0.062, 0.012), (0.035, 0.022), (0, 0.025)], (0, 0, 0), 48),
                 M["coir"])
    coir.scale = (1.0, 0.89, 1.0)
    coir.location = (0, YB, z_ins - 0.212)
    parts.append(coir)
    return parts


def lid(M):
    """Lid hinged at the back, open about 100 degrees."""
    parts = []
    outline = [(x, y) for x, y, _ in BX.rrect_path(W - 0.004, D - 0.010, 0.052, 0, 10)]
    lb = CP.board_bm(outline, [], thick=LID_T, edge_r=0.005, res=8)
    lo = S.obj("DT_Lid", lb, M["seat"])
    lo.rotation_euler = (R(90), 0, 0)
    lo.location = (0, 0, LID_T / 2)
    # underside rim and buffers
    rim = S.obj("DT_LidRim", BX.taper_box_bm([(-0.006, W - 0.040, D - 0.050, 0.040), (0.0, W - 0.036, D - 0.046, 0.042)],
                                             0.04, 10), M["seat"])
    parts += [lo, rim]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(S.obj(f"DT_Buffer{sx}{sy}", S.cyl_bm(0.008, 0.004, (sx * 0.110, sy * 0.120, -0.003), "Z", 24),
                               M["rubber"]))
    hy = D / 2 - 0.022
    g = S.group("DT_LidG", parts, (0, 0, 0))
    # pivot at the back edge: build the group about the hinge line, then rotate
    for o in parts:
        o.location.y -= hy
    g.location = (0, hy, HB + SEAT_T + 0.002)
    g.rotation_euler = (R(-100), 0, 0)
    hinges = []
    for sx in (-1, 1):
        hg = S.obj(f"DT_Hinge{sx}", S.cyl_bm(0.009, 0.040, (sx * 0.095, hy + 0.004, HB + SEAT_T + 0.004), "X", 32), M["dark"])
        S.soften(hg, 0.0015, 2, 30)
        hinges.append(hg)
    return [g] + hinges


def build_model():
    S.clear_product()
    M = mats()
    parts = body(M) + seat(M) + lid(M)
    S.group("DT_Toilet", parts, (0, 0, 0), (0, 0, R(-8)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=34)      # raised so the separator inside the open lid shows
    studio.fit_frame(0.62, 0.84)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
