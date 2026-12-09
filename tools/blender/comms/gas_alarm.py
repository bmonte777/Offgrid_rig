"""Thitronik G.A.S.-pro gas alarm with LPG sensor and CO sensor, hero model
(item: data/items/comms/gas-alarm.json).

Size: control unit 101 x 91 x 39 mm (Frankana listing 310/861: 101 wide, 39 high, 91 deep; it does not
say whether that is the unit or the pack, so treat it as the unit). The two plug-in sensors are an
ESTIMATE, about 56 x 32 x 22 mm each (no published size). pick.dimensions_mm is null.
Built from the Thitronik photos: white control unit with the dark front band carrying the G.A.S.-pro
name, the power and alarm LEDs and the mute key, the siren hole grille and the maker name; the
propane/butane sensor and the CO sensor as small white vented housings on grey leads. The set is the
product (unit + both sensors), shown as a small layout: unit standing, sensors in front on their leads.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/comms/gas_alarm.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, radio as RD
for _m in (MAT, S, studio, RD):
    importlib.reload(_m)

ITEM = "gas-alarm"
W, H, D = 0.101, 0.091, 0.039


def sensor(prefix, M, label, front, loc, rz):
    w, d, h = 0.056, 0.032, 0.022
    o = []
    b = S.obj(f"{prefix}_Body", S.rbox((w, d, h), (0, 0, h / 2), 0.008, 2, 10), M["white"])
    S.soften(b, 0.0025, 3, 30)
    o.append(b)
    # vent slots on top
    for k in range(6):
        o.append(S.obj(f"{prefix}_Vent{k}", S.rbox((0.0022, 0.016, 0.0010), (0.006 + k * 0.0042, 0, h + 0.0001),
                                                    0.0009, 2, 4), M["dark"]))
    o.append(S.text(f"{prefix}_Lab", label, "arialbd.ttf", 0.0048, (-0.024, -0.004, h + 0.0001), M["ink"],
                    facing="+Z"))
    o.append(S.text(f"{prefix}_Brand", "THITRONIK", "arialbd.ttf", 0.0024, (-0.024, 0.006, h + 0.0001), M["grey"],
                    facing="+Z"))
    o.append(S.text(f"{prefix}_Front", front, "arialbd.ttf", 0.0070, (-0.017, -d / 2 - 0.0002, 0.0085), M["ink"]))
    # cable gland at the back
    o.append(S.obj(f"{prefix}_Gland", S.cyl_bm(0.0042, 0.008, (0, d / 2 + 0.003, 0.009), "Y", 24), M["white2"]))
    return S.group(f"{prefix}_Grp", o, loc=loc, rot=(0, 0, rz))


def build_model():
    S.clear_product()
    M = {
        "white": MAT.plastic("GA_White", "#e6e5e0", 0.45, 2800, 0.03),
        "white2": MAT.plastic("GA_White2", "#d7d6d0", 0.5, 2800, 0.03),
        "band": MAT.plastic("GA_Band", "#2a2c2f", 0.5, 2800, 0.03),
        "dark": MAT.simple("GA_Dark", "#151515", 0.7),
        "ink": MAT.simple("GA_Ink", "#202020", 0.5),
        "grey": MAT.simple("GA_Grey", "#86888a", 0.5),
        "wtext": MAT.simple("GA_WText", "#eeeeee", 0.5),
        "red": MAT.simple("GA_Red", "#a3180e", 0.5),
        "led_g": MAT.emissive("GA_LedG", "#38ff6a", 2.2),
        "led_r": MAT.simple("GA_LedR", "#6e1410", 0.25, coat=0.5),
        "cable": MAT.rubber("GA_Cable", "#8d9093", 0.55),
        "key": MAT.rubber("GA_Key", "#3a3c40", 0.6),
    }
    # control unit, standing, face toward -Y
    body = S.obj("GA_Body", S.rbox((W, D, H), (0, 0, H / 2), 0.010, 1, 12), M["white"])
    S.soften(body, 0.004, 3, 30)
    fy = -D / 2
    band = S.obj("GA_Band", S.rbox((W - 0.010, 0.002, 0.030), (0, fy - 0.0006, H - 0.024), 0.005, 1, 8), M["band"])
    S.soften(band, 0.0006, 2, 30)
    S.text("GA_Name", "G.A.S.-pro", "arialbd.ttf", 0.0098, (-0.040, fy - 0.0018, H - 0.025), M["wtext"])
    S.text("GA_Sub", "Gas-Alarm-System", "arial.ttf", 0.0036, (-0.040, fy - 0.0018, H - 0.0315), M["grey"])
    # LEDs and the mute key on the band
    S.obj("GA_LedG", S.cyl_bm(0.0018, 0.0012, (0.024, fy - 0.0018, H - 0.0175), "Y", 20), M["led_g"])
    S.obj("GA_LedR", S.cyl_bm(0.0018, 0.0012, (0.034, fy - 0.0018, H - 0.0175), "Y", 20), M["led_r"])
    k = S.obj("GA_Key", S.cyl_bm(0.0055, 0.0022, (0.029, fy - 0.0020, H - 0.0300), "Y", 32), M["key"])
    S.soften(k, 0.0007, 2, 30)
    # siren grille and maker name
    RD.grille("GA_Siren", 0, 0.040, fy - 0.0001, 0.034, 0.034, 0.0042, 0.0011, M["dark"], round_=True)
    S.text("GA_Brand", "THITRONIK", "arialbd.ttf", 0.0056, (0, fy - 0.0002, 0.012), M["ink"], align="CENTER",
           spacing=1.1)
    # sensors in front, on leads that run back under the unit
    sensor("GA_Lpg", M, "Propan / Butan", "LPG", (-0.052, -0.072, 0), math.radians(-18))
    sensor("GA_Co", M, "Kohlenmonoxid", "CO", (0.048, -0.080, 0), math.radians(14))
    S.tube("GA_LeadL", [(-0.046, -0.050, 0.009), (-0.040, -0.035, 0.003), (-0.030, -0.028, 0.0015),
                        (-0.020, -0.024, 0.0015), (-0.012, 0.000, 0.0015)], 0.0016, M["cable"])
    S.tube("GA_LeadR", [(0.042, -0.058, 0.009), (0.040, -0.042, 0.003), (0.028, -0.032, 0.0015),
                        (0.014, -0.026, 0.0015), (0.010, 0.000, 0.0015)], 0.0016, M["cable"])


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.4)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size)
    studio.fit_frame(0.68, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
