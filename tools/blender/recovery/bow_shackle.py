"""Nakatanenga stainless bow shackle 22 mm, 4.75 t, hero model (item: data/items/recovery/bow-shackle.json).

pick.dimensions_mm is null. Sizes from the standard 4.75 t (3/4 in) bow-shackle table (Crosby G-209
pattern, which this stainless shackle follows): body 19 mm, screw pin 22 mm, inside width 32 mm,
inside length about 71 mm, bow inside width about 52 mm; overall about 124 x 44 x 114 mm.
Built from the shop photo: polished stainless body with forged eyes, screw pin with a round collar
and a small turning eye on one side, the threaded end showing on the other. Shown standing on its
eyes, bow up, pin across the view.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/bow_shackle.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
import materials as MAT, shapes as S, studio, lights as LT
for _m in (MAT, S, studio, LT):
    importlib.reload(_m)

ITEM = "bow-shackle"
MM = 0.001
R_BODY = 9.5 * MM       # 19 mm body
R_PIN = 11 * MM         # 22 mm pin
LEG_X = 25.5 * MM       # leg centreline (32 mm inside width)
EYE_Z = 21 * MM         # pin axis height


def mats():
    return {
        "steel": MAT.metal("SH_Steel", "#cfd1d3", 0.2),
        "satin": MAT.metal("SH_Satin", "#c4c6c8", 0.26),
        "thread": MAT.threaded("SH_Thread", "#c6c8ca", 0.24, pitch=0.0025, axis="X"),
        "stamp": MAT.metal("SH_Stamp", "#9a9c9e", 0.42),
    }


def body(M):
    pts = [(-LEG_X, 0, EYE_Z), (-LEG_X, 0, 40 * MM), (-31 * MM, 0, 60 * MM), (-35.5 * MM, 0, 79 * MM),
           (-31 * MM, 0, 97 * MM), (-18 * MM, 0, 109 * MM), (0, 0, 113 * MM),
           (18 * MM, 0, 109 * MM), (31 * MM, 0, 97 * MM), (35.5 * MM, 0, 79 * MM), (31 * MM, 0, 60 * MM),
           (LEG_X, 0, 40 * MM), (LEG_X, 0, EYE_Z)]
    bow = S.tube("SH_Bow", pts, R_BODY, M["steel"], res=24, bevel_res=10)
    # forged eyes: thick discs round the pin, flattened a little front to back
    for sx in (-1, 1):
        prof = [(0.0, -8 * MM), (17 * MM, -8 * MM), (19.5 * MM, -6.5 * MM), (20 * MM, 0), (19.5 * MM, 6.5 * MM),
                (17 * MM, 8 * MM), (0.0, 8 * MM)]
        e = S.obj(f"SH_Eye_{sx}", S.lathe_bm(prof, (0, 0, 0), 64), M["steel"])
        e.rotation_euler = (0, math.radians(90), 0)
        e.location = (sx * LEG_X, 0, EYE_Z)
        e.scale = (1.0, 0.86, 1.0)
        S.cut(e, S.cyl_bm(R_PIN + 0.0003, 0.05, (0, 0, 0), "Z", 48), f"SH_EyeHole_{sx}_cut")
    return bow


def pin(M):
    x_in = -LEG_X - 8 * MM            # outer face of the left eye
    x_out = LEG_X + 8 * MM
    S.obj("SH_Pin", S.cyl_bm(R_PIN, x_out - x_in + 0.002, ((x_in + x_out) / 2, 0, EYE_Z), "X", 64), M["satin"])
    S.obj("SH_Thread", S.cyl_bm(R_PIN * 0.97, 0.009, (x_out + 0.0045, 0, EYE_Z), "X", 64), M["thread"])
    tip = S.obj("SH_Tip", S.cyl_bm(R_PIN * 0.97, 0.002, (x_out + 0.010, 0, EYE_Z), "X", 64, r2=R_PIN * 0.8),
                M["satin"])
    # collar head with the turning eye
    head = S.obj("SH_Head", S.cyl_bm(19 * MM, 0.009, (x_in - 0.0045, 0, EYE_Z), "X", 64), M["steel"])
    S.soften(head, 0.0012, 3, 30)
    tab = S.obj("SH_Tab", S.rbox((0.012, 0.007, 0.024), (x_in - 0.014, 0, EYE_Z), 0.0035, 1, 6), M["steel"])
    S.soften(tab, 0.0015, 3, 30)
    ring = S.obj("SH_TabEye", S.cyl_bm(0.0105, 0.007, (x_in - 0.020, 0, EYE_Z), "Y", 48), M["steel"])
    S.cut(ring, S.cyl_bm(0.0048, 0.02, (x_in - 0.020, 0, EYE_Z), "Y", 32), "SH_TabHole_cut")
    S.soften(ring, 0.0012, 3, 30)
    S.soften(tip, 0.0005, 2, 30)


def build_model():
    S.clear_product()
    M = mats()
    body(M)
    pin(M)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.25)
    build_model()
    studio.frame_camera((0.124, 0.044, 0.114))
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
