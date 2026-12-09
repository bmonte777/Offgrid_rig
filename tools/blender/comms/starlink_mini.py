"""Starlink Mini (original) satellite internet terminal, hero model (item: data/items/comms/starlink-mini.json).

298.5 x 259 x 38.5 mm (pick.dimensions_mm), standing on its fold-out kickstand with the white
face toward the camera and tilted back to the sky. Built from the Starlink product photos: plain
white textured face with a large soft edge radius, dark grey back shell, a wide kickstand
hinged on the back, and the DC power lead plugged into the back near the bottom right, running
off over the sweep.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/starlink_mini.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
from mathutils import Vector, Matrix
import materials as MAT, shapes as S, studio, radio as R
for _m in (MAT, S, studio, R):
    importlib.reload(_m)

ITEM = "starlink-mini"
W, HT, T = 0.2985, 0.259, 0.0385     # width (x), height of the face (local y), thickness
TILT = math.radians(62)               # face normal 28 deg above horizontal
HINGE_Y = 0.045                       # kickstand hinge on the back, local y
LIFT = (HT / 2) * math.sin(TILT)      # raise so the bottom back edge touches the floor


def build_model():
    S.clear_product()
    M = {
        "face": MAT.plastic("SM_Face", "#eef0f0", 0.42, 1200, 0.06, rough_var=0.05),
        "back": MAT.plastic("SM_Back", "#2c2e31", 0.5, 2200, 0.08),
        "stand": MAT.plastic("SM_Stand", "#26282b", 0.48, 2200, 0.08),
        "cable": MAT.rubber("SM_Cable", "#1b1c1e", 0.55),
        "plug": MAT.plastic("SM_Plug", "#1d1e20", 0.45, 2400, 0.05),
        "print": MAT.simple("SM_Print", "#8c9094", 0.5),
        "rubber": MAT.rubber("SM_Pad", "#151617", 0.85),
    }
    parts = []
    # local frame: face up (+z), back at z = 0
    back = S.obj("SM_BackShell", S.rbox((W, HT, 0.020), (0, 0, 0.010), 0.024, 2, 12), M["back"])
    S.soften(back, 0.004, 4, 30)
    face = S.obj("SM_FaceCover", S.rbox((W - 0.001, HT - 0.001, 0.014), (0, 0, 0.0255), 0.0235, 2, 12), M["face"])
    S.soften(face, 0.0055, 5, 30)
    parts += [back, face]
    # kickstand recess frame and the stand pocket print on the back
    parts.append(S.obj("SM_Recess", S.rbox((0.170, 0.150, 0.0012), (0, HINGE_Y - 0.075, -0.0004), 0.010, 2, 8),
                       M["rubber"]))
    parts.append(S.text("SM_Logo", "STARLINK", "bahnschrift.ttf", 0.010, (0, 0.100, -0.0003), M["print"],
                        align="CENTER", facing=(math.radians(180), 0, 0), spacing=1.3))
    # DC port on the back, lower right
    port = (0.105, -0.085, 0.0)
    parts.append(S.soften(S.obj("SM_PlugBody", S.cyl_bm(0.0075, 0.022, (port[0], port[1], -0.011), "Z", 32), M["plug"]),
                          0.0015, 2, 35))
    S.group("SM_Dish", parts, (0, 0, LIFT), (TILT, 0, 0))
    mw = Matrix.Translation((0, 0, LIFT)) @ Matrix.Rotation(TILT, 4, "X")

    # kickstand: from the hinge on the back down to the floor behind
    hinge = mw @ Vector((0, HINGE_Y, -0.002))
    foot = Vector((0, hinge.y + 0.095, 0.004))
    d = foot - hinge
    st = S.obj("SM_Stand", S.rbox((0.160, d.length, 0.006), (0, 0, 0), 0.008, 2, 8), M["stand"])
    S.soften(st, 0.0015, 2, 35)
    st.location = (hinge + foot) / 2
    st.rotation_euler = (-d).to_track_quat("Y", "Z").to_euler()
    S.obj("SM_Hinge", S.cyl_bm(0.006, 0.150, tuple(hinge), "X", 32), M["stand"])
    S.obj("SM_StandPad", S.box_bm((0.150, 0.010, 0.003), (0, foot.y, 0.0015)), M["rubber"])

    # power lead from the back port, down to the floor and away to the right
    p0 = mw @ Vector((port[0], port[1], -0.022))
    p1 = mw @ Vector((port[0], port[1], -0.050))
    coil = S.spiral((0.225, 0.035), 0.062, 0.034, 2.6, 0.0035, start_deg=125, clockwise=True)
    R.coax("SM_Cable", [tuple(p0), tuple(p1), (p1.x + 0.03, p1.y + 0.05, 0.0035)] + coil, M["cable"], r=0.0035)
    a, b = Vector(coil[-1]), Vector(coil[-2])
    d = (a - b).normalized()
    plug = S.obj("SM_CablePlug", S.cyl_bm(0.0065, 0.030, (0, 0, 0), "Z", 32, r2=0.0045), M["plug"])
    plug.location = a + d * 0.015
    plug.location.z = 0.0065
    plug.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    S.soften(plug, 0.0012, 2, 35)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.7)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.72, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
