"""Mobil-Safe size 3 steel safe for the camper, hero model
(item: data/items/comms/camper-safe.json).

Size: 250 x 130 x 220 mm (W x H x D; pick.dimensions_mm).
Built from the Mobil-Safe photos: black textured powder-coated steel box with folded, softly rounded
edges, the inset front door with its shut gap and concealed hinge line at the bottom, the chrome
cylinder lock with the key in it, the small maker plate, and the floor-fixing bolt heads inside the
base flange. Details of the plate are simplified.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/camper_safe.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "camper-safe"
W, H, D = 0.250, 0.130, 0.220
FY = -D / 2


def build_model():
    S.clear_product()
    M = {
        "coat": MAT.powder_coat("CS_Coat", "#121314", 0.62, 0.0),
        "gap": MAT.simple("CS_Gap", "#060606", 0.8),
        "chrome": MAT.metal("CS_Chrome", "#d4d7da", 0.16),
        "brass": MAT.metal("CS_Key", "#b9bcbf", 0.24),
        "plate": MAT.brushed_aluminium("CS_Plate", rough=0.28, axis="X"),
        "ink": MAT.simple("CS_Ink", "#141414", 0.5),
        "bolt": MAT.metal("CS_Bolt", "#9a9da1", 0.35),
        "dark": MAT.simple("CS_Dark", "#0b0b0b", 0.6),
    }
    body = S.obj("CS_Body", S.rbox((W, D, H), (0, 0, H / 2), 0.004, 1, 6), M["coat"])
    S.soften(body, 0.0025, 3, 30)
    # door: a panel set into the front with a dark shut gap all round
    S.obj("CS_Gap", S.rbox((W - 0.020, 0.002, H - 0.020), (0, FY - 0.0002, H / 2), 0.003, 1, 6), M["gap"])
    door = S.obj("CS_Door", S.rbox((W - 0.024, 0.004, H - 0.024), (0, FY - 0.0012, H / 2), 0.002, 1, 6), M["coat"])
    S.soften(door, 0.0012, 2, 30)
    # concealed hinge knuckles at the bottom of the door
    for sx in (-1, 1):
        S.obj(f"CS_Hinge{sx}", S.cyl_bm(0.0035, 0.030, (sx * 0.080, FY - 0.0015, 0.014), "X", 24), M["coat"])
    # cylinder lock with the key, top centre of the door
    ly, lz = FY - 0.0032, H - 0.034
    S.obj("CS_LockBezel", S.cyl_bm(0.0110, 0.0030, (0, ly - 0.0005, lz), "Y", 48), M["chrome"])
    S.obj("CS_LockCore", S.cyl_bm(0.0078, 0.0010, (0, ly - 0.0024, lz), "Y", 48), M["chrome"])
    S.obj("CS_KeyWay", S.box_bm((0.0014, 0.0012, 0.0090), (0, ly - 0.0030, lz)), M["dark"])
    # key: blade into the lock, head angled out
    S.obj("CS_KeyBlade", S.box_bm((0.0022, 0.012, 0.0070), (0, ly - 0.0080, lz)), M["brass"])
    kh = S.obj("CS_KeyHead", S.rbox((0.026, 0.0030, 0.020), (0, 0, 0), 0.008, 1, 10), M["brass"])
    kh.location = (0, ly - 0.0165, lz)
    kh.rotation_euler = (0, math.radians(90), 0)
    S.cut(kh, S.cyl_bm(0.0028, 0.01, (0.007, 0, 0), "Y", 24), "CS_KeyHole")
    # maker plate
    S.obj("CS_Plate", S.rbox((0.060, 0.0008, 0.014), (0.072, FY - 0.0034, 0.030), 0.0015, 1, 6), M["plate"])
    S.text("CS_Brand", "MOBIL-SAFE", "arialbd.ttf", 0.0062, (0.072, FY - 0.0040, 0.0275), M["ink"], align="CENTER",
           spacing=1.05)
    # stamped finger recess under the lock
    S.obj("CS_Recess", S.rbox((0.050, 0.0010, 0.008), (0, FY - 0.0030, lz - 0.026), 0.004, 1, 6), M["gap"])
    # top-face screw heads (floor-fix bolts are inside; two rivets show on the top edge)
    for sx in (-1, 1):
        for sy in (-1, 1):
            S.obj(f"CS_Rivet{sx}{sy}", S.cyl_bm(0.0040, 0.0010, (sx * 0.100, sy * 0.080, H + 0.0004), "Z", 24),
                  M["bolt"])


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.6)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.66, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
