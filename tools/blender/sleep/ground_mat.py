"""CGear Sand-Free Multimat, Medium 2.44 x 2.44 m, hero model (item: data/items/sleep/ground-mat.json).

2440 x 2440 mm and about 2.5 kg from the item: dual-layer high-density polyethylene mesh that lets sand
drop through. Shown partly unrolled as asked for soft goods: folded in half to 1.22 m (as it packs), the
first metre lying flat with the fine mesh, darker woven bands and the black edge binding reading, the
rest rolled up loosely; corner stake loops of black webbing at the open corners. "Boulder Gray"
colourway (named in one WebSearch result); binding colour and band pattern are estimates. No logo.

Built from scripted geometry (no fitting free model): sleepbag.rolled_sheet (flat-then-rolled sheet,
two plies as one 3 mm layer), a procedural mesh material, softgoods.webbing_mat for the binding and
softgoods.webbing for the stake loops.
Outside assets: none (procedural materials only).

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/sleep/ground_mat.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF, sleepbag as SB
for _m in (MAT, S, studio, SG, SF, SB):
    importlib.reload(_m)

ITEM = "ground-mat"
L, W, T = 2.44, 1.22, 0.003       # folded in half: 2.44 long, 1.22 wide, two plies
ROLL_AT = 1.02
BIND = 0.022                     # binding width


def mesh_mat(name, hexcol, band_hex, pitch=0.0042):
    """Sand-free PE mesh: open cells every `pitch` m showing the darker lower layer, a slightly waxy
    plastic sheen, and darker woven bands across the length every 0.30 m. Needs UVs in metres."""
    m, n, l, b = MAT.principled(name)
    # rough and low specular: a flat face at the catalogue angle otherwise mirrors the bright sweep
    b.inputs["Roughness"].default_value = 0.86
    b.inputs["Specular IOR Level"].default_value = 0.18
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["UV"], sep.inputs["Vector"])
    ss = []
    for ax in ("X", "Y"):
        mm = n.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = math.pi / pitch
        l.new(sep.outputs[ax], mm.inputs[0])
        sn = n.new("ShaderNodeMath"); sn.operation = "SINE"; l.new(mm.outputs[0], sn.inputs[0])
        ab = n.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; l.new(sn.outputs[0], ab.inputs[0])
        ss.append(ab.outputs[0])
    hm = n.new("ShaderNodeMath"); hm.operation = "MULTIPLY"; l.new(ss[0], hm.inputs[0]); l.new(ss[1], hm.inputs[1])
    hole = n.new("ShaderNodeMath"); hole.operation = "POWER"; hole.inputs[1].default_value = 3.0
    l.new(hm.outputs[0], hole.inputs[0])
    # woven bands across the length (along v) every 0.30 m of u
    bu = n.new("ShaderNodeMath"); bu.operation = "MULTIPLY"; bu.inputs[1].default_value = 2 * math.pi / 0.30
    l.new(sep.outputs["X"], bu.inputs[0])
    bc = n.new("ShaderNodeMath"); bc.operation = "COSINE"; l.new(bu.outputs[0], bc.inputs[0])
    band = n.new("ShaderNodeMapRange")
    band.inputs["From Min"].default_value, band.inputs["From Max"].default_value = 0.78, 0.84
    l.new(bc.outputs[0], band.inputs["Value"])
    c1 = n.new("ShaderNodeMix"); c1.data_type = "RGBA"
    c1.inputs[6].default_value = (*MAT._col(hexcol)[:3], 1)
    c1.inputs[7].default_value = (*MAT._col(band_hex)[:3], 1)
    l.new(band.outputs["Result"], c1.inputs[0])
    c2 = n.new("ShaderNodeMix"); c2.data_type = "RGBA"
    l.new(c1.outputs[2], c2.inputs[6])
    c2.inputs[7].default_value = (0.03, 0.032, 0.035, 1)
    hk = n.new("ShaderNodeMath"); hk.operation = "MULTIPLY"; hk.inputs[1].default_value = 0.85
    l.new(hole.outputs[0], hk.inputs[0]); l.new(hk.outputs[0], c2.inputs[0])
    l.new(c2.outputs[2], b.inputs["Base Color"])
    inv = n.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    l.new(hole.outputs[0], inv.inputs[1])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.5
    bump.inputs["Distance"].default_value = 0.0004
    l.new(inv.outputs[0], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def build_model():
    S.clear_product()
    M = {
        "mesh": mesh_mat("GM_Mesh", "#4f5356", "#33373a", pitch=0.006),
        "bind": SG.webbing_mat("GM_Bind", "#151618", pitch=0.0011, strength=0.35),
        "loop": SG.webbing_mat("GM_Loop", "#141517", pitch=0.0012, strength=0.4),
    }
    mat_ob, rl = SB.rolled_sheet("GM_Mat", L, W, T, ROLL_AT, M["mesh"], r0=0.035, du=0.006, dv=0.02,
                                 wave=0.010)
    mat_ob.data.materials.append(M["bind"])
    uvl = mat_ob.data.uv_layers.active.data
    for p in mat_ob.data.polygons:
        us = [uvl[li].uv for li in p.loop_indices]
        u = sum(q.x for q in us) / len(us)
        v = sum(q.y for q in us) / len(us)
        # bound edges: the open long edge (v = 0 side) and both ends; the fold (v = W) has none
        if v < BIND or u < BIND or u > L - BIND:
            p.material_index = 1
    parts = [mat_ob]
    # stake loops at the open corner (two corners stacked: show the loops fanned a little)
    for k, ang in enumerate((-50, -35)):
        a = math.radians(ang + 180)
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0))
        c = Vector((0.004, -W / 2 + 0.004, T + 0.0008 * k))
        lp = [c - d * 0.02 + s * 0.008, c + d * 0.01 + s * 0.009, c + d * 0.035 + s * 0.004, c + d * 0.04 - s * 0.002,
              c + d * 0.035 - s * 0.008, c + d * 0.01 - s * 0.009, c - d * 0.02 - s * 0.008]
        lp = [Vector((q.x, q.y, max(0.0012, q.z if (q - c).dot(d) < 0 else 0.0014 + 0.0008 * k))) for q in lp]
        parts.append(SG.webbing(f"GM_Loop{k}", lp, 0.02, 0.0013, M["loop"], step=0.002, side=(0, 0, 1)))
    S.group("GM", parts, (0, 0, 0), (0, 0, math.radians(-12)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.2)
    build_model()
    studio.frame_camera((1.2, 1.3, 0.1), elev_deg=26)
    studio.fit_frame(0.80, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
