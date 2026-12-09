"""Shared parts for the Victron-style electrical hardware renders (Task 12 batch B01).

Victron enclosure blue, white label print with the lower-case wordmark, black terminal covers,
pan-head screws, tinned-copper bus bars and LEDs; plus `wall_case()`, the finned wall-mount box
used by the MPPTs and Orion converters. Units are metres, front face toward -Y, floor at z=0.

    import sys, importlib
    sys.path.insert(0, "K:/Claude Projects/Offgrid Rig/tools/blender")
    import victron as V; importlib.reload(V)
"""
import bpy, bmesh, math
from mathutils import Vector
import materials as MAT
import shapes as S

BLUE = "#0f4ea6"          # Victron enclosure blue (powder coat / moulded)
BOLD = "segoeuib.ttf"
SEMI = "seguisb.ttf"
REG = "segoeui.ttf"
LIGHT = "segoeuil.ttf"


def mats():
    return {
        "blue": MAT.powder_coat("V_Blue", BLUE, 0.36, 0.15),
        "blue_pl": MAT.plastic("V_BluePlastic", BLUE, 0.38, 2400, 0.07),
        "sticker": MAT.simple("V_Sticker", "#1352ab", 0.22, coat=0.3),
        "black": MAT.plastic("V_Black", "#151617", 0.48, 2400, 0.08),
        "black_gloss": MAT.plastic("V_BlackGloss", "#101112", 0.25, 2400, 0.03, 0.03),
        "grey": MAT.plastic("V_Grey", "#3a3d40", 0.5, 2400, 0.06),
        "print": MAT.simple("V_Print", "#eef0f2", 0.5),
        "print_dark": MAT.simple("V_PrintDark", "#202224", 0.5),
        "screw": MAT.metal("V_Screw", "#b8bbbe", 0.32),
        "thread": MAT.threaded("V_Thread", "#b8bbbe", 0.3),
        "steel_dark": MAT.metal("V_SteelDark", "#6d7074", 0.35),
        "tinned": MAT.metal("V_Tinned", "#c9c6bf", 0.26),
        "copper": MAT.metal("V_Copper", "#c9825a", 0.3),
        "hole": MAT.simple("V_Hole", (0.004, 0.004, 0.004, 1), 0.7),
        "red": MAT.plastic("V_Red", "#b3191c", 0.4, 2400, 0.06),
        "led_g": MAT.emissive("V_LedGreen", "#38ff6e", 8),
        "led_b": MAT.emissive("V_LedBlue", "#3a8bff", 8),
        "led_off": MAT.simple("V_LedOff", "#2a2d30", 0.15),
    }


# ------------------------------------------------------------------ helpers --
def boxes_bm(specs):
    """One bmesh from several (size, center) boxes."""
    bm = bmesh.new()
    for size, c in specs:
        ret = bmesh.ops.create_cube(bm, size=1.0)
        for v in ret["verts"]:
            v.co = Vector((v.co.x * size[0] + c[0], v.co.y * size[1] + c[1], v.co.z * size[2] + c[2]))
    return bm


def logo(name, x, y, z, size, mat, facing="-Y", align="LEFT", tag=True):
    """Lower-case 'victron energy' wordmark with the BLUE POWER tag below. size = cap height-ish (m)."""
    S.text(name, "victron energy", BOLD, size, (x, y, z), mat, align=align, spacing=0.98, facing=facing)
    if tag:
        d = size * 0.62
        loc = (x, y - d, z) if facing == "+Z" else (x, y, z - d)
        S.text(name + "_tag", "BLUE POWER", BOLD, size * 0.36, loc, mat, align=align,
               spacing=1.35, facing=facing)


def screw(name, loc, r, mat, axis="-Y", slot_mat=None):
    """Pan-head cross screw whose head faces `axis` (-Y front, +Z up)."""
    h = r * 0.55
    if axis == "-Y":
        bm = S.cyl_bm(r, h, (loc[0], loc[1] - h / 2, loc[2]), "Y", 24)
    else:
        bm = S.cyl_bm(r, h, (loc[0], loc[1], loc[2] + h / 2), "Z", 24)
    ob = S.soften(S.obj(name, bm, mat), r * 0.35, 3, 30)
    if slot_mat:
        w, t = r * 1.3, r * 0.22
        if axis == "-Y":
            y = loc[1] - h - 0.00005
            specs = [((w, 0.0001, t), (loc[0], y, loc[2])), ((t, 0.0001, w), (loc[0], y, loc[2]))]
        else:
            z = loc[2] + h + 0.00005
            specs = [((w, t, 0.0001), (loc[0], loc[1], z)), ((t, w, 0.0001), (loc[0], loc[1], z))]
        S.obj(name + "_x", boxes_bm(specs), slot_mat, smooth=False)
    return ob


