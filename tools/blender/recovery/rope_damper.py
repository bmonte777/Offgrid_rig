"""ARB Recovery Damper (ARB220), hero model (item: data/items/recovery/rope-damper.json).

From the item and one WebSearch: retailers list about 500 x 450 mm (19.7 x 17.7 in), about 0.5-1.4 kg,
heavy-duty orange vinyl with silver reflective tape. Thickness about 8 mm (padded; the 20 mm listed
is the packaging). Built as an orange PVC-coated blanket with black edge binding, a reflective band
near each end, a black hook-and-loop strip down the middle (closes over the line) and a zipped weight
pocket. No logo. Shown laid flat with one end folded back over itself (DESIGN.md soft goods).

Built from scripted geometry (no fitting free model): softgoods.fold_profile + softgoods.sheet for
the folded blanket and its prints, softgoods.plain_tube for the binding, shared wrinkles.
Outside assets (textures, files in assets/polyhaven/, not tracked; CC0, Poly Haven):
  - terlenka    https://polyhaven.com/a/terlenka     polyester scrim showing through the vinyl
  - rough_linen https://polyhaven.com/a/rough_linen  hook-and-loop strip texture

Run inside Blender:
    exec(open("K:/Claude Projects/Offgrid Rig/tools/blender/recovery/rope_damper.py").read())
    build_all()             # scene only; build_all(final=True) also saves the .blend and renders
"""
import sys, importlib, math
BL = "K:/Claude Projects/Offgrid Rig/tools/blender"
if BL not in sys.path:
    sys.path.insert(0, BL)
import bpy
from mathutils import Vector
import materials as MAT, shapes as S, studio, softgoods as SG, soft as SF
for _m in (MAT, S, studio, SG, SF):
    importlib.reload(_m)

ITEM = "rope-damper"
L, W, T = 0.50, 0.45, 0.008      # length (folded direction), width, thickness
BOT, RB = 0.30, 0.010             # flat bottom length, fold radius (centre line)
TOP = L - BOT - math.pi * RB      # folded-back flap length


def mats():
    return {
        "vinyl": SG.vinyl("RD_Vinyl", "#c93a06", rough=0.58, coat=0.05, nor=0.35, spec=0.25),
        "bind": SG.webbing_mat("RD_Bind", "#1b1c1e", pitch=0.0009),
        "refl": SF.reflective("RD_Refl", "#c3c6c8"),
        "hook": SG.ph_fabric("RD_Hook", "#18191a", "rough_linen", tile=0.025, rough=(0.75, 0.95), nor=1.4),
        "zip": MAT.plastic("RD_Zip", "#151617", 0.45, 3000, 0.1),
        "pull": MAT.metal("RD_Pull", "#8d9093", 0.32),
        "stitch": MAT.simple("RD_Stitch", MAT.srgb("#1d1e20"), 0.7),
    }


def profile(z_off=0.0, u0=None, u1=None):
    """Centre line of the folded blanket (x, z), offset by z_off outward from the sheet's outer face
    (bottom part: +z, top flap: +z as well since it is turned over), optionally clipped to [u0, u1]
    of arc length."""
    segs = [("line", BOT), ("arc", RB, 180), ("line", TOP)]
    pts = SG.fold_profile(segs, start=(-BOT / 2 - 0.02, T / 2), heading_deg=0.0, step=0.003)
    out, acc = [], 0.0
    for i, (x, z) in enumerate(pts):
        if i:
            acc += math.hypot(x - pts[i - 1][0], z - pts[i - 1][1])
        if (u0 is None or acc >= u0) and (u1 is None or acc <= u1):
            # outward normal: up on the bottom run, up on the flap too (flap's other face)
            up = 1.0 if (acc <= BOT or acc >= BOT + math.pi * RB) else None
            if up is None:
                continue
            out.append((x, z + z_off))
    return out


def soft(u, y):
    """Lift added to the sheet at arc length u and width position y: the folded flap rises and its
    free corner curls; the bottom run waves a little. Shared by the blanket and everything on it."""
    v = y / (W / 2)
    dz = 0.0012 * (1 + math.sin(u * 23 + v * 2.3)) * (1 - min(1.0, u / BOT))
    u_f = BOT + math.pi * RB
    if u > u_f:
        t = (u - u_f) / TOP
        dz += 0.004 * t * t * (1 + 0.5 * math.sin(v * 2.1 + 0.6)) + 0.016 * t ** 3 * max(0.0, v) ** 2
    return dz


