"""Dometic CFX5 75DZ hero model (item: data/items/food/fridge-freezer.json).

892 x 495 x 472 mm (L x W x H). Built from the Dometic product photos: slate-grey body,
proud end frames with a recessed end panel, folding handles with aluminium pivots,
two textured lids, recessed front panel with the wordmark, display at the top of the
right-hand end.

Materials and geometry helpers come from materials.py and shapes.py. Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/fridge_freezer.py").read())
    build_all()
"""
import bpy, bmesh, math
from mathutils import Vector

L, W, H = 0.892, 0.495, 0.472
FRAME_X = 0.075             # end frame thickness along X
LID_Z0, LID_T = 0.408, 0.064
HZ = 0.25                   # handle height
PROD = "Product"


import sys, importlib
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)
from materials import plastic, simple, srgb as _srgb
from shapes import box_bm, round_edges, soften, cut, chamfer_box_bm, text, obj as _obj
from studio import build_studio, frame_camera, clear_scene


# ---------------------------------------------------------------- materials --
def make_materials():
    return {
        "body": plastic("CFX_Body", "#303336", 0.50, 2500, 0.10),
        "frame": plastic("CFX_Frame", "#2e3134", 0.42, 2500, 0.08),
        "lid": plastic("CFX_Lid", "#383b3e", 0.70, 450, 0.9, 0.05, bump_dist=0.0015),
        "rubber": plastic("CFX_Rubber", "#1d1e1f", 0.80, 1800, 0.15, 0.04),
        "alu": MAT.brushed_aluminium("CFX_Aluminium"),
        "print": simple("CFX_Print", _srgb("#c9cacb"), 0.45),
        "glass": simple("CFX_Glass", (0.006, 0.006, 0.007, 1), 0.08),
        "panel": plastic("CFX_PanelBlack", "#141516", 0.45, 2500, 0.05, 0.03),
        "button": simple("CFX_Button", _srgb("#2a2c2e"), 0.35),
    }


# ----------------------------------------------------------------- geometry --
def chevron_mark(name, origin, s, mat, facing="-Y"):
    """Two stacked chevrons, a simplified stand-in for the brand mark. origin = centre, s = height (m)."""
    bm = bmesh.new()
    t = s * 0.22                                      # stroke thickness
    def chev(dx, dy):
        pts = [(0, 0), (s * 0.5, s * 0.5), (s * 0.5 + t, s * 0.5), (t, 0), (s * 0.5 + t, -s * 0.5), (s * 0.5, -s * 0.5)]
        vs = [bm.verts.new((-x + dx + s * 0.5, 0, y + dy)) for x, y in pts]  # points right
        bm.faces.new(vs[::-1])
    chev(-s * 0.55, 0)
    chev(-s * 0.05, 0)
    ob = _obj(name, bm, mat, smooth=False)
    sol = ob.modifiers.new("Thickness", "SOLIDIFY")
    sol.thickness = 0.0004
    ob.location = origin
    if facing == "+X":
        ob.rotation_euler = (0, 0, math.radians(90))
    elif facing == "-X":
        ob.rotation_euler = (0, 0, math.radians(-90))
    return ob


