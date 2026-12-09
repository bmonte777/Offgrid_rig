"""Plumbing fittings and hose, flat-lay hero (item: data/items/water/plumbing-fittings.json).

Kit shown as an overhead-angle flat-lay (catalogue/DESIGN.md, "Kits and assemblies") of what the
pick lists (generic): a coil of clear braided food-grade hose, a coil of grey ribbed drain hose for
the run from the camper outlet to the grey-water containers, barbed T-pieces, straight joiners and
an elbow, stainless hose clamps and a pump inlet strainer (clear bowl with a stainless mesh screen,
in the style of the Shurflo strainer the pick names, shown without branding). Sizes are estimates
(match the factory hose sizes before buying): 1/2 in (12.7 mm ID, 19 mm OD) clear hose, 25 mm
drain hose, fittings for 1/2 in hose, strainer about 95 x 45 x 85 mm. No outside assets: scripted
with tools/blender/parts.py and lights.py (lens material); nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/plumbing_fittings.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, parts as P, lights as L
for _m in (MAT, S, studio, SF, P, L):
    importlib.reload(_m)

ITEM = "plumbing-fittings"
R = math.radians


def mats():
    return {
        "clear": L.lens_material("PF_ClearHose", "#e6f0f2", 0.08, 1.45),
        "drain": P.ribbed_rubber("PF_Drain", "#8d9195", 0.0045, "Z", 0.6, 0.6),
        "nylon": MAT.plastic("PF_Nylon", "#ecebe5", 0.38, 2600, 0.03),
        "black": MAT.plastic("PF_Black", "#1a1b1d", 0.42, 2600, 0.04),
        "bowl": L.lens_material("PF_Bowl", "#eef3f4", 0.05, 1.5),
        "mesh": MAT.metal("PF_Mesh", "#b9bcbf", 0.35),
        "steel": MAT.metal("PF_Steel", "#c6c9cc", 0.25),
        "screw": MAT.metal("PF_Screw", "#9ea2a6", 0.3),
        "hole": MAT.simple("PF_Hole", "#121212", 0.8),
    }


def barb_prof(r_hose, length, z0=0.0):
    """(r, z) profile of a barbed hose tail from z0 along +Z: three barbs, then the tip."""
    out = []
    bl = length / 3.4
    for i in range(3):
        z = z0 + i * bl
        out += [(r_hose * 1.05, z), (r_hose * 1.25, z + bl * 0.08), (r_hose * 0.92, z + bl * 0.95)]
    out += [(r_hose * 0.92, z0 + length), (r_hose * 0.55, z0 + length), (0, z0 + length)]
    return out


def barb_arm(name, M, r_hose, length, base, dirv):
    """Barbed tail on a fitting body, built along +Z then turned to dirv (unit (x, y, z))."""
    prof = [(0, base), (r_hose * 1.15, base)] + barb_prof(r_hose, length, base)
    ob = S.obj(name, S.lathe_bm(prof, (0, 0, 0), 40), M["nylon"])
    hole = S.obj(name + "_H", S.cyl_bm(r_hose * 0.55, 0.0004, (0, 0, base + length + 0.0001), "Z", 24), M["hole"])
    from mathutils import Vector
    q = Vector((0, 0, 1)).rotation_difference(Vector(dirv))
    for o in (ob, hole):
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = q
        S.sharpen(o, 40)
    return [ob, hole]


def tee(name, M, loc, rot_z, r_hose=0.0062):
    hub = S.obj(f"{name}_Hub", S.cyl_bm(r_hose * 1.45, 0.024, (0, 0, 0), "X", 40), M["nylon"])
    br = S.obj(f"{name}_Br", S.cyl_bm(r_hose * 1.45, 0.012, (0, 0.006, 0), "Y", 40), M["nylon"])
    parts = [hub, br]
    for k, d in enumerate(((1, 0, 0), (-1, 0, 0), (0, 1, 0))):
        parts += barb_arm(f"{name}_A{k}", M, r_hose, 0.022, 0.010, d)
    return S.group(name, parts, (loc[0], loc[1], r_hose * 1.45), (0, 0, rot_z))


def joiner(name, M, loc, rot_z, r_hose=0.0062, elbow=False):
    if elbow:
        hub = S.obj(f"{name}_Hub", S.lathe_bm([(0, -0.009), (r_hose * 1.45, -0.009), (r_hose * 1.45, 0.009), (0, 0.009)],
                                                (0, 0, 0), 40), M["nylon"])
        hub.rotation_euler = (R(90), 0, 0)
        parts = [hub] + barb_arm(f"{name}_A0", M, r_hose, 0.022, 0.006, (1, 0, 0)) + \
            barb_arm(f"{name}_A1", M, r_hose, 0.022, 0.006, (0, 1, 0))
    else:
        hub = S.obj(f"{name}_Hub", S.cyl_bm(r_hose * 1.6, 0.010, (0, 0, 0), "X", 6), M["nylon"])
        S.soften(hub, 0.0005, 2, 30)
        parts = [hub] + barb_arm(f"{name}_A0", M, r_hose, 0.022, 0.005, (1, 0, 0)) + \
            barb_arm(f"{name}_A1", M, r_hose, 0.022, 0.005, (-1, 0, 0))
    return S.group(name, parts, (loc[0], loc[1], r_hose * 1.6), (0, 0, rot_z))


def strainer(M, loc, rot_z):
    """Inline pump strainer standing on its bowl: black head with two barbed ports, clear bowl with
    a stainless mesh screen inside and a threaded bowl ring."""
    zb = 0.058
    parts = []
    bowl = S.obj("ST_Bowl", S.lathe_bm([(0, 0.0), (0.016, 0.0), (0.019, 0.004), (0.020, 0.010), (0.020, zb), (0, zb)],
                                        (0, 0, 0), 64), M["bowl"])
    mesh = S.obj("ST_Mesh", P.ring_bm(0.0110, 0.0100, zb - 0.010, (0, 0, 0.008), 48), M["mesh"])
    mcap = S.obj("ST_MeshCap", S.cyl_bm(0.0110, 0.002, (0, 0, 0.008), "Z", 48), M["black"])
    ringb = S.obj("ST_Ring", S.cyl_bm(0.0235, 0.012, (0, 0, zb + 0.004), "Z", 64), M["black"])
    S.soften(ringb, 0.0008, 2, 30)
    for i in range(24):
        a = 2 * math.pi * i / 24
        rb = S.box_bm((0.0016, 0.0016, 0.010), (0, 0, 0))
        P._place(rb, (0, 0, a), (0.0235 * math.cos(a), 0.0235 * math.sin(a), zb + 0.004))
        parts.append(S.obj(f"ST_Rib{i}", rb, M["black"]))
    head = S.obj("ST_Head", S.rbox((0.046, 0.040, 0.026), (0, 0, zb + 0.023), 0.006, 0, 4), M["black"])
    S.soften(head, 0.0012, 3, 30)
    parts += [bowl, mesh, mcap, ringb, head]
    for sx in (-1, 1):
        port = S.obj(f"ST_Port{sx}", S.cyl_bm(0.0095, 0.012, (sx * 0.028, 0, zb + 0.023), "X", 6), M["black"])
        S.soften(port, 0.0006, 2, 30)
        parts.append(port)
        for o in barb_arm(f"ST_Barb{sx}", M, 0.0062, 0.022, 0.0, (sx, 0, 0)):
            o.location = (sx * 0.034, 0, zb + 0.023)
            o.data.materials[0] = M["hole"] if o.name.endswith("_H") else M["black"]
            parts.append(o)
    arrow = S.obj("ST_Arrow", S.box_bm((0.020, 0.003, 0.0003), (0, 0, zb + 0.0362)), M["steel"])
    tip = S.obj("ST_ArrowTip", S.cyl_bm(0.004, 0.0003, (0.011, 0, zb + 0.0362), "Z", 3), M["steel"])
    parts += [arrow, tip]
    return S.group("ST", parts, loc, (0, 0, rot_z))


def build_model():
    S.clear_product()
    M = mats()
    # clear braided hose coil, left
    pts = P.coil_pts((0, 0), 0.060, 2.4, 0.0095, lead_out=0.08, wobble=0.003)
    h = P.hose("CH_Hose", pts, 0.0095, 0.0064, M["clear"], res=8)
    S.group("CH", [h], (-0.150, 0.030, 0), (0, 0, R(15)))
    # grey drain hose coil, back right
    pts = P.coil_pts((0, 0), 0.070, 1.6, 0.0145, lead_out=0.06, wobble=0.004)
    d = P.hose("DH_Hose", pts, 0.0145, 0.0125, M["drain"], res=8)
    S.group("DH", [d], (0.130, 0.125, 0), (0, 0, R(-40)))
    # fittings in front
    tee("T1", M, (-0.020, -0.090, 0), R(10))
    tee("T2", M, (0.030, -0.110, 0), R(-25))
    joiner("J1", M, (0.085, -0.080, 0), R(70))
    joiner("J2", M, (0.115, -0.095, 0), R(80))
    joiner("EL", M, (0.135, -0.150, 0), R(200), elbow=True)
    for i, (x, y, r) in enumerate(((-0.075, -0.120, 0.012), (-0.045, -0.140, 0.012), (-0.090, -0.155, 0.017))):
        P.worm_clamp(f"CL{i}", r, 0.009, (x, y, 0), M["steel"], M["screw"], rot=(0, 0, R(50 * i)))
    strainer(M, (0.235, -0.100, 0), R(-20))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.78, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
