"""Milwaukee M18 tool parts shared by the battery tools (added in B10: impact wrench, Hatchet saw).

    import m18 as M18; importlib.reload(M18)
    M = M18.mats("IW")
    pack = M18.battery("IW_Bat", M, (0, 0, 0))      # group empty: pack on the floor, rail up

The M18 REDLITHIUM XC 5.0 pack (M18 B5) is about 115 x 80 x 66 mm (estimate from retailer photos and
the 0.65 kg weight; not published): red shell, black top with the slide rail and the release latch at
the front, a black label band with the M18 / REDLITHIUM print and the fuel-gauge button with four LEDs.
The pack is built lengthwise along X (latch end at +X), centred on its footprint, bottom at z=0.
"""
import bpy, math
import materials as MAT, shapes as S

BAT = (0.115, 0.080, 0.066)


def mats(p):
    red = MAT.plastic(f"{p}_Red", "#b5121b", 0.40, 2600, 0.05)
    # big curved red shells mirror the softboxes and wash out to pink: lower the specular
    red.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.3
    blk = MAT.plastic(f"{p}_Black", "#161718", 0.50, 2600, 0.06)
    blk.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.25
    return {
        "red": red,
        "black": blk,
        "rubber": MAT.rubber(f"{p}_Rubber", "#1b1c1d", 0.8),
        "grey": MAT.metal(f"{p}_GearCase", "#5f6367", 0.45),
        "steel": MAT.metal(f"{p}_Steel", "#b9bcbf", 0.3),
        "dark_steel": MAT.metal(f"{p}_DarkSteel", "#3c3f43", 0.4),
        "white": MAT.simple(f"{p}_White", "#eeeeea", 0.45),
        "print_red": MAT.simple(f"{p}_PrintRed", "#c8141e", 0.45),
        "grey_print": MAT.simple(f"{p}_PrintGrey", "#9a9da0", 0.45),
        "led": MAT.simple(f"{p}_Led", "#2b6b2e", 0.25),
        "lens": MAT.simple(f"{p}_Lens", "#e8ecee", 0.15),
        "hole": MAT.simple(f"{p}_Hole", "#050505", 0.9),
    }


def battery(p, M, loc=(0, 0, 0), rot_z=0.0):
    """M18 XC 5.0 pack, rail up; returns a group empty."""
    L, W, H = BAT
    parts = []
    # red lower shell, slightly tapered toward the bottom
    shell = S.obj(f"{p}_Shell", S.rbox((L, W, H * 0.70), (0, 0, H * 0.35), 0.010, 0, 8), M["red"])
    S.soften(shell, 0.004, 3, 30)
    parts.append(shell)
    # black rubber foot band round the bottom edge
    foot = S.obj(f"{p}_Foot", S.rbox((L + 0.002, W + 0.002, 0.010), (0, 0, 0.005), 0.011, 0, 8), M["rubber"])
    S.soften(foot, 0.003, 3, 30)
    parts.append(foot)
    # black top with the stepped rail housing
    top = S.obj(f"{p}_Top", S.rbox((L - 0.002, W - 0.002, H * 0.20), (0, 0, H * 0.78), 0.009, 0, 8), M["black"])
    S.soften(top, 0.003, 3, 30)
    parts.append(top)
    rail = S.obj(f"{p}_Rail", S.rbox((L - 0.020, 0.046, H * 0.13), (-0.006, 0, H * 0.93), 0.004, 0, 6), M["black"])
    S.soften(rail, 0.002, 2, 30)
    parts.append(rail)
    for sy in (-1, 1):
        parts.append(S.obj(f"{p}_RailLip{sy}", S.box_bm((L - 0.024, 0.004, 0.003), (-0.006, sy * 0.024, H * 0.995)),
                           M["black"]))
    # release latch at the +X end (ribbed)
    latch = S.obj(f"{p}_Latch", S.rbox((0.012, 0.042, 0.020), (L / 2 - 0.004, 0, H * 0.80), 0.003, 1, 6), M["red"])
    S.soften(latch, 0.0015, 2, 30)
    parts.append(latch)
    for k in range(4):
        parts.append(S.obj(f"{p}_LatchRib{k}", S.box_bm((0.0016, 0.036, 0.0014),
                                                       (L / 2 + 0.0022, 0, H * 0.74 + k * 0.0035)), M["red"]))
    # front (-Y) label band: M18 / REDLITHIUM / XC 5.0
    y = -W / 2 - 0.0002
    parts.append(S.plate(f"{p}_Label", L - 0.024, 0.026, (0, y, H * 0.40), M["black"], r=0.003))
    parts.append(S.text(f"{p}_M18", "M18", "impact.ttf", 0.013, (-L / 2 + 0.018, y - 0.0003, H * 0.40 - 0.005),
                        M["white"], align="LEFT"))
    parts.append(S.text(f"{p}_RL", "REDLITHIUM", "arialbd.ttf", 0.0062, (-L / 2 + 0.052, y - 0.0003, H * 0.40 + 0.001),
                        M["print_red"], align="LEFT"))
    parts.append(S.text(f"{p}_XC", "XC 5.0", "arialbd.ttf", 0.0055, (-L / 2 + 0.052, y - 0.0003, H * 0.40 - 0.0075),
                        M["white"], align="LEFT"))
    # fuel gauge on the back (-X end): button and four LEDs
    x = -L / 2 - 0.0002
    parts.append(S.obj(f"{p}_GaugeBtn", S.rbox((0.002, 0.010, 0.007), (x, -0.018, H * 0.45), 0.002, 0, 4),
                       M["rubber"]))
    for k in range(4):
        parts.append(S.obj(f"{p}_GaugeLed{k}", S.box_bm((0.0016, 0.004, 0.0025), (x, -0.004 + k * 0.007, H * 0.45)),
                           M["led"]))
    return S.group(p, parts, loc, (0, 0, rot_z))
