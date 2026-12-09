"""TeleGizmos 365 Series telescope cover (example T3N8), hero model (item: data/items/astro/telescope-cover.json).

The item names the T3N8 (8 in Newtonian on an equatorial mount) as the example; the cover is sized to
the owner's scope. Shown as it is used, left on the set-up telescope between nights: a silver-grey
UV-resistant coated cover over a generic 8 in Newtonian (about 1 m tube) parked level on a German
equatorial head with its counterweight, falling as a skirt over the tripod top and drawn in round the
legs by a drawcord with a cord lock; the aluminium tripod legs show below the hem. The scope, mount and
tripod are hidden stand-ins for the shape (not modelled for show); cover colour, seams and hem height
are estimates. No logo.

Built from scripted geometry: an envelope (voxel-remeshed, smoothed union of padded stand-in shapes)
settled onto the stand-ins with a short cloth simulation (softgoods.cloth_settle), hem pinned.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - terlenka    https://polyhaven.com/a/terlenka     coated polyester weave (box-projected)

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/telescope_cover.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy, bmesh
from mathutils import Vector, Matrix
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF, sleepbag as SB
for _m in (MAT, S, studio, SG, SF, SB):
    importlib.reload(_m)

ITEM = "telescope-cover"
HEAD_Z = 1.02          # tripod head top
LEG_R = 0.50           # leg foot radius on the floor
HEM_Z = 0.80           # drawcord hem height
TUBE_R, TUBE_L, TUBE_Z = 0.125, 1.00, 1.42


def leg_pt(i, z):
    a = math.radians(90 + 120 * i)
    r = 0.07 + (LEG_R - 0.07) * (HEAD_Z - z) / HEAD_Z
    return Vector((r * math.cos(a), r * math.sin(a), z))


def standins(pad=0.0):
    """Solid stand-ins for the telescope, mount and tripod top, padded by `pad`. Returns bmesh list."""
    p = pad
    out = []
    out.append(S.cyl_bm(TUBE_R + p, TUBE_L + 2 * p, (0.05, 0, TUBE_Z), "X", 48))          # tube
    out.append(S.box_bm((0.20 + 2 * p, 0.10 + 2 * p, 0.14 + p), (0.0, 0, TUBE_Z - TUBE_R - 0.04)))  # rings + dovetail
    out.append(S.box_bm((0.20 + 2 * p, 0.22 + 2 * p, 0.26 + 2 * p), (0.0, 0.02, HEAD_Z + 0.16)))    # mount head
    out.append(S.cyl_bm(0.11 + p, 0.10 + p, (0, 0, HEAD_Z + 0.03), "Z", 40))              # tripod head
    out.append(S.cyl_bm(0.02 + p, 0.34 + 2 * p, (0, 0.17, HEAD_Z + 0.06), "Y", 16))       # cw shaft (side)
    out.append(S.cyl_bm(0.075 + p, 0.07 + 2 * p, (0, 0.26, HEAD_Z + 0.06), "Y", 32))      # counterweight
    out.append(S.cyl_bm(0.05 + p, 0.10 + 2 * p, (-0.36, 0.0, TUBE_Z + 0.08), "Z", 24))    # focuser (rounded lump)
    return out


def join_bms(name, bms):
    bm = S.merge_bm(bms)
    return S.obj(name, bm, None)


def envelope():
    """Padded union -> voxel remesh -> smooth -> skirt down to the hem -> open bottom."""
    bms = standins(0.05)
    # skirt: a frustum from round the mount down to the hem ring round the legs
    bms.append(S.lathe_bm([(0.0, HEM_Z - 0.06), (0.24, HEM_Z - 0.06), (0.30, HEAD_Z - 0.05), (0.30, HEAD_Z + 0.25),
                           (0.0, HEAD_Z + 0.25)], (0, 0.03, 0), 48))
    ob = join_bms("TC_Env", bms)
    rm = ob.modifiers.new("Remesh", "REMESH")
    rm.mode = "VOXEL"; rm.voxel_size = 0.03; rm.adaptivity = 0.0
    sm = ob.modifiers.new("Smooth", "LAPLACIANSMOOTH")
    sm.iterations = 6; sm.lambda_factor = 1.2; sm.use_volume_preserve = True
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    # cut away everything below the hem, leaving the bottom open
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, HEM_Z),
                           plane_no=(0, 0, 1), clear_inner=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.004)
    # refine so the cloth can fold
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    bm.to_mesh(ob.data); bm.free()
    # pin the hem: verts within 3 cm of the cut
    vg = ob.vertex_groups.new(name="Pin")
    vg.add([v.index for v in ob.data.vertices if v.co.z < HEM_Z + 0.03], 1.0, "REPLACE")
    # draw the hem in round the legs (the drawcord)
    for v in ob.data.vertices:
        if v.co.z < HEM_Z + 0.12:
            k = 1 - 0.35 * (1 - (v.co.z - HEM_Z) / 0.12)
            v.co.x *= k
            v.co.y = 0.03 + (v.co.y - 0.03) * k
    return ob


def build_model():
    S.clear_product()
    M = {
        "cover": SG.ph_fabric("TC_Cover", "#878b8f", "terlenka", tile=0.09, coord="Object", rough=(0.38, 0.55), nor=0.45,
                              sheen=0.1, tint_var=0.07, coat=0.0, spec=0.45),
        "leg": MAT.brushed_aluminium("TC_Leg", (0.72, 0.73, 0.75, 1), 0.28, "Z"),
        "foot": MAT.rubber("TC_Foot"),
        "clamp": MAT.plastic("TC_Clamp", "#1a1b1c", 0.45, 2500, 0.08),
        "cord": SG.rope_mat("TC_Cord", "#2a2b2d", rough=0.7),
        "lock": MAT.plastic("TC_Lock", "#151617", 0.4, 2500, 0.05),
        "btn": MAT.plastic("TC_LockBtn", "#26282a", 0.4, 2500, 0.05),
    }
    # the cover's metallic coating: silvery, not chrome
    b = M["cover"].node_tree.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = 0.35
    colliders = [join_bms("TC_Stand", standins(0.0))]
    legs, keep = [], []
    for i in range(3):
        top, bot = leg_pt(i, HEAD_Z), leg_pt(i, 0.03)
        d = (top - bot)
        L = d.length
        for k, (r, frac0, frac1) in enumerate(((0.024, 0.45, 1.0), (0.019, 0.0, 0.5))):
            a, bb = bot + d * frac0, bot + d * frac1
            bm = S.cyl_bm(r, (bb - a).length, (0, 0, 0), "Z", 24)
            o = S.obj(f"TC_Leg{i}{k}", bm, M["leg"])
            o.location = (a + bb) / 2
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
            legs.append(o)
        cl = S.obj(f"TC_Clamp{i}", S.cyl_bm(0.03, 0.05, (0, 0, 0), "Z", 24), M["clamp"])
        cl.location = bot + d * 0.47
        cl.rotation_mode = "QUATERNION"; cl.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
        ft = S.obj(f"TC_Foot{i}", S.cyl_bm(0.03, 0.03, (0, 0, 0), "Z", 24), M["foot"])
        ft.location = bot - d.normalized() * 0.005
        ft.location.z = 0.015
        legs += [cl, ft]
        colliders.append(legs[-4])
        keep.append(legs[-4])
    for o in legs:
        S.soften(o, 0.001, 2, 30)
    env = envelope()
    env.data.materials.append(M["cover"])
    for p in env.data.polygons:
        p.use_smooth = True
    SG.cloth_settle(env, frames=28, colliders=colliders, floor=False, quality=10, mass=0.12, stiff=8.0, bend=0.4,
                    pin_group="Pin", thickness=0.012)
    so = env.modifiers.new("Thick", "SOLIDIFY"); so.thickness = 0.0015; so.offset = -1.0
    SF.wrinkle(env, 0.004, 0.08, 6)
    for c in colliders:
        c.hide_render = c not in keep
        for m in list(c.modifiers):
            if m.type == "COLLISION":
                c.modifiers.remove(m)
    # drawcord round the hem with a cord lock hanging at the front
    me = env.data
    hem = sorted([env.matrix_world @ v.co for v in me.vertices if v.co.z < HEM_Z + 0.02],
                 key=lambda p: math.atan2(p.y - 0.03, p.x))
    ring = []
    for k in range(48):
        a = -math.pi + 2 * math.pi * k / 48
        near = [p for p in hem if abs(math.atan2(math.sin(math.atan2(p.y - 0.03, p.x) - a),
                                                 math.cos(math.atan2(p.y - 0.03, p.x) - a))) < 0.12]
        if near:
            r = max(math.hypot(p.x, p.y - 0.03) for p in near) + 0.004
            ring.append((r * math.cos(a), 0.03 + r * math.sin(a), HEM_Z + 0.012))
    ring.append(ring[0])
    SG.plain_tube("TC_Drawcord", ring, 0.003, M["cord"], ring=10)
    fr = ring[len(ring) * 3 // 4]
    tails = [fr, (fr[0] + 0.01, fr[1] - 0.01, fr[2] - 0.04), (fr[0] + 0.012, fr[1] - 0.012, fr[2] - 0.09)]
    SG.plain_tube("TC_CordTail", tails, 0.003, M["cord"], ring=10)
    SB.cord_lock("TC_CordLock", (fr[0] + 0.012, fr[1] - 0.014, fr[2] - 0.065), M["lock"], M["btn"])
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=1.2)
    # a 1.7 m subject needs a bigger sweep than the default (the camera sees past its edges)
    bpy.data.objects.remove(bpy.data.objects["Studio_Sweep"], do_unlink=True)
    studio.build_sweep(width=30.0, depth=20.0, height=14.0, radius=3.0)
    build_model()
    studio.frame_camera((1.2, 1.0, 1.7), elev_deg=20)
    studio.fit_frame(0.62, 0.86)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