def led(name, loc, r, mat, axis="-Y"):
    bm = S.cyl_bm(r, 0.0008, loc, "Y" if axis == "-Y" else "Z", 20)
    return S.obj(name, bm, mat)


def stud(name, loc, r, length, M, nut=True, washer=True):
    """Vertical threaded stud from z=loc[2] up `length`, with washer and hex nut at its base."""
    x, y, z = loc
    S.soften(S.obj(name, S.cyl_bm(r, length, (x, y, z + length / 2), "Z", 24), M["thread"]), r * 0.15, 2, 30)
    zz = z
    if washer:
        S.obj(name + "_washer", S.cyl_bm(r * 2.0, r * 0.25, (x, y, zz + r * 0.125), "Z", 32), M["screw"])
        zz += r * 0.25
    if nut:
        S.soften(S.obj(name + "_nut", S.hex_bm(r * 1.85, r * 1.6, (x, y, zz + r * 0.8)), M["screw"]), r * 0.15, 2, 25)


def stud_y(name, loc, r, length, M):
    """Stud pointing toward -Y from a face at y=loc[1], with washer and nut against the face."""
    x, y, z = loc
    S.soften(S.obj(name, S.cyl_bm(r, length, (x, y - length / 2, z), "Y", 24), M["thread"]), r * 0.15, 2, 30)
    S.obj(name + "_washer", S.cyl_bm(r * 2.0, r * 0.25, (x, y - r * 0.125, z), "Y", 32), M["screw"])
    S.soften(S.obj(name + "_nut", S.hex_bm(r * 1.85, r * 1.6, (x, y - r * 0.25 - r * 0.8, z), "Y"), M["screw"]), r * 0.15, 2, 25)


