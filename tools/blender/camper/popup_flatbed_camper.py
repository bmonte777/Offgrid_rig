"""Four Wheel Campers Hawk Flatbed pop-up camper on the Alublack tray, hero model and factory-item crops
(items: data/items/sleep/popup-flatbed-camper.json and the nine factory items in render batch B22).

One model, ten shots (SHOTS below): the camper page gets the full three-quarter render, and each factory
item is a close crop or cutaway of the same model under the same studio lights:
camper-fridge and camper-hob (galley cutaway through the right wall), camper-lpg-bottles (gas locker door
open, left side), fresh-water-tank (cutaway of the side bench), camper-shower-heater (water-heater door and
outside shower box, door open), cassette-toilet (service hatch open, cassette pulled out), roof-solar-panels
(high view of the lid), awning (rolled out on its legs) and thermal-pack (cutaway into the raised roof).

Dimensions from the item (pick.specs): floor 2,388 mm long, body 2,057 mm wide, roof 3,962 mm long,
1,575 mm high closed and 2,235 mm with the roof up (both from the camper floor, roof vent included),
cabover queen bed 1,956 x 1,829 mm. The 2,388 mm tray is the B21 model (tools/blender/vehicle/
flatbed_tray.py) with its taller front lip swapped for a flush one so the camper floor sits flat.
Every other size is an estimate from FWC photos, noted here: 40 mm sandwich walls and floor, cabover
underside 860 mm above the floor with a 320 mm sloped nose, 120 mm lid, soft walls 680 mm tall; galley
on the left wall (85 L fridge 480 x 820 mm front, flush 2-burner hob 500 x 340 mm with a glass lid,
stainless sink, birch cabinets); front and side dinette benches; the 76 L tank (370 x 670 x 310 mm)
under the right bench; a sealed, vented gas locker under the front bench on the left with two 10 lb
bottles (305 mm diameter, about 440 mm tall with collar and valve); wet bath in the right rear corner
with the water-heater door (380 x 300 mm), outside shower box (280 x 260 mm) and cassette hatch
(270 x 400 mm) on the right wall; four 125 W panels 670 x 1,180 mm on the lid, a roof vent, 2.44 m
awning case on the lid's right edge (2.0 m projection with two legs when out), quilted channel liner
inside the soft walls, four lift struts. White painted aluminium skin, black corner extrusions,
grey canvas soft walls; positions of the factory items on the Hawk Flatbed are not published, so the
layout is generic. No logos; prints stay generic.

Built from scripted geometry (shapes.py, boxes.py, cookware.py, camp.py plywood, softgoods.py fabric
materials; the soft walls, quilting and awning are displaced grids). Outside assets: the Poly Haven
CC0 fabric scans already in assets/polyhaven/ (rough_linen, terlenka, bi_stretch). A 4 m subject: the
default sweep is replaced by a larger one.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/camper/popup_flatbed_camper.py").read())
    build_all()                         # hero scene; build_all(shot="camper-hob") for a crop
    build_all(final=True, shot=...)     # also saves blender/<shot>.blend and renders renders/<shot>.jpg
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
for _p in (BL, BL + "/vehicle"):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import bpy, bmesh
from mathutils import Vector, Matrix
import materials as MAT, shapes as S, studio, boxes as BX, camp as CP, cookware as CW, softgoods as SG, hygiene as HY
import flatbed_tray as FT
for _m in (MAT, S, studio, BX, CP, CW, SG, HY, FT):
    importlib.reload(_m)

ITEM = "popup-flatbed-camper"
R = math.radians
HW = 1.0285                      # half body width (2,057 mm)
YF, YR = -1.194, 1.194           # lower body front and rear (2,388 mm floor)
YN = YF - 1.574                  # cabover nose (3,962 mm roof length)
ZT, ZCB, ZNB, NOSE = 1.36, 0.86, 1.10, 0.32   # wall top, cabover underside, nose lower edge, nose slope run
WT = 0.040                       # wall and floor thickness
LID_T = 0.12
Z0 = FT.ZD + 0.010               # camper floor on top of the tray's perimeter extrusion
STATE = {}


# ------------------------------------------------------------------ materials

def _sock(node, ident, out=False):
    return next(s for s in (node.outputs if out else node.inputs) if s.identifier == ident)


def solar_mat(cell=0.158, nx=4, ny=7):
    """Monocrystalline cells under glass: dark cells, white backsheet showing in the gaps, three busbars."""
    m, n, l, b = MAT.principled("CA_Solar")
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sep.inputs[0])

    def edge(sock, offset, period, width):
        a = n.new("ShaderNodeMath"); a.operation = "ADD"; a.inputs[1].default_value = offset
        l.new(sock, a.inputs[0])
        d = n.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = period
        l.new(a.outputs[0], d.inputs[0])
        f = n.new("ShaderNodeMath"); f.operation = "FRACT"
        l.new(d.outputs[0], f.inputs[0])
        s = n.new("ShaderNodeMath"); s.operation = "SUBTRACT"; s.inputs[1].default_value = 0.5
        l.new(f.outputs[0], s.inputs[0])
        ab = n.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
        l.new(s.outputs[0], ab.inputs[0])
        g = n.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = 0.5 - width / period
        l.new(ab.outputs[0], g.inputs[0])
        return g.outputs[0]

    gx = edge(sep.outputs["X"], nx * cell / 2, cell, 0.0018)
    gy = edge(sep.outputs["Y"], ny * cell / 2, cell, 0.0018)
    bb = edge(sep.outputs["X"], nx * cell / 2 + cell / 6, cell / 3, 0.0007)
    gap = n.new("ShaderNodeMath"); gap.operation = "MAXIMUM"
    l.new(gx, gap.inputs[0]); l.new(gy, gap.inputs[1])
    m1 = n.new("ShaderNodeMix"); m1.data_type = "RGBA"
    l.new(gap.outputs[0], _sock(m1, "Factor_Float"))
    _sock(m1, "A_Color").default_value = (0.010, 0.014, 0.028, 1)
    _sock(m1, "B_Color").default_value = (0.62, 0.64, 0.66, 1)
    m2 = n.new("ShaderNodeMix"); m2.data_type = "RGBA"
    l.new(bb, _sock(m2, "Factor_Float"))
    l.new(_sock(m1, "Result_Color", True), _sock(m2, "A_Color"))
    _sock(m2, "B_Color").default_value = (0.42, 0.43, 0.45, 1)
    l.new(_sock(m2, "Result_Color", True), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.25
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.03
    return m


def mats():
    return {
        "skin": MAT.powder_coat("CA_Skin", "#e2e3e1", 0.36, 0.25),
        "trim": MAT.powder_coat("CA_Trim", "#1b1c1d", 0.45),
        "lining": MAT.fabric("CA_Lining", "#a29f97", 0.9, 700.0, 0.2, 0.3),
        "section": MAT.simple("CA_Section", "#d8cfba", 0.85),
        "canvas": SG.ph_fabric("CA_Canvas", "#67655f", "rough_linen", coord="Object", rough=(0.78, 0.96), nor=0.45,
                               sheen=0.1, spec=0.2),
        "quilt": SG.ph_fabric("CA_Quilt", "#62656a", "terlenka", coord="Object", rough=(0.6, 0.85), nor=0.5, sheen=0.45),
        "softwin": MAT.simple("CA_SoftWin", (0.014, 0.015, 0.016, 1), 0.45),
        "zip": MAT.rubber("CA_Zip", "#161617", 0.6),
        "frame": MAT.plastic("CA_WinFrame", "#151617", 0.40, 2400, 0.03),
        "glass": MAT.simple("CA_Glass", (0.022, 0.025, 0.028, 1), 0.04, coat=1.0),
        "rubber": MAT.rubber("CA_Rubber", "#121314", 0.7),
        "ply": CP.plywood("CA_Ply"),
        "counter": MAT.plastic("CA_Counter", "#3c3d3f", 0.32, 1500, 0.02),
        "fridge": MAT.plastic("CA_FridgeDoor", "#2e3032", 0.34, 2200, 0.02),
        "black": MAT.plastic("CA_Black", "#111213", 0.45, 2400, 0.03),
        "dark": MAT.simple("CA_Dark", (0.006, 0.006, 0.007, 1), 0.8),
        "steel": CW.steel("CA_Steel", "brushed"),
        "chrome": MAT.metal("CA_Chrome", "#d9dbdd", 0.08),
        "hobglass": CW.glass_ceramic("CA_HobGlass"),
        "iron": MAT.simple("CA_Iron", (0.035, 0.035, 0.037, 1), 0.55, metallic=0.6),
        "smoke": MAT.clear_plastic("CA_Smoke", "#c9d0d4", 0.02, 1.52),
        "led": MAT.emissive("CA_LED", "#58b6ff", 4.0),
        "tank": HY.hdpe("CA_TankMat", "#ece9dd", 0.45, 0.25),
        "bottle": BX.painted_steel("CA_BottleMat", "#e7e7e3", 0.36),
        "brass": MAT.metal("CA_Brass", "#b8935a", 0.30),
        "alu": BX.sheet_alu("CA_Alu"),
        "white": MAT.plastic("CA_White", "#ecedeb", 0.32, 2400, 0.02),
        "grey": MAT.plastic("CA_Grey", "#8a8d90", 0.40, 2000, 0.02),
        "lgrey": MAT.plastic("CA_LGrey", "#b3b6b8", 0.38, 2000, 0.02),
        "red": MAT.plastic("CA_Red", "#b3221c", 0.40, 2000, 0.02),
        "blue": MAT.plastic("CA_Blue", "#1f5fa8", 0.40, 2000, 0.02),
        "cushion": SG.ph_fabric("CA_Cushion", "#4a4c4f", "bi_stretch", coord="Object", nor=0.6, sheen=0.4),
        "mattress": SG.ph_fabric("CA_Mattress", "#9d9a93", "terlenka", coord="Object", nor=0.5, sheen=0.3),
        "floor": MAT.plastic("CA_Floor", "#3a3836", 0.50, 900, 0.05),
        "awnfab": SG.ph_fabric("CA_AwnFab", "#6f6b62", "rough_linen", coord="Object", rough=(0.6, 0.85), nor=0.6),
        "solar": solar_mat(),
        "pframe": MAT.anodised("CA_PanelFrame", "#1d1f21", 0.35),
        "anod": MAT.anodised("CA_Anod", "#b9bcbf", 0.30),
    }


# ------------------------------------------------------------------ helpers

def yz_solid(pts, x0, x1):
    """Solid from a closed (y, z) side outline extruded across x from x0 to x1."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x0, y, z)) for y, z in pts])
    bmesh.ops.triangulate(bm, faces=[f], ngon_method="EAR_CLIP")
    ex = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for e in ex["geom"]:
        if isinstance(e, bmesh.types.BMVert):
            e.co.x += x1 - x0
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def bar(name, p0, p1, w, mat, segs=3):
    """Square bar with rounded long edges between two points (corner extrusions, struts, rafters)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    bm = S.rbox((w, d.length, w), (0, 0, 0), w * 0.4, 1, segs)
    q = Vector((0, 1, 0)).rotation_difference(d.normalized())
    bmesh.ops.transform(bm, matrix=Matrix.Translation((p0 + p1) / 2) @ q.to_matrix().to_4x4(), verts=bm.verts)
    return S.obj(name, bm, mat)


def box(name, x, y, z, mat, r=0.0, axis=1, segs=4, soft=0.0):
    """Box from (lo, hi) ranges; r rounds the edges along `axis`."""
    size = (x[1] - x[0], y[1] - y[0], z[1] - z[0])
    c = ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2)
    ob = S.obj(name, S.rbox(size, c, r, axis, segs) if r else S.box_bm(size, c), mat)
    if soft:
        S.soften(ob, soft, 2, 30)
    if r:
        # big flat faces next to the rounded edges: weight normals by face area so they shade flat
        wn = ob.modifiers.new("Flat faces", "WEIGHTED_NORMAL")
        wn.mode = "FACE_AREA"
        wn.keep_sharp = True
    return ob


def bcut(ob, name, x, y, z, mat=None):
    size = (x[1] - x[0], y[1] - y[0], z[1] - z[0])
    c = S.cut(ob, S.box_bm(size, ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2)), name)
    if mat:
        c.data.materials.append(mat)
        ob.modifiers[name].material_mode = "TRANSFER"
    return c


def lathe(name, prof, mat, loc=(0, 0, 0), rot=(0, 0, 0), segs=48):
    ob = S.obj(name, S.lathe_bm(prof, (0, 0, 0), segs), mat)
    ob.location, ob.rotation_euler = loc, rot
    S.sharpen(ob, 35)
    return ob


def grid(name, fn, nu, nv, mat, solid=0.0):
    """Surface from fn(u, v) -> (x, y, z) on a (nu+1) x (nv+1) grid; tagged thin for cutaways."""
    bm = bmesh.new()
    vs = [[bm.verts.new(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    ob = S.obj(name, bm, mat)
    ob["thin"] = 1
    if solid:
        m = ob.modifiers.new("Thick", "SOLIDIFY")
        m.thickness = solid
    return ob


# ------------------------------------------------------------------ shell, trims, windows

def shell(M):
    out = [(YR, 0), (YR, ZT), (YN, ZT), (YN, ZNB), (YN + NOSE, ZCB), (YF, ZCB), (YF, 0)]
    inn = [(YR - WT, WT), (YR - WT, ZT + 0.3), (YN + WT, ZT + 0.3), (YN + WT, ZNB + 0.012),
           (YN + NOSE + 0.012, ZCB + WT), (YF + WT, ZCB + WT), (YF + WT, WT)]
    sh = S.obj("CA_Shell", yz_solid(out, -HW, HW), M["skin"])
    c = S.cut(sh, yz_solid(inn, -HW + WT, HW - WT), "CA_ShellIn")
    c.data.materials.append(M["lining"])
    sh.modifiers["CA_ShellIn"].material_mode = "TRANSFER"
    if STATE.get("locker_open"):
        bcut(sh, "CA_LockerHole", (-HW - 0.1, -HW + 0.1), (-1.09, -0.48), (0.07, 0.46), M["alu"])
    if STATE.get("hatch_open"):
        bcut(sh, "CA_HatchHole", (HW - 0.1, HW + 0.1), (0.90, 1.14), (0.075, 0.455), M["grey"])
    S.soften(sh, 0.010, 3, 30)
    box("CA_FloorCover", (-HW + WT, HW - WT), (YF + WT, YR - WT), (WT, WT + 0.006), M["floor"])
    return sh


def trims(M):
    w = 0.034
    k = 0
    lines = []
    for sx in (-1, 1):
        x = sx * HW
        lines += [((x, YR, 0.017), (x, YR, ZT)), ((x, YF, 0.017), (x, YF, ZCB)), ((x, YN, ZNB), (x, YN, ZT)),
                  ((x, YN, ZNB), (x, YN + NOSE, ZCB)), ((x, YN + NOSE, ZCB), (x, YF, ZCB)),
                  ((x, YF, 0.017), (x, YR, 0.017)), ((x, YN, ZT - 0.012), (x, YR, ZT - 0.012))]
    for y, z in ((YR, ZT - 0.012), (YN, ZT - 0.012), (YR, 0.017), (YF, 0.017), (YN, ZNB), (YN + NOSE, ZCB), (YF, ZCB)):
        lines.append(((-HW, y, z), (HW, y, z)))
    for a, b in lines:
        bar(f"CA_Trim{k}", a, b, w, M["trim"])
        k += 1


def window(name, side, y, z, wy, hz, M, r=0.05):
    x = side * HW
    fr = box(f"{name}_Frame", (x - 0.004 * side, x + 0.027 * side) if side > 0 else (x - 0.027, x + 0.004),
             (y - wy / 2, y + wy / 2), (z - hz / 2, z + hz / 2), M["frame"], r, 0, 6, 0.004)
    gx = x + 0.020 * side
    gl = box(f"{name}_Glass", (gx - 0.003, gx + 0.003), (y - wy / 2 + 0.03, y + wy / 2 - 0.03),
             (z - hz / 2 + 0.03, z + hz / 2 - 0.03), M["glass"], r - 0.02, 0, 6)
    return [fr, gl]


def windows(M):
    window("CA_WinR", 1, -0.01, 0.92, 0.62, 0.46, M)
    window("CA_WinL", -1, 0.30, 1.10, 0.62, 0.36, M)
    for sx, nm in ((1, "R"), (-1, "L")):
        window(f"CA_WinCab{nm}", sx, -1.95, 1.12, 0.70, 0.28, M)


# ------------------------------------------------------------------ outside fittings

def gas_locker_door(M):
    """Left-wall locker door, hinged at its rear edge (y = -0.465); opens rearward."""
    t = 0.012
    parts = [box("CA_LockDoor", (-t, 0.0), (-0.645, 0.0), (0.06, 0.47), M["skin"], 0.025, 0, 6, 0.003)]
    for k, yc in enumerate((-0.47, -0.17)):
        parts.append(box(f"CA_LockVent{k}", (-t - 0.004, -t + 0.001), (yc - 0.08, yc + 0.08), (0.30, 0.40), M["black"],
                         0.01, 0, 4))
        for j in range(6):
            z = 0.312 + j * 0.0155
            parts.append(box(f"CA_LockSlot{k}{j}", (-t - 0.0055, -t - 0.0035), (yc - 0.07, yc + 0.07),
                             (z, z + 0.007), M["dark"]))
    parts.append(lathe("CA_LockLatch", [(0, 0), (0.016, 0), (0.016, 0.008), (0.012, 0.012), (0, 0.012)], M["black"],
                       (-t, -0.60, 0.26), (0, R(-90), 0)))
    parts.append(box("CA_LockHinge", (-t - 0.006, -t + 0.002), (-0.012, 0.004), (0.08, 0.45), M["trim"], 0.003, 2, 2))
    ang = R(-118) if STATE.get("locker_open") else 0.0
    S.group("CA_LockDoorG", parts, (-HW, -0.465, 0), (0, 0, ang))


def gas_locker(M):
    """Sealed aluminium locker under the front bench, open to the left wall, with two 10 lb bottles."""
    lk = box("CA_Locker", (-HW + WT - 0.001, -0.575), (YF + WT - 0.001, -0.415), (WT - 0.001, 0.505), M["alu"])
    bcut(lk, "CA_LockerIn", (-HW - 0.2, -0.58), (YF + WT + 0.003, -0.42), (WT + 0.003, 0.50))
    for k, yb in enumerate((-0.955, -0.615)):
        parts = [S.obj(f"CA_Bottle{k}_Foot", BX.ring_wall_bm(0.105, 0.0, 0.05, 0.003), M["bottle"]),
                 S.obj(f"CA_Bottle{k}_Body", BX.bottle_body_bm(0.152, 0.035, 0.27, 0.325, 0.032), M["bottle"]),
                 S.obj(f"CA_Bottle{k}_Collar", BX.ring_wall_bm(0.095, 0.305, 0.40, 0.003, roll=0.004), M["bottle"]),
                 S.obj(f"CA_Bottle{k}_Valve", S.cyl_bm(0.017, 0.040, (0, 0, 0.356)), M["brass"]),
                 S.obj(f"CA_Bottle{k}_Outlet", S.cyl_bm(0.010, 0.040, (0.02, 0, 0.352), "X"), M["brass"])]
        parts.append(BX.handwheel(f"CA_Bottle{k}_Wheel", 0.032, 0.018, (0, 0, 0.376), M["black"]))
        S.group(f"CA_BottleG{k}", parts, (-0.785, yb, WT + 0.004), (0, 0, R(180)))
    box("CA_LockStrap", (-0.942, -0.936), (YF + WT + 0.004, -0.421), (0.27, 0.31), M["black"])
    box("CA_Regulator", (-0.62, -0.582), (-0.82, -0.75), (0.40, 0.46), M["grey"], 0.008, 1, 3)
    for k, yb in enumerate((-0.955, -0.615)):
        S.tube(f"CA_Pigtail{k}", [(-0.765, yb, WT + 0.36), (-0.70, yb, WT + 0.42), (-0.65, (yb - 0.785) / 2, 0.47),
                                   (-0.62, -0.785 + (0.02 if k else -0.02), 0.43)], 0.0055, M["rubber"])


def water_fill(M):
    lathe("CA_FillFlange", [(0, 0), (0.058, 0), (0.058, 0.006), (0.050, 0.012), (0, 0.012)], M["white"],
          (HW, -0.66, 0.42), (0, R(90), 0))
    lathe("CA_FillCap", [(0, 0), (0.040, 0), (0.040, 0.018), (0.036, 0.024), (0, 0.024)], M["white"],
          (HW + 0.012, -0.66, 0.42), (0, R(90), 0))
    lathe("CA_FillRing", [(0.036, 0), (0.0405, 0), (0.0405, 0.004), (0.036, 0.004)], M["blue"],
          (HW + 0.026, -0.66, 0.42), (0, R(90), 0))


def water_heater_door(M):
    x = HW
    box("CA_HeaterDoor", (x - 0.002, x + 0.012), (0.47, 0.85), (0.12, 0.42), M["white"], 0.02, 0, 5, 0.003)
    box("CA_HeaterGrille", (x + 0.010, x + 0.014), (0.51, 0.81), (0.17, 0.37), M["dark"], 0.01, 0, 3)
    for j in range(8):
        z = 0.175 + j * 0.025
        box(f"CA_HeaterSlat{j}", (x + 0.012, x + 0.020), (0.515, 0.805), (z, z + 0.013), M["white"], 0.003, 1, 2)
    for k, (yy, zz) in enumerate(((0.49, 0.14), (0.83, 0.14), (0.49, 0.40), (0.83, 0.40))):
        lathe(f"CA_HeaterScrew{k}", [(0, 0), (0.006, 0), (0.005, 0.002), (0, 0.003)], M["chrome"],
              (x + 0.012, yy, zz), (0, R(90), 0), 16)


def outside_shower(M):
    x = HW
    hs = box("CA_ShowerBox", (x - 0.003, x + 0.062), (0.52, 0.80), (0.62, 0.88), M["white"], 0.016, 0, 5)
    S.cut(hs, S.rbox((0.10, 0.25, 0.23), (x + 0.058, 0.66, 0.75), 0.012, 0, 4), "CA_ShowerCav")
    S.soften(hs, 0.003, 2, 30)
    xb = x + 0.010
    # hand shower in its clip, coiled hose, hot and cold knobs
    lathe("CA_ShowerHandle", [(0, 0), (0.012, 0), (0.013, 0.10), (0.018, 0.13), (0, 0.13)], M["white"],
          (xb + 0.025, 0.575, 0.66), (0, 0, 0), 32)
    lathe("CA_ShowerHead", [(0, 0), (0.036, 0), (0.038, 0.014), (0.031, 0.022), (0, 0.022)], M["white"],
          (xb + 0.028, 0.575, 0.795), (0, R(70), 0), 40)
    lathe("CA_ShowerFace", [(0, 0), (0.031, 0), (0.031, 0.002), (0, 0.002)], M["chrome"],
          (xb + 0.049, 0.575, 0.802), (0, R(70), 0), 40)
    pts = [(xb + 0.022, 0.575, 0.66)]
    for i in range(1, 25):
        a = 2 * math.pi * i / 22
        pts.append((xb + 0.020 + 0.004 * math.sin(a * 3), 0.69 + 0.055 * math.sin(a), 0.72 - 0.055 * math.cos(a) + 0.002 * i))
    S.tube("CA_ShowerHose", pts, 0.0065, M["grey"])
    for k, (yy, mt) in enumerate(((0.725, "red"), (0.765, "blue"))):
        lathe(f"CA_ShowerKnob{k}", [(0, 0), (0.014, 0), (0.014, 0.018), (0.011, 0.024), (0, 0.024)], M["white"],
              (xb, yy, 0.825), (0, R(90), 0), 32)
        lathe(f"CA_ShowerDot{k}", [(0, 0), (0.006, 0), (0.006, 0.001), (0, 0.001)], M[mt],
              (xb + 0.024, yy, 0.825), (0, R(90), 0), 20)
    door = box("CA_ShowerDoor", (0.0, 0.008), (-0.14, 0.14), (-0.26, 0.0), M["white"], 0.016, 0, 5, 0.002)
    ang = R(-100) if STATE.get("shower_open") else 0.0
    S.group("CA_ShowerDoorG", [door], (x + 0.062, 0.66, 0.88), (0, ang, 0))


def cassette(M):
    """Service hatch on the right wall, cassette bay behind it, cassette slid out when open."""
    bay = box("CA_CasBay", (0.52, HW - WT + 0.001), (0.895, 1.145), (0.065, 0.465), M["grey"])
    bcut(bay, "CA_CasBayIn", (0.53, 1.2), (0.905, 1.135), (0.075, 0.455))
    dx = 0.30 if STATE.get("hatch_open") else 0.0
    cx0, cx1 = 0.56 + dx, 0.98 + dx
    parts = [box("CA_CasBody", (cx0, cx1), (0.913, 1.127), (0.08, 0.36), M["lgrey"], 0.025, 1, 5, 0.004),
             box("CA_CasTop", (cx0 + 0.005, cx1 - 0.005), (0.917, 1.123), (0.36, 0.41), M["grey"], 0.02, 1, 4, 0.004),
             box("CA_CasGrip", (cx1 - 0.01, cx1 + 0.012), (0.95, 1.09), (0.33, 0.35), M["black"], 0.008, 1, 3),
             lathe("CA_CasSpout", [(0, 0), (0.022, 0), (0.022, 0.05), (0.018, 0.055), (0, 0.055)], M["grey"],
                   (cx1 - 0.08, 1.02, 0.39), (R(-90), 0, 0), 32),
             lathe("CA_CasLevel", [(0, 0), (0.014, 0), (0.014, 0.002), (0, 0.002)], M["smoke"],
                   (cx1 + 0.0, 1.02, 0.26), (0, R(90), 0), 24)]
    for k, yy in enumerate((0.93, 1.11)):
        parts.append(S.obj(f"CA_CasWheel{k}", S.cyl_bm(0.025, 0.018, (cx0 + 0.05, yy, 0.09), "Y", 32), M["black"]))
    door = box("CA_CasDoor", (0.0, 0.012), (-0.27, 0.0), (0.07, 0.47), M["white"], 0.02, 0, 5, 0.003)
    lock = lathe("CA_CasLock", [(0, 0), (0.014, 0), (0.014, 0.008), (0.010, 0.010), (0, 0.010)], M["black"],
                 (0.012, -0.22, 0.38), (0, R(90), 0), 32)
    grip = box("CA_CasDoorGrip", (0.010, 0.016), (-0.25, -0.19), (0.24, 0.28), M["black"], 0.006, 0, 3)
    ang = R(100) if STATE.get("hatch_open") else 0.0
    S.group("CA_CasDoorG", [door, lock, grip], (HW, 1.155, 0), (0, 0, ang))


def rear_door(M):
    y = YR
    box("CA_DoorFrame", (-0.36, 0.26), (y - 0.004, y + 0.026), (0.10, 1.32), M["frame"], 0.05, 1, 6, 0.004)
    box("CA_DoorPanel", (-0.33, 0.23), (y + 0.010, y + 0.034), (0.13, 1.29), M["skin"], 0.04, 1, 6, 0.003)
    box("CA_DoorGlass", (-0.26, 0.16), (y + 0.032, y + 0.038), (0.86, 1.22), M["glass"], 0.03, 1, 5)
    box("CA_DoorHandle", (0.13, 0.20), (y + 0.034, y + 0.06), (0.66, 0.70), M["black"], 0.01, 1, 3)


# ------------------------------------------------------------------ interior

def galley(M):
    """Left-wall galley, built facing -Y with x along the wall, turned to face the aisle (+X)."""
    parts = []
    D = HW - WT - 0.44                     # cabinet depth to the wall
    car = box("CA_GalCarcass", (-0.40, 0.80), (0.0, D), (WT, 0.86), M["ply"])
    bcut(car, "CA_GalNiche", (-0.385, 0.105), (-0.1, D - 0.02), (WT + 0.005, 0.855))
    bcut(car, "CA_GalSinkNiche", (0.43, 0.81), (0.10, 0.44), (0.70, 0.95))
    parts.append(car)
    # fridge
    parts.append(box("CA_GalFridgeBody", (-0.38, 0.10), (0.0, D - 0.03), (0.05, 0.85), M["fridge"]))
    parts.append(box("CA_GalFridgeDoor", (-0.371, 0.091), (-0.032, 0.0), (0.105, 0.845), M["fridge"], 0.012, 1, 4, 0.004))
    parts.append(box("CA_GalFridgeGrip", (0.055, 0.075), (-0.046, -0.030), (0.40, 0.70), M["black"], 0.006, 1, 3))
    parts.append(box("CA_GalFridgeDisp", (-0.34, -0.27), (-0.035, -0.031), (0.795, 0.823), M["glass"], 0.004, 1, 2))
    for k in range(3):
        x = -0.326 + k * 0.016
        parts.append(box(f"CA_GalFridgeLed{k}", (x, x + 0.009), (-0.0365, -0.0345), (0.802, 0.816), M["led"]))
    parts.append(box("CA_GalFridgeVent", (-0.371, 0.091), (-0.012, 0.0), (0.052, 0.098), M["black"]))
    for k in range(14):
        x = -0.355 + k * 0.032
        parts.append(box(f"CA_GalFridgeSlot{k}", (x, x + 0.020), (-0.0135, -0.010), (0.062, 0.088), M["dark"]))
    # cabinet fronts and pulls
    for k, (z0, z1) in enumerate(((0.70, 0.848), (0.53, 0.692), (0.055, 0.522))):
        parts.append(box(f"CA_GalFront{k}", (0.112, 0.788), (-0.018, 0.0), (z0, z1), M["ply"], 0.004, 1, 2, 0.0015))
        zp = z1 - 0.04 if k < 2 else 0.46
        parts.append(box(f"CA_GalPull{k}", (0.38, 0.52), (-0.034, -0.018), (zp - 0.008, zp + 0.008), M["black"], 0.006, 0, 3))
    # counter with the sink hole
    ct = box("CA_GalCounter", (-0.42, 0.82), (-0.025, D), (0.86, 0.89), M["counter"])
    sx, sy = 0.62, 0.27
    bcut(ct, "CA_GalSinkHole", (sx - 0.17, sx + 0.17), (sy - 0.14, sy + 0.14), (0.80, 0.95))
    S.soften(ct, 0.003, 2, 30)
    parts.append(ct)
    bowl = box("CA_GalSink", (sx - 0.17, sx + 0.17), (sy - 0.14, sy + 0.14), (0.72, 0.89), M["steel"])
    bcut(bowl, "CA_GalSinkIn", (sx - 0.163, sx + 0.163), (sy - 0.133, sy + 0.133), (0.725, 0.95))
    S.soften(bowl, 0.004, 2, 30)
    rim = box("CA_GalSinkRim", (sx - 0.19, sx + 0.19), (sy - 0.16, sy + 0.16), (0.89, 0.894), M["steel"], 0.02, 2, 4)
    bcut(rim, "CA_GalSinkRimIn", (sx - 0.163, sx + 0.163), (sy - 0.133, sy + 0.133), (0.85, 0.95))
    parts += [bowl, rim, S.obj("CA_GalDrain", S.cyl_bm(0.022, 0.003, (sx, sy, 0.7265)), M["chrome"])]
    parts.append(S.obj("CA_GalTapBase", S.cyl_bm(0.022, 0.03, (sx, sy + 0.20, 0.909)), M["chrome"]))
    parts.append(S.tube("CA_GalTap", [(sx, sy + 0.20, 0.92), (sx, sy + 0.20, 1.10), (sx, sy + 0.165, 1.155),
                                      (sx, sy + 0.11, 1.13), (sx, sy + 0.095, 1.07)], 0.011, M["chrome"]))
    parts.append(box("CA_GalTapLever", (sx - 0.006, sx + 0.006), (sy + 0.20, sy + 0.27), (0.925, 0.937), M["chrome"], 0.004, 1, 2))
    # flush 2-burner propane hob with glass lid
    hx, hy = 0.20, 0.26
    parts.append(box("CA_GalHobGlass", (hx - 0.25, hx + 0.25), (hy - 0.17, hy + 0.17), (0.889, 0.896), M["hobglass"],
                     0.02, 2, 4, 0.0015))
    zg = 0.896
    for k, bxx in enumerate((hx - 0.12, hx + 0.12)):
        by = hy + 0.03
        parts.append(lathe(f"CA_GalBurner{k}", [(0, 0), (0.048, 0), (0.048, 0.006), (0.040, 0.012), (0, 0.012)],
                           M["steel"], (bxx, by, zg), segs=48))
        parts.append(lathe(f"CA_GalCap{k}", [(0, 0), (0.034, 0), (0.034, 0.008), (0.030, 0.014), (0, 0.016)],
                           M["iron"], (bxx, by, zg + 0.010), segs=48))
        g = 0.11
        zb = (zg + 0.024, zg + 0.036)
        for j, (a, b) in enumerate((((-g, -g), (g, -g)), ((g, -g), (g, g)), ((g, g), (-g, g)), ((-g, g), (-g, -g)))):
            parts.append(bar(f"CA_GalGrate{k}{j}", (bxx + a[0], by + a[1], zb[0] + 0.006), (bxx + b[0], by + b[1], zb[0] + 0.006),
                             0.011, M["iron"], 2))
        for j, (dx, dy) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
            parts.append(bar(f"CA_GalFinger{k}{j}", (bxx + dx * g, by + dy * g, zb[0] + 0.006),
                             (bxx + dx * 0.05, by + dy * 0.05, zb[0] + 0.010), 0.010, M["iron"], 2))
        for j, (dx, dy) in enumerate(((-g, -g), (g, -g), (g, g), (-g, g))):
            parts.append(S.obj(f"CA_GalFoot{k}{j}", S.cyl_bm(0.006, zb[0] - zg + 0.002, (bxx + dx, by + dy, (zg + zb[0]) / 2)),
                               M["rubber"]))
        kx = hx - 0.06 + 0.12 * k
        parts.append(lathe(f"CA_GalKnob{k}", [(0, 0), (0.019, 0), (0.019, 0.015), (0.016, 0.022), (0, 0.022)],
                           M["black"], (kx, hy - 0.125, zg), segs=40))
        parts.append(box(f"CA_GalKnobMark{k}", (kx - 0.002, kx + 0.002), (hy - 0.142, hy - 0.128), (zg + 0.0215, zg + 0.0225),
                         M["chrome"]))
    lid = box("CA_GalHobLid", (-0.25, 0.25), (0.0, 0.34), (0.0, 0.005), M["smoke"], 0.02, 2, 4)
    S.group("CA_GalHobLidG", [lid], (hx, hy + 0.17, zg + 0.002), (R(80), 0, 0))
    S.group("CA_Galley", [o for o in parts if o.parent is None] +
            [bpy.data.objects["CA_GalHobLidG"]], (-0.44, -0.0, 0), (0, 0, R(90)))
    # galley local x 0.20 -> camper y 0.20; the counter runs y -0.42..0.82


def dinette(M):
    # front bench (over the gas locker at the left end) and the extension box round the locker
    fb = box("CA_BenchFront", (-0.563, 0.55), (YF + WT, -0.704), (WT, 0.505), M["ply"])
    bcut(fb, "CA_BenchFrontIn", (-0.545, 0.53), (YF + WT + 0.018, -0.722), (WT + 0.001, 0.487))
    S.soften(fb, 0.002, 2, 30)
    # plywood cladding round the gas locker (open to the left wall, where the locker door is)
    cl = box("CA_BenchLockBox", (-HW + WT, -0.563), (YF + WT, -0.403), (WT, 0.517), M["ply"])
    bcut(cl, "CA_BenchLockBoxIn", (-1.3, -0.575), (YF + WT - 0.01, -0.415), (WT - 0.01, 0.505))
    S.soften(cl, 0.002, 2, 30)
    box("CA_CushFront", (-HW + WT + 0.005, 0.545), (YF + WT + 0.005, -0.71), (0.505, 0.60), M["cushion"], 0.03, 0, 5, 0.012)
    box("CA_CushBack", (-HW + WT + 0.005, 0.545), (YF + WT, YF + WT + 0.09), (0.61, 0.84), M["cushion"], 0.03, 0, 5, 0.012)
    # side bench over the water tank (hollow, so the cutaway shows its panels)
    sb = box("CA_BenchSide", (0.55, HW - WT), (YF + WT, -0.40), (WT, 0.505), M["ply"])
    bcut(sb, "CA_BenchSideIn", (0.568, HW - WT - 0.001), (YF + WT + 0.001, -0.418), (WT + 0.001, 0.487))
    S.soften(sb, 0.002, 2, 30)
    box("CA_CushSide", (0.555, HW - WT - 0.005), (-0.70, -0.405), (0.505, 0.60), M["cushion"], 0.03, 1, 5, 0.012)
    box("CA_CushSideBack", (HW - WT - 0.09, HW - WT), (-0.70, -0.405), (0.61, 0.84), M["cushion"], 0.03, 1, 5, 0.012)
    box("CA_Table", (-0.25, 0.40), (-0.68, -0.22), (0.715, 0.74), M["counter"], 0.03, 2, 5, 0.003)
    S.obj("CA_TablePole", S.cyl_bm(0.025, 0.675, (0.075, -0.45, WT + 0.3375)), M["chrome"])
    S.obj("CA_TableFoot", S.cyl_bm(0.08, 0.008, (0.075, -0.45, WT + 0.004)), M["chrome"])


def tank(M):
    t = box("CA_Tank", (0.585, 0.955), (-1.12, -0.45), (0.05, 0.36), M["tank"], 0.045, 1, 6, 0.02)
    for k, y in enumerate((-0.92, -0.65)):
        box(f"CA_TankRib{k}", (0.58, 0.96), (y - 0.012, y + 0.012), (0.07, 0.34), M["tank"], 0.01, 1, 3, 0.004)
    box("CA_TankStrap0", (0.58, 0.96), (-1.00, -0.97), (0.36, 0.364), M["black"])
    box("CA_TankStrap1", (0.58, 0.96), (-0.60, -0.57), (0.36, 0.364), M["black"])
    S.tube("CA_TankFill", [(0.86, -0.66, 0.35), (0.86, -0.66, 0.40), (0.90, -0.66, 0.42), (HW - 0.01, -0.66, 0.42)],
           0.019, M["lgrey"])
    lathe("CA_TankSender", [(0, 0), (0.035, 0), (0.035, 0.012), (0, 0.012)], M["grey"], (0.70, -0.80, 0.355), segs=32)
    S.tube("CA_TankWire", [(0.70, -0.80, 0.367), (0.70, -0.80, 0.40), (0.64, -0.70, 0.42), (0.60, -0.50, 0.43)], 0.003,
           M["red"])
    lathe("CA_TankOutlet", [(0, 0), (0.016, 0), (0.016, 0.025), (0, 0.025)], M["white"], (0.70, -0.45, 0.10),
          (R(-90), 0, 0), 24)
    S.tube("CA_TankHose", [(0.70, -0.425, 0.10), (0.70, -0.41, 0.10), (0.64, -0.41, 0.14), (0.60, -0.42, 0.30)], 0.008,
           M["blue"])
    return t


def wet_bath(M):
    box("CA_BathWallF", (0.30, HW - WT), (0.40, 0.415), (WT, ZT - 0.01), M["white"])
    box("CA_BathWallS", (0.30, 0.315), (0.40, YR - WT), (WT, ZT - 0.01), M["white"])
    bench = box("CA_ToiletBench", (0.50, HW - WT), (0.62, YR - WT), (WT, 0.065), M["white"])
    box("CA_ToiletBench2", (0.50, HW - WT), (0.62, 0.89), (0.065, 0.465), M["white"])
    box("CA_ToiletTop", (0.50, HW - WT), (0.62, YR - WT), (0.465, 0.48), M["white"], soft=0.004)
    lathe("CA_ToiletBowl", [(0, 0), (0.17, 0), (0.17, 0.035), (0.155, 0.05), (0, 0.05)], M["white"], (0.74, 0.95, 0.48))
    lathe("CA_ToiletSeat", [(0.12, 0), (0.17, 0), (0.17, 0.015), (0.12, 0.015)], M["lgrey"], (0.74, 0.95, 0.53))
    return bench


def cabover_bed(M):
    box("CA_Mattress", (-HW + WT + 0.01, HW - WT - 0.01), (YN + 0.06, YF + 0.25), (ZCB + WT, ZCB + WT + 0.11),
        M["mattress"], 0.04, 0, 5, 0.02)
    box("CA_BedBoard", (-HW + WT, HW - WT), (YF - 0.02, YF + 0.26), (ZCB, ZCB + WT), M["ply"])


# ------------------------------------------------------------------ pop-up roof

def lid(M, zl):
    parts = []
    L0, L1 = YN - 0.012, YR + 0.012
    ld = S.obj("CA_Lid", S.rbox((2 * HW + 0.024, L1 - L0, LID_T), (0, (L0 + L1) / 2, LID_T / 2), 0.035, 1, 6), M["skin"])
    S.soften(ld, 0.012, 3, 30)
    parts.append(ld)
    parts.append(box("CA_LidSeal", (-HW + 0.004, HW - 0.004), (YN + 0.004, YR - 0.004), (-0.014, 0.001), M["rubber"]))
    parts.append(box("CA_Headliner", (-HW + 0.03, HW - 0.03), (YN + 0.03, YR - 0.03), (-0.024, -0.014), M["lining"]))
    for k, (a, b) in enumerate((((-HW - 0.012, L0, LID_T - 0.012), (HW + 0.012, L0, LID_T - 0.012)),
                                ((-HW - 0.012, L1, LID_T - 0.012), (HW + 0.012, L1, LID_T - 0.012)))):
        parts.append(bar(f"CA_LidCap{k}", a, b, 0.03, M["trim"]))
    # roof vent
    parts.append(box("CA_VentBase", (-0.21, 0.21), (0.45, 0.87), (LID_T, LID_T + 0.02), M["black"], 0.02, 2, 4, 0.003))
    parts.append(box("CA_VentHood", (-0.19, 0.19), (0.47, 0.85), (LID_T + 0.02, LID_T + 0.075), M["grey"], 0.04, 2, 6, 0.012))
    # four 125 W panels on low feet
    for k, (px, py) in enumerate(((-0.37, -1.95), (0.37, -1.95), (-0.37, -0.73), (0.37, -0.73))):
        pp = []
        fr = box(f"CA_Panel{k}_Frame", (-0.335, 0.335), (-0.59, 0.59), (-0.0175, 0.0175), M["pframe"], soft=0.0015)
        bcut(fr, f"CA_Panel{k}_In", (-0.318, 0.318), (-0.573, 0.573), (-0.03, 0.03))
        pp.append(fr)
        pp.append(box(f"CA_Panel{k}_Cells", (-0.319, 0.319), (-0.574, 0.574), (0.009, 0.0135), M["solar"]))
        pp.append(box(f"CA_Panel{k}_Back", (-0.319, 0.319), (-0.574, 0.574), (-0.012, -0.010), M["white"]))
        for j, (fx, fy) in enumerate(((-0.30, -0.50), (0.30, -0.50), (-0.30, 0.50), (0.30, 0.50))):
            pp.append(box(f"CA_Panel{k}_Foot{j}", (fx - 0.02, fx + 0.02), (fy - 0.03, fy + 0.03), (-0.0475, -0.0175), M["black"]))
        S.group(f"CA_PanelG{k}", pp, (px, py, LID_T + 0.0475))
    parts += [bpy.data.objects[f"CA_PanelG{k}"] for k in range(4)]
    parts.append(S.tube("CA_SolarCable", [(0.0, -2.0, LID_T + 0.03), (0.0, -1.3, LID_T + 0.012), (0.08, -0.2, LID_T + 0.008),
                                          (0.30, 0.20, LID_T + 0.008), (0.62, 0.30, LID_T + 0.01), (HW - 0.05, 0.30, LID_T + 0.01)],
                        0.005, M["black"]))
    parts += awning(M, zl)
    S.group("CA_LidG", parts, (0, 0, zl))


def awning(M, zl):
    parts = []
    xc, y0, y1 = HW + 0.012 + 0.062, -1.40, 1.04
    case = box("CA_AwnCase", (xc - 0.056, xc + 0.056), (y0, y1), (0.0, 0.12), M["trim"], 0.03, 1, 5, 0.004)
    parts.append(case)
    for k, y in enumerate((y0 - 0.025, y1)):
        parts.append(box(f"CA_AwnCap{k}", (xc - 0.06, xc + 0.06), (y, y + 0.025), (-0.003, 0.123), M["black"], 0.03, 1, 5))
    for k, y in enumerate((-1.10, -0.18, 0.74)):
        parts.append(box(f"CA_AwnBracket{k}", (HW + 0.010, xc - 0.05), (y - 0.03, y + 0.03), (0.03, 0.09), M["black"]))
    parts.append(box("CA_AwnLight", (xc - 0.03, xc + 0.03), (-0.60, 0.25), (-0.008, 0.0), M["white"]))
    if not STATE.get("awning"):
        return parts
    # rolled out: fabric to a front bar 2.0 m out, two rafters, two legs to the floor, valance
    xo, xb, zb = xc + 0.05, xc + 2.0, -0.21
    ya, yb = y0 + 0.05, y1 - 0.05

    def fab(u, v):
        y = ya + (yb - ya) * u
        x = xo + (xb - xo) * v
        z = 0.01 + (zb - 0.01) * v - 0.055 * math.sin(math.pi * v) * math.sin(math.pi * u) ** 0.7 \
            + 0.004 * math.sin(u * 37 + v * 3) * math.sin(math.pi * v)
        return (x, y, z)
    parts.append(grid("CA_AwnFabric", fab, 60, 30, M["awnfab"], 0.002))

    def val(u, v):
        y = ya + (yb - ya) * u
        return (xb + 0.025 + 0.004 * math.sin(u * 41), y, zb - 0.01 - 0.15 * v)
    parts.append(grid("CA_AwnValance", val, 60, 4, M["awnfab"], 0.002))
    parts.append(S.obj("CA_AwnBar", S.cyl_bm(0.022, yb - ya + 0.04, (xb, (ya + yb) / 2, zb), "Y", 32), M["anod"]))
    floor = -(Z0 + zl)
    for k, y in enumerate((ya, yb)):
        parts.append(bar(f"CA_AwnRafter{k}", (xo, y, 0.0), (xb, y, zb), 0.026, M["anod"]))
        sy = -0.08 if k == 0 else 0.08
        parts.append(bar(f"CA_AwnLeg{k}", (xb, y, zb - 0.02), (xb + 0.10, y + sy, floor + 0.012), 0.032, M["anod"]))
        parts.append(box(f"CA_AwnFoot{k}", (xb + 0.04, xb + 0.16), (y + sy - 0.06, y + sy + 0.06), (floor, floor + 0.012),
                         M["black"], 0.01, 2, 3))
    return parts


def soft_walls(M, zl):
    """Canvas walls between the body top and the raised lid, with zipped windows, and the quilted thermal
    pack inside them; plus the lift struts."""
    XS, YNs, YRs = HW - 0.015, YN + 0.015, YR - 0.015
    walls = {"R": ((XS, YNs), (0, 1), (1, 0), YRs - YNs), "B": ((XS, YRs), (-1, 0), (0, 1), 2 * XS),
             "L": ((-XS, YRs), (0, -1), (-1, 0), YRs - YNs), "F": ((-XS, YNs), (1, 0), (0, -1), 2 * XS)}
    h = zl - ZT

    def pt(w, s, v, off=0.0, quilt=False):
        (px, py), (ux, uy), (nx, ny), L = walls[w]
        f = min(1.0, s / 0.12, (L - s) / 0.12)
        g = math.sin(math.pi * v)
        d = -(0.020 * g + 0.004 * g * math.sin(s * 9 + v * 2) + 0.0015 * g * math.sin(s * 23)) * f + off
        # loose fabric bunching into small folds just under the lid and above the body rail
        d -= (0.007 * math.exp(-((v - 0.93) / 0.05) ** 2) * (0.6 + 0.4 * math.sin(s * 5.0))
              + 0.004 * math.exp(-((v - 0.06) / 0.04) ** 2)) * (1 + math.sin(s * 31 + math.sin(s * 7) * 2)) * f
        if quilt:
            zz = v * h
            seam = min(1.0, abs(math.sin(math.pi * s / 0.62)) * 5)
            d -= 0.013 * abs(math.sin(math.pi * zz / 0.11)) ** 0.6 * seam * min(1.0, v * 12, (1 - v) * 12)
        return (px + ux * s + nx * d, py + uy * s + ny * d, ZT + v * h)

    for w, (_, _, _, L) in walls.items():
        grid(f"CA_Soft{w}", lambda u, v, w=w, L=L: pt(w, u * L, v), max(8, int(L / 0.03)), 24, M["canvas"])
        grid(f"CA_Quilt{w}", lambda u, v, w=w, L=L: pt(w, 0.04 + u * (L - 0.08), 0.03 + 0.94 * v, -0.045, True),
             max(8, int(L / 0.025)), 64, M["quilt"])
    wins = [("R", -1.95 - YNs, 0.70), ("R", -0.01 - YNs, 0.70), ("L", YRs + 1.95, 0.70), ("L", YRs - 0.30, 0.70),
            ("F", XS, 0.80), ("B", XS - 0.05, 0.50)]
    for k, (w, sc, ww) in enumerate(wins):
        grid(f"CA_SoftZip{k}", lambda u, v, w=w, sc=sc, ww=ww: pt(w, sc - ww / 2 - 0.02 + (ww + 0.04) * u, 0.16 + 0.68 * v, 0.002),
             int(ww / 0.03), 16, M["zip"])
        grid(f"CA_SoftWin{k}", lambda u, v, w=w, sc=sc, ww=ww: pt(w, sc - ww / 2 + ww * u, 0.20 + 0.60 * v, 0.004),
             int(ww / 0.03), 16, M["softwin"])
    for k, (x, y) in enumerate(((HW - 0.08, YR - 0.10), (-HW + 0.08, YR - 0.10), (HW - 0.08, YN + 0.45), (-HW + 0.08, YN + 0.45))):
        S.obj(f"CA_Strut{k}", S.cyl_bm(0.011, 0.40, (x, y, ZT - 0.05)), M["black"])
        S.obj(f"CA_StrutRod{k}", S.cyl_bm(0.005, zl - ZT - 0.15, (x, y, (ZT + 0.15 + zl) / 2)), M["chrome"])


# ------------------------------------------------------------------ assembly, cutaways, cameras

def tray():
    FM = FT.mats()
    FT.deck(FM)
    FT.lamps(FM)
    FT.underside(FM)
    # the tray's taller front lip would sit inside the camper floor: use a flush one
    bpy.data.objects.remove(bpy.data.objects["FT_FrontLip"], do_unlink=True)
    zt = FT.ZD + 0.010
    lip = S.obj("FT_FrontLip", S.box_bm((FT.W, FT.PW, FT.PH), (0, -FT.HL + FT.PW / 2, zt - FT.PH / 2)), FM["coat"])
    S.soften(lip, 0.004, 3, 30)


def build_model():
    S.clear_product()
    M = mats()
    tray()
    tray_objs = {o.name for o in S.prod_coll().objects}
    zl = 2.04 if STATE.get("roof_up", True) else 1.38
    shell(M)
    trims(M)
    windows(M)
    gas_locker_door(M)
    gas_locker(M)
    water_fill(M)
    water_heater_door(M)
    outside_shower(M)
    cassette(M)
    rear_door(M)
    galley(M)
    dinette(M)
    tank(M)
    wet_bath(M)
    cabover_bed(M)
    lid(M, zl)
    soft_walls(M, zl)
    top = [o for o in S.prod_coll().objects if o.parent is None and o.name not in tray_objs]
    S.group("CA_Camper", top, (0, 0, Z0))
    rig = [o for o in S.prod_coll().objects if o.parent is None]
    S.group("CA_Rig", rig)
    return M


def _wbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]


def cutaway(lo_l, hi_l, M, keep=(), name="CA_Cut"):
    """Cut a camper-local box out of everything it touches (except names starting with `keep`): solids get
    a boolean whose cut faces take the section colour, thin surfaces lose the faces inside, curves hide."""
    bpy.context.view_layer.update()
    cg = bpy.data.objects["CA_Camper"].matrix_world
    lo = cg @ Vector(lo_l)
    hi = cg @ Vector(hi_l)
    size = hi - lo
    cutter = S.obj(name, S.box_bm(tuple(size), tuple((lo + hi) / 2)), M["section"], smooth=False)
    cutter.hide_render = True
    cutter.display_type = "WIRE"
    for o in list(S.prod_coll().objects):
        if o is cutter or o.hide_render or o.type not in ("MESH", "CURVE") or o.name.startswith("FT_"):
            continue
        if any(o.name.startswith(k) for k in keep):
            continue
        a, b = _wbox(o)
        if any(a[i] > hi[i] or b[i] < lo[i] for i in range(3)):
            continue
        if o.type == "CURVE" or all(a[i] >= lo[i] and b[i] <= hi[i] for i in range(3)):
            o.hide_render = True
            o.hide_viewport = True
            continue
        if o.get("thin"):
            bm = bmesh.new()
            bm.from_mesh(o.data)
            mw = o.matrix_world
            dead = [f for f in bm.faces if all(lo[i] <= (mw @ f.calc_center_median())[i] <= hi[i] for i in range(3))]
            bmesh.ops.delete(bm, geom=dead, context="FACES")
            bm.to_mesh(o.data)
            bm.free()
            continue
        md = o.modifiers.new(name, "BOOLEAN")
        md.operation = "DIFFERENCE"
        md.solver = "EXACT"
        md.object = cutter
        md.material_mode = "TRANSFER"


def aim(target_l, azim, elev, width, lens=85):
    bpy.context.view_layer.update()
    t = bpy.data.objects["CA_Camper"].matrix_world @ Vector(target_l)
    cam = bpy.context.scene.camera
    cam.data.lens = lens
    a, e = R(azim), R(elev)
    dirv = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = t + dirv * (width / 2 / (18 / lens))
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.shift_x, cam.data.shift_y = 0.0, 0.02
    return cam, t


def cam_fill(cam, t, power):
    """Soft camera-side fill for cutaways and close crops, so interiors are not lost in shadow."""
    d = (cam.location - t)
    loc = t + d * 0.8 + Vector((0, 0, 0.6))
    lt = studio.area_light("ShotFill", tuple(loc), tuple(t), max(1.0, d.length * 0.5), power)
    lt.visible_camera = False
    return lt


CUT_GALLEY = ((0.25, -0.95, 0.046), (1.45, 0.39, 2.5))
SHOTS = {
    ITEM: {},
    "camper-fridge": dict(cut=CUT_GALLEY, keep=("CA_Gal",), hide=("CA_Table",), target=(-0.44, -0.16, 0.50),
                          azim=78, elev=12, width=1.6, fill=120),
    "camper-hob": dict(cut=CUT_GALLEY, keep=("CA_Gal",), hide=("CA_Table",), target=(-0.70, 0.20, 0.93),
                       azim=72, elev=38, width=0.85, fill=80),
    "camper-lpg-bottles": dict(state={"locker_open": True}, target=(-HW - 0.05, -0.78, 0.27), azim=-62, elev=20,
                               width=1.05, fill=60),
    "fresh-water-tank": dict(cut=((0.56, -1.10, 0.046), (1.45, -0.46, 0.70)), keep=("CA_Tank", "CA_Fill"),
                             target=(0.78, -0.78, 0.25), azim=60, elev=28, width=1.05, fill=60),
    "camper-shower-heater": dict(state={"shower_open": True}, target=(HW + 0.03, 0.66, 0.51), azim=72, elev=12,
                                 width=1.35, fill=40),
    "cassette-toilet": dict(state={"hatch_open": True}, target=(HW + 0.12, 1.02, 0.28), azim=50, elev=22,
                            width=0.85, fill=40),
    "roof-solar-panels": dict(target=(0.0, -1.33, 2.04 + LID_T + 0.05), azim=35, elev=45, width=3.3),
    "awning": dict(state={"awning": True}, view="whole", elev=18, azim=40),
    "thermal-pack": dict(cut=((0.25, -2.85, 0.95), (1.45, 0.39, 2.5)), hide=("CA_LidG", "CA_Lid", "CA_Headliner",
                         "CA_Panel", "CA_Vent", "CA_Awn", "CA_Solar"), target=(-0.50, -0.95, 1.62), azim=50, elev=30,
                         width=3.0, fill=120),
}


def build_all(final=False, shot=ITEM):
    sp = SHOTS[shot]
    STATE.clear()
    STATE.update(sp.get("state", {}))
    studio.clear_scene()
    studio.build_studio(product_scale=2.4)
    # a 4 m subject needs a much bigger sweep than the default (the camera sees past its edges)
    bpy.data.objects.remove(bpy.data.objects["Studio_Sweep"], do_unlink=True)
    studio.build_sweep(width=44.0, depth=30.0, height=20.0, radius=4.0)
    M = build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=sp.get("elev", 20), azim_deg=sp.get("azim", 35))
    for o in S.prod_coll().objects:
        if any(o.name.startswith(nm) for nm in sp.get("hide", ())):
            o.hide_render = o.hide_viewport = True
    if "cut" in sp:
        cutaway(*sp["cut"], M, keep=sp.get("keep", ()))
    if "target" in sp:
        cam, t = aim(sp["target"], sp["azim"], sp["elev"], sp["width"])
        if sp.get("fill"):
            cam_fill(cam, t, sp["fill"])
    else:
        studio.fit_frame(0.84 if shot == "awning" else 0.80, 0.80)
    if final:
        studio.save_blend(shot)
        studio.final(shot)