def band(name, u0, u1, mat, y0=-W / 2 + 0.012, w=W - 0.024, lift=T / 2 + 0.0004):
    """Print or strip on the visible face over arc length [u0, u1] (flat runs only)."""
    pr = profile(0.0, u0, u1)
    pr = [(x, z + lift) for x, z in pr]
    return SG.sheet(name, pr, w, 0.0007, mat, y0=y0, bevel=0.0003, y_fn=lambda u, y: soft(u + u0, y))


def build_model():
    S.clear_product()
    M = mats()
    parts = [SG.sheet("RD_Blanket", SG.fold_profile([("line", BOT), ("arc", RB, 180), ("line", TOP)],
                                                    start=(-BOT / 2 - 0.02, T / 2), step=0.003),
                      W, T, M["vinyl"], bevel=0.003, y_fn=soft)]
    # binding round the edges: along both long sides (following the fold) and across both ends
    full = SG.fold_profile([("line", BOT), ("arc", RB, 180), ("line", TOP)], start=(-BOT / 2 - 0.02, T / 2),
                           step=0.004)
    us = [0.0]
    for a, b in zip(full, full[1:]):
        us.append(us[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    for sy in (-1, 1):
        parts.append(SG.plain_tube(f"RD_BindS{sy}", [(x, sy * W / 2, z + soft(u, sy * W / 2))
                                                     for (x, z), u in zip(full, us)], T * 0.68, M["bind"], ring=16))
    for (x, z), u in ((full[0], 0.0), (full[-1], us[-1])):
        parts.append(SG.plain_tube(f"RD_BindE{u:.2f}", [(x, y, z + soft(u, y)) for y in
                                                        [-W / 2 + W * k / 12 for k in range(13)]],
                                   T * 0.68, M["bind"], ring=16))
    # reflective bands near each free end, hook strip down the middle of the visible bottom run,
    # zip pocket line on the flap
    parts.append(band("RD_ReflBot", 0.022, 0.050, M["refl"]))
    parts.append(band("RD_ReflTop", L - 0.052, L - 0.024, M["refl"]))
    parts.append(band("RD_Hook", 0.085, 0.29, M["hook"], y0=-0.025, w=0.05))
    # zip across the flap
    u_zip = BOT + math.pi * RB + 0.06
    zx = profile(0.0, u_zip, u_zip + 0.004)[0][0]
    ztop = 2 * RB + T / 2 + T / 2 + 0.0008 + T / 2 * 0
    zt = 2 * RB + T + 0.0005
    zz = lambda y: zt + soft(u_zip, y)
    parts.append(S.tube("RD_ZipCoil", [(zx, y, zz(y)) for y in [-W / 2 + 0.05 + k * (W - 0.1) / 16 for k in range(17)]],
                        0.0018, M["zip"], smooth_pts=True, res=3, bevel_res=3))
    yp = W / 2 - 0.07
    pull = S.obj("RD_ZipSlider", S.rbox((0.012, 0.016, 0.006), (zx, yp, zz(yp) + 0.002), 0.002, 2, 4), M["pull"])
    tab = S.obj("RD_ZipTab", S.rbox((0.011, 0.028, 0.002), (zx + 0.001, yp - 0.025, zz(yp - 0.025) + 0.0018), 0.004, 2, 6),
                M["pull"])
    parts += [pull, tab]
    # stitch rows along the hook strip and the reflective bands
    for y in (-0.022, 0.022):
        pr = profile(0.0, 0.088, 0.287)
        parts.append(SF.stitch_line(f"RD_St{y}", [(x, y, z + T / 2 + 0.0011 + soft(0.088 + 0.003 * 4 * i, y))
                                                  for i, (x, z) in enumerate(pr[::4])], M["stitch"]))
    for o in parts:
        if o.type == "MESH":
            SG.z_wrinkle(o, 0.005, 0.06, seed=1)
    S.group("RD", parts, (0, 0, 0), (0, 0, math.radians(-14)))
    S.center_layout()


def build_all(final=False):
    studio.clear_scene()
    studio.build_studio(product_scale=0.5)
    build_model()
    studio.frame_camera((0.45, 0.45, 0.03), elev_deg=36)
    studio.fit_frame(0.70, 0.80)
    if final:
        studio.save_blend(ITEM)
        studio.final(ITEM)
