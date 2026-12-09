"""Tripod ground plates for soft sand or soil, hero model (item: data/items/astro/ground-plates.json).

The pick is a workshop specification (pick.dimensions_mm null): 6 mm aluminium plate, 150 mm
round, about 0.2 kg each, three per tripod (no search; the size is the pick's). Shown as the set
of three a tripod uses: two stacked at the back, one in front. Each plate is a turned disc with a
chamfered rim, a 70 mm locating recess for the tripod foot with a centre countersink for a spike,
and a small hole near the rim with a cord loop for pulling it out of sand. Turned aluminium is a
local material: concentric lathe rings (wave texture) with radial anisotropy.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/ground_plates.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
import bpy
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "ground-plates"
D, T = 0.150, 0.006


def turned_alu(name, hexcol="#babdc0", rough=0.36):
    m, n, l, b = MAT.principled(name)
    b.inputs["Base Color"].default_value = MAT._col(hexcol)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough
    b.inputs["Anisotropic"].default_value = 0.65
    tan = n.new("ShaderNodeTangent")
    tan.direction_type = "RADIAL"
    tan.axis = "Z"
    l.new(tan.outputs["Tangent"], b.inputs["Tangent"])
    tc = n.new("ShaderNodeTexCoord")
    w = n.new("ShaderNodeTexWave")
    w.wave_type = "RINGS"
    w.rings_direction = "SPHERICAL"
    w.inputs["Scale"].default_value = 1500
    w.inputs["Distortion"].default_value = 0.6
    w.inputs["Detail"].default_value = 3
    l.new(tc.outputs["Object"], w.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.0002
    l.new(w.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def plate(p, M, loc, rot_z, cord=True):
    parts = []
    pl = S.obj(f"{p}_Disc", S.cyl_bm(D / 2, T, (0, 0, T / 2), "Z", 128), M["alu"])
    S.soften(pl, 0.0012, 2, 35)          # chamfered rim (bevel before the cuts)
    cut = [S.cyl_bm(0.035, 0.004, (0, 0, T + 0.0005), "Z", 96),                # locating recess 1.5 mm deep
           S.cyl_bm(0.0010, 0.010, (0, 0, T), "Z", 32, r2=0.0080),             # centre countersink
           S.cyl_bm(0.0035, 0.02, (D / 2 - 0.011, 0, T / 2), "Z", 32)]         # cord hole
    S.cut(pl, S.merge_bm(cut), f"{p}_Cuts_cut")
    parts.append(pl)
    if cord:
        hx = D / 2 - 0.011
        pts = [(hx, 0, T + 0.0025), (hx + 0.006, 0.006, T + 0.0020), (hx + 0.018, 0.012, 0.0022),
               (hx + 0.040, 0.010, 0.0022), (hx + 0.050, -0.004, 0.0022), (hx + 0.040, -0.016, 0.0022),
               (hx + 0.016, -0.012, 0.0022), (hx + 0.004, -0.005, -0.0010), (hx, 0, -0.0010)]
        cd = S.tube(f"{p}_Cord", pts, 0.0021, M["cord"], res=8, bevel_res=4)
        parts.append(cd)
        parts.append(S.obj(f"{p}_Crimp", S.cyl_bm(0.0034, 0.010, (hx + 0.046, 0.003, 0.0026), "Y", 24), M["crimp"]))
    S.group(f"{p}_Grp", parts, loc, (0, 0, rot_z))
    return parts


def build_model():
    S.clear_product()
    M = {"alu": turned_alu("GP_Alu"),
         "cord": MAT.fabric("GP_Cord", "#c6461f", 0.8, 3000, 0.35, 0.3),
         "crimp": MAT.metal("GP_Crimp", "#a9acaf", 0.3)}
    plate("GP_A", M, (-0.070, 0.055, 0.0), math.radians(140), cord=False)
    plate("GP_B", M, (-0.042, 0.040, T + 0.0001), math.radians(95), cord=False)
    plate("GP_C", M, (0.075, -0.040, 0.0), math.radians(-25), cord=True)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.4)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.76, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
