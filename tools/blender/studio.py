"""Shared product studio for catalogue hero renders (spec: catalogue/DESIGN.md).

Run inside Blender (MCP execute or Text editor):
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/studio.py").read())
    build_studio(); frame_camera(target_size=(0.892, 0.495, 0.472))

Units are metres. The product sits on the floor at the origin, front face toward -Y.
"""
import bpy, bmesh, math
from mathutils import Vector

RES = (2200, 1324)          # 186 x 112 mm at 300 dpi
STUDIO_COLL = "Studio"


def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.curves):
        for b in list(coll):
            if b.users == 0:
                coll.remove(b)


def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def render_settings(samples=512):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    s.cycles.device = "GPU"
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.008
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPTIX"
    s.cycles.max_bounces = 12
    s.render.resolution_x, s.render.resolution_y = RES
    s.render.resolution_percentage = 100
    s.render.film_transparent = False
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    s.view_settings.exposure = 0.0
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 92


def sweep_material():
    m = bpy.data.materials.get("Studio_Sweep") or bpy.data.materials.new("Studio_Sweep")
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.78, 0.79, 0.80, 1)
    b.inputs["Roughness"].default_value = 0.75
    return m


def build_sweep(width=12.0, depth=6.0, height=4.0, radius=1.6):
    """Seamless cyclorama: floor from -depth (front) to the back curve, then a wall up to height."""
    prof = [(-depth, 0.0)]
    back = 2.0
    for i in range(17):  # quarter circle from the floor up into the back wall
        t = math.radians(90 * i / 16)
        prof.append((back + radius * math.sin(t), radius - radius * math.cos(t)))
    prof.append((back + radius, height))
    bm = bmesh.new()
    rows = []
    for x in (-width / 2, width / 2):
        rows.append([bm.verts.new((x, y, z)) for y, z in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    me = bpy.data.meshes.new("Studio_Sweep")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("Studio_Sweep", me)
    coll(STUDIO_COLL).objects.link(ob)
    me.materials.append(sweep_material())
    ob.visible_shadow = True
    return ob


def area_light(name, loc, target, size, power, shape="RECTANGLE", size_y=None, spread=180):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = shape
    ld.size = size
    ld.size_y = size_y or size
    ld.energy = power
    ld.spread = math.radians(spread)
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    coll(STUDIO_COLL).objects.link(ob)
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def build_lights(scale=1.0):
    """Key upper-left-front, fill right, rim behind, top soft box. scale ~ product size in m."""
    s = scale
    area_light("Key", (-1.6 * s, -1.9 * s, 1.9 * s), (0, 0, 0.25 * s), 1.4 * s, 110 * s * s)
    area_light("Fill", (2.2 * s, -1.4 * s, 0.9 * s), (0, 0, 0.25 * s), 2.0 * s, 22 * s * s)
    area_light("Rim", (0.6 * s, 2.0 * s, 1.5 * s), (0, 0, 0.35 * s), 1.6 * s, 160 * s * s, size_y=0.4 * s)
    area_light("Top", (0, -0.2 * s, 2.6 * s), (0, 0, 0), 2.2 * s, 30 * s * s)
    # backdrop light: washes the back wall so it reads near-white while the product stays dark
    area_light("Backdrop", (0, 1.2 * s, 2.8), (0, 3.6, 1.0), 3.0, 1100, spread=60)


def world():
    w = bpy.data.worlds.get("Studio_World") or bpy.data.worlds.new("Studio_World")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.06, 0.06, 0.065, 1)
    bg.inputs["Strength"].default_value = 1.0
    bpy.context.scene.world = w


def frame_camera(target_size, fill=0.70, elev_deg=20, azim_deg=35, lens=85, fill_h=0.86):
    """Three-quarter front-right view. target_size = (x, y, z) bounding box in m, on the floor."""
    sx, sy, sz = target_size
    cam = bpy.data.objects.get("Camera")
    if not cam:
        cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
        coll(STUDIO_COLL).objects.link(cam)
    cam.data.lens = lens
    cam.data.sensor_width = 36
    cam.data.sensor_fit = "HORIZONTAL"
    # projected width of the box seen from azimuth: |x cos| + |y sin|
    a, e = math.radians(azim_deg), math.radians(elev_deg)
    proj_w = sx * math.cos(a) + sy * math.sin(a)
    fov_w = 2 * math.atan(18 / lens)
    dist = (proj_w / fill) / 2 / math.tan(fov_w / 2)
    # tall items: also fit the projected height into fill_h of the frame height
    proj_h = sz * math.cos(e) + (sx * math.sin(a) + sy * math.cos(a)) * math.sin(e)
    fov_h = 2 * math.atan(18 * RES[1] / RES[0] / lens)
    dist = max(dist, (proj_h / fill_h) / 2 / math.tan(fov_h / 2))
    target = Vector((0, 0, sz * 0.46))
    dirv = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = target + dirv * dist
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    # shift up slightly so the object sits a touch below centre, leaving room for the caption
    cam.data.shift_y = 0.02
    bpy.context.scene.camera = cam
    return cam


def build_studio(product_scale=1.0, samples=512):
    render_settings(samples)
    world()
    build_sweep()
    build_lights(product_scale)


ROOT = "K:/Claude Projects/Offgrid Rig/"


def thumb(path, pct=20, samples=40):
    """Small draft render (keeps the scene's final settings)."""
    s = bpy.context.scene
    old = (s.render.resolution_percentage, s.cycles.samples)
    s.render.resolution_percentage, s.cycles.samples = pct, samples
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    s.render.resolution_percentage, s.cycles.samples = old


def save_blend(item_id):
    bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}blender/{item_id}.blend", compress=True)


