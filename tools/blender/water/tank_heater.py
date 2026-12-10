"""Tank freeze-protection heater pad, hero model (item: data/items/water/tank-heater.json).

Lilie Ultraheat 12 V tank heater for tanks up to 80 L (item; no dimensions or power published).
Shown as a generic self-adhesive silicone heater mat, details estimated: a thin black silicone pad
about 300 x 180 x 2.5 mm with rounded corners lying on the floor, one corner lifted to show the white
release liner over the adhesive side, a moulded rubber boot where the cable leaves, a black 2-core
cable to a small inline thermostat box with a status LED, and red and black leads with ferrules.
Pad size, boot and thermostat box are estimates. No logo or printing.

Built from scripted geometry (shapes.py, materials.py). No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/tank_heater.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
import materials as MAT, shapes as S, studio, soft as SF
for _m in (MAT, S, studio, SF):
    importlib.reload(_m)
from mathutils import Vector

ITEM = "tank-heater"
R = math.radians
HX, HY, RC, T = 0.150, 0.090, 0.014, 0.0025


def mats():
    return {
        "pad": MAT.plastic("TH_Silicone", "#111214", 0.62, 900, 0.10, 0.08, 0.0003),
        "liner": SF.paper("TH_Liner", "#eeeeea", 0.45, 0.02),
        "rubber": MAT.rubber("TH_Boot", "#141516", 0.7),
        "cable": MAT.plastic("TH_Cable", "#151618", 0.38, 2000, 0.02),
        "box": MAT.plastic("TH_Box", "#202124", 0.42, 2600, 0.04),
        "red": MAT.plastic("TH_Red", "#a3201c", 0.35, 2600, 0.02),
        "led": MAT.emissive("TH_Led", "#ff3b2a", 4.0),
        "ferrule": MAT.metal("TH_Ferrule", "#c9ccce", 0.25),
    }


def lift(x, y):
    """Corner curl at (+HX, -HY): the pad peels up along the diagonal."""
    d = ((x - (HX - 0.075)) * 0.6 - (y + HY - 0.075) * 0.8)
    s = max(0.0, d) / 0.06
    return 0.020 * s * s + 0.0006 * math.sin(x * 40 + 1.0) * math.sin(y * 31)


def pad(M):
    bm = bmesh.new()
    nu, nv = 90, 56
    vs = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            x = -HX + 2 * HX * i / nu
            y = -HY + 2 * HY * j / nv
            cx = max(min(x, HX - RC), -HX + RC)
            cy = max(min(y, HY - RC), -HY + RC)
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            if d > RC:
                x, y = cx + dx / d * RC, cy + dy / d * RC
            row.append(bm.verts.new((x, y, T + lift(x, y))))
        vs.append(row)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    ob = S.obj("TH_Pad", bm, M["pad"])
    ob.data.materials.append(M["liner"])
    sol = ob.modifiers.new("Thickness", "SOLIDIFY")
    sol.thickness = T
    sol.offset = -1.0
    sol.use_even_offset = False     # corner verts are clamped together: even offset spikes there
    sol.material_offset = 1
    sol.material_offset_rim = 0
    sm = ob.modifiers.new("Smooth", "SUBSURF")
    sm.levels = sm.render_levels = 1
    return ob


def wiring(M):
    parts = []
    # boot on the left short edge, near the back corner
    bx, by = -HX - 0.008, 0.045
    boot = S.obj("TH_Boot", S.rbox((0.026, 0.020, 0.0085), (bx + 0.004, by, 0.0045), 0.004, 0, 6), M["rubber"])
    S.soften(boot, 0.0015, 2, 30)
    taper = S.obj("TH_BootTaper", S.cyl_bm(0.0055, 0.016, (bx - 0.016, by, 0.0045), "X", 32, r2=0.0034),
                  M["rubber"])
    taper.rotation_euler = (0, 0, 0)
    parts += [boot, taper]
    rc = 0.0026
    pts = [(bx - 0.022, by, 0.0045), (bx - 0.050, by + 0.004, rc), (bx - 0.085, by - 0.030, rc),
           (bx - 0.080, by - 0.095, rc), (bx - 0.045, by - 0.140, rc), (bx + 0.010, by - 0.170, rc)]
    parts.append(S.tube("TH_Cable1", pts, rc, M["cable"], res=24))
    # inline thermostat box
    tx, ty = bx + 0.045, by - 0.182
    box = S.obj("TH_Thermo", S.rbox((0.058, 0.030, 0.017), (0, 0, 0.0085), 0.007, 0, 8), M["box"])
    S.soften(box, 0.002, 3, 30)
    seam = S.obj("TH_ThermoSeam", S.rbox((0.0585, 0.0305, 0.0012), (0, 0, 0.0085), 0.007, 0, 8), M["rubber"])
    led = S.obj("TH_ThermoLed", S.lathe_bm([(0, 0), (0.0022, 0), (0.0018, 0.0012), (0, 0.0014)], (0.016, 0, 0.017),
                                           24), M["led"])
    ends = []
    for sx in (-1, 1):
        e = S.obj(f"TH_ThermoEnd{sx}", S.cyl_bm(0.0050, 0.010, (sx * 0.033, 0, 0.0085), "X", 32, r2=0.0035),
                  M["box"])
        if sx < 0:
            e.rotation_euler = (0, 0, 0)
        ends.append(e)
    g = S.group("TH_ThermoG", [box, seam, led] + ends, (tx, ty, 0), (0, 0, R(-20)))
    parts.append(g)
    a = R(-20)
    ex, ey = tx + 0.040 * math.cos(a), ty + 0.040 * math.sin(a)
    pts2 = [(ex, ey, 0.0085), (ex + 0.020, ey - 0.006, rc), (ex + 0.060, ey - 0.010, rc), (ex + 0.090, ey + 0.010, rc)]
    parts.append(S.tube("TH_Cable2", pts2, rc, M["cable"], res=20))
    # split into red and black leads with ferrules
    sx0, sy0 = pts2[-1][0], pts2[-1][1]
    for k, (mat, dy) in enumerate((("red", 0.012), ("cable", -0.010))):
        lp = [(sx0, sy0, rc), (sx0 + 0.016, sy0 + dy * 0.6, 0.0016), (sx0 + 0.045, sy0 + dy * 1.4, 0.0016),
              (sx0 + 0.070, sy0 + dy * 1.6 + 0.006, 0.0016)]
        parts.append(S.tube(f"TH_Lead{k}", lp, 0.0016, M[mat], res=16))
        p, q = Vector(lp[-1]), Vector(lp[-2])
        d = (p - q).normalized()
        f = S.obj(f"TH_Ferrule{k}", S.cyl_bm(0.0012, 0.010, (0, 0, 0), "X", 16), M["ferrule"])
        f.location = p + d * 0.005
        f.rotation_euler = Vector((1, 0, 0)).rotation_difference(d).to_euler()
        parts.append(f)
    sleeve = S.obj("TH_SplitSleeve", S.cyl_bm(0.0034, 0.010, (sx0 - 0.002, sy0, rc), "X", 24), M["cable"])
    parts.append(sleeve)
    return parts


def build_model():
    S.clear_product()
    M = mats()
    pad(M)
    wiring(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=35)
    studio.fit_frame(0.76, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
