"""Compostable solids bags (30-day supply), hero model (item: data/items/water/toilet-bags.json).

Trelino recycling bags 18 L, one pack (item; pack count not stated). Shown as one coreless roll of
compostable bags lying on its side with a paper band, and the first bag pulled off the roll and lying
flat toward the camera, its sealed bottom and the perforation to the next bag visible. Sizes and colour
are estimates: bags folded to about 210 mm wide on a roll about 64 mm across; pale green translucent
starch-based film. The band print is generic ("COMPOSTABLE BAGS", "18 L", "FOR DRY TOILETS"), not the
maker's artwork; no logo.

Built from scripted geometry (parts.py ring, softgoods.py sheet bent along a profile and z_wrinkle,
soft.py film and paper) and a small wrap of the band text round the roll. No outside assets.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/water/toilet_bags.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
import bpy, bmesh
from mathutils import Vector, noise
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, parts as P, softgoods as SG
for _m in (MAT, S, studio, SF, P, SG):
    importlib.reload(_m)

ITEM = "toilet-bags"
R = math.radians
RO, RI, WD = 0.032, 0.011, 0.210    # roll radius, hole radius, folded width (along the roll axis)
T = 0.00035                          # film (folded bag, two plies) thickness for the tail


def mats():
    roll = MAT.plastic("TB_Roll", "#c9dab0", 0.34, 2400, 0.02, 0.06)
    b = roll.node_tree.nodes.get("Principled BSDF")
    b.inputs["Transmission Weight"].default_value = 0.25
    b.inputs["Subsurface Weight"].default_value = 0.3
    b.inputs["Subsurface Radius"].default_value = (0.006, 0.008, 0.004)
    b.inputs["Sheen Weight"].default_value = 0.2
    film = SF.film("TB_Film", "#dbe8c6", 0.32)
    fb = film.node_tree.nodes.get("Principled BSDF")
    fb.inputs["Transmission Weight"].default_value = 0.35
    return {
        "roll": roll,
        "film": film,
        "seal": MAT.simple("TB_Seal", MAT.srgb("#b9cd98"), 0.45),
        "perf": MAT.simple("TB_Perf", MAT.srgb("#7d8f66"), 0.6),
        "hole": MAT.simple("TB_Hole", (0.10, 0.13, 0.08, 1), 0.7),
        "band": SF.paper("TB_Band", "#f1eee4", 0.75, 0.05),
        "green": SF.gloss_print("TB_Green", "#4d7a3c", 0.4, 0.1),
        "ink": MAT.simple("TB_Ink", MAT.srgb("#22301f"), 0.55),
        "ink_w": MAT.simple("TB_InkW", MAT.srgb("#f1eee4"), 0.55),
    }


def wrap_axis_y(ob, r, cz, phi0_deg):
    """Bake a flat print lying face-up on top of a roll (axis along Y, centre height cz, radius r) into a
    mesh bent round the roll; local x becomes arc length, centred at phi0 (degrees from the top
    toward +X)."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    mw = ob.matrix_world.copy()
    if ob.type == "MESH":
        bm = bmesh.new()
        bm.from_mesh(me)
        for _ in range(6):
            long_e = [e for e in bm.edges if e.calc_length() > 0.003]
            if not long_e:
                break
            bmesh.ops.subdivide_edges(bm, edges=long_e, cuts=1, use_grid_fill=True)
        bm.to_mesh(me)
        bm.free()
    p0 = math.radians(phi0_deg)
    for v in me.vertices:
        w = mw @ v.co
        rr = r + (w.z - (cz + r))
        a = w.x / r + p0
        v.co = Vector((rr * math.sin(a), w.y, cz + rr * math.cos(a)))
    mats_ = list(ob.data.materials)
    name = ob.name
    bpy.data.objects.remove(ob, do_unlink=True)
    for m in mats_:
        if m and m.name not in [x.name for x in me.materials if x]:
            me.materials.append(m)
    nob = bpy.data.objects.new(name, me)
    S.prod_coll().objects.link(nob)
    return nob


