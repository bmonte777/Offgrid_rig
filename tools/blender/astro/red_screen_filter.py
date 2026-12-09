"""TS-Optics red acrylic glass pane 360 x 270 mm (TSNV25) hero model
(item: data/items/astro/red-screen-filter.json).

Size: 360 x 270 mm (the pick's model name; pick.dimensions_mm was null); the 3 mm thickness is an
estimate from Teleskop-Express photos, not a stated figure. Shown lying flat on the sweep, turned
across the camera: a deep red cast acrylic pane with polished, slightly rounded edges and corners
(the clear protective film it ships with is left out). The transparent material
(lights.gel_material) lets studio light through as red without refraction, so the pane's red
shadow reads on the sweep.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/astro/red_screen_filter.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, lights as L
for _m in (MAT, S, studio, L):
    importlib.reload(_m)

ITEM = "red-screen-filter"
PW, PH, PT = 0.360, 0.270, 0.003


def build_model():
    S.clear_product()
    acr = L.gel_material("Acr_Red", (0.74, 0.09, 0.10), 0.03, 1.49, gloss=0.3)   # per surface: a solid pane has two
    p = []
    pane = S.obj("Acr_Pane", S.rbox((PW, PH, PT), (0, 0, PT / 2), 0.004, axis=2, segs=6), acr)
    S.soften(pane, 0.0007, 3, 40)
    p.append(pane)
    root = S.group("Acr", p, rot=(0, 0, math.radians(-14)))
    L.drop_to_floor(root, 0.0001)


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.7)
    build_model()
    import bpy
    bpy.context.scene.cycles.transparent_max_bounces = 48     # many gel layers in a row
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.70, 0.78)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
