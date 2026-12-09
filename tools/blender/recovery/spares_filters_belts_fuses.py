"""Filters, belt, fuses and relays spares, flat-lay hero
(item: data/items/recovery/spares-filters-belts-fuses.json).

Kit shown as an overhead-angle flat-lay (catalogue/DESIGN.md, "Kits and assemblies") of what the
pick lists: the engine air filter (17801-F4010) and cabin filter (87139-0C010) as plain unbranded
panel filters, the accessory belt coiled twice, and a compartment box of mini and low-profile mini
blade fuses, J-case cartridge fuses, two relays and wedge bulbs. Sizes are estimates (no WebSearch:
Toyota publishes none): air filter about 300 x 225 x 50 mm, cabin filter 215 x 195 x 30 mm, belt
22 mm wide (8 ribs) about 1.6 m long, box 150 x 100 x 24 mm, mini fuse 10.9 x 3.8 x 16 mm, J-case
16 x 12 x 16 mm, relay 26 x 26 x 25 mm. No outside assets: scripted with tools/blender/parts.py and
soft.py; nothing downloaded or bought.

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/spares_filters_belts_fuses.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import materials as MAT, shapes as S, studio, soft as SF, parts as P
for _m in (MAT, S, studio, SF, P):
    importlib.reload(_m)

ITEM = "spares-filters-belts-fuses"
FUSE = {"5": "#c8a46a", "7.5": "#7a4a2a", "10": "#c8202a", "15": "#2a5bc8", "20": "#e8c420", "25": "#e8e8e4",
        "30": "#2f9a46"}
JCASE = {"30": "#e07aa8", "40": "#2f9a46", "50": "#c8202a", "60": "#e8c420"}


def mats():
    M = {
        "media": MAT.fabric("FB_Media", "#e9e1cc", 0.95, weave=3000, strength=0.15, sheen=0.2),
        "frame": MAT.rubber("FB_Frame", "#232426", 0.7),
        "cmedia": MAT.fabric("FB_CMedia", "#f2f2ee", 0.95, weave=3000, strength=0.15, sheen=0.2),
        "cframe": MAT.plastic("FB_CFrame", "#5c5f63", 0.55, 2600, 0.04),
        "belt_ribs": P.ribbed_rubber("FB_BeltRibs", "#19191a", 0.0028, "Z", 0.65),
        "belt": MAT.rubber("FB_Belt", "#1d1d1e", 0.75),
        "box": P.tinted_plastic("FB_Box", "#e9eef0", 0.18, 0.75),
        "blade": MAT.metal("FB_Blade", "#d8dadc", 0.25),
        "relay": MAT.plastic("FB_Relay", "#141516", 0.45, 2600, 0.04),
        "white": MAT.simple("FB_White", "#eeeeea", 0.45),
        "ink": MAT.simple("FB_Ink", "#16171a", 0.5),
        "glass": MAT.clear_plastic("FB_Glass", "#f7f7f5", 0.04, 1.5),
        "filament": MAT.metal("FB_Fil", "#8a8c8e", 0.3),
        "wedge": P.tinted_plastic("FB_Wedge", "#f0eee6", 0.3, 0.3),
    }
    for k, c in FUSE.items():
        M[f"f{k}"] = P.tinted_plastic(f"FB_F{k}", c, 0.22, 0.45)
    for k, c in JCASE.items():
        M[f"j{k}"] = MAT.plastic(f"FB_J{k}", c, 0.4, 2600, 0.03)
    return M


def mini_fuse(name, M, amp, loc, rot_z, low=False):
    """Blade fuse lying on its side (blades along +Y): coloured body with a grip ridge and two blades."""
    bh = 0.0060 if low else 0.0090
    body = S.obj(f"{name}_B", S.rbox((0.0109, bh, 0.0038), (0, bh / 2, 0.0019), 0.0007, 2, 3), M[f"f{amp}"])
    S.soften(body, 0.0003, 2, 30)
    parts = [body]
    if not low:
        parts.append(S.obj(f"{name}_G", S.rbox((0.0109, 0.0022, 0.0046), (0, bh - 0.0011, 0.0019), 0.0006, 2, 3),
                           M[f"f{amp}"]))
    for sx in (-1, 1):
        parts.append(S.obj(f"{name}_Bl{sx}", S.box_bm((0.0028, 0.0070, 0.0006), (sx * 0.0035, -0.0035, 0.0019)),
                           M["blade"]))
    t = SF.ttext(f"{name}_T", amp, 0.0032, (0, bh * 0.55, 0.00385), M["white" if amp not in ("25", "20") else "ink"],
                 font="arialbd.ttf")
    parts.append(t)
    S.group(name, parts, loc, (0, 0, rot_z))


def jcase(name, M, amp, loc, rot_z):
    """J-case cartridge fuse lying flat: coloured housing with a clear top window and two terminals."""
    hs = S.obj(f"{name}_H", S.rbox((0.016, 0.012, 0.016), (0, 0, 0.008), 0.0012, 2, 3), M[f"j{amp}"])
    S.soften(hs, 0.0004, 2, 30)
    win = S.obj(f"{name}_W", S.rbox((0.010, 0.006, 0.0006), (0, 0.001, 0.0161), 0.001, 2, 3), M["glass"])
    el = S.obj(f"{name}_E", S.box_bm((0.008, 0.0016, 0.0004), (0, 0.001, 0.0158)), M["blade"])
    t = SF.ttext(f"{name}_T", amp, 0.0040, (0, -0.0035, 0.0163), M["ink"], font="arialbd.ttf")
    S.group(name, [hs, win, el, t], loc, (0, 0, rot_z))


def relay(name, M, loc, rot_z, mini=True):
    s = (0.026, 0.026, 0.025) if mini else (0.022, 0.015, 0.025)
    b = S.obj(f"{name}_B", S.rbox(s, (0, 0, s[2] / 2), 0.0015, 2, 3), M["relay"])
    S.soften(b, 0.0006, 2, 30)
    lab = S.plate(f"{name}_L", s[0] * 0.8, s[1] * 0.55, (0, 0, s[2] + 0.0001), M["white"], facing="+Z", thick=0.0001)
    t1 = SF.ttext(f"{name}_T1", "12V 40A", 0.0030, (0, 0.002, s[2] + 0.00025), M["ink"])
    t2 = SF.ttext(f"{name}_T2", "30 87 86 85", 0.0020, (0, -0.0035, s[2] + 0.00025), M["ink"], font="arial.ttf")
    S.group(name, [b, lab, t1, t2], loc, (0, 0, rot_z))


def bulb(name, M, loc, rot_z):
    """T10 / W5W wedge bulb lying flat along +Y."""
    g = S.obj(f"{name}_G", S.lathe_bm([(0, 0), (0.0035, 0.0005), (0.0048, 0.004), (0.0048, 0.009), (0.0040, 0.012),
                                        (0.0030, 0.0145), (0, 0.0150)], (0, 0, 0), 32), M["glass"])
    w = S.obj(f"{name}_Wd", S.rbox((0.0080, 0.0028, 0.0090), (0, 0, -0.0045), 0.0006, 2, 3), M["wedge"])
    f = S.obj(f"{name}_F", S.cyl_bm(0.0004, 0.0050, (0, 0, 0.0085), "X", 8), M["filament"])
    for o in (g, w, f):
        o.rotation_euler = (math.radians(-90), 0, 0)
        o.location.z = 0.0048
    S.group(name, [g, w, f], loc, (0, 0, rot_z))


def belt(M, loc):
    """Accessory belt coiled twice, lying on its side: smooth back outside, poly-V ribs inside."""
    parts = []
    for k, (r, dx, dy) in enumerate(((0.128, 0.0, 0.0), (0.121, 0.006, -0.004))):
        back = S.obj(f"BLT_Back{k}", P.ring_bm(r, r - 0.0022, 0.022, (dx, dy, 0.0), 128), M["belt"])
        ribs = S.obj(f"BLT_Ribs{k}", P.ring_bm(r - 0.0022, r - 0.0048, 0.0216, (dx, dy, 0.0002), 128), M["belt_ribs"])
        for o in (back, ribs):
            o.scale = (1.07, 0.96, 1.0)
            S.soften(o, 0.0005, 2, 30)
        parts += [back, ribs]
    # printed size code on the back of the outer loop
    t = S.text("BLT_Code", "8PK1590", "arial.ttf", 0.0075, (0.0, -0.128 * 0.96 - 0.0003, 0.011), M["white"],
               align="CENTER", extrude=0.00005, facing="-Y", valign="CENTER")
    parts.append(t)
    S.group("BLT", parts, loc, (0, 0, math.radians(20)))


def build_model():
    S.clear_product()
    M = mats()
    af = P.panel_filter("AF", 0.300, 0.225, 0.050, (-0.135, 0.105, 0), M["media"], M["frame"],
                        rot=(0, 0, math.radians(-6)), pleat_pitch=0.0065, frame_w=0.012)
    cf = P.panel_filter("CF", 0.215, 0.195, 0.030, (0.150, 0.150, 0), M["cmedia"], M["cframe"],
                        rot=(0, 0, math.radians(9)), pleat_pitch=0.0045, frame_w=0.006)
    belt(M, (-0.150, -0.135, 0))
    box, cells, (cw, cd) = P.organiser("FZ", (0.150, 0.100, 0.024), 4, 2, (0, 0, 0), M["box"])
    fl = 0.0021
    # front row: mini fuses, low-profile minis, J-cases, bulbs; back row: relays, more minis
    amps = ["5", "7.5", "10", "15", "20", "25", "30"]
    x0, y0 = cells[0]
    for i, a in enumerate(amps[:4]):
        mini_fuse(f"MF{i}", M, a, (x0 - 0.010 + (i % 2) * 0.014, y0 - 0.012 + (i // 2) * 0.020, fl), math.radians(4 * i))
    x1, y1 = cells[1]
    for i, a in enumerate(amps[3:]):
        mini_fuse(f"LF{i}", M, a, (x1 - 0.010 + (i % 2) * 0.014, y1 - 0.010 + (i // 2) * 0.018, fl),
                  math.radians(-5 + 3 * i), low=True)
    x2, y2 = cells[2]
    for i, a in enumerate(("30", "40")):
        jcase(f"JC{i}", M, a, (x2 - 0.007 + i * 0.010, y2 - 0.008 + i * 0.016, fl), math.radians(6 - 12 * i))
    x3, y3 = cells[3]
    for i in range(3):
        bulb(f"BU{i}", M, (x3 - 0.010 + i * 0.010, y3 - 0.008 + (i % 2) * 0.004, fl), math.radians(-8 + 9 * i))
    x4, y4 = cells[4]
    for i, a in enumerate(("50", "60")):
        jcase(f"JD{i}", M, a, (x4 - 0.007 + i * 0.011, y4 - 0.008 + i * 0.015, fl), math.radians(-4 + 10 * i))
    relay("RL0", M, (cells[5][0], cells[5][1], fl), math.radians(3))
    relay("RL1", M, (cells[6][0], cells[6][1], fl), math.radians(-4), mini=False)
    x7, y7 = cells[7]
    for i, a in enumerate(("10", "15", "20")):
        mini_fuse(f"MG{i}", M, a, (x7 - 0.010 + (i % 2) * 0.014, y7 - 0.012 + (i // 2) * 0.020, fl), math.radians(-6 * i))
    box_objs = [o for o in S.prod_coll().objects if o.parent is None and o.name not in ("AF", "CF", "BLT")]
    S.group("FZ_All", box_objs, (0.120, -0.110, 0), (0, 0, math.radians(-10)))


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.8)
    build_model()
    size = S.center_layout()
    studio.frame_camera(size, elev_deg=45)
    studio.fit_frame(0.78, 0.82)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