def roll(M):
    """Roll in frame A: axis along Y, resting on the floor at x = 0; the tail runs off toward +X."""
    parts = []
    rb = P.ring_bm(RO, RI, WD, (0, 0, -WD / 2), 128)
    ob = S.obj("TB_Roll", rb, M["roll"])
    ob.rotation_euler = (R(90), 0, 0)
    ob.location = (0, 0, RO)
    S.soften(ob, 0.0012, 3, 30)
    parts.append(ob)
    # the layered end faces: thin concentric grooves on both ends
    for side in (-1, 1):
        for k, rr in enumerate([RI + 0.003 + i * 0.0021 for i in range(10)]):
            g = S.obj(f"TB_Ring{side}_{k}", P.ring_bm(rr + 0.00018, rr, 0.0003, (0, 0, 0), 96), M["seal"])
            g.rotation_euler = (R(90), 0, 0)
            g.location = (0, side * (WD / 2 + 0.00005), RO)
            parts.append(g)
    hole = S.obj("TB_HoleIn", P.ring_bm(RI + 0.0001, RI - 0.0004, WD * 0.98, (0, 0, -WD * 0.49), 64), M["hole"])
    hole.rotation_euler = (R(90), 0, 0)
    hole.location = (0, 0, RO)
    parts.append(hole)
    # paper band
    bw = 0.090
    band = S.obj("TB_Band", P.ring_bm(RO + 0.0012, RO + 0.0004, bw, (0, 0, -bw / 2), 128), M["band"])
    band.rotation_euler = (R(90), 0, 0)
    band.location = (0, 0, RO)
    parts.append(band)
    # band print, lying on top then wrapped round the roll toward the front (+X here): a green
    # panel with the title in white, and a dark sub line below it on the paper
    pan = SF.decal("TB_Panel", 0.017, 0.086, (-0.0045, 0, 2 * RO + 0.0013), M["green"], cuts=10)
    parts.append(wrap_axis_y(pan, RO + 0.0012, RO, 34))
    texts = [("COMPOSTABLE BAGS", 0.0064, -0.0045, "ink_w"), ("18 L  ·  FOR DRY TOILETS", 0.0044, 0.0085, "ink")]
    for k, (txt, size, x, mat) in enumerate(texts):
        t = S.text(f"TB_T{k}", txt, "arialbd.ttf", size, (x, 0, 2 * RO + 0.00145), M[mat], align="CENTER",
                   extrude=0.0, facing="+Z", valign="CENTER")
        t.rotation_euler = (0, 0, R(90))
        bpy.context.view_layer.update()
        parts.append(wrap_axis_y(t, RO + 0.0012, RO, 34))
    return parts


def tail(M):
    """The first bag pulled off the roll: leaves the roll's front, drops to the floor and lies flat."""
    a_det = 62.0
    a = math.radians(a_det)
    r1, r2 = RO + T / 2, 0.012
    # straight run that lands the sheet exactly on the floor (centre line at T/2)
    line = (2 * RO - r1 * (1 - math.cos(a)) - r2 * (1 - math.cos(a))) / math.sin(a)
    segs = [("arc", r1, -a_det), ("line", line), ("arc", r2, a_det), ("line", 0.135)]
    prof = SG.fold_profile(segs, start=(0.0, 2 * RO + T / 2), heading_deg=0.0, step=0.0015)
    u_det = r1 * a + line * 0.6

    def wr(u, y):   # soft film wrinkles, none where the bag is still on the roll, lifting off the floor only
        k = min(1.0, max(0.0, (u - u_det) / 0.03))
        n = noise.noise(Vector((u * 38, y * 30, 0.3))) + 0.4 * noise.noise(Vector((u * 110, y * 90, 1.7)))
        return k * 0.0011 * (0.55 + 0.45 * max(-1.0, min(1.0, n)))
    sh = SG.sheet("TB_Tail", prof, WD - 0.002, T, M["film"], cuts_w=90, y_fn=wr)
    parts = [sh]
    x_end = prof[-1][0]
    # perforation to the next bag just in front of the roll (small slits across), with this bag's
    # sealed bottom right after it; the free end is the bag's open mouth
    xp = x_end - 0.110
    n = 40
    for i in range(n):
        y = -WD / 2 + 0.004 + (WD - 0.008) * i / (n - 1)
        parts.append(S.obj(f"TB_Perf{i}", S.box_bm((0.0005, 0.0032, 0.00008), (xp, y, 0.004)), M["perf"]))
    parts.append(SF.decal("TB_SealLine", 0.004, WD - 0.004, (xp + 0.009, 0, 0.004), M["seal"], cuts=60))
    for o in parts[1:]:     # follow the wrinkles: project the slits and the seal down onto the film
        o.location.z = 0.004 if o.location.z == 0 else o.location.z
        SF.stick(o, sh, 0.00025)
    return parts


def build_model():
    S.clear_product()
    M = mats()
    parts = roll(M) + tail(M)
    # frame A (tail toward +X) turned so the tail runs toward the camera (-Y)
    S.group("TB_All", parts, (0, 0, 0), (0, 0, R(-90 + 55)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.45)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=30)
    studio.fit_frame(0.70, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