# ---------------------------------------------------------------- wall case --
def wall_case(prefix, W, H, D, M, fins=6, fin_depth=0.010, fin_z=(0.0, 1.0), base_h=0.045,
              base_style="cover", terminals=0, label=(), leds=(), logo_size=None, label_top=None,
              plastic=False):
    """Wall-mount electronics box standing on the floor, front toward -Y.

    W, H, D: overall size (fins included in W). fins: number of vertical fins per side.
    base_h: height of the black lower terminal section. base_style "cover" (screwed cover with
    cable slots) or "terminals" (open strip showing `terminals` screw clamps).
    label: list of (text, font, size_m, gap_above_m) lines, top to bottom, left-aligned.
    leds: list of (dx_from_right, dz_from_top, material key).
    """
    body_mat = M["blue_pl"] if plastic else M["blue"]
    core_w = W - 2 * fin_depth if fins else W
    fy0, fy1 = -D / 2, D / 2
    zb = base_h
    # blue upper body
    bm = S.rbox((core_w, D, H - zb + 0.004), (0, 0, zb - 0.004 + (H - zb + 0.004) / 2), min(0.012, D * 0.18), 0, 8)
    S.round_edges(bm, 2, min(0.010, core_w * 0.06), 6)
    body = S.soften(S.obj(f"{prefix}_Body", bm, body_mat), 0.0012, 2, 30)
    parts = [body]
    # vertical fins on both sides
    if fins:
        z0 = zb + (H - zb) * fin_z[0] + 0.004
        z1 = zb + (H - zb) * fin_z[1] - 0.006
        pitch = (D - 0.012) / fins
        specs = []
        for side in (-1, 1):
            for i in range(fins):
                y = fy0 + 0.006 + pitch * (i + 0.5)
                specs.append(((fin_depth + 0.003, min(0.0022, pitch * 0.45), z1 - z0),
                              (side * (core_w / 2 + fin_depth / 2 - 0.0015), y, (z0 + z1) / 2)))
        f = S.soften(S.obj(f"{prefix}_Fins", boxes_bm(specs), body_mat), 0.0006, 2, 30)
        parts.append(f)
    # black lower section
    bw = core_w - 0.002
    if base_style == "cover":
        bm = S.rbox((bw, D - 0.004, zb), (0, 0.0015, zb / 2), 0.004, 0, 6)
        S.round_edges(bm, 2, min(0.009, bw * 0.06), 6)
        cov = S.soften(S.obj(f"{prefix}_Cover", bm, M["black"]), 0.001, 2, 30)
        parts.append(cov)
        # front face of the cover sits 1 mm proud of the body
        cy = -D / 2 - 0.0005
        # vent slits between the cover screws
        n = 9
        specs = [((bw * 0.018, 0.0012, zb * 0.36), (-bw * 0.20 + i * bw * 0.05, cy - 0.0001, zb * 0.52)) for i in range(n)]
        S.obj(f"{prefix}_Slots", boxes_bm(specs), M["hole"], smooth=False)
        for sx in (-1, 1):
            screw(f"{prefix}_CovScrew_{sx}", (sx * bw * 0.36, cy, zb * 0.58), min(0.0032, zb * 0.075),
                  M["screw"], slot_mat=M["hole"])
    else:   # open terminal strip, screws seen from the front
        bm = S.rbox((bw, D - 0.002, zb), (0, 0.0005, zb / 2), 0.004, 0, 6)
        S.round_edges(bm, 2, min(0.008, bw * 0.06), 6)
        strip = S.obj(f"{prefix}_Strip", bm, M["black"])
        S.cut(strip, S.box_bm((bw * 0.9, 0.012, zb * 0.5), (0, -D / 2, zb * 0.52)), f"{prefix}_StripRecess_cut")
        S.soften(strip, 0.0008, 2, 30)
        pitch = bw * 0.9 / max(terminals, 1)
        for i in range(terminals):
            x = -bw * 0.45 + pitch * (i + 0.5)
            # clamp screw head looking out of the recess
            screw(f"{prefix}_Term_{i}", (x, -D / 2 + 0.0055, zb * 0.52), min(0.0026, pitch * 0.25),
                  M["screw"], slot_mat=M["hole"])
            # wire entry hole below each screw
            S.obj(f"{prefix}_TermHole_{i}", S.box_bm((pitch * 0.45, 0.0004, zb * 0.12),
                                                    (x, -D / 2 + 0.0054, zb * 0.36)), M["hole"], smooth=False)
    # mounting flange with a screw slot, top centre at the back
    fl = S.obj(f"{prefix}_Flange", S.rbox((core_w * 0.42, 0.003, 0.016), (0, D / 2 - 0.006, H + 0.004), 0.004, 1, 6),
               body_mat)
    S.cut(fl, S.rbox((0.0045, 0.01, 0.008), (0, D / 2 - 0.006, H + 0.0055), 0.00225, 1, 6), f"{prefix}_FlangeSlot_cut")
    # label sticker (glossier, slightly lighter) on the front of the blue body
    r_side, r_top = min(0.010, core_w * 0.06), min(0.012, D * 0.18)
    sx0, sx1 = -core_w / 2 + r_side + 0.003, core_w / 2 - r_side - 0.003
    sz0, sz1 = zb + 0.008, H - r_top - 0.003
    S.plate(f"{prefix}_Sticker", sx1 - sx0, sz1 - sz0, ((sx0 + sx1) / 2, -D / 2 - 0.00005, (sz0 + sz1) / 2),
            M["sticker"], thick=0.00015, r=0.003)
    fy = -D / 2 - 0.0003
    lx = -core_w / 2 + core_w * 0.11
    z = label_top if label_top is not None else H - (H - zb) * 0.16
    ls = logo_size or core_w * 0.075
    logo(f"{prefix}_Logo", lx, fy, z, ls, M["print"], tag=True)
    z -= ls * 0.62
    for i, (txt, font, size, gap) in enumerate(label):
        z -= gap + size
        S.text(f"{prefix}_Label_{i}", txt, font, size, (lx, fy, z), M["print"], spacing=1.0)
    for i, (dx, dz, key) in enumerate(leds):
        led(f"{prefix}_Led_{i}", (core_w / 2 - dx, fy - 0.0001, H - dz), 0.0014, M[key])
    return parts
