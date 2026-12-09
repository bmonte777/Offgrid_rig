"""Offgridtec FSP-2 195 W Ultra foldable solar panel, hero model
(item: data/items/power/folding-solar-panel.json).

820 x 440 x 20 mm folded, 820 x 1545 x 6 mm unfolded (pick.dimensions_mm): four sections of
about 386 x 820 mm, shown half open as a standing zigzag (the way the panel is usually
photographed) so the cells show. Built from the Offgridtec product photos: black Cordura
frame with bound edges and steel eyelets in the corners, SunPower back-contact cells (no front
busbars) under a glossy ETFE laminate, 2 x 5 cells per section, junction pouch on the end
section and the 6 m lead with its grey Anderson plug on the floor.
Shared parts: materials.fabric().

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/power/folding_solar_panel.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "folding-solar-panel"
SW, SH, ST = 0.386, 0.820, 0.006      # one section: width, height, thickness
ANG = 36                              # zigzag angle from the X axis (deg)
CELL = (0.150, 0.138)                 # cell size (w, h)


def mats():
    cell = MAT.simple("FS_Cell", "#070b14", 0.30, coat=0.55)
    nt = cell.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Coat Roughness"].default_value = 0.16
    # faint diffuse sparkle in the silicon + orange-peel in the laminate
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 180
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Coat Normal"])
    return {
        "fabric": MAT.fabric("FS_Cordura", "#17181a", 0.82, 1400, 0.3),
        "binding": MAT.fabric("FS_Binding", "#101112", 0.7, 2600, 0.2),
        "cell": cell,
        "back": MAT.simple("FS_Backsheet", "#6d737a", 0.35, coat=0.8),
        "steel": MAT.metal("FS_Eyelet", "#c3c5c7", 0.25),
        "cable": MAT.rubber("FS_Cable", "#141516", 0.55),
        "grey": MAT.plastic("FS_AndGrey", "#6b6e70", 0.5, 2400, 0.06),
        "copper": MAT.metal("FS_Copper", "#c9825a", 0.3),
        "print": MAT.simple("FS_Print", "#e9ebed", 0.5),
        "hole": MAT.simple("FS_Hole", (0.003, 0.003, 0.003, 1), 0.7),
    }


def section(i, M, pouch=False):
    """One section in local space: x 0..SW, front (cells) toward -Y at y = -ST, z 0..SH."""
    parts = []
    bm = S.rbox((SW, ST, SH), (SW / 2, -ST / 2, SH / 2), 0.010, 1, 8)
    parts.append(S.soften(S.obj(f"FS_Frame_{i}", bm, M["fabric"]), 0.0025, 3, 30))
    # bound edge: a slightly thicker rounded rim round the outside
    rim = S.obj(f"FS_Rim_{i}", S.rbox((SW, ST + 0.003, SH), (SW / 2, -ST / 2, SH / 2), 0.010, 1, 8), M["binding"])
    S.cut(rim, S.rbox((SW - 0.018, 0.03, SH - 0.018), (SW / 2, -ST / 2, SH / 2), 0.004, 1, 6), f"FS_RimIn_{i}_cut")
    parts.append(S.soften(rim, 0.002, 3, 30))
    # laminate (backsheet) with the cells
    lw, lh = 2 * CELL[0] + 0.012, 5 * CELL[1] + 0.020
    lz = SH / 2 - 0.012
    parts.append(S.obj(f"FS_Lam_{i}", S.rbox((lw, 0.001, lh), (SW / 2, -ST - 0.0003, lz), 0.004, 1, 6), M["back"]))
    for c in range(2):
        for r in range(5):
            cx = SW / 2 + (c - 0.5) * (CELL[0] + 0.003)
            cz = lz + (r - 2) * (CELL[1] + 0.003)
            bm = S.box_bm((CELL[0], 0.0006, CELL[1]), (cx, -ST - 0.0010, cz))
            S.round_edges(bm, 1, 0.012, 1)     # pseudo-square cell corners
            parts.append(S.obj(f"FS_Cell_{i}_{c}{r}", bm, M["cell"], smooth=False))
    # eyelets in the corners
    for ex in (0.016, SW - 0.016):
        for ez in (0.016, SH - 0.016):
            e = S.obj(f"FS_Eyelet_{i}_{ex:.2f}_{ez:.2f}", S.cyl_bm(0.0065, ST + 0.004, (ex, -ST / 2, ez), "Y", 32), M["steel"])
            S.cut(e, S.cyl_bm(0.0038, 0.03, (ex, -ST / 2, ez), "Y", 32), f"FS_EyeHole_{i}_{ex:.2f}_{ez:.2f}_cut")
            parts.append(S.soften(e, 0.0012, 2, 35))
    # small printed rating label at the foot of the section
    if i == 1:
        parts.append(S.text("FS_Label", "195W  ULTRA", "segoeuib.ttf", 0.016, (SW / 2, -ST - 0.0013, 0.028),
                            M["print"], align="CENTER", spacing=1.15))
        parts.append(S.text("FS_Label2", "offgridtec", "segoeuib.ttf", 0.014, (SW / 2, -ST - 0.0013, SH - 0.030),
                            M["print"], align="CENTER"))
    if pouch:   # zipped junction pouch on the back
        p = S.obj("FS_Pouch", S.rbox((0.20, 0.030, 0.13), (SW / 2, 0.015, 0.20), 0.012, 1, 8), M["fabric"])
        parts.append(S.soften(p, 0.008, 4, 30))
        parts.append(S.obj("FS_Zip", S.box_bm((0.19, 0.003, 0.004), (SW / 2, 0.0305, 0.255)), M["binding"]))
    return parts


def anderson_plug(M):
    """Grey SB50-style plug lying on the floor along +X (front at x = 0)."""
    parts = [S.soften(S.obj("FS_And", S.rbox((0.060, 0.032, 0.020), (-0.030, 0, 0.010), 0.002, 0, 6), M["grey"]),
                      0.0008, 2, 35)]
    for sy in (-1, 1):
        parts.append(S.obj(f"FS_AndCav_{sy}", S.box_bm((0.0006, 0.012, 0.012), (0.0002, sy * 0.0074, 0.010)), M["hole"]))
        parts.append(S.obj(f"FS_AndCu_{sy}", S.box_bm((0.0008, 0.008, 0.0012), (0.0004, sy * 0.0074, 0.006)), M["copper"]))
    return parts


def group(name, objs, loc, rot):
    e = bpy.data.objects.new(name, None)
    S.prod_coll().objects.link(e)
    for o in objs:
        o.parent = e
    e.location = loc
    e.rotation_euler = rot
    return e


def build_model():
    S.clear_product()
    M = mats()
    a = math.radians(ANG)
    dx, dy = SW * math.cos(a), SW * math.sin(a)
    x0 = -2 * dx
    pts = []
    for i in range(4):
        th = -a if i % 2 == 0 else a
        y = 0.0 if i % 2 == 0 else -dy
        p = (x0 + i * dx, y + dy / 2, 0)
        pts.append(p)
        group(f"FS_Section_{i}", section(i, M, pouch=(i == 3)), p, (0, 0, th))
    # lead from the pouch behind the last section, round its free edge, plug on the floor in front
    ex, ey = x0 + 4 * dx, dy / 2
    mx, my = x0 + 3.5 * dx - 0.035 * math.sin(a), 0.035 * math.cos(a)
    S.tube("FS_Lead", [(mx, my, 0.19), (mx + 0.10, my + 0.05, 0.10), (ex + 0.03, ey + 0.03, 0.004),
                       (ex + 0.07, ey - 0.10, 0.004), (ex + 0.02, ey - 0.30, 0.004), (ex - 0.10, ey - 0.40, 0.010)],
           0.0035, M["cable"])
    # plug rear sits on the cable end; front points along 200 deg
    r = math.radians(200)
    group("FS_Plug", anderson_plug(M), (ex - 0.10 + 0.060 * math.cos(r), ey - 0.40 + 0.060 * math.sin(r), 0),
          (0, 0, r))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.4)
    build_model()
    a = math.radians(ANG)
    studio.frame_camera((4 * SW * math.cos(a), SW * math.sin(a) + 0.2, SH), fill=0.74)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
