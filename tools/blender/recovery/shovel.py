"""DMOS Delta Pro collapsible shovel, hero model (item: data/items/recovery/shovel.json).

pick.dimensions_mm gives the 740 mm collapsed length (working lengths 74 / 104 / 130 cm). The item
does not name a colour; the Signal Orange finish is shown, which is easy to find in sand or snow
(sold in Black, Blackout, Racing Red, Signal Orange and Gray: one WebSearch, retailer listings). Blade about 250 x 280 mm (estimate; not
published). Built as a 10-gauge 6061 aluminium blade, powder-coated, dished, with a slight point,
serrated side edges and the widened foot pads folded back at the top; a black anodised hinge
block with its locking knob (shovel, hoe and stow positions), the telescoping aluminium shaft at
its shortest length with the black twist collar, and a black D-grip. Shown lying flat, collapsed.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/shovel.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, radio as RD, soft as SF
for _m in (MAT, S, studio, RD, SF):
    importlib.reload(_m)

ITEM = "shovel"
HW, BL_LEN = 0.125, 0.280        # blade half-width, length
R_SHAFT = 0.016
SHAFT_Z = R_SHAFT


def mats():
    blade = MAT.powder_coat("SV_Blade", "#a3380b", 0.6)
    # a face-up blade mirrors the big top softbox and washes out to salmon: weaken the specular
    blade.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.18
    return {
        "blade": blade,
        "edge": MAT.metal("SV_Edge", "#b8bbbe", 0.32),
        "black": MAT.anodised("SV_Black", "#1c1d1f", 0.38),
        "shaft": MAT.brushed_aluminium("SV_Shaft", (0.72, 0.73, 0.74, 1), 0.26, axis="Y"),
        "grip": MAT.rubber("SV_Grip", "#18191a", 0.78),
        "print": MAT.simple("SV_Print", "#151617", 0.5),
    }


def saw(y):
    """Serration offset along the side edge."""
    if y < 0.05 or y > 0.225:
        return 0.0
    p = 0.0125
    t = ((y - 0.05) % p) / p
    return 0.0045 * (1 - t)


def blade(M):
    nu, nv = 40, 120
    bm = bmesh.new()
    grid = []
    for j in range(nv + 1):
        v = j / nv
        row = []
        for i in range(nu + 1):
            u = -1 + 2 * i / nu
            ymax = BL_LEN - 0.032 * u * u                   # slight point at the tip
            y = v * ymax
            hw = HW * (1 - 0.06 * v)                        # a touch narrower toward the tip
            x = u * hw
            if abs(u) > 0.999:
                x += math.copysign(saw(y), u)
            z = 0.024 * u * u * (1 - 0.35 * v)               # dish, flattening toward the tip
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    b = S.obj("SV_Blade", bm, M["blade"])
    sol = b.modifiers.new("Thick", "SOLIDIFY")
    sol.thickness = 0.0026
    sol.offset = -1
    S.soften(b, 0.0006, 2, 50)
    sub = b.modifiers.new("Smooth", "SUBSURF")
    sub.levels = sub.render_levels = 1
    # foot pads folded back at the top edge, either side of the hinge
    parts = [b]
    for sx in (-1, 1):
        x = sx * 0.078
        zt = 0.024 * (x / HW) ** 2
        p = S.obj(f"SV_Foot_{sx}", S.rbox((0.078, 0.022, 0.0026), (x, -0.010, zt + 0.0016), 0.004, 2, 6), M["blade"])
        S.soften(p, 0.0008, 2, 30)
        parts.append(p)
    # DMOS mark printed on the blade face, reading from the camera side (along the blade)
    t = S.text("SV_Brand", "DMOS", "bahnschrift.ttf", 0.030, (-0.006, 0.135, 0.004), M["print"], align="CENTER",
               facing="+Z", valign="CENTER", spacing=1.1)
    t.rotation_euler = (0, 0, math.radians(90))
    t2 = S.text("SV_Model", "DELTA PRO", "bahnschrift.ttf", 0.0095, (0.020, 0.135, 0.004), M["print"],
                align="CENTER", facing="+Z", valign="CENTER", spacing=1.2)
    t2.rotation_euler = (0, 0, math.radians(90))
    for o in (t, t2):
        SF.stick(o, b, 0.0002)
        parts.append(o)
    return parts


def shaft(M):
    parts = []
    # hinge block (socket) at the top of the blade
    hb = S.obj("SV_Hinge", S.rbox((0.046, 0.070, 0.036), (0, -0.030, SHAFT_Z + 0.002), 0.010, 1, 8), M["black"])
    S.soften(hb, 0.003, 3, 30)
    parts.append(hb)
    # hinge pin bosses and the locking knob
    parts.append(S.obj("SV_Pin", S.cyl_bm(0.009, 0.056, (0, -0.012, SHAFT_Z + 0.002), "X", 32), M["black"]))
    kn = S.obj("SV_Knob", RD.knurl_bm(0.016, 0.014, (0.035, -0.012, SHAFT_Z + 0.002), "X", 24, 0.0012), M["grip"])
    S.soften(kn, 0.0015, 2, 30)
    parts.append(kn)
    # outer tube, twist collar, inner tube
    parts.append(S.obj("SV_Outer", S.cyl_bm(R_SHAFT, 0.300, (0, -0.215, SHAFT_Z), "Y", 48), M["shaft"]))
    col = S.obj("SV_Collar", S.cyl_bm(R_SHAFT + 0.0035, 0.036, (0, -0.375, SHAFT_Z), "Y", 48), M["grip"])
    S.soften(col, 0.002, 2, 30)
    parts.append(col)
    for k in range(10):            # collar ribs
        a = 2 * math.pi * k / 10
        r = R_SHAFT + 0.0035
        parts.append(S.obj(f"SV_CollarRib_{k}", S.rbox((0.0035, 0.032, 0.0035),
                                                     (r * math.cos(a), -0.375, SHAFT_Z + r * math.sin(a)), 0.0012, 1, 3),
                           M["grip"]))
    parts.append(S.obj("SV_Inner", S.cyl_bm(R_SHAFT - 0.0025, 0.040, (0, -0.410, SHAFT_Z), "Y", 48), M["shaft"]))
    # D-grip: two arms from the shaft end round to a cross bar
    yb = -0.540
    for sx in (-1, 1):
        arm = S.tube(f"SV_Arm_{sx}", [(0, -0.425, SHAFT_Z), (sx * 0.020, -0.450, SHAFT_Z),
                                      (sx * 0.056, -0.500, SHAFT_Z), (sx * 0.058, yb + 0.006, SHAFT_Z)],
                     0.0105, M["black"], res=16)
        parts.append(arm)
    parts.append(S.obj("SV_Bar", S.cyl_bm(0.0175, 0.130, (0, yb, SHAFT_Z + 0.0015), "X", 40), M["grip"]))
    for sx in (-1, 1):
        parts.append(S.obj(f"SV_BarEnd_{sx}", S.cyl_bm(0.012, 0.010, (sx * 0.068, yb, SHAFT_Z + 0.0015), "X", 32),
                           M["black"]))
    S.obj("SV_Ferrule", S.cyl_bm(0.0175, 0.022, (0, -0.428, SHAFT_Z), "Y", 40), M["black"])
    parts.append(bpy.data.objects["SV_Ferrule"])
    return parts


def build_model():
    S.clear_product()
    M = mats()
    bl = blade(M)
    # the blade rests on the back of its dish (the solidify thickness lies below the surface)
    g = S.group("SV_BladeG", bl, (0, 0, 0.0027), (0, 0, 0))
    parts = [g, *shaft(M)]
    root = S.group("SV", parts, (0, 0, 0), (0, 0, math.radians(-100)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    build_model()
    studio.frame_camera((0.74, 0.40, 0.05))
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
