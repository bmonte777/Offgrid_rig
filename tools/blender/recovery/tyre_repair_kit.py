"""ARB Speedy Seal Series II tyre plug kit (ARB 10000011), flat-lay hero
(item: data/items/recovery/tyre-repair-kit.json).

pick.dimensions_mm is null. Shown as a kit flat-lay (catalogue/DESIGN.md, "Kits and assemblies") of the
parts the item names: the zipped black case, T-handle insertion needle and T-handle spiral reamer, a
fan of repair cords out of the 40, long-nose pliers, valve cores with the valve-core tool and the pencil
gauge. Sizes are estimates from maker photos (no WebSearch: ARB publishes none): case about
240 x 160 x 55 mm, T-handles 95 mm across with 95 mm shafts, cords 100 x 6 mm, pliers 160 mm, pencil
gauge 130 mm. The case is a stuffed fabric pillow (tools/blender/soft.py) with piping, a zip and the
red ARB patch; the tools are lofted, lathed and extruded parts.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/tyre_repair_kit.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector, Matrix
import materials as MAT, shapes as S, studio, soft as SF
for _m in (MAT, S, studio, SF):
    importlib.reload(_m)

ITEM = "tyre-repair-kit"
W, D, H = 0.240, 0.160, 0.055
R = 0.018


def mats():
    return {
        "case": MAT.fabric("TR_Case", "#1c1d1f", 0.88, weave=2600, strength=0.3, sheen=0.3),
        "bind": MAT.fabric("TR_Bind", "#121314", 0.8, weave=3000, strength=0.2, sheen=0.3),
        "tape": MAT.fabric("TR_Tape", "#161718", 0.8, weave=3000, strength=0.2, sheen=0.3),
        "zip": MAT.threaded("TR_Zip", "#1c1c1d", 0.45, 0.0011, "X"),
        "metal": MAT.metal("TR_Metal", "#5b5d60", 0.35),
        "pull": MAT.rubber("TR_Pull", "#1d1d1e", 0.6),
        "patch": MAT.rubber("TR_Patch", "#c3161c", 0.55),
        "white": MAT.simple("TR_White", "#f0f0ec", 0.5),
        "handle": MAT.plastic("TR_Handle", "#1a1b1d", 0.5, 2600, 0.06),
        "chrome": MAT.metal("TR_Chrome", "#d5d7d9", 0.18),
        "rasp": MAT.threaded("TR_Rasp", "#b4b7ba", 0.32, 0.0018, "Z"),
        "cord": MAT.rubber("TR_Cord", "#4a3424", 0.45),
        "red_dip": MAT.rubber("TR_RedDip", "#b3191d", 0.55),
        "black": MAT.plastic("TR_Black", "#18191b", 0.48, 2600, 0.05),
        "atram": MAT.metal("TR_Atram", "#4b4e53", 0.42),
        "brass": MAT.metal("TR_Brass", "#bf9f5c", 0.3),
        "scale": MAT.simple("TR_Scale", "#f2f2ee", 0.4),
        "ink": MAT.simple("TR_Ink", "#141516", 0.5),
        "hole": MAT.simple("TR_Hole", "#070707", 0.85),
    }


def case(M, loc):
    """Built at the origin, then every new top-level object (zip tape and pull tabs included) is
    gathered under one group and moved to loc."""
    before = {o.name for o in S.prod_coll().objects}
    parts = []
    zc = H * 0.52
    lo = SF.pillow("TR_Base", (W, D, zc + 0.005), (0, 0, (zc + 0.005) / 2), R, M["case"], bulge=0.003,
                   bulge_sides=0.003, cuts=48, wr=0.0014, wr_scale=0.02)
    hh = H - zc + 0.005
    lid = SF.pillow("TR_Lid", (W, D, hh), (0, 0, zc - 0.005 + hh / 2), R, M["case"], bulge=0.008,
                    bulge_sides=0.004, cuts=48, sag=0.002, wr=0.0018, wr_scale=0.018)
    parts += [lo, lid]
    for k, dz in enumerate((-0.0050, 0.0050)):
        parts.append(S.tube(f"TR_Pipe{k}", SF.rrect_pts(W / 2 + 0.003, D / 2 + 0.003, R, zc + dz, 10), 0.0025,
                            M["bind"], smooth_pts=False, res=2, bevel_res=4))
    parts.append(SF.zip_loop("TR", W / 2 + 0.0035, D / 2 + 0.0035, R, zc, M, teeth_r=0.0018, tape_w=0.008))
    parts.append(SF.zip_pull("TR_PullA", (0.050, -D / 2 - 0.0065, zc), M, 0.0, -1, 0.026))
    parts.append(SF.zip_pull("TR_PullB", (0.066, -D / 2 - 0.0065, zc), M, 0.0, -1, 0.026))
    # red ARB patch and kit name, projected onto the bulged lid
    zt = H + 0.02
    pa = SF.decal("TR_Patch", 0.070, 0.034, (-0.050, 0.020, zt), M["patch"], lid, 0.0006, r=0.004)
    parts.append(pa)
    t = S.text("TR_Arb", "ARB", "impact.ttf", 0.020, (-0.050, 0.020, zt), M["white"], align="CENTER",
               facing="+Z", valign="CENTER", extrude=0.0002)
    SF.stick(t, lid, 0.0011)
    parts.append(t)
    t2 = S.text("TR_Name", "SPEEDY SEAL  II", "arialbd.ttf", 0.0080, (0.040, -0.030, zt), M["white"], align="CENTER",
                facing="+Z", valign="CENTER", extrude=0.0002)
    SF.stick(t2, lid, 0.0004)
    parts.append(t2)
    new = [o for o in S.prod_coll().objects if o.name not in before and o.parent is None]
    return S.group("TR_Case", new, loc, (0, 0, math.radians(-4)))


def t_tool(name, M, loc, rot_z, kind):
    """T-handle lying flat: black handle across X, chrome shaft along -Y ending in the needle or rasp."""
    parts = []
    rings = []
    for k in range(41):
        x = -0.047 + 0.094 * k / 40
        f = abs(x) / 0.047
        hy = 0.0115 + 0.0025 * f * f
        hz = 0.0105 - 0.0015 * f
        rings.append([(x, p[0], p[2]) for p in S.superellipse(0, 0, hy, hz, 32, 0.7, "XZ")])
    h = S.obj(f"{name}_Handle", S.loft_bm(rings), M["handle"])
    S.soften(h, 0.002, 2, 40)
    parts.append(h)
    parts.append(S.obj(f"{name}_Boss", S.cyl_bm(0.0065, 0.012, (0, -0.016, 0), "Y", 32), M["handle"]))
    L = 0.095
    if kind == "rasp":
        parts.append(S.obj(f"{name}_Shaft", S.cyl_bm(0.0032, L - 0.050, (0, -0.022 - (L - 0.050) / 2, 0), "Y", 24),
                           M["chrome"]))
        r = S.obj(f"{name}_Rasp", S.cyl_bm(0.0038, 0.050, (0, 0, 0), "Z", 24), M["rasp"])
        r.rotation_euler = (math.radians(90), 0, 0)
        r.location = (0, -0.022 - L + 0.025, 0)
        parts.append(r)
        parts.append(S.obj(f"{name}_Tip", S.cyl_bm(0.0038, 0.008, (0, -0.022 - L - 0.004, 0), "Y", 24, r2=0.0008),
                           M["chrome"]))
    else:
        parts.append(S.obj(f"{name}_Shaft", S.cyl_bm(0.0030, L - 0.040, (0, -0.022 - (L - 0.040) / 2, 0), "Y", 24),
                           M["chrome"]))
        bl = S.obj(f"{name}_Blade", S.profile_bm([(-0.0030, -0.022 - L + 0.040), (0.0030, -0.022 - L + 0.040),
                                                  (0.0035, -0.022 - L + 0.004), (0.0, -0.022 - L - 0.004),
                                                  (-0.0035, -0.022 - L + 0.004)], 0.0022, 0.0, "XY"), M["chrome"])
        S.soften(bl, 0.0005, 2, 40)
        parts.append(bl)
        # open eye of the needle
        parts.append(S.obj(f"{name}_Eye", S.rbox((0.0020, 0.024, 0.0026), (0.0012, -0.022 - L + 0.020, 0), 0.0008, 2, 3),
                           M["hole"]))
    for o in parts:
        if o.name.endswith(("_Boss", "_Shaft", "_Tip", "_Rasp")):
            S.sharpen(o, 35)
    return S.group(name, parts, (loc[0], loc[1], 0.0105), (0, 0, rot_z))


def cords(M, loc, rot_z):
    parts = []
    for k in range(6):
        a = math.radians(-14 + k * 5.5)
        d = Vector((math.cos(a), math.sin(a), 0))
        nrm = Vector((-d.y, d.x, 0))
        base = nrm * (k * 0.0045)
        pts = [tuple(base + d * t + nrm * 0.004 * math.sin(t * 25 + k) + Vector((0, 0, 0.0012 + 0.0006 * (k % 2))))
               for t in (0.0, 0.035, 0.070, 0.100)]
        c = S.tube(f"TR_Cord{k}", pts, 0.0028, M["cord"], res=12)
        c.scale = (1, 1, 1)
        c.data.bevel_depth = 0.0028
        parts.append(c)
    # squash the round cords into flat strips
    g = S.group("TR_Cords", parts, loc, (0, 0, rot_z))
    for o in parts:
        o.scale = (1, 1, 0.42)
    return g


def pliers(M, loc, rot_z):
    """Long-nose pliers closed, lying flat; nose toward +X."""
    parts = []
    T = 0.0080
    for nm, sgn, z in (("A", 1, T * 0.75), ("B", -1, T * 0.25)):
        jaw = S.smooth_outline([(0.050, sgn * 0.0005), (0.105, sgn * 0.0005), (0.160, sgn * 0.0002), (0.160, sgn * 0.0024),
                                (0.105, sgn * 0.0050), (0.072, sgn * 0.0085), (0.050, sgn * 0.0095)], 2)
        j = S.obj(f"TR_Pl{nm}", S.profile_bm(jaw, T * 0.5, z, "XY"), M["atram"])
        S.soften(j, 0.0006, 2, 40)
        parts.append(j)
        h = S.tube(f"TR_PlH{nm}", [(0.052, sgn * 0.007, z), (0.025, sgn * 0.012, T * 0.5), (-0.005, sgn * 0.018, T * 0.5)],
                   0.0058, M["red_dip"], res=16)
        h.scale = (1, 1, 0.75)
        parts.append(h)
    parts.append(S.obj("TR_PlPivot", S.cyl_bm(0.0055, T + 0.0015, (0.060, 0, T / 2), "Z", 32), M["chrome"]))
    S.sharpen(parts[-1], 35)
    return S.group("TR_Pliers", parts, loc, (0, 0, rot_z))


def pencil_gauge(M, loc, rot_z):
    parts = []
    r = 0.0062
    body = S.obj("TR_GaugeBody", S.cyl_bm(r, 0.105, (0.0525, 0, 0), "X", 40), M["chrome"])
    S.sharpen(body, 35)
    parts.append(body)
    head = S.obj("TR_GaugeHead", S.cyl_bm(r * 1.15, 0.016, (-0.010, 0, 0), "X", 40), M["chrome"])
    S.sharpen(head, 35)
    parts.append(head)
    parts.append(S.obj("TR_GaugeChuck", S.cyl_bm(0.0052, 0.010, (-0.016, 0, 0), "Z", 32), M["black"]))
    parts[-1].location = (0, 0, 0)
    parts.append(S.obj("TR_GaugeStick", S.box_bm((0.028, 0.0052, 0.0052), (0.118, 0, 0)), M["scale"]))
    for k in range(6):
        parts.append(S.obj(f"TR_GaugeTk{k}", S.box_bm((0.0005, 0.0040, 0.0002), (0.107 + k * 0.004, -0.0005, 0.0027)),
                           M["ink"]))
    clip = S.obj("TR_GaugeClip", S.rbox((0.045, 0.0035, 0.0012), (0.075, 0, r + 0.0010), 0.0012, 2, 3), M["chrome"])
    parts.append(clip)
    return S.group("TR_Gauge", parts, (loc[0], loc[1], r), (0, 0, rot_z))


def valve_bits(M, loc):
    parts = []
    for k in range(3):
        c = S.obj(f"TR_Core{k}", S.lathe_bm([(0, 0), (0.0018, 0), (0.0018, 0.008), (0.0026, 0.010), (0.0026, 0.013),
                                             (0.0010, 0.015), (0.0006, 0.021), (0, 0.021)], (0, 0, 0), 24), M["brass"])
        c.rotation_euler = (0, math.radians(90), math.radians(10 + 25 * k))
        c.location = (loc[0] + 0.013 * k, loc[1] + 0.012 * (k % 2), loc[2] + 0.0026)
        S.sharpen(c, 35)
        parts.append(c)
    # red valve-core tool
    vt = S.obj("TR_CoreTool", S.rbox((0.058, 0.010, 0.006), (0, 0, 0.003), 0.003, 2, 6), M["red_dip"])
    S.soften(vt, 0.0012, 2, 40)
    vt.location = (loc[0] + 0.012, loc[1] - 0.022, 0)
    vt.rotation_euler = (0, 0, math.radians(-8))
    parts.append(vt)
    return parts


def build_model():
    S.clear_product()
    M = mats()
    case(M, (0.020, 0.105, 0.0))
    t_tool("TR_Needle", M, (-0.150, -0.040), math.radians(12), "needle")
    t_tool("TR_Reamer", M, (-0.072, -0.050), math.radians(4), "rasp")
    cords(M, (-0.010, -0.100, 0.0), math.radians(5))
    pliers(M, (0.222, 0.010, 0.0), math.radians(-100))
    pencil_gauge(M, (0.000, -0.178), math.radians(4))
    valve_bits(M, (0.255, -0.115, 0.0))
    return S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    size = build_model()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.84, 0.86)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
