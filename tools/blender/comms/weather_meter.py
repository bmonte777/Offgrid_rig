"""Kestrel 5500 Weather Meter, hero model (item: data/items/comms/weather-meter.json).

127 x 45 x 28 mm (pick.dimensions_mm), standing upright with the face toward the camera.
Built from the Kestrel product photos: rounded impact-resistant housing (shown in Kestrel orange;
also sold in tan, olive, blue and black) with a black face panel, the replaceable vane impeller
spinning in its round through-port at the top, the monochrome backlit LCD showing wind, temperature
and pressure, the arrow keys with the centre select and the power key, the KESTREL wordmark, and
the lanyard eye at the bottom. The slide-on impeller cover is left off.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/weather_meter.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
import bmesh
from mathutils import Matrix
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, screens as SC
for _m in (MAT, S, studio, SC):
    importlib.reload(_m)

ITEM = "weather-meter"
W, H, D = 0.045, 0.127, 0.028
PORT_Z, PORT_R = 0.106, 0.0135


def impeller(name, c, r, mat):
    """Vane impeller in the X-Z plane (axis along Y): hub plus 8 twisted blades."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=r * 0.22, radius2=r * 0.22, depth=0.007,
                          matrix=Matrix.Rotation(math.radians(90), 4, "X"))
    for i in range(8):
        a = 2 * math.pi * i / 8
        ret = bmesh.ops.create_cube(bm, size=1.0)
        vs = ret["verts"]
        for v in vs:
            v.co.x *= r * 0.78
            v.co.y *= 0.0055
            v.co.z *= 0.0006
            v.co.x += r * 0.5
        rot = Matrix.Rotation(a, 4, "Y") @ Matrix.Rotation(math.radians(35), 4, "X")
        bmesh.ops.transform(bm, matrix=rot, verts=vs)
    o = S.obj(name, bm, mat)
    o.location = c
    return o


def build_model():
    S.clear_product()
    M = {
        "body": MAT.plastic("KS_Body", "#c2440a", 0.56, 2400, 0.05),
        "face": MAT.plastic("KS_Face", "#17181a", 0.45, 2600, 0.05),
        "glass": MAT.simple("KS_Glass", "#05070a", 0.12, coat=0.4),
        "lcd": SC.lit("KS_Lcd", "#c3ccc4", 0.8, coat=0.0),
        "lcdtxt": MAT.simple("KS_LcdTxt", "#111614", 0.5),
        "key": MAT.rubber("KS_Key", "#2b2d30", 0.6),
        "keytxt": MAT.simple("KS_KeyTxt", "#d0d3d6", 0.5),
        "imp": MAT.plastic("KS_Imp", "#ecebe6", 0.4, 2400, 0.03),
        "port": MAT.plastic("KS_Port", "#121315", 0.5, 2600, 0.05),
        "print": MAT.simple("KS_Print", "#e6e8ea", 0.5),
        "metal": MAT.metal("KS_Metal", "#a8abae", 0.3),
    }
    body = S.obj("KS_Body", S.rbox((W, D, H), (0, 0, H / 2), 0.013, 1, 14), M["body"])
    S.soften(body, 0.0045, 4, 30)
    S.cut(body, S.cyl_bm(PORT_R, 0.06, (0, 0, PORT_Z), "Y", 64), "KS_Port_cut")
    # port lining ring and impeller
    ring = S.obj("KS_PortRing", S.cyl_bm(PORT_R + 0.0002, D - 0.002, (0, 0, PORT_Z), "Y", 64), M["port"])
    S.cut(ring, S.cyl_bm(PORT_R - 0.0012, 0.06, (0, 0, PORT_Z), "Y", 64), "KS_Ring_cut")
    impeller("KS_Impeller", (0, 0, PORT_Z), PORT_R - 0.0016, M["imp"])
    S.obj("KS_Spoke", S.box_bm((2 * PORT_R, 0.0015, 0.0014), (0, D / 2 - 0.003, PORT_Z)), M["port"])
    # face panel below the port
    fy = -D / 2
    face = S.obj("KS_Face", S.rbox((W - 0.008, 0.003, 0.084), (0, fy, 0.047), 0.008, 1, 10), M["face"])
    S.soften(face, 0.0012, 2, 30)
    fy -= 0.0015
    S.text("KS_Brand", "KESTREL", "bahnschrift.ttf", 0.0046, (0, fy - 0.0002, 0.0830), M["print"], align="CENTER",
           spacing=1.3)
    dz = 0.066
    S.obj("KS_Glass", S.rbox((0.032, 0.0008, 0.026), (0, fy - 0.0002, dz), 0.003, 1, 6), M["glass"])
    ly = fy - 0.0007
    S.obj("KS_Lcd", S.box_bm((0.028, 0.0002, 0.022), (0, ly, dz)), M["lcd"], smooth=False)
    rows = (("WIND", "3.4", "m/s"), ("TEMP", "12.6", "°C"), ("BARO", "1013", "hPa"))
    for i, (lb, v, u) in enumerate(rows):
        z = dz + 0.0060 - i * 0.0068
        S.text(f"KS_L{i}", lb, "segoeuib.ttf", 0.0018, (-0.0125, ly - 0.0002, z - 0.0005), M["lcdtxt"])
        S.text(f"KS_V{i}", v, "segoeuib.ttf", 0.0046, (0.0065, ly - 0.0002, z - 0.0016), M["lcdtxt"], align="RIGHT")
        S.text(f"KS_U{i}", u, "segoeui.ttf", 0.0018, (0.0125, ly - 0.0002, z - 0.0005), M["lcdtxt"], align="RIGHT")
    # keys: arrows around the centre select, power below
    kz = 0.034
    for k, (x, z, lb) in enumerate(((0, kz + 0.0085, "▲"), (0, kz - 0.0085, "▼"), (-0.010, kz, "◄"),
                                    (0.010, kz, "►"))):
        kk = S.obj(f"KS_Arr{k}", S.rbox((0.0080, 0.0022, 0.0060), (x, fy - 0.0008, z), 0.0024, 1, 6), M["key"])
        S.soften(kk, 0.0006, 2, 35)
        S.text(f"KS_AT{k}", lb, "seguisym.ttf", 0.0026, (x, fy - 0.0020, z - 0.0009), M["keytxt"], align="CENTER")
    sel = S.obj("KS_Sel", S.cyl_bm(0.0035, 0.0022, (0, fy - 0.0008, kz), "Y", 32), M["key"])
    S.soften(sel, 0.0006, 2, 35)
    pw = S.obj("KS_Power", S.rbox((0.012, 0.0022, 0.0065), (0, fy - 0.0008, 0.016), 0.0028, 1, 6), M["key"])
    S.soften(pw, 0.0006, 2, 35)
    S.text("KS_PwT", "⏻", "seguisym.ttf", 0.0034, (0, fy - 0.0020, 0.0148), M["keytxt"], align="CENTER")
    S.text("KS_Model", "5500 WEATHER METER", "segoeuib.ttf", 0.0019, (0, fy - 0.0002, 0.0075), M["print"],
           align="CENTER")
    # lanyard eye at the bottom back
    eye = S.obj("KS_Eye", S.rbox((0.010, 0.006, 0.006), (0, D / 2 - 0.004, 0.002), 0.0025, 1, 6), M["body"])
    S.cut(eye, S.cyl_bm(0.0018, 0.02, (0, D / 2 - 0.004, 0.002), "X", 20), "KS_Eye_cut")


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.62, 0.86, drop=0.0)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
