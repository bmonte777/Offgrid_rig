"""Fire Safety Stick FSS100 hand-held aerosol fire suppression stick, hero model
(item: data/items/comms/fire-safety-stick.json).

Size: 330 mm long x 40 mm diameter (pick.dimensions_mm).
Built from the maker's product photos: red cylindrical body with a white band and the product name
printed along the length, a ribbed black grip cap at the handle end, a black discharge head at the
other end with its vent ring and the yellow pull ring that starts the 100 s discharge. Shown lying on
the sweep, turned across the camera. The print is simplified.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/fire_safety_stick.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "fire-safety-stick"
R = 0.020
L = 0.330
A0 = -28.0            # print turned up toward the camera once the stick lies down
VERT = (math.radians(90), math.radians(-90), 0)   # text reading up the Z axis, facing -Y


def vtext(name, body, font, size, z, mat, x=0.0, out=0.0006, spacing=1.0):
    t = S.text(name, body, font, size, (x, -R - out, z), mat, align="CENTER", spacing=spacing, facing=VERT,
               valign="CENTER")
    return S.wrap_cyl(t, R, 0, 0, A0)


def build_model():
    S.clear_product()
    M = {
        "red": MAT.powder_coat("FS_Red", "#760c07", 0.42, 0.2),
        "white": MAT.plastic("FS_White", "#eceae4", 0.45, 3000, 0.02),
        "ink": MAT.simple("FS_Ink", "#131313", 0.5),
        "black": MAT.plastic("FS_Black", "#121314", 0.72, 2600, 0.06),
        "rub": MAT.rubber("FS_Rub", "#19191a", 0.8),
        "yellow": MAT.plastic("FS_Yellow", "#d49c00", 0.5, 2400, 0.03),
        "zinc": MAT.metal("FS_Zinc", "#b6b9bd", 0.3),
        "dark": MAT.simple("FS_Dark", "#0b0b0b", 0.6),
    }
    parts = []
    # body tube
    parts.append(S.obj("FS_Body", S.cyl_bm(R, 0.266, (0, 0, 0.165), "Z", 96), M["red"]))
    # white band with the name, reading along the stick
    parts.append(S.obj("FS_Band", S.cyl_bm(R + 0.0003, 0.150, (0, 0, 0.170), "Z", 96), M["white"]))
    parts.append(vtext("FS_Name", "FIRE SAFETY STICK", "ariblk.ttf", 0.0105, 0.170, M["red"], x=0.0040))
    parts.append(vtext("FS_Model", "FSS100  ·  100 s", "arialbd.ttf", 0.0046, 0.170, M["ink"], x=-0.0068))
    parts.append(vtext("FS_Pull", "PULL RING  ►", "arialbd.ttf", 0.0040, 0.268, M["white"], x=0.0))
    # ribbed grip cap at the handle end (z = 0)
    grip = S.obj("FS_Grip", S.lathe_bm([(0, 0.0), (0.0185, 0.0), (0.0212, 0.003), (0.0215, 0.034),
                                         (0.0205, 0.037), (0.0201, 0.040), (0, 0.040)], segs=96), M["rub"])
    parts.append(grip)
    for k in range(5):
        parts.append(S.obj(f"FS_Rib{k}", S.lathe_bm([(0, 0), (0.0219, 0), (0.0219, 0.0022), (0, 0.0022)],
                                                      (0, 0, 0.007 + k * 0.0055), 96), M["rub"]))
    # discharge head at the far end
    parts.append(S.obj("FS_Head", S.lathe_bm([(0, 0.296), (0.0203, 0.296), (0.0212, 0.300), (0.0212, 0.322),
                                               (0.0198, 0.327), (0.0170, 0.330), (0, 0.330)], segs=96),
                       M["black"]))
    # vent slots round the head
    for k in range(12):
        a = 2 * math.pi * k / 12
        sl = S.obj(f"FS_Vent{k}", S.rbox((0.0030, 0.0016, 0.0110), (0, 0, 0), 0.0007, 1, 4), M["dark"])
        sl.location = (0.0207 * math.sin(a), -0.0207 * math.cos(a), 0.311)
        sl.rotation_euler = (0, 0, a)
        parts.append(sl)
    # end face: recessed cap and the yellow pull ring
    parts.append(S.obj("FS_EndCap", S.cyl_bm(0.011, 0.002, (0, 0, 0.3305), "Z", 48), M["zinc"]))
    parts.append(S.obj("FS_RingLug", S.box_bm((0.003, 0.004, 0.006), (0, 0, 0.334)), M["yellow"]))
    ring = S.tube("FS_Ring", [(0.0, 0.010 * math.sin(t * math.pi / 14) * 1.0,
                               0.337 + 0.010 - 0.010 * math.cos(t * math.pi / 14)) for t in range(29)],
                  0.0018, M["yellow"], smooth_pts=False)
    parts.append(ring)
    # lie it down across the camera
    S.group("FS_Stick", parts, loc=(0, 0, R + 0.0015), rot=(0, math.radians(90), math.radians(27)))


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
