"""Teltonika RUTM50 5G router, hero model (item: data/items/comms/5g-router.json).

132 x 44.2 x 95.1 mm (pick.dimensions_mm; Teltonika gives W x H x D), lying flat with the port
panel toward the camera. Built from the Teltonika product photos: black aluminium housing with
softly rounded long edges and dark plastic end panels; front panel with the 4-pin power socket,
four RJ45 ports (WAN, LAN1-3) and a USB-A port; status LEDs and the TELTONIKA wordmark on top;
SMA antenna jacks on the back, with the four supplied swivel LTE/5G antennas fitted upright so
the router reads as a router (on the rig they are replaced by the Poynting roof antenna leads).
Shared parts: shapes.rj45 / usb_a, radio.sma_jack.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/5g_router.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, radio as R
for _m in (MAT, S, studio, R):
    importlib.reload(_m)

ITEM = "5g-router"
W, H, D = 0.132, 0.0442, 0.0951
ANT_L = 0.165                     # swivel antenna blade length above the knuckle


def mats():
    return {
        "shell": MAT.anodised("RT_Shell", "#2a2c2f", 0.42),
        "panel": MAT.plastic("RT_Panel", "#18191b", 0.5, 2600, 0.06),
        "nickel": MAT.metal("RT_Nickel", "#c3c5c7", 0.25),
        "hole": MAT.simple("RT_Hole", (0.003, 0.003, 0.003, 1), 0.7),
        "dark": MAT.plastic("RT_Dark", "#141516", 0.45, 2600, 0.04),
        "usb_blue": MAT.plastic("RT_UsbBlue", "#1f5fb4", 0.4, 2400, 0.03),
        "print": MAT.simple("RT_Print", "#d9dcdf", 0.5),
        "led_g": MAT.emissive("RT_LedG", "#38ff6a", 6),
        "led_b": MAT.emissive("RT_LedB", "#3d8bff", 6),
        "led_off": MAT.simple("RT_LedOff", "#3a3d40", 0.3),
        "gold": MAT.metal("RT_Gold", "#d4b26a", 0.25),
        "thread": MAT.threaded("RT_Thread", "#d4b26a", 0.3, 0.0008, "Y"),
        "ptfe": MAT.simple("RT_Ptfe", "#eceae4", 0.5),
        "ant": MAT.rubber("RT_Ant", "#151617", 0.62),
        "rubber": MAT.rubber("RT_Foot", "#111213", 0.85),
    }


def antenna(prefix, M):
    """Swivel antenna built at the jack (origin), blade rising along +Z from a knuckle behind it."""
    p = []
    p.append(S.obj(f"{prefix}_Nut", R.knurl_bm(0.0045, 0.008, (0, 0.0040, 0), "Y", 24, 0.0003), M["nickel"]))
    p.append(S.soften(S.obj(f"{prefix}_Knuckle", S.cyl_bm(0.0058, 0.012, (0, 0.0135, 0), "X", 32), M["ant"]),
                      0.0012, 2, 35))
    p.append(S.soften(S.obj(f"{prefix}_Neck", S.cyl_bm(0.0050, 0.016, (0, 0.0135, 0.008), "Z", 32), M["ant"]),
                      0.001, 2, 35))
    p.append(S.soften(S.obj(f"{prefix}_Blade", S.rbox((0.0125, 0.0075, ANT_L), (0, 0.0135, 0.016 + ANT_L / 2),
                                                      0.0036, 2, 8), M["ant"]), 0.002, 3, 30))
    return p


def build_model():
    S.clear_product()
    M = mats()
    z0 = 0.002                                     # rubber feet
    shell = S.obj("RT_Shell", S.rbox((W, D - 0.008, H - z0), (0, 0, z0 + (H - z0) / 2), 0.006, 1, 10), M["shell"])
    S.soften(shell, 0.0008, 2, 35)
    for k, sy in enumerate((-1, 1)):
        cap = S.obj(f"RT_Cap_{k}", S.rbox((W - 0.0012, 0.0045, H - z0 - 0.0012),
                                          (0, sy * (D / 2 - 0.00225), z0 + (H - z0) / 2), 0.0055, 1, 10), M["panel"])
        S.soften(cap, 0.0007, 2, 35)
    for sx in (-1, 1):
        for sy in (-1, 1):
            S.obj(f"RT_Foot_{sx}{sy}", S.cyl_bm(0.005, z0, (sx * 0.052, sy * 0.035, z0 / 2), "Z", 24), M["rubber"])
    # front port panel
    fy = -D / 2 - 0.0001
    zc = z0 + 0.0165
    # 4-pin power socket
    pw = S.obj("RT_Pwr", S.rbox((0.0110, 0.004, 0.0110), (-0.051, fy + 0.0015, zc), 0.0012, 1, 6), M["dark"])
    S.cut(pw, S.rbox((0.0086, 0.01, 0.0086), (-0.051, fy, zc), 0.0008, 1, 6), "RT_Pwr_cut")
    S.obj("RT_PwrBack", S.box_bm((0.009, 0.0004, 0.009), (-0.051, fy + 0.003, zc)), M["hole"])
    for i, (dx, dz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        S.obj(f"RT_PwrPin_{i}", S.cyl_bm(0.0006, 0.003, (-0.051 + dx * 0.002, fy + 0.0016, zc + dz * 0.002), "Y", 10),
              M["nickel"])
    S.text("RT_PwrTxt", "PWR", "segoeuib.ttf", 0.0026, (-0.051, fy - 0.0001, zc + 0.0085), M["print"], align="CENTER")
    # RJ45 x 4
    for i, lab in enumerate(("WAN", "LAN1", "LAN2", "LAN3")):
        x = -0.031 + i * 0.0178
        S.rj45(f"RT_RJ{i}", x, fy, zc, M)
        S.text(f"RT_RJTxt{i}", lab, "segoeuib.ttf", 0.0026, (x, fy - 0.0001, zc + 0.0097), M["print"], align="CENTER")
    S.usb_a("RT_USB", 0.047, fy, zc + 0.001, M)
    S.text("RT_UsbTxt", "USB", "segoeuib.ttf", 0.0026, (0.047, fy - 0.0001, zc + 0.0085), M["print"], align="CENTER")
    # top: LEDs and wordmark
    zt = H + 0.0001
    leds = [("SIG", "led_g"), ("", "led_g"), ("", "led_g"), ("5G", "led_b"), ("WiFi", "led_g"), ("ETH", "led_off")]
    for i, (lab, mk) in enumerate(leds):
        x = -0.040 + i * 0.010
        S.obj(f"RT_Led_{i}", S.rbox((0.0045, 0.0022, 0.0006), (x, -D / 2 + 0.012, zt), 0.0008, 2, 4), M[mk])
        if lab:
            S.text(f"RT_LedTxt_{i}", lab, "segoeuib.ttf", 0.0024, (x, -D / 2 + 0.0170, zt), M["print"],
                   align="CENTER", facing="+Z")
    S.text("RT_Logo", "TELTONIKA", "bahnschrift.ttf", 0.0085, (0.0, 0.006, zt), M["print"], align="CENTER",
           facing="+Z", spacing=1.25)
    S.text("RT_Model", "RUTM50", "bahnschrift.ttf", 0.0055, (0.0, 0.019, zt), M["print"], align="CENTER",
           facing="+Z", spacing=1.2)
    # back: antenna jacks; the four LTE/5G antennas stand on the outer jacks
    by = D / 2 + 0.0001
    xs = [-0.052, -0.036, -0.018, 0.0, 0.018, 0.036, 0.052]
    fitted = {0: -10, 1: -4, 5: 4, 6: 10}           # jack index -> fan angle (deg)
    for i, x in enumerate(xs):
        R.sma_jack(f"RT_SMA{i}", x, by, zc + 0.004, M, out=1)
        if i in fitted:
            S.group(f"RT_AntGrp{i}", antenna(f"RT_Ant{i}", M), (x, by + 0.006, zc + 0.004),
                    (math.radians(-6), math.radians(fitted[i]), 0))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.3)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.72, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
