"""Thitronik WiPro III wireless camper alarm (central unit + remote), hero model
(item: data/items/comms/camper-alarm.json).

Size: central unit 100 x 26 x 68 mm (pick.dimensions_mm); the remote key is an ESTIMATE, about
58 x 34 x 13 mm (no published size).
Built from the Thitronik photos: black textured central unit with the printed label (maker,
WiPro III, 868 MHz), the status LED, the multi-pin harness socket on one end with its plug and a
loose bundle of coloured wires; the black hand-held remote with lock and unlock keys, red LED and
key-ring eye. Unit standing on its long edge, remote in front.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/camper_alarm.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio
for _m in (MAT, S, studio):
    importlib.reload(_m)

ITEM = "camper-alarm"
W, D, H = 0.100, 0.026, 0.068


def remote(M, loc, rz):
    w, d, h = 0.034, 0.058, 0.013
    o = []
    b = S.obj("CA_RemBody", S.rbox((w, d, h), (0, 0, h / 2), 0.012, 2, 14), M["black"])
    S.soften(b, 0.0040, 4, 30)
    o.append(b)
    # two rubber keys with lock / unlock marks and the LED
    for k, (y, sym) in enumerate(((-0.008, "🔒"), (0.010, "🔓"))):
        key = S.obj(f"CA_RemKey{k}", S.cyl_bm(0.0075, 0.0018, (0, y, h + 0.0004), "Z", 40), M["key"])
        S.soften(key, 0.0007, 2, 30)
        o.append(key)
        o.append(S.text(f"CA_RemSym{k}", sym, "seguisym.ttf", 0.0070, (0, y, h + 0.0014), M["grey"],
                        align="CENTER", facing="+Z", valign="CENTER"))
    o.append(S.obj("CA_RemLed", S.cyl_bm(0.0013, 0.0008, (0, -0.021, h + 0.0001), "Z", 16), M["led"]))
    # key-ring eye at the top end
    eye = S.obj("CA_RemEye", S.rbox((0.014, 0.010, 0.006), (0, d / 2 + 0.003, 0.0065), 0.004, 2, 8), M["black"])
    S.cut(eye, S.cyl_bm(0.0030, 0.02, (0, d / 2 + 0.004, 0.0065), "Z", 24), "CA_RemEyeHole")
    o.append(eye)
    o.append(S.text("CA_RemBrand", "THITRONIK", "arialbd.ttf", 0.0028, (0, -0.0258, h - 0.0005), M["grey"],
                    align="CENTER", facing="+Z", valign="CENTER"))
    return S.group("CA_Remote", o, loc=loc, rot=(0, 0, rz))


def build_model():
    S.clear_product()
    M = {
        "black": MAT.plastic("CA_Black", "#18191b", 0.58, 2600, 0.07),
        "key": MAT.rubber("CA_Key", "#2b2d30", 0.6),
        "label": MAT.simple("CA_Label", "#c9cbcc", 0.45),
        "ink": MAT.simple("CA_Ink", "#141414", 0.5),
        "grey": MAT.simple("CA_Grey", "#8b8d90", 0.5),
        "red": MAT.simple("CA_Red", "#a3180e", 0.5),
        "led": MAT.emissive("CA_Led", "#ff2a1a", 2.0),
        "plug": MAT.plastic("CA_Plug", "#232426", 0.5, 2600, 0.04),
        "pins": MAT.metal("CA_Pins", "#c9a65a", 0.3),
        "w_red": MAT.rubber("CA_WRed", "#8e140c", 0.5),
        "w_blk": MAT.rubber("CA_WBlk", "#141414", 0.5),
        "w_yel": MAT.rubber("CA_WYel", "#c08a00", 0.5),
        "w_blu": MAT.rubber("CA_WBlu", "#1d3f86", 0.5),
        "w_grn": MAT.rubber("CA_WGrn", "#2a6a33", 0.5),
        "w_wht": MAT.rubber("CA_WWht", "#d8d8d4", 0.5),
    }
    body = S.obj("CA_Body", S.rbox((W, D, H), (0, 0, H / 2), 0.006, 1, 10), M["black"])
    S.soften(body, 0.0025, 3, 30)
    fy = -D / 2
    # parting line and screw bosses on the face
    S.obj("CA_Seam", S.box_bm((W + 0.0002, D * 0.06, 0.0006), (0, 0.004, H / 2 - 0.004)), M["ink"])
    # printed label
    S.plate("CA_Label", 0.060, 0.034, (-0.010, fy - 0.0001, H / 2 + 0.004), M["label"], r=0.002)
    ly = fy - 0.0004
    S.text("CA_Brand", "THITRONIK", "arialbd.ttf", 0.0060, (-0.010, ly, H / 2 + 0.0125), M["red"], align="CENTER",
           spacing=1.1)
    S.text("CA_Model", "WiPro III", "arialbd.ttf", 0.0085, (-0.010, ly, H / 2 + 0.0010), M["ink"], align="CENTER")
    S.text("CA_Freq", "868,35 MHz  ·  12 / 24 V", "arial.ttf", 0.0032, (-0.010, ly, H / 2 - 0.0060), M["ink"],
           align="CENTER")
    for i in range(3):
        S.plate(f"CA_Bar{i}", 0.040 - i * 0.008, 0.0010, (-0.010, ly, H / 2 - 0.0095 - i * 0.0024), M["grey"])
    # status LED window and learn key
    S.obj("CA_LedWin", S.cyl_bm(0.0022, 0.0012, (0.032, fy - 0.0004, H - 0.018), "Y", 24), M["led"])
    S.obj("CA_Learn", S.cyl_bm(0.0030, 0.0012, (0.032, fy - 0.0004, H - 0.030), "Y", 24), M["key"])
    S.text("CA_LearnT", "LEARN", "arialbd.ttf", 0.0022, (0.032, fy - 0.0002, H - 0.0375), M["grey"], align="CENTER")
    # harness socket and plug on the +X end
    S.obj("CA_Socket", S.rbox((0.004, 0.018, 0.030), (W / 2 + 0.0015, 0, H / 2), 0.002, 0, 6), M["plug"])
    plug = S.obj("CA_Plug", S.rbox((0.016, 0.016, 0.028), (W / 2 + 0.011, 0, H / 2), 0.002, 0, 6), M["plug"])
    S.soften(plug, 0.0008, 2, 30)
    S.obj("CA_Latch", S.box_bm((0.008, 0.003, 0.010), (W / 2 + 0.011, -0.0090, H / 2)), M["plug"])
    wires = ["w_red", "w_blk", "w_yel", "w_blu", "w_grn", "w_wht"]
    for k, m in enumerate(wires):
        z0 = H / 2 - 0.0110 + k * 0.0044
        spread = (k - 2.5) * 0.010
        pts = [(W / 2 + 0.019, 0.0, z0), (W / 2 + 0.032, 0.002, z0 - 0.004), (W / 2 + 0.044, 0.012 + spread * 0.3,
                                                                             max(0.0012, z0 * 0.35)),
               (W / 2 + 0.050 + spread * 0.5, 0.040 + spread, 0.0012),
               (W / 2 + 0.040 + spread * 1.4, 0.075 + spread * 0.8, 0.0012)]
        S.tube(f"CA_Wire{k}", pts, 0.0011, M[m])
    remote(M, (-0.026, -0.070, 0), math.radians(-62))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.4)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.68, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
