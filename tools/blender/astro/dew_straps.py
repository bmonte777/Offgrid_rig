"""TS-Optics DH40 telescope dew-heater strap, hero model (item: data/items/astro/dew-straps.json).

pick.dimensions_mm is null; the size comes from the pick itself: 40 cm strap for a 127 mm tube
(closed ring about 127 mm across) with a 1 m lead and RCA plug. Band width (40 mm) and
thickness (4 mm) are estimates from the Teleskop-Express photos, no search. One of the two
straps is shown (quantity 2). Scripted soft good, no outside assets: black neoprene band
(materials.fabric) closed into a ring as it sits on the tube, with bound edges, the hook-and-loop
overlap, a printed label patch, the moulded cable exit, and the lead lying in a loose coil to
the nickel RCA plug.

The strap builder `strap()` is shared with lens_dew_strap.py.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/dew_straps.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math, random
import bpy
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "dew-straps"
CR = 0.0018


def strap_mats(p):
    M = S.port_mats(p)
    M.update({
        "band": MAT.fabric(f"{p}_Band", "#1d1e20", 0.88, 1600, 0.35, 0.35),
        "bind": MAT.fabric(f"{p}_Bind", "#141516", 0.80, 2600, 0.30, 0.5),
        "hook": MAT.fabric(f"{p}_Hook", "#111213", 0.95, 5000, 0.6, 0.1),
        "over": MAT.plastic(f"{p}_Over", "#151618", 0.5, 2600, 0.05),
        "cable": MAT.rubber(f"{p}_Cable", "#121314", 0.55),
        "label": MAT.plastic(f"{p}_Label", "#e9e8e3", 0.55, 1500, 0.02),
        "ink": MAT.simple(f"{p}_Ink", "#1b1c1e", 0.5),
        "inkred": MAT.simple(f"{p}_InkRed", "#c7312a", 0.5),
        "prt": MAT.simple(f"{p}_Print", "#e4e6e8", 0.5),
        "chrome": MAT.metal(f"{p}_Chrome", "#d4d6d8", 0.16),
        "red": MAT.plastic(f"{p}_Red", "#c0221d", 0.42, 2600, 0.03),
    })
    return M


def strap(p, M, dia, width, thick, label=("TS", "OPTICS", "DEW HEATER"), exit_deg=-70, label_deg=-100):
    """Closed strap ring standing on the floor (axis Z), outer diameter `dia`. Returns the cable
    exit point (x, y, z) and the outward direction angle (deg)."""
    r_o, r_i = dia / 2, dia / 2 - thick
    ring = S.obj(f"{p}_Band", S.cyl_bm(r_o, width - 0.003, (0, 0, width / 2), "Z", 128), M["band"])
    S.cut(ring, S.cyl_bm(r_i, width + 0.01, (0, 0, width / 2), "Z", 128), f"{p}_Bore_cut")
    # bound edges: binding tape tori at top and bottom rims
    import bmesh
    for k, z in enumerate((0.0016, width - 0.0016)):
        cu_pts = [((r_o + r_i) / 2 * math.cos(a), (r_o + r_i) / 2 * math.sin(a), z)
                  for a in [2 * math.pi * i / 64 for i in range(65)]]
        t = S.tube(f"{p}_Bind{k}", cu_pts, thick / 2 + 0.0006, M["bind"], smooth_pts=False, res=2, bevel_res=4)
        t.data.splines[0].use_cyclic_u = True
    # hook-and-loop overlap: a flap on the outside, 55 mm of arc ending at the cable exit
    arc = min(0.055, 2 * math.pi * r_o * 0.12)
    a0, a1 = math.radians(exit_deg) - arc / r_o, math.radians(exit_deg) + 0.010 / r_o
    flap = S.obj(f"{p}_Flap", S.cyl_bm(r_o + 0.0016, width - 0.006, (0, 0, width / 2), "Z", 128), M["hook"])
    S.cut(flap, S.cyl_bm(r_o - 0.0001, width, (0, 0, width / 2), "Z", 128), f"{p}_FlapIn_cut")
    # keep only the arc a0..a1 with a wedge cutter (intersect)
    wedge = bmesh.new()
    R = r_o * 2
    vs = [wedge.verts.new((0, 0, -0.01)), wedge.verts.new((0, 0, width + 0.01))]
    ring_pts = []
    steps = 8
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ring_pts.append((wedge.verts.new((R * math.cos(a), R * math.sin(a), -0.01)),
                         wedge.verts.new((R * math.cos(a), R * math.sin(a), width + 0.01))))
    for i in range(steps):
        (b0, t0), (b1, t1) = ring_pts[i], ring_pts[i + 1]
        wedge.faces.new((b0, b1, t1, t0))
        wedge.faces.new((vs[0], b1, b0))
        wedge.faces.new((vs[1], t0, t1))
    wedge.faces.new((vs[0], ring_pts[0][0], ring_pts[0][1], vs[1]))
    wedge.faces.new((vs[1], ring_pts[-1][1], ring_pts[-1][0], vs[0]))
    bmesh.ops.recalc_face_normals(wedge, faces=wedge.faces)
    S.cut(flap, wedge, f"{p}_FlapArc_cut", op="INTERSECT")
    S.soften(flap, 0.0006, 2, 35)
    # label patch, tangent at the front of the ring (facing the camera ~ -55 deg)
    la = math.radians(label_deg)
    lx, ly = (r_o + 0.0003) * math.cos(la), (r_o + 0.0003) * math.sin(la)
    lw, lh = min(0.030, dia * 0.28), min(0.016, width * 0.55)
    rot = (math.radians(90), 0, la + math.radians(90))
    S.plate(f"{p}_Label", lw, lh, (lx, ly, width / 2), M["label"], facing=rot, r=0.0015)
    off = 0.00025
    nx, ny = math.cos(la), math.sin(la)
    tx, ty = -ny, nx
    def at(u, v):
        return (lx + nx * off + tx * u, ly + ny * off + ty * u, width / 2 + v)
    S.text(f"{p}_L1", label[0], "segoeuib.ttf", lh * 0.42, at(-lw * 0.40, -lh * 0.05), M["inkred"], facing=rot,
           extrude=0.00003)
    S.text(f"{p}_L2", label[1], "segoeuib.ttf", lh * 0.30, at(-lw * 0.40 + lh * 0.62, -lh * 0.05), M["ink"],
           facing=rot, extrude=0.00003, spacing=1.1)
    S.text(f"{p}_L3", label[2], "segoeuib.ttf", lh * 0.20, at(-lw * 0.40, -lh * 0.33), M["ink"], facing=rot,
           extrude=0.00003, spacing=1.15)
    # moulded cable exit block at the flap end
    ea = math.radians(exit_deg)
    ex, ey = (r_o + 0.004) * math.cos(ea), (r_o + 0.004) * math.sin(ea)
    blk = S.obj(f"{p}_Exit", S.rbox((0.008, 0.016, 0.012), (0, 0, 0), 0.003, 2, 8), M["over"])
    S.soften(blk, 0.0008, 2, 35)
    blk.location = (ex, ey, 0.010)
    blk.rotation_euler = (0, 0, ea)
    return (ex + 0.005 * math.cos(ea), ey + 0.005 * math.sin(ea), 0.010), exit_deg


def rca_plug(p, M):
    """RCA plug along +X, cable end at x=0."""
    out = [S.obj(f"{p}_Relief", S.cyl_bm(CR * 1.3, 0.009, (-0.002, 0, 0), "X", 24, r2=CR * 2.2), M["over"]),
           S.soften(S.obj(f"{p}_Body", S.cyl_bm(0.0050, 0.020, (0.012, 0, 0), "X", 32), M["over"]), 0.0006, 2, 35),
           S.obj(f"{p}_Band", S.cyl_bm(0.00505, 0.003, (0.017, 0, 0), "X", 32), M["red"])]
    sh = S.obj(f"{p}_Shell", S.cyl_bm(0.0042, 0.008, (0.026, 0, 0), "X", 32), M["chrome"])
    S.cut(sh, S.cyl_bm(0.0036, 0.008, (0.028, 0, 0), "X", 32), f"{p}_Shell_cut")
    out += [sh, S.obj(f"{p}_Pin", S.cyl_bm(0.0008, 0.010, (0.027, 0, 0), "X", 16), M["chrome"])]
    return out


def lead(p, M, start, start_deg, path_xy, plug_parts, plug_z):
    """Cable from the exit (start, heading start_deg) down to the floor, along path_xy, to a plug."""
    a = math.radians(start_deg)
    ux, uy = math.cos(a), math.sin(a)
    pts = [start, (start[0] + ux * 0.012, start[1] + uy * 0.012, start[2] - 0.002),
           (start[0] + ux * 0.026, start[1] + uy * 0.026, CR + 0.001)]
    pts += [(x, y, CR) for x, y in path_xy]
    S.tube(f"{p}_Cable", pts, CR, M["cable"], res=6, bevel_res=4)
    e, f = pts[-1], pts[-2]
    ang = math.atan2(e[1] - f[1], e[0] - f[0])
    S.group(f"{p}_PlugGrp", plug_parts, (e[0], e[1], plug_z), (0, 0, ang))


def build_model():
    S.clear_product()
    M = strap_mats("DH")
    exit_pt, exit_deg = strap("DH", M, 0.127, 0.040, 0.004, exit_deg=-20)
    # lead: out to the right, a loose loop in front, plug at the front left
    random.seed(4)
    path = [(0.105, -0.050), (0.135, -0.090), (0.120, -0.125), (0.070, -0.140), (0.020, -0.128), (-0.010, -0.105),
            (0.010, -0.090), (0.050, -0.098), (0.085, -0.118), (0.080, -0.150), (0.030, -0.168), (-0.040, -0.160)]
    lead("DH", M, exit_pt, exit_deg, path, rca_plug("DH_Rca", M), 0.0050)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.74, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
