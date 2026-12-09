"""Poynting MIMO-3-V2-17 7-in-1 roof antenna, hero model (item: data/items/comms/5g-antenna.json).

pick.dimensions_mm is null. Poynting's datasheet (MIMO-3-V2-17, via one WebSearch) gives the
product as 253 x 128 x 144 mm and 1.51 kg. Modelled as a 253 x 144 mm footprint and 128 mm high,
which matches the low, wide dome of the product photos.
Built from the Poynting photos: white UV-stable ASA radome, a smooth domed "pebble" whose crown
sits slightly toward the rear, on a black rubber gasket; the seven leads (4 x LTE/5G, 2 x Wi-Fi,
1 x GNSS) leave the base at the rear and lie loosely on the sweep, each with an SMA plug.
In the rig it is through-bolted on the camper's pop-up roof; here it sits on its gasket.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/5g_antenna.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bmesh
import materials as MAT, shapes as S, studio, radio as R
for _m in (MAT, S, studio, R):
    importlib.reload(_m)

ITEM = "5g-antenna"
L, Wd, H = 0.253, 0.144, 0.128      # footprint length (along Y), width (X), height
GASKET = 0.005
ROT = math.radians(-28)              # whole antenna turned so the long side shows


def dome_bm(rings=36, seg=96, n=3.2):
    """Superellipse footprint lofted into a dome; crown shifted toward +Y (rear)."""
    bm = bmesh.new()
    a0, b0 = Wd / 2, L / 2
    hh = H - GASKET
    SK = 0.016                                      # vertical skirt at the base of the radome
    loops = [[bm.verts.new((a0 * math.copysign(abs(math.cos(2 * math.pi * i / seg)) ** (2 / n), math.cos(2 * math.pi * i / seg)),
                            b0 * math.copysign(abs(math.sin(2 * math.pi * i / seg)) ** (2 / n), math.sin(2 * math.pi * i / seg)),
                            GASKET)) for i in range(seg)]]
    for j in range(rings):
        t = j / rings                               # 0 at the base, -> 1 at the crown
        ph = t * math.pi / 2                         # superellipse profile: steep sides, flatter crown
        z = SK + (hh - SK) * math.sin(ph) ** (2 / 2.7)
        sc = math.cos(ph) ** (2 / 2.7)
        yoff = 0.022 * t
        loop = []
        for i in range(seg):
            th = 2 * math.pi * i / seg
            c, s = math.cos(th), math.sin(th)
            x = a0 * sc * math.copysign(abs(c) ** (2 / n), c)
            y = b0 * sc * math.copysign(abs(s) ** (2 / n), s) * (1 - 0.06 * t) + yoff
            loop.append(bm.verts.new((x, y, GASKET + z)))
        loops.append(loop)
    top = bm.verts.new((0, 0.022, H))
    for j in range(len(loops) - 1):
        for i in range(seg):
            k = (i + 1) % seg
            bm.faces.new((loops[j][i], loops[j][k], loops[j + 1][k], loops[j + 1][i]))
    for i in range(seg):
        k = (i + 1) % seg
        bm.faces.new((loops[-1][i], loops[-1][k], top))
    bm.faces.new(list(reversed(loops[0])))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def build_model():
    S.clear_product()
    M = {
        "radome": MAT.plastic("PM_Radome", "#d6d8d6", 0.45, 900, 0.05, rough_var=0.06),
        "gasket": MAT.rubber("PM_Gasket", "#151617", 0.8),
        "coax": MAT.rubber("PM_Coax", "#121314", 0.5),
        "gold": MAT.metal("PM_Gold", "#d4b26a", 0.25),
        "boot": MAT.rubber("PM_Boot", "#1b1c1d", 0.6),
        "label": MAT.simple("PM_Label", "#2a2c2f", 0.5),
    }
    parts = []
    dome = S.obj("PM_Radome", dome_bm(), M["radome"])
    parts.append(dome)
    g = S.obj("PM_Gasket", S.rbox((Wd + 0.004, L + 0.004, GASKET), (0, 0, GASKET / 2), Wd / 2 - 0.004, 2, 24),
              M["gasket"])
    S.soften(g, 0.001, 2, 40)
    parts.append(g)
    S.group("PM_Antenna", parts, (0, 0, 0), (0, 0, ROT))

    # seven leads out of the rear edge, fanning and lying on the sweep
    ca, sa = math.cos(ROT), math.sin(ROT)

    def w(x, y, z=0.0):            # antenna-local (x, y) -> world
        return (x * ca - y * sa, x * sa + y * ca, z)
    for k in range(7):
        off = (k - 3) * 0.0062
        spread = (k - 3) * 0.020
        ln = 0.13 + 0.025 * ((k * 37) % 5) / 4
        pts = [w(off, L / 2 - 0.02, 0.0028), w(off * 1.2, L / 2 + 0.02, 0.0027),
               w(off * 2 + spread, L / 2 + 0.06, 0.0026),
               w(off * 2 + spread * 2.2, L / 2 + ln, 0.0026)]
        R.coax(f"PM_Lead_{k}", pts, M["coax"], r=0.0026)
        end, prev = pts[-1], pts[-2]
        d = (end[0] - prev[0], end[1] - prev[1], 0)
        dn = math.hypot(d[0], d[1])
        tip = (end[0] + d[0] / dn * 0.017, end[1] + d[1] / dn * 0.017, 0.0040)
        R.sma_plug(f"PM_Plug_{k}", tip, (d[0] / dn, d[1] / dn, 0), M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.55)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.72, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