def final(item_id, samples=512):
    """Full-size hero render to renders/<item_id>.jpg."""
    s = bpy.context.scene
    s.render.resolution_percentage, s.cycles.samples = 100, samples
    s.render.filepath = f"{ROOT}renders/{item_id}.jpg"
    bpy.ops.render.render(write_still=True)


def fit_frame(fill_w=0.78, fill_h=0.82, coll_name="Product", iters=4, drop=0.02):
    """Refine the camera from frame_camera: move it along its view axis and set the lens shift so the
    product's projected bounding box fills fill_w x fill_h of the frame, centred (a touch low by
    `drop` to leave room for the caption). For flat-lays, whose 3D box over-estimates the view."""
    from bpy_extras.object_utils import world_to_camera_view
    scn = bpy.context.scene
    cam = scn.camera
    bpy.context.view_layer.update()     # curve bounding boxes (zips, tubes) are stale until evaluated
    pts = []
    for o in bpy.data.collections[coll_name].objects:
        if o.hide_render or o.type not in ("MESH", "CURVE", "FONT"):
            continue
        pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    aspect = RES[1] / RES[0]
    for _ in range(iters):
        cam.data.shift_x = cam.data.shift_y = 0.0
        bpy.context.view_layer.update()
        uv = [world_to_camera_view(scn, cam, p) for p in pts]
        u0, u1 = min(p.x for p in uv), max(p.x for p in uv)
        v0, v1 = min(p.y for p in uv), max(p.y for p in uv)
        k = max((u1 - u0) / fill_w, (v1 - v0) / fill_h)
        fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        # distance to the bbox centre scales the projected size ~linearly
        c = sum(pts, Vector()) / len(pts)
        d = (c - cam.location).dot(fwd)
        cam.location += fwd * (d - d * k)
    bpy.context.view_layer.update()
    uv = [world_to_camera_view(scn, cam, p) for p in pts]
    u0, u1 = min(p.x for p in uv), max(p.x for p in uv)
    v0, v1 = min(p.y for p in uv), max(p.y for p in uv)
    cam.data.shift_x = ((u0 + u1) / 2 - 0.5)
    cam.data.shift_y = ((v0 + v1) / 2 - 0.5) * aspect + drop * aspect
    return cam