def build_model():
    S.clear_product()
    M = make_materials()
    parts = {}

    # base skirt (rubber band at floor level)
    bm = round_edges(box_bm((L - 0.03, W - 0.02, 0.026), (0, 0, 0.013)), 0, 0.05)
    parts["skirt"] = soften(_obj("CFX_Skirt", bm, M["rubber"]), 0.003)

    # middle body, with the recessed front panel
    body_lx = L - 2 * FRAME_X + 0.02
    bm = round_edges(box_bm((body_lx, W - 0.02, 0.396), (0, 0, 0.012 + 0.198)), 0, 0.06)
    body = soften(_obj("CFX_Body", bm, M["body"]), 0.002)
    cut(body, chamfer_box_bm((0.70, 0.02, 0.33), (0, -(W - 0.02) / 2 - 0.006, 0.205), 0.0035), "CFX_FrontRecess_cut")
    soften(body, 0.0012, 2, 30).name = "Soft recess"
    parts["body"] = body

    # end frames with recessed end panels
    for side in (-1, 1):
        cx = side * (L / 2 - FRAME_X / 2)
        bm = round_edges(box_bm((FRAME_X, W, 0.402), (cx, 0, 0.004 + 0.201)), 0, 0.072)
        fr = _obj(f"CFX_Frame_{'R' if side > 0 else 'L'}", bm, M["frame"])
        rb = round_edges(box_bm((0.03, 0.40, 0.29), (side * (L / 2), 0, 0.19)), 0, 0.035)
        cut(fr, rb, f"CFX_EndRecess_cut_{side}")
        if side > 0:   # display pocket in the top band of the right-hand frame
            cut(fr, round_edges(box_bm((0.012, 0.15, 0.036), (L / 2, 0, 0.372)), 0, 0.006, 4), "CFX_Display_cut")
        soften(fr, 0.0022)
        parts[fr.name] = fr

        # folding handle: two aluminium pivots + black bar, folded flat against the end panel
        px = side * (L / 2 - 0.015 + 0.016)
        for py in (-0.105, 0.105):
            bm = box_bm((0.032, 0.034, 0.050), (px, py, HZ))
            round_edges(bm, 0, 0.008, 4)
            pv = soften(_obj(f"CFX_Pivot_{side}_{py:+.2f}", bm, M["alu"]), 0.003, 3)
            parts[pv.name] = pv
            # dark axle cap on the pivot face
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.0075, radius2=0.0075, depth=0.004)
            for v in bm.verts:
                v.co = Vector((v.co.z * side + px + side * 0.017, v.co.x + py, v.co.y + HZ))
            parts[f"cap{side}{py}"] = _obj(f"CFX_AxleCap_{side}_{py:+.2f}", bm, M["button"])
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=0.0115, radius2=0.0115, depth=0.180)
        for v in bm.verts:   # cylinder along Y
            v.co = Vector((v.co.x + px + side * 0.004, v.co.z, v.co.y + HZ))
        parts[f"bar{side}"] = soften(_obj(f"CFX_HandleBar_{side}", bm, M["rubber"]), 0.002)

        # brand mark above the handle
        chevron_mark(f"CFX_EndMark_{side}", (side * (L / 2 - 0.0148), 0, 0.305), 0.022, M["print"],
                     "+X" if side > 0 else "-X")

    # control panel in the pocket: matte black plate, glossy screen, USB flap, two soft-touch buttons
    px0 = L / 2 - 0.0035                       # plate face, 3.5 mm below the frame surface
    bm = round_edges(box_bm((0.006, 0.146, 0.032), (px0 - 0.003, 0, 0.372)), 0, 0.005, 4)
    parts["plate"] = _obj("CFX_Panel", bm, M["panel"])
    bm = round_edges(box_bm((0.001, 0.050, 0.020), (px0 + 0.0003, -0.004, 0.372)), 0, 0.002, 3)
    parts["screen"] = _obj("CFX_Screen", bm, M["glass"])
    bm = round_edges(box_bm((0.002, 0.026, 0.022), (px0 + 0.0008, -0.050, 0.372)), 0, 0.003, 3)
    parts["usb"] = soften(_obj("CFX_USBFlap", bm, M["rubber"]), 0.0006, 2)
    for by in (0.040, 0.058):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.0055, radius2=0.0055, depth=0.0016)
        for v in bm.verts:
            v.co = Vector((v.co.z + px0 + 0.0008, v.co.x + by, v.co.y + 0.372))
        parts[f"btn{by}"] = soften(_obj(f"CFX_Button_{by:+.3f}", bm, M["button"]), 0.0005, 2)

    # lids: two slabs, outer ends rounded in plan, textured tops
    gap = 0.006
    lx = (L - 0.012 - gap) / 2
    for side in (-1, 1):
        cx = side * (gap / 2 + lx / 2)
        bm = box_bm((lx, W + 0.002, LID_T), (cx, 0, LID_Z0 + LID_T / 2))
        outer = side * (L / 2 - 0.006)
        round_edges(bm, 2, 0.065, 10, pick=lambda e, o=outer: abs(e.verts[0].co.x - o) < 1e-4)
        lid = soften(_obj(f"CFX_Lid_{'R' if side > 0 else 'L'}", bm, M["lid"]), 0.005, 4, 30)
        parts[lid.name] = lid
        # dark gasket line under each lid
        bm = box_bm((lx - 0.02, W - 0.03, 0.006), (cx, 0, LID_Z0 - 0.002))
        parts[f"gasket{side}"] = _obj(f"CFX_Gasket_{side}", bm, M["rubber"])

    # wordmark and model name on the front panel
    y = -(W - 0.02) / 2 + 0.004 - 0.0001     # printed on the recess floor (recess is 4 mm deep)
    text("CFX_Wordmark", "DOMETIC", "C:/Windows/Fonts/segoeuib.ttf", 0.050, (-0.290, y, 0.312), M["print"], spacing=1.08)
    chevron_mark("CFX_FrontMark", (-0.318, y, 0.3295), 0.034, M["print"])
    text("CFX_Model", "CFX", "C:/Windows/Fonts/segoeuil.ttf", 0.046, (0.330, y, 0.312), M["print"], align="RIGHT", spacing=1.1)
    return parts


def build_all(thumb_path=None):
    clear_scene()
    build_studio(product_scale=1.0, samples=512)
    build_model()
    frame_camera((L, W, H), fill=0.70)
    if thumb_path:
        thumb(thumb_path)


def thumb(path, pct=25, samples=48):
    s = bpy.context.scene
    old = (s.render.resolution_percentage, s.cycles.samples)
    s.render.resolution_percentage, s.cycles.samples = pct, samples
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    s.render.resolution_percentage, s.cycles.samples = old
