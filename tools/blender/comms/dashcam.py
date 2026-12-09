"""Viofo A329S 2CH dashcam (front and rear cameras), hero model (item: data/items/comms/dashcam.json).

pick.dimensions_mm is null; one WebSearch gave the front camera as 99 x 61 x 43 mm (retailer
listings, 2.4 x 3.9 x 1.7 in, and DashcamTalk's A329 page) including the windscreen mount, and the
rear camera as 71 x 38 x 28 mm (DashcamTalk). The 2-channel set is the product, so both cameras are
shown: the front camera upright as it hangs from the windscreen (mount on top, lens toward the
camera) and the rear camera beside it with its lead.
Built from the Viofo product photos: matt black body with soft edges, the large 4K lens with its
CPL-ready bezel offset to one side, the wedge GPS mount with the adhesive pad sliding on a top
rail, the 2.4-inch screen and keys on the back, the VIOFO mark on the side and the small rear camera
on its own swivel mount.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/dashcam.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, screens as SC
for _m in (MAT, S, studio, SC):
    importlib.reload(_m)

ITEM = "dashcam"


def mats():
    return {
        "body": MAT.plastic("DC_Body", "#1a1b1d", 0.6, 2600, 0.07),
        "face": MAT.plastic("DC_Face", "#141517", 0.42, 2600, 0.04),
        "mount": MAT.plastic("DC_Mount", "#1d1e20", 0.55, 2600, 0.06),
        "pad": MAT.simple("DC_Pad", "#a32a2a", 0.6),
        "foam": MAT.rubber("DC_Foam", "#2a2b2d", 0.9),
        "barrel": MAT.anodised("DC_Barrel", "#202224", 0.35),
        "ring": MAT.metal("DC_Ring", "#55585c", 0.3),
        "glass": MAT.simple("DC_Glass", "#0a1024", 0.03, coat=1.0),
        "inner": MAT.simple("DC_Inner", "#020203", 0.2),
        "print": MAT.simple("DC_Print", "#cdd0d3", 0.5),
        "key": MAT.rubber("DC_Key", "#262729", 0.6),
        "scr": SC.lit("DC_Scr", "#2a3a48", 0.9, coat=0.3),
        "cable": MAT.rubber("DC_Cable", "#121314", 0.55),
        "led": MAT.emissive("DC_Led", "#2a8cff", 3.0),
    }


def lens(prefix, x, y, z, r, M, depth=0.008):
    parts = [S.obj(f"{prefix}_Barrel", S.cyl_bm(r, depth, (x, y - depth / 2, z), "Y", 64), M["barrel"])]
    S.soften(parts[0], 0.0008, 2, 35)
    parts.append(S.obj(f"{prefix}_Ring", S.cyl_bm(r * 0.86, 0.0012, (x, y - depth - 0.0004, z), "Y", 64), M["ring"]))
    parts.append(S.obj(f"{prefix}_Inner", S.cyl_bm(r * 0.74, 0.0010, (x, y - depth - 0.0010, z), "Y", 64),
                       M["inner"]))
    g = S.obj(f"{prefix}_Glass", S.cyl_bm(r * 0.58, 0.0020, (x, y - depth - 0.0012, z), "Y", 64, r2=r * 0.50),
              M["glass"])
    S.soften(g, 0.0012, 3, 30)
    parts.append(g)
    return parts


def front_cam(M):
    W, D, H = 0.099, 0.043, 0.046
    parts = []
    b = S.obj("DC_FBody", S.rbox((W, D, H), (0, 0, H / 2), 0.010, 0, 10), M["body"])
    S.soften(b, 0.0025, 3, 30)
    parts.append(b)
    f = S.obj("DC_FFace", S.rbox((W - 0.006, 0.003, H - 0.008), (0, -D / 2 - 0.0008, H / 2), 0.006, 1, 8), M["face"])
    S.soften(f, 0.0008, 2, 30)
    parts.append(f)
    fy = -D / 2 - 0.0023
    parts += lens("DC_FL", -0.020, fy, H / 2, 0.0145, M, 0.009)
    parts.append(S.text("DC_F4K", "4K  60fps", "bahnschrift.ttf", 0.0042, (0.026, fy - 0.0001, H / 2 + 0.004),
                        M["print"], align="CENTER", spacing=1.1))
    parts.append(S.text("DC_FIMX", "STARVIS 2", "bahnschrift.ttf", 0.0032, (0.026, fy - 0.0001, H / 2 - 0.004),
                        M["print"], align="CENTER", spacing=1.1))
    parts.append(S.obj("DC_FLed", S.cyl_bm(0.0010, 0.0005, (0.044, fy - 0.0002, H - 0.008), "Y", 16), M["led"]))
    # back: screen and keys
    by = D / 2 + 0.0004
    parts.append(S.obj("DC_FScr", S.rbox((0.050, 0.0006, 0.032), (-0.012, by, H / 2), 0.002, 1, 6), M["scr"]))
    for k in range(4):
        parts.append(S.obj(f"DC_FKey{k}", S.rbox((0.008, 0.002, 0.005), (0.024 + (k % 2) * 0.011, by + 0.0006,
                                                                        H / 2 + (0.006 if k < 2 else -0.006)),
                                                  0.0018, 1, 6), M["key"]))
    # side mark and USB-C port on the right side
    parts.append(S.text("DC_FMark", "VIOFO", "bahnschrift.ttf", 0.0068, (W / 2 + 0.0003, 0.004, H / 2 - 0.0028),
                        M["print"], align="CENTER", facing="+X", spacing=1.2))
    # top rail and wedge GPS mount with adhesive pad
    rail = S.obj("DC_Rail", S.rbox((0.036, 0.024, 0.004), (0.014, 0.0, H + 0.002), 0.003, 2, 6), M["mount"])
    parts.append(rail)
    mb = S.obj("DC_Mount", S.rbox((0.040, 0.030, 0.012), (0.014, 0.0, H + 0.010), 0.005, 2, 8), M["mount"])
    S.soften(mb, 0.0015, 3, 30)
    parts.append(mb)
    wedge = S.obj("DC_Wedge", S.rbox((0.040, 0.036, 0.006), (0.014, 0.003, H + 0.019), 0.005, 2, 8), M["mount"])
    wedge.rotation_euler = (math.radians(-12), 0, 0)
    parts.append(wedge)
    parts.append(S.obj("DC_Foam", S.rbox((0.038, 0.034, 0.0018), (0.014, 0.003, H + 0.0228), 0.005, 2, 8),
                       M["foam"]))
    parts.append(S.obj("DC_Liner", S.rbox((0.040, 0.036, 0.0006), (0.014, 0.003, H + 0.0240), 0.005, 2, 8),
                       M["pad"]))
    return parts


def rear_cam(M):
    W, D, H = 0.071, 0.028, 0.030
    parts = []
    b = S.obj("DC_RBody", S.rbox((W, D, H), (0, 0, H / 2), H / 2 - 0.0006, 1, 16), M["body"])
    S.soften(b, 0.002, 3, 30)
    parts.append(b)
    parts.append(S.obj("DC_RFace", S.rbox((W - 0.010, 0.002, H - 0.008), (0, -D / 2 - 0.0005, H / 2),
                                          H / 2 - 0.0046, 1, 16), M["face"]))
    fy = -D / 2 - 0.0015
    parts += lens("DC_RL", 0.0, fy, H / 2, 0.0085, M, 0.004)
    # small top mount
    parts.append(S.obj("DC_RMount", S.rbox((0.030, 0.020, 0.008), (0, 0.002, H + 0.004), 0.004, 2, 8), M["mount"]))
    parts.append(S.obj("DC_RFoam", S.rbox((0.030, 0.020, 0.0018), (0, 0.002, H + 0.0089), 0.004, 2, 8), M["foam"]))
    return parts


def build_model():
    S.clear_product()
    M = mats()
    S.group("DC_Front", front_cam(M), loc=(-0.025, 0.012, 0.0), rot=(0, 0, math.radians(18)))
    S.group("DC_Rear", rear_cam(M), loc=(0.085, -0.040, 0.0), rot=(0, 0, math.radians(-12)))
    # rear camera lead running back from its right end
    S.tube("DC_Lead", [(0.118, -0.034, 0.012), (0.132, -0.020, 0.004), (0.130, 0.020, 0.0025), (0.100, 0.050, 0.0025),
                       (0.060, 0.060, 0.0025)], 0.0021, M["cable"])


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.35)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.72, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
