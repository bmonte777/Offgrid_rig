"""MSR Dromedary Bag 10 L, hero model (item: data/items/water/water-bladders.json).

Size from one WebSearch (Cascade Designs and retailers): 58.4 x 31.8 cm laid flat; 10 L, 0.28 kg from
the item. The rig carries four; one unit is shown full and lying flat (lens-shaped section, about 11 cm
thick, the welded edge in a webbing binding with lash tabs at the corners and a carry handle on the cap
end), with a second, empty bag rolled up beside it so the collapsible form reads. Black Cordura-type
shell (retailers list black or grey), the 3-in-1 cap in grey with a red inner flip cap on a black
spout. Spout position, cap colours and tab sizes are estimates. No logo.

Built from scripted geometry (packables.pouch / flange, added in B14; sleepbag.rolled_sheet for the
empty bag; softgoods.webbing). No fitting free model.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - rough_linen https://polyhaven.com/a/rough_linen  Cordura-like weave (box-projected / UV)

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/water_bladders.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF, sleepbag as SB, packables as PK
for _m in (MAT, S, studio, SG, SF, SB, PK):
    importlib.reload(_m)

ITEM = "water-bladders"
L, W, H = 0.584, 0.318, 0.11
SHELL = "#232527"


def mats():
    return {
        "shell": SG.ph_fabric("DB_Shell", SHELL, "rough_linen", tile=0.07, coord="Object", rough=(0.72, 0.9), nor=0.55,
                              sheen=0.15, tint_var=0.1, spec=0.22),
        "shell_uv": SG.ph_fabric("DB_ShellUV", SHELL, "rough_linen", tile=0.07, rough=(0.72, 0.9), nor=0.55,
                                 sheen=0.15, tint_var=0.1, spec=0.22),
        "web": SG.webbing_mat("DB_Web", "#151617", pitch=0.0011, strength=0.35),
        "spout": MAT.plastic("DB_Spout", "#18191a", 0.42, 2500, 0.1),
        "cap": MAT.plastic("DB_Cap", "#7d8285", 0.45, 2500, 0.1),
        "red": MAT.plastic("DB_Red", "#a3201b", 0.4, 2500, 0.08),
    }


def surface_z(ob, x, y):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, nrm, idx = ob.evaluated_get(dg).ray_cast(Vector((x, y, 1.0)), Vector((0, 0, -1)))
    return (loc.z, nrm) if hit else (0.0, Vector((0, 0, 1)))


def cap(prefix, M, base, nrm, scale=1.0):
    """Black threaded spout with the grey 3-in-1 cap and red flip cap, standing along nrm at base."""
    parts = []
    k = scale
    parts.append(S.obj(f"{prefix}_Flange", S.cyl_bm(0.032 * k, 0.004, (0, 0, 0.001), "Z", 48), M["spout"]))
    parts.append(S.obj(f"{prefix}_Neck", S.cyl_bm(0.021 * k, 0.012, (0, 0, 0.008), "Z", 40), M["spout"]))
    cb = S.cyl_bm(0.026 * k, 0.020, (0, 0, 0.024), "Z", 48)
    c = S.obj(f"{prefix}_Cap", cb, M["cap"])
    # knurl: shallow ribs round the cap skirt
    m = c.modifiers.new("Rib", "DISPLACE")
    tex = bpy.data.textures.new(f"{prefix}_RibTex", "WOOD")
    tex.wood_type = "BANDS"; tex.noise_basis_2 = "SIN"; tex.turbulence = 0.0
    m.texture = tex; m.strength = 0.0008; m.texture_coords = "LOCAL"
    parts.append(c)
    parts.append(S.obj(f"{prefix}_Flip", S.cyl_bm(0.012 * k, 0.006, (0, 0, 0.036), "Z", 32), M["red"]))
    parts.append(S.obj(f"{prefix}_Tab", S.rbox((0.012, 0.006, 0.004), (0.016 * k, 0, 0.037), 0.002, 2, 4), M["red"]))
    for o in parts:
        S.soften(o, 0.0008, 2, 30)
    g = S.group(f"{prefix}", parts, base, (0, 0, 0))
    g.rotation_mode = "QUATERNION"
    g.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(nrm.normalized().lerp(Vector((0, 0, 1)), 0.4))
    return g


def full_bag(M):
    parts = []
    body = PK.pouch("DB_Full", L, W, H, M["shell"], corner=0.055, seam_z=0.045, belly=0.5, wr=0.0018)
    parts.append(body)
    seam = [(body["seam"][2 * i], body["seam"][2 * i + 1]) for i in range(len(body["seam"]) // 2)]
    sz = body["seam_z"]
    parts.append(PK.flange("DB_Binding", seam, sz, 0.016, 0.0045, M["web"], inset=0.003))
    # lash tabs at the four corners: short webbing loops lying flat, pointing out diagonally
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (L / 2 - 0.055 * (1 - 0.7071) - 0.008), sy * (W / 2 - 0.055 * (1 - 0.7071) - 0.008)
            d = Vector((sx, sy, 0)).normalized()
            pts = []
            for i in range(25):
                a = 2 * math.pi * i / 24
                p = Vector((cx, cy, sz)) + d * (0.004 + 0.022 * (1 - math.cos(a)) / 2)
                p.z = sz + 0.0035 * math.sin(a)
                pts.append(p)
            parts.append(SG.webbing(f"DB_Tab{sx}{sy}", pts, 0.019, 0.0016, M["web"], side=(-d.y, d.x, 0.0)))
    # carry handle on the cap end: a webbing strap bowed up over the binding
    hp = [(L / 2 + 0.004, -0.07, sz), (L / 2 + 0.022, -0.04, sz + 0.012), (L / 2 + 0.028, 0.0, sz + 0.016),
          (L / 2 + 0.022, 0.04, sz + 0.012), (L / 2 + 0.004, 0.07, sz)]
    parts.append(SG.webbing("DB_Handle", hp, 0.022, 0.0022, M["web"], side=(0, 0, 1)))
    z, n = surface_z(body, L / 2 - 0.085, 0.0)
    parts.append(cap("DB_CapFull", M, (L / 2 - 0.085, 0.0, z - 0.002), n))
    return parts


def empty_bag(M):
    parts = []
    ob, rl = SB.rolled_sheet("DB_Empty", L, W, 0.004, 0.33, M["shell_uv"], r0=0.028, wave=0.004)
    SF.wrinkle(ob, 0.0025, 0.05, 5)
    parts.append(ob)
    # binding along the two long edges and the near end (flat part), as thin webbing
    for sy in (-1, 1):
        pts = [rl.map(u, sy * (W / 2 + 0.003), 0.002) for u in [0.004 * i for i in range(int(0.30 / 0.004))]]
        parts.append(SG.webbing(f"DB_EmptyBind{sy}", pts, 0.012, 0.004, M["web"], side=(0, 1, 0)))
    parts.append(SG.webbing("DB_EmptyBindEnd", [(-0.003, -W / 2 - 0.003, 0.002), (-0.003, 0, 0.002),
                                                (-0.003, W / 2 + 0.003, 0.002)], 0.012, 0.004, M["web"],
                            side=(1, 0, 0)))
    parts.append(cap("DB_CapEmpty", M, (0.085, 0.0, 0.0035), Vector((0, 0, 1))))
    return parts


def build_model():
    S.clear_product()
    M = mats()
    full = full_bag(M)
    S.group("DB_A", full, (0.0, 0.17, 0), (0, 0, math.radians(8)))
    emp = empty_bag(M)
    S.group("DB_B", emp, (0.05, -0.22, 0), (0, 0, math.radians(188)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    studio.frame_camera((0.75, 0.8, 0.12), elev_deg=20)
    studio.fit_frame(0.70, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
